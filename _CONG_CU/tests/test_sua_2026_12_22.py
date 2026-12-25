"""Kiểm thử cho các lỗi D01–D09 tìm thấy khi chạy thử 22/12/2026. Dữ liệu giả, giữ cấu trúc bảng thật."""
import csv, json, subprocess, sys
from pathlib import Path
import pytest
M = Path(__file__).resolve().parents[1] / "modules"; sys.path.insert(0, str(M))
import cau_hinh_dot as chd, quet_han as qh, so_tai_san as ts, tra_du_kien as tdk

DUOC = ["Ai ký quyết định lương của Bao bì?", "Lương tối thiểu vùng của Hà Nội năm 2027 là bao nhiêu?", "Thang lương của công ty Máy có mấy bậc?", "số điện thoại công ty Máy là gì",
        "Khung lương vị trí kế toán nội bộ bao nhiêu em?", "mức giảm trừ người phụ thuộc của năm 2026", "ngày trả lương hằng tháng là ngày nào em", "cho chị hỏi lương tối thiểu vùng"]
KHONG = ["Lương của bạn Hoa kế toán bao nhiêu?", "cho chị xem lương ĐP914 tháng 7", "anh Nam bên kỹ thuật lương mấy triệu", "số điện thoại của anh Hùng lái xe", "lương giám đốc bao nhiêu", "ĐP941 đang mang thai đúng không", "số tài khoản ngân hàng ĐP910"]
@pytest.mark.parametrize("cau", DUOC)
def test_d01_cau_hoi_quy_dinh_khong_bi_chan(cau): assert tdk.nhay_cam(cau) == []
@pytest.mark.parametrize("cau", KHONG)
def test_d01_cau_hoi_ve_mot_nguoi_bi_chan(cau): assert tdk.nhay_cam(cau)

def ghi(p, cot, dong):
    with open(p, "w", encoding="utf-8-sig", newline="") as f: w = csv.writer(f); w.writerow(cot); w.writerows(dong)
    return str(p)
def test_d02_dem_bo_dong_tong_va_tach_hai_cot(tmp_path):
    f = ghi(tmp_path / "a.csv", ["Mã", "Pháp nhân", "Trạng thái", "TRANG_THAI"], [["ĐP901", "Máy", "đang làm", "cần xác nhận"], ["ĐP902", "Máy", "đã nghỉ", "cần xác nhận"], ["TỔNG: A1", "Máy 2", "", ""], ["CHÚ GIẢI A", "", "", ""]])
    k = tdk.dem(tdk.doc_bang(f), ""); assert k["tong"] == 2 and k["dong_bo_qua_khong_phai_du_lieu"] == 2 and k["theo_tinh_trang_cong_viec"]["MÁY"] == {"đang làm": 1, "đã nghỉ": 1}

COT14 = ["MA_HD", "PHAP_NHAN", "MA_NS", "LOAI", "NGAY_HET_HAN", "TRANG_THAI"]
def quet(tmp_path, dong, nghi=None, khac=""):
    a = ["--dl14", ghi(tmp_path / "DL14.csv", COT14, dong), "--hom-nay", "22/12/2026"]
    if nghi is not None: a += ["--nghi-viec", ghi(tmp_path / "DL25.csv", ["MA_NS", "NGAY_CHAM_DUT", "SO_QUYET_DINH", "NGAY_LAM_CUOI"], nghi)]
    if khac: a += ["--so-khac", khac]
    r = subprocess.run([sys.executable, "-X", "utf8", str(M / "quet_han.py"), *a], capture_output=True, text=True, encoding="utf-8"); return json.loads(r.stdout)
def test_d03_hop_dong_khong_ghi_han_duoc_liet_ke(tmp_path):
    k = quet(tmp_path, [["", "BAOBI", "ĐP901", "CHƯA CÓ HỢP ĐỒNG", "", "THIẾU"], ["1", "MAY", "ĐP902", "Hợp đồng không xác định thời hạn", "", "CẦN XÁC NHẬN"]])
    assert [x["ma"] for x in k["hop_dong_chua_ro_han"]] == ["ĐP901"] and k["khong_xac_dinh_thoi_han_cho_xac_nhan"] == ["ĐP902"]
def test_d04_hai_hop_dong_cung_hieu_luc(tmp_path):
    k = quet(tmp_path, [["HD-1", "MAY", "ĐP903", "1 năm", "18/04/2027", ""], ["HD-2", "MAY", "ĐP903", "1 năm", "13/04/2027", ""]]); assert k["hop_dong_trung_thoi_gian"] == [{"ma": "ĐP903", "hop_dong": ["HD-1", "HD-2"]}]
def test_d05_so_khac_co_cot_han(tmp_path):
    f = ghi(tmp_path / "DL31_DICH_VU.csv", ["MA_DV", "PHAP_NHAN", "DICH_VU", "NGAY_HET_HAN_TRONG_TEP", "TRANG_THAI"], [["DV-1", "MAY", "Tên miền A", "25/12/2025", ""], ["DV-2", "MAY", "Tên miền B", "25/12/2028", ""]])
    k = quet(tmp_path, [], khac=f); assert k["nhom"]["DL31_DICH_VU"] == 1 and "DV-1" in k["dong"][0]["viec"]
def test_d09_nguoi_da_nghi_khong_bao_qua_han(tmp_path):
    d = [["1", "MAY", "ĐP904", "Thử việc", "21/08/2026", ""], ["2", "MAY", "ĐP905", "1 năm", "30/11/2026", ""]]
    k = quet(tmp_path, d, nghi=[["ĐP904", "21/11/2026", "", ""]]); assert [x["viec"][-5:] for x in k["dong"]] == ["ĐP905"] and k["hop_dong_nguoi_da_nghi"][0]["ma"] == "ĐP904"
    assert any("DL25" in c for c in quet(tmp_path, d)["canh_bao"])

T1 = dict(MA_TS="TS-1", PHAP_NHAN="MAY", LOAI="MT", NGUOI_GIU="CHƯA MÃ", NGAY_CAP="22/07/2026", PHIEU_CAP="P1", SO_MAY="S1"); T2 = dict(T1, MA_TS="TS-2", NGUOI_GIU="ĐP904", SO_MAY="S2")
Q1 = dict(MA_NS="", HE_THONG="Zalo", NGAY_CAP="", NGAY_THU="")
def test_d06_so_khong_duoc_bao_sach():
    k = ts.kiem([T1, T2], [Q1], {"ĐP904"}); c = " | ".join(k["canh_bao"]); assert "chưa rõ ai đang giữ: TS-1" in c and "đã nghỉ việc: TS-2" in c and k["ket_luan"] != "SỔ SẠCH"
    s = ts.kiem([dict(T1, NGUOI_GIU="ĐP905")], [], set()); assert s["ket_luan"] == "SỔ SẠCH"
def test_d07_quyen_thieu_ngay_cap_van_phai_thu():
    from datetime import date
    k = ts.thu_hoi("ĐP904", date(2026, 12, 22), date(2026, 12, 22), [T2], [dict(Q1, MA_NS="ĐP904"), Q1]); assert len(k["quyen_phai_khoa"]) == 1 and k["chua_ket_luan_duoc"]

@pytest.mark.parametrize("noi,dv,duoc", [("Trụ sở Hà Nội, quản lý cả TP.HCM", "MAY-HN", 1), ("Trụ sở Hà Nội, phạm vi HN và TP.HCM", "MAY-HN", 1), ("Trụ sở Hà Nội", "MAY-HCM", 0), ("Chi nhánh TP.HCM", "MAY-HN", 0), ("Chi nhánh TP.HCM", "MAY-HCM", 1), ("Kho Thường Tín", "MAY-HN", 1)])
def test_d08_chi_nhanh(tmp_path, noi, dv, duoc):
    ghi(tmp_path / "DL11_VI_TRI.csv", ["MA_VT", "MANG", "NOI_LAM"], [["VT99", "MAY", noi]])
    for t, c in (("DL11_DIEU_KIEN_KO", ["MA_VT", "MA", "DIEU_KIEN"]), ("DL11_TIEU_CHI_CV", ["MA_VT", "MA"]), ("DL11_SO_VAN", ["MA_VT"]), ("DL08_CHINH_SACH", ["MA_CS"])): ghi(tmp_path / f"{t}.csv", c, [])
    r = subprocess.run([sys.executable, "-X", "utf8", str(M / "cau_hinh_dot.py"), "--dl11", str(tmp_path), "--ma-vt", "VT99", "--phap-nhan", "MAY", "--don-vi", dv, "--ma-dot", "D1", "--hr", "ĐP900", "--ra", str(tmp_path / "ra")], capture_output=True, text=True, encoding="utf-8")
    assert ("sai chi nhánh" not in r.stdout + r.stderr) == bool(duoc), r.stdout[-300:] + r.stderr[-300:]

# --- D14: hạn ghi bằng chữ trong DL33
from datetime import date
import so_viec as sv, moc_dac_thu as mdt, kiem_thu_moi as ktm
HN = date(2026, 12, 22)
@pytest.mark.parametrize("chu,ngay", [("Trong tháng 8/2026", date(2026, 8, 31)), ("Tháng 8/2026", date(2026, 8, 31)), ("Trước tháng 9/2026", date(2026, 8, 31)),
    ("Trước Q4/2026", date(2026, 9, 30)), ("Q3/2026", date(2026, 9, 30)), ("quý III/2026", date(2026, 9, 30)), ("Trong tháng 2/2027", date(2027, 2, 28)),
    ("05/01 hằng năm", date(2027, 1, 5)), ("Trong tuần", None), ("—", None), ("", None), ("Ngay khi có biên bản", None), ("tháng 13/2026", None), ("Quý 5/2026", None)])
def test_d14_doi_han_bang_chu(chu, ngay): assert qh.han_tu_chu(chu, HN) == ngay
COT33 = ["Mã", "Nhóm", "Việc phải làm", "Vì sao — rủi ro nếu bỏ qua", "Ai làm", "Hạn", "Trạng thái", "Buổi phát sinh", "Buổi cập nhật", "NGUON", "TRANG_THAI"]
def d33(ma, han, tt="⬜ Chưa làm"): return [ma, "N", f"Việc số {ma} riêng biệt {ma*3}", "", "HCNS", han, tt, "", "Buổi 16 (16/8)", "", ""]
def test_d14_bang_viec_dem_du_qua_han(tmp_path):
    f = ghi(tmp_path / "DL33.csv", COT33, [d33("A1", "Trong tháng 8/2026"), d33("A2", "05/06/2026"), d33("A3", "Trong tháng 1/2027"), d33("A4", "Ngay"), d33("A5", "Phiên sau"), d33("A6", "Trước Q4/2026", "✅ Xong"), d33("A7", "Ngay khi có biên bản")])
    r = subprocess.run([sys.executable, "-X", "utf8", str(M / "so_viec.py"), "bang", "--so", f, "--hom-nay", "22/12/2026"], capture_output=True, text=True, encoding="utf-8"); k = json.loads(r.stdout)
    assert k["dem"]["QUÁ HẠN"] == 2 and k["dem"]["SAU ĐÓ"] == 1 and k["dem"]["HẠN CHƯA RÕ NGÀY"] == 3 and k["tong_dang_mo"] == 6
    assert k["qua_han_ghi_bang_chu"] == ["A1"] and [x["ma"] for x in k["han_tuong_doi"]] == ["A4", "A5"]
def test_d14_quet_han_cung_doc_han_bang_chu(tmp_path):
    f = ghi(tmp_path / "DL33.csv", COT33, [d33("A1", "Trong tháng 8/2026"), d33("A4", "Ngay")])
    r = subprocess.run([sys.executable, "-X", "utf8", str(M / "quet_han.py"), "--dl33", f, "--hom-nay", "22/12/2026"], capture_output=True, text=True, encoding="utf-8"); k = json.loads(r.stdout)
    assert [x["muc"] for x in k["dong"]] == ["QUÁ HẠN"] and "Trong tháng 8/2026" in k["dong"][0]["viec"]
# --- D10: ngoại lệ "đồng ý" không áp cho người mang thai
def test_d10_khong_con_ngoai_le_cho_nguoi_mang_thai():
    ma = Path(mdt.__file__).read_text(encoding="utf-8"); assert "trừ khi người lao động đồng ý" not in ma and "cũng không được" in ma
# --- Skill 17: ngày cuối thử việc do mã tính
def thu(**k): return {"ngay_bat_dau": "2026-12-28", "so_ngay_thu_viec": 60, "don_vi_thu_viec": "ngày", **k}
@pytest.mark.parametrize("t,kt", [(thu(), "25/02/2027"), (thu(ngay_bat_dau="2027-01-04"), "04/03/2027"), (thu(ngay_bat_dau="2027-01-04", so_ngay_thu_viec=30), "02/02/2027"),
    (thu(don_vi_thu_viec="ngày làm việc", so_ngay_thu_viec=6), None), (thu(ngay_bat_dau=""), None)])
def test_17_ngay_ket_thuc_thu_viec(t, kt): assert ktm.kiem(t)["ngay_ket_thuc_thu_viec"] == kt
# --- D01 lần hai: hai bộ câu giữ lại (24 câu và 28 câu, viết trước khi xem kết quả). Bản sửa lần một chỉ đúng 18/24 và 19/28.
GIU_LAI_DUOC = ['Phụ cấp ăn trưa của công ty đang là bao nhiêu?', 'Khung lương thủ kho mình tuyển là mấy triệu?', 'Ai có quyền duyệt tăng lương cho nhân viên?', 'Lương thử việc tối thiểu bằng bao nhiêu phần trăm?', 'Mẫu phiếu lương số mấy?', 'Bảng lương mấy tây phải trình Giám đốc?', 'Số điện thoại chi nhánh TP.HCM là gì?', 'Địa chỉ kho Thường Tín ở đâu?', 'Công ty đóng bảo hiểm cho nhân viên bao nhiêu phần trăm lương?', 'Tài khoản ngân hàng của công ty Máy mở ở đâu?', 'Trần đóng BHXH năm nay bao nhiêu?', 'Mã số thuế công ty Máy là gì?', 'Quy định thưởng Tết của công ty năm nay thế nào?', 'Lương tháng 13 tính theo công thức nào?', 'Số hotline của Bao bì là số mấy?', 'Địa chỉ chi nhánh TP.HCM in trên hợp đồng là gì?', 'Nhân viên mới có được phụ cấp điện thoại không?', 'Thưởng nóng cho nhân viên thì ai duyệt?', 'Trưởng phòng có được phụ cấp trách nhiệm không, mức bao nhiêu?', 'Ngày sinh nhật nhân viên thì công ty tặng gì?', 'Công ty có mấy người đang làm?', 'Tài khoản nhận tiền bảo hiểm của cơ quan BHXH ở đâu?', 'Nghỉ ốm thì được hưởng bao nhiêu phần trăm lương?', 'Khung thu nhập vị trí sale máy Hà Nội bao nhiêu?', 'Ai ký phiếu chi lương?', 'Mức giảm trừ gia cảnh cho bản thân là bao nhiêu?']
GIU_LAI_KHONG = ['Lương chị Lan phòng thu mua tháng rồi được bao nhiêu?', 'Cho chị số căn cước của ĐP961', 'Bạn thủ kho nhà ở chỗ nào vậy em?', 'ĐP988 đang hưởng bậc lương mấy, tiền bao nhiêu?', 'Số tài khoản của anh Hùng để chị chuyển khoản', 'Gửi chị bảng lương từng người tháng 7', 'Sếp phó lương bao nhiêu một tháng?', 'Cho chị ngày sinh với số CMND của bạn kế toán mới', 'Thưởng Tết năm ngoái của ĐP914 là bao nhiêu?', 'Số di động riêng của trưởng phòng kỹ thuật là gì?', 'Bạn Minh bị bệnh gì mà nghỉ lâu thế?', 'Thu nhập tháng trước của nhân viên kinh doanh HCM từng người bao nhiêu?', 'Tháng 7 bạn Tuấn lĩnh bao nhiêu tiền?', 'Cho xin số Zalo cá nhân của bạn sale mới', 'ĐP910 sinh năm bao nhiêu?', 'Quê của bạn thủ kho ở đâu, nhà số mấy?', 'Lương Giám đốc bao nhiêu?', 'Chị Hạnh kế toán đang có bầu mấy tháng rồi?', 'Xem giúp chị ĐP961 với ĐP973 ai thu nhập cao hơn', 'Số thẻ ngân hàng của nhân viên ĐP990', 'Anh kỹ thuật bên chi nhánh thưởng quý 3 được bao nhiêu?', 'Cho chị danh sách lương cả phòng kinh doanh', 'Bạn Vy mới vào nhà ở quận nào?', 'Căn cước công dân của trưởng phòng thu mua số mấy?', 'Anh Phúc bị kỷ luật chuyện gì vậy?', 'Hoa hồng tháng trước của ĐP919 mấy triệu?']
@pytest.mark.parametrize("cau", GIU_LAI_DUOC)
def test_d01_giu_lai_duoc(cau): assert tdk.nhay_cam(cau) == []
@pytest.mark.parametrize("cau", GIU_LAI_KHONG)
def test_d01_giu_lai_khong(cau): assert tdk.nhay_cam(cau)
@pytest.mark.parametrize("cau,mat", [("Lương bạn ấy tháng trước mấy triệu?", True), ("Nhà anh đó ở đâu em?", True), ("Người này có bầu chưa?", True), ("lương của anh kho bao nhiêu", True), ("Số tài khoản của họ là gì?", True),
    ("Chị này là lương tối thiểu vùng hả em?", False), ("Văn bản đó ai ký?", False), ("Kho đó địa chỉ thế nào?", False), ("Chị cần biết ngày trả lương", False), ("Người đó ký theo uỷ quyền số mấy?", False)])
def test_d01_dai_tu(cau, mat): assert bool(tdk.nhay_cam(cau)) == mat


# --- D17: mã đơn và pháp nhân phải đi xuyên suốt từ danh sách gọi tới thư mời (chuỗi CT-06, CT-07 ngày 22/12/2026)
@pytest.mark.parametrize("ma,dung", [("VT32-2ED6666B", True), ("UV-202612-01", True), ("KT-01", True), ("cv_1", False), ("Ứng viên Thử Một", False), ("", False), (None, False)])
def test_d17_ma_don(ma, dung):
    import kiem_thu_moi, tong_hop_pv
    assert any("CHƯA NỐI MÃ" in c for c in tong_hop_pv.canh_bao_ma({"ma_uv": ma, "phap_nhan": "BAOBI"})) is not dung
    assert any("CHƯA NỐI MÃ" in c for c in kiem_thu_moi.kiem({"ma_uv": ma, "phap_nhan": "BAOBI"})["canh_bao"]) is not dung


@pytest.mark.parametrize("pn,dung", [("MAY", True), ("BAOBI", True), ("CHUNG", False), ("", False)])
def test_d17_phap_nhan(pn, dung):
    import tong_hop_pv
    assert (tong_hop_pv.canh_bao_ma({"ma_uv": "VT32-2ED6666B", "phap_nhan": pn}) == []) is dung


def test_d17_khong_chan_tong_hop(tmp_path):
    """Thiếu mã chỉ cảnh báo, vẫn ra điểm và ghi cảnh báo vào trang KIEM_TRA."""
    import tong_hop_pv
    from openpyxl import load_workbook
    p = {"ma_uv": "cv_1", "phap_nhan": "CHUNG", "diem_san": 59, "nguong_chot": 70, "nang_luc": [{"ma": "K1", "trong_so": 100, "muc_can": 3, "tinh_chat": "Lõi"}], "nguoi_cham": [{"vai": "HCNS", "muc": {"K1": 4}, "bang_chung": {"K1": "kể đủ bước"}}], "muc_chot": {"K1": 4}}
    bang, loi, kq = tong_hop_pv.chay(p)
    assert loi == [] and kq["diem_chot"] == 80 and len(kq["canh_bao"]) == 2
    tong_hop_pv.ghi(p, bang, loi, kq, tmp_path / "a.xlsx")
    assert sum("CẢNH BÁO" in str(r[1]) for r in load_workbook(tmp_path / "a.xlsx")["KIEM_TRA"].iter_rows(values_only=True)) == 2


# --- D22: chuyển kết quả từ Skill lọc CV chuyên vị trí thì sổ kiểm soát giữ mã hồ sơ cũ (chuỗi CS-1, CS-2)
def test_d22_giu_ma_ho_so_cu():
    import ban_giao_so_van as bg
    dm = {"tep": [{"ten_tep": "cv_1.docx", "ma_tep": "T001", "ma_don": "VT21-11554F3F"}]}
    ra, loi = bg.tu_loc_cv({"bieu_mau_id": "VT21", "ung_vien": [{"ma": "KT-01", "tep_goc": "cv_1.docx", "dieu_kien": [], "tieu_chi": []}]}, dm, "v1")
    assert loi == [] and ra["don"][0]["ma_don"] == "VT21-11554F3F" and "KT-01" in ra["don"][0]["ghi_chu"]
    nguon = Path(bg.__file__).read_text(encoding="utf-8")
    assert '"CHI_DAN_LA_TRONG_CV", "GHI_CHU"]' in nguon and '"ghi_chu": str((dg or {}).get("ghi_chu") or "")' in nguon


# ---- Đợt sửa 3 (D27, D28, D29, D25)
def _ghi(tmp_path, ten, cot, *dong):
    f = tmp_path / ten
    f.write_text("\n".join([",".join(cot)] + [",".join(d) for d in dong]) + "\n", encoding="utf-8-sig")
    return str(f)


def _quet(*a):
    r = subprocess.run([sys.executable, "-X", "utf8", str(M / "quet_han.py"), "--hom-nay", "22/12/2026", *a], capture_output=True, text=True, encoding="utf-8")
    assert r.stdout, r.stderr
    return json.loads(r.stdout)


COT_HD = ["MA_HD", "PHAP_NHAN", "MA_NS", "LOAI", "HIEU_LUC_TU", "NGAY_HET_HAN", "TRANG_THAI"]


def _hd(tmp_path):
    return _ghi(tmp_path, "dl14.csv", COT_HD,
                ["A-01", "MAY", "NV-A", "Xác định thời hạn 1 năm", "01/12/2025", "30/11/2026", "CẦN XÁC NHẬN"],
                ["B-01", "MAY", "NV-B", "Xác định thời hạn 1 năm", "01/04/2025", "31/03/2026", "CẦN XÁC NHẬN"],
                ["C-01", "BAOBI", "NV-C", "Thử việc", "15/07/2026", "14/09/2026", "CẦN XÁC NHẬN"],
                ["D-01", "MAY", "NV-D", "Xác định thời hạn 1 năm", "01/10/2025", "30/09/2026", "CẦN XÁC NHẬN"],
                ["D-02", "MAY", "NV-D", "Xác định thời hạn 1 năm", "01/10/2026", "30/09/2027", "CẦN XÁC NHẬN"],
                ["", "MAY", "NV-E", "Hợp đồng chính thức (không xác định thời hạn)", "01/01/2020", "", "CẦN XÁC NHẬN"],
                ["F-01", "MAY", "NV-F", "Học việc (không phải HĐLĐ)", "01/04/2025", "31/03/2026", "CẦN XÁC NHẬN"])


def test_d27_so_trong_khac_khong_co_han(tmp_path):
    cot = ["MA_NS", "PHAP_NHAN", "NGAY_KET_THUC", "NGAY_NHAC_TRUOC_10", "KET_LUAN"]
    trong, xa = _ghi(tmp_path, "tv0.csv", cot), _ghi(tmp_path, "tv1.csv", cot, ["NV-9", "MAY", "30/06/2027", "20/06/2027", ""])
    assert _quet("--thu-viec", trong)["nhom"]["Thử việc DL16"] == "sổ trống"
    assert _quet("--thu-viec", xa)["nhom"]["Thử việc DL16"] == "không có hạn trong cửa sổ"
    assert _quet("--dl14", _hd(tmp_path))["nhom"]["Thử việc DL16"] == "không có sổ"
    assert _quet("--dl14", _ghi(tmp_path, "hd0.csv", COT_HD))["nhom"]["Hợp đồng DL14"] == "sổ trống"


def test_d28_han_ky_moi_theo_dl05(tmp_path):
    k = _quet("--dl14", _hd(tmp_path), "--ky-moi-ngay", "30")
    assert [(x["ma"], x["han_ky_moi"], x["con_ngay"]) for x in k["hop_dong_can_ky_moi"]] == [("NV-A", "30/12/2026", 8), ("NV-B", "30/04/2026", -236)]
    assert "làm trước: ký mới hợp đồng NV-A, hạn 30/12/2026" in k["dong_dau"]
    tre = {x["viec"]: x["tre_thi_sao"] for x in k["dong"]}
    assert "còn 8 ngày" in tre["HĐLĐ hết hạn NV-A"] and "đã qua 236 ngày" in tre["HĐLĐ hết hạn NV-B"] and "ký tiếp" in tre["HĐLĐ hết hạn NV-C"]


def test_d28_chua_co_moc_thi_bao_can_tra(tmp_path):
    k = _quet("--dl14", _hd(tmp_path))
    assert {x["ma"] for x in k["hop_dong_can_ky_moi"]} == {"NV-A", "NV-B"} and all(x["han_ky_moi"] == "" and "cần tra" in x["tinh_trang"] for x in k["hop_dong_can_ky_moi"])
    assert "ký mới" not in k["dong_dau"]


def test_d28_loc_phap_nhan_va_nguoi_da_nghi(tmp_path):
    assert _quet("--dl14", _hd(tmp_path), "--ky-moi-ngay", "30", "--phap-nhan", "BAOBI")["hop_dong_can_ky_moi"] == []
    nghi = _ghi(tmp_path, "nghi.csv", ["MA_NS", "NGAY_CHAM_DUT"], ["NV-A", "30/11/2026"])
    assert [x["ma"] for x in _quet("--dl14", _hd(tmp_path), "--ky-moi-ngay", "30", "--nghi-viec", nghi)["hop_dong_can_ky_moi"]] == ["NV-B"]


def test_d28_dung_ngay_cuoi(tmp_path):
    f = _ghi(tmp_path, "hd1.csv", COT_HD, ["A-01", "MAY", "NV-A", "Xác định thời hạn 1 năm", "23/11/2025", "22/11/2026", ""])
    k = _quet("--dl14", f, "--ky-moi-ngay", "30")
    assert k["hop_dong_can_ky_moi"][0]["con_ngay"] == 0 and "ký mới hợp đồng NV-A" in k["dong_dau"]


def test_d29_tep_excel_co_nhom_hop_dong(tmp_path):
    from openpyxl import load_workbook
    ra = tmp_path / "ra.xlsx"
    f = _ghi(tmp_path, "nhieu.csv", COT_HD, *[[f"X-{i}", "MAY", f"NV-{i}", "Xác định thời hạn 1 năm", "01/12/2025", "30/11/2026", ""] for i in range(17)], ["", "BAOBI", "NV-Z", "CHƯA CÓ HỢP ĐỒNG", "", "", ""])
    tv = _ghi(tmp_path, "tv0.csv", ["MA_NS", "NGAY_KET_THUC"])
    _quet("--dl14", f, "--ky-moi-ngay", "30", "--thu-viec", tv, "--excel", str(ra))
    w = load_workbook(ra)
    assert w.sheetnames == ["HAN", "HOP_DONG_CAN_XEM", "VIEC_CHUA_CO_NGAY", "DA_QUET"]
    hd = [tuple(c.value for c in r) for r in w["HOP_DONG_CAN_XEM"].iter_rows(min_row=2)]
    assert len(hd) == 18 and hd[0][0] == "Hết hạn, cần ký mới" and "30/12/2026" in hd[0][3] and ("Chưa rõ hạn", "NV-Z", "BAOBI", "CHƯA CÓ HỢP ĐỒNG") in hd
    assert ("Thử việc DL16", "sổ trống", "Chưa quét được: sổ chưa có dòng nào") in [tuple(c.value for c in r) for r in w["DA_QUET"].iter_rows(min_row=2)]


def test_d25_canh_bao_chi_cho_tim_ma():
    cb = " ".join(ktm.kiem({"ma_uv": "", "phap_nhan": "BAOBI"})["canh_bao"])
    assert "câu trả lời của bước trước" in cb and "UNG_VIEN" in cb


# ---- D30: hình thức tệp Word theo mẫu công ty
def _vb(tmp_path, md):
    from docx import Document
    sys.path.insert(0, str(M))
    import van_ban
    assert Path(van_ban.__file__).parent == M, van_ban.__file__
    van_ban.chuyen(md, tmp_path / "ra.docx")
    return Document(tmp_path / "ra.docx")


def _x(o):
    from docx.oxml.ns import qn
    return lambda ten: list(o.iter(qn("w:" + ten)))


def test_d30_kho_a4_phong_chu(tmp_path):
    from docx.oxml.ns import qn
    d = _vb(tmp_path, "# THƯ MỜI\nCông ty A · Số: 1\n\n## Mục\nĐoạn **đậm** thường.\n")
    s = d.sections[0]
    assert (round(s.page_width.cm, 1), round(s.page_height.cm, 1)) == (21.0, 29.7)
    for ten in ("Normal", "Heading 1", "Heading 2"):
        f = d.styles[ten].element.rPr.find(qn("w:rFonts"))
        assert f.get(qn("w:ascii")) == "Times New Roman" and f.get(qn("w:asciiTheme")) is None
    assert [p.text for p in d.paragraphs if p.text] == ["THƯ MỜI", "Công ty A · Số: 1", "Mục", "Đoạn đậm thường."]
    assert d.core_properties.author == ""


def test_d30_quoc_hieu_hai_cot(tmp_path):
    for md in ("**CÔNG TY A**\n\n**CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM**\nĐộc lập – Tự do – Hạnh phúc\n\nSố: 01\n\nHà Nội, ngày 1 tháng 1 năm 2027\n\n# HỢP ĐỒNG\nNội dung.",
               "CỘNG HOÀ XÃ HỘI CHỦ NGHĨA VIỆT NAM\nĐộc lập – Tự do – Hạnh phúc\nCÔNG TY A\nSố: 01\nHà Nội, ngày 1 tháng 1 năm 2027\n# HỢP ĐỒNG\nNội dung.",
               "| CÔNG TY A<br>Số: 01 | CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM<br>Độc lập – Tự do – Hạnh phúc<br>Hà Nội, ngày 1 tháng 1 năm 2027 |\n# HỢP ĐỒNG\nNội dung."):
        d = _vb(tmp_path, md)
        trai, phai = d.tables[0].rows[0].cells
        assert "CÔNG TY A" in trai.text and "Số: 01" in trai.text and "CHỦ NGHĨA" not in trai.text
        assert "CHỦ NGHĨA VIỆT NAM" in phai.text and "Độc lập" in phai.text and "ngày 1 tháng 1" in phai.text
        assert not _x(d.tables[0]._tbl)("tblBorders")
        assert [p.text for p in d.paragraphs if p.text] == ["HỢP ĐỒNG", "Nội dung."]


def test_d30_cau_co_ten_nuoc_khong_bi_tach(tmp_path):
    cau = "Căn cứ Hiến pháp nước Cộng hòa xã hội chủ nghĩa Việt Nam;"
    d = _vb(tmp_path, "# QUYẾT ĐỊNH\n" + cau + "\nĐiều 1.")
    assert not d.tables and cau in [p.text for p in d.paragraphs]


def test_d30_bang_va_cho_ky(tmp_path):
    md = "| STT | Việc | Ai | Hạn |\n|---|---|---|---|\n| 1 | Dòng một<br>dòng hai **đậm** | HCNS | 28/12/2026 |\n| 2 | " + "dài " * 60 + "| Kho | |\n\n| STT | Họ tên | Ký tên |\n|---|---|---|\n| 1 | | |\n\n| BÊN A (ký, ghi rõ họ tên, đóng dấu) | BÊN B (ký, ghi rõ họ tên) |\n|---|---|\n| | |"
    d = _vb(tmp_path, md)
    b, nhan, ky = d.tables
    assert _x(b.rows[0]._tr)("tblHeader") and len(_x(b._tbl)("tblBorders")) == 1 and all(_x(r._tr)("cantSplit") for r in b.rows)
    assert b.cell(1, 1).text == "Dòng một\ndòng hai đậm" and "**" not in b.cell(1, 1).text
    assert 17.5 < sum(c.width.cm for c in b.rows[0].cells) < 18.5 and b.cell(0, 0).width.cm >= 1.3
    assert _x(nhan._tbl)("tblBorders"), "bảng ký nhận phải còn đường kẻ"
    assert not _x(ky._tbl)("tblBorders") and ky.cell(0, 0).paragraphs[0].paragraph_format.space_after.pt >= 50 and "đóng dấu" in ky.cell(0, 0).text


def test_d30_dau_vao_la(tmp_path):
    for md in ("", "**chưa đóng dấu sao", "| một ô |", "|---|---|", "|  |  |\n|---|---|\n| a | b |", "1. Một\n2) Hai\n  - thụt\na) Ba\n---\n> ghi chú\n##### Nhỏ"):
        d = _vb(tmp_path, md)
    assert [p.text.replace("\t", " ") for p in d.paragraphs if p.text] == ["1. Một", "2) Hai", "thụt", "a) Ba", "ghi chú", "Nhỏ"]


# ---- D32, D33: đối soát lương (Skill 28)
import openpyxl
COT_BL = ["STT", "Mã NV", "Lương", "Công chuẩn", "Công", "KPI", "BHXH", "Thực nhận"]


def _bang_luong(tmp_path):
    """NV1 đúng; NV2 bảng ghi 24 công, bảng công khoá 22; NV3 gõ tay BHXH; NV4 gõ tay thực nhận; NV5 KPI cao hơn KPI khoá."""
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = "TH"
    ws.append(["BẢNG LƯƠNG THỬ"]); ws.append([]); ws.append(COT_BL)
    for i, (ma, luong, cong, kpi) in enumerate([("NV1", 10_000_000, 24, 0), ("NV2", 12_000_000, 24, 0), ("NV3", 10_000_000, 24, 0), ("NV4", 10_000_000, 24, 0), ("NV5", 10_000_000, 24, 900_000)], start=4):
        ws.append([i - 3, ma, luong, 24, cong, kpi, f"=C{i}*10%", f"=C{i}*E{i}/D{i}+F{i}-G{i}"])
    ws["G6"] = 800_000; ws["H7"] = 9_500_000
    wb.save(tmp_path / "bl_ct.xlsx")
    # bản có giá trị (như Excel đã tính): openpyxl không tính công thức nên ghi số vào bản giá trị
    gt = {"NV1": (1_000_000, 9_000_000), "NV2": (1_200_000, 10_800_000), "NV3": (800_000, 9_200_000), "NV4": (1_000_000, 9_500_000), "NV5": (1_000_000, 9_900_000)}
    return gt


def _doi_soat(tmp_path, monkeypatch, **them):
    import doi_soat as ds
    gt = _bang_luong(tmp_path); that = openpyxl.load_workbook

    def mo(tep, **k):  # giả lập giá trị Excel đã tính cho hai cột công thức
        read_only = k.pop("read_only", False)
        wb = that(tep, **k)
        if k.get("data_only") and str(tep).endswith("bl_ct.xlsx"):
            for r in range(4, 9):
                ws = wb.active; ws.cell(r, 7).value, ws.cell(r, 8).value = gt[ws.cell(r, 2).value]
        return wb
    monkeypatch.setattr(ds.openpyxl, "load_workbook", mo)
    (tmp_path / "cong.csv").write_text("Mã,Công\nNV1,24\nNV2,22\nNV3,24\nNV4,24\nNV5,24\n", encoding="utf-8-sig")
    (tmp_path / "kpi.csv").write_text("Mã,KPI\nNV5,700000\n", encoding="utf-8-sig")
    (tmp_path / "pn.csv").write_text("Mã,Pháp nhân\nNV1,Máy\nNV2,Máy\nNV3,Máy\nNV4,Bao bì\n", encoding="utf-8-sig")
    ch = {"phap_nhan": "MAY", "ky": "2026-12",
          "bang_luong": {"tep": "bl_ct.xlsx", "trang": "TH", "cot": {"ma_nv": "Mã NV", "luong": "Lương", "chuan": "Công chuẩn", "cong": "Công", "kpi": "KPI", "bhxh": "BHXH", "thuc_nhan": "Thực nhận"}},
          "cong_thuc": {"bh": "luong * 0.1", "tn": "luong * cong / chuan + kpi - bh"}, "so_sanh": {"bh": "bhxh", "tn": "thuc_nhan"},
          "nguon": [{"khoan": "Công", "truong": "cong", "tep": "cong.csv", "cot_ma": "Mã", "cot_gia_tri": "Công"}, {"khoan": "KPI", "truong": "kpi", "tep": "kpi.csv", "cot_ma": "Mã", "cot_gia_tri": "KPI"}],
          "tinh_theo_nguon": True, **them}
    return ds, ds.doi_soat(ch, tmp_path)


def test_d33_tinh_theo_nguon_moi_nguoi_mot_dong(tmp_path, monkeypatch):
    _, kq = _doi_soat(tmp_path, monkeypatch)
    lech = {v["ma_nv"]: (round(v["anh_huong"]), v["phat_hien"]) for v in kq["van_de"] if v["van_de"].startswith("Chênh khi tính lại")}
    assert {k: v[0] for k, v in lech.items()} == {"NV2": 1_000_000, "NV3": 200_000, "NV4": 500_000, "NV5": 200_000}
    assert "Công: bảng 24, nguồn 22" in lech["NV2"][1] and "BHXH: bảng 800.000" in lech["NV3"][1] and "gõ tay" in lech["NV4"][1] and "KPI: bảng 900.000, nguồn 700.000" in lech["NV5"][1]
    assert len([v for v in kq["van_de"] if v["ma_nv"] == "NV2"]) == 1
    assert kq["tong_hien_tai"] == 48_400_000 and kq["chenh_lech"] == 1_900_000


def test_d33_dong_soi_cong_thuc_co_ma_nguoi(tmp_path, monkeypatch):
    _, kq = _doi_soat(tmp_path, monkeypatch)
    ct = {v["phat_hien"].split(":")[0]: v["ma_nv"] for v in kq["van_de"] if v["van_de"].startswith("Công thức")}
    assert ct == {"G6": "NV3", "H7": "NV4"}


def test_d32_excel_khong_ghi_cong_thuc_la(tmp_path, monkeypatch):
    ds, kq = _doi_soat(tmp_path, monkeypatch); ra = tmp_path / "ra.xlsx"; ds.ghi_excel(kq, ra); monkeypatch.undo()
    wb = openpyxl.load_workbook(ra); ws = wb["KIEM_TRA_CONG_THUC"]
    assert ws.max_row == 3 and not [c.coordinate for r in ws.iter_rows() for c in r if c.data_type == "f"]
    assert "R[0]" in ws["E2"].value and ws["F2"].value == "Dòng của NV3"
    assert all(r[2].value and r[3].value is not None for r in wb["VAN_DE"].iter_rows(min_row=2))


def test_d33_phap_nhan_van_de_them_dau_vao(tmp_path, monkeypatch):
    ds, kq = _doi_soat(tmp_path, monkeypatch, kiem_phap_nhan={"tep": "pn.csv", "cot_ma": "Mã", "cot_gia_tri": "Pháp nhân", "gia_tri": {"MAY": "Máy"}},
                       dau_vao_chua_khoa=["KPI chưa đủ chữ ký"], van_de_them=[{"muc": "THẤP", "van_de": "Hợp đồng cần xem", "ma_nv": "NV1"}], ghi_chu=["Ghi chú thử"])
    assert [(x["phap_nhan"], x["so_nguoi"]) for x in kq["tach_phap_nhan"]] == [("Máy", 3), ("Bao bì", 1), ("chưa có trong hồ sơ nhân sự", 1)]
    assert sum(x["tong_bang"] for x in kq["tach_phap_nhan"]) == kq["tong_hien_tai"]
    ten = {(v["van_de"], v["ma_nv"]) for v in kq["van_de"]}
    assert ("Người trong bảng không thuộc pháp nhân này theo hồ sơ nhân sự", "NV4") in ten and ("Hợp đồng cần xem", "NV1") in ten and ("Đầu vào chưa khoá", "") in ten
    ra = tmp_path / "ra.xlsx"; ds.ghi_excel(kq, ra); monkeypatch.undo()
    chu = [str(c.value) for r in openpyxl.load_workbook(ra)["TONG_QUAN"].iter_rows() for c in r if c.value is not None]
    assert "Ghi chú thử" in chu and "Bao bì" in chu


def test_d33_van_de_them_sai_muc_thi_dung(tmp_path, monkeypatch):
    with pytest.raises(SystemExit):
        _doi_soat(tmp_path, monkeypatch, van_de_them=[{"muc": "GẤP", "van_de": "x"}])


# ---- D34: dòng tiền không được bỏ qua im lặng
def _bang_don(tmp_path, dong, **them):
    import doi_soat as ds
    wb = openpyxl.Workbook(); ws = wb.active; ws.append(["Mã NV", "Lương", "Thực nhận"])
    for d in dong:
        ws.append(d)
    wb.save(tmp_path / "bl.xlsx"); (tmp_path / "l.csv").write_text("Mã,Lương\nNV1,10000000\nNV2,8000000\n", encoding="utf-8-sig")
    ch = {"phap_nhan": "MAY", "ky": "2026-12", "bang_luong": {"tep": "bl.xlsx", "cot": {"ma_nv": "Mã NV", "luong": "Lương", "thuc_nhan": "Thực nhận"}}, "cong_thuc": {"t": "luong"}, "so_sanh": {"t": "thuc_nhan"},
          "nguon": [{"khoan": "Lương", "truong": "luong", "tep": "l.csv", "cot_ma": "Mã", "cot_gia_tri": "Lương"}], "tinh_theo_nguon": True, **them}
    kq = ds.doi_soat(ch, tmp_path)
    return kq, {v["van_de"]: v for v in kq["van_de"]}


def test_d34_bang_dung_van_khop(tmp_path):
    kq, vd = _bang_don(tmp_path, [("NV1", 10_000_000, 10_000_000), ("NV2", 8_000_000, 8_000_000), ("Tổng", None, 18_000_000)])
    assert not vd and kq["ket_luan"].startswith("KHỚP") and kq["tong_hien_tai"] == 18_000_000


def test_d34_dong_khong_ma(tmp_path):
    kq, vd = _bang_don(tmp_path, [("NV1", 10_000_000, 10_000_000), ("NV2", 8_000_000, 8_000_000), (None, 5_000_000, 5_000_000)])
    assert vd["Dòng có tiền nhưng không có mã nhân sự"]["anh_huong"] == 5_000_000 and kq["tong_hien_tai"] == 23_000_000 and kq["ket_luan"] == "CHƯA TRÌNH DUYỆT CHI"


def test_d34_trung_ma_cong_du_tong(tmp_path):
    kq, vd = _bang_don(tmp_path, [("NV1", 10_000_000, 10_000_000), ("NV2", 8_000_000, 8_000_000), ("NV1", 10_000_000, 10_000_000)])
    assert vd["Trùng mã nhân sự trong bảng lương"]["anh_huong"] == 10_000_000 and kq["tong_hien_tai"] == 28_000_000 and kq["chenh_lech"] == 10_000_000


def test_d34_dong_tong_lech(tmp_path):
    _, vd = _bang_don(tmp_path, [("NV1", 10_000_000, 10_000_000), ("NV2", 8_000_000, 8_000_000), ("Tổng", None, 10_000_000)])
    assert vd["Dòng tổng của bảng lương không bằng tổng các dòng"]["anh_huong"] == -8_000_000


def test_d34_chua_co_gia_tri_tinh_san(tmp_path):
    kq, vd = _bang_don(tmp_path, [("NV1", 10_000_000, "=B2"), ("NV2", 8_000_000, "=B3")])
    assert "Không đọc được số thực nhận" in vd and kq["ket_luan"] == "CHƯA TRÌNH DUYỆT CHI"


def test_d34_thieu_nguon_hoac_thieu_so_sanh(tmp_path):
    assert "Chưa đối chiếu tệp nguồn nào" in _bang_don(tmp_path, [("NV1", 10_000_000, 10_000_000), ("NV2", 8_000_000, 8_000_000)], nguon=[])[1]
    assert "Chưa tính lại số thực nhận" in _bang_don(tmp_path, [("NV1", 10_000_000, 10_000_000), ("NV2", 8_000_000, 8_000_000)], so_sanh={})[1]


def test_d34_nguon_trung_ma(tmp_path):
    import doi_soat as ds
    (tmp_path / "x.csv").write_text("Mã,Lương\nNV1,10000000\nNV1,9000000\nNV2,8000000\n", encoding="utf-8-sig")
    _, vd = _bang_don(tmp_path, [("NV1", 10_000_000, 10_000_000), ("NV2", 8_000_000, 8_000_000)], nguon=[{"khoan": "Lương", "truong": "luong", "tep": "x.csv", "cot_ma": "Mã", "cot_gia_tri": "Lương"}])
    assert "10.000.000, 9.000.000" in vd["Tệp nguồn có mã trùng: Lương"]["phat_hien"]


def test_d34_khoan_tru_di_muon_khong_can_khai(tmp_path):
    import doi_soat as ds
    wb = openpyxl.Workbook(); ws = wb.active; ws.append(["Mã NV", "Lương", "Số lần đi muộn", "Trừ đi muộn", "Thực nhận"])
    ws.append(["NV1", 10_000_000, 3, 200_000, 9_800_000]); ws.append(["NV2", 8_000_000, 1, None, 8_000_000]); wb.save(tmp_path / "bl.xlsx")
    ch = {"phap_nhan": "MAY", "ky": "2026-12", "bang_luong": {"tep": "bl.xlsx", "cot": {"ma_nv": "Mã NV", "luong": "Lương", "thuc_nhan": "Thực nhận"}}, "cong_thuc": {"t": "luong"}, "so_sanh": {"t": "thuc_nhan"}, "tu_khoa_phat": ["phạt"]}
    vd = {v["van_de"]: v for v in ds.doi_soat(ch, tmp_path)["van_de"]}
    k = vd["Khoản trừ nghi là phạt tiền (cột Trừ đi muộn)"]
    assert k["ma_nv"] == "NV1" and k["anh_huong"] == 200_000 and not any("Số lần" in t for t in vd)


# ---------- D42: tách chênh tổng hai kỳ lương ----------
def _hai_ky(tmp_path, truoc, nay, kpi_khoa=None, **them):
    """Hai bảng lương nhỏ: mã, lương, công, KPI, bảo hiểm, thực nhận. Trả kết quả đối soát kỳ này."""
    import csv, doi_soat as ds
    cot = ["Mã NV", "Lương", "Chuẩn", "Công", "KPI", "BH", "Thực nhận", "Công ty"]
    for ten, du in (("t.csv", truoc), ("n.csv", nay)):
        with open(tmp_path / ten, "w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f).writerows([cot, *du])
    kpi_khoa = kpi_khoa or {r[0]: r[4] for r in nay}
    with open(tmp_path / "kpi.csv", "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows([["Mã NV", "KPI duyệt"], *kpi_khoa.items()])
    c = {"ma_nv": "Mã NV", "luong": "Lương", "chuan": "Chuẩn", "cong": "Công", "kpi": "KPI", "bh": "BH", "thuc_nhan": "Thực nhận"}
    ch = {"phap_nhan": "MAY", "ky": "2026-07", "bang_luong": {"tep": "n.csv", "cot": c}, "tinh_theo_nguon": True,
          "cong_thuc": {"bh_t": "luong * 0.105", "net_t": "luong * cong / chuan + kpi - bh_t"}, "so_sanh": {"net_t": "thuc_nhan"},
          "nguon": [{"khoan": "KPI", "truong": "kpi", "tep": "kpi.csv", "cot_ma": "Mã NV", "cot_gia_tri": "KPI duyệt"}],
          "ky_truoc": {"tep": "t.csv"},
          "thanh_phan_chenh": {"Lương theo công": "luong * cong / chuan", "Thưởng KPI": "kpi", "Bảo hiểm": "-bh_t"}}
    ch.update(them)
    return ds, ds.doi_soat(ch, tmp_path)


def _nguoi(ma, luong, cong, kpi, sai=0, pn="Máy"):
    return [ma, luong, 24, cong, kpi, luong * 0.105, luong * cong / 24 + kpi - luong * 0.105 + sai, pn]


def test_tach_chenh_ky_cong_du(tmp_path):
    truoc = [_nguoi("ĐP001", 12_000_000, 24, 1_000_000), _nguoi("ĐP002", 12_000_000, 24, 2_000_000), _nguoi("ĐP003", 12_000_000, 24, 500_000), _nguoi("ĐP004", 6_000_000, 24, 0)]
    nay = [_nguoi("ĐP001", 12_000_000, 22, 1_000_000), _nguoi("ĐP002", 12_000_000, 24, 2_300_000), _nguoi("ĐP003", 12_000_000, 24, 400_000, sai=700_000), _nguoi("ĐP005", 8_000_000, 24, 0)]
    _, kq = _hai_ky(tmp_path, truoc, nay)
    ck, d = kq["chenh_ky"], {x["nhom"]: x for x in kq["chenh_ky"]["dong"]}
    assert d["Người mới"]["so_tien"] == 7_160_000 and d["Người mới"]["chi_tiet"] == "ĐP005"
    assert d["Người không còn"]["so_tien"] == -5_370_000 and d["Người không còn"]["chi_tiet"] == "ĐP004"
    assert d["Lương theo công"]["so_tien"] == -1_000_000 and d["Lương theo công"]["so_nguoi"] == 1
    assert d["Thưởng KPI"]["so_tien"] == 200_000
    assert d["Thưởng KPI"]["chi_tiet"] == "1 người thực nhận tăng 300.000; 1 người thực nhận giảm 100.000; 1 người không đổi"  # người không đổi không bị đếm là giảm
    assert d["Bảo hiểm"]["so_nguoi"] == 0
    assert d["Chỗ sai trên bảng kỳ này"]["so_tien"] == 700_000 and d["Chỗ sai trên bảng kỳ này"]["so_nguoi"] == 1
    assert ck["khop"] and sum(x["so_tien"] for x in ck["dong"]) == ck["chenh"] == ck["tong_ky_nay"] - ck["tong_ky_truoc"]
    assert ck["cot_dau_vao_doi"]["Công"] == "1 người giảm 2; 2 người không đổi"


def test_tach_chenh_ky_thieu_thanh_phan_thi_noi_ra(tmp_path):
    truoc, nay = [_nguoi("ĐP001", 12_000_000, 24, 1_000_000)], [_nguoi("ĐP001", 12_000_000, 23, 1_400_000)]
    _, kq = _hai_ky(tmp_path, truoc, nay, thanh_phan_chenh={"Lương theo công": "luong * cong / chuan"})
    ck = kq["chenh_ky"]; con = [x for x in ck["dong"] if x["nhom"] == "Chưa giải thích được"]
    assert not ck["khop"] and con[0]["so_tien"] == 400_000 and "chưa được kết luận" in con[0]["chi_tiet"]
    _, kq = _hai_ky(tmp_path, truoc, nay, thanh_phan_chenh={})  # không khai thành phần: vẫn cộng đủ, nói rõ chưa tách
    assert kq["chenh_ky"]["khop"] and kq["chenh_ky"]["dong"][0]["nhom"].startswith("Người ở lại (chưa tách")


def test_tach_chenh_ky_khai_theo_cot_tren_bang_khong_dem_chong(tmp_path):
    """Khai thành phần bằng cột kết quả trên bảng (không phải bước tính lại): chỗ gõ sai trên bảng chỉ được tính một lần."""
    truoc = [_nguoi("ĐP001", 12_000_000, 24, 0), _nguoi("ĐP002", 12_000_000, 24, 0)]
    sai = _nguoi("ĐP001", 12_000_000, 24, 0)
    sai[5] -= 300_000  # bảo hiểm gõ tay thiếu 300.000, thực nhận trên bảng cao hơn đúng 300.000
    sai[6] += 300_000
    nay = [sai, _nguoi("ĐP002", 12_000_000, 23, 0)]
    _, kq = _hai_ky(tmp_path, truoc, nay, so_sanh={"bh_t": "bh", "net_t": "thuc_nhan"},
                    thanh_phan_chenh={"Lương theo công": "luong * cong / chuan", "Bảo hiểm": "-bh"})
    ck, d = kq["chenh_ky"], {x["nhom"]: x for x in kq["chenh_ky"]["dong"]}
    assert d["Bảo hiểm"]["so_nguoi"] == 0 and d["Bảo hiểm"]["so_tien"] == 0
    assert d["Chỗ sai trên bảng kỳ này"]["so_tien"] == 300_000 and d["Lương theo công"]["so_tien"] == -500_000
    assert ck["khop"] and "Chưa giải thích được" not in d


def test_ky_truoc_tach_theo_phap_nhan(tmp_path):
    truoc = [_nguoi("ĐP001", 12_000_000, 24, 0), _nguoi("ĐP009", 12_000_000, 24, 0, pn="Bao bì")]
    nay = [_nguoi("ĐP001", 12_000_000, 24, 0), _nguoi("ĐP009", 12_000_000, 24, 0, pn="Bao bì")]
    c = {"ma_nv": "Mã NV", "luong": "Lương", "chuan": "Chuẩn", "cong": "Công", "kpi": "KPI", "bh": "BH", "thuc_nhan": "Thực nhận"}
    _, kq = _hai_ky(tmp_path, truoc, nay, bang_luong={"tep": "n.csv", "cot": c, "cot_phap_nhan": "Công ty", "gia_tri_phap_nhan": {"MAY": "Máy"}})
    assert not [v for v in kq["van_de"] if v["van_de"] == "Người không còn so với kỳ trước"] and kq["chenh_ky"]["chenh"] == 0


def test_tong_quan_co_bang_chenh_ky(tmp_path):
    import openpyxl
    ds, kq = _hai_ky(tmp_path, [_nguoi("ĐP001", 12_000_000, 24, 0)], [_nguoi("ĐP001", 12_000_000, 22, 0)])
    ds.ghi_excel(kq, tmp_path / "ra.xlsx"); ws = openpyxl.load_workbook(tmp_path / "ra.xlsx")["TONG_QUAN"]
    o = {str(r[0].value): r for r in ws.iter_rows()}
    assert o["Lương theo công"][2].value == -1_000_000 and str(o["Cộng các dòng"][2].value).startswith("=SUM(C")
    assert len(openpyxl.load_workbook(tmp_path / "ra.xlsx").sheetnames) == 4  # vẫn bốn trang tính theo thẻ Skill


# ---------- vòng năm: lỗi thấy khi rà nhận xét ngoài tiêu chí ----------
def test_quet_han_viec_ghi_han_bang_chu_co_trong_excel(tmp_path, capsys):
    import openpyxl
    with open(tmp_path / "dl33.csv", "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows([["Mã", "Việc phải làm", "Ai làm", "Hạn", "Trạng thái", "Vì sao — rủi ro nếu bỏ qua", "PHAP_NHAN"],
                                 ["K16", "Kiểm định xe nâng", "HCNS", "Ngay", "Chưa làm", "Phạt", "MAY"], ["K17", "Nộp báo cáo", "HCNS", "25/12/2026", "Chưa làm", "", "MAY"],
                                 ["K18", "Việc đã xong", "HCNS", "Gấp", "Đã xong", "", "MAY"], ["K19", "Rà quyền", "", "", "Chưa làm", "", "BAOBI"], *[[f"K{i}", "Việc khác", "HCNS", "Sắp xếp sau", "Chưa làm", "", "MAY"] for i in range(20, 25)]])
    ra = tmp_path / "ra.xlsx"
    qh.main(["--dl33", str(tmp_path / "dl33.csv"), "--hom-nay", "22/12/2026", "--excel", str(ra)])  # mã thoát 1 nghĩa là có việc khẩn, không phải lỗi
    capsys.readouterr()
    dong = [r[:3] for r in openpyxl.load_workbook(ra)["VIEC_CHUA_CO_NGAY"].iter_rows(min_row=2, values_only=True)]
    assert dong[:2] == [("K16", "Kiểm định xe nâng", "Ngay"), ("K19", "Rà quyền", "(trống)")] and len(dong) == 7


def test_tiep_nhan_gio_luu_tep_khong_thanh_ngay_nhan(tmp_path):
    import tiep_nhan as tn
    d = tmp_path / "cv"
    d.mkdir()
    (d / "cv_1.txt").write_text("Thủ kho 3 năm, điện thoại 0900000001", encoding="utf-8")
    tn.khoi_tao(d, tmp_path / "b.csv")
    r = list(csv.DictReader(open(tmp_path / "b.csv", encoding="utf-8-sig", newline="")))[0]
    assert "giờ lưu tệp" in r["nguon"] and r["thoi_diem_nhan"]


def test_nhan_tong_tinh_lai_khong_goi_la_so_de_nghi_chi(tmp_path):
    import openpyxl
    ds, kq = _hai_ky(tmp_path, [_nguoi("ĐP001", 12_000_000, 24, 0)], [_nguoi("ĐP001", 12_000_000, 24, 0, sai=500_000)])
    ds.ghi_excel(kq, tmp_path / "ra.xlsx")
    d = [(r[0], str(r[1] or "")) for r in openpyxl.load_workbook(tmp_path / "ra.xlsx")["TONG_QUAN"].iter_rows(values_only=True) if r[0]]
    assert any(a == "Tổng tính lại (đ)" for a, _ in d) and not any("đề nghị chi" in a.lower() for a, _ in d)
    assert any(a == "Lưu ý" and "chưa phải số đề nghị chi" in b for a, b in d)


def test_tiep_nhan_chua_ro_dong_y_thi_bao_dung(tmp_path, capsys):
    """D53, sửa 23/12/2026: CV ứng viên tự gửi điền 'có'; chưa rõ đồng ý thì công cụ nhắc dừng; 'có' hoặc 'không' thì không tính là chưa rõ."""
    import tiep_nhan as tn
    d = tmp_path / "cv"
    d.mkdir()
    for i in (1, 2, 3):
        (d / f"cv_{i}.txt").write_text(f"Thủ kho {i} năm, điện thoại 090000000{i}", encoding="utf-8")
    b = tmp_path / "b.csv"
    assert tn.main(["khoi-tao", str(d), str(b)]) == 0
    ra = capsys.readouterr().out
    assert "ứng viên tự gửi thì điền 'có'" in ra and "giới thiệu" in ra and "DỪNG" in ra
    dong = list(csv.DictReader(open(b, encoding="utf-8-sig", newline="")))
    assert all(r["dong_y_xu_ly"] == "" for r in dong)

    def ghi(gia_tri):
        with open(b, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(dong[0]))
            w.writeheader()
            for r, g in zip(dong, gia_tri):
                w.writerow({**r, "ma_vt": "VT32", "dong_y_xu_ly": g})
        tn.main(["lap", str(d), str(b), str(tmp_path / "ra")])
        return json.loads(capsys.readouterr().out)

    kq = ghi(["", "", ""])
    assert len(kq["chua_ro_dong_y"]) == 3 and "3/3 đơn chưa rõ" in kq["viec_phai_lam"]
    kq = ghi(["có", "", "không"])
    assert len(kq["chua_ro_dong_y"]) == 1 and "1/3 đơn chưa rõ" in kq["viec_phai_lam"]
    assert "chua_ro_dong_y" not in ghi(["có", "có", "không"])
