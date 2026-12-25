"""Skill 43 hr-quan-ly-lao-dong-dac-thu: tính mốc ngày cho người thuộc diện được bảo vệ.

Script không chứa tham số luật. Truyền vào từ DL05 (dòng ĐÃ TRA còn hiệu lực):
  --thang-cam TS-DACTHU-DEM-THAI · --nghi-truoc TS-DACTHU-THAI-SAN-TRUOC · --nghi TS-DACTHU-THAI-SAN (theo lần sinh)
  --den-thang TS-DACTHU-DEM-CON · --tuoi-huu TS-DACTHU-TUOI-HUU (dòng đúng giới, đúng năm) · --chu-ky TS-DACTHU-KHAM-SK

Tháng thai kỳ: luật không nêu cách đếm. Script đếm theo chiều có lợi cho người lao động (mỗi tháng thai 4 tuần, thai kỳ
280 ngày tính lùi từ ngày dự sinh) để mốc bảo vệ đến sớm nhất; giấy khám ghi tuần thai hoặc tháng thai thì theo giấy khám.

Dùng:
  python moc_dac_thu.py thai --du-sinh 20/05/2027 --thang-cam <n> --nghi-truoc <tháng> [--hom-nay …]
  python moc_dac_thu.py con --ngay-sinh-con 20/05/2027 --den-thang <n> [--bat-dau-nghi 10/05/2027 --nghi <tháng>] [--hom-nay …]
  python moc_dac_thu.py tuoi --ngay-sinh 12/03/1965 --hom-nay 21/12/2026 [--tuoi-huu "61 tuổi 6 tháng"]
  python moc_dac_thu.py kham --lan-cuoi 10/07/2026 --chu-ky <tháng> [--hom-nay …]
In JSON, không in lại ngày sinh. Mã thoát 0; 2 khi dữ liệu vào cần hỏi lại.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ngay_lam_viec import doc_ngay, them_thang  # noqa: E402

THAI_KY = 280  # ngày, quy ước đếm thai thông dụng (40 tuần), không phải tham số luật


def ng(d: date) -> str:
    return f"{d:%d/%m/%Y}"


def muc(ten: str, d: date, hom_nay: date | None) -> dict:
    ra = {"moc": ten, "ngay": ng(d)}
    if hom_nay:
        n = (d - hom_nay).days
        ra["tinh_trang"] = "đã tới" if n <= 0 else f"còn {n} ngày"
    return ra


def thai(du_sinh: date, thang_cam: int, nghi_truoc: int, hom_nay: date | None = None) -> dict:
    dau = du_sinh - timedelta(days=THAI_KY)
    loi = []
    if hom_nay and not dau <= hom_nay <= du_sinh + timedelta(days=21):
        loi.append("Ngày dự sinh không khớp thai kỳ tại hôm nay (quá xa hoặc đã qua): hỏi lại; đã sinh thì dùng lệnh 'con'")
    cam = dau + timedelta(days=28 * (thang_cam - 1))
    return {"moc": [muc(f"Đầu tháng thai thứ {thang_cam}: không làm đêm, thêm giờ, công tác xa; người lao động đồng ý cũng không được", cam, hom_nay),
                    muc("Sớm nhất được nghỉ trước sinh", them_thang(du_sinh, -nghi_truoc), hom_nay),
                    muc("Ngày dự sinh", du_sinh, hom_nay)],
            "loi": loi,
            "luu_y": "Ngoại lệ 'người lao động đồng ý' (BLLĐ Điều 137 khoản 1 điểm b) chỉ dành cho người đang nuôi con dưới 12 tháng, không dành cho người mang thai (điểm a)",
            "cach_dem": "Tháng thai 4 tuần, đếm lùi 280 ngày từ ngày dự sinh; giấy khám ghi tuần thai thì theo giấy khám"}


def con(ngay_sinh: date, den_thang: int, bat_dau_nghi: date | None = None, nghi: int | None = None,
        hom_nay: date | None = None) -> dict:
    moc, loi = [], []
    if bat_dau_nghi and nghi:
        moc.append(muc(f"Ngày đầu sau {nghi} tháng nghỉ thai sản (dự kiến trở lại)", them_thang(bat_dau_nghi, nghi), hom_nay))
        if bat_dau_nghi > ngay_sinh:
            loi.append("Ngày bắt đầu nghỉ sau ngày sinh: kiểm lại")
    moc.append(muc(f"Con đủ {den_thang} tháng: hết mức bảo vệ người nuôi con nhỏ; trước ngày này làm đêm, thêm giờ, công tác xa chỉ khi người lao động đồng ý", them_thang(ngay_sinh, den_thang), hom_nay))
    return {"moc": moc, "loi": loi}


def doc_tuoi(s: str) -> tuple[int, int]:
    m = re.fullmatch(r"\s*(\d+)\s*tuổi(?:\s*(\d+)\s*tháng)?\s*", s)
    if not m:
        raise SystemExit(f"LỖI: tuổi nghỉ hưu '{s}' phải có dạng '61 tuổi 6 tháng'")
    return int(m.group(1)), int(m.group(2) or 0)


def tuoi(ngay_sinh: date, hom_nay: date, tuoi_huu: str = "") -> dict:
    t = hom_nay.year - ngay_sinh.year - ((hom_nay.month, hom_nay.day) < (ngay_sinh.month, ngay_sinh.day))
    if not 13 <= t <= 100:
        raise SystemExit("LỖI: tuổi tính ra ngoài khoảng 13–100, kiểm lại ngày sinh")
    kq = {"tuoi_tron": t, "dien": "không thuộc diện theo tuổi" if tuoi_huu else "từ đủ 18 tuổi; chưa xét tuổi nghỉ hưu (thiếu --tuoi-huu)",
          "moc": [], "loi": []}
    if t < 18:
        kq["dien"] = "chưa thành niên, chưa đủ 15 tuổi" if t < 15 else "chưa thành niên, từ đủ 15 đến chưa đủ 18 tuổi"
        kq["moc"].append(muc("Đủ 18 tuổi", them_thang(ngay_sinh, 18 * 12), hom_nay))
    if tuoi_huu:
        nam, thang = doc_tuoi(tuoi_huu)
        du = them_thang(ngay_sinh, nam * 12 + thang)
        kq["da_du_tuoi_huu"] = hom_nay >= du
        if hom_nay >= du:
            kq["dien"] = "người lao động cao tuổi"
        elif du.year == hom_nay.year:
            kq["moc"].append(muc("Đủ tuổi nghỉ hưu", du, hom_nay))
        else:
            kq["ghi_chu"] = (f"Chưa đủ tuổi nghỉ hưu trong năm {hom_nay.year}. Tuổi nghỉ hưu đổi theo năm: muốn biết ngày đủ tuổi "
                             "thì tra DL05 › TS-DACTHU-TUOI-HUU của năm sau rồi chạy lại")
    return kq


def kham(lan_cuoi: date, chu_ky: int, hom_nay: date | None = None) -> dict:
    return {"moc": [muc("Khám sức khoẻ lần kế tiếp, chậm nhất", them_thang(lan_cuoi, chu_ky), hom_nay)], "loi": []}


def ngay_vao(s: str, bat_buoc: bool = True) -> date | None:
    if not s and not bat_buoc:
        return None
    d = doc_ngay(s)
    if not d:
        raise SystemExit(f"LỖI: ngày '{s}' không đọc được (dùng dd/mm/yyyy)")
    return d


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="lenh", required=True)
    for ten, ngay_bat, so_bat in (("thai", "--du-sinh", ["--thang-cam", "--nghi-truoc"]), ("con", "--ngay-sinh-con", ["--den-thang"]),
                                  ("tuoi", "--ngay-sinh", []), ("kham", "--lan-cuoi", ["--chu-ky"])):
        s = sub.add_parser(ten)
        s.add_argument(ngay_bat, required=True)
        for x in so_bat:
            s.add_argument(x, type=int, required=True)
        s.add_argument("--hom-nay", default="", required=ten == "tuoi")
        if ten == "con":
            s.add_argument("--bat-dau-nghi", default="")
            s.add_argument("--nghi", type=int)
        if ten == "tuoi":
            s.add_argument("--tuoi-huu", default="")
    a = p.parse_args(argv)
    hn = ngay_vao(a.hom_nay, False)
    if a.lenh == "thai":
        kq = thai(ngay_vao(a.du_sinh), a.thang_cam, a.nghi_truoc, hn)
    elif a.lenh == "con":
        kq = con(ngay_vao(a.ngay_sinh_con), a.den_thang, ngay_vao(a.bat_dau_nghi, False), a.nghi, hn)
    elif a.lenh == "tuoi":
        kq = tuoi(ngay_vao(a.ngay_sinh), hn, a.tuoi_huu)
    else:
        kq = kham(ngay_vao(a.lan_cuoi), a.chu_ky, hn)
    print(json.dumps(kq, ensure_ascii=False, indent=1))
    return 2 if kq["loi"] else 0


if __name__ == "__main__":
    sys.exit(main())
