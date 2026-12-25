"""Bộ thử module Skill 28 (doi_soat). Bảng lương GIẢ, mã nhân sự giả, không dữ liệu thật. Chạy: uv run pytest -q"""
import json
import sys
from pathlib import Path

import openpyxl
import pytest

M = Path(__file__).resolve().parents[1] / "modules"
sys.path.insert(0, str(M))

import doi_soat as ds  # noqa: E402

COT = ["STT", "Mã NV", "Họ tên", "Lương HĐ", "Công chuẩn", "Công TT", "PC", "Doanh số máy", "Phạt đi muộn", "BHXH NLĐ",
       "Thực nhận", "Lương theo công"]
#        ma,      luong_hd, chuan, tt, pc,  ds,  phat, bhxh, thuc_nhan
DONG = [("TEST01", 10000000, 26, 26, 500000, 0, 0, 1050000, 9450000),
        ("TEST02", 8000000, 26, 13, 0, 2000000, 0, 840000, 5160000),      # 4000000+2000000-840000
        ("TEST03", 12000000, 26, 26, 0, 3000000, 0, 1260000, 13741000),  # đúng 13740000, lệch 1000
        ("TEST04", 9000000, 26, 26, 0, 0, 100000, 945000, 7955000)]      # có phạt


def tao_bang(p: Path, dong=DONG, so_tay_dong=None, tong_thieu=True):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "TỔNG HỢP"
    ws.append(["BẢNG LƯƠNG THÁNG 12/2026 – THỬ"])
    ws.append([])
    ws.append(COT)
    for i, (ma, l, c, t, pc, d, ph, bh, tn) in enumerate(dong, start=4):
        ws.append([i - 3, ma, f"NV {ma}", l, c, t, pc, d, ph, bh, tn, f"=D{i}*F{i}/E{i}"])
    if so_tay_dong:
        ws.cell(so_tay_dong, 12).value = 123456
    cuoi = 3 + len(dong)
    ws.append(["Tổng", "", "", "", "", "", "", "", "", "", f"=SUM(K4:K{cuoi - 1 if tong_thieu else cuoi})", ""])
    wb.save(str(p))


def tao_nguon(p: Path, gia_tri: dict):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["Mã NV", "Doanh số"])
    for k, v in gia_tri.items():
        ws.append([k, v])
    wb.save(str(p))


def cau_hinh(tmp: Path, **them) -> dict:
    ch = {"phap_nhan": "MAY", "ky": "2026-12",
          "bang_luong": {"tep": "bl.xlsx", "trang": "TỔNG HỢP",
                         "cot": {"ma_nv": "Mã NV", "luong_hd": "Lương HĐ", "cong_chuan": "Công chuẩn", "cong_tt": "Công TT",
                                 "pc": "PC", "ds_may": "Doanh số máy", "phat": "Phạt đi muộn", "bhxh": "BHXH NLĐ",
                                 "thuc_nhan": "Thực nhận"}},
          "cong_thuc": {"luong_cong": "luong_hd * cong_tt / cong_chuan",
                        "thuc_nhan_tinh": "round(luong_cong + pc + ds_may - phat - bhxh)"},
          "so_sanh": {"thuc_nhan_tinh": "thuc_nhan"},
          "nguon": [{"khoan": "Doanh số máy", "truong": "ds_may", "tep": "ds.xlsx", "cot_ma": "Mã NV", "cot_gia_tri": "Doanh số"}],
          "truong_thuc_nhan": "thuc_nhan"}
    ch.update(them)
    return ch


@pytest.fixture
def thu_muc(tmp_path):
    tao_bang(tmp_path / "bl.xlsx", so_tay_dong=5)
    tao_nguon(tmp_path / "ds.xlsx", {"TEST02": 2000000, "TEST03": 2500000})
    return tmp_path


def test_tinh_bieu_thuc():
    assert ds.tinh_bieu_thuc("a * b / c", {"a": 10, "b": 13, "c": 26}) == (5.0, [])
    assert ds.tinh_bieu_thuc("neu(a > 5, 1, 2)", {"a": 6}) == (1.0, [])
    assert ds.tinh_bieu_thuc("a + b", {"a": 1, "b": None})[1] == ["b"]
    with pytest.raises(ValueError):
        ds.tinh_bieu_thuc("__import__('os')", {})


def test_so_doc_dinh_dang_viet():
    assert ds.so("1.234.567") == 1234567 and ds.so("1,234,567") == 1234567 and ds.so("85,5") == 85.5 and ds.so("") is None


def test_doi_soat_bat_dung(thu_muc):
    kq = ds.doi_soat(cau_hinh(thu_muc), thu_muc)
    vd = {(v["van_de"], v["ma_nv"]) for v in kq["van_de"]}
    assert ("Chênh khi tính lại: thuc_nhan", "TEST03") in vd
    assert ("Chênh với nguồn: Doanh số máy", "TEST03") in vd
    assert any(v[0].startswith("Khoản phạt tiền") for v in vd)
    assert ("Chênh khi tính lại: thuc_nhan", "TEST01") not in vd and ("Chênh khi tính lại: thuc_nhan", "TEST02") not in vd
    loai = {x["loai"] for x in kq["cong_thuc"]}
    assert {"Số gõ tay giữa cột công thức", "Tổng không phủ hết các dòng"} <= loai
    assert kq["ket_luan"] == "CHƯA TRÌNH DUYỆT CHI"
    assert kq["tong_hien_tai"] == 9450000 + 5160000 + 13741000 + 7955000
    assert kq["chenh_lech"] == 1000


def test_khong_co_nguon_va_khoan_khong_chung_tu(thu_muc):
    tao_nguon(thu_muc / "ds.xlsx", {"TEST02": 2000000})  # TEST03 có doanh số trong bảng nhưng không có trong nguồn
    kq = ds.doi_soat(cau_hinh(thu_muc), thu_muc)
    assert ("Khoản không có chứng từ nguồn: Doanh số máy", "TEST03") in {(v["van_de"], v["ma_nv"]) for v in kq["van_de"]}
    (thu_muc / "ds.xlsx").unlink()
    kq = ds.doi_soat(cau_hinh(thu_muc), thu_muc)
    assert any(v["van_de"].startswith("Thiếu tệp nguồn") for v in kq["van_de"])


def test_ky_truoc_va_bien_dong(thu_muc):
    tao_bang(thu_muc / "kt.xlsx", dong=[("TEST01", 10000000, 26, 26, 500000, 0, 0, 1050000, 6000000),
                                       ("TEST09", 7000000, 26, 26, 0, 0, 0, 735000, 6265000)])
    kq = ds.doi_soat(cau_hinh(thu_muc, ky_truoc={"tep": "kt.xlsx", "trang": "TỔNG HỢP",
                                                 "cot": {"ma_nv": "Mã NV", "thuc_nhan": "Thực nhận"}}, nguong_bien_dong=0.2), thu_muc)
    vd = {(v["van_de"], v["ma_nv"]) for v in kq["van_de"]}
    assert ("Biến động thực nhận lớn so với kỳ trước", "TEST01") in vd
    assert ("Người không còn so với kỳ trước", "TEST09") in vd and ("Người mới so với kỳ trước", "TEST02") in vd


def test_tach_phap_nhan(tmp_path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(["Mã NV", "Công ty", "Thực nhận"])
    ws.append(["TEST01", "Máy", 100])
    ws.append(["TEST02", "Bao bì", 200])
    wb.save(str(tmp_path / "bl.xlsx"))
    ch = {"phap_nhan": "MAY", "ky": "2026-12", "bang_luong": {"tep": "bl.xlsx", "cot": {"ma_nv": "Mã NV", "thuc_nhan": "Thực nhận"},
                                                              "cot_phap_nhan": "Công ty", "gia_tri_phap_nhan": {"MAY": "Máy"}}}
    kq = ds.doi_soat(ch, tmp_path)
    assert kq["so_nguoi"] == 1 and kq["tong_hien_tai"] == 100
    assert any(v["van_de"] == "Bảng có dòng của pháp nhân khác" for v in kq["van_de"])


def test_ghi_excel_4_trang(thu_muc):
    kq = ds.doi_soat(cau_hinh(thu_muc), thu_muc)
    ra = thu_muc / "ra.xlsx"
    ds.ghi_excel(kq, ra)
    wb = openpyxl.load_workbook(ra)
    assert wb.sheetnames == ["TONG_QUAN", "VAN_DE", "DOI_CHIEU", "KIEM_TRA_CONG_THUC"]
    assert str(wb["DOI_CHIEU"]["F2"].value).startswith("=IF(")
    assert wb["VAN_DE"]["A2"].value == "CAO"


def test_main_ma_thoat(thu_muc):
    (thu_muc / "ch.json").write_text(json.dumps(cau_hinh(thu_muc), ensure_ascii=False), encoding="utf-8")
    assert ds.main(["--cau-hinh", str(thu_muc / "ch.json"), "--ra", str(thu_muc / "ra.xlsx")]) == 2


def test_bang_khop_het(tmp_path):
    tao_bang(tmp_path / "bl.xlsx", dong=DONG[:2], tong_thieu=False)
    tao_nguon(tmp_path / "ds.xlsx", {"TEST02": 2000000})
    kq = ds.doi_soat(cau_hinh(tmp_path), tmp_path)
    assert kq["dem_van_de"].get("CAO", 0) == 0 and kq["chenh_lech"] == 0
