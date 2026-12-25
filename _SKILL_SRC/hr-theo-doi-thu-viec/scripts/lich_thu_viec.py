"""Skill 19 hr-theo-doi-thu-viec: tính ngày kết thúc thử việc và các mốc theo dõi; kiểm số ngày với ba giới hạn.

Script không chứa tham số luật hay chính sách. Truyền vào:
- Trần luật và đơn vị: DL05 › TS-THUVIEC-<nhóm> (QUANLY, CAODANG, TRUNGCAP, KHAC; nhóm của vị trí theo
  DL11 › QUY_TAC_CHUNG), lấy bằng `tham_so.py tra --ma TS-THUVIEC --ngay <ngày bắt đầu>`; đơn vị đúng cột DON_VI.
- Thử việc tối đa của vị trí: DL11 › VI_TRI › THU_VIEC_TOI_DA.
- Giới hạn của công ty tính bằng tháng: DL08 › CS-TUYEN-THUVIEC-TOIDA (--toi-da-thang).
  Lấy mức ngắn nhất trong ba giới hạn; vượt bất kỳ giới hạn nào là lỗi.
- Tuần làm việc và ngày nghỉ: DL08 › CS-GIOLAM, DL05 › TS-LE, DL08 › CS-TET-<năm>. Bắt buộc khi đơn vị là
  "ngày làm việc"; nên truyền cả khi đơn vị là "ngày" để mốc theo dõi không rơi vào ngày nghỉ.
Mốc theo dõi (thẻ Skill 19): ngày 7, ngày 30, trước ngày kết thúc 10 ngày, ngày kết thúc.

Dùng:
  python lich_thu_viec.py --bat-dau 2027-01-05 --so-ngay 59 --tran 60 --tran-vi-tri 60 --toi-da-thang 2 --tuan-lam T2-T7
  python lich_thu_viec.py --bat-dau 2027-01-05 --so-ngay 6 --tran 6 --don-vi "ngày làm việc" --tuan-lam T2-T7 --ngay-nghi "01/01/2027"
Mã thoát 0 đạt; 2 vượt giới hạn, thiếu tham số hoặc thiếu tuần làm việc.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ngay_lam_viec import cong, doc_ngay_nghi, doc_tuan, het_ky_thang, la_ngay_lam_viec, lien_truoc  # noqa: E402

THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"]


def chuan_don_vi(s: str | None) -> str:
    s = (s or "ngày").strip().lower().replace("-", " ")
    if s in ("ngày làm việc", "ngay lam viec"):
        return "ngày làm việc"
    if s in ("ngày", "ngay"):
        return "ngày"
    raise ValueError(f"Đơn vị '{s}' không hợp lệ: chỉ nhận 'ngày' hoặc 'ngày làm việc' (cột DON_VI của DL05)")


def _nghi(d: date, tuan: set[int] | None, nghi: set[date]) -> bool:
    if tuan:
        return not la_ngay_lam_viec(d, tuan, nghi)
    return d.weekday() >= 5 or d in nghi


def tinh(bat_dau: date, so_ngay: int, tran: int | None, don_vi: str = "ngày", tuan: set[int] | None = None,
         nghi: set[date] | None = None, tran_vi_tri: int | None = None, toi_da_thang: int | None = None) -> dict:
    loi, canh_bao = [], []
    don_vi = chuan_don_vi(don_vi)
    nghi = nghi or set()
    if so_ngay <= 0:
        loi.append("Số ngày thử việc phải > 0")
    if tran is None:
        loi.append("Chưa có trần thử việc (DL05 › TS-THUVIEC-<nhóm>, dòng ĐÃ TRA còn hiệu lực) – không kết luận đúng luật")
    elif so_ngay > tran:
        loi.append(f"Số {don_vi} thỏa thuận {so_ngay} vượt trần luật {tran} {don_vi} của nhóm vị trí (DL05 › TS-THUVIEC)")
    if tran_vi_tri is not None and so_ngay > tran_vi_tri:
        loi.append(f"Số {don_vi} thỏa thuận {so_ngay} vượt thử việc tối đa của vị trí ({tran_vi_tri}, DL11 › VI_TRI › "
                   f"THU_VIEC_TOI_DA): rút về mức của vị trí")
    if not tuan and don_vi == "ngày":
        canh_bao.append("Chưa có tuần làm việc (DL08 › CS-GIOLAM): mốc theo dõi chỉ tránh thứ Bảy, Chủ nhật")

    if don_vi == "ngày làm việc":
        if not tuan:
            loi.append("Thử việc tính theo ngày làm việc nhưng chưa có tuần làm việc (DL08 › CS-GIOLAM) – không tính được ngày kết thúc, hỏi HCNS")
            return {"bat_dau": bat_dau.isoformat(), "so_ngay": so_ngay, "don_vi": don_vi, "ket_thuc": None,
                    "cach_dem": "ngày làm việc", "moc": [], "loi": loi, "canh_bao": canh_bao}
        if not nghi:
            canh_bao.append("Chưa có danh sách ngày nghỉ lễ đã tra (DL05 › TS-LE, DL08 › CS-TET): ngày kết thúc chưa trừ ngày lễ")
        if not la_ngay_lam_viec(bat_dau, tuan, nghi):
            canh_bao.append(f"Ngày bắt đầu {bat_dau:%d/%m/%Y} không phải ngày làm việc: ngày làm việc đầu tiên được tính từ ngày làm việc kế tiếp")
            ket_thuc = cong(bat_dau, max(so_ngay, 1), tuan, nghi)
        else:
            ket_thuc = cong(bat_dau, max(so_ngay, 1) - 1, tuan, nghi)
        cach_dem = "ngày làm việc theo tuần làm việc đã nhập, tính cả ngày bắt đầu nếu là ngày làm việc"
    else:
        ket_thuc = bat_dau + timedelta(days=max(so_ngay, 1) - 1)
        cach_dem = "ngày dương lịch, tính cả ngày bắt đầu (cần Skill 04 xác nhận theo DL05)"

    han_cong_ty = None
    if toi_da_thang:
        han_cong_ty = het_ky_thang(bat_dau, toi_da_thang)
        if ket_thuc > han_cong_ty:
            loi.append(f"Ngày kết thúc {ket_thuc:%d/%m/%Y} vượt giới hạn {toi_da_thang} tháng của công ty "
                       f"(DL08 › CS-TUYEN-THUVIEC-TOIDA): kết thúc muộn nhất {han_cong_ty:%d/%m/%Y}, "
                       f"tức tối đa {(han_cong_ty - bat_dau).days + 1} ngày dương lịch")
    if _nghi(ket_thuc, tuan, nghi):
        canh_bao.append(f"Ngày kết thúc {ket_thuc:%d/%m/%Y} ({THU[ket_thuc.weekday()]}) là ngày nghỉ: đánh giá, thông báo "
                        "kết quả vào ngày làm việc liền trước")

    moc = []
    for ten, d in (("Ngày 7: gặp đầu tiên, rà mục tiêu", bat_dau + timedelta(days=6)),
                   ("Ngày 30: đánh giá giữa kỳ", bat_dau + timedelta(days=29)),
                   ("Trước kết thúc 10 ngày: chuẩn bị đánh giá, nhắc quản lý", ket_thuc - timedelta(days=10)),
                   ("Ngày kết thúc: kết luận, thông báo kết quả", ket_thuc)):
        if bat_dau <= d <= ket_thuc:
            muc = {"moc": ten, "ngay": d.isoformat(), "thu": THU[d.weekday()]}
            if _nghi(d, tuan, nghi) and not ten.startswith("Ngày kết thúc"):
                lui = lien_truoc(d, tuan, nghi) if tuan else d - timedelta(days=d.weekday() - 4)
                muc["goi_y"] = f"Rơi vào ngày nghỉ: làm vào {lui.isoformat()} ({THU[lui.weekday()]}, ngày làm việc liền trước)"
            moc.append(muc)
    if (ket_thuc - bat_dau).days < 10:
        canh_bao.append("Thử việc ngắn: không có mốc 'trước kết thúc 10 ngày'; chốt mục tiêu ngay ngày đầu, "
                        "đánh giá và thông báo kết quả trước hoặc đúng ngày kết thúc")
    moc.sort(key=lambda x: x["ngay"])
    kq = {"bat_dau": bat_dau.isoformat(), "so_ngay": so_ngay, "don_vi": don_vi, "ket_thuc": ket_thuc.isoformat(),
          "cach_dem": cach_dem, "moc": moc, "loi": loi, "canh_bao": canh_bao}
    if han_cong_ty:
        kq["han_cong_ty"] = han_cong_ty.isoformat()
    return kq


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--bat-dau", required=True)
    ap.add_argument("--so-ngay", type=int, required=True)
    ap.add_argument("--tran", type=int, help="Trần luật theo nhóm vị trí (DL05 › TS-THUVIEC-*)")
    ap.add_argument("--don-vi", default="ngày", help="'ngày' hoặc 'ngày làm việc' (cột DON_VI của DL05)")
    ap.add_argument("--tran-vi-tri", type=int, help="Thử việc tối đa của vị trí (DL11 › VI_TRI › THU_VIEC_TOI_DA)")
    ap.add_argument("--toi-da-thang", type=int, help="Giới hạn của công ty, số tháng (DL08 › CS-TUYEN-THUVIEC-TOIDA)")
    ap.add_argument("--tuan-lam", default="", help="Tuần làm việc (DL08 › CS-GIOLAM), ví dụ T2-T6, T2-T7")
    ap.add_argument("--ngay-nghi", default="", help="Tệp hoặc chuỗi ngày nghỉ lễ đã tra 'dd/mm/yyyy; ...'")
    a = ap.parse_args(argv)
    tuan = doc_tuan(a.tuan_lam) if a.tuan_lam else None
    nghi = doc_ngay_nghi(a.ngay_nghi) if a.ngay_nghi else set()
    kq = tinh(date.fromisoformat(a.bat_dau), a.so_ngay, a.tran, a.don_vi, tuan, nghi, a.tran_vi_tri, a.toi_da_thang)
    print(json.dumps(kq, ensure_ascii=False, indent=1))
    return 2 if kq["loi"] else 0


if __name__ == "__main__":
    sys.exit(main())
