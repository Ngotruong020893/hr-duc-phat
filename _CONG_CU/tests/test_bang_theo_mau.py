"""Bảng theo mẫu của HCNS và quy tắc chấm lần hai. Dữ liệu giả."""
import copy
import sys
from pathlib import Path

import openpyxl
import pytest

sys.path.insert(0, str(Path(__file__).parent.parent / "modules"))
import bang_theo_mau as m  # noqa: E402

MAU = Path(__file__).parents[2] / "_SKILL_SRC/hr-sang-loc-ung-vien/assets/bang_loc_cv_mau.xlsx"
NG = {"loai": 60, "goi": 70, "moi": 80}


def bang():
    dc = lambda l: [{"ma_luot": l, "ma_tc": "DK1", "loai": "Bắt buộc", "yeu_cau": "Cao đẳng", "ket_qua": "Đạt", "trich": "=Cao đẳng cơ khí", "trang": "Trang 1"},
                    {"ma_luot": l, "ma_tc": "TC1", "loai": "Ưu tiên", "yeu_cau": "Kinh nghiệm", "ket_qua": "Chưa đủ thông tin", "cau_hoi": "Hỏi thêm?", "diem": 5, "toi_da": 100}]
    luot = lambda l, d, d2: {"ma_luot": l, "ho_ten": "Ứng viên giả", "ly_do": "x", "ma_uv": "UV", "ma_tin": "VT-HN", "duong_dan_cv": "https://vi.du", "can_cu_nhan_dien": "Thư mục", "nhan_dien": "Đã xác định",
                             "tinh_trang_cv": "Đọc đủ", "theo_quy_tac": "Đủ điều kiện", "cau_hoi": "HR xem", "diem": d, "toi_da": 100, "diem_lan_hai": d2}
    return {"nguong": dict(NG), "vi_tri": [{"ma_tin": "VT-HN", "ten": "Vị trí giả", "don_vi": "Hà Nội", "so_tieu_chi": 2, "duyet": "Đã duyệt", "phien_ban": "v2", "lien_ket": "https://vi.du", "nguong_loai": 60, "thang_diem": 100}],
            "luot": [luot("L1", 82, 85), luot("L2", 75, 78)], "doi_chieu": dc("L1") + dc("L2")}


@pytest.mark.parametrize("d,k", [(None, False), (40, False), (54, False), (55, True), (65, True), (70, True), (95, True)])
def test_phai_cham_lai(d, k):
    assert m.phai_cham_lai(d, NG) is k


@pytest.mark.parametrize("a,b,k", [(83, 77, False), (72, 68, True), (61, 58, True), (62, 68, False)])
def test_khac_nhom(a, b, k):
    assert m.khac_nhom(a, b, NG) is k


@pytest.mark.parametrize("sua,mong", [
    (lambda b: b["luot"][0].update(diem_lan_hai=None), "chấm lần hai"), (lambda b: b["luot"][0].update(diem_lan_hai=68), "Mâu thuẫn"), (lambda b: b["luot"][1].update(ma_luot="L1"), "Trùng mã lượt"),
    (lambda b: b["doi_chieu"][0].update(trich=None), "thiếu câu trích"), (lambda b: b["doi_chieu"].pop(), "sai số tiêu chí"), (lambda b: b["luot"][0].update(nhan_dien="Rõ"), "danh sách của mẫu"),
    (lambda b: b["luot"][0].update(ket_luan_hr="Phù hợp"), "khóa lạ"), (lambda b: b["luot"][0].update(diem=65, diem_lan_hai=66), "dưới ngưỡng gọi")])
def test_bat_loi(sua, mong):
    b = bang()
    assert m.kiem(b) == []
    b = copy.deepcopy(b)
    sua(b)
    assert any(mong in x for x in m.kiem(b)), m.kiem(b)


def test_dien_giu_cong_thuc(tmp_path):
    ra = tmp_path / "ra.xlsx"
    m.dien(bang(), ra, MAU)
    a, b = openpyxl.load_workbook(MAU), openpyxl.load_workbook(ra)
    for s in a:
        for h in s.iter_rows(max_row=60):
            for o in h:
                if o.data_type == "f":
                    assert b[s.title][o.coordinate].value == o.value
    k = b["Kết quả"]
    assert k["B10"].value == "L1" and k["Z11"].value == 75 and all(k[f"{c}10"].value is None for c in "HJKLMNO")
    assert b["Đối chiếu"]["G10"].data_type == "s"
