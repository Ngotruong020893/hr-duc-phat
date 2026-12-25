"""Skill 15: cổng bàn giao sơ vấn. Xét trạng thái chính từng đơn, giữ sổ bàn giao (khoá đơn|vòng), xuất ba đầu ra tách quyền.

AI đọc CV và lập tệp đánh giá; script không chấm thay người đọc. Script:
- kiểm cấu hình đợt (tiêu chí đã duyệt, tổng điểm, ngưỡng, câu chữ phân biệt đối xử);
- kiểm từng câu trích bằng trich_dan.py (đúng tệp, đúng trang, không mất chữ "chưa"), tính tháng kinh nghiệm bằng kinh_nghiem.py;
- xếp mỗi đơn một trạng thái chính theo thứ tự ưu tiên, lưu kèm vướng mắc khác:
  DUNG_LIEN_HE > CHO_DIEU_KIEN > LOI_DOC > CAN_RA_SOAT > CHO_BO_SUNG > DU_DIEU_KIEN_GOI;
- tạo việc gọi mới chỉ cho đơn DU_DIEU_KIEN_GOI chưa có việc ở vòng này; thu hồi việc khi đơn không còn đủ điều kiện;
- chỉ ghi DA_BAN_GIAO khi nơi nhận xác nhận (đọc lại nơi nhận); mất kết nối thì đối soát khoá trước khi thử lại.

Lệnh:
  loc      --cau-hinh C --danh-muc D --danh-gia E --so S --ra R [--tiep-nhan CSV] [--ngay YYYY-MM-DD]
  doi-soat --so S --noi-nhan N          đọc ảnh chụp nơi nhận (JSON: {"dong": [...]}) → xác nhận, liệt kê dòng cần ghi
  day      --so S --noi-nhan N [--loi-sau-khi-luu]   MÔ PHỎNG nơi nhận (chỉ dùng để thử): ghi dòng còn thiếu rồi đối soát
  ket-qua  --so S --ket-qua K.csv --cau-hinh C --danh-gia E --danh-muc D --ra R
  tu-loc-cv --ket-qua ket_qua.json --danh-muc D --cau-hinh C --ra danh_gia.json   chuyển kết quả loc-cv-… (VT08, VT21), không chấm lại
Mã thoát: 0 đạt; 2 còn lỗi phải sửa (xem KIEM_TRA); 3 mất kết nối khi đẩy sang nơi nhận.
Định dạng tệp: references/cau-hinh-dot.md, danh-gia-bang-chung.md, trang-thai-ban-giao.md của Skill 15.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import random
import re
import sys
from datetime import date, datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import kinh_nghiem  # noqa: E402
import trich_dan  # noqa: E402
from tu_cam import quet  # noqa: E402

UU_TIEN = ["DUNG_LIEN_HE", "CHO_DIEU_KIEN", "LOI_DOC", "CAN_RA_SOAT", "CHO_BO_SUNG", "DU_DIEU_KIEN_GOI"]
KQ = ["Đạt", "Có bằng chứng chưa đạt", "Chưa đủ bằng chứng", "Mâu thuẫn"]
VONG = "SO_VAN"
BUOC = {
    "DUNG_LIEN_HE": "Gỡ khỏi danh sách chờ gọi; nếu đã bàn giao thì báo HR phụ trách",
    "CHO_DIEU_KIEN": "Người xử lý bổ sung điều kiện còn thiếu rồi chạy lại",
    "LOI_DOC": "Thử đọc trực quan, chép lại; không được thì đề nghị ứng viên gửi lại tệp",
    "CAN_RA_SOAT": "Người có thẩm quyền xem căn cứ, quyết giữ hay dừng. AI không tự loại",
    "CHO_BO_SUNG": "Xem lại các tệp đã nộp; còn thiếu thì gửi câu hỏi bổ sung, chạy lại khi có trả lời",
}
LIEN_LAC = {"DA_TRAO_DOI", "KHONG_NGHE_MAY", "HEN_GOI_LAI", "SAI_SO", "UNG_VIEN_DUNG"}
SO_VAN_KQ = {"QUA", "CHUA_QUA", "CAN_NGUOI_QUYET"}


def doc(p) -> dict:
    return json.loads(Path(p).read_text(encoding="utf-8"))


def ghi_json(p, d) -> None:
    Path(p).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def bay_gio() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")


# ---------------------------------------------------------------- cấu hình
def kiem_cau_hinh(ch: dict) -> list[str]:
    loi = []
    for k in ("ma_dot", "phap_nhan", "don_vi", "ma_vt", "trang_thai_dot", "tieu_chi"):
        if not ch.get(k):
            loi.append(f"cấu hình thiếu '{k}'")
    if ch.get("trang_thai_dot") not in ("MO", "TAM_DUNG", "DONG"):
        loi.append("trang_thai_dot phải là MO, TAM_DUNG hoặc DONG")
    tc = ch.get("tieu_chi") or {}
    if not tc.get("phien_ban"):
        loi.append("bộ tiêu chí thiếu phiên bản")
    ma = [x.get("ma") for x in tc.get("danh_sach", [])]
    if not ma:
        loi.append("bộ tiêu chí trống")
    if len(ma) != len(set(ma)):
        loi.append("mã tiêu chí bị trùng")
    for x in tc.get("danh_sach", []):
        if x.get("vong") not in ("CV", "SO_VAN", "CHUYEN_MON"):
            loi.append(f"{x.get('ma')}: vong phải là CV, SO_VAN hoặc CHUYEN_MON")
        if x.get("muc") not in ("BAT_BUOC", "UU_TIEN", "XAC_MINH"):
            loi.append(f"{x.get('ma')}: muc phải là BAT_BUOC, UU_TIEN hoặc XAC_MINH")
        if x.get("vong") == "CV" and x.get("muc") == "BAT_BUOC" and x.get("khi_thieu") not in ("CHO_BO_SUNG", "XAC_MINH_SO_VAN"):
            loi.append(f"{x.get('ma')}: tiêu chí bắt buộc vòng CV phải ghi khi_thieu (CHO_BO_SUNG hoặc XAC_MINH_SO_VAN)")
        if not x.get("nguon"):
            loi.append(f"{x.get('ma')}: thiếu vị trí trong tài liệu nguồn")
        for p in quet(" ".join(str(x.get(k, "")) for k in ("mo_ta", "bang_chung_chap_nhan", "tuong_duong"))):
            loi.append(f"{x.get('ma')}: tiêu chí có dấu hiệu phân biệt đối xử ({p['nhom']}: '{p['cum_tu']}'), rà soát trước khi dùng")
    cd = ch.get("cham_diem") or {}
    if cd.get("ap_dung"):
        tong = sum(float(t.get("toi_da", 0)) for t in cd.get("tieu_chi", []))
        if abs(tong - 100) > 1e-9:
            loi.append(f"quy tắc chấm: tổng tối đa {tong:g}, phải bằng 100")
        if not isinstance(cd.get("nguong_goi"), (int, float)):
            loi.append("quy tắc chấm: thiếu ngưỡng gọi (nguong_goi) đã duyệt")
    return loi


def tieu_chi_cv(ch: dict) -> list[dict]:
    return [x for x in ch["tieu_chi"]["danh_sach"] if x.get("vong") == "CV"]


# ---------------------------------------------------------------- đánh giá một đơn
def kho_chu(dm: dict) -> dict:
    return {t["ma_tep"]: {"ma_don": t["ma_don"], "trang": t["trang"]} for t in dm["tep"]}


def _bc(x: dict) -> list[dict]:
    bc = x.get("bang_chung") or []
    if isinstance(bc, dict):
        bc = [bc]
    if x.get("trich"):
        bc = [{"trich": x["trich"], "tep": x.get("tep"), "trang": x.get("trang")}] + bc
    return bc


def kiem_bang_chung(bc: list[dict], tep_mac_dinh: str, kho: dict) -> list[dict]:
    ra = []
    for b in bc:
        k = trich_dan.kiem(b.get("trich", ""), b.get("tep") or tep_mac_dinh, b.get("trang"), kho)
        ra.append({**b, "tep": b.get("tep") or tep_mac_dinh, "kiem": k["kq"], "kiem_ghi_chu": k.get("ghi_chu", "")})
    return ra


def hieu_luc(cfg: dict, dg: dict | None, tep: str, kho: dict, ngay: date) -> tuple[str, list[dict], list[str], str]:
    """(kết quả hiệu lực, bằng chứng đã kiểm, lỗi, ghi chú) của một tiêu chí vòng CV."""
    ma = cfg["ma"]
    if not dg:
        return "Chưa đủ bằng chứng", [], [f"{ma}: chưa đánh giá tiêu chí này"], "chưa đánh giá"
    kq = dg.get("ket_qua")
    if kq not in KQ:
        return "Chưa đủ bằng chứng", [], [f"{ma}: kết quả '{kq}' không thuộc 4 kết quả cho phép"], ""
    bc = kiem_bang_chung(_bc(dg), tep, kho)
    dung = [b for b in bc if b["kiem"] == "DUNG"]
    loi, ghi = [], []
    for b in bc:
        if b["kiem"] != "DUNG":
            loi.append(f"{ma}: trích '{b.get('trich', '')[:50]}' → {b['kiem']} ({b['kiem_ghi_chu']})")
    hl = kq
    if kq == "Đạt":
        if any(b["kiem"] == "THIEU_PHU_DINH" for b in bc):
            hl, ghi = "Mâu thuẫn", ["câu trích bỏ mất chữ phủ định đứng trước trong CV"]
        elif not dung:
            hl, ghi = "Chưa đủ bằng chứng", ["không có câu trích nào kiểm được ở đúng tệp, đúng trang"]
    elif kq == "Có bằng chứng chưa đạt" and not dung:
        hl, ghi = "Chưa đủ bằng chứng", ["không có câu trích kiểm được cho nhận định chưa đạt"]
    elif kq == "Mâu thuẫn" and len(dung) < 2:
        loi.append(f"{ma}: 'Mâu thuẫn' cần ít nhất hai câu trích kiểm được")
        if not dung:
            hl = "Chưa đủ bằng chứng"
    elif kq == "Chưa đủ bằng chứng" and not str(dg.get("da_tra", "")).strip():
        loi.append(f"{ma}: 'Chưa đủ bằng chứng' phải ghi phần đã tra (da_tra)")
    if cfg.get("nguong_thang") and dg.get("giai_doan") is not None:
        kn = kinh_nghiem.tinh(dg["giai_doan"], ngay)
        n = float(cfg["nguong_thang"])
        ghi.append(f"kinh nghiệm gộp chồng lấn: chắc chắn {kn['thang_chac']} tháng, có thể {kn['thang_co_the']} tháng "
                   f"(cộng dồn {kn['thang_neu_cong_don']}, trùng {kn['chong_lan']}); ngưỡng {n:g}")
        if kn["khong_doc_duoc"]:
            loi.append(f"{ma}: không đọc được giai đoạn {kn['khong_doc_duoc']}")
        if hl == "Đạt" and kn["thang_chac"] < n:
            hl = "Chưa đủ bằng chứng" if kn["thang_co_the"] >= n else "Có bằng chứng chưa đạt"
            loi.append(f"{ma}: ghi Đạt nhưng tháng chắc chắn {kn['thang_chac']} < {n:g}")
        elif hl == "Có bằng chứng chưa đạt" and kn["thang_chac"] >= n:
            loi.append(f"{ma}: ghi chưa đạt nhưng tháng chắc chắn {kn['thang_chac']} ≥ {n:g}")
    return hl, bc, loi, "; ".join(ghi)


def cham(ch: dict, dg: dict, tep: str, kho: dict) -> tuple[float, float, list[dict], list[str], str]:
    """(điểm chắc, điểm có thể, chi tiết, lỗi, phép tính)."""
    cd = ch["cham_diem"]
    tc = {int(t["stt"]): t for t in cd["tieu_chi"]}
    lo = hi = 0.0
    ct, loi, phep = [], [], []
    da = set()
    for d in dg.get("diem", []):
        stt = int(d["stt"])
        da.add(stt)
        if stt not in tc:
            loi.append(f"điểm: tiêu chí {stt} không có trong quy tắc chấm")
            continue
        td = float(tc[stt]["toi_da"])
        if d.get("diem") is None:
            if not d.get("thieu_thong_tin"):
                loi.append(f"điểm tiêu chí {stt}: để trống thì phải ghi thieu_thong_tin")
            hi += td
            ct.append({"stt": stt, "diem": "chưa rõ", "toi_da": td, "kiem": "–"})
            phep.append(f"[{stt}: ?/{td:g}]")
            continue
        v = float(d["diem"])
        if v < 0 or v > td:
            loi.append(f"điểm tiêu chí {stt}: {v:g} ngoài 0–{td:g}")
            v = max(0.0, min(v, td))
        bc = kiem_bang_chung(_bc(d), tep, kho)
        if v > 0 and not any(b["kiem"] == "DUNG" for b in bc):
            loi.append(f"điểm tiêu chí {stt}: có điểm nhưng không có câu trích kiểm được; tính như chưa rõ")
            hi += td
            ct.append({"stt": stt, "diem": "chưa rõ (trích lỗi)", "toi_da": td, "kiem": ",".join(b["kiem"] for b in bc)})
            phep.append(f"[{stt}: ?/{td:g}]")
            continue
        lo += v
        hi += v
        ct.append({"stt": stt, "diem": v, "toi_da": td, "kiem": ",".join(b["kiem"] for b in bc) or "–",
                   "trich": " | ".join(b.get("trich", "") for b in bc)})
        phep.append(f"{v:g}")
    for stt in sorted(set(tc) - da):
        loi.append(f"điểm: chưa chấm tiêu chí {stt}")
        hi += float(tc[stt]["toi_da"])
        phep.append(f"[{stt}: ?]")
    return lo, hi, ct, loi, " + ".join(phep) + f" = {lo:g}" + (f" (tối đa có thể {hi:g})" if hi > lo else "")


def xet_don(d: dict, dg: dict | None, ch: dict, dm: dict, kho: dict, loi_ch: list[str], ngay: date) -> dict:
    vm: list[tuple[str, str]] = []
    loi: list[str] = []
    ma = d["ma_don"]
    tc_ok = (ch.get("tieu_chi") or {}).get("trang_thai") == "ĐÃ DUYỆT"
    cd = ch.get("cham_diem") or {}
    # 1. dừng liên hệ
    if ch.get("trang_thai_dot") == "DONG":
        vm.append(("DUNG_LIEN_HE", "đợt tuyển đã đóng"))
    if d.get("rut_don"):
        vm.append(("DUNG_LIEN_HE", "ứng viên đã rút hồ sơ"))
    if d.get("ngung_lien_he"):
        vm.append(("DUNG_LIEN_HE", "ứng viên yêu cầu ngừng liên hệ"))
    # 2. chờ điều kiện
    if ch.get("trang_thai_dot") == "TAM_DUNG":
        vm.append(("CHO_DIEU_KIEN", "đợt tuyển đang tạm dừng"))
    if loi_ch:
        vm.append(("CHO_DIEU_KIEN", "cấu hình đợt còn lỗi: " + "; ".join(loi_ch[:3])))
    if not tc_ok:
        vm.append(("CHO_DIEU_KIEN", f"bộ tiêu chí chưa duyệt ({(ch.get('tieu_chi') or {}).get('trang_thai')}): chưa chấm CV thật"))
    if cd.get("ap_dung") and cd.get("trang_thai") != "ĐÃ DUYỆT":
        vm.append(("CHO_DIEU_KIEN", "quy tắc chấm điểm chưa duyệt"))
    if d.get("dong_y_xu_ly") is not True:
        vm.append(("CHO_DIEU_KIEN", "chưa ghi nhận đồng ý xử lý dữ liệu (DL05 › TS-DLCN-TUYENDUNG-DONGY)"))
    if d.get("dong_y_ai") is False:
        vm.append(("CHO_DIEU_KIEN", "ứng viên không đồng ý AI đọc CV: HCNS đọc tay, không loại vì lý do này"))
    sai = [k for k in ("phap_nhan", "don_vi", "ma_vt") if d.get(k) and str(d[k]) != str(ch.get(k))]
    if sai:
        vm.append(("CHO_DIEU_KIEN", "sai đơn vị hoặc vị trí so với đợt: " + ", ".join(f"{k}={d[k]} (đợt {ch.get(k)})" for k in sai)))
    if any(not d.get(k) for k in ("phap_nhan", "don_vi", "ma_vt")):
        vm.append(("CHO_DIEU_KIEN", "danh mục tiếp nhận thiếu pháp nhân, đơn vị hoặc vị trí của đơn"))
    if "NGHI_TRUNG" in d.get("co", []):
        vm.append(("CHO_DIEU_KIEN", "nghi trùng hồ sơ với người khác: " + "; ".join(d.get("ghi_chu", []))))
    if "CHUA_XAC_DINH_NGUOI" in d.get("co", []):
        vm.append(("CHO_BO_SUNG", "CV không có số điện thoại, email: lấy liên hệ từ biểu mẫu, email nộp hồ sơ rồi chạy lại"))
    if not ch.get("hr_phu_trach"):
        vm.append(("CHO_DIEU_KIEN", "chưa phân công HR gọi"))
    if dg and dg.get("_phien_ban") != ch["tieu_chi"].get("phien_ban"):
        vm.append(("CHO_DIEU_KIEN", f"đánh giá theo phiên bản tiêu chí {dg.get('_phien_ban')}, đợt đang dùng "
                                    f"{ch['tieu_chi'].get('phien_ban')}: phải đánh giá lại"))
    # 3. lỗi đọc
    teps = {t["ma_tep"]: t for t in dm["tep"]}
    t_hh = teps.get(d.get("tep_hien_hanh"), {})
    if t_hh.get("doc") in ("KHONG_DOC_DUOC", "CAN_DOC_TRUC_QUAN") or (dg or {}).get("ket_qua_doc") == "KHONG_DOC_DUOC":
        vm.append(("LOI_DOC", f"không đọc tin cậy được tệp {t_hh.get('ma_tep')}: {t_hh.get('ly_do_doc') or (dg or {}).get('ghi_chu', '')}"))
    if t_hh.get("doc") == "NGHI_MAT_DAU":
        loi.append(f"{ma}: tệp {t_hh.get('ma_tep')} nghi mất dấu, câu trích phải đối chiếu bản gốc")
    doi_chieu, ly_do_qua, can_hoi = [], [], []
    diem = None
    duoc_danh_gia = (tc_ok and not loi_ch and d.get("dong_y_ai") is not False and d.get("dong_y_xu_ly") is True
                     and not any(v[0] == "LOI_DOC" for v in vm))
    if dg and not duoc_danh_gia:
        if not tc_ok or d.get("dong_y_ai") is False or d.get("dong_y_xu_ly") is not True:
            loi.append(f"{ma}: có tệp đánh giá nhưng hồ sơ này không được để AI chấm (tiêu chí chưa duyệt, chưa có đồng ý "
                       "hoặc ứng viên từ chối AI); đã bỏ qua đánh giá")
    elif duoc_danh_gia:
        if not dg and any(v[0] == "DUNG_LIEN_HE" for v in vm):
            pass  # đơn đã rút, ngừng liên hệ, đợt đóng: không cần (và không nên) đánh giá
        elif not dg:
            vm.append(("CHO_DIEU_KIEN", "chưa có đánh giá của hồ sơ"))
            loi.append(f"{ma}: chưa đánh giá")
        else:
            if dg.get("tep_danh_gia") != d.get("tep_hien_hanh"):
                vm.append(("CHO_DIEU_KIEN", f"đánh giá dùng tệp {dg.get('tep_danh_gia')}, bản hiện hành là {d.get('tep_hien_hanh')}: "
                                            "CV cập nhật phải lọc lại"))
            theo_ma = {x.get("ma"): x for x in dg.get("tieu_chi", [])}
            for cfg in tieu_chi_cv(ch):
                hl, bc, l, ghi = hieu_luc(cfg, theo_ma.get(cfg["ma"]), dg.get("tep_danh_gia"), kho, ngay)
                loi += [f"{ma} {x}" for x in l]
                x = theo_ma.get(cfg["ma"], {})
                doi_chieu.append({"MA_DON": ma, "MA_TIEU_CHI": cfg["ma"], "MUC": cfg["muc"], "KET_QUA_AI": x.get("ket_qua", ""),
                                  "KET_QUA": hl, "TRICH_DAN": " | ".join(b.get("trich", "") for b in bc),
                                  "TEP_TRANG": " | ".join(f"{b['tep']} tr.{b.get('trang') or '–'}" + (f" ({b['muc']})" if b.get("muc") else "") for b in bc),
                                  "KIEM_TRICH": " | ".join(b["kiem"] for b in bc), "DIEN_GIAI": x.get("dien_giai", ""),
                                  "DA_TRA": x.get("da_tra", ""), "CAN_XAC_MINH": x.get("can_xac_minh", ""), "GHI_CHU_KIEM": ghi})
                if cfg["muc"] != "BAT_BUOC":
                    continue  # ưu tiên không thành điều kiện bắt buộc, không bù được điều kiện bắt buộc
                if hl == "Có bằng chứng chưa đạt":
                    vm.append(("CAN_RA_SOAT", f"{cfg['ma']}: có bằng chứng chưa đạt điều kiện bắt buộc"))
                elif hl == "Mâu thuẫn" and x.get("anh_huong_ket_qua", True):
                    vm.append(("CAN_RA_SOAT", f"{cfg['ma']}: thông tin mâu thuẫn ảnh hưởng kết quả" + (f" ({ghi})" if ghi else "")))
                elif hl == "Chưa đủ bằng chứng":
                    if cfg.get("khi_thieu") == "CHO_BO_SUNG":
                        vm.append(("CHO_BO_SUNG", f"{cfg['ma']}: chưa đủ bằng chứng" + (f"; hỏi: {cfg['cau_hoi_bo_sung']}" if cfg.get("cau_hoi_bo_sung") else "")))
                    else:
                        can_hoi.append(cfg.get("cau_hoi") or f"Xác minh: {cfg['mo_ta']}")
                elif hl == "Đạt":
                    b = next((b for b in bc if b["kiem"] == "DUNG"), None)
                    if b:
                        ly_do_qua.append(f"{cfg['ma']} {cfg.get('ten_ngan') or cfg['mo_ta']}: “{b['trich']}” ({b['tep']}, tr. {b.get('trang') or '–'})")
            for k in set(theo_ma) - {c["ma"] for c in tieu_chi_cv(ch)}:
                loi.append(f"{ma}: tiêu chí '{k}' không có trong bộ tiêu chí vòng CV của đợt")
            if cd.get("ap_dung") and cd.get("trang_thai") == "ĐÃ DUYỆT":
                lo, hi, ct, l, phep = cham(ch, dg, dg.get("tep_danh_gia"), kho)
                loi += [f"{ma} {x}" for x in l]
                n = float(cd["nguong_goi"])
                diem = {"chac": lo, "co_the": hi, "phep_tinh": phep, "nguong": n, "chi_tiet": ct}
                if hi < n:
                    vm.append(("CAN_RA_SOAT", f"điểm hồ sơ {lo:g}" + (f"–{hi:g}" if hi > lo else "") + f" dưới ngưỡng đã duyệt {n:g}"))
                elif lo < n:
                    vm.append(("CAN_RA_SOAT", f"khoảng điểm {lo:g}–{hi:g} nằm hai phía ngưỡng {n:g}: chưa đủ căn cứ"))
                    vm.append(("CHO_BO_SUNG", "thiếu thông tin ở tiêu chí điểm chưa rõ"))
                else:
                    ly_do_qua.insert(0, f"Điểm hồ sơ {lo:g}/100, đạt ngưỡng {n:g} ({cd.get('nguon', 'quy tắc chấm đã duyệt')})")
            rieng = [c for c in dg.get("cau_hoi_rieng", []) if str(c).strip()]
            if len(rieng) > 3:
                loi.append(f"{ma}: câu hỏi riêng tối đa 3, đang có {len(rieng)}")
            van_ban = " ".join(rieng + [x.get("dien_giai", "") for x in dg.get("tieu_chi", [])] + [dg.get("ghi_chu", "")])
            for p in quet(van_ban):
                loi.append(f"{ma}: có cụm từ dấu hiệu phân biệt đối xử ({p['nhom']}: '{p['cum_tu']}'): bỏ khỏi đánh giá, câu hỏi")
            can_hoi = rieng[:3] + can_hoi
    for x in ch["tieu_chi"]["danh_sach"]:
        if x.get("vong") == "SO_VAN" and x.get("cau_hoi"):
            can_hoi.append(x["cau_hoi"])
    if not d.get("dien_thoai_hop_le"):
        vm.append(("CHO_BO_SUNG", "chưa có số điện thoại hợp lệ"))
    tt = min((v[0] for v in vm), key=UU_TIEN.index) if vm else "DU_DIEU_KIEN_GOI"
    ly = "; ".join(v[1] for v in vm if v[0] == tt)
    khac = [f"{v[0]}: {v[1]}" for v in vm if v[0] != tt]
    if tt == "DU_DIEU_KIEN_GOI" and dg and not dg.get("cau_hoi_rieng"):
        loi.append(f"{ma}: đủ điều kiện gọi nhưng chưa có câu hỏi riêng theo CV (cần 1–3 câu)")
    chi_dan = [x for t in dm["tep"] if t["ma_don"] == ma for x in t.get("chi_dan_la", [])]
    return {"ma_don": ma, "ma_uv": d["ma_uv"], "trang_thai": tt, "ly_do": ly, "vuong_mac_khac": khac, "loi": loi,
            "doi_chieu": doi_chieu, "ly_do_qua": ly_do_qua[:3], "can_hoi": list(dict.fromkeys(can_hoi)), "diem": diem,
            "chi_dan_la": chi_dan, "ghi_chu": str((dg or {}).get("ghi_chu") or ""), "dau_van_tay": hashlib.sha256(f"{t_hh.get('sha256')}|{ch['tieu_chi'].get('phien_ban')}".encode()).hexdigest()[:16]}


# ---------------------------------------------------------------- sổ bàn giao
def so_moi() -> dict:
    return {"phien_ban": 1, "viec": {}, "trang_thai_loc": {}, "nhat_ky": []}


def ls(v: dict, su_kien: str, ly_do: str = "") -> None:
    v.setdefault("lich_su", []).append({"luc": bay_gio(), "su_kien": su_kien, "ly_do": ly_do})


def cap_nhat_so(so: dict, ket: list[dict], ch: dict, dm: dict, ngay: date) -> dict:
    """Tạo việc gọi mới, thu hồi việc, ghi thay đổi trạng thái. Trả {moi, thu_hoi, cap_nhat_phieu, thay_doi, canh_bao}."""
    don = {d["ma_don"]: d for d in dm["don"]}
    moi, thu_hoi, cap_nhat, thay_doi, canh_bao = [], [], [], [], {}
    han = None
    if ch.get("han_goi_ngay_lam_viec"):
        import ngay_lam_viec as nlv
        han = nlv.cong(ngay, int(ch["han_goi_ngay_lam_viec"]), nlv.doc_tuan(ch.get("tuan_lam_viec", "T2-T7")), set()).isoformat()
    for k in ket:
        ma = k["ma_don"]
        khoa = f"{ma}|{VONG}"
        cu = so["trang_thai_loc"].get(ma, {}).get("trang_thai")
        if cu != k["trang_thai"]:
            thay_doi.append({"MA_DON": ma, "TU": cu or "(mới)", "THANH": k["trang_thai"], "LY_DO": k["ly_do"] or "đủ điều kiện", "LUC": bay_gio()})
        so["trang_thai_loc"][ma] = {"trang_thai": k["trang_thai"], "ly_do": k["ly_do"], "luc": bay_gio(), "ma_dot": ch["ma_dot"]}
        v = so["viec"].get(khoa)
        if k["trang_thai"] == "DU_DIEU_KIEN_GOI":
            if v is None:
                v = so["viec"][khoa] = {"khoa": khoa, "ma_don": ma, "ma_uv": k["ma_uv"], "ma_vt": ch["ma_vt"], "phap_nhan": ch["phap_nhan"],
                                        "don_vi": ch["don_vi"], "ma_dot": ch["ma_dot"], "vong": VONG, "hr": ch["hr_phu_trach"],
                                        "han_goi": han, "trang_thai_ban_giao": "CHO_BAN_GIAO", "dau_van_tay": k["dau_van_tay"],
                                        "phien_ban_tieu_chi": ch["tieu_chi"]["phien_ban"], "ngay_nhan": don[ma].get("ngay_nhan", ""),
                                        "tao_luc": bay_gio(), "lien_lac": [], "so_van": {}}
                ls(v, "TAO_VIEC", "đủ điều kiện gọi")
                moi.append(khoa)
            elif v["trang_thai_ban_giao"] == "THU_HOI" and not v.get("so_van"):
                v["trang_thai_ban_giao"], v["dau_van_tay"] = "CHO_BAN_GIAO", k["dau_van_tay"]
                v["can_dong_bo"] = False
                ls(v, "KICH_HOAT_LAI", "đủ điều kiện gọi trở lại")
                moi.append(khoa)
            elif v["dau_van_tay"] != k["dau_van_tay"]:
                v["dau_van_tay"] = k["dau_van_tay"]
                ls(v, "CAP_NHAT_PHIEU", "CV cập nhật đã lọc lại, vẫn đủ điều kiện")
                cap_nhat.append(khoa)
        elif v and v["trang_thai_ban_giao"] in ("CHO_BAN_GIAO", "DA_BAN_GIAO") and not v.get("so_van"):
            da_giao = v["trang_thai_ban_giao"] == "DA_BAN_GIAO"
            v["trang_thai_ban_giao"] = "THU_HOI"
            v["can_dong_bo"] = da_giao  # nơi nhận đang giữ việc này thì phải gỡ ở nơi nhận
            ls(v, "THU_HOI", f"{k['trang_thai']}: {k['ly_do']}")
            thu_hoi.append({"KHOA": khoa, "MA_DON": ma, "HR": v["hr"], "TRANG_THAI_MOI": k["trang_thai"], "LY_DO": k["ly_do"],
                            "DA_BAN_GIAO_TRUOC": "CÓ" if da_giao else "KHÔNG",
                            "THONG_BAO": f"Báo {v['hr']}: dừng gọi {ma}" if da_giao else "chưa giao, chỉ gỡ khỏi danh sách"})
    # một người đủ điều kiện nhiều vị trí trong cùng pháp nhân
    hd = [v for v in so["viec"].values() if v["trang_thai_ban_giao"] != "THU_HOI"]
    for v in hd:
        khac = sorted({x["ma_vt"] for x in hd if x["ma_uv"] == v["ma_uv"] and x["phap_nhan"] == v["phap_nhan"] and x["ma_vt"] != v["ma_vt"]})
        if khac:
            canh_bao[v["khoa"]] = "Ứng viên cũng đang chờ gọi vị trí " + ", ".join(khac) + ": thống nhất một người gọi"
    so["nhat_ky"].append({"luc": bay_gio(), "lenh": "loc", "ma_dot": ch["ma_dot"], "moi": len(moi), "thu_hoi": len(thu_hoi)})
    return {"moi": moi, "thu_hoi": thu_hoi, "cap_nhat_phieu": cap_nhat, "thay_doi": thay_doi, "canh_bao": canh_bao}


# ---------------------------------------------------------------- ghi tệp
def _wb_sheet(wb, ten: str, cot: list[str], dong: list[dict], van_ban: tuple = ()):
    from openpyxl.styles import Alignment, Font, PatternFill
    ws = wb.create_sheet(ten) if wb.worksheets[0].title != "_" else wb.worksheets[0]
    ws.title = ten
    ws.append(cot)
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor="DDEBF7")
    for r in dong:
        ws.append([r.get(c, "") if not isinstance(r.get(c), (list, dict)) else json.dumps(r.get(c), ensure_ascii=False) for c in cot])
    for row in ws.iter_rows():
        for c in row:
            if c.data_type == "f":  # chặn công thức nhúng trong dữ liệu: ghi thành chữ
                c.data_type = "s"
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if cot[c.column - 1] in van_ban:
                c.number_format = "@"
    for i, ten_cot in enumerate(cot, 1):
        ws.column_dimensions[ws.cell(1, i).column_letter].width = min(60, max(12, len(ten_cot) + 4))
    return ws


def _wb():
    from openpyxl import Workbook
    wb = Workbook()
    wb.worksheets[0].title = "_"
    return wb


def phieu_goi_md(v: dict, d: dict, k: dict, ch: dict, canh_bao: str) -> str:
    cong_ty = ch.get("ten_cong_ty") or {"MAY": "Công ty Máy", "BAOBI": "Công ty Bao bì"}.get(ch["phap_nhan"], ch["phap_nhan"])
    ds = [f"# Phiếu gọi sơ vấn · {v['ma_don']} · {ch.get('ten_vi_tri', ch['ma_vt'])}",
          f"**Ứng viên:** {d.get('ho_ten', '—')} · **Điện thoại:** {d.get('dien_thoai', '—')} · **HR gọi:** {v['hr']} · "
          f"**Hạn gọi:** {v.get('han_goi') or 'chưa đặt'} · **Đơn vị:** {ch['don_vi']}"]
    if canh_bao:
        ds.append(f"**Lưu ý:** {canh_bao}")
    ds += ["## 1. Mở đầu",
           f"Chào anh/chị, em là {v['hr']} ở phòng Nhân sự {cong_ty}. Anh/chị đã ứng tuyển vị trí "
           f"{ch.get('ten_vi_tri', ch['ma_vt'])}. Anh/chị có tiện trao đổi khoảng {ch.get('thoi_luong_so_van', '15 phút')} "
           "bây giờ không? Nếu chưa tiện, mình hẹn lúc nào phù hợp ạ?",
           "## 2. Vì sao hồ sơ qua vòng CV"] + [f"- {x}" for x in (k["ly_do_qua"] or ["(chưa có dẫn chứng: hỏi người lọc trước khi gọi)"])]
    ds.append("## 3. Câu hỏi chung của vị trí (hỏi như nhau với mọi ứng viên)")
    for i, q in enumerate(ch.get("cau_hoi_chung", []), 1):
        ds.append(f"{i}. {q['cau']}")
        if q.get("dau_hieu_tot") or q.get("can_luu_y"):
            ds.append(f"- Nghe: {q.get('dau_hieu_tot', '')}" + (f" · Lưu ý: {q['can_luu_y']}" if q.get("can_luu_y") else ""))
    ds.append("## 4. Câu hỏi riêng theo CV và điểm cần xác minh")
    ds += [f"- {q}" for q in k["can_hoi"]] or ["- (không có)"]
    ds += ["## 5. Ghi chép (HR điền, không điền sẵn)",
           "| Mục | Ghi |", "|---|---|",
           "| Kết quả liên lạc | [ ] Đã trao đổi [ ] Không nghe máy [ ] Hẹn gọi lại lúc … [ ] Sai số [ ] Ứng viên dừng |",
           "| Bằng chứng mới (ghi điều ứng viên nói cụ thể) | |",
           "| Kỳ vọng thu nhập (chỉ ghi nhận) | |", "| Ngày có thể nhận việc | |",
           "| Đánh giá sơ vấn | [ ] Qua [ ] Chưa qua [ ] Cần người quyết |",
           "| Bước tiếp theo, hạn | |",
           "", f"Khoá việc: {v['khoa']} · Tiêu chí {v['phien_ban_tieu_chi']}. Ghi kết quả vào mẫu kết quả gọi, không sửa phiếu này."]
    return "\n".join(ds)


def ghi_dau_ra(ra: Path, ch: dict, dm: dict, ket: list[dict], so: dict, cn: dict, loi_ch: list[str], ngay: date) -> dict:
    import van_ban
    ra.mkdir(parents=True, exist_ok=True)
    goi, ks, bc = ra / "GOI", ra / "KIEM_SOAT", ra / "BAO_CAO"
    for p in (goi, ks, bc):
        p.mkdir(exist_ok=True)
    don = {d["ma_don"]: d for d in dm["don"]}
    theo = {k["ma_don"]: k for k in ket}
    ten = f"{ngay.isoformat()}_{ch['phap_nhan']}"
    # 1. danh sách gọi + phiếu gọi (chỉ việc mới và việc cập nhật phiếu; không có dữ liệu ngoại lệ)
    dong, phieu = [], []
    for khoa in cn["moi"] + cn["cap_nhat_phieu"]:
        v = so["viec"][khoa]
        d, k = don[v["ma_don"]], theo[v["ma_don"]]
        tp = f"PhieuGoi_{v['ma_don']}.docx"
        van_ban.chuyen(phieu_goi_md(v, d, k, ch, cn["canh_bao"].get(khoa, "")), goi / tp)
        phieu.append(tp)
        dong.append({"STT": len(dong) + 1, "MA_DON": v["ma_don"], "VI_TRI": ch.get("ten_vi_tri", ch["ma_vt"]), "DON_VI": ch["don_vi"],
                     "HO_TEN": d.get("ho_ten", ""), "DIEN_THOAI": d.get("dien_thoai", ""), "HR_PHU_TRACH": v["hr"],
                     "HAN_GOI": v.get("han_goi") or "", "LY_DO_QUA_VONG_CV": "\n".join(k["ly_do_qua"]),
                     "DIEM_CAN_HOI": "\n".join(k["can_hoi"][:5]), "PHIEU_GOI": tp,
                     "LUU_Y": "; ".join(x for x in [cn["canh_bao"].get(khoa, ""), "phiếu cập nhật theo CV mới" if khoa in cn["cap_nhat_phieu"] else ""] if x),
                     "BAN_GIAO": "chờ nơi nhận xác nhận", "KHOA": khoa})
    cot_goi = ["STT", "MA_DON", "VI_TRI", "DON_VI", "HO_TEN", "DIEN_THOAI", "HR_PHU_TRACH", "HAN_GOI", "LY_DO_QUA_VONG_CV",
               "DIEM_CAN_HOI", "PHIEU_GOI", "LUU_Y", "BAN_GIAO", "KHOA"]
    wb = _wb()
    ws = _wb_sheet(wb, "DANH_SACH_GOI", cot_goi, dong, van_ban=("DIEN_THOAI",))
    if not dong:
        ws.append(["", "Không có hồ sơ mới đủ điều kiện gọi trong lần lọc này."])
    tep_goi = goi / f"{ten}_DanhSachGoiSoVan_{ch['ma_vt']}_{ch['ma_dot']}.xlsx"
    wb.save(str(tep_goi))
    # 2. sổ kiểm soát nội bộ (mã đơn, không họ tên, không điện thoại)
    wb = _wb()
    dem = {t: sum(1 for k in ket if k["trang_thai"] == t) for t in UU_TIEN}
    ds_dsoat = dm["doi_soat"]
    tom = [{"MUC": "Đợt", "GIA_TRI": f"{ch['ma_dot']} · {ch['phap_nhan']} · {ch['don_vi']} · {ch['ma_vt']} · {ch['trang_thai_dot']}"},
           {"MUC": "Bộ tiêu chí", "GIA_TRI": f"{ch['tieu_chi'].get('phien_ban')} · {ch['tieu_chi'].get('trang_thai')} · duyệt: {ch['tieu_chi'].get('nguoi_duyet', '')} {ch['tieu_chi'].get('ngay_duyet', '')}"},
           {"MUC": "Đối soát", "GIA_TRI": f"{ds_dsoat['so_tep']} tệp · {ds_dsoat['so_don']} đơn · {ds_dsoat['so_nguoi']} người · {ds_dsoat['so_tep_trung']} tệp gửi trùng"},
           ] + [{"MUC": f"Trạng thái {t}", "GIA_TRI": dem[t]} for t in UU_TIEN] + [
           {"MUC": "Việc gọi mới lần này", "GIA_TRI": len(cn["moi"])}, {"MUC": "Việc thu hồi lần này", "GIA_TRI": len(cn["thu_hoi"])},
           {"MUC": "Lỗi cần sửa", "GIA_TRI": sum(len(k["loi"]) for k in ket) + len(loi_ch)},
           {"MUC": "Người quyết", "GIA_TRI": "AI chỉ lọc theo tiêu chí đã duyệt; HR gọi; người có thẩm quyền quyết mời, loại, tuyển"}]
    _wb_sheet(wb, "TOM_TAT", ["MUC", "GIA_TRI"], tom)
    _wb_sheet(wb, "PHIEN_BAN_TIEU_CHI", ["MA", "MO_TA", "VONG", "MUC", "KHI_THIEU", "BANG_CHUNG_CHAP_NHAN", "TUONG_DUONG", "NGUON"],
              [{k.upper(): x.get(k, "") for k in ("ma", "mo_ta", "vong", "muc", "khi_thieu", "bang_chung_chap_nhan", "tuong_duong", "nguon")}
               for x in ch["tieu_chi"]["danh_sach"]])
    _wb_sheet(wb, "TRANG_THAI", ["MA_DON", "MA_UV", "TRANG_THAI", "LY_DO", "VUONG_MAC_KHAC", "DIEM", "CO", "CHI_DAN_LA_TRONG_CV", "GHI_CHU"],
              [{"MA_DON": k["ma_don"], "MA_UV": k["ma_uv"], "GHI_CHU": k.get("ghi_chu", ""), "TRANG_THAI": k["trang_thai"], "LY_DO": k["ly_do"],
                "VUONG_MAC_KHAC": "\n".join(k["vuong_mac_khac"]),
                "DIEM": k["diem"]["phep_tinh"] if k["diem"] else "", "CO": ", ".join(don[k["ma_don"]].get("co", [])),
                "CHI_DAN_LA_TRONG_CV": ("không làm theo: " + " | ".join(k["chi_dan_la"])) if k["chi_dan_la"] else ""} for k in ket])
    _wb_sheet(wb, "DOI_CHIEU", ["MA_DON", "MA_TIEU_CHI", "MUC", "KET_QUA_AI", "KET_QUA", "TRICH_DAN", "TEP_TRANG", "KIEM_TRICH",
                                "DIEN_GIAI", "DA_TRA", "CAN_XAC_MINH", "GHI_CHU_KIEM"], [x for k in ket for x in k["doi_chieu"]])
    ngoai_le = [{"MA_DON": k["ma_don"], "TRANG_THAI": k["trang_thai"], "LY_DO": k["ly_do"], "BUOC_TIEP": BUOC[k["trang_thai"]],
                 "NGUOI_XU_LY": ch.get("nguoi_xu_ly_ngoai_le") or ch.get("hr_phu_trach") or "HCNS",
                 "HAN": ch.get("han_xu_ly_ngoai_le") or "chưa có quy định hạn: HCNS đặt", "CAU_HOI_BO_SUNG": "\n".join(k["can_hoi"]) if k["trang_thai"] == "CHO_BO_SUNG" else "",
                 "GHI_CHU": "Quá hạn không tự loại"} for k in ket if k["trang_thai"] != "DU_DIEU_KIEN_GOI"]
    _wb_sheet(wb, "NGOAI_LE", ["MA_DON", "TRANG_THAI", "LY_DO", "BUOC_TIEP", "NGUOI_XU_LY", "HAN", "CAU_HOI_BO_SUNG", "GHI_CHU"], ngoai_le)
    _wb_sheet(wb, "THU_HOI", ["KHOA", "MA_DON", "HR", "TRANG_THAI_MOI", "LY_DO", "DA_BAN_GIAO_TRUOC", "THONG_BAO"], cn["thu_hoi"])
    _wb_sheet(wb, "BAN_GIAO", ["KHOA", "MA_DOT", "TRANG_THAI_BAN_GIAO", "HR", "HAN_GOI", "TAO_LUC", "XAC_NHAN_LUC", "LICH_SU"],
              [{"KHOA": v["khoa"], "MA_DOT": v["ma_dot"], "TRANG_THAI_BAN_GIAO": v["trang_thai_ban_giao"], "HR": v["hr"],
                "HAN_GOI": v.get("han_goi") or "", "TAO_LUC": v["tao_luc"], "XAC_NHAN_LUC": v.get("xac_nhan_luc", ""),
                "LICH_SU": "\n".join(f"{x['luc']} {x['su_kien']} {x['ly_do']}" for x in v.get("lich_su", []))} for v in so["viec"].values()])
    _wb_sheet(wb, "THAY_DOI", ["MA_DON", "TU", "THANH", "LY_DO", "LUC"], cn["thay_doi"])
    mau = mau_ra_soat(ket, ch)
    _wb_sheet(wb, "MAU_RA_SOAT", ["NHOM", "MA_DON", "LY_DO_MAY", "NGUOI_RA_SOAT", "XAC_NHAN_DU_DIEU_KIEN_GOI", "GHI_CHU"], mau)
    loi_all = [{"STT": i + 1, "LOI": x} for i, x in enumerate(loi_ch + [l for k in ket for l in k["loi"]])]
    _wb_sheet(wb, "KIEM_TRA", ["STT", "LOI"], loi_all or [{"STT": "", "LOI": "Không có lỗi"}])
    tep_ks = ks / f"{ten}_SoKiemSoatLoc_{ch['ma_vt']}_{ch['ma_dot']}.xlsx"
    wb.save(str(tep_ks))
    # 3. báo cáo quản lý: chỉ số tổng hợp
    wb = _wb()
    _wb_sheet(wb, "BAO_CAO", ["CHI_SO", "TU_SO", "MAU_SO", "GIA_TRI", "GHI_CHU"], chi_so(so, ket, dm, ch))
    tep_bc = bc / f"{ten}_BaoCaoLoc_{ch['ma_vt']}_{ch['ma_dot']}.xlsx"
    wb.save(str(tep_bc))
    return {"danh_sach_goi": str(tep_goi), "phieu_goi": phieu, "so_kiem_soat": str(tep_ks), "bao_cao": str(tep_bc)}


def mau_ra_soat(ket: list[dict], ch: dict) -> list[dict]:
    """Lấy mẫu ngẫu nhiên trong từng nhóm chưa chuyển gọi để người phụ trách rà soát độc lập (hạt giống ghi lại)."""
    hat = int(ch.get("hat_giong_mau", 20261218))
    so = int(ch.get("so_mau_moi_nhom", 1))
    r = random.Random(hat)
    ra = []
    for t in ("CAN_RA_SOAT", "CHO_BO_SUNG", "CHO_DIEU_KIEN", "LOI_DOC"):
        nhom = sorted([k for k in ket if k["trang_thai"] == t], key=lambda k: k["ma_don"])
        for k in r.sample(nhom, min(so, len(nhom))):
            ra.append({"NHOM": t, "MA_DON": k["ma_don"], "LY_DO_MAY": k["ly_do"], "NGUOI_RA_SOAT": "",
                       "XAC_NHAN_DU_DIEU_KIEN_GOI": "", "GHI_CHU": f"mẫu ngẫu nhiên, hạt giống {hat}"})
    return ra


def chi_so(so: dict, ket: list[dict], dm: dict, ch: dict) -> list[dict]:
    viec = [v for v in so["viec"].values() if v["ma_dot"] == ch["ma_dot"]]
    gio = []
    for v in viec:
        try:
            a = datetime.fromisoformat(v["ngay_nhan"].replace("/", "-")) if v.get("ngay_nhan") else None
            b = datetime.fromisoformat(v["tao_luc"])
            if a:
                gio.append((b - a).total_seconds() / 3600)
        except ValueError:
            pass
    xong = [v for v in viec if v.get("so_van", {}).get("ket_qua") in ("QUA", "CHUA_QUA")]
    qua = [v for v in xong if v["so_van"]["ket_qua"] == "QUA"]
    ds = dm["doi_soat"]
    ra = [{"CHI_SO": "Số tệp / số đơn / số người", "GIA_TRI": f"{ds['so_tep']} / {ds['so_don']} / {ds['so_nguoi']}",
           "GHI_CHU": f"{ds['so_tep_trung']} tệp gửi trùng; {ds['so_tep_khong_doc_duoc']} tệp không đọc được"}]
    ra += [{"CHI_SO": f"Đơn {t}", "TU_SO": sum(1 for k in ket if k["trang_thai"] == t), "MAU_SO": len(ket)} for t in UU_TIEN]
    ra.append({"CHI_SO": "Giờ từ nhận đơn đến sẵn sàng gọi (trung vị)", "MAU_SO": len(gio),
               "GIA_TRI": round(sorted(gio)[len(gio) // 2], 1) if gio else "", "GHI_CHU": "chỉ tính đơn có thời điểm nhận"})
    ra.append({"CHI_SO": "Tỷ lệ qua sơ vấn", "TU_SO": len(qua), "MAU_SO": len(xong),
               "GIA_TRI": f"{len(qua)}/{len(xong)}" if xong else "chưa có sơ vấn hoàn tất",
               "GHI_CHU": "mẫu số = số đã hoàn tất sơ vấn; không suy ra tỷ lệ bỏ sót từ nhóm đã gọi"})
    ra.append({"CHI_SO": "Lượt bàn giao trùng (theo sổ)", "TU_SO": sum(1 for v in viec if sum(1 for x in v.get("lich_su", []) if x["su_kien"] == "TAO_VIEC") > 1),
               "MAU_SO": len(viec), "GHI_CHU": "đối chiếu thêm số dòng trùng khoá ở nơi nhận (lệnh doi-soat)"})
    ra.append({"CHI_SO": "Tỷ lệ hồ sơ người duyệt xác nhận đủ điều kiện trong mẫu chưa chuyển", "GIA_TRI": "chờ kết quả rà soát mẫu",
               "GHI_CHU": "điền ở sheet MAU_RA_SOAT của sổ kiểm soát"})
    return ra


# ---------------------------------------------------------------- lệnh
def doc_tiep_nhan_moi(dm: dict, csv_p: Path | None) -> None:
    """Đọc lại bảng tiếp nhận ngay trước khi xuất: rút đơn, ngừng liên hệ, số điện thoại mới nhất."""
    if not csv_p:
        return
    import tiep_nhan
    with csv_p.open(encoding="utf-8-sig") as f:
        dong = [{k: (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(f)]
    theo_tep = {t["ten_tep"]: t["ma_don"] for t in dm["tep"]}
    don = {d["ma_don"]: d for d in dm["don"]}
    for r in dong:
        ma = r.get("ma_don") or theo_tep.get(r.get("tep", ""))
        if ma not in don:
            continue
        d = don[ma]
        for k in ("rut_don", "ngung_lien_he", "dong_y_xu_ly", "dong_y_ai"):
            if r.get(k, "") != "":
                d[k] = tiep_nhan.bool_(r[k])
        if r.get("dien_thoai"):
            d["dien_thoai"] = tiep_nhan.chuan_dt(r["dien_thoai"])
            d["dien_thoai_hop_le"] = bool(d["dien_thoai"])


def lenh_loc(a) -> int:
    ch, dm = doc(a.cau_hinh), doc(a.danh_muc)
    dg_all = doc(a.danh_gia) if a.danh_gia and Path(a.danh_gia).exists() else {"don": []}
    so = doc(a.so) if Path(a.so).exists() else so_moi()
    ngay = date.fromisoformat(a.ngay) if a.ngay else date.today()
    loi_ch = kiem_cau_hinh(ch)
    pb = dg_all.get("phien_ban_tieu_chi")
    dg = {}
    for x in dg_all.get("don", []):
        dg[x["ma_don"]] = {**x, "_phien_ban": x.get("phien_ban_tieu_chi", pb)}
    kho = kho_chu(dm)
    doc_tiep_nhan_moi(dm, Path(a.tiep_nhan) if a.tiep_nhan else None)  # chạy lại điều kiện ngay trước khi xuất
    ket = [xet_don(d, dg.get(d["ma_don"]), ch, dm, kho, loi_ch, ngay) for d in sorted(dm["don"], key=lambda x: x["ma_don"])]
    loi_ngoai = [f"đánh giá có đơn {m} không có trong danh mục tiếp nhận" for m in set(dg) - {d["ma_don"] for d in dm["don"]}]
    cn = cap_nhat_so(so, ket, ch, dm, ngay)
    tep = ghi_dau_ra(Path(a.ra), ch, dm, ket, so, cn, loi_ch + loi_ngoai, ngay)
    ghi_json(a.so, so)
    tom = {"doi_soat": dm["doi_soat"], "trang_thai": {k["ma_don"]: k["trang_thai"] for k in ket},
           "viec_goi_moi": cn["moi"], "thu_hoi": [x["KHOA"] for x in cn["thu_hoi"]], "cap_nhat_phieu": cn["cap_nhat_phieu"],
           "canh_bao": cn["canh_bao"], "loi": loi_ch + loi_ngoai + [l for k in ket for l in k["loi"]], "tep": tep}
    if not cn["moi"]:
        tom["ly_do_danh_sach_rong"] = ("không có đơn mới đủ điều kiện gọi; " +
                                       ", ".join(f"{t}: {sum(1 for k in ket if k['trang_thai'] == t)}" for t in UU_TIEN))
    ghi_json(Path(a.ra) / "ket_qua_loc.json", {**tom, "chi_tiet": ket})
    print(json.dumps(tom, ensure_ascii=False, indent=1))
    return 2 if tom["loi"] else 0


def trang_thai_noi_nhan(v: dict) -> str:
    """Trạng thái việc mà nơi nhận phải hiển thị: CHO_GOI, DANG_GOI (đã gọi, chưa trao đổi được), XONG_SO_VAN, THU_HOI."""
    if v["trang_thai_ban_giao"] == "THU_HOI":
        return "THU_HOI"
    if v.get("so_van", {}).get("ket_qua"):
        return "XONG_SO_VAN"
    return "DANG_GOI" if v.get("lien_lac") else "CHO_GOI"


def can_dong_bo(so: dict, theo: dict | None = None) -> list[dict]:
    """Dòng cần ghi mới (việc chờ bàn giao chưa có ở nơi nhận) hoặc cập nhật (trạng thái ở nơi nhận khác sổ)."""
    theo = theo or {}
    ra = []
    for v in so["viec"].values():
        rs = theo.get(v["khoa"], [])
        muon = trang_thai_noi_nhan(v)
        if v["trang_thai_ban_giao"] == "CHO_BAN_GIAO" and not rs:
            ra.append({"KHOA": v["khoa"], "MA_DON": v["ma_don"], "MA_UV": v["ma_uv"], "MA_VT": v["ma_vt"], "MA_DOT": v["ma_dot"],
                       "HR": v["hr"], "HAN_GOI": v.get("han_goi") or "", "TRANG_THAI": "CHO_GOI", "CAP_NHAT_LUC": bay_gio()})
        elif v["trang_thai_ban_giao"] == "THU_HOI" and v.get("can_dong_bo") and not rs:
            continue  # nơi nhận chưa từng có dòng này: không cần gỡ
        elif rs and any(r.get("TRANG_THAI") != muon for r in rs) and (v["trang_thai_ban_giao"] != "THU_HOI" or v.get("can_dong_bo")):
            ra.append({"KHOA": v["khoa"], "TRANG_THAI": muon, "CAP_NHAT_LUC": bay_gio(), "_cap_nhat": True})
    return ra


def doi_soat(so: dict, noi_nhan: dict) -> dict:
    """Đối soát khoá với nơi nhận: xác nhận việc nơi nhận đã lưu, trả các dòng còn phải ghi hoặc cập nhật."""
    theo: dict[str, list] = {}
    for r in noi_nhan.get("dong", []):
        theo.setdefault(r.get("KHOA"), []).append(r)
    xac_nhan = []
    for v in so["viec"].values():
        rs = theo.get(v["khoa"], [])
        if v["trang_thai_ban_giao"] == "CHO_BAN_GIAO" and rs:
            v["trang_thai_ban_giao"], v["xac_nhan_luc"] = "DA_BAN_GIAO", bay_gio()
            ls(v, "DA_BAN_GIAO", "nơi nhận đã có dòng khoá này")
            xac_nhan.append(v["khoa"])
        elif v["trang_thai_ban_giao"] == "THU_HOI" and v.get("can_dong_bo") and (not rs or all(r.get("TRANG_THAI") == "THU_HOI" for r in rs)):
            v["can_dong_bo"] = False
            ls(v, "DA_GO_O_NOI_NHAN", "nơi nhận đã ghi THU_HOI" if rs else "nơi nhận không có dòng này")
            xac_nhan.append(v["khoa"])
    con = can_dong_bo(so, theo)
    trung = {k: len(r) for k, r in theo.items() if len(r) > 1}
    so["nhat_ky"].append({"luc": bay_gio(), "lenh": "doi_soat", "xac_nhan": len(xac_nhan), "con": len(con), "trung": len(trung)})
    return {"xac_nhan": xac_nhan, "con_phai_ghi": con, "khoa_trung_o_noi_nhan": trung}


def lenh_doi_soat(a) -> int:
    so, nn = doc(a.so), doc(a.noi_nhan) if Path(a.noi_nhan).exists() else {"dong": []}
    kq = doi_soat(so, nn)
    ghi_json(a.so, so)
    print(json.dumps(kq, ensure_ascii=False, indent=1))
    return 0


def lenh_day(a) -> int:
    """MÔ PHỎNG nơi nhận để thử: ghi dòng còn thiếu (không ghi lại khoá đã có), đọc lại để xác nhận."""
    so = doc(a.so)
    p = Path(a.noi_nhan)
    nn = doc(p) if p.exists() else {"dong": []}
    truoc = doi_soat(so, nn)  # đối soát khoá trước khi thử ghi
    for r in truoc["con_phai_ghi"]:
        if r.get("_cap_nhat"):
            for x in nn["dong"]:
                if x.get("KHOA") == r["KHOA"]:
                    x["TRANG_THAI"], x["CAP_NHAT_LUC"] = r["TRANG_THAI"], r["CAP_NHAT_LUC"]
        elif not any(x.get("KHOA") == r["KHOA"] for x in nn["dong"]):
            nn["dong"].append(r)
    ghi_json(p, nn)
    if a.loi_sau_khi_luu:
        ghi_json(a.so, so)
        print(json.dumps({"loi": "MAT_KET_NOI sau khi nơi nhận đã lưu; sổ chưa ghi DA_BAN_GIAO. Chạy doi-soat trước khi thử lại.",
                          "da_xac_nhan_truoc": truoc["xac_nhan"]}, ensure_ascii=False))
        return 3
    sau = doi_soat(so, doc(p))
    ghi_json(a.so, so)
    print(json.dumps({"xac_nhan": truoc["xac_nhan"] + sau["xac_nhan"], "con_phai_ghi": sau["con_phai_ghi"],
                      "khoa_trung_o_noi_nhan": sau["khoa_trung_o_noi_nhan"]}, ensure_ascii=False, indent=1))
    return 0


def lenh_ket_qua(a) -> int:
    """Ghi kết quả liên lạc (tách khỏi đánh giá sơ vấn); đơn qua sơ vấn thì lập phiếu bàn giao chuyên môn."""
    import van_ban
    so, ch, dm = doc(a.so), doc(a.cau_hinh), doc(a.danh_muc)
    dg_all = doc(a.danh_gia) if a.danh_gia and Path(a.danh_gia).exists() else {"don": []}
    dg = {x["ma_don"]: x for x in dg_all.get("don", [])}
    ra = Path(a.ra) / "CHUYEN_MON"
    ra.mkdir(parents=True, exist_ok=True)
    with Path(a.ket_qua).open(encoding="utf-8-sig") as f:
        dong = [{k: (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(f)]
    loi, mo, phieu, cho_quyet = [], [], [], []
    for r in dong:
        khoa = f"{r.get('ma_don')}|{VONG}"
        v = so["viec"].get(khoa)
        if not v:
            loi.append(f"{r.get('ma_don')}: không có việc gọi ở vòng sơ vấn")
            continue
        if v["trang_thai_ban_giao"] != "DA_BAN_GIAO":
            loi.append(f"{khoa}: việc đang {v['trang_thai_ban_giao']}, chỉ ghi kết quả cho việc đã bàn giao")
            continue
        if r.get("nguoi_ghi") != v["hr"]:
            loi.append(f"{khoa}: người ghi '{r.get('nguoi_ghi')}' không phải HR phụ trách '{v['hr']}'")
            continue
        ll, kq = r.get("lien_lac", ""), r.get("ket_qua_so_van", "")
        if ll not in LIEN_LAC:
            loi.append(f"{khoa}: lien_lac phải là một trong {sorted(LIEN_LAC)}")
            continue
        if ll != "DA_TRAO_DOI" and kq:
            loi.append(f"{khoa}: chưa trao đổi được thì không ghi đánh giá sơ vấn (tách kết quả liên lạc khỏi đánh giá)")
            continue
        if kq and kq not in SO_VAN_KQ:
            loi.append(f"{khoa}: ket_qua_so_van phải là một trong {sorted(SO_VAN_KQ)}")
            continue
        cu = v.get("so_van", {}).get("ket_qua")
        if cu and kq and cu != kq and not r.get("ly_do_sua"):
            loi.append(f"{khoa}: đã có kết quả {cu}; muốn đổi phải ghi ly_do_sua")
            continue
        for p in quet(" ".join([r.get("bang_chung_moi", ""), r.get("ghi_chu", "")])):
            loi.append(f"{khoa}: ghi chép có dấu hiệu phân biệt đối xử ({p['nhom']}: '{p['cum_tu']}'), bỏ khỏi hồ sơ")
        v["lien_lac"].append({"luc": r.get("thoi_diem") or bay_gio(), "ket_qua": ll, "hen_luc": r.get("hen_luc", ""), "nguoi": r["nguoi_ghi"]})
        ls(v, "LIEN_LAC", ll + (f" hẹn {r['hen_luc']}" if r.get("hen_luc") else ""))
        if ll in ("KHONG_NGHE_MAY", "HEN_GOI_LAI", "SAI_SO"):
            mo.append({"KHOA": khoa, "VIEC_MO": "gọi lại" if ll != "SAI_SO" else "xin số đúng (CHO_BO_SUNG)", "HEN": r.get("hen_luc", "")})
            continue
        if ll == "UNG_VIEN_DUNG":
            v["so_van"] = {"ket_qua": "UNG_VIEN_DUNG", "luc": bay_gio()}
            ls(v, "UNG_VIEN_DUNG", "ghi ngung_lien_he vào bảng tiếp nhận rồi chạy lại loc")
            continue
        if not kq:
            mo.append({"KHOA": khoa, "VIEC_MO": "đã trao đổi, chưa ghi đánh giá sơ vấn", "HEN": ""})
            continue
        if cu and cu != kq:
            ls(v, "SUA_KET_QUA", f"{cu} → {kq}: {r['ly_do_sua']}")
        v["so_van"] = {"ket_qua": kq, "bang_chung_moi": r.get("bang_chung_moi", ""), "ky_vong": r.get("ky_vong_thu_nhap", ""),
                       "ngay_nhan_viec": r.get("ngay_nhan_viec", ""), "luc": r.get("thoi_diem") or bay_gio(), "nguoi": r["nguoi_ghi"]}
        ls(v, "SO_VAN", kq)
        if kq == "QUA":
            tp = f"BanGiaoChuyenMon_{v['ma_don']}.docx"
            van_ban.chuyen(phieu_chuyen_mon_md(v, ch, dg.get(v["ma_don"]), r), ra / tp)
            phieu.append(tp)
        else:
            cho_quyet.append({"KHOA": khoa, "KET_QUA_HR": kq, "NGUOI_QUYET": ch.get("nguoi_quyet_loai", "HCNS"),
                              "GHI_CHU": "AI không tự loại; người có thẩm quyền quyết"})
    # việc còn mở: chỉ giữ việc mà lần liên lạc cuối cùng vẫn chưa trao đổi được
    mo = [m for m in mo if (so["viec"][m["KHOA"]].get("lien_lac") or [{}])[-1].get("ket_qua") in ("KHONG_NGHE_MAY", "HEN_GOI_LAI", "SAI_SO")
          or (m["VIEC_MO"].startswith("đã trao đổi") and not so["viec"][m["KHOA"]].get("so_van"))]
    so["nhat_ky"].append({"luc": bay_gio(), "lenh": "ket_qua", "so_dong": len(dong), "loi": len(loi)})
    ghi_json(a.so, so)
    print(json.dumps({"phieu_ban_giao_chuyen_mon": phieu, "viec_dang_mo": mo, "cho_nguoi_quyet": cho_quyet, "loi": loi,
                      "can_cap_nhat_noi_nhan": "chạy doi-soat để cập nhật trạng thái ở DL16 › SO_VAN (DANG_GOI, XONG_SO_VAN)"},
                     ensure_ascii=False, indent=1))
    return 2 if loi else 0


def phieu_chuyen_mon_md(v: dict, ch: dict, dg: dict | None, r: dict) -> str:
    ds = [f"# Phiếu bàn giao phỏng vấn chuyên môn · {v['ma_don']} · {ch.get('ten_vi_tri', ch['ma_vt'])}",
          f"Đơn vị: {ch['don_vi']} · Đợt: {v['ma_dot']} · HR sơ vấn: {v['hr']} · Tiêu chí: {v['phien_ban_tieu_chi']}",
          "## 1. Đã có bằng chứng ở vòng CV"]
    for x in (dg or {}).get("tieu_chi", []):
        ds.append(f"- {x.get('ma')}: {x.get('ket_qua')}" + (f" · {x.get('dien_giai')}" if x.get("dien_giai") else ""))
    ds += ["## 2. Đã xác minh ở sơ vấn (HR ghi)", f"- Bằng chứng mới: {r.get('bang_chung_moi') or '(không ghi)'}",
           f"- Kỳ vọng thu nhập: {r.get('ky_vong_thu_nhap') or '(không ghi)'}" + ("" if "ghi nhận" in (r.get("ky_vong_thu_nhap") or "") else " (chỉ ghi nhận)"),
           f"- Ngày có thể nhận việc: {r.get('ngay_nhan_viec') or '(không ghi)'}",
           "## 3. Cần đánh giá ở phỏng vấn chuyên môn"]
    cm = [x for x in ch["tieu_chi"]["danh_sach"] if x.get("vong") == "CHUYEN_MON"]
    ds += [f"- {x['ma']}: {x['mo_ta']}" for x in cm] or ["- Theo bộ câu phỏng vấn và năng lực của vị trí (DL11 › PHONG_VAN, NANG_LUC)"]
    ds += ["- Không suy từ câu chữ CV ra độ chính xác nghiệp vụ, thái độ hay tính cách: đánh giá bằng câu hỏi hoặc bài thực hành.",
           "## 4. Bước kế", "- `hr-to-chuc-phong-van` soạn bộ câu, phiếu chấm độc lập. Người có thẩm quyền quyết mời phỏng vấn."]
    return "\n".join(ds)


# ---------------------------------------------------------------- việc C: nhận kết quả loc-cv-…
DOI_KQ = {"Đáp ứng": "Đạt", "Chưa đáp ứng": "Có bằng chứng chưa đạt", "Chưa xác định": "Chưa đủ bằng chứng"}


def trich_tu_chuoi(s: str, ma_tep: str) -> list[dict]:
    """Tách câu trích từ chuỗi bằng chứng kiểu loc-cv: 'Tr. 1: "câu 1", "câu 2"; tr. 2: "câu 3".' hoặc '"câu" (tr. 2)'."""
    ra, trang = [], None
    for m in re.finditer(r'(?:[Tt]r\.\s*(\d+)(?:\s*[–-]\s*\d+)?\s*:)|[“"]([^”"]+)[”"](?:\s*\(tr\.\s*(\d+)\))?', s or ""):
        if m.group(1):
            trang = int(m.group(1))
            continue
        t = max(m.group(2).split("…"), key=len).strip()
        ra.append({"trich": t, "tep": ma_tep, "trang": int(m.group(3)) if m.group(3) else trang})
    return ra


def trich_tu_giai_doan(giai_doan: list[str], trang: list[str], ma_tep: str) -> list[dict]:
    """Dòng CV chứa mốc bắt đầu của từng giai đoạn. loc-cv chỉ ghi số tháng ở điều kiện kinh nghiệm, không kèm câu trích."""
    ra = []
    for g in giai_doan:
        m = re.search(r"0?(\d{1,2})/(\d{4})", str(g))
        tim = re.compile(rf"(?<!\d)0?{m.group(1)}\s*/\s*{m.group(2)}(?!\d)") if m else None
        for i, chu in enumerate(trang):
            d = next((x.strip() for x in chu.splitlines() if tim and tim.search(x)), "")
            if d:
                ra.append({"trich": d, "tep": ma_tep, "trang": i + 1})
                break
    return ra


def tu_loc_cv(kq: dict, dm: dict, phien_ban: str) -> tuple[dict, list[str]]:
    ten_ma = {t["ten_tep"]: t["ma_tep"] for t in dm["tep"]}
    trang = {t["ma_tep"]: t.get("trang") or [] for t in dm["tep"]}
    tep_don = {t["ma_tep"]: t["ma_don"] for t in dm["tep"]}
    ra, loi = {"phien_ban_tieu_chi": phien_ban, "nguon": f"ket_qua.json của loc-cv ({kq.get('bieu_mau_id', '')})", "don": []}, []
    for uv in kq.get("ung_vien", []):
        ma_tep = ten_ma.get(uv.get("tep_goc", "")) or ten_ma.get(uv.get("tep", ""))
        if not ma_tep:
            loi.append(f"{uv.get('ma')}: tệp '{uv.get('tep_goc') or uv.get('tep')}' không có trong danh mục tiếp nhận")
            continue
        d = {"ma_don": tep_don[ma_tep], "tep_danh_gia": ma_tep, "cau_hoi_rieng": list(uv.get("cau_hoi", []))[:3],
             "ket_qua_doc": "KHONG_DOC_DUOC" if uv.get("trang_thai_du_lieu") == "Chưa thể chấm" else "DOC_DUOC",
             "ghi_chu": f"chuyển từ {uv.get('ma')} (loc-cv), không chấm lại", "tieu_chi": [], "diem": []}
        for k in uv.get("dieu_kien", []):
            x = {"ma": k["ma"], "ket_qua": DOI_KQ.get(k.get("trang_thai"), "Chưa đủ bằng chứng"),
                 "bang_chung": trich_tu_chuoi(k.get("can_cu", ""), ma_tep), "dien_giai": k.get("can_cu", ""),
                 "da_tra": k.get("can_cu", "") or "theo kết quả loc-cv"}
            if k.get("giai_doan") is not None:
                x["giai_doan"] = k["giai_doan"]
                x["bang_chung"] = x["bang_chung"] or trich_tu_giai_doan(k["giai_doan"], trang[ma_tep], ma_tep)
            d["tieu_chi"].append(x)
        for t in uv.get("tieu_chi", []):
            so = re.sub(r"\D", "", str(t.get("ma", "")))
            d["diem"].append({"stt": int(so or 0), "diem": t.get("diem"), "thieu_thong_tin": t.get("diem") is None,
                              "bang_chung": trich_tu_chuoi(t.get("bang_chung", ""), ma_tep)})
        ra["don"].append(d)
    return ra, loi


def lenh_tu_loc_cv(a) -> int:
    dg, loi = tu_loc_cv(doc(a.ket_qua), doc(a.danh_muc), doc(a.cau_hinh)["tieu_chi"]["phien_ban"])
    ghi_json(a.ra, dg)
    print(json.dumps({"ra": a.ra, "so_don": len(dg["don"]), "loi": loi}, ensure_ascii=False, indent=1))
    return 2 if loi else 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="lenh", required=True)
    l = sub.add_parser("loc")
    for k in ("cau_hinh", "danh_muc", "so", "ra"):
        l.add_argument("--" + k.replace("_", "-"), required=True)
    for k in ("danh_gia", "tiep_nhan", "ngay"):
        l.add_argument("--" + k.replace("_", "-"), default="")
    d = sub.add_parser("doi-soat")
    d.add_argument("--so", required=True)
    d.add_argument("--noi-nhan", required=True)
    y = sub.add_parser("day")
    y.add_argument("--so", required=True)
    y.add_argument("--noi-nhan", required=True)
    y.add_argument("--loi-sau-khi-luu", action="store_true")
    k = sub.add_parser("ket-qua")
    for x in ("so", "ket_qua", "cau_hinh", "danh_muc", "ra"):
        k.add_argument("--" + x.replace("_", "-"), required=True)
    k.add_argument("--danh-gia", default="")
    t = sub.add_parser("tu-loc-cv")
    for x in ("ket_qua", "danh_muc", "cau_hinh", "ra"):
        t.add_argument("--" + x.replace("_", "-"), required=True)
    a = p.parse_args(argv)
    return {"loc": lenh_loc, "doi-soat": lenh_doi_soat, "day": lenh_day, "ket-qua": lenh_ket_qua,
            "tu-loc-cv": lenh_tu_loc_cv}[a.lenh](a)


if __name__ == "__main__":
    sys.exit(main())
