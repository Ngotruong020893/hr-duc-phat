"""Bộ thử module dùng chung (số liệu giả, không dữ liệu thật). Chạy: uv run pytest -q"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

M = Path(__file__).resolve().parents[1] / "modules"
sys.path.insert(0, str(M))

import ban_giao  # noqa: E402
import kiem_phieu_cham as kpc  # noqa: E402
import tong_hop_pv as thp  # noqa: E402
import xep_nhom_cv as xn  # noqa: E402
from tu_cam import quet  # noqa: E402


# ---------- tu_cam ----------
@pytest.mark.parametrize("vb,nhom", [
    ("Ưu tiên nữ dưới 30 tuổi", {"giới tính", "tuổi"}),
    ("Tuyển nam, dưới 35 tuổi", {"giới tính", "tuổi"}),
    ("Ưu tiên ứng viên chưa lập gia đình", {"hôn nhân, gia đình"}),
    ("Bao giờ em định sinh con?", {"thai sản, sinh con"}),
    ("Ứng viên có hộ khẩu Hà Nội, ngoại hình ưa nhìn", {"quê quán, nơi sinh, dân tộc, tôn giáo", "ngoại hình, sức khoẻ không gắn việc"}),
])
def test_tu_cam_bat(vb, nhom):
    assert nhom <= {x["nhom"] for x in quet(vb)}


@pytest.mark.parametrize("vb", [
    "Làm việc tại 126D Tam Trinh, Hoàng Mai, Hà Nội, Việt Nam",
    "Không dùng năm sinh, giới tính, hôn nhân, quê quán, ảnh để chấm",
    "Từ 1 năm làm kho; thành thạo Excel",
    "Năm sinh (chỉ để định danh)",
])
def test_tu_cam_khong_bat_nham(vb):
    assert quet(vb) == []


# ---------- kiem_phieu_cham ----------
def phieu_mau():
    return {"ma_vt": "VT-THU", "tieu_chi": [
        {"stt": 1, "ten": "Kinh nghiệm kho", "dau_hieu": "Thủ kho, thời gian", "dai_diem": "20–25: chính / 12–19: phụ / 0–11: không", "toi_da": 25},
        {"stt": 2, "ten": "Loại hàng", "dau_hieu": "Bao bì, vật tư", "dai_diem": "16–20: đúng / 8–15: gần / 0–7: không rõ", "toi_da": 20},
        {"stt": 3, "ten": "Chứng từ", "dau_hieu": "Phiếu nhập xuất", "dai_diem": "12–15: rõ / 6–11: có / 0–5: không", "toi_da": 15},
        {"stt": 4, "ten": "Công cụ", "dau_hieu": "Phần mềm kho", "dai_diem": "12–15: rõ / 6–11: có / 0–5: không", "toi_da": 15},
        {"stt": 5, "ten": "Đi lại", "dau_hieu": "Đi lại được", "dai_diem": "12–15: gần / 6–11: xa / 0–5: rất xa", "toi_da": 15},
        {"stt": 6, "ten": "Ổn định", "dau_hieu": "Mốc thời gian", "dai_diem": "8–10: tốt / 4–7: ngắn / 0–3: nhiều", "toi_da": 10}],
        "ko": [{"ma": "KO2", "dieu_kien": "Từ 1 năm làm kho"}], "nguong": {"goi": 80, "can_nhac": 70, "du_phong": 60}}


def test_phieu_dat():
    assert kpc.kiem(phieu_mau()) == []


def test_phieu_sai_tong_va_dai_ho():
    p = phieu_mau()
    p["tieu_chi"][5]["toi_da"] = 5
    p["tieu_chi"][0]["dai_diem"] = "20–25: a / 10–18: b / 0–9: c"
    loi = " ".join(kpc.kiem(p))
    assert "phải bằng 100" in loi and "hở hoặc chồng" in loi


def test_phieu_tieu_chi_phan_biet():
    p = phieu_mau()
    p["tieu_chi"][5]["dau_hieu"] = "Nam, dưới 35 tuổi"
    assert any("phân biệt" in x for x in kpc.kiem(p))


# ---------- xep_nhom_cv ----------
def test_xep_nhom(tmp_path):
    (tmp_path / "a.txt").write_text("Thủ kho chính tại công ty bao bì 3 năm. Dùng phần mềm MISA kho.", encoding="utf-8")
    (tmp_path / "b.txt").write_text("Nhân viên bán hàng 6 tháng.", encoding="utf-8")
    tc = [{"stt": i, "ten": f"TC{i}", "toi_da": t} for i, t in enumerate([25, 20, 15, 15, 15, 10], 1)]

    def uv(ma, tep, diem, ko, trich="Thủ kho chính tại công ty bao bì 3 năm"):
        return {"ma_uv": ma, "tep_cv": tep, "ko": ko, "cau_can_hoi": ["Làm kho bao lâu?"],
                "diem": [{"stt": i, "diem": d, "trich": trich if d else "", "thieu_thong_tin": d is None} for i, d in enumerate(diem, 1)]}
    bang = {"tieu_chi": tc, "nguong": {"goi": 80, "can_nhac": 70, "du_phong": 60}, "ung_vien": [
        uv("UV1", "a.txt", [25, 20, 15, 12, 10, 8], [{"ma": "KO2", "ket_qua": "Đáp ứng", "trich": "3 năm"}]),
        uv("UV2", "a.txt", [25, 20, 15, 12, 10, 8], [{"ma": "KO2", "ket_qua": "Chưa xác định"}]),
        uv("UV3", "b.txt", [0, 0, 0, 0, 0, 0], [{"ma": "KO2", "ket_qua": "Chưa đáp ứng", "trich": "Nhân viên bán hàng 6 tháng"}]),
        uv("UV4", "a.txt", [20, None, None, 10, None, 8], [{"ma": "KO2", "ket_qua": "Đáp ứng", "trich": "3 năm"}]),
        uv("UV5", "a.txt", [18, 15, 10, 10, 8, 5], [{"ma": "KO2", "ket_qua": "Đáp ứng", "trich": "3 năm"}]),
        uv("UV6", "a.txt", [5, 5, 5, 5, 5, 5], [{"ma": "KO2", "ket_qua": "Đáp ứng", "trich": "3 năm"}]),
    ]}
    ds, ct, loi = xn.chay(bang, tmp_path)
    nhom = {x["MA_UV"]: x["NHOM"] for x in ds}
    assert loi == []
    assert nhom == {"UV1": "Gọi sơ vấn", "UV2": "Xác minh trước", "UV3": "HR xem xét", "UV4": "Đề nghị bổ sung",
                    "UV5": "Chưa phù hợp", "UV6": "Chưa phù hợp"}
    assert "dự phòng" in next(x["LY_DO"] for x in ds if x["MA_UV"] == "UV5")


def test_trich_bia(tmp_path):
    (tmp_path / "a.txt").write_text("Kế toán 2 năm", encoding="utf-8")
    bang = {"tieu_chi": [{"stt": 1, "ten": "KN", "toi_da": 100}], "nguong": {"goi": 80, "can_nhac": 70, "du_phong": 60},
            "ung_vien": [{"ma_uv": "UV1", "tep_cv": "a.txt", "ko": [], "ghi_chu": "ưu tiên nữ",
                          "diem": [{"stt": 1, "diem": 90, "trich": "Kế toán trưởng 10 năm"}]}]}
    _, _, loi = xn.chay(bang, tmp_path)
    j = " ".join(loi)
    assert "không có trong CV" in j and "phân biệt" in j


# ---------- tong_hop_pv ----------
def pv(muc_chot, ko=None):
    nl = [{"ma": "K1", "trong_so": 30, "muc_can": 3, "tinh_chat": "Lõi"},
          {"ma": "S1", "trong_so": 30, "muc_can": 3, "tinh_chat": "Lõi"},
          {"ma": "A1", "trong_so": 20, "muc_can": 3, "tinh_chat": "Ngưỡng loại"},
          {"ma": "K2", "trong_so": 20, "muc_can": 3, "tinh_chat": "Đào tạo được"}]
    bc = {m: "ví dụ thật" for m in ("K1", "S1", "A1", "K2")}
    return {"nang_luc": nl, "diem_san": 58, "nguong_chot": 70, "ko_ket_qua": ko or {"KO1": "Không vi phạm"},
            "nguoi_cham": [{"vai": "HCNS", "muc": dict(muc_chot), "bang_chung": bc}], "muc_chot": muc_chot}


def test_pv_chot():
    _, loi, kq = thp.chay(pv({"K1": 4, "S1": 4, "A1": 4, "K2": 2}))
    assert loi == [] and kq["ket_luan_de_xuat"] == "Chốt"


def test_pv_loai_nguong_loai():
    _, _, kq = thp.chay(pv({"K1": 5, "S1": 5, "A1": 2, "K2": 5}))
    assert kq["ket_luan_de_xuat"] == "Loại"


def test_pv_can_nhac():
    _, _, kq = thp.chay(pv({"K1": 3, "S1": 3, "A1": 3, "K2": 3}))
    assert kq["ket_luan_de_xuat"] == "Cân nhắc"  # 60 điểm


def test_pv_thieu_bang_chung_va_lech():
    p = pv({"K1": 4, "S1": 4, "A1": 4, "K2": 4})
    p.pop("muc_chot")
    p["nguoi_cham"].append({"vai": "Trưởng BP", "muc": {"K1": 2, "S1": 4, "A1": 4, "K2": 4}, "bang_chung": {}})
    _, loi, _ = thp.chay(p)
    j = " ".join(loi)
    assert "không có bằng chứng" in j and "Lệch từ 2 bậc" in j


# ---------- ban_giao ----------
def test_ban_giao_cam_tu_duyet():
    r = subprocess.run([sys.executable, str(M / "ban_giao.py"), "khoi", "--skill", "SK15", "--stt", "1", "--viec", "x",
                        "--phap-nhan", "MAY", "--ky", "2026-12", "--file", "a", "--muc", "M2", "--trang-thai", "ĐÃ DUYỆT",
                        "--nguon", "DL11"], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode != 0 and "bằng chứng" in (r.stderr + r.stdout)


def test_ban_giao_trang_thai():
    assert ban_giao.du_trang_thai("ĐÃ DUYỆT", "NHÁP")
    assert not ban_giao.du_trang_thai("NHÁP", "ĐÃ DUYỆT")
    assert not ban_giao.du_trang_thai("CHỜ DUYỆT", "ĐÃ DUYỆT")


# ---------- kiem_tin_tuyen ----------
import kiem_tin_tuyen as ktt  # noqa: E402
import kiem_thu_moi as ktm  # noqa: E402
import lich_thu_viec as ltv  # noqa: E402
from datetime import date  # noqa: E402

TIN_DAT = """TUYỂN DỤNG – Vị trí: Thủ kho. Địa điểm làm việc: kho Thường Tín, Hà Nội.
Mô tả công việc: nhập, xuất, kiểm kê. Yêu cầu: từ 1 năm làm kho.
Thời gian làm việc: Thứ 2 – Thứ 6, sáng Thứ 7. Thu nhập 10–13 triệu/tháng. Thử việc 30 ngày.
Cách nộp hồ sơ: gửi CV qua email, hạn nhận 31/12/2026. Ứng viên không phải trả bất kỳ khoản chi phí nào cho việc tuyển dụng."""


def test_tin_dat():
    kq = ktt.kiem(TIN_DAT)
    assert kq["diem_dat"] == 10 and kq["muc_bat_buoc_thieu"] == []


def test_tin_vi_pham():
    kq = ktt.kiem(TIN_DAT + " Ưu tiên nữ chưa lập gia đình, ngoại hình ưa nhìn. Nộp bản chính bằng cấp. Thu nhập không giới hạn.")
    sai = {x["muc"][:2].strip() for x in kq["chi_tiet"] if not x["dat"]}
    assert {"1", "3", "6", "7"} <= sai and kq["cum_hua_hen_can_xac_nhan"]


def test_thu_moi():
    t = {"vi_tri": "Thủ kho", "phap_nhan": "BAOBI", "noi_lam": "Thường Tín", "quan_ly_truc_tiep": "x", "ngay_bat_dau": "2027-01-05",
         "so_ngay_thu_viec": 30, "luong_cong_viec": 12000000, "luong_thu_viec": 10200000, "thoi_gio_lam_viec": "x",
         "loai_hd_du_kien": "x", "han_tra_loi": "2026-12-25", "ty_le_luong_thu_viec_toi_thieu": 0.85, "tran_thu_viec_ngay": 30,
         "khung_luong": [10000000, 13000000], "bang_chung_duyet_luong": "tin duyệt lưu file"}
    assert ktm.kiem(t)["dat"]
    t2 = dict(t, luong_thu_viec=9000000, so_ngay_thu_viec=90, bang_chung_duyet_luong="")
    assert len(ktm.kiem(t2)["loi"]) == 3
    t3 = dict(t)
    t3.pop("ty_le_luong_thu_viec_toi_thieu")
    assert not ktm.kiem(t3)["dat"]


def test_lich_thu_viec():
    kq = ltv.tinh(date(2027, 1, 5), 30, 30)
    assert kq["ket_thuc"] == "2027-02-03" and kq["loi"] == [] and len(kq["moc"]) == 4
    assert ltv.tinh(date(2027, 1, 5), 90, 60)["loi"]
    assert ltv.tinh(date(2027, 1, 5), 30, None)["loi"]


# ---------- kiem_jd, an_danh ----------
import kiem_jd  # noqa: E402
from an_danh import an  # noqa: E402


def jd_mau():
    return {"vi_tri": "Thủ kho", "phap_nhan": "BAOBI", "noi_lam": "Kho Thường Tín", "quan_ly_truc_tiep": "Head BU Bao bì",
            "quyen_han": ["Từ chối xuất hàng khi chưa có phiếu"], "nang_luc": ["Nghiệp vụ kho"],
            "nhiem_vu": [
                {"ten": "Nhập hàng", "ty_trong": 30, "ket_qua": "100% phiếu nhập ghi sổ trong ngày"},
                {"ten": "Xuất hàng", "ty_trong": 30, "ket_qua": "Không xuất khi chưa có phiếu; sai mã dưới 0,5%"},
                {"ten": "Kiểm kê", "ty_trong": 25, "ket_qua": "Kiểm kê hằng tháng, có biên bản chênh lệch"},
                {"ten": "Sắp xếp", "ty_trong": 15, "ket_qua": "Mọi mã hàng có mã vị trí trong 30 ngày đầu"}]}


def test_jd_dat():
    assert kiem_jd.kiem(jd_mau())["dat"]


def test_jd_loi():
    j = jd_mau()
    j["nhiem_vu"][0]["ty_trong"] = 20
    j["nhiem_vu"][1]["ket_qua"] = "Hoàn thành việc được giao"
    j["yeu_cau_khac"] = "Ưu tiên nữ dưới 30 tuổi"
    loi = " ".join(kiem_jd.kiem(j)["loi"])
    assert "100%" in loi and "kiểm chứng" in loi and "phân biệt" in loi


def test_an_danh():
    vb, n = an("Ứng viên Nguyễn Văn Bình, CCCD 001203004005, ĐT 0912 345 678, email a.b@gmail.com, lương 12.000.000 đồng; mã ĐP021, UV-202612-01")
    assert "Bình" not in vb and "001203004005" not in vb and "0912" not in vb and "gmail" not in vb and "12.000.000" not in vb
    assert "ĐP021" in vb and "UV-202612-01" in vb and n >= 5


def test_lich_thu_viec_cuoi_tuan():
    kq = ltv.tinh(date(2027, 1, 5), 30, 30)
    moc10 = next(m for m in kq["moc"] if m["moc"].startswith("Trước kết thúc"))
    assert moc10["ngay"] == "2027-01-24" and "2027-01-22" in moc10.get("goi_y", "")


def test_an_danh_khong_che_dia_danh():
    vb, n = an("Trụ sở Hà Nội, kho Thường Tín, chi nhánh TP.HCM; ứng viên Hà Văn Long")
    assert "Hà Nội" in vb and "Long" not in vb and n == 1


# ---------- ban_giao: chuẩn hoá kỳ ----------
@pytest.mark.parametrize("vao,ra", [("2027-01", "2027-01"), ("202701", "2027-01"), ("01/2027", "2027-01"),
                                    ("1/2027", "2027-01"), ("T12/2026", "2026-12"), ("13/2026", ""), ("x", "")])
def test_chuan_ky(vao, ra):
    assert ban_giao.chuan_ky(vao) == ra


# ---------- bổ sung 18/12/2026: tham số TS-THUVIEC-* (DL05 v2) ----------
def test_lich_thu_viec_ngay_lam_viec():
    tuan = {0, 1, 2, 3, 4}  # T2-T6, chỉ để thử; tuần thật lấy từ DL08 › CS-GIOLAM
    # 05/01/2027 là thứ Ba: 6 ngày làm việc → thứ Ba 12/01/2027 (bỏ thứ Bảy, Chủ nhật)
    kq = ltv.tinh(date(2027, 1, 5), 6, 6, "ngày làm việc", tuan, {date(2027, 1, 1)})
    assert kq["ket_thuc"] == "2027-01-12" and kq["loi"] == [] and len(kq["moc"]) == 2
    # ngày nghỉ lễ trong khoảng được bỏ qua
    kq2 = ltv.tinh(date(2027, 1, 5), 6, 6, "ngày làm việc", tuan, {date(2027, 1, 7)})
    assert kq2["ket_thuc"] == "2027-01-13"
    # thiếu tuần làm việc → không tính, báo lỗi
    kq3 = ltv.tinh(date(2027, 1, 5), 6, 6, "ngày làm việc")
    assert kq3["ket_thuc"] is None and any("CS-GIOLAM" in x for x in kq3["loi"])
    # bắt đầu vào thứ Bảy: ngày làm việc đầu tiên là thứ Hai
    kq4 = ltv.tinh(date(2027, 1, 9), 1, 6, "ngày làm việc", tuan, {date(2027, 1, 1)})
    assert kq4["ket_thuc"] == "2027-01-11" and kq4["canh_bao"]


def test_lich_thu_viec_tran_vi_tri_va_ngan():
    # từ 18/12/2026 mức của vị trí (DL11 đã duyệt) là giới hạn cứng
    kq = ltv.tinh(date(2027, 1, 5), 60, 60, tran_vi_tri=30)
    assert any("DL11" in x for x in kq["loi"])
    kq2 = ltv.tinh(date(2027, 1, 5), 6, 6, "ngày làm việc", {0, 1, 2, 3, 4, 5}, {date(2027, 1, 1)})
    assert any("Thử việc ngắn" in x for x in kq2["canh_bao"])
    with pytest.raises(ValueError):
        ltv.chuan_don_vi("tuần")


def test_thu_moi_tham_so_moi():
    t = {"vi_tri": "Thủ kho", "phap_nhan": "BAOBI", "noi_lam": "Thường Tín", "quan_ly_truc_tiep": "x", "ngay_bat_dau": "2027-01-05",
         "so_ngay_thu_viec": 30, "luong_cong_viec": 12000000, "luong_thu_viec": 10200000, "thoi_gio_lam_viec": "x",
         "loai_hd_du_kien": "x", "han_tra_loi": "2026-12-25", "ty_le_luong_thu_viec_toi_thieu": 85, "tran_thu_viec_ngay": 60,
         "don_vi_tran": "ngày", "khung_luong": [10000000, 13000000], "bang_chung_duyet_luong": "tin duyệt lưu file",
         "thoi_han_hd_du_kien_thang": 12, "hd_toi_thieu_de_thu_viec_thang": 1, "thu_viec_toi_da_vi_tri": 60}
    assert ktm.kiem(t)["dat"]  # 85 hiểu là 85 %
    assert not ktm.kiem(dict(t, luong_thu_viec=10000000))["dat"]
    # khác đơn vị: thử việc ghi ngày, trần tính theo ngày làm việc
    kq = ktm.kiem(dict(t, so_ngay_thu_viec=6, tran_thu_viec_ngay=6, don_vi_tran="ngày làm việc"))
    assert not kq["dat"] and any("cùng đơn vị" in x for x in kq["loi"])
    assert ktm.kiem(dict(t, so_ngay_thu_viec=6, tran_thu_viec_ngay=6, don_vi_tran="ngày làm việc", don_vi_thu_viec="ngày làm việc"))["dat"]
    # hợp đồng quá ngắn, thử việc lần hai, vượt mức vị trí
    assert any("không áp dụng thử việc" in x for x in ktm.kiem(dict(t, thoi_han_hd_du_kien_thang=0.5))["loi"])
    assert any("lần hai" in x for x in ktm.kiem(dict(t, lan_thu_viec_truoc_cung_viec=True))["loi"])
    kq2 = ktm.kiem(dict(t, so_ngay_thu_viec=45, thu_viec_toi_da_vi_tri=30))
    assert not kq2["dat"] and any("DL11" in x for x in kq2["loi"])


# ---------- bổ sung 18/12/2026 (QD-20261218-TD): giới hạn 2 tháng, tuần T2–T7 ----------
def test_them_thang():
    from ngay_lam_viec import het_ky_thang, them_thang
    assert them_thang(date(2027, 1, 31), 1) == date(2027, 2, 28)
    assert them_thang(date(2026, 12, 15), 2) == date(2027, 2, 15)
    assert het_ky_thang(date(2027, 1, 5), 2) == date(2027, 3, 4)
    assert het_ky_thang(date(2027, 7, 1), 2) == date(2027, 8, 31)


def test_lich_thu_viec_gioi_han_thang():
    # 60 ngày từ 05/01/2027 kết thúc 05/03 > hạn 2 tháng 04/03 → lỗi, gợi ý tối đa 59 ngày
    kq = ltv.tinh(date(2027, 1, 5), 60, 60, tran_vi_tri=60, toi_da_thang=2, tuan={0, 1, 2, 3, 4, 5})
    assert any("2 tháng" in x and "59 ngày" in x for x in kq["loi"]) and kq["han_cong_ty"] == "2027-03-04"
    kq2 = ltv.tinh(date(2027, 1, 5), 59, 60, tran_vi_tri=60, toi_da_thang=2, tuan={0, 1, 2, 3, 4, 5})
    assert kq2["loi"] == [] and kq2["ket_thuc"] == "2027-03-04"
    # bắt đầu 01/07: 2 tháng dài hơn 60 ngày, nên 60 ngày vẫn đạt
    assert ltv.tinh(date(2027, 7, 1), 60, 60, tran_vi_tri=60, toi_da_thang=2)["loi"] == []


def test_lich_thu_viec_thu_bay_la_ngay_lam():
    t2_t7 = {0, 1, 2, 3, 4, 5}
    # bắt đầu thứ Bảy 02/01/2027: ngày 7 = 08/01 (thứ Sáu), không phải lùi
    kq = ltv.tinh(date(2027, 1, 2), 30, 30, tuan=t2_t7)
    moc7 = next(m for m in kq["moc"] if m["moc"].startswith("Ngày 7"))
    assert moc7["ngay"] == "2027-01-08" and "goi_y" not in moc7
    # mốc rơi vào thứ Bảy: với tuần T2–T7 không cần lùi
    kq2 = ltv.tinh(date(2027, 1, 3), 30, 30, tuan=t2_t7)  # ngày 7 = 09/01/2027 thứ Bảy
    m = next(x for x in kq2["moc"] if x["moc"].startswith("Ngày 7"))
    assert m["thu"] == "Thứ Bảy" and "goi_y" not in m
    # mốc rơi vào Chủ nhật: lùi về thứ Bảy
    kq3 = ltv.tinh(date(2027, 1, 4), 30, 30, tuan=t2_t7)  # ngày 7 = 10/01/2027 Chủ nhật
    m3 = next(x for x in kq3["moc"] if x["moc"].startswith("Ngày 7"))
    assert "2027-01-09" in m3["goi_y"]
    # 6 ngày làm việc với tuần T2–T7, bắt đầu thứ Ba 05/01/2027: kết thúc thứ Hai 11/01/2027
    assert ltv.tinh(date(2027, 1, 5), 6, 6, "ngày làm việc", t2_t7, {date(2027, 1, 1)})["ket_thuc"] == "2027-01-11"


def test_thu_moi_gioi_han_thang():
    t = {"vi_tri": "Kế toán", "phap_nhan": "MAY", "noi_lam": "HN", "quan_ly_truc_tiep": "x", "ngay_bat_dau": "05/01/2027",
         "so_ngay_thu_viec": 60, "luong_cong_viec": 12000000, "luong_thu_viec": 10200000, "thoi_gio_lam_viec": "x",
         "loai_hd_du_kien": "x", "han_tra_loi": "x", "ty_le_luong_thu_viec_toi_thieu": 85, "tran_thu_viec_ngay": 60,
         "don_vi_tran": "ngày", "bang_chung_duyet_luong": "x", "thu_viec_toi_da_vi_tri": 60, "thu_viec_toi_da_thang": 2}
    kq = ktm.kiem(t)
    assert not kq["dat"] and any("tối đa 59 ngày" in x for x in kq["loi"])
    assert ktm.kiem(dict(t, so_ngay_thu_viec=59))["dat"]
    assert ktm.kiem(dict(t, ngay_bat_dau="2027-07-01"))["dat"]


# ---------- bổ sung 18/12/2026: ý tham khảo GitHub ----------
def test_tu_cam_tuoi_ngam():
    assert any(x["nhom"] == "tuổi" for x in quet("Môi trường trẻ, ưu tiên Gen Z năng động"))
    assert not quet("Hỗ trợ đào tạo nghiệp vụ kho cho người mới")


def test_tin_canh_bao_gon():
    yc = "\n".join(f"- yêu cầu số {i}" for i in range(9))
    tin = TIN_DAT + "\nYêu cầu:\n" + yc + "\n\nTốt nghiệp đại học chuyên ngành logistics."
    kq = ktt.kiem(tin)
    cb = " ".join(kq["canh_bao_gon_tin"])
    assert "9 dòng" in cb and "tương đương" in cb
    assert ktt.kiem(TIN_DAT)["canh_bao_gon_tin"] == []
