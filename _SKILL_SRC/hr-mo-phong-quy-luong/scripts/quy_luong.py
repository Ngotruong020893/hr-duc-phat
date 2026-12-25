"""Skill 33 hr-mo-phong-quy-luong (chủ), 08, 29 gọi: chi phí từng phương án lương, thưởng so với hiện trạng.

Tỷ lệ bảo hiểm, trần, kinh phí công đoàn, lương tối thiểu đọc từ DL05 theo TỪNG THÁNG của kỳ; tham số đổi giữa kỳ thì tách đoạn rồi cộng. Phương án do người dùng nêu, script không tự đặt mức.
Tệp người: MA_NS, PHAP_NHAN, LUONG_DONG, KHOAN_KHAC, QUY[, SO_THANG_LAM]. KHOAN_KHAC: phụ cấp, hỗ trợ hằng tháng không tính đóng.
Tệp phương án (json): [{"ten": "PA1", "kieu": "SAN|PHAN_TRAM|SO_TIEN|THUONG", "gia_tri": <số>, "ap_dung": "TATCA" hoặc [mã]}]
  SAN nâng người dưới mức lên mức đó (gia_tri 0: lên đúng lương tối thiểu vùng); PHAN_TRAM, SO_TIEN cộng vào lương, còn dưới tối thiểu thì nâng đủ. Người ngoài diện áp dụng giữ nguyên, còn dưới tối thiểu thì liệt kê; THUONG chi một lần = hệ số × lương × số tháng làm ÷ 12, không tính đóng.
Dùng: python quy_luong.py mo-phong --nguoi … --pa … --dl05 … --ngay 01/01/2027 --vung "Vùng I" --so-thang 12 [--ra so_sanh.xlsx]
Mã thoát 0; 1 có người dưới lương tối thiểu hoặc thiếu dữ liệu; 2 lỗi.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bhxh  # noqa: E402
from ngay_lam_viec import doc_ngay, them_thang  # noqa: E402
from so_tien import ThieuDuLieu, can_cot, doc, so_vn, tham_so_ngay, tien, tron  # noqa: E402
from tham_so import doc_bang  # noqa: E402

KIEU = ("SAN", "PHAN_TRAM", "SO_TIEN", "THUONG")


def tach_doan(dl05: list[dict], tai: date, vung: str, so_thang: int) -> list[dict]:
    """Các đoạn tháng liền nhau có cùng tham số: [{tu, so_thang, ts, ltt}]."""
    ra: list[dict] = []
    for i in range(so_thang):
        d = them_thang(tai, i)
        ts, ltt = bhxh.lay_tham_so(dl05, d), tham_so_ngay(dl05, "TS-LTT", d, vung)
        if ra and ra[-1]["ts"] == ts and ra[-1]["ltt"] == ltt:
            ra[-1]["so_thang"] += 1
        else:
            ra.append({"tu": d, "so_thang": 1, "ts": ts, "ltt": ltt})
    return ra


def luong_moi(l: Decimal, pa: dict, ma: str, ltt: Decimal) -> Decimal:
    """Lương sau phương án; người trong diện áp dụng không bao giờ dưới lương tối thiểu vùng của kỳ (SAN với gia_tri 0 là nâng đúng bằng tối thiểu)."""
    if pa["kieu"] == "THUONG" or not (pa["ap_dung"] == "TATCA" or ma in pa["ap_dung"]):
        return l
    g = so_vn(pa["gia_tri"])
    return max(l, g, ltt) if pa["kieu"] == "SAN" else max(l * (100 + g) / 100 if pa["kieu"] == "PHAN_TRAM" else l + g, ltt)


def chi_phi(luong: dict[str, Decimal], nguoi: list[dict], ts: dict) -> dict:
    q = {"luong": 0, "khoan_khac": 0, "bao_hiem_cty": 0, "kpcd": 0}
    for r in nguoi:
        b = bhxh.tinh_nguoi(luong[r["MA_NS"]], bhxh.doc_quy(r["QUY"]), ts)
        q["luong"] += tron(luong[r["MA_NS"]])
        q["khoan_khac"] += tron(so_vn(r["KHOAN_KHAC"]))
        q["bao_hiem_cty"] += b["tong_cty"]
        q["kpcd"] += b["kpcd"]
    q["tong_thang"] = sum(q.values())
    return q


def chi_phi_ky(luong: dict[str, Decimal], nguoi: list[dict], doan: list[dict]) -> dict:
    """Chi phí tháng đầu kỳ, kèm tổng cả kỳ cộng theo từng đoạn tham số."""
    tung = [chi_phi(luong, nguoi, d["ts"]) for d in doan]
    return {**tung[0], "tong_ky": sum(q["tong_thang"] * d["so_thang"] for q, d in zip(tung, doan))}


def mo_phong(nguoi: list[dict], pas: list[dict], dl05: list[dict], tai: date, vung: str, so_thang: int) -> dict:
    can_cot(nguoi, "MA_NS", "PHAP_NHAN", "LUONG_DONG", "KHOAN_KHAC", "QUY")
    thieu = [r["MA_NS"] for r in nguoi if so_vn(r["LUONG_DONG"]) is None or so_vn(r["KHOAN_KHAC"]) is None or bhxh.doc_quy(r["QUY"]) is None]
    nguoi = [r for r in nguoi if r["MA_NS"] not in thieu]
    if len({r["MA_NS"] for r in nguoi}) < len(nguoi):
        raise ThieuDuLieu("Có mã nhân sự trùng dòng")
    for pa in pas:
        if pa.get("kieu") not in KIEU or so_vn(pa.get("gia_tri")) is None or not pa.get("ap_dung"):
            raise ThieuDuLieu(f"Phương án '{pa.get('ten')}' thiếu kiểu, giá trị hoặc phạm vi áp dụng")
        la = set() if pa["ap_dung"] == "TATCA" else set(pa["ap_dung"]) - {r["MA_NS"] for r in nguoi}
        if la:
            raise ThieuDuLieu(f"Phương án '{pa['ten']}' nêu mã không có trong danh sách: " + ", ".join(sorted(la)))
    if so_thang < 1:
        raise ThieuDuLieu("Số tháng tính phải từ 1")
    doan = tach_doan(dl05, tai, vung, so_thang)
    ltt = max(d["ltt"] for d in doan)
    goc = {r["MA_NS"]: so_vn(r["LUONG_DONG"]) for r in nguoi}
    ht = chi_phi_ky(goc, nguoi, doan)
    ra = []
    for pa in pas:
        moi = {m: luong_moi(l, pa, m, ltt) for m, l in goc.items()}
        q = chi_phi_ky(moi, nguoi, doan)
        thuong = 0
        if pa["kieu"] == "THUONG":
            for r in nguoi:
                if pa["ap_dung"] == "TATCA" or r["MA_NS"] in pa["ap_dung"]:
                    t = so_vn(r.get("SO_THANG_LAM", ""))
                    if t is None:
                        raise ThieuDuLieu(f"{r['MA_NS']}: thiếu số tháng làm trong năm để tính thưởng")
                    thuong += tron(goc[r["MA_NS"]] * so_vn(pa["gia_tri"]) * min(t, Decimal(12)) / 12)
        anh = [m for m in goc if moi[m] != goc[m]] if pa["kieu"] != "THUONG" else [
            r["MA_NS"] for r in nguoi if pa["ap_dung"] == "TATCA" or r["MA_NS"] in pa["ap_dung"]]
        tang = q["tong_thang"] - ht["tong_thang"]
        ra.append({"ten": pa["ten"], **q, "chi_mot_lan": thuong, "tang_mot_thang": tang, "tang_ca_ky": q["tong_ky"] - ht["tong_ky"] + thuong, "so_nguoi_anh_huong": len(anh),
                   "nguoi_anh_huong": anh, "duoi_luong_toi_thieu": [m for m, l in moi.items() if l < ltt]})
    return {"ngay_ap_dung": f"{tai:%d/%m/%Y}", "so_thang": so_thang, "luong_toi_thieu": tien(ltt), "so_nguoi": len(nguoi), "thieu_du_lieu": thieu,
            "doan_tham_so": [{"tu_thang": f"{d['tu']:%m/%Y}", "so_thang": d["so_thang"], "luong_toi_thieu": tien(d["ltt"]),
                              "ty_le_cong_ty": str(sum(d["ts"][k] for k in ("HUUTRI-CTY", "OMDAU-CTY", "TNLD-CTY", "BHYT-CTY", "BHTN-CTY")))} for d in doan],
            "hien_trang": {**ht, "duoi_luong_toi_thieu": [m for m, l in goc.items() if l < ltt]}, "phuong_an": ra}


def ghi_excel(kq: dict, nguoi: list[dict], pas: list[dict], doan: list[dict], ra: str) -> None:
    """Trang GIA_DINH giữ mọi con số đổi được; các trang khác là công thức tham chiếu tới đó."""
    from openpyxl import Workbook
    from openpyxl.styles import Font

    wb = Workbook()
    gd = wb.active
    gd.title = "GIA_DINH"
    bon = ("HUUTRI", "OMDAU", "TNLD", "BHYT")
    lay = lambda ham: [float(ham(d["ts"])) for d in doan]  # noqa: E731
    dong = [("Lương tối thiểu vùng", *[float(d["ltt"]) for d in doan]), ("Trần đóng BHXH, BHYT", *lay(lambda t: t["TRAN"])), ("Trần đóng BHTN", *lay(lambda t: t["TRAN-BHTN"])),
            ("Tỷ lệ công ty đóng BHXH, TNLĐ, BHYT (%)", *lay(lambda t: sum(t[f"{q}-CTY"] for q in bon))),
            ("Tỷ lệ công ty đóng BHTN (%)", *lay(lambda t: t["BHTN-CTY"])), ("Kinh phí công đoàn (%)", *lay(lambda t: t["KPCĐ"])), ("Số tháng tính", *[d["so_thang"] for d in doan])]
    gd.append(["Giả định", *[f"Từ {d['tu']:%m/%Y}" for d in doan]])
    cot = [chr(66 + i) for i in range(len(doan))]  # B, C, D… mỗi đoạn tham số một cột
    for d in dong:
        gd.append(list(d))
    ltt = max(d["ltt"] for d in doan)
    toi_thieu = f"MAX(GIA_DINH!$B$2:${cot[-1]}$2)"
    for i, pa in enumerate(pas):
        g = so_vn(pa["gia_tri"])
        gd.append([f"{pa['ten']}: {pa['kieu']}", float(max(g, ltt) if pa["kieu"] == "SAN" else g)])
    trang = [("HIEN_TRANG", None)] + [(f"PA{i + 1}", pa) for i, pa in enumerate(pas)]
    nguoi = [r for r in nguoi if r["MA_NS"] not in kq["thieu_du_lieu"]]
    for j, (ten, pa) in enumerate(trang):
        ws = wb.create_sheet(ten)
        ws.append(["Mã", "Pháp nhân", "Lương đóng", "Khoản khác", "Bảo hiểm công ty", "Kinh phí công đoàn", "Tổng tháng đầu", "Chi một lần", "Dưới tối thiểu", "Tổng cả kỳ"])
        for i, r in enumerate(nguoi, 2):
            goc, o = float(so_vn(r["LUONG_DONG"])), f"GIA_DINH!$B${8 + j}"
            ap = pa and (pa["ap_dung"] == "TATCA" or r["MA_NS"] in pa["ap_dung"])
            l = goc if not pa else f"=HIEN_TRANG!C{i}"
            thuong = 0
            if ap and pa["kieu"] == "SAN":
                l = f"=MAX(HIEN_TRANG!C{i},{o})"
            elif ap and pa["kieu"] == "PHAN_TRAM":
                l = f"=MAX(ROUND(HIEN_TRANG!C{i}*(1+{o}/100),0),{toi_thieu})"
            elif ap and pa["kieu"] == "SO_TIEN":
                l = f"=MAX(HIEN_TRANG!C{i}+{o},{toi_thieu})"
            elif ap:
                thuong = f"=ROUND(HIEN_TRANG!C{i}*{o}*MIN({float(so_vn(r['SO_THANG_LAM']))},12)/12,0)"
            quy = bhxh.doc_quy(r["QUY"])
            bh, cd = [], []
            for c, d in zip(cot, doan):
                tl = f"GIA_DINH!${c}$5" if set(bon) <= quy else str(float(sum(d["ts"][f"{q}-CTY"] for q in quy if q != "BHTN")))
                tn = f"+MIN(C{i},GIA_DINH!${c}$4)*GIA_DINH!${c}$6/100" if "BHTN" in quy else ""
                bh.append(f"ROUND(MIN(C{i},GIA_DINH!${c}$3)*{tl}/100{tn},0)")
                cd.append(f"ROUND(MIN(C{i},GIA_DINH!${c}$3)*GIA_DINH!${c}$7/100,0)" if quy & {"HUUTRI", "OMDAU"} else "0")
            ky = "+".join(f"GIA_DINH!${c}$8*(C{i}+D{i}+{b}+{k})" for c, b, k in zip(cot, bh, cd))
            ws.append([r["MA_NS"], r["PHAP_NHAN"], l, float(so_vn(r["KHOAN_KHAC"])), f"={bh[0]}", f"={cd[0]}", f"=SUM(C{i}:F{i})",
                       thuong, f'=IF(C{i}<MAX(GIA_DINH!$B$2:${cot[-1]}$2),"DƯỚI","")', f"={ky}"])
        n = len(nguoi) + 1
        ws.append(["Tổng", "", *[f"=SUM({c}2:{c}{n})" for c in "CDEFGH"], f'=COUNTIF(I2:I{n},"DƯỚI")', f"=SUM(J2:J{n})"])
    ss = wb.create_sheet("SO_SANH")
    ss.append(["Phương án", "Chi phí tháng đầu", "Chi một lần", "Tăng cả kỳ so với hiện trạng", "Số người dưới tối thiểu", "Ưu", "Nhược", "Phù hợp khi"])
    n = len(nguoi) + 2
    for ten, pa in trang:
        ss.append([pa["ten"] if pa else "Hiện trạng", f"={ten}!G{n}", f"={ten}!H{n}", f"={ten}!J{n}-HIEN_TRANG!J{n}+{ten}!H{n}", f"={ten}!I{n}"])
    for ws in wb.worksheets:
        for c in ws[1]:
            c.font = Font(bold=True)
        for hang in ws.iter_rows(min_row=2, min_col=2):
            for c in hang:
                c.number_format = "#,##0.##" if ws is gd else "#,##0"
        for i in range(1, ws.max_column + 1):
            ws.column_dimensions[ws.cell(1, i).column_letter].width = 42 if ws is gd and i == 1 else 20
    wb.move_sheet("SO_SANH", -(len(wb.worksheets) - 1))
    wb.save(ra)


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="lenh", required=True)
    a = sub.add_parser("mo-phong")
    for x in ("--nguoi", "--pa", "--dl05", "--ngay", "--vung"):
        a.add_argument(x, required=True)
    a.add_argument("--so-thang", type=int, required=True)
    a.add_argument("--ra", default="")
    n = p.parse_args(argv)
    try:
        tai = doc_ngay(n.ngay)
        if not tai:
            raise ThieuDuLieu("Ngày áp dụng không đọc được")
        ng, pas, dl05 = doc(n.nguoi), json.loads(Path(n.pa).read_text(encoding="utf-8")), doc_bang(n.dl05)
        kq = mo_phong(ng, pas, dl05, tai, n.vung, n.so_thang)
        if n.ra:
            ghi_excel(kq, ng, pas, tach_doan(dl05, tai, n.vung, n.so_thang), n.ra)
        print(json.dumps(kq, ensure_ascii=False, indent=1))
        return 1 if kq["thieu_du_lieu"] or any(x["duoi_luong_toi_thieu"] for x in kq["phuong_an"]) else 0
    except ThieuDuLieu as e:
        print(json.dumps({"loi": str(e)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    sys.exit(main())
