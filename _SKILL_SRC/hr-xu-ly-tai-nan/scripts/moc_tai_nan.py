"""Skill 45 hr-xu-ly-tai-nan: mốc hạn sau tai nạn lao động; mức bồi thường, trợ cấp tối thiểu công ty phải trả.

Script không chứa tham số luật. Truyền vào từ DL05 (dòng ĐÃ TRA còn hiệu lực):
  --dieu-tra TS-TNLD-DIEUTRA (đúng phạm vi) · --gui TS-TNLD-GUI-BIENBAN · --chi-tra TS-TNLD-CHITRA
  --duoi TS-TNLD-GIAMDINH · --co-ban TS-TNLD-BT-COBAN · --them TS-TNLD-BT-THEM · --toi-da TS-TNLD-BT-TOIDA
  --tro-cap TS-TNLD-TROCAP · --bac hai mốc tỷ lệ suy giảm trong tên dòng TS-TNLD-BT-COBAN (đến …%) và TS-TNLD-BT-THEM (đến …%)
Không có dòng ĐÃ TRA còn hiệu lực thì bỏ trống tham số: script báo thiếu, không tự điền.

Kết quả là MỨC TỐI THIỂU, tính bằng số tháng tiền lương; chỉ nhân ra tiền khi có --luong. Chưa có kết luận giám định thì
không tính. Nguyên nhân chỉ lấy từ biên bản điều tra đã công bố.

Dùng:
  python moc_tai_nan.py moc --nhan-tin 21/12/2026 --dieu-tra <ngày> [--cong-bo 24/12/2026 --gui <n> --tuan-lam T2-T7 --ngay-nghi "…"]
         [--ket-luan 20/02/2027 --chi-tra <ngày>] [--hom-nay …]
         (--ket-luan: ngày có kết luận giám định y khoa; vụ chết người: ngày công bố biên bản điều tra)
  python moc_tai_nan.py muc --ty-le 12 --nguyen-nhan khong-do-nld --duoi <%> --bac <%>,<%> --co-ban <tháng> --them <tháng> --toi-da <tháng> --tro-cap <%> [--luong <đồng/tháng>]
         (--nguyen-nhan: khong-do-nld, gồm cả vụ ngoài công ty do người khác gây ra | do-nld | tren-duong)
In JSON. Mã thoát 0; 2 khi thiếu tham số.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ngay_lam_viec import cong, doc_ngay, doc_ngay_nghi, doc_tuan  # noqa: E402


def ng(d: date) -> str:
    return f"{d:%d/%m/%Y}"


def moc(nhan_tin: date, dieu_tra: int | None, cong_bo: date | None = None, gui: int | None = None, tuan: set[int] | None = None,
        nghi: set[date] | None = None, ket_luan: date | None = None, chi_tra: int | None = None, hom_nay: date | None = None) -> dict:
    loi, canh_bao, ds = [], [], []
    if dieu_tra is None:
        loi.append("Chưa có thời hạn điều tra ĐÃ TRA còn hiệu lực (DL05 › TS-TNLD-DIEUTRA): gọi hr-kiem-phap-ly tra trước, không tự ghi hạn")
    else:
        han = nhan_tin + timedelta(days=dieu_tra)
        ds.append(("Điều tra xong và công bố biên bản", han))
        if cong_bo and cong_bo > han:
            canh_bao.append(f"Công bố {ng(cong_bo)} sau hạn {ng(han)}: kiểm vụ này có được gia hạn không và đã xin trước khi hết hạn chưa; không ghi lùi ngày")
    if cong_bo and gui is not None:
        if not tuan:
            loi.append("Thiếu tuần làm việc (DL08 › CS-GIOLAM) để tính hạn gửi biên bản")
        else:
            ds.append(("Gửi biên bản điều tra và biên bản họp công bố", cong(cong_bo, gui, tuan, nghi or set())))
            if not nghi:
                canh_bao.append("Hạn gửi biên bản chưa trừ ngày lễ (chưa có danh sách ngày nghỉ)")
    if ket_luan and chi_tra is not None:
        ds.append(("Trả bồi thường hoặc trợ cấp", ket_luan + timedelta(days=chi_tra)))
    ds.sort(key=lambda x: x[1])
    ra = []
    for v, d in ds:
        dong = {"viec": v, "han": ng(d)}
        if hom_nay:
            dong["tinh_trang"] = "QUÁ HẠN" if d < hom_nay else f"còn {(d - hom_nay).days} ngày"
        ra.append(dong)
    return {"moc": ra, "loi": loi, "canh_bao": canh_bao}


def muc(ty_le: float, nguyen_nhan: str, duoi: float, bac: tuple[float, float], co_ban: float, them: float, toi_da: float,
        tro_cap: float, luong: int | None = None) -> dict:
    if not 0 <= ty_le <= 100 or ty_le != int(ty_le):
        raise SystemExit("LỖI: tỷ lệ suy giảm phải là số nguyên từ 0 đến 100, đúng như kết luận giám định")
    if not duoi < bac[0] < bac[1] < 100:
        raise SystemExit("LỖI: --bac phải là hai mốc tăng dần, lớn hơn --duoi, ví dụ lấy từ tên hai dòng TS-TNLD-BT-*")
    if ty_le < duoi:
        return {"loai": "không có bồi thường, trợ cấp theo tỷ lệ", "so_thang_luong": 0, "loi": [],
                "ghi_chu": f"Suy giảm dưới {duoi:g}%: công ty vẫn trả chi phí y tế, đủ lương thời gian điều trị và phí giám định "
                           "(nếu công ty giới thiệu đi giám định)"}
    if ty_le <= bac[0]:
        thang, cach = co_ban, f"{co_ban:g}"
    elif ty_le <= bac[1]:
        thang, cach = co_ban + (ty_le - bac[0]) * them, f"{co_ban:g} + ({ty_le:g} − {bac[0]:g}) × {them:g}"
    else:
        thang, cach = toi_da, f"{toi_da:g}"
    loai = "bồi thường"
    if nguyen_nhan != "khong-do-nld":
        thang, cach, loai = thang * tro_cap / 100, f"({cach}) × {tro_cap:g}%", "trợ cấp"
    thang = round(thang, 4)
    kq = {"loai": loai, "so_thang_luong": thang, "cach_tinh": cach, "muc": "TỐI THIỂU", "loi": []}
    if luong is not None:
        kq["so_tien"] = f"{round(luong * thang):,}".replace(",", ".") + " đồng"
        kq["ghi_chu"] = "Kết quả có tiền lương: mức M3, lưu _MAT"
    return kq


def so(s: str) -> float:
    return float(s.replace(",", "."))


def hai_bac(s: str) -> tuple[float, float]:
    a, _, b = s.partition(",")
    return float(a), float(b)


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="lenh", required=True)
    a = sub.add_parser("moc")
    a.add_argument("--nhan-tin", required=True)
    for x in ("--dieu-tra", "--gui", "--chi-tra"):
        a.add_argument(x, type=int)
    for x in ("--cong-bo", "--ket-luan", "--tuan-lam", "--ngay-nghi", "--hom-nay"):
        a.add_argument(x, default="")
    b = sub.add_parser("muc")
    b.add_argument("--ty-le", type=so, required=True)
    b.add_argument("--nguyen-nhan", choices=["khong-do-nld", "do-nld", "tren-duong"], required=True)
    b.add_argument("--bac", type=hai_bac, required=True)
    for x in ("--duoi", "--co-ban", "--them", "--toi-da", "--tro-cap"):
        b.add_argument(x, type=so, required=True)
    b.add_argument("--luong", type=lambda s: int(s.replace(".", "")))
    n = p.parse_args(argv)
    if n.lenh == "moc":
        nt = doc_ngay(n.nhan_tin)
        if not nt:
            raise SystemExit("LỖI: ngày nhận tin báo không đọc được (dùng dd/mm/yyyy)")
        kq = moc(nt, n.dieu_tra, doc_ngay(n.cong_bo), n.gui, doc_tuan(n.tuan_lam) if n.tuan_lam else None,
                 doc_ngay_nghi(n.ngay_nghi) if n.ngay_nghi else set(), doc_ngay(n.ket_luan), n.chi_tra, doc_ngay(n.hom_nay))
    else:
        kq = muc(n.ty_le, n.nguyen_nhan, n.duoi, n.bac, n.co_ban, n.them, n.toi_da, n.tro_cap, n.luong)
    print(json.dumps(kq, ensure_ascii=False, indent=1))
    return 2 if kq["loi"] else 0


if __name__ == "__main__":
    sys.exit(main())
