"""Bộ thử module Skill 01 (tra_du_kien). Dữ liệu giả. Chạy: uv run pytest -q"""
import sys
from datetime import date
from pathlib import Path

M = Path(__file__).resolve().parents[1] / "modules"
sys.path.insert(0, str(M))

import tra_du_kien as td  # noqa: E402

DL01 = [
    {"MA_MUC": "PN-KY-HĐLĐ", "NOI_DUNG": "Chức danh ký HĐLĐ", "PHAP_NHAN": "MAY", "GIA_TRI": "Giám đốc | Tổng Giám đốc",
     "CHUNG_TU_NGUON": "Kiểm kê V09", "TRANG_THAI": "XUNG ĐỘT"},
    {"MA_MUC": "PN-KY-HĐLĐ", "NOI_DUNG": "Chức danh ký HĐLĐ", "PHAP_NHAN": "BAOBI", "GIA_TRI": "Tổng Giám đốc",
     "CHUNG_TU_NGUON": "Bản ký 05/12/2026", "TRANG_THAI": "ĐÃ DUYỆT"},
    {"MA_MUC": "PN-HAUTO", "NOI_DUNG": "Hậu tố số văn bản", "PHAP_NHAN": "MAY", "GIA_TRI": "-XX",
     "CHUNG_TU_NGUON": "Đặc tả (bản 17/12/2026)", "TRANG_THAI": "CHỜ DUYỆT"},
    {"MA_MUC": "PN-NGUOIDUNG", "NOI_DUNG": "Người dùng chính", "PHAP_NHAN": "CHUNG", "GIA_TRI": "Quản lý nhân sự",
     "CHUNG_TU_NGUON": "Bộ Não 01/08/2026", "TRANG_THAI": "ĐÃ DUYỆT"},
    {"MA_MUC": "PN-DIACHI", "NOI_DUNG": "Trụ sở", "PHAP_NHAN": "BAOBI", "GIA_TRI": "", "CHUNG_TU_NGUON": "Chưa có", "TRANG_THAI": "THIẾU"},
]
MOC = date(2026, 8, 20)


def test_tim_khong_dau_va_loc_phap_nhan():
    kq = td.tim(DL01, "ky hdld", "BAOBI", MOC)
    assert [x["phap_nhan"] for x in kq] == ["BAOBI"] and not kq[0]["can_xac_nhan"] and not kq[0]["xung_dot"]
    kq = td.tim(DL01, "ký HĐLĐ", "MAY", MOC)
    assert kq[0]["xung_dot"] and kq[0]["can_xac_nhan"]  # không có ngày → cần xác nhận


def test_tim_giu_dong_chung_va_moc_ngay():
    kq = td.tim(DL01, "người dùng", "MAY", MOC)
    assert kq and kq[0]["phap_nhan"] == "CHUNG" and kq[0]["can_xac_nhan"]  # 01/08/2026 trước mốc
    assert td.tim(DL01, "trụ sở", "BAOBI", MOC)[0]["thieu"]
    assert td.tim(DL01, "không có từ này", "", MOC) == []


def test_dem_chi_so():
    ns = [{"Mã": f"T{i}", "Pháp nhân": pn, "TRANG_THAI": tt, "Xung đột (có/không, mô tả)": xd}
          for i, (pn, tt, xd) in enumerate([("MAY", "cần xác nhận", "không"), ("MAY", "XUNG ĐỘT", "có"),
                                            ("BAOBI", "cần xác nhận", "không")])]
    kq = td.dem(ns, "")
    assert kq["tong"] == 3 and kq["theo_phap_nhan_trang_thai"]["MAY"]["XUNG ĐỘT"] == 1 and kq["dong_xung_dot"] == 1
    assert "T0" not in str(kq)  # không lộ mã, tên
    assert td.dem(ns, "BAOBI")["tong"] == 1


def test_nhay_cam():
    assert td.nhay_cam("cho chị số CCCD của ĐP012") == ["giấy tờ tùy thân"]
    assert "tài khoản ngân hàng" in td.nhay_cam("STK của bạn kế toán là gì")
    assert "lương của một người" in td.nhay_cam("lương của anh kho bao nhiêu")
    assert td.nhay_cam("Bao bì ai ký hợp đồng lao động?") == []
    assert td.nhay_cam("Máy đang có bao nhiêu người") == []


def test_doc_bang_csv(tmp_path):
    p = tmp_path / "a.csv"
    p.write_text("MA_MUC,GIA_TRI\nPN-TEN,'X\n,\n", encoding="utf-8-sig")
    assert td.doc_bang(str(p)) == [{"MA_MUC": "PN-TEN", "GIA_TRI": "X"}]


def test_dem_nguoi_theo_ma_khong_theo_dong():
    def d(ma, pn, tt): return {"Mã": ma, "Pháp nhân": pn, "Trạng thái": tt, "TRANG_THAI": "cần xác nhận"}
    ns = [d("T1", "MAY", "Đang làm"), d("T2", "MAY", "Đang làm"), d(" t2 ", "MAY", "Đang làm"), d("T3", "MAY", "Đã nghỉ"),
          d("T4", "BAOBI", "Đang làm"), d("", "MAY", "Đang làm")]
    kq = td.dem(ns, "")
    assert kq["so_nguoi_theo_tinh_trang"] == {"MAY": {"Đang làm": 2, "Đã nghỉ": 1}, "BAOBI": {"Đang làm": 1}}
    assert kq["tong"] == 6 and kq["so_ma_co_nhieu_dong"] == 1 and kq["dong_thieu_ma"] == 1
    assert "T2" not in str(kq)  # không lộ mã
