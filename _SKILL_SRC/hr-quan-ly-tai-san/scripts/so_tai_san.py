"""Skill 48 hr-quan-ly-tai-san: kiểm sổ DL30 (TAI_SAN, QUYEN), lập danh sách thu hồi khi nghỉ hoặc đổi việc, đối chiếu kiểm kê.

Cột TAI_SAN: MA_TS, PHAP_NHAN, LOAI, MO_TA, SO_MAY, GIA_TRI, NGUOI_GIU, NGAY_CAP, NOI_DE, TINH_TRANG, PHIEU_CAP, NGAY_THU, PHIEU_THU, GHI_CHU
Cột QUYEN:   MA_NS, PHAP_NHAN, HE_THONG, MUC, TAI_KHOAN_CHUNG, NGAY_YEU_CAU, NGAY_CAP, NGAY_XAC_MINH, BANG_CHUNG_CAP, NGAY_THU, BANG_CHUNG_THU, GHI_CHU
Lệnh:
  kiem     --tai-san <ts.csv> --quyen <q.csv>
  thu-hoi  --ma-ns <mã> --ngay-cuoi dd/mm/yyyy --hom-nay dd/mm/yyyy --tai-san <ts.csv> --quyen <q.csv> [--ly-do nghi|doi-viec]
  ma-moi   --tai-san <ts.csv> --phap-nhan MAY|BAOBI --loai "Máy tính"
  kiem-ke  --tai-san <ts.csv> --thuc-te <tt.csv: MA_TS, NGUOI_GIU, NOI_DE, TINH_TRANG> [--ra <bien_ban.xlsx>]
Tệp nhận CSV, XLSX hoặc JSON get_values. In JSON, không tự ghi sổ. Không bao giờ in nội dung nghi là mật khẩu.
Mã thoát: 0 sạch; 1 có việc phải làm; 2 có lỗi nghiêm trọng (mật khẩu trong sổ, quyền còn mở sau ngày cuối).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ngay_lam_viec import doc_ngay  # noqa: E402
from quet_han import doc_bang  # noqa: E402

COT_TS = ["MA_TS", "PHAP_NHAN", "LOAI", "MO_TA", "SO_MAY", "GIA_TRI", "NGUOI_GIU", "NGAY_CAP", "NOI_DE", "TINH_TRANG", "PHIEU_CAP", "NGAY_THU",
          "PHIEU_THU", "GHI_CHU"]
COT_Q = ["MA_NS", "PHAP_NHAN", "HE_THONG", "MUC", "TAI_KHOAN_CHUNG", "NGAY_YEU_CAU", "NGAY_CAP", "NGAY_XAC_MINH", "BANG_CHUNG_CAP", "NGAY_THU",
         "BANG_CHUNG_THU", "GHI_CHU"]
MAT_KHAU = re.compile(r"(mật khẩu|mat khau|password|passwd|\bpass\b|\bmk\b|\bpw\b)\s*(là|:|=|-)\s*\S+", re.I)
KHO = {"", "KHO", "CHƯA CẤP", "TRỐNG", "-"}


def ma(s: str) -> str:
    return (s or "").strip().upper()


def dang_giu(r: dict) -> bool:
    return ma(r.get("NGUOI_GIU")) not in KHO and not r.get("NGAY_THU")


def con_mo(r: dict) -> bool:
    """Quyền còn mở khi chưa ghi ngày thu. Thiếu ngày cấp KHÔNG có nghĩa là chưa cấp: vẫn phải khoá khi người đó nghỉ."""
    return bool(r.get("HE_THONG")) and not r.get("NGAY_THU")


def chua_ro_nguoi(r: dict) -> bool:
    return bool(re.search(r"CHƯA (MÃ|RÕ|XÁC ĐỊNH)|KHÔNG RÕ|\?", ma(r.get("NGUOI_GIU"))))


def canh_bao_so(ts: list[dict], q: list[dict], da_nghi: set[str] | None = None) -> list[str]:
    """Các chỗ sổ không đủ để kết luận "sạch": người giữ không rõ hoặc đã nghỉ, quá hạn trả, thiếu số máy, quyền không rõ người."""
    ra, da_nghi = [], {ma(x) for x in (da_nghi or set())}
    giu = [r for r in ts if dang_giu(r)]
    for ten, ds in (("chưa rõ ai đang giữ", [r for r in giu if chua_ro_nguoi(r)]),
                    ("người giữ đã nghỉ việc", [r for r in giu if ma(r.get("NGUOI_GIU")) in da_nghi]),
                    ("ghi quá hạn trả", [r for r in giu if re.search(r"quá hạn trả|quá hạn", f"{r.get('GHI_CHU', '')} {r.get('TINH_TRANG', '')}", re.I)]),
                    ("thiếu số máy", [r for r in ts if not r.get("SO_MAY")])):
        if ds:
            ra.append(f"{len(ds)}/{len(ts)} món {ten}: " + ", ".join(r.get("MA_TS") or "(chưa có mã)" for r in ds))
    mo = [r for r in q if con_mo(r)]
    for ten, cot in (("không ghi người dùng (MA_NS), nên không thu hồi theo người được", "MA_NS"), ("không ghi ngày cấp", "NGAY_CAP")):
        n = sum(not r.get(cot) for r in mo)
        if n:
            ra.append(f"{n}/{len(mo)} quyền đang mở {ten}")
    n = [r.get("HE_THONG") for r in mo if ma(r.get("MA_NS")) in da_nghi and r.get("MA_NS")]
    if n:
        ra.append(f"{len(n)} quyền còn mở của người đã nghỉ: " + ", ".join(n))
    return ra


def kiem(ts: list[dict], q: list[dict], da_nghi: set[str] | None = None) -> dict:
    loi, viec = [], []
    canh_bao = canh_bao_so(ts, q, da_nghi)
    thay_ma, thay_may = {}, {}
    for r in ts:
        m = r.get("MA_TS", "")
        if not m:
            viec.append(f"Một dòng tài sản ({r.get('MO_TA', '')[:40]}) chưa có mã: chụp ảnh, cấp mã nội bộ")
        elif m in thay_ma:
            loi.append(f"Mã {m} có hai dòng: mỗi tài sản chỉ một dòng, một người giữ")
        thay_ma[m] = 1
        sm = ma(r.get("SO_MAY"))
        if sm and sm not in ("KHÔNG CÓ", "CHƯA CÓ"):
            if sm in thay_may:
                loi.append(f"Số máy của {m} trùng với {thay_may[sm]}")
            thay_may[sm] = m
        if dang_giu(r):
            if len([x for x in re.split(r"[,;/&]| và ", r["NGUOI_GIU"]) if x.strip()]) > 1:
                loi.append(f"{m} ghi nhiều người giữ: chốt một người")
            if not r.get("PHIEU_CAP"):
                viec.append(f"{m} đã giao cho {r['NGUOI_GIU']} nhưng chưa có phiếu cấp có chữ ký")
        if r.get("NGAY_THU") and not r.get("PHIEU_THU"):
            viec.append(f"{m} ghi đã thu nhưng chưa có phiếu thu hồi")
    for r in q:
        ten = f"{r.get('MA_NS', '')} – {r.get('HE_THONG', '')}"
        if r.get("NGAY_CAP") and not (r.get("NGAY_XAC_MINH") and r.get("BANG_CHUNG_CAP")):
            viec.append(f"{ten}: đã cấp nhưng chưa xác minh (cần ảnh màn hình hoặc nhật ký hệ thống)")
        if r.get("NGAY_THU") and not r.get("BANG_CHUNG_THU"):
            viec.append(f"{ten}: ghi đã thu nhưng chưa có bằng chứng hệ thống")
    so_mk = sum(1 for r in [*ts, *q] if any(MAT_KHAU.search(str(v)) for v in r.values()))
    if so_mk:
        loi.append(f"{so_mk} dòng nghi có mật khẩu trong sổ: xoá khỏi sổ và đổi mật khẩu ngay (không in lại nội dung)")
    return {"so_tai_san": len(ts), "so_quyen_dang_mo": sum(map(con_mo, q)), "loi": loi, "canh_bao": canh_bao, "viec_phai_lam": viec,
            "ket_luan": "SỔ CÒN CHỖ PHẢI XỬ LÝ" if loi or canh_bao or viec else "SỔ SẠCH", "nghiem_trong": bool(so_mk)}


def thu_hoi(ma_ns: str, ngay_cuoi: date, hn: date, ts: list[dict], q: list[dict], ly_do: str = "nghi") -> dict:
    m = ma(ma_ns)
    tai_san = [{"ma_ts": r.get("MA_TS"), "loai": r.get("LOAI"), "mo_ta": r.get("MO_TA"), "tinh_trang_khi_cap": r.get("TINH_TRANG"),
                "phieu_cap": r.get("PHIEU_CAP") or "chưa có phiếu cấp"} for r in ts if dang_giu(r) and ma(r.get("NGUOI_GIU")) == m]
    quyen, chung = [], []
    for r in q:
        if ma(r.get("MA_NS")) != m or not con_mo(r):
            continue
        dung_chung = ma(r.get("TAI_KHOAN_CHUNG")) in ("CÓ", "CO", "C", "X", "TRUE")
        (chung if dung_chung else quyen).append({"he_thong": r.get("HE_THONG"), "muc": r.get("MUC"), "ngay_cap": r.get("NGAY_CAP"),
                                                 "viec": "Đổi mật khẩu tài khoản chung, báo người còn dùng" if dung_chung else "Khoá hoặc gỡ quyền, chụp bằng chứng"})
    khong_ro = sum(con_mo(r) and not r.get("MA_NS") for r in q)
    con = (ngay_cuoi - hn).days
    tre = con < 0 and bool(quyen or chung)
    if tre:
        tt = f"QUÁ HẠN {-con} ngày: quyền còn mở sau ngày cuối, khoá ngay rồi báo hr-bao-ve-du-lieu"
    elif con == 0:
        tt = "Hôm nay là ngày cuối: khoá hết quyền trước khi người đó rời công ty"
    else:
        tt = f"Còn {con} ngày: hẹn giờ khoá vào ngày cuối, chuẩn bị phiếu thu hồi"
    return {"ma_ns": ma_ns, "ly_do": ly_do, "ngay_cuoi": f"{ngay_cuoi:%d/%m/%Y}", "tinh_trang": tt, "tai_san_phai_thu": tai_san, "quyen_phai_khoa": quyen,
            "tai_khoan_chung_phai_doi_mat_khau": chung, "so_dong_thu": len(tai_san) + len(quyen) + len(chung), "nghiem_trong": tre,
            "chua_ket_luan_duoc": [f"Sổ có {khong_ro} quyền đang mở không ghi người dùng: phải hỏi quản lý và IT xem người này dùng tài khoản nào, chưa được coi là không còn quyền"] if khong_ro else [],
            "luu_y": ["Đổi việc: thu quyền cũ trước, cấp quyền mới sau"] if ly_do == "doi-viec" else
                     ["Không giữ lương để ép trả tài sản; chưa trả thì lập biên bản, chuyển hr-xu-ly-ky-luat nếu phải bồi thường"]}


def _viet_tat(loai: str) -> str:
    s = unicodedata.normalize("NFD", (loai or "KHAC").replace("đ", "d").replace("Đ", "D"))
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return "".join(w[0] for w in re.findall(r"[A-Za-z]+", s)).upper() or "KH"


def ma_moi(ts: list[dict], phap_nhan: str, loai: str) -> str:
    dau = f"TS-{phap_nhan}-{_viet_tat(loai)}-"
    so = [int(r["MA_TS"][len(dau):]) for r in ts if r.get("MA_TS", "").startswith(dau) and r["MA_TS"][len(dau):].isdigit()]
    return f"{dau}{max(so, default=0) + 1:03d}"


def kiem_ke(ts: list[dict], tt: list[dict]) -> dict:
    that = {r.get("MA_TS", ""): r for r in tt if r.get("MA_TS")}
    khop, lech = 0, []
    con_so = {r["MA_TS"]: r for r in ts if r.get("MA_TS") and "thanh lý" not in r.get("TINH_TRANG", "").lower()}
    for m, r in con_so.items():
        x = that.get(m)
        if not x:
            lech.append([m, "THIẾU", f"Sổ ghi {r.get('NGUOI_GIU') or 'kho'}, {r.get('NOI_DE', '')}", "Không thấy khi kiểm", "Hỏi người giữ, tìm lại; không thấy thì lập biên bản mất"])
            continue
        khac = []
        for cot, ten in (("NGUOI_GIU", "người giữ"), ("NOI_DE", "nơi để"), ("TINH_TRANG", "tình trạng")):
            if x.get(cot) and ma(x[cot]) != ma(r.get(cot)):
                khac.append((ten, r.get(cot) or "trống", x[cot]))
        if khac:
            lech.append([m, "LỆCH", "; ".join(f"{t}: {a}" for t, a, _ in khac), "; ".join(f"{t}: {b}" for t, _, b in khac), "HCNS xác nhận rồi sửa sổ, ký lại phiếu nếu đổi người"])
        else:
            khop += 1
    for m, x in that.items():
        if m not in con_so:
            lech.append([m, "THỪA", "Không có trong sổ", f"{x.get('NGUOI_GIU', '')}, {x.get('NOI_DE', '')}", "Chụp ảnh, cấp mã, thêm dòng sổ"])
    return {"so_so": len(con_so), "so_thuc_te": len(that), "khop": khop, "lech": lech, "cot_lech": ["Mã", "Loại", "Theo sổ", "Thực tế", "Cách xử lý"]}


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("lenh", choices=["kiem", "thu-hoi", "ma-moi", "kiem-ke"])
    for k in ("tai_san", "quyen", "ma_ns", "ngay_cuoi", "hom_nay", "loai", "thuc_te", "ra", "nghi_viec"):
        ap.add_argument("--" + k.replace("_", "-"), default="")
    ap.add_argument("--phap-nhan", default="", choices=["", "MAY", "BAOBI"])
    ap.add_argument("--ly-do", default="nghi", choices=["nghi", "doi-viec"])
    a = ap.parse_args(argv)
    ts = doc_bang(a.tai_san) if a.tai_san and Path(a.tai_san).exists() else []
    q = doc_bang(a.quyen) if a.quyen and Path(a.quyen).exists() else []
    nghi = {r.get("MA_NS", "") for r in doc_bang(a.nghi_viec)} - {""} if a.nghi_viec and Path(a.nghi_viec).exists() else set()
    if a.lenh == "kiem":
        kq = kiem(ts, q, nghi)
        if not nghi:
            kq["canh_bao"].append("Chưa đối chiếu người đã nghỉ: thêm --nghi-viec (DL25 › NGHI_VIEC)")
        rc = 2 if kq["nghiem_trong"] else (1 if kq["loi"] or kq["viec_phai_lam"] or kq["canh_bao"] else 0)
    elif a.lenh == "thu-hoi":
        cuoi = doc_ngay(a.ngay_cuoi)
        if not a.ma_ns or not cuoi:
            raise SystemExit("LỖI: cần --ma-ns và --ngay-cuoi dd/mm/yyyy")
        kq = thu_hoi(a.ma_ns, cuoi, doc_ngay(a.hom_nay) or date.today(), ts, q, a.ly_do)
        if not ts and not q:
            kq["canh_bao"] = "Chưa có sổ DL30: danh sách trống KHÔNG có nghĩa là không có gì phải thu; hỏi quản lý trực tiếp và người nghỉ"
        rc = 2 if kq["nghiem_trong"] else (1 if kq["so_dong_thu"] or "canh_bao" in kq else 0)
    elif a.lenh == "ma-moi":
        if not a.phap_nhan:
            raise SystemExit("LỖI: cần --phap-nhan")
        kq, rc = {"ma_ts": ma_moi(ts, a.phap_nhan, a.loai)}, 0
    else:
        kq = kiem_ke(ts, doc_bang(a.thuc_te))
        rc = 1 if kq["lech"] else 0
        if a.ra:
            import openpyxl
            from openpyxl.styles import Font
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "LECH"
            ws.append(kq["cot_lech"])
            for r in kq["lech"]:
                ws.append(r)
            ws.append([])
            ws.append(["Theo sổ", kq["so_so"], "Thực tế", kq["so_thuc_te"], f"Khớp {kq['khop']}"])
            for c in ws[1]:
                c.font = Font(bold=True)
            for cot, r in zip("ABCDE", (18, 10, 44, 44, 50)):
                ws.column_dimensions[cot].width = r
            Path(a.ra).parent.mkdir(parents=True, exist_ok=True)
            wb.save(a.ra)
            kq["excel"] = a.ra
    print(json.dumps(kq, ensure_ascii=False, indent=1))
    return rc


if __name__ == "__main__":
    sys.exit(main())
