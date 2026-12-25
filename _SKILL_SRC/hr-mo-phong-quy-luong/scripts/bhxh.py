"""Skill 30 hr-tinh-bao-hiem: mức đóng BHXH, BHYT, BHTN, tai nạn lao động và kinh phí công đoàn từng người.

Mọi tỷ lệ, trần đọc từ DL05 theo ngày của kỳ (TS-BHXH-TYLE-*, TS-BHXH-TRAN, TS-BHXH-TRAN-BHTN, TS-KPCĐ, TS-BHXH-KHONGLUONG).
Tệp vào (csv, json, xlsx): MA_NS, PHAP_NHAN, LUONG_DONG, QUY, NGHI_KHONG_LUONG.
  LUONG_DONG: tiền lương làm căn cứ đóng ghi trong hợp đồng, phụ lục. Trống thì dòng đó vào mục thiếu, không tính.
  QUY: TATCA | KHONG | liệt kê HUUTRI,OMDAU,TNLD,BHYT,BHTN (ví dụ người đang hưởng lương hưu). Trống thì vào mục thiếu.
  NGHI_KHONG_LUONG: số ngày làm việc không hưởng lương trong tháng; đủ ngưỡng TS-BHXH-KHONGLUONG thì tháng đó không đóng.
Dùng: python bhxh.py tinh --dl05 <tệp> --ds <tệp> --ngay 31/12/2026 [--ra bang.xlsx]
      python bhxh.py doi-chieu --tinh <json> --bang-luong <tệp có MA_NS, BHXH_NLD>
Mã thoát 0 đạt; 1 có dòng thiếu hoặc cảnh báo; 2 lỗi.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ngay_lam_viec import doc_ngay  # noqa: E402
from so_tien import ThieuDuLieu, can_cot, doc, so_vn, tham_so_ngay, tien, tron  # noqa: E402
from tham_so import doc_bang  # noqa: E402

QUY = {"HUUTRI": ("CTY", "NLD"), "OMDAU": ("CTY",), "TNLD": ("CTY",), "BHYT": ("CTY", "NLD"), "BHTN": ("CTY", "NLD")}


def lay_tham_so(dl05: list[dict], tai: date) -> dict:
    ts = {f"{q}-{b}": tham_so_ngay(dl05, f"TS-BHXH-TYLE-{q}-{b}", tai) for q, ben in QUY.items() for b in ben}
    ts["TRAN"] = tham_so_ngay(dl05, "TS-BHXH-TRAN", tai)
    ts["TRAN-BHTN"] = tham_so_ngay(dl05, "TS-BHXH-TRAN-BHTN", tai)
    ts["KPCĐ"] = tham_so_ngay(dl05, "TS-KPCĐ", tai)
    try:
        ts["KHONGLUONG"] = tham_so_ngay(dl05, "TS-BHXH-KHONGLUONG", tai)
    except ThieuDuLieu:
        ts["KHONGLUONG"] = None
    return ts


def doc_quy(s: str) -> set[str] | None:
    s = (s or "").upper().replace(" ", "")
    if not s:
        return None
    if s == "TATCA":
        return set(QUY)
    if s == "KHONG":
        return set()
    q = set(s.split(","))
    if q - set(QUY):
        raise ThieuDuLieu("QUY không hợp lệ: " + ", ".join(sorted(q - set(QUY))))
    return q


def tinh_nguoi(luong_dong, quy: set[str], ts: dict, nghi_khong_luong=None) -> dict:
    luong_dong = Decimal(luong_dong)
    ghi = []
    if nghi_khong_luong and quy:
        if ts["KHONGLUONG"] is None:
            raise ThieuDuLieu("Có ngày nghỉ không lương nhưng DL05 chưa có TS-BHXH-KHONGLUONG: chuyển hr-kiem-phap-ly tra")
        if Decimal(nghi_khong_luong) >= ts["KHONGLUONG"]:
            quy = set()
            ghi.append(f"Không hưởng lương {nghi_khong_luong} ngày làm việc: tháng này không đóng, lập báo giảm")
    ra = {"muc_dong": tron(min(luong_dong, ts["TRAN"])) if quy else 0, "cty": {}, "nld": {}}
    for q in QUY:
        for ben in QUY[q]:
            nen = min(luong_dong, ts["TRAN-BHTN"] if q == "BHTN" else ts["TRAN"])
            ra[ben.lower()][q] = tron(nen * ts[f"{q}-{ben}"] / 100) if q in quy else 0
    if luong_dong > ts["TRAN"] and quy:
        ghi.append("Vượt trần: đóng theo trần")
    ra["tong_cty"], ra["tong_nld"] = sum(ra["cty"].values()), sum(ra["nld"].values())
    ra["kpcd"] = tron(min(luong_dong, ts["TRAN"]) * ts["KPCĐ"] / 100) if "HUUTRI" in quy or "OMDAU" in quy else 0
    ra["ghi_chu"] = "; ".join(ghi)
    return ra


def tinh(ds: list[dict], dl05: list[dict], tai: date) -> dict:
    can_cot(ds, "MA_NS", "PHAP_NHAN", "LUONG_DONG", "QUY")
    ts = lay_tham_so(dl05, tai)
    dong, thieu, tong = [], [], {}
    da = set()
    for r in ds:
        ma, pn = r["MA_NS"], r["PHAP_NHAN"]
        if (pn, ma) in da:
            raise ThieuDuLieu(f"{ma} có hai dòng trong {pn}: kiểm lại danh sách")
        da.add((pn, ma))
        ld, q = so_vn(r["LUONG_DONG"]), doc_quy(r["QUY"])
        if ld is None or q is None:
            thieu.append({"ma": ma, "phap_nhan": pn, "thieu": "tiền lương làm căn cứ đóng" if ld is None else "quỹ tham gia"})
            continue
        k = tinh_nguoi(ld, q, ts, so_vn(r.get("NGHI_KHONG_LUONG", "")))
        dong.append({"ma": ma, "phap_nhan": pn, **k})
        t = tong.setdefault(pn, {"so_nguoi": 0, "so_nguoi_dong": 0, "quy_luong_dong": 0, "cty": 0, "nld": 0, "kpcd": 0})
        t["so_nguoi"] += 1
        t["so_nguoi_dong"] += 1 if k["muc_dong"] else 0
        for a, b in (("quy_luong_dong", "muc_dong"), ("cty", "tong_cty"), ("nld", "tong_nld"), ("kpcd", "kpcd")):
            t[a] += k[b]
    return {"ngay": f"{tai:%d/%m/%Y}", "dong": dong, "tong": tong, "thieu": thieu,
            "ket_luan": "ĐỦ" if not thieu else f"CHƯA ĐỦ: còn {len(thieu)} người chưa tính"}


def ghi_excel(kq: dict, ra: str) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font

    wb = Workbook()
    wb.remove(wb.active)
    cot = ["Mã", "Mức đóng", *[f"{q} công ty" for q in QUY], "Tổng công ty", "HUUTRI người LĐ", "BHYT người LĐ", "BHTN người LĐ",
           "Tổng người LĐ", "Kinh phí công đoàn", "Ghi chú"]
    for pn in sorted({d["phap_nhan"] for d in kq["dong"]} | {t["phap_nhan"] for t in kq["thieu"]}):
        ws = wb.create_sheet(pn[:31])
        ws.append(cot)
        for d in (x for x in kq["dong"] if x["phap_nhan"] == pn):
            i = ws.max_row + 1
            ws.append([d["ma"], d["muc_dong"], *[d["cty"][q] for q in QUY], f"=SUM(C{i}:G{i})", d["nld"]["HUUTRI"], d["nld"]["BHYT"],
                       d["nld"]["BHTN"], f"=SUM(I{i}:K{i})", d["kpcd"], d["ghi_chu"]])
        cuoi = ws.max_row
        if cuoi > 1:
            ws.append(["Tổng", *[f"=SUM({c}2:{c}{cuoi})" for c in "BCDEFGHIJKLM"]])
        for t in (x for x in kq["thieu"] if x["phap_nhan"] == pn):
            ws.append([t["ma"], "CHƯA TÍNH", *[None] * 11, "Thiếu " + t["thieu"]])
        for c in ws[1]:
            c.font, c.alignment = Font(bold=True), Alignment(wrap_text=True, vertical="center")
        for hang in ws.iter_rows(min_row=2, min_col=2, max_col=13):
            for c in hang:
                c.number_format = "#,##0"
        ws.freeze_panes = "B2"
        for i, w in enumerate([10] + [14] * 12 + [40], 1):
            ws.column_dimensions[ws.cell(1, i).column_letter].width = w
    wb.save(ra)


def doi_chieu(kq: dict, bang_luong: list[dict]) -> list[dict]:
    can_cot(bang_luong, "MA_NS", "BHXH_NLD")
    bl = {r["MA_NS"]: so_vn(r["BHXH_NLD"]) for r in bang_luong}
    ra = []
    for d in kq["dong"]:
        b = bl.pop(d["ma"], None)
        if b is None:
            ra.append({"ma": d["ma"], "lech": "Không có số trong bảng lương", "tinh": d["tong_nld"]})
        elif abs(b - d["tong_nld"]) > 1:
            ra.append({"ma": d["ma"], "tinh": d["tong_nld"], "bang_luong": tron(b), "lech": tron(b) - d["tong_nld"]})
    ra += [{"ma": m, "lech": "Có trong bảng lương, không có trong bảng đóng", "bang_luong": None if v is None else tron(v)} for m, v in bl.items()]
    return ra


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="lenh", required=True)
    a = sub.add_parser("tinh")
    for x in ("--dl05", "--ds", "--ngay"):
        a.add_argument(x, required=True)
    a.add_argument("--ra", default="")
    b = sub.add_parser("doi-chieu")
    b.add_argument("--tinh", required=True)
    b.add_argument("--bang-luong", required=True)
    n = p.parse_args(argv)
    try:
        if n.lenh == "tinh":
            tai = doc_ngay(n.ngay)
            if not tai:
                raise ThieuDuLieu("Ngày kỳ không đọc được (dùng dd/mm/yyyy)")
            kq = tinh(doc(n.ds), doc_bang(n.dl05), tai)
            if n.ra:
                ghi_excel(kq, n.ra)
            kq["tong_doc"] = {k: {a: (tien(v) if a not in ("so_nguoi", "so_nguoi_dong") else v) for a, v in t.items()} for k, t in kq["tong"].items()}
            print(json.dumps(kq, ensure_ascii=False, indent=1))
            return 1 if kq["thieu"] else 0
        lech = doi_chieu(json.loads(Path(n.tinh).read_text(encoding="utf-8")), doc(n.bang_luong))
        print(json.dumps({"lech": lech, "ket_luan": "KHỚP" if not lech else f"LỆCH {len(lech)} dòng"}, ensure_ascii=False, indent=1))
        return 1 if lech else 0
    except ThieuDuLieu as e:
        print(json.dumps({"loi": str(e)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    sys.exit(main())
