"""Thử module Skill 11 (che_danh, bao_ve_du_lieu) bằng dữ liệu giả."""
from datetime import date, datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "modules"))
import bao_ve_du_lieu as bv  # noqa: E402
import che_danh  # noqa: E402

CHU = {"hcns@ducphat.test"}


def q(tep, thu_muc, loai, nguoi, vai="reader", muc=""):
    return {"tep": tep, "thu_muc": thu_muc, "muc_bao_mat": muc, "loai_quyen": loai, "nguoi": nguoi, "vai_tro": vai}


def test_che_danh_quet_va_ten_tep():
    kq = che_danh.quet("Ứng viên Trần Văn Bình, ĐT 0912345678")
    loai = {x["loai"] for x in kq}
    assert {"HỌ TÊN", "ĐIỆN THOẠI"} <= loai and all("Bình" not in x["goi_y"] for x in kq)
    tep = che_danh.quet_ten_tep(["CV-Trần Văn Bình-Thủ kho.pdf", "CV_UV-202612-01_Thu_kho.pdf", "Bang_luong_T12.xlsx"])
    assert [x["ten_tep"] for x in tep] == ["CV-Trần Văn Bình-Thủ kho.pdf"]


def test_che_danh_thay_ma():
    vb, n = che_danh.thay_ma("Lê Thị Hoa và Lê Thị Hoa Mai cùng phỏng vấn", {"Lê Thị Hoa": "UV-01", "Lê Thị Hoa Mai": "UV-02"})
    assert vb == "UV-01 và UV-02 cùng phỏng vấn" and n == 2


def test_ra_quyen_phat_hien():
    dong = [
        q("Bang_luong_T12.xlsx", "Bộ Não HR/03_KET_QUA/_MAT/2027-01", "user", "hcns@ducphat.test", "owner"),
        q("Bang_luong_T12.xlsx", "Bộ Não HR/03_KET_QUA/_MAT/2027-01", "user", "ketoan@ducphat.test", "writer"),
        q("Bang_luong_T12.xlsx", "Bộ Não HR/03_KET_QUA/_MAT/2027-01", "user", "giamdoc@ducphat.test"),
        q("Tin_tuyen.docx", "Bộ Não HR/03_KET_QUA/2027-01", "anyone", "", "reader", "M1"),
        q("CV-Trần Văn Bình.pdf", "Tuyển dụng/CV", "user", "cu.nhanvien@ducphat.test", "reader", "M2"),
        q("So_tuyen_dung.xlsx", "Bộ Não HR/01_DU_LIEU_CHUAN/D_NHAN_SU", "user", "ban@gmail.com", "reader", "M2"),
        q("So_tuyen_dung.xlsx", "Bộ Não HR/01_DU_LIEU_CHUAN/D_NHAN_SU", "domain", "ducphat.test", "reader", "M2"),
    ]
    kq = bv.ra_quyen(dong, CHU, {"giamdoc@ducphat.test"}, {"cu.nhanvien@ducphat.test"}, "ducphat.test")
    van_de = [(x["muc"], x["nguoi"], x["van_de"].split(" ")[0]) for x in kq["phat_hien"]]
    assert kq["lien_ket_cong_khai"] == 1 and kq["dem"]["CAO"] == 2  # kế toán xem lương, người đã nghỉ
    assert any(x["muc"] == "THẤP" and x["tep"] == "Tin_tuyen.docx" for x in kq["phat_hien"])  # M1 công khai: xác nhận
    assert ("CAO", "ketoan@ducphat.test", "Dữ") in van_de
    assert any(x["nguoi"] == "ban@gmail.com" and x["muc"] == "TRUNG BÌNH" for x in kq["phat_hien"])
    assert any("Tên tệp" in x["van_de"] for x in kq["phat_hien"])
    assert not any(x["nguoi"] == "giamdoc@ducphat.test" for x in kq["phat_hien"])  # được phép, chỉ quyền xem


def test_ra_quyen_excel(tmp_path):
    dong = [q("a.xlsx", "_MAT", "anyone", "", "reader")]
    kq = bv.ra_quyen(dong, CHU)
    bv.ghi_excel(kq, dong, tmp_path / "p.xlsx")
    import openpyxl
    wb = openpyxl.load_workbook(tmp_path / "p.xlsx")
    assert wb.sheetnames == ["TOM_TAT", "PHAT_HIEN", "TOAN_BO"] and wb["PHAT_HIEN"].max_row == 2


def test_den_han_xoa():
    dong = [
        {"ma": "UV-01", "loai": "CV trượt", "ngay_moc": "2026-11-10", "han_xoa": "", "dong_y_luu": ""},
        {"ma": "UV-02", "loai": "CV trượt", "ngay_moc": "2026-11-10", "han_xoa": "", "dong_y_luu": "Có"},
        {"ma": "UV-03", "loai": "CV trượt", "ngay_moc": "", "han_xoa": "", "dong_y_luu": ""},
        {"ma": "UV-04", "loai": "CV trượt", "ngay_moc": "2026-12-01", "han_xoa": "", "dong_y_luu": ""},
        {"ma": "UV-05", "loai": "CV trượt", "ngay_moc": "2026-10-01", "han_xoa": "2026-11-01", "ngay_da_xoa": "2026-11-02"},
        {"ma": "ĐP021", "loai": "Hồ sơ nghỉ việc", "han_xoa": "2026-12-01", "giu_theo_luat": "Hồ sơ BHXH, lưu theo luật"},
    ]
    kq = bv.den_han_xoa(dong, date(2026, 12, 18), sap=30, sau_ngay=30, dong_y_thang=12)
    assert [x["ma"] for x in kq["nhom"]["QUÁ HẠN"]] == ["UV-01"]  # 10/12 < 18/12
    assert [x["ma"] for x in kq["nhom"]["SẮP ĐẾN"]] == ["UV-04"]  # 31/12
    assert kq["dem"]["CHƯA CÓ HẠN"] == 1 and kq["dem"]["GIỮ THEO LUẬT"] == 1
    assert all(x["ma"] != "UV-02" for v in kq["nhom"].values() for x in v if v is not kq["nhom"]["GIỮ THEO LUẬT"])  # 10/11/2027 chưa tới
    assert all(x["ma"] != "UV-05" for v in kq["nhom"].values() for x in v)  # đã xoá


def test_su_co():
    kq = bv.su_co(datetime(2027, 1, 12, 9, 5), 72, datetime(2027, 1, 14, 17, 0))
    assert kq["han_bao_co_quan"] == "15/01/2027 09:05" and kq["con_lai_gio"] == 16.1 and kq["canh_bao"]
    kq2 = bv.su_co(datetime(2027, 1, 12, 9, 5), None)
    assert kq2["han_bao_co_quan"] is None and "TS-DLCN-SUCO-HAN" in kq2["canh_bao"][0]
