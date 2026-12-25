"""Thử module của Skill 39 (lich_doi_thoai), 43 (moc_dac_thu), 45 (moc_tai_nan), 53 (khao_sat) bằng dữ liệu giả.
Số luật truyền vào ở đây chỉ để thử phép tính; giá trị dùng thật lấy từ DL05."""
import json
import sys
from collections import Counter
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "modules"))
import khao_sat as ks  # noqa: E402
import lich_doi_thoai as dt  # noqa: E402
import moc_dac_thu as mdt  # noqa: E402
import moc_tai_nan as mtn  # noqa: E402
from ngay_lam_viec import doc_tuan  # noqa: E402

T27, T26 = doc_tuan("T2-T7"), doc_tuan("T2-T6")
TET = {date(2027, 1, 1)}


# ---------- 39 ----------
def test_lich_dinh_ky_dem_ngay_lam_viec_va_tru_le():
    kq = dt.lich("dinh-ky", T27, TET, date(2027, 1, 7), 5, 3, hom_nay=date(2026, 12, 21))
    # lùi 5 ngày làm việc từ thứ Năm 07/01: 06, 05, 04, 02/01 (thứ Bảy), bỏ CN 03 và lễ 01/01 → 31/12
    assert [b["han"][-10:] for b in kq["buoc"]] == ["31/12/2026", "07/01/2027", "11/01/2027"]
    assert kq["ket_luan"] == "ĐẠT" and not kq["canh_bao"]


def test_lich_qua_han_gui_noi_dung_thi_khong_cho_ghi_lui_ngay():
    kq = dt.lich("dinh-ky", T27, TET, date(2026, 12, 23), 5, 3, hom_nay=date(2026, 12, 21))
    assert kq["ket_luan"] == "CHƯA ĐẠT" and "không ghi lùi ngày" in kq["loi"][0]


def test_lich_yeu_cau_va_thieu_tham_so():
    kq = dt.lich("yeu-cau", T26, TET, ngay_yeu_cau=date(2027, 1, 4), tra_loi=5)
    assert kq["buoc"][0]["han"].endswith("11/01/2027") and kq["ket_luan"] == "ĐẠT"
    assert dt.lich("dinh-ky", T26, TET, date(2027, 1, 14))["ket_luan"] == "CHƯA ĐẠT"


@pytest.mark.parametrize("co_mat,ket", [(2, "CHƯA ĐƯỢC HỌP"), (3, "ĐỦ ĐIỀU KIỆN HỌP")])
def test_tuc_so_ba_dai_dien_phai_du_ba(co_mat, ket):
    kq = dt.dieu_kien(3, co_mat, 70, True)
    assert kq["ket_luan"] == ket and kq["can_it_nhat"] == 3


def test_tuc_so_bang_dung_ty_le_thi_chua_du():
    assert dt.dieu_kien(10, 7, 70, True)["ket_luan"] == "CHƯA ĐƯỢC HỌP"
    assert dt.dieu_kien(10, 8, 70, True)["ket_luan"] == "ĐỦ ĐIỀU KIỆN HỌP"
    assert dt.dieu_kien(3, 3, 70, False)["ket_luan"] == "CHƯA ĐƯỢC HỌP"
    assert len(dt.dieu_kien(2, 2, 70, True, 3, 2, 3)["loi"]) == 2


def test_yeu_cau_ba_nguoi_can_mot():
    assert dt.yeu_cau(3, 1, 30) == {"dong_y": "1/3", "can_it_nhat": 1, "ket_luan": "ĐỦ"}
    assert dt.yeu_cau(5, 1, 30)["ket_luan"] == "CHƯA ĐỦ"


def phieu(**k):
    d = dict(lao_dong=15, co_mat=13, phat=13, thu=13, hop_le=12, khong_hop_le=1,
             phieu={"TEST01": 11, "TEST02": 10, "TEST03": 9, "TEST04": 2}, so_bau=3, nguong_co_mat=66.67, nguong_trung=50)
    return dt.kiem_phieu(**(d | k))


def test_kiem_phieu_dat_hoa_thieu_va_lech():
    assert phieu()["trung_cu"] == ["TEST01", "TEST02", "TEST03"] and phieu()["ket_luan"] == "ĐẠT"
    hoa = phieu(phieu={"TEST01": 11, "TEST02": 8, "TEST03": 8, "TEST04": 8})
    assert hoa["ket_luan"] == "CẦN BẦU THÊM" and hoa["trung_cu"] == ["TEST01"] and "không tự chọn" in hoa["canh_bao"][0]
    it = phieu(phieu={"TEST01": 11, "TEST02": 10, "TEST03": 3})
    assert it["ket_luan"] == "CẦN BẦU THÊM" and "không chỉ định thay" in it["canh_bao"][0]
    assert phieu(hop_le=11)["ket_luan"] == "CHƯA HỢP LỆ"
    assert phieu(co_mat=8, phat=8, thu=8, hop_le=8, khong_hop_le=0, phieu={"TEST01": 8})["ket_luan"] == "CHƯA HỢP LỆ"
    with pytest.raises(SystemExit):
        dt.doc_phieu("TEST01=5;TEST01=6")


# ---------- 43 ----------
def test_thai_moc_som_nhat_va_ngay_khong_khop():
    kq = mdt.thai(date(2027, 5, 20), 7, 2, date(2026, 12, 21))
    assert [m["ngay"] for m in kq["moc"]] == ["28/01/2027", "20/03/2027", "20/05/2027"] and not kq["loi"]
    assert mdt.thai(date(2027, 12, 20), 7, 2, date(2026, 12, 21))["loi"]


def test_con_nho_va_tro_lai():
    kq = mdt.con(date(2026, 8, 31), 12, date(2026, 8, 20), 6, date(2026, 12, 21))
    assert [m["ngay"] for m in kq["moc"]] == ["20/02/2027", "31/08/2027"]
    assert mdt.con(date(2026, 8, 1), 12, date(2026, 8, 20), 6)["loi"]


def test_tuoi_khong_in_ngay_sinh(capsys):
    assert mdt.main(["tuoi", "--ngay-sinh", "12/03/1965", "--hom-nay", "21/12/2026", "--tuoi-huu", "61 tuổi 6 tháng"]) == 0
    ra = capsys.readouterr().out
    assert "cao tuổi" in ra and "1965" not in ra and "12/03" not in ra


def test_tuoi_chua_thanh_nien_va_chua_toi_huu():
    kq = mdt.tuoi(date(2009, 6, 1), date(2026, 12, 21))
    assert "từ đủ 15" in kq["dien"] and kq["moc"][0]["ngay"] == "01/06/2027"
    k2 = mdt.tuoi(date(1966, 1, 10), date(2026, 12, 21), "61 tuổi 6 tháng")
    assert k2["da_du_tuoi_huu"] is False and "năm sau" in k2["ghi_chu"]
    with pytest.raises(SystemExit):
        mdt.tuoi(date(1800, 1, 1), date(2026, 12, 21))
    assert mdt.kham(date(2026, 8, 31), 6)["moc"][0]["ngay"] == "28/02/2027"


# ---------- 45 ----------
def test_moc_tai_nan_va_thieu_tham_so():
    kq = mtn.moc(date(2026, 12, 21), 7, date(2026, 12, 26), 3, T27, TET, date(2027, 2, 20), 5, date(2026, 12, 29))
    assert [m["han"] for m in kq["moc"]] == ["28/12/2026", "30/12/2026", "25/02/2027"]
    assert kq["moc"][0]["tinh_trang"] == "QUÁ HẠN" and not kq["loi"]
    assert "không tự ghi hạn" in mtn.moc(date(2027, 3, 2), None)["loi"][0]
    assert "không ghi lùi ngày" in mtn.moc(date(2026, 12, 21), 4, date(2026, 12, 30))["canh_bao"][0]


LUAT = dict(duoi=5, bac=(10, 80), co_ban=1.5, them=0.4, toi_da=30, tro_cap=40)


@pytest.mark.parametrize("ty_le,nn,thang", [(4, "khong-do-nld", 0), (5, "khong-do-nld", 1.5), (10, "khong-do-nld", 1.5),
                                            (12, "khong-do-nld", 2.3), (80, "khong-do-nld", 29.5), (81, "khong-do-nld", 30),
                                            (12, "do-nld", 0.92), (81, "tren-duong", 12)])
def test_muc_boi_thuong(ty_le, nn, thang):
    assert mtn.muc(ty_le, nn, **LUAT)["so_thang_luong"] == pytest.approx(thang)


def test_muc_co_luong_va_ty_le_le():
    kq = mtn.muc(12, "khong-do-nld", luong=10_000_000, **LUAT)
    assert kq["so_tien"] == "23.000.000 đồng" and "_MAT" in kq["ghi_chu"] and kq["muc"] == "TỐI THIỂU"
    with pytest.raises(SystemExit):
        mtn.muc(12.5, "khong-do-nld", **LUAT)


def test_muc_dong_lenh_nhan_dau_phay(capsys):
    assert mtn.main("muc --ty-le 12 --nguyen-nhan do-nld --duoi 5 --bac 10,80 --co-ban 1,5 --them 0,4 --toi-da 30 --tro-cap 40".split()) == 0
    assert json.loads(capsys.readouterr().out)["so_thang_luong"] == pytest.approx(0.92)


# ---------- 53 ----------
CAU = [{"CAU": "C01", "CHU_DE": "Thu nhập", "DAO_CHIEU": ""}, {"CAU": "C02", "CHU_DE": "Áp lực", "DAO_CHIEU": "x"}]


def tra_loi(nhom, mo=None):
    return [{"NHOM": g, "C01": "3", "C02": "5", "MO1": (mo or {}).get(i, "")} for i, g in enumerate(nhom)]


COT = ["NHOM", "C01", "C02", "MO1"]


def test_it_nguoi_khong_lo_diem():
    kq = ks.tong_hop(COT, tra_loi(["Kho"] * 4, {0: "Nắng quá"}), CAU, 26)
    assert kq["ket_luan"] == "QUÁ ÍT" and "diem_chu_de" not in kq and "Nắng" not in json.dumps(kq, ensure_ascii=False)


def test_diem_dao_chieu_va_gop_nhom():
    kq = ks.tong_hop(COT, tra_loi(["Kho"] * 2 + ["Sale"] * 6 + ["Kỹ thuật"] * 7), CAU, 26)
    assert kq["diem_chu_de"]["Áp lực"]["diem"] == 1 and kq["ba_chu_de_thap_nhat"][0] == "Áp lực" and kq["ty_le"] == 57.7
    assert kq["theo_nhom"]["Nhóm gộp"]["so_nguoi"] == 8 and set(kq["theo_nhom"]) == {"Nhóm gộp", "Kỹ thuật"}


def test_khong_tach_nhom_khi_suy_ra_duoc():
    assert ks.gop_nhom(Counter({"Kho": 2, "Sale": 6}), 5) == {}
    assert "Không tách nhóm" in ks.tong_hop(COT, tra_loi(["Kho"] * 2 + ["Sale"] * 6), CAU, 10)["theo_nhom"]
    assert ks.gop_nhom(Counter({"A": 3, "B": 3, "C": 6}), 5) == {"A": "Nhóm gộp", "B": "Nhóm gộp", "C": "C"}


def test_cot_nhan_dang_cau_mo_co_ten_va_phieu_trung():
    assert ks.tong_hop(["Dấu thời gian", "C01"], [], CAU, 26)["ket_luan"] == "DỪNG"
    assert ks.cot_nhan_dang(["Email", "Mã NS", "NHOM", "C01", "MO1"]) == ["Email", "Mã NS"]
    kq = ks.tong_hop(COT, tra_loi(["Kho"] * 6, {0: "Kho nóng", 1: "Anh Nguyễn Văn Thử hay quát"}), CAU, 26)
    assert kq["cau_tra_loi_mo"] == ["Kho nóng"] and kq["dong_con_dau_hieu_nhan_dang"] == [3]
    assert ks.tong_hop(COT, tra_loi(["Kho"] * 6), CAU, 5)["ket_luan"] == "DỪNG"


def test_thoi_viec_an_ly_do_mot_nguoi():
    ds = [{"LY_DO": "Thu nhập;Áp lực"}, {"LY_DO": "Thu nhập"}, {"LY_DO": "Thu nhập"}, {"LY_DO": "Áp lực"}, {"LY_DO": "Sức khoẻ"}]
    kq = ks.thoi_viec(["LY_DO"], ds, 7)
    assert kq["ly_do"] == [{"ly_do": "Thu nhập", "so_nguoi_nhac": 3}, {"ly_do": "Áp lực", "so_nguoi_nhac": 2}]
    assert "Sức khoẻ" not in json.dumps(kq, ensure_ascii=False)
    assert ks.thoi_viec(["LY_DO"], ds[:3], 7)["ket_luan"] == "QUÁ ÍT"


def test_khong_ha_nguong():
    with pytest.raises(SystemExit):
        ks.main(["tong-hop", "--tra-loi", "x", "--cau-hoi", "y", "--so-moi", "26", "--toi-thieu", "3"])


def test_khao_sat_an_chu_de_duoi_nguong_va_khong_suy_nguoc_duoc():
    cau = [{"CAU": "C01", "CHU_DE": "Chung", "DAO_CHIEU": ""}, {"CAU": "C02", "CHU_DE": "Kho", "DAO_CHIEU": ""},
           {"CAU": "C03", "CHU_DE": "KPI", "DAO_CHIEU": ""}]
    # 12 người, 2 nhóm 6 người; chủ đề Kho chỉ 4 người trả lời; chủ đề KPI đủ 6 ở nhóm A, chỉ 2 ở nhóm B
    ds = [{"NHOM": "A" if i < 6 else "B", "C01": "4", "C02": "1" if i < 4 else "", "C03": "2" if i < 8 else ""} for i in range(12)]
    kq = ks.tong_hop(["NHOM", "C01", "C02", "C03"], ds, cau, 12, ky_truoc={"diem_chu_de": {"Kho": {"diem": 3.0}, "KPI": {"diem": None}, "Chung": {"diem": 3.5}}})
    assert kq["diem_chu_de"]["Kho"]["diem"] is None and "so_luot" not in kq["diem_chu_de"]["Kho"]
    assert kq["diem_chu_de"]["KPI"] == {"diem": 2.0, "so_luot": 8, "so_nguoi": 8}
    assert kq["ba_chu_de_thap_nhat"] == ["KPI", "Chung"] and kq["so_voi_ky_truoc"] == {"Chung": 0.5}
    for g in kq["theo_nhom"].values():  # KPI của nhóm B bị ẩn nên nhóm A cũng không hiện, tránh lấy chung trừ A
        assert set(g["diem_chu_de"]) == {"Chung"}
    assert "KPI" in kq["chu_de_khong_tach_nhom"] and "Kho" in kq["chu_de_khong_tach_nhom"]
