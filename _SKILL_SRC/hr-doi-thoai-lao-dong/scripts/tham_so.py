"""Skill 04 hr-kiem-phap-ly: kiểm và tra bảng tham số pháp lý DL05 (trang tính THAM_SO).

Không chứa tham số luật: mọi giá trị đọc từ DL05; danh sách nguồn chính thống đọc từ DL06 › NGUON_CHINH_THONG.

Lệnh:
  kiem     --dl05 <tệp> --nguon <tệp> [--hom-nay dd/mm/yyyy] [--tuoi-toi-da 180]
           Dòng ĐÃ TRA phải có: giá trị, văn bản, hai nguồn khác nhau đều thuộc danh sách nguồn chính thống, ngày tra
           không sau hôm nay; hiệu lực không chồng nhau giữa các dòng ĐÃ TRA cùng mã và phạm vi. Trạng thái chỉ nhận
           ĐÃ TRA / CẦN TRA LẠI / THAY THẾ. Báo dòng tra đã lâu (quá --tuoi-toi-da ngày).
  tra      --dl05 <tệp> --ma TS-THUVIEC [--ngay dd/mm/yyyy]
           Trả các dòng ĐÃ TRA có mã bắt đầu bằng --ma và còn hiệu lực tại ngày đó. Không có thì mã thoát 2.
  so-sanh  --cu <tệp> --moi <tệp>
           Bắt ghi đè: mọi dòng của bản cũ phải còn trong bản mới; chỉ được đổi TRANG_THAI sang THAY THẾ,
           điền HIEU_LUC_DEN còn trống, ghi thêm vào cuối NGUON_GHI_NHAN.

Tệp vào: .csv (dòng đầu là tiêu đề) hoặc .json (mảng 2 chiều, hoặc {"values": [...]} như kết quả get_values).
Mã thoát: 0 đạt; 1 có cảnh báo; 2 có lỗi.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from datetime import date, datetime
from pathlib import Path
from urllib.parse import urlparse

TRANG_THAI = {"ĐÃ TRA", "CẦN TRA LẠI", "THAY THẾ"}


def doc_bang(tep: str) -> list[dict]:
    p = Path(tep)
    if p.suffix.lower() == ".json":
        d = json.loads(p.read_text(encoding="utf-8"))
        rows = d.get("values", []) if isinstance(d, dict) else d
    else:
        with open(p, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.reader(f))
    if not rows:
        return []
    cot = [str(c).strip() for c in rows[0]]
    ra = []
    for r in rows[1:]:
        r = [("" if x is None else str(x)).strip().lstrip("'") for x in r]
        if any(r):
            ra.append(dict(zip(cot, r + [""] * (len(cot) - len(r)))))
    return ra


def ngay(s: str) -> date | None:
    s = (s or "").strip().lstrip("'")
    for f in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(s, f).date()
        except ValueError:
            pass
    if re.fullmatch(r"\d{4}", s):  # chỉ ghi năm: coi như cả năm
        return date(int(s), 1, 1)
    return None


def mien_chinh_thong(nguon_rows: list[dict]) -> list[str]:
    ds = []
    for r in nguon_rows:
        for d in re.split(r"[;,\s]+", r.get("DIA_CHI", "")):
            d = d.strip().lower().lstrip("*.").rstrip("/")
            if d:
                ds.append(d)
    return ds


def url_hop_le(o: str, mien: list[str]) -> bool:
    m = re.search(r"https?://[^\s)]+", o or "")
    if not m:
        return False
    host = (urlparse(m.group(0)).hostname or "").lower()
    return any(host == d or host.endswith("." + d) for d in mien)


def hieu_luc(r: dict) -> tuple[date, date]:
    tu = ngay(r.get("HIEU_LUC_TU", "")) or date(1900, 1, 1)
    den_s = r.get("HIEU_LUC_DEN", "")
    den = ngay(den_s) or date(9999, 12, 31)
    if re.fullmatch(r"\d{4}", (r.get("HIEU_LUC_TU", "") or "").strip()) and not den_s:
        den = date(tu.year, 12, 31)
    return tu, den


def kiem(dl05: list[dict], mien: list[str], hom_nay: date, tuoi_toi_da: int) -> dict:
    loi, canh_bao, chua_ap = [], [], []
    da_tra = []
    for i, r in enumerate(dl05, start=2):
        ma, tt = r.get("MA_TS", ""), r.get("TRANG_THAI", "")
        nhan = f"dòng {i} ({ma})"
        if tt not in TRANG_THAI:
            loi.append(f"{nhan}: trạng thái '{tt}' không hợp lệ (chỉ ĐÃ TRA / CẦN TRA LẠI / THAY THẾ)")
            continue
        if tt == "CẦN TRA LẠI":
            chua_ap.append(nhan)
            continue
        if tt != "ĐÃ TRA":
            continue
        n1, n2 = r.get("NGUON_1", ""), r.get("NGUON_2", "")
        for ten, gt in (("GIA_TRI", r.get("GIA_TRI")), ("VAN_BAN", r.get("VAN_BAN")), ("NGUON_1", n1), ("NGUON_2", n2)):
            if not gt:
                loi.append(f"{nhan}: ĐÃ TRA nhưng thiếu {ten}")
        if n1 and n2 and n1 == n2:
            loi.append(f"{nhan}: hai nguồn trùng nhau")
        for ten, o in (("NGUON_1", n1), ("NGUON_2", n2)):
            if o and not url_hop_le(o, mien):
                loi.append(f"{nhan}: {ten} không có địa chỉ thuộc danh sách nguồn chính thống (DL06 › NGUON_CHINH_THONG)")
        nt = ngay(r.get("NGAY_TRA", ""))
        if not nt:
            loi.append(f"{nhan}: ĐÃ TRA nhưng thiếu hoặc sai NGAY_TRA")
        elif nt > hom_nay:
            loi.append(f"{nhan}: ngày tra {nt:%d/%m/%Y} sau hôm nay")
        elif (hom_nay - nt).days > tuoi_toi_da:
            canh_bao.append(f"{nhan}: tra đã {(hom_nay - nt).days} ngày, nên tra lại trước khi dùng cho tiền hoặc hạn")
        tu, den = hieu_luc(r)
        if tu > den:
            loi.append(f"{nhan}: hiệu lực từ sau hiệu lực đến")
        da_tra.append((ma, r.get("PHAM_VI", ""), tu, den, nhan))
    for a in range(len(da_tra)):
        for b in range(a + 1, len(da_tra)):
            x, y = da_tra[a], da_tra[b]
            if x[0] == y[0] and x[1] == y[1] and x[2] <= y[3] and y[2] <= x[3]:
                loi.append(f"{x[4]} và {y[4]}: cùng mã và phạm vi, hiệu lực chồng nhau")
    return {"loi": loi, "canh_bao": canh_bao, "chua_ap_duoc_CAN_TRA_LAI": chua_ap,
            "so_dong_DA_TRA": len(da_tra), "ket_luan": "ĐẠT" if not loi else "CHƯA ĐẠT"}


def tra(dl05: list[dict], ma: str, tai: date) -> list[dict]:
    ra = []
    for r in dl05:
        if r.get("TRANG_THAI") != "ĐÃ TRA" or not r.get("MA_TS", "").startswith(ma):
            continue
        tu, den = hieu_luc(r)
        if tu <= tai <= den:
            ra.append({k: r.get(k, "") for k in ("MA_TS", "TEN", "GIA_TRI", "DON_VI", "PHAM_VI", "HIEU_LUC_TU",
                                                  "HIEU_LUC_DEN", "VAN_BAN", "NGAY_TRA")})
    return ra


def khoa(r: dict) -> tuple:
    return tuple(r.get(k, "") for k in ("MA_TS", "TEN", "GIA_TRI", "DON_VI", "PHAM_VI", "HIEU_LUC_TU", "VAN_BAN",
                                        "NGUON_1", "NGUON_2", "NGAY_TRA"))


def so_sanh(cu: list[dict], moi: list[dict]) -> dict:
    loi = []
    con = {}
    for r in moi:
        con.setdefault(khoa(r), []).append(r)
    for i, r in enumerate(cu, start=2):
        ds = con.get(khoa(r))
        nhan = f"dòng cũ {i} ({r.get('MA_TS', '')})"
        if not ds:
            loi.append(f"{nhan}: không còn nguyên trong bản mới (bị xoá hoặc ghi đè)")
            continue
        m = ds.pop(0)
        if m.get("TRANG_THAI") != r.get("TRANG_THAI") and m.get("TRANG_THAI") != "THAY THẾ":
            loi.append(f"{nhan}: trạng thái đổi '{r.get('TRANG_THAI')}' → '{m.get('TRANG_THAI')}' (chỉ được đổi sang THAY THẾ)")
        if r.get("HIEU_LUC_DEN") and m.get("HIEU_LUC_DEN") != r.get("HIEU_LUC_DEN"):
            loi.append(f"{nhan}: sửa HIEU_LUC_DEN đã có")
        if not (m.get("NGUON_GHI_NHAN", "")).startswith(r.get("NGUON_GHI_NHAN", "")):
            loi.append(f"{nhan}: NGUON_GHI_NHAN bị sửa (chỉ được ghi thêm vào cuối)")
    return {"loi": loi, "so_dong_moi_them": len(moi) - len(cu), "ket_luan": "ĐẠT" if not loi else "CHƯA ĐẠT"}


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="lenh", required=True)
    k = sub.add_parser("kiem")
    k.add_argument("--dl05", required=True)
    k.add_argument("--nguon", required=True)
    k.add_argument("--hom-nay", default="")
    k.add_argument("--tuoi-toi-da", type=int, default=180)
    t = sub.add_parser("tra")
    t.add_argument("--dl05", required=True)
    t.add_argument("--ma", required=True)
    t.add_argument("--ngay", default="")
    s = sub.add_parser("so-sanh")
    s.add_argument("--cu", required=True)
    s.add_argument("--moi", required=True)
    a = p.parse_args(argv)
    if a.lenh == "kiem":
        hn = ngay(a.hom_nay) if a.hom_nay else date.today()
        kq = kiem(doc_bang(a.dl05), mien_chinh_thong(doc_bang(a.nguon)), hn, a.tuoi_toi_da)
        print(json.dumps(kq, ensure_ascii=False, indent=1))
        return 2 if kq["loi"] else (1 if kq["canh_bao"] else 0)
    if a.lenh == "tra":
        tai = ngay(a.ngay) if a.ngay else date.today()
        kq = tra(doc_bang(a.dl05), a.ma, tai)
        print(json.dumps({"ma": a.ma, "ngay": f"{tai:%d/%m/%Y}", "dong": kq,
                          "ket_luan": "CÓ" if kq else "KHÔNG CÓ DÒNG ĐÃ TRA CÒN HIỆU LỰC – không kết luận, tra lại"},
                         ensure_ascii=False, indent=1))
        return 0 if kq else 2
    kq = so_sanh(doc_bang(a.cu), doc_bang(a.moi))
    print(json.dumps(kq, ensure_ascii=False, indent=1))
    return 2 if kq["loi"] else 0


if __name__ == "__main__":
    sys.exit(main())
