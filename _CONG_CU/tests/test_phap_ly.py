"""Bộ thử module Skill 04 (tham_so, quet_phap_ly). Số liệu giả, không dùng dữ liệu thật. Chạy: uv run pytest -q"""
import csv
import sys
from datetime import date
from pathlib import Path

import pytest

M = Path(__file__).resolve().parents[1] / "modules"
sys.path.insert(0, str(M))

import quet_phap_ly as qpl  # noqa: E402
import tham_so as ts  # noqa: E402

COT = ["MA_TS", "TEN", "GIA_TRI", "DON_VI", "PHAM_VI", "HIEU_LUC_TU", "HIEU_LUC_DEN", "NGUON_GHI_NHAN", "VAN_BAN",
       "NGUON_1", "NGUON_2", "NGAY_TRA", "TRANG_THAI"]
N1 = "Công báo – https://congbaocdn.chinhphu.vn/a.pdf"
N2 = "VBHN – https://datafiles.chinhphu.vn/b.pdf"
MIEN = ["vbpl.vn", "chinhphu.vn", "congbaocdn.chinhphu.vn", "gov.vn"]


def dong(**k):
    d = dict.fromkeys(COT, "")
    d.update(k)
    return d


def dl05_mau():
    return [
        dong(MA_TS="TS-THUVIEC-CAODANG", GIA_TRI="60", PHAM_VI="Cao đẳng", HIEU_LUC_TU="01/01/2021", VAN_BAN="Điều 25",
             NGUON_1=N1, NGUON_2=N2, NGAY_TRA="18/12/2026", TRANG_THAI="ĐÃ TRA"),
        dong(MA_TS="TS-THUVIEC-TRUNGCAP", GIA_TRI="30", PHAM_VI="Trung cấp", HIEU_LUC_TU="01/01/2021", VAN_BAN="Điều 25",
             NGUON_1=N1, NGUON_2=N2, NGAY_TRA="18/12/2026", TRANG_THAI="ĐÃ TRA"),
        dong(MA_TS="TS-THUVIEC-KHAC", GIA_TRI="6", PHAM_VI="Khác", HIEU_LUC_TU="01/01/2021", VAN_BAN="Điều 25",
             NGUON_1=N1, NGUON_2=N2, NGAY_TRA="18/12/2026", TRANG_THAI="ĐÃ TRA"),
        dong(MA_TS="TS-THUVIEC-QUANLY", GIA_TRI="180", PHAM_VI="Quản lý", HIEU_LUC_TU="01/01/2021", VAN_BAN="Điều 25",
             NGUON_1=N1, NGUON_2=N2, NGAY_TRA="18/12/2026", TRANG_THAI="ĐÃ TRA"),
        dong(MA_TS="TS-THUVIEC-LUONG", GIA_TRI="85", PHAM_VI="Mọi", HIEU_LUC_TU="01/01/2021", VAN_BAN="Điều 26",
             NGUON_1=N1, NGUON_2=N2, NGAY_TRA="18/12/2026", TRANG_THAI="ĐÃ TRA"),
        dong(MA_TS="TS-THUVIEC", TRANG_THAI="THAY THẾ", NGUON_GHI_NHAN="cũ"),
        dong(MA_TS="TS-LTT", GIA_TRI="x", TRANG_THAI="CẦN TRA LẠI"),
    ]


VAN_BAN = [
    {"SO_HIEU": "45/2019/QH14", "TEN": "Bộ luật Lao động", "TINH_TRANG": "CÒN HIỆU LỰC", "HIEU_LUC_TU": "01/01/2021", "NGAY_TRA": "18/12/2026", "GHI_CHU": ""},
    {"SO_HIEU": "10/2012/QH13", "TEN": "Bộ luật Lao động (cũ)", "TINH_TRANG": "HẾT HIỆU LỰC", "HIEU_LUC_DEN": "31/12/2020",
     "NGAY_TRA": "18/12/2026", "GHI_CHU": "Hết hiệu lực; thay bằng 45/2019/QH14"},
    {"SO_HIEU": "52/2026/QH16", "TEN": "Luật sửa đổi", "TINH_TRANG": "CHƯA CÓ HIỆU LỰC", "HIEU_LUC_TU": "01/03/2027", "NGAY_TRA": "18/12/2026"},
]
DIEU = [{"MA_DK": m, "TRANG_THAI": "ĐÃ TRA"} for m in ("DK-BLLD-17", "DK-BLLD-25", "DK-BLLD-26", "DK-BLLD-127")]
DL01 = [
    {"MA_MUC": "PN-TEN", "PHAP_NHAN": "MAY", "GIA_TRI": "Công ty TNHH Máy Thử Nghiệm"},
    {"MA_MUC": "PN-TEN", "PHAP_NHAN": "BAOBI", "GIA_TRI": "Công ty CP Bao Bì Thử Nghiệm"},
    {"MA_MUC": "PN-HAUTO", "PHAP_NHAN": "MAY", "GIA_TRI": "-MTN"},
    {"MA_MUC": "PN-HAUTO", "PHAP_NHAN": "BAOBI", "GIA_TRI": "-BBTN"},
]
NGAY_KY = date(2027, 1, 5)


def q(vb, phap_nhan="MAY", nhom="", dl05=None):
    return qpl.quet(vb, dl05 if dl05 is not None else dl05_mau(), VAN_BAN, DIEU, DL01, phap_nhan, NGAY_KY, nhom)


def nhom_loi(kq):
    return {x["nhom"] for x in kq["phat_hien"]}


# ---------- tham_so ----------
def test_kiem_dat():
    kq = ts.kiem(dl05_mau(), MIEN, date(2026, 12, 20), 180)
    assert kq["loi"] == [] and kq["so_dong_DA_TRA"] == 5 and len(kq["chua_ap_duoc_CAN_TRA_LAI"]) == 1


def test_kiem_bat_loi():
    ds = dl05_mau()
    ds[0]["NGUON_2"] = ds[0]["NGUON_1"]                      # hai nguồn trùng
    ds[1]["NGUON_1"] = "Báo – https://baomoi.com/x"          # nguồn không chính thống
    ds[2]["NGAY_TRA"] = ""                                   # thiếu ngày tra
    ds.append(dong(MA_TS="TS-THUVIEC-LUONG", GIA_TRI="70", PHAM_VI="Mọi", HIEU_LUC_TU="01/06/2026", VAN_BAN="x",
                   NGUON_1=N1, NGUON_2=N2, NGAY_TRA="18/12/2026", TRANG_THAI="ĐÃ TRA"))  # chồng hiệu lực
    ds.append(dong(MA_TS="TS-X", TRANG_THAI="ĐÃ DUYỆT"))      # trạng thái lạ
    loi = " | ".join(ts.kiem(ds, MIEN, date(2026, 12, 20), 180)["loi"])
    for y in ("hai nguồn trùng", "không có địa chỉ thuộc danh sách", "thiếu hoặc sai NGAY_TRA", "chồng nhau", "không hợp lệ"):
        assert y in loi


def test_kiem_canh_bao_tra_lau():
    kq = ts.kiem(dl05_mau(), MIEN, date(2027, 12, 31), 180)
    assert kq["loi"] == [] and kq["canh_bao"]


def test_mien_baochinhphu_khong_khop_chinhphu():
    assert not ts.url_hop_le("https://baochinhphu.vn/x", ["chinhphu.vn"])
    assert ts.url_hop_le("https://media.bcy.gov.vn/x.pdf", ["gov.vn"])


def test_tra_theo_ngay():
    ds = dl05_mau() + [dong(MA_TS="TS-LE", GIA_TRI="11", HIEU_LUC_TU="01/01/2021", HIEU_LUC_DEN="28/02/2027",
                            TRANG_THAI="ĐÃ TRA"),
                       dong(MA_TS="TS-LE", GIA_TRI="13", HIEU_LUC_TU="01/03/2027", TRANG_THAI="ĐÃ TRA")]
    assert [r["GIA_TRI"] for r in ts.tra(ds, "TS-LE", date(2027, 2, 1))] == ["11"]
    assert [r["GIA_TRI"] for r in ts.tra(ds, "TS-LE", date(2027, 3, 1))] == ["13"]
    assert len(ts.tra(ds, "TS-THUVIEC", NGAY_KY)) == 5   # bỏ dòng THAY THẾ
    assert ts.tra(ds, "TS-LTT", NGAY_KY) == []            # CẦN TRA LẠI không được áp


def test_so_sanh_bat_ghi_de():
    cu = dl05_mau()
    moi = [dict(r) for r in cu]
    moi[6]["TRANG_THAI"] = "THAY THẾ"
    moi[6]["NGUON_GHI_NHAN"] += " ghi thêm"
    moi.append(dong(MA_TS="TS-LTT", GIA_TRI="y", TRANG_THAI="ĐÃ TRA"))
    assert ts.so_sanh(cu, moi)["loi"] == []
    moi[0]["GIA_TRI"] = "90"                                 # ghi đè giá trị đã tra
    assert ts.so_sanh(cu, moi)["loi"]


def test_doc_bang_json_va_csv(tmp_path):
    (tmp_path / "a.json").write_text('{"values": [["MA_TS","GIA_TRI"],["TS-A","\'01/01/2021"]]}', encoding="utf-8")
    assert ts.doc_bang(str(tmp_path / "a.json")) == [{"MA_TS": "TS-A", "GIA_TRI": "01/01/2021"}]
    with open(tmp_path / "b.csv", "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows([["MA_TS", "GIA_TRI"], ["TS-B", "2"], ["", ""]])
    assert ts.doc_bang(str(tmp_path / "b.csv")) == [{"MA_TS": "TS-B", "GIA_TRI": "2"}]


# ---------- quet_phap_ly ----------
HD_LOI = """HỢP ĐỒNG THỬ VIỆC Số: 05/2027/HĐTV-BBTN
Căn cứ Bộ luật Lao động năm 2012;
Bên A: Công ty TNHH Máy Thử Nghiệm
Điều 2. Thời gian thử việc
Thời gian thử việc: 90 ngày, từ 05/01/2027.
Điều 3. Tiền lương
Lương thử việc bằng 80% mức lương chính thức.
Điều 4. Nghĩa vụ
Người lao động nộp bản chính bằng tốt nghiệp cho phòng nhân sự giữ trong thời gian làm việc.
Người lao động đặt cọc 2 triệu đồng.
Đi muộn bị phạt 50.000 đồng mỗi lần.
Hết thời gian thử việc có thể gia hạn thử việc thêm 30 ngày.
"""


def test_quet_bat_du_loi():
    kq = q(HD_LOI, nhom="CAODANG")
    n = nhom_loi(kq)
    for y in ("Dẫn văn bản hết hiệu lực", "Lẫn pháp nhân: có PN-HAUTO của BAOBI", "Thời gian thử việc vượt trần",
              "Lương thử việc dưới tỷ lệ tối thiểu", "Giữ bản chính giấy tờ", "Buộc bảo đảm bằng tiền, tài sản",
              "Phạt tiền, cắt lương thay kỷ luật", "Gia hạn hoặc thử việc lần hai"):
        assert y in n, y
    assert kq["ket_luan_phan_script"] == "SỬA"
    assert all(x["goi_y"] for x in kq["phat_hien"])
    hh = [x for x in kq["phat_hien"] if x["nhom"] == "Dẫn văn bản hết hiệu lực"][0]
    assert "45/2019/QH14" in hh["goi_y"] and "dòng 2" in hh["vi_tri"]


def test_quet_van_ban_sach():
    vb = ("HỢP ĐỒNG THỬ VIỆC Số 01/2027/HĐTV-MTN\nCăn cứ Bộ luật Lao động số 45/2019/QH14;\n"
          "Bên A: Công ty TNHH Máy Thử Nghiệm\nThời gian thử việc: 30 ngày.\n"
          "Lương thử việc bằng 85% mức lương của công việc.\n"
          "Người lao động xuất trình bản chính bằng tốt nghiệp để đối chiếu và nộp bản sao.\n")
    kq = q(vb, nhom="TRUNGCAP")
    assert kq["phat_hien"] == [] and kq["ket_luan_phan_script"] == "ĐẠT"


def test_quet_ne_bhxh_la_dung():
    kq = q("Bên A: Công ty TNHH Máy Thử Nghiệm\nNgười lao động cam kết không tham gia BHXH, nhận thêm tiền vào lương.")
    assert kq["ket_luan_phan_script"] == "DỪNG"


def test_quet_thieu_phap_nhan_khong_doan():
    kq = q("QUYẾT ĐỊNH về việc điều chuyển Số 10/2027/QĐ-BBTN\nBên A: Công ty TNHH Máy Thử Nghiệm", phap_nhan="")
    assert kq["phap_nhan"].startswith("CHƯA RÕ") and set(kq["dau_hieu_phap_nhan"]) == {"MAY", "BAOBI"}
    assert any("Chưa có pháp nhân" in x for x in kq["khong_kiem_duoc"])
    assert kq["ket_luan_phan_script"] == "CHƯA KẾT LUẬN"


def test_can_cu_ghep_ma_dl05_khong_bao_nham():
    kq = q("Bên A: Công ty TNHH Máy Thử Nghiệm\nThời gian thử việc: 90 ngày.", nhom="CAODANG")
    x = [p for p in kq["phat_hien"] if p["nhom"] == "Thời gian thử việc vượt trần"][0]
    assert "chưa có trong DL06" not in x["can_cu"] and x["muc"] == "CHẶN"


def test_quet_thu_viec_khong_ro_nhom():
    kq = q("Bên A: Công ty TNHH Máy Thử Nghiệm\nThời gian thử việc: 45 ngày.", nhom="")
    assert not kq["phat_hien"] and any("cần xác định nhóm" in x for x in kq["khong_kiem_duoc"])


def test_quet_khong_co_tham_so_thi_khong_ket_luan():
    kq = q("Bên A: Công ty TNHH Máy Thử Nghiệm\nThời gian thử việc: 90 ngày. Lương thử việc 70%.", dl05=[])
    assert not kq["phat_hien"] and any("TS-THUVIEC" in x for x in kq["khong_kiem_duoc"])


def test_quet_luat_chua_hieu_luc_va_chua_co_trong_dl06():
    kq = q("Bên A: Công ty TNHH Máy Thử Nghiệm\nCăn cứ Luật số 52/2026/QH16; Nghị định 145/2020/NĐ-CP.")
    n = nhom_loi(kq)
    assert "Dẫn văn bản chưa có hiệu lực tại ngày ký" in n and "Dẫn văn bản chưa có trong DL06" in n
    assert kq["ket_luan_phan_script"] == "SỬA"


def test_quet_cau_noi_dieu_cam_khong_bat():
    vb = "Bên A: Công ty TNHH Máy Thử Nghiệm\nCông ty không giữ bản chính văn bằng của người lao động; không yêu cầu đặt cọc."
    assert q(vb)["phat_hien"] == []


def test_quet_doc_docx(tmp_path):
    from docx import Document
    d = Document()
    d.add_paragraph("Căn cứ Bộ luật Lao động năm 2012")
    t = d.add_table(rows=1, cols=2)
    t.cell(0, 0).text = "Lương thử việc"
    t.cell(0, 1).text = "bằng 80% lương thử việc chính thức"
    d.save(str(tmp_path / "a.docx"))
    vb = qpl.doc_van_ban(str(tmp_path / "a.docx"))
    assert "2012" in vb and "80%" in vb


@pytest.mark.parametrize("so,ky", [("Thời gian thử việc: 02 tháng.", "Thời gian thử việc ghi bằng tháng")])
def test_quet_thang(so, ky):
    assert ky in nhom_loi(q("Bên A: Công ty TNHH Máy Thử Nghiệm\n" + so, nhom="CAODANG"))
