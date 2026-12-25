"""Skill 27 hr-tinh-luong: bảng lương nháp một kỳ, tách pháp nhân, mỗi cột một công thức. Chỉ Skill 27 gọi.

Hệ số làm thêm, lương tối thiểu, trần khấu trừ, bảo hiểm, thuế đọc từ DL05 theo ngày của kỳ; bảo hiểm và thuế gọi module bhxh, thue_tncn.
Công chuẩn và giờ chuẩn của cả tháng (công chuẩn × giờ một ngày) là chính sách công ty: truyền vào. Ô KPI trống ghi "CHƯA CHỐT", không tự điền.
Tệp vào (MA_NS mỗi người một dòng): PHAP_NHAN, LUONG_HD, CONG_HUONG_LUONG, GIO_NT, GIO_NN, GIO_LE, GIO_DEM, GIO_THEM_DEM_NT, GIO_THEM_DEM_NN,
  GIO_THEM_DEM_LE, PHU_CAP, HO_TRO_KHONG_THUE, TIEN_KPI, THUONG, LUONG_DONG, QUY, NGHI_KHONG_LUONG, LOAI, SO_NPT, KHAU_TRU, VAN_BAN_KHAU_TRU
  GIO_THEM_DEM_*: phần giờ làm thêm rơi vào ban đêm, đã nằm trong GIO_NT, GIO_NN, GIO_LE. GIO_DEM: giờ làm ban đêm trong giờ bình thường.
  Người không có khoản nào thì ghi 0; ô trống ở cột bắt buộc là thiếu dữ liệu.
Dùng: python luong.py tinh --ds <tệp> --dl05 <tệp> --ky 2026-12 --ngay-tra 08/01/2027 --cong-chuan 24 --gio-chuan 192 --vung "Vùng I" [--ra bang.xlsx]
Mã thoát 0 đủ; 1 còn điểm phải duyệt; 2 lỗi.
"""
from __future__ import annotations

import argparse
import calendar
import json
import re
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bhxh  # noqa: E402
import thue_tncn  # noqa: E402
from ngay_lam_viec import doc_ngay  # noqa: E402
from so_tien import ThieuDuLieu, can_cot, doc, so_vn, tham_so_ngay, tien, tron  # noqa: E402
from tham_so import doc_bang  # noqa: E402

BAT_BUOC = ("LUONG_HD", "CONG_HUONG_LUONG", "GIO_NT", "GIO_NN", "GIO_LE", "PHU_CAP", "HO_TRO_KHONG_THUE", "THUONG", "LUONG_DONG", "KHAU_TRU")
TUY_CHON = ("GIO_DEM", "GIO_THEM_DEM_NT", "GIO_THEM_DEM_NN", "GIO_THEM_DEM_LE", "NGHI_KHONG_LUONG")
PHAT = re.compile(r"(phạt|đi muộn|về sớm|quên chấm|vi phạm nội quy)", re.I)
COT = [("luong_cong", "Lương theo công"), ("lam_them", "Làm thêm, làm đêm"), ("phu_cap", "Phụ cấp"), ("ho_tro", "Hỗ trợ không tính thuế"), ("kpi", "KPI"),
       ("thuong", "Thưởng"), ("tong_thu", "Tổng thu nhập"), ("bao_hiem", "Bảo hiểm"), ("thue", "Thuế TNCN"), ("khau_tru", "Khấu trừ"), ("thuc_linh", "Thực lĩnh")]


def lay_tham_so(dl05, cuoi: date, tra: date, vung: str) -> dict:
    hs = {k: tham_so_ngay(dl05, f"TS-LAMTHEM-{v}", cuoi) / 100 for k, v in
          {"NT": "HESO-NGAYTHUONG", "NN": "HESO-NGHITUAN", "LE": "HESO-LE", "DEM": "DEM", "DEM_THEM": "DEM-THEM"}.items()}
    return {"HS": hs, "LTT": tham_so_ngay(dl05, "TS-LTT", cuoi, vung), "TRAN_KT": tham_so_ngay(dl05, "TS-LUONG-KHAUTRU", cuoi),
            "BH": bhxh.lay_tham_so(dl05, cuoi), "THUE": thue_tncn.lay_tham_so(dl05, tra)}


def lam_them(v: dict, gio: Decimal, hs: dict) -> int:
    """Theo từng loại giờ; phần đêm cộng thêm 30% và 20% trên đơn giá ban ngày của đúng loại ngày."""
    t = sum(v[f"GIO_{k}"] * hs[k] for k in ("NT", "NN", "LE")) + v["GIO_DEM"] * hs["DEM"]
    t += v["GIO_THEM_DEM_NT"] * (hs["DEM"] + hs["DEM_THEM"])
    t += v["GIO_THEM_DEM_NN"] * (hs["DEM"] + hs["DEM_THEM"] * hs["NN"]) + v["GIO_THEM_DEM_LE"] * (hs["DEM"] + hs["DEM_THEM"] * hs["LE"])
    return tron(gio * t)


def tinh(ds: list[dict], dl05: list[dict], ky: str, ngay_tra: date, cong_chuan: Decimal, gio_chuan: Decimal, vung: str) -> dict:
    can_cot(ds, "MA_NS", "PHAP_NHAN", "TIEN_KPI", "QUY", "LOAI", "SO_NPT", "VAN_BAN_KHAU_TRU", *BAT_BUOC)
    cot_phat = [c for c in ds[0] if PHAT.search(c.replace("_", " ")) or "PHAT" in c.upper().split("_")]
    if cot_phat:
        raise ThieuDuLieu("Tệp có cột tiền phạt: " + ", ".join(cot_phat) + ". Không đưa tiền phạt vào bảng lương")
    if not 4 <= gio_chuan / cong_chuan <= 10:
        raise ThieuDuLieu(f"Giờ chuẩn {gio_chuan} không khớp công chuẩn {cong_chuan}: giờ chuẩn là giờ của CẢ THÁNG "
                          f"(công chuẩn × giờ một ngày, ví dụ {cong_chuan} × 8 = {cong_chuan * 8}), không phải giờ một ngày")
    nam, thang = int(ky[:4]), int(ky[-2:])
    cuoi = date(nam, thang, calendar.monthrange(nam, thang)[1])
    ts = lay_tham_so(dl05, cuoi, ngay_tra, vung)
    dong, duyet, thieu, da = [], [], [], set()
    for r in ds:
        ma, pn = r["MA_NS"], r["PHAP_NHAN"]
        if (pn, ma) in da:
            raise ThieuDuLieu(f"{ma} có hai dòng trong {pn}")
        da.add((pn, ma))
        v = {c: so_vn(r[c]) for c in BAT_BUOC}
        trong = [c for c in BAT_BUOC if v[c] is None]
        v.update({c: so_vn(r.get(c, "")) or Decimal(0) for c in TUY_CHON})
        quy = bhxh.doc_quy(r["QUY"])
        if quy is None:
            trong.append("QUY")
        npt = so_vn(r["SO_NPT"])
        if npt is None and str(r["LOAI"]).upper() == "HOPDONG":
            trong.append("SO_NPT")
        if str(r["LOAI"]).upper() != "HOPDONG":
            trong.append("LOAI khác HOPDONG: tính thuế riêng bằng thue_tncn.py")
        if trong:
            thieu.append({"ma": ma, "phap_nhan": pn, "thieu": trong})
            continue
        if v["LUONG_HD"] < ts["LTT"]:
            duyet.append({"ma": ma, "van_de": f"Lương hợp đồng dưới lương tối thiểu vùng {tien(ts['LTT'])} đồng: dừng, sửa mức lương trước"})
        if v["CONG_HUONG_LUONG"] > cong_chuan:
            duyet.append({"ma": ma, "van_de": "Công hưởng lương lớn hơn công chuẩn: kiểm lại công, không trả quá một tháng lương"})
        k = {"ma": ma, "phap_nhan": pn, "cong": float(v["CONG_HUONG_LUONG"]), "luong_hd": tron(v["LUONG_HD"]),
             "luong_cong": tron(v["LUONG_HD"] * v["CONG_HUONG_LUONG"] / cong_chuan), "lam_them": lam_them(v, v["LUONG_HD"] / gio_chuan, ts["HS"]),
             "phu_cap": tron(v["PHU_CAP"]), "ho_tro": tron(v["HO_TRO_KHONG_THUE"]), "thuong": tron(v["THUONG"])}
        bh = bhxh.tinh_nguoi(v["LUONG_DONG"], quy, ts["BH"], v["NGHI_KHONG_LUONG"])
        k["bao_hiem"], k["bao_hiem_cty"], k["kpcd"] = bh["tong_nld"], bh["tong_cty"], bh["kpcd"]
        kpi = so_vn(r["TIEN_KPI"])
        if kpi is None:
            k.update(kpi="CHƯA CHỐT", tong_thu="CHƯA CHỐT", thue="CHƯA CHỐT", khau_tru="CHƯA CHỐT", thuc_linh="CHƯA CHỐT")
            duyet.append({"ma": ma, "van_de": "KPI chưa khoá: chưa ra thực lĩnh"})
            dong.append(k)
            continue
        k["kpi"] = tron(kpi)
        k["tong_thu"] = k["luong_cong"] + k["lam_them"] + k["phu_cap"] + k["ho_tro"] + k["kpi"] + k["thuong"]
        k["thue"] = thue_tncn.tinh_nguoi(k["tong_thu"], k["lam_them"] + k["ho_tro"], k["bao_hiem"], int(npt), ts["THUE"])["thue"]
        kt, vb = tron(v["KHAU_TRU"]), str(r["VAN_BAN_KHAU_TRU"]).strip()
        con = k["tong_thu"] - k["bao_hiem"] - k["thue"]
        if kt and (not vb or PHAT.search(vb)):
            duyet.append({"ma": ma, "van_de": f"Khấu trừ {tien(kt)} đồng " + ("là tiền phạt: không trừ" if PHAT.search(vb) else "chưa có văn bản: không trừ")})
            kt = 0
        if kt * 100 > con * ts["TRAN_KT"]:
            muc = int(con * ts["TRAN_KT"] / 100)
            duyet.append({"ma": ma, "van_de": f"Khấu trừ {tien(kt)} đồng quá {ts['TRAN_KT']}% thực trả: kỳ này trừ nhiều nhất {tien(muc)} đồng, phần còn lại hỏi duyệt"})
            kt = muc
        k["khau_tru"], k["thuc_linh"] = kt, con - kt
        if k["thuc_linh"] < 0:
            duyet.append({"ma": ma, "van_de": "Thực lĩnh âm: dừng dòng này, kiểm công và khoản trừ"})
        dong.append(k)
    tong = {}
    for k in dong:
        t = tong.setdefault(k["phap_nhan"], {"so_nguoi": 0, "chua_chot": 0, **{c: 0 for c, _ in COT}, "bao_hiem_cty": 0, "kpcd": 0})
        t["so_nguoi"] += 1
        if k["thuc_linh"] == "CHƯA CHỐT":  # tiền của người chưa chốt không vào tổng, để cộng ngang luôn khớp
            t["chua_chot"] += 1
            continue
        for c in [c for c, _ in COT] + ["bao_hiem_cty", "kpcd"]:
            t[c] += k[c]
    for pn, t in tong.items():
        if t["tong_thu"] - t["bao_hiem"] - t["thue"] - t["khau_tru"] != t["thuc_linh"]:
            raise ThieuDuLieu(f"{pn}: tổng dòng không khớp tổng cột")
    return {"ky": ky, "ngay_tra": f"{ngay_tra:%d/%m/%Y}", "cong_chuan": float(cong_chuan), "dong": dong, "tong": tong, "diem_can_duyet": duyet, "thieu": thieu,
            "ket_luan": "ĐỦ ĐỂ CHUYỂN ĐỐI SOÁT" if not duyet and not thieu else f"NHÁP: {len(duyet)} điểm cần duyệt, {len(thieu)} người thiếu dữ liệu"}


def ghi_excel(kq: dict, ra: str) -> None:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font

    wb = Workbook()
    wb.remove(wb.active)
    dau = ["Mã", "Lương hợp đồng", "Công", *[t for _, t in COT]]
    for pn in kq["tong"]:
        ws = wb.create_sheet(pn[:31])
        ws.append(["Công chuẩn", kq["cong_chuan"], "", f"Kỳ {kq['ky']} · NHÁP, chưa đối soát · tổng dưới cùng không gồm người CHƯA CHỐT"])
        ws.append(dau)
        for k in (x for x in kq["dong"] if x["phap_nhan"] == pn):
            i = ws.max_row + 1
            chot = k["thuc_linh"] != "CHƯA CHỐT"
            ws.append([k["ma"], k["luong_hd"], k["cong"], f"=ROUND(B{i}*C{i}/$B$1,0)", k["lam_them"], k["phu_cap"], k["ho_tro"], k["kpi"], k["thuong"],
                       f"=SUM(D{i}:I{i})" if chot else "CHƯA CHỐT", k["bao_hiem"], k["thue"], k["khau_tru"], f"=J{i}-K{i}-L{i}-M{i}" if chot else "CHƯA CHỐT"])
        n = ws.max_row
        ws.append(["Tổng", "", "", *[f'=SUMIF($N$3:$N${n},"<>CHƯA CHỐT",{c}3:{c}{n})' for c in "DEFGHIJKLMN"]])
        for hang in ws.iter_rows(min_row=2, max_row=2):
            for c in hang:
                c.font, c.alignment = Font(bold=True), Alignment(wrap_text=True, vertical="center")
        for hang in ws.iter_rows(min_row=3):
            for c in hang[1:2] + hang[3:]:
                c.number_format = "#,##0"
        ws.freeze_panes = "B3"
        for i in range(1, 15):
            ws.column_dimensions[ws.cell(2, i).column_letter].width = 10 if i in (1, 3) else 15
    ws = wb.create_sheet("DIEM_CAN_DUYET")
    ws.append(["Mã", "Vấn đề"])
    for d in kq["diem_can_duyet"]:
        ws.append([d["ma"], d["van_de"]])
    for t in kq["thieu"]:
        ws.append([t["ma"], "Thiếu: " + ", ".join(t["thieu"])])
    ws.column_dimensions["B"].width = 90
    ws = wb.create_sheet("NGUON_COT")
    ws.append(["Cột", "Cách tính", "Nguồn"])
    for d in (("Lương theo công", "Lương hợp đồng × công hưởng lương ÷ công chuẩn", "DL14, DL15, DL18"), ("Làm thêm, làm đêm", "Giờ hợp lệ × lương giờ × hệ số", "DL18, DL05 › TS-LAMTHEM-*"),
              ("KPI", "Quỹ KPI × điểm đã khoá", "DL19"), ("Thưởng", "Bảng thưởng đã duyệt", "DL20"), ("Bảo hiểm", "Mức đóng × tỷ lệ người lao động", "DL22, DL05 › TS-BHXH-*"),
              ("Thuế TNCN", "Luỹ tiến sau giảm trừ", "DL23, DL05 › TS-GTGC, TS-BIEUTHUE"), ("Khấu trừ", "Có văn bản, trong trần", "Văn bản ghi ở cột VAN_BAN_KHAU_TRU")):
        ws.append(list(d))
    for c, w in zip("ABC", (22, 52, 44)):
        ws.column_dimensions[c].width = w
    wb.save(ra)


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="lenh", required=True)
    a = sub.add_parser("tinh")
    for x in ("--ds", "--dl05", "--ky", "--ngay-tra", "--cong-chuan", "--gio-chuan"):
        a.add_argument(x, required=True)
    a.add_argument("--vung", default="Vùng I")
    a.add_argument("--ra", default="")
    n = p.parse_args(argv)
    try:
        nt, cc, gc = doc_ngay(n.ngay_tra), so_vn(n.cong_chuan), so_vn(n.gio_chuan)
        if not nt or not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", n.ky) or not cc or not gc or cc <= 0 or gc <= 0:
            raise ThieuDuLieu("Kỳ, ngày trả, công chuẩn hoặc giờ chuẩn không hợp lệ")
        kq = tinh(doc(n.ds), doc_bang(n.dl05), n.ky, nt, cc, gc, n.vung)
        if n.ra:
            ghi_excel(kq, n.ra)
        print(json.dumps(kq, ensure_ascii=False, indent=1))
        return 1 if kq["diem_can_duyet"] or kq["thieu"] else 0
    except ThieuDuLieu as e:
        print(json.dumps({"loi": str(e)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    sys.exit(main())
