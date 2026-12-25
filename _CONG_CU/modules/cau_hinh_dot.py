"""Skill 15: dựng cấu hình đợt lọc từ DL11 (bộ tuyển dụng đã duyệt) và DL08 (ngưỡng điểm CV).

Không đặt tiêu chí, trọng số hay ngưỡng trong mã: mọi giá trị đọc từ bảng tính, ghi kèm vị trí nguồn.
Ánh xạ (references/cau-hinh-dot.md của Skill 15):
- DL11 › DIEU_KIEN_KO, mã KOx  → tiêu chí vòng CV, BAT_BUOC, khi thiếu bằng chứng thì XAC_MINH_SO_VAN
  (DL11 › QUY_TAC_CHUNG: hồ sơ "Chưa xác định" được gọi sơ vấn để làm rõ, không loại vì CV sơ sài).
- DL11 › DIEU_KIEN_KO, mã "–"  → điểm xác minh khi sơ vấn.
- DL11 › TIEU_CHI_CV           → quy tắc chấm (tổng 100); ngưỡng gọi lấy từ VI_TRI › NGUONG_BUOC_1 (dải có chữ "sơ vấn").
- DL11 › SO_VAN                → câu hỏi chung của vị trí, nguyên văn.
Bộ tiêu chí ĐÃ DUYỆT chỉ khi mọi dòng dùng tới và DL08 › CS-TUYEN-NGUONG-CV đều ĐÃ DUYỆT.

Dùng: python cau_hinh_dot.py --dl11 <thư mục CSV> --ma-vt VT32 --phap-nhan BAOBI --don-vi BAOBI-HN --ma-dot <mã>
        --hr <mã HR gọi> [--trang-thai-dot MO] [--han-goi 2] [--tuan T2-T7] [--nguoi-xu-ly <mã>] [--ten-cong-ty <tên DL01>] --ra cau_hinh.json
Thư mục CSV gồm DL11_VI_TRI.csv, DL11_DIEU_KIEN_KO.csv, DL11_TIEU_CHI_CV.csv, DL11_SO_VAN.csv, DL08_CHINH_SACH.csv
(mỗi tệp một trang tính, chép từ Google Sheets). Mã thoát 2 khi có lỗi.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

DON_VI = {"MAY-HN": ("MAY", "HN"), "MAY-HCM": ("MAY", "HCM"), "BAOBI-HN": ("BAOBI", "HN")}


def doc_csv(p: Path) -> list[dict]:
    if not p.exists():
        return []
    with p.open(encoding="utf-8-sig") as f:
        return [{k: (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(f)]


def nguong_goi(s: str) -> int | None:
    """Ngưỡng thấp nhất của các dải có chữ 'sơ vấn' trong NGUONG_BUOC_1. None nếu không đọc được."""
    ds = []
    for a, b, mo_ta in re.findall(r"(\d+)\s*[–-]\s*(\d+)\s*(?:điểm)?\s*:\s*([^|]+)", s or ""):
        if "sơ vấn" in mo_ta.lower():
            ds.append(int(a))
    return min(ds) if ds else None


def thang(s: str) -> int | None:
    """Số tháng kinh nghiệm tối thiểu ghi trong điều kiện ("Từ 1 năm làm kho" → 12); None nếu điều kiện không nói kinh nghiệm."""
    if re.search(r"(?i)thử việc|tối đa", s):
        return None
    m = re.search(r"(\d+)\s*(năm|tháng)", s)
    if not m or not re.search(r"(?i)kinh nghiệm|làm|bán", s):
        return None
    return int(m.group(1)) * (12 if m.group(2) == "năm" else 1)


def dung(a) -> tuple[dict, list[str]]:
    g = Path(a.dl11)
    loi = []
    vt = [r for r in doc_csv(g / "DL11_VI_TRI.csv") if r.get("MA_VT") == a.ma_vt]
    if not vt:
        return {}, [f"DL11 › VI_TRI không có {a.ma_vt}"]
    vt = vt[0]
    if a.don_vi not in DON_VI:
        loi.append(f"đơn vị '{a.don_vi}' không hợp lệ: dùng MAY-HN, MAY-HCM hoặc BAOBI-HN")
    else:
        pn, cn = DON_VI[a.don_vi]
        if pn != a.phap_nhan:
            loi.append(f"đơn vị {a.don_vi} không thuộc pháp nhân {a.phap_nhan}")
        if vt.get("MANG") not in ("CHUNG", a.phap_nhan):
            loi.append(f"{a.ma_vt} thuộc mảng {vt.get('MANG')}, không phải {a.phap_nhan}")
        noi = vt.get("NOI_LAM", "")
        co_hcm = bool(re.search(r"(?i)hcm|hồ chí minh", noi))
        # Vị trí ở Hà Nội "quản lý cả TP.HCM" hoặc "phạm vi HN và TP.HCM" vẫn tuyển cho Hà Nội; chỉ chặn khi nơi làm không có chi nhánh của đợt.
        co_hn = bool(re.search(r"(?i)hà nội|\bHN\b|thường tín|tam trinh", noi)) or not co_hcm
        if not (co_hcm if cn == "HCM" else co_hn):
            loi.append(f"nơi làm của {a.ma_vt} là '{vt.get('NOI_LAM')}', không khớp đơn vị {a.don_vi}: sai chi nhánh")
    ko = [r for r in doc_csv(g / "DL11_DIEU_KIEN_KO.csv") if r.get("MA_VT") == a.ma_vt]
    tc = [r for r in doc_csv(g / "DL11_TIEU_CHI_CV.csv") if r.get("MA_VT") == a.ma_vt]
    sv = [r for r in doc_csv(g / "DL11_SO_VAN.csv") if r.get("MA_VT") == a.ma_vt]
    cs = {r.get("MA_CS"): r for r in doc_csv(g / "DL08_CHINH_SACH.csv")}
    ng = cs.get("CS-TUYEN-NGUONG-CV", {})
    if not tc:
        loi.append(f"DL11 › TIEU_CHI_CV không có dòng của {a.ma_vt}: chuyển hr-lap-tieu-chi-tuyen")
    danh_sach = []
    for r in ko:
        if r.get("MA") and r["MA"] not in ("–", "-"):
            danh_sach.append({"ma": r["MA"], "ten_ngan": r["DIEU_KIEN"][:60], "mo_ta": r["DIEU_KIEN"], "vong": "CV", "muc": "BAT_BUOC",
                              "khi_thieu": "XAC_MINH_SO_VAN", "nguong_thang": thang(r["DIEU_KIEN"]),
                              "bang_chung_chap_nhan": "CV hoặc câu trả lời ứng tuyển nêu rõ; lời tự khai ghi là tự khai",
                              "tuong_duong": "", "cau_hoi": r.get("CAU_HOI_GOI_Y", ""),
                              "nguon": f"DL11 › DIEU_KIEN_KO › {a.ma_vt} {r['MA']}", "trang_thai": r.get("TRANG_THAI")})
        else:
            danh_sach.append({"ma": f"XM-{len(danh_sach) + 1}", "ten_ngan": r["DIEU_KIEN"], "mo_ta": r["DIEU_KIEN"], "vong": "SO_VAN",
                              "muc": "XAC_MINH", "cau_hoi": r.get("CAU_HOI_GOI_Y", ""),
                              "nguon": f"DL11 › DIEU_KIEN_KO › {a.ma_vt} –", "trang_thai": r.get("TRANG_THAI")})
    for x in danh_sach:
        if x.get("nguong_thang") is None:
            x.pop("nguong_thang", None)
    ng_goi = nguong_goi(vt.get("NGUONG_BUOC_1", ""))
    if tc and ng_goi is None:
        loi.append("không đọc được ngưỡng gọi sơ vấn ở DL11 › VI_TRI › NGUONG_BUOC_1: hỏi HCNS, không tự đặt")
    dong_dung = [vt] + ko + tc + sv
    duyet = all(r.get("TRANG_THAI") == "ĐÃ DUYỆT" for r in dong_dung) and ng.get("TRANG_THAI") == "ĐÃ DUYỆT"
    van_tay = hashlib.sha256(json.dumps(dong_dung, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:8]
    ch = {
        "ma_dot": a.ma_dot, "phap_nhan": a.phap_nhan, "don_vi": a.don_vi, "ma_vt": a.ma_vt, "ten_vi_tri": vt.get("TEN_VI_TRI"),
        "ten_cong_ty": a.ten_cong_ty, "trang_thai_dot": a.trang_thai_dot, "hr_phu_trach": a.hr, "nguoi_xu_ly_ngoai_le": a.nguoi_xu_ly or a.hr,
        "han_goi_ngay_lam_viec": a.han_goi, "tuan_lam_viec": a.tuan,
        "tieu_chi": {"phien_ban": f"DL11-{a.ma_vt}-{vt.get('NGAY_CAP_NHAT', '')}-{van_tay}",
                     "trang_thai": "ĐÃ DUYỆT" if duyet else "CHỜ DUYỆT",
                     "nguoi_duyet": ng.get("NGUOI_DUYET", ""), "ngay_duyet": ng.get("HIEU_LUC", ""),
                     "can_cu_duyet": ng.get("VAN_BAN_CAN_CU", ""), "danh_sach": danh_sach},
        "cham_diem": {"ap_dung": bool(tc), "trang_thai": "ĐÃ DUYỆT" if duyet else "CHỜ DUYỆT", "nguong_goi": ng_goi,
                      "nguon": "DL11 › VI_TRI › NGUONG_BUOC_1; DL08 › CS-TUYEN-NGUONG-CV",
                      "tieu_chi": [{"stt": int(r["STT"]), "ten": r["NHOM_TIEU_CHI"].split("\n")[0], "toi_da": float(r["TOI_DA"]),
                                    "dai_diem": r.get("DAI_DIEM", ""), "dau_hieu": r.get("DAU_HIEU_TREN_CV", ""),
                                    "nguon": f"DL11 › TIEU_CHI_CV › {a.ma_vt} {r['STT']}"} for r in tc]},
        "cau_hoi_chung": [{"ma": r["MA"], "cau": r["CAU_HOI"], "dau_hieu_tot": r.get("DAT", ""), "can_luu_y": r.get("LUU_Y", ""),
                           "nguon": f"DL11 › SO_VAN › {a.ma_vt} {r['MA']}"} for r in sv],
        "nguon": "DL11 (VI_TRI, DIEU_KIEN_KO, TIEU_CHI_CV, SO_VAN), DL08 › CS-TUYEN-NGUONG-CV",
    }
    if not duyet:
        loi.append("có dòng chưa ĐÃ DUYỆT: bộ tiêu chí là CHỜ DUYỆT, chưa chấm CV thật")
    return ch, loi


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    for k in ("dl11", "ma_vt", "phap_nhan", "don_vi", "ma_dot", "hr", "ra"):
        p.add_argument("--" + k.replace("_", "-"), required=True)
    p.add_argument("--trang-thai-dot", default="MO")
    p.add_argument("--han-goi", type=int, default=None)
    p.add_argument("--tuan", default="T2-T7")
    p.add_argument("--nguoi-xu-ly", default="")
    p.add_argument("--ten-cong-ty", default="", help="tên pháp nhân theo DL01, dùng ở lời mở đầu phiếu gọi")
    a = p.parse_args(argv)
    ch, loi = dung(a)
    if ch:
        sys.path.insert(0, str(Path(__file__).parent))
        from ban_giao_so_van import kiem_cau_hinh
        loi += kiem_cau_hinh(ch)
        Path(a.ra).write_text(json.dumps(ch, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"ra": a.ra, "phien_ban": ch.get("tieu_chi", {}).get("phien_ban"),
                      "trang_thai_tieu_chi": ch.get("tieu_chi", {}).get("trang_thai"),
                      "nguong_goi": (ch.get("cham_diem") or {}).get("nguong_goi"), "loi": loi}, ensure_ascii=False, indent=1))
    return 2 if loi else 0


if __name__ == "__main__":
    sys.exit(main())
