"""Bài kiểm các lỗi L05–L08 tìm thấy khi kiểm thử toàn hệ 23/12/2026 (số liệu giả, đáp án tính tay trước)."""
import json
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(GOC / "modules"), str(GOC)]
import kpi  # noqa: E402
import quy_luong  # noqa: E402
import tro_cap as tc  # noqa: E402
from so_tien import ThieuDuLieu  # noqa: E402
from test_luong_cong import DL05  # noqa: E402


def ts(ma, gt, dv):
    return {**DL05[0], "MA_TS": ma, "GIA_TRI": gt, "DON_VI": dv, "PHAM_VI": "Cả hai bên", "HIEU_LUC_TU": "01/02/2021", "HIEU_LUC_DEN": "", "TRANG_THAI": "ĐÃ TRA"}


def test_l06_kiem_bo_theo_khoa_tung_chi_tieu():
    """DL10B ghi KHOA = MÃ|KỲ|MÃ_KPI; cùng người, cùng kỳ ở hai pháp nhân là hai bộ."""
    bo = [dict(KHOA=f"T01|10/2026|K{i}", PHAP_NHAN=pn, MA_KPI=f"K{i}", TIEU_CHI="Đơn đúng hạn", TRONG_SO="0,25", CHUAN_DAT="95%", NGUON_KIEM_CHUNG="Sổ")
          for pn in ("MAY", "BAOBI") for i in range(4)]
    kq = kpi.kiem_bo(bo, 3, 6)
    assert (kq["so_bo"], kq["so_bo_dat"]) == (2, 2) and {x["khoa"] for x in kq["bo"]} == {"T01|10/2026|MAY", "T01|10/2026|BAOBI"}


def test_l07_bao_truoc_nghe_dac_thu():
    dl, t = DL05 + [ts("TS-BAOTRUOC-DACTHU-TU12", "120", "ngày"), ts("TS-BAOTRUOC-DACTHU-DUOI12", "1/4", "thời hạn hợp đồng")], (0, 1, 2, 3, 4, 5)
    a = tc.bao_truoc(dl, "NLD", "DACTHU-TU12", date(2026, 12, 1), date(2026, 12, 31), t, set())
    assert a["ket_luan"] == "THIẾU 90 ngày" and a["ngay_nghi_som_nhat"] == "31/03/2027"
    b = tc.bao_truoc(dl, "CTY", "DACTHU-DUOI12", date(2026, 12, 1), date(2026, 12, 24), t, set(), 90)
    assert b["can"] == "23 ngày" and b["ket_luan"] == "ĐỦ"
    with pytest.raises(ThieuDuLieu):
        tc.bao_truoc(dl, "NLD", "DACTHU-DUOI12", date(2026, 12, 1), date(2026, 12, 24), t, set())
    assert "DACTHU" in tc.bao_truoc(DL05, "NLD", "KXD", date(2026, 12, 1), date(2027, 1, 15), t, set())["ghi_chu"]


def test_l08_phuong_an_khong_de_ai_trong_dien_duoi_toi_thieu(tmp_path):
    ltt = quy_luong.tach_doan(DL05, date(2027, 1, 1), "Vùng I", 1)[0]["ltt"]
    ng = [dict(MA_NS="T01", PHAP_NHAN="MAY", LUONG_DONG=str(int(ltt) - 300_000), KHOAN_KHAC="0", QUY="TATCA"), dict(MA_NS="T02", PHAP_NHAN="MAY", LUONG_DONG="10000000", KHOAN_KHAC="0", QUY="TATCA")]
    pas = [dict(ten="Sàn", kieu="SAN", gia_tri=0, ap_dung="TATCA"), dict(ten="1%", kieu="PHAN_TRAM", gia_tri=1, ap_dung="TATCA"), dict(ten="Chỉ T02", kieu="SO_TIEN", gia_tri=1000, ap_dung=["T02"])]
    a, b, c = quy_luong.mo_phong(ng, pas, DL05, date(2027, 1, 1), "Vùng I", 1)["phuong_an"]
    assert a["nguoi_anh_huong"] == ["T01"] and a["luong"] == int(ltt) + 10_000_000 and not a["duoi_luong_toi_thieu"]
    assert b["luong"] == int(ltt) + 10_100_000 and not b["duoi_luong_toi_thieu"]
    assert c["duoi_luong_toi_thieu"] == ["T01"]


def test_l05_tim_drive(tmp_path):
    import importlib.util
    s = (GOC / "kiem_moi_truong.py").read_text(encoding="utf-8")
    dau = s[s.index("def tim_drive"):s.index("DRIVE = tim_drive()")]
    (tmp_path / "b" / "Bộ Não HR" / "01_DU_LIEU_CHUAN").mkdir(parents=True)
    m = {"Path": Path, "CHO_DRIVE": []}
    exec(dau, m)
    assert m["tim_drive"](["", str(tmp_path / "a"), str(tmp_path / "b")]) == tmp_path / "b" and m["tim_drive"]([str(tmp_path / "a")]) == tmp_path / "a"
