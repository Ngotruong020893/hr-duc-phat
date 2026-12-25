"""Skill 22 hr-xu-ly-nghi-viec: ngày báo trước, trợ cấp thôi việc hoặc mất việc, tiền phép chưa nghỉ, hạn thanh toán.

Script không chứa tham số luật: đọc DL05 (TS-BAOTRUOC-*, TS-TROCAP-*, TS-THANHTOAN-NGHI*). Thiếu dòng ĐÃ TRA thì dừng phần đó.
Dùng:
  python tro_cap.py bao-truoc --dl05 … --ben NLD|CTY --loai KXD|XD12-36|XD-DUOI12|DACTHU-TU12|DACTHU-DUOI12 --ngay-bao … --ngay-nghi-viec … --tuan-lam T2-T7 [--ngay-le "…"]
         (DACTHU: nghề đặc thù, có người quản lý doanh nghiệp; DACTHU-DUOI12 cần thêm --ngay-hop-dong <số ngày của thời hạn hợp đồng>)
  python tro_cap.py tro-cap --dl05 … --loai THOIVIEC|MATVIEC --vao-lam … --nghi … --thang-bhtn <n> --thang-da-tra 0 --thang-khong-tinh 0
         [--luong-bq <đồng>]   (--luong-bq: bình quân tiền lương theo hợp đồng 6 tháng liền kề)
  python tro_cap.py phep --ngay-con <số> --luong-thang-truoc <đồng> --ngay-lam-viec-thang <số>
  python tro_cap.py han --dl05 … --nghi … --tuan-lam T2-T7 [--ngay-le "…"]
Mã thoát 0 đạt; 1 cảnh báo; 2 thiếu, sai đầu vào.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, timedelta
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ngay_lam_viec import cong, dem, doc_ngay, doc_ngay_nghi, doc_tuan, them_thang  # noqa: E402
from so_tien import ThieuDuLieu, so_vn, tham_so_ngay, tien, tron  # noqa: E402
from tham_so import doc_bang, tra  # noqa: E402


def so_thang(vao: date, nghi: date) -> int:
    """Số tháng từ ngày vào làm đến hết ngày làm cuối; phần lẻ của tháng tính là một tháng để không thiệt người lao động."""
    n = 0
    while them_thang(vao, n) <= nghi:
        n += 1
    return n


def du_thang(vao: date, nghi: date) -> int:
    """Số tháng đủ (không làm tròn), dùng để xét điều kiện đủ 12 tháng."""
    n = 0
    while them_thang(vao, n + 1) - timedelta(1) <= nghi:
        n += 1
    return n


def quy_nam(thang: int, moc_le: int) -> Decimal:
    nam, le = divmod(thang, 12)
    return Decimal(nam) + (Decimal(0) if not le else Decimal("0.5") if le <= moc_le else Decimal(1))


def tro_cap(dl05, loai: str, vao: date, nghi: date, thang_bhtn: int, da_tra: int, khong_tinh: int, luong_bq=None) -> dict:
    if nghi < vao:
        raise ThieuDuLieu("Ngày nghỉ trước ngày vào làm")
    lv = so_thang(vao, nghi) - khong_tinh
    dk, le = tham_so_ngay(dl05, "TS-TROCAP-DIEUKIEN", nghi), tham_so_ngay(dl05, "TS-TROCAP-LE", nghi)
    kq = {"loai": "trợ cấp thôi việc" if loai == "THOIVIEC" else "trợ cấp mất việc làm", "thang_lam_viec": lv, "thang_bhtn": thang_bhtn,
          "thang_da_tra": da_tra, "ghi_chu": []}
    du = du_thang(vao, nghi) - khong_tinh
    if du < dk:
        kq.update(so_thang_luong=0, ket_luan=f"Làm việc đủ {du} tháng, chưa đủ {dk} tháng: không có trợ cấp")
        return kq
    con = lv - thang_bhtn - da_tra
    if con < 0:
        raise ThieuDuLieu("Số tháng đóng bảo hiểm thất nghiệp và đã trả lớn hơn số tháng làm việc: kiểm lại sổ BHXH")
    nam = quy_nam(con, int(le))
    hs = tham_so_ngay(dl05, f"TS-TROCAP-{loai}", nghi)
    thang = nam * hs
    if loai == "MATVIEC":
        mn = tham_so_ngay(dl05, "TS-TROCAP-MATVIEC-MIN", nghi)
        if con and thang < mn:
            thang = mn
            kq["ghi_chu"].append(f"Dưới mức tối thiểu nên trả {mn} tháng lương")
        elif not con:
            kq["ghi_chu"].append("Đã đóng bảo hiểm thất nghiệp đủ thời gian: hỏi hr-kiem-phap-ly có áp mức tối thiểu không")
    kq.update(thang_tinh=con, so_nam_tinh=float(nam), so_thang_luong=float(thang), cach_tinh=f"{nam} năm × {hs} tháng lương")
    if luong_bq is not None:
        kq["so_tien"] = tien(thang * Decimal(luong_bq)) + " đồng"
        kq["ghi_chu"].append("Có tiền lương: mức M3, lưu _MAT")
    else:
        kq["ghi_chu"].append("Chưa có tiền lương bình quân 6 tháng theo hợp đồng: chưa ra số tiền")
    kq["ghi_chu"].append("Kiểm trường hợp không được hưởng: đủ điều kiện hưu, tự ý bỏ việc, đơn phương trái luật")
    return kq


def bao_truoc(dl05, ben: str, loai: str, bao: date, nghi: date, tuan, le, ngay_hd: int = 0) -> dict:
    dac_thu = loai.startswith("DACTHU")   # áp cho cả hai bên, mã không có NLD hay CTY
    ma = f"TS-BAOTRUOC-{loai}" if dac_thu else f"TS-BAOTRUOC-{ben}-{loai}"
    if loai == "DACTHU-DUOI12":           # tham số là phân số của thời hạn hợp đồng
        ds = [r for r in tra(dl05, ma, bao) if r["MA_TS"] == ma]
        if len(ds) != 1 or "/" not in ds[0]["GIA_TRI"]:
            raise ThieuDuLieu(f"DL05 không có đúng một dòng ĐÃ TRA còn hiệu lực của {ma}: chuyển hr-kiem-phap-ly tra")
        if ngay_hd <= 0:
            raise ThieuDuLieu("Nghề đặc thù, hợp đồng dưới 12 tháng: cần --ngay-hop-dong (số ngày của thời hạn hợp đồng)")
        tu, mau = (int(x) for x in ds[0]["GIA_TRI"].split("/"))
        can, don_vi = Decimal(-(-ngay_hd * tu // mau)), "ngày"
    else:
        can = tham_so_ngay(dl05, ma, bao)
        don_vi = tra(dl05, ma, bao)[0]["DON_VI"]
    if "làm việc" in don_vi.lower():
        co, som = dem(bao, nghi, tuan, le), cong(bao, int(can), tuan, le)
    else:
        co, som = (nghi - bao).days, bao + timedelta(int(can))
    return {"can": f"{can} {don_vi}", "co": co, "ngay_nghi_som_nhat": f"{som:%d/%m/%Y}",
            "ket_luan": "ĐỦ" if co >= can else f"THIẾU {can - co} ngày", "ghi_chu": "Không tính ngày báo. Hai bên thoả thuận bằng văn bản thì được rút ngắn."
            + ("" if dac_thu else " Người quản lý doanh nghiệp hoặc nghề đặc thù khác thì tính lại với --loai DACTHU-TU12 hoặc DACTHU-DUOI12.")}


def phep(ngay_con, luong, ngay_thang) -> dict:
    if not ngay_thang or ngay_thang <= 0:
        raise ThieuDuLieu("Số ngày làm việc bình thường của tháng trước liền kề phải lớn hơn 0")
    if ngay_con < 0:
        raise ThieuDuLieu("Số ngày phép còn lại âm: không tính tiền phép")
    return {"cach_tinh": f"{tien(luong)} ÷ {ngay_thang} × {ngay_con}", "so_tien": tien(luong / ngay_thang * ngay_con) + " đồng",
            "tron_dong": tron(luong / ngay_thang * ngay_con)}


def han(dl05, nghi: date, tuan, le) -> dict:
    a, b = tham_so_ngay(dl05, "TS-THANHTOAN-NGHI", nghi), tham_so_ngay(dl05, "TS-THANHTOAN-NGHI-KEODAI", nghi)
    return {"thanh_toan": f"{cong(nghi, int(a), tuan, le):%d/%m/%Y}", "keo_dai_toi_da": f"{nghi + timedelta(int(b)):%d/%m/%Y}",
            "canh_bao": [] if le else ["Chưa trừ ngày lễ: chưa có danh sách ngày nghỉ"],
            "ghi_chu": "Kéo dài chỉ trong các trường hợp luật liệt kê, không tự chọn mốc sau"}


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="lenh", required=True)
    a = sub.add_parser("bao-truoc")
    for x in ("--dl05", "--ngay-bao", "--ngay-nghi-viec", "--tuan-lam"):
        a.add_argument(x, required=True)
    a.add_argument("--ben", choices=["NLD", "CTY"], required=True)
    a.add_argument("--loai", choices=["KXD", "XD12-36", "XD-DUOI12", "DACTHU-TU12", "DACTHU-DUOI12"], required=True)
    a.add_argument("--ngay-hop-dong", type=int, default=0)
    b = sub.add_parser("tro-cap")
    for x in ("--dl05", "--vao-lam", "--nghi"):
        b.add_argument(x, required=True)
    b.add_argument("--loai", choices=["THOIVIEC", "MATVIEC"], required=True)
    b.add_argument("--thang-bhtn", type=int, required=True)
    b.add_argument("--thang-da-tra", type=int, required=True)
    b.add_argument("--thang-khong-tinh", type=int, default=0)
    b.add_argument("--luong-bq", default="")
    c = sub.add_parser("phep")
    for x in ("--ngay-con", "--luong-thang-truoc", "--ngay-lam-viec-thang"):
        c.add_argument(x, required=True)
    d = sub.add_parser("han")
    for x in ("--dl05", "--nghi", "--tuan-lam"):
        d.add_argument(x, required=True)
    for s in (a, d):
        s.add_argument("--ngay-le", default="")
    n = p.parse_args(argv)

    def ngay(s):
        x = doc_ngay(s)
        if not x:
            raise ThieuDuLieu(f"Ngày '{s}' không đọc được (dùng dd/mm/yyyy)")
        return x

    try:
        if n.lenh == "phep":
            kq = phep(so_vn(n.ngay_con), so_vn(n.luong_thang_truoc), so_vn(n.ngay_lam_viec_thang))
        elif n.lenh == "tro-cap":
            kq = tro_cap(doc_bang(n.dl05), n.loai, ngay(n.vao_lam), ngay(n.nghi), n.thang_bhtn, n.thang_da_tra, n.thang_khong_tinh, so_vn(n.luong_bq))
        else:
            le, tuan = doc_ngay_nghi(n.ngay_le) if n.ngay_le else set(), doc_tuan(n.tuan_lam)
            kq = han(doc_bang(n.dl05), ngay(n.nghi), tuan, le) if n.lenh == "han" else bao_truoc(
                doc_bang(n.dl05), n.ben, n.loai, ngay(n.ngay_bao), ngay(n.ngay_nghi_viec), tuan, le, n.ngay_hop_dong)
        print(json.dumps(kq, ensure_ascii=False, indent=1))
        return 1 if kq.get("canh_bao") or str(kq.get("ket_luan", "")).startswith("THIẾU") else 0
    except ThieuDuLieu as e:
        print(json.dumps({"loi": str(e)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    sys.exit(main())
