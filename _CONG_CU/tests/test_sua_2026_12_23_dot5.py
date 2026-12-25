"""Bài kiểm cho đợt sửa 10 ngày 23/12/2026 (L66, L67): mã đơn tự đặt và kết quả điều kiện bị hạ khi chuyển từ loc-cv."""
import csv, sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "modules"))
import ban_giao_so_van as bg
import tiep_nhan as tn

CV = ("CV (DỮ LIỆU GIẢ)\n03/2021 – nay: Kế toán tổng hợp, Công ty giả định Một, nhập khẩu máy.\n"
      "06/2019 – 02/2021: Kế toán công nợ, Công ty giả định Hai, phân phối vật tư.\nHọc vấn: Đại học ngành Kế toán")


def _chuyen(trang_thai, giai_doan):
    dm = {"tep": [{"ma_tep": "T001", "ma_don": "VT21-0A1B2C3D", "ten_tep": "cv_1.docx", "trang": [CV]}]}
    kq = {"bieu_mau_id": "BM", "ung_vien": [{"ma": "KT-01", "tep": "cv_1.docx", "dieu_kien": [
        {"ma": "KO3", "trang_thai": trang_thai, "giai_doan": giai_doan, "can_cu": "89 tháng, hai giai đoạn có chức danh kế toán."}]}]}
    dg, loi = bg.tu_loc_cv(kq, dm, "v1")
    assert loi == []
    return dg["don"][0]["tieu_chi"][0], bg.kho_chu(dm)


def test_l67_so_thang_khong_co_cau_trich_van_giu_ket_qua():
    x, kho = _chuyen("Đáp ứng", ["06/2019–02/2021", "03/2021–nay"])
    hl, bc, loi, _ = bg.hieu_luc({"ma": "KO3", "nguong_thang": 12}, x, "T001", kho, date(2026, 12, 22))
    assert hl == "Đạt" and loi == [] and len(bc) == 2


def test_l67_giai_doan_khong_co_trong_cv_thi_van_ha():
    x, kho = _chuyen("Đáp ứng", ["01/2015–02/2018"])
    hl, _, _, _ = bg.hieu_luc({"ma": "KO3", "nguong_thang": 12}, x, "T001", kho, date(2026, 12, 22))
    assert hl == "Chưa đủ bằng chứng"


def test_l66_ma_don_tu_dat_bi_nhac():
    don = [{"ma_don": "A01", "ma_uv": "UV01"}, {"ma_don": "VT32-2ED6666B", "ma_uv": "UV-2ED6666B"}, {"ma_don": "CHUA-RO-T003", "ma_uv": "UV-CHUA-RO-T003"}]
    assert tn.ma_don_tu_dat(don) == ["A01"]
