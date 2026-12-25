"""Module bảo vệ dữ liệu. Chủ: Skill 11 hr-bao-ve-du-lieu. Chỉ Skill 11 gọi.

Không chứa tham số luật hay chính sách: hạn báo sự cố (DL05 › TS-DLCN-SUCO-HAN), hạn xoá CV (DL08 › CS-DLCN-XOA-CV),
danh sách người được xem thư mục mật (HCNS quyết) đều truyền vào.

Lệnh:
  ra-quyen <quyen.csv> --chu <email,...> [--duoc-phep <email,...>] [--da-nghi <email,...>] [--mien <tên miền công ty>] [--ra phieu.xlsx]
      quyen.csv: một dòng một quyền, cột tep, thu_muc, muc_bao_mat (M1/M2/M3; trống mà thư mục có "_MAT" thì M3),
      loai_quyen (user|group|domain|anyone), nguoi (email, nhóm hoặc tên miền), vai_tro (owner|writer|commenter|reader).
  den-han-xoa <ds.csv> --ngay <YYYY-MM-DD> [--sap 30] [--sau-ngay N] [--dong-y-thang M]
      ds.csv: cột ma, loai, ngay_moc, han_xoa, ngay_da_xoa, dong_y_luu, giu_theo_luat. Hạn trống thì tính từ ngay_moc khi
      có --sau-ngay (đồng ý lưu thì --dong-y-thang); không có thì xếp "CHƯA CÓ HẠN".
  su-co --phat-hien "YYYY-MM-DD HH:MM" [--han-gio H] [--bay-gio "YYYY-MM-DD HH:MM"]
In JSON. Mã thoát 0; ra-quyen trả 2 khi còn phát hiện mức CAO.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from che_danh import quet_ten_tep  # noqa: E402
from ngay_lam_viec import doc_ngay, them_thang  # noqa: E402

THU_TU = {"CAO": 0, "TRUNG BÌNH": 1, "THẤP": 2}


def _ds(s: str | None) -> set[str]:
    return {x.strip().lower() for x in (s or "").split(",") if x.strip()}


def _doc_csv(p: Path) -> list[dict]:
    with open(p, encoding="utf-8-sig", newline="") as f:
        return [{(k or "").strip(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]


# ---------- rà quyền chia sẻ ----------
def ra_quyen(dong: list[dict], chu: set[str], duoc_phep: set[str] | None = None, da_nghi: set[str] | None = None,
             mien: str | None = None) -> dict:
    duoc_phep, da_nghi = duoc_phep or set(), da_nghi or set()
    mien = (mien or "").lower().lstrip("@")
    phat_hien = []

    def ghi(r, muc, van_de, viec):
        phat_hien.append({"tep": r.get("tep", ""), "thu_muc": r.get("thu_muc", ""), "nguoi": r.get("nguoi", ""),
                          "vai_tro": r.get("vai_tro", ""), "muc_bao_mat": r["_muc"], "muc": muc, "van_de": van_de, "viec": viec})

    tep_da_xet = set()
    for r in dong:
        m = (r.get("muc_bao_mat") or "").upper()
        if not m:
            m = "M3" if "_MAT" in (r.get("thu_muc", "") + "/" + r.get("tep", "")).upper() else "CHƯA RÕ"
        r["_muc"] = m
        loai = (r.get("loai_quyen") or "").lower()
        nguoi = (r.get("nguoi") or "").lower()
        vai = (r.get("vai_tro") or "").lower()
        if loai == "anyone":
            if m == "M1":
                ghi(r, "THẤP", "Liên kết công khai với tài liệu nội bộ M1 (ví dụ tin tuyển dụng)", "HCNS xác nhận cố ý công khai; không thì tắt")
            else:
                ghi(r, "CAO", "Liên kết công khai (ai có đường dẫn cũng mở được)", "Tắt chia sẻ theo đường liên kết ngay")
            continue
        if vai == "owner" or nguoi in chu:
            continue
        if nguoi in da_nghi:
            ghi(r, "CAO", "Người đã nghỉ hoặc đổi việc vẫn còn quyền", "Gỡ quyền; chuyển hr-quan-ly-tai-san ghi thu hồi")
            continue
        if loai == "domain":
            ghi(r, "CAO" if m == "M3" else "TRUNG BÌNH", "Chia sẻ cho cả tên miền / tổ chức", "Gỡ, chỉ chia sẻ đích danh người cần")
            continue
        if m == "M3" and nguoi not in duoc_phep:
            ghi(r, "CAO", "Dữ liệu mật (M3) chia sẻ cho người ngoài danh sách được phép", "Gỡ quyền; HCNS quyết nếu người này cần xem")
            continue
        if mien and loai in ("user", "group") and "@" in nguoi and not nguoi.endswith("@" + mien):
            ghi(r, "TRUNG BÌNH" if m in ("M2", "M3") else "THẤP", "Người ngoài tên miền công ty", "Xác nhận còn cần không; không thì gỡ")
            continue
        if vai == "writer" and m in ("M2", "M3"):
            ghi(r, "THẤP", "Quyền sửa với dữ liệu hạn chế, mật", "Xem lại: chỉ cần xem thì hạ xuống quyền xem")
        if m == "CHƯA RÕ":
            ghi(r, "THẤP", "Chưa xác định mức bảo mật của tệp", "HCNS xếp mức M1/M2/M3")
    for r in dong:
        k = (r.get("thu_muc", ""), r.get("tep", ""))
        if k in tep_da_xet or not r.get("tep"):
            continue
        tep_da_xet.add(k)
        if r["_muc"] in ("M2", "M3") and quet_ten_tep([r["tep"]]):
            ghi(r, "TRUNG BÌNH", "Tên tệp chứa họ tên hoặc số định danh (BH-11-01)", "Đổi tên tệp, dùng mã nhân sự / mã ứng viên")
    phat_hien.sort(key=lambda x: (THU_TU[x["muc"]], x["thu_muc"], x["tep"]))
    dem = {k: sum(1 for x in phat_hien if x["muc"] == k) for k in THU_TU}
    so_tep = len({(r.get("thu_muc", ""), r.get("tep", "")) for r in dong})
    return {"so_quyen": len(dong), "so_tep": so_tep, "dem": dem, "lien_ket_cong_khai": sum(1 for x in phat_hien if x["van_de"].startswith("Liên kết công khai")),
            "phat_hien": phat_hien}


def ghi_excel(kq: dict, dong: list[dict], ra: Path, tieu_de: str = "Phiếu rà quyền chia sẻ") -> None:
    import openpyxl
    from openpyxl.styles import Font, PatternFill
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "TOM_TAT"
    for r in [[tieu_de], ["Số tệp đã rà", kq["so_tep"]], ["Số quyền đã rà", kq["so_quyen"]],
              ["Liên kết công khai", kq["lien_ket_cong_khai"]], ["Phát hiện mức CAO", kq["dem"]["CAO"]],
              ["Phát hiện mức TRUNG BÌNH", kq["dem"]["TRUNG BÌNH"]], ["Phát hiện mức THẤP", kq["dem"]["THẤP"]],
              ["Ghi chú", "Gỡ quyền, xoá là việc của HCNS; ghi bằng chứng (ảnh chụp mục Chia sẻ sau khi gỡ) vào cột BANG_CHUNG"]]:
        ws.append(r)
    ws["A1"].font = Font(bold=True, size=13)
    ws2 = wb.create_sheet("PHAT_HIEN")
    cot = ["MUC", "THU_MUC", "TEP", "NGUOI", "VAI_TRO", "MUC_BAO_MAT", "VAN_DE", "VIEC", "NGAY_GO", "BANG_CHUNG"]
    ws2.append(cot)
    to = {"CAO": "F8CBAD", "TRUNG BÌNH": "FFE699", "THẤP": "E2EFDA"}
    for x in kq["phat_hien"]:
        ws2.append([x["muc"], x["thu_muc"], x["tep"], x["nguoi"], x["vai_tro"], x["muc_bao_mat"], x["van_de"], x["viec"], "", ""])
        ws2.cell(ws2.max_row, 1).fill = PatternFill("solid", fgColor=to[x["muc"]])
    ws3 = wb.create_sheet("TOAN_BO")
    cot3 = ["thu_muc", "tep", "muc_bao_mat", "loai_quyen", "nguoi", "vai_tro"]
    ws3.append([c.upper() for c in cot3])
    for r in dong:
        ws3.append([r.get(c, "") if c != "muc_bao_mat" else r.get("_muc", "") for c in cot3])
    for w in (ws2, ws3):
        for c in w[1]:
            c.font = Font(bold=True)
    wb.save(ra)


# ---------- danh sách đến hạn xoá ----------
def den_han_xoa(dong: list[dict], hom_nay: date, sap: int = 30, sau_ngay: int | None = None,
                dong_y_thang: int | None = None) -> dict:
    nhom = {"QUÁ HẠN": [], "ĐẾN HẠN": [], "SẮP ĐẾN": [], "CHƯA CÓ HẠN": [], "GIỮ THEO LUẬT": []}
    for r in dong:
        if doc_ngay(r.get("ngay_da_xoa")):
            continue
        x = {"ma": r.get("ma", ""), "loai": r.get("loai", "")}
        if r.get("giu_theo_luat"):
            nhom["GIỮ THEO LUẬT"].append({**x, "can_cu": r["giu_theo_luat"]})
            continue
        han = doc_ngay(r.get("han_xoa"))
        cach = "theo cột han_xoa"
        moc = doc_ngay(r.get("ngay_moc"))
        if han is None and moc and sau_ngay is not None:
            dong_y = (r.get("dong_y_luu") or "").strip().lower() in ("có", "co", "x", "true", "1", "yes")
            if dong_y and dong_y_thang:
                han, cach = them_thang(moc, dong_y_thang), f"mốc + {dong_y_thang} tháng (đồng ý lưu)"
            else:
                han, cach = moc + timedelta(days=sau_ngay), f"mốc + {sau_ngay} ngày"
        if han is None:
            nhom["CHƯA CÓ HẠN"].append({**x, "viec": "Bổ sung mốc (ngày kết thúc đợt, ngày nghỉ việc…) hoặc hạn xoá"})
            continue
        x.update({"han_xoa": han.isoformat(), "cach_tinh": cach})
        if han < hom_nay:
            nhom["QUÁ HẠN"].append({**x, "qua_ngay": (hom_nay - han).days})
        elif han == hom_nay:
            nhom["ĐẾN HẠN"].append(x)
        elif (han - hom_nay).days <= sap:
            nhom["SẮP ĐẾN"].append(x)
    for v in nhom.values():
        v.sort(key=lambda y: y.get("han_xoa", ""))
    return {"ngay": hom_nay.isoformat(), "dem": {k: len(v) for k, v in nhom.items()}, "nhom": nhom,
            "ghi_chu": "Danh sách để xin duyệt xoá; không tự xoá. Xoá xong ghi ngày, người thực hiện, bằng chứng."}


# ---------- mốc giờ sự cố ----------
def _doc_gio(s: str) -> datetime:
    s = s.strip().replace("T", " ")
    for f in ("%Y-%m-%d %H:%M", "%d/%m/%Y %H:%M", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(s, f)
        except ValueError:
            pass
    raise ValueError(f"Không đọc được giờ '{s}' (dùng YYYY-MM-DD HH:MM hoặc dd/mm/yyyy HH:MM)")


def su_co(phat_hien: datetime, han_gio: float | None, bay_gio: datetime | None = None) -> dict:
    kq = {"phat_hien": phat_hien.strftime("%d/%m/%Y %H:%M"), "canh_bao": []}
    if han_gio is None:
        kq["han_bao_co_quan"] = None
        kq["canh_bao"].append("Chưa có hạn báo đã tra (DL05 › TS-DLCN-SUCO-HAN): không ghi hạn theo trí nhớ; "
                              "trình người quyết ngay, đề nghị hr-kiem-phap-ly tra gấp")
        return kq
    han = phat_hien + timedelta(hours=han_gio)
    kq["han_bao_co_quan"] = han.strftime("%d/%m/%Y %H:%M")
    if bay_gio:
        con = (han - bay_gio).total_seconds() / 3600
        kq["bay_gio"] = bay_gio.strftime("%d/%m/%Y %H:%M")
        kq["con_lai_gio"] = round(con, 1)
        if con < 0:
            kq["canh_bao"].append(f"Đã quá hạn báo {abs(round(con, 1))} giờ: báo ngay, ghi lý do chậm")
        elif con <= 24:
            kq["canh_bao"].append(f"Còn {round(con, 1)} giờ tới hạn báo: trình người quyết trong hôm nay")
    return kq


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="lenh", required=True)
    a1 = sub.add_parser("ra-quyen")
    a1.add_argument("tep")
    a1.add_argument("--chu", required=True)
    a1.add_argument("--duoc-phep", default="")
    a1.add_argument("--da-nghi", default="")
    a1.add_argument("--mien", default="")
    a1.add_argument("--ra")
    a2 = sub.add_parser("den-han-xoa")
    a2.add_argument("tep")
    a2.add_argument("--ngay", required=True)
    a2.add_argument("--sap", type=int, default=30)
    a2.add_argument("--sau-ngay", type=int)
    a2.add_argument("--dong-y-thang", type=int)
    a3 = sub.add_parser("su-co")
    a3.add_argument("--phat-hien", required=True)
    a3.add_argument("--han-gio", type=float)
    a3.add_argument("--bay-gio")
    a = ap.parse_args(argv)
    if a.lenh == "ra-quyen":
        dong = _doc_csv(Path(a.tep))
        kq = ra_quyen(dong, _ds(a.chu), _ds(a.duoc_phep), _ds(a.da_nghi), a.mien)
        if a.ra:
            ghi_excel(kq, dong, Path(a.ra))
            kq["tep_excel"] = a.ra
        print(json.dumps(kq, ensure_ascii=False, indent=1))
        return 2 if kq["dem"]["CAO"] else 0
    if a.lenh == "den-han-xoa":
        kq = den_han_xoa(_doc_csv(Path(a.tep)), date.fromisoformat(a.ngay), a.sap, a.sau_ngay, a.dong_y_thang)
        print(json.dumps(kq, ensure_ascii=False, indent=1))
        return 0
    kq = su_co(_doc_gio(a.phat_hien), a.han_gio, _doc_gio(a.bay_gio) if a.bay_gio else None)
    print(json.dumps(kq, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
