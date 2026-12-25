"""Thử module của Skill 02 (so_viec), 42 (tu_kiem_tra), 48 (so_tai_san), 50 (su_kien) bằng dữ liệu giả."""
from datetime import date
import json
import sys
from pathlib import Path

import openpyxl
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "modules"))
import quet_han  # noqa: E402
import so_tai_san as tsan  # noqa: E402
import so_viec as sv  # noqa: E402
import su_kien as sk  # noqa: E402
import tu_kiem_tra as tkt  # noqa: E402

HN = date(2026, 12, 21)


# ---------- 02 so_viec ----------
def viec(**k):
    return {"viec": "Chốt bảng công tháng 12/2026", "phap_nhan": "MAY", "nguoi": "HCNS", "han": "07/01/2027", "dau_ra": "Bảng công đã ký",
            "skill": "hr-chot-cong-phep", "rui_ro": "Trễ lương ngày 10"} | k


def dong_so(ma, viec_, ai="HCNS", han="25/12/2026", tt="⬜ Chưa làm", **k):
    return {"Mã": ma, "Việc phải làm": viec_, "Ai làm": ai, "Hạn": han, "Trạng thái": tt} | k


def test_them_du_ghi_dung_cot_va_ma_noi_tiep():
    kq = sv.them([viec(), viec(viec="Đặt bánh sinh nhật quý I", skill="hr-to-chuc-su-kien", phap_nhan="BAOBI", han="03/01/2027", rui_ro="")],
                 [dong_so("V-202612-04", "Gọi nhà thầu sửa mái")], HN, {"hr-chot-cong-phep", "hr-to-chuc-su-kien"})
    assert [d[0] for d in kq["dong"]] == ["V-202612-05", "V-202612-06"]
    d = dict(zip(kq["cot"], kq["dong"][0]))
    assert d["Việc phải làm"].startswith("Chốt bảng công")  # chạm tiền, luật lên trước dù hạn muộn hơn
    assert d["PHAP_NHAN"] == "MAY" and d["Hạn"] == "07/01/2027" and len(kq["dong"][0]) == len(kq["cot"])
    assert not kq["hoi"] and not kq["trung"]


def test_them_thieu_toi_da_ba_cau_hoi():
    kq = sv.them([viec(viec="chốt công", phap_nhan="", nguoi="", han="", dau_ra="")], [], HN, set())
    assert not kq["dong"] and len(kq["hoi"]) == 3 and kq["cau_hoi_con_lai"] == 1
    assert "Máy hay Bao bì" in kq["hoi"][0]


def test_them_hai_nguoi_va_han_da_qua():
    kq = sv.them([viec(nguoi="HCNS, Kế toán"), viec(viec="Nộp hồ sơ khám sức khoẻ", han="01/12/2026")], [], HN, set())
    assert not kq["dong"]
    assert any("ai chịu trách nhiệm chính" in h for h in kq["hoi"]) and any("đã qua" in h for h in kq["hoi"])


def test_trung_cung_ky_khong_trung_khac_ky_va_khac_phap_nhan():
    so = [dong_so("V-202612-01", "Chốt bảng công T12/2026", PHAP_NHAN="MAY")]
    assert sv.them([viec()], so, HN, set())["trung"][0]["ma_cu"] == "V-202612-01"
    assert not sv.them([viec(phap_nhan="BAOBI")], so, HN, set())["trung"]
    assert sv.giong("Chốt bảng công tháng 11/2026", "Chốt bảng công tháng 12/2026") == 0
    assert not sv.them([viec()], [so[0] | {"Trạng thái": "✅ Xong 16/8"}], HN, set())["trung"]


def test_hai_viec_moi_giong_nhau_chi_giu_mot():
    kq = sv.them([viec(), viec(viec="Chốt bảng công của tháng 12/2026 nhé")], [], HN, set())
    assert kq["so_dong_du"] == 1 and len(kq["trung"]) == 1


def test_khong_ghi_luong_suc_khoe():
    kq = sv.them([viec(viec="Sửa lương 12 triệu cho TEST01"), viec(viec="Xếp ca cho TEST02 đang mang thai")], [], HN, set())
    assert not kq["dong"] and sum("sổ việc không ghi" in c for c in kq["canh_bao"]) == 2


def test_skill_khong_co_trong_bang():
    kq = sv.them([viec(skill="hr-khong-co")], [], HN, {"hr-chot-cong-phep"})
    assert not kq["dong"] and "hr-khong-co" in kq["canh_bao"][0]


def test_bang_viec_nhom_va_giu_bo():
    so = [dong_so("A1", "Nộp báo cáo lao động", han="05/12/2026", SO_LAN_DOI_HAN="1"), dong_so("A2", "Gọi thợ điện", han="21/12/2026"),
          dong_so("A3", "Họp bầu an toàn viên", ai="Tổ trưởng, HCNS", han="Trong tháng"), dong_so("A4", "Việc cũ", tt="✅ Xong"),
          dong_so("A5", "Nộp báo cáo tình hình lao động", han="30/12/2026"), dong_so("A6", "Đổi biển tên", han="28/12/2026", SO_LAN_DOI_HAN="2")]
    kq = sv.bang(so, HN)
    assert kq["dem"] == {"QUÁ HẠN": 1, "HÔM NAY": 1, "7 NGÀY TỚI": 1, "SAU ĐÓ": 1, "HẠN CHƯA RÕ NGÀY": 1} and kq["tong_dang_mo"] == 5
    assert [x["ma"] for x in kq["hoi_giu_hay_bo"]] == ["A1", "A6"] and kq["chua_co_mot_nguoi"][0]["ma"] == "A3"
    assert {kq["cap_nghi_trung"][0]["ma_1"], kq["cap_nghi_trung"][0]["ma_2"]} == {"A1", "A5"}
    assert "Nộp báo cáo lao động" in kq["dong_dau"]


def test_quyet_dinh_can_bang_chung():
    moi = [{"noi_dung": "Nghỉ bù ngày 02/01", "nguoi_quyet": "Giám đốc", "ngay": "20/12/2026", "bang_chung": ""},
           {"noi_dung": "Đổi giờ họp giao ban", "nguoi_quyet": "Giám đốc", "ngay": "20/12/2026", "bang_chung": "Lời chị nói", "han_thuc_hien": "22/12/2026"},
           {"noi_dung": "Mua thêm ghế kho", "nguoi_quyet": "Giám đốc", "ngay": "19/12/2026", "bang_chung": "Email 19/12/2026, 03_KET_QUA/2026-12/x.pdf", "han_thuc_hien": "31/12/2026"},
           {"noi_dung": "Tự duyệt", "nguoi_quyet": "HCNS", "nguoi_lap": "hcns", "ngay": "19/12/2026", "bang_chung": "Biên bản số 3", "han_thuc_hien": "31/12/2026"}]
    kq = sv.quyet_dinh(moi, [], HN)
    assert len(kq["dong"]) == 1 and kq["dong"][0][0] == "QD-202612-01" and len(kq["bi_chan"]) == 3


def test_dinh_tuyen_doc_ten_skill(tmp_path):
    f = tmp_path / "d.md"
    f.write_text("| a | `hr-quet-han` | `loc-cv-sale-may-ha-noi` |", encoding="utf-8")
    assert sv.ten_skill(str(f)) == {"hr-quet-han", "loc-cv-sale-may-ha-noi"}


def test_quet_han_doc_phap_nhan_cot_moi(tmp_path, capsys):
    f = tmp_path / "dl33.csv"
    cot = sv.COT_GOC + sv.COT_THEM
    dong = sv.them([viec(), viec(phap_nhan="BAOBI", viec="Gửi danh sách khám sức khoẻ", han="05/01/2027")], [], HN, set())["dong"]
    f.write_text("\n".join(",".join(f'"{x}"' for x in r) for r in [cot, *dong]), encoding="utf-8")
    quet_han.main(["--dl33", str(f), "--hom-nay", "21/12/2026", "--phap-nhan", "BAOBI"])
    kq = json.loads(capsys.readouterr().out)
    assert [x["viec"] for x in kq["dong"]] == ["Gửi danh sách khám sức khoẻ"]


# ---------- 42 tu_kiem_tra ----------
PHIEU = [{"tt": i, "nhom": "A", "noi_dung": f"Mục {i}", "bang_chung_can": "Văn bản"} for i in range(1, 7)]
ANH_XA = [{"TT": str(i), "MUC_DL29": m, "NHOM_HO_SO": n, "SKILL_LO": "hr-ban-hanh-quy-che"} for i, m, n in
          [(1, "1", "2"), (2, "2", "2"), (3, "4", "3"), (4, "5;6", "3"), (5, "56", "4"), (6, "", "10")]]
MT = {"1": "Cao", "2": "Cao", "4": "Rất cao", "5": "Cao", "6": "Trung bình", "56": "Cao"}


def kq42(*ds):
    return [dict(zip(("TT", "KET_QUA", "BANG_CHUNG", "GHI_NHAN", "VIEC_PHAI_LAM", "NGUOI", "HAN"), d)) for d in ds]


def test_cham_ha_muc_khi_thieu_bang_chung():
    kq = tkt.cham(PHIEU, kq42(("1", "Đạt", "So_QLLD_MAY.xlsx, cập nhật 01/12/2026", "", "", "", ""), ("2", "Đạt", "", "", "", "", ""),
                              ("3", "Đạt", "Nội quy bản mềm chưa ký", "", "Trình ký", "HCNS", "15/01/2027"), ("4", "Không áp dụng", "", "", "", "", ""),
                              ("5", "Đạt một phần", "Biên bản ký 10/11/2026", "thiếu công bố", "", "", "")), ANH_XA, MT, HN)
    assert kq["dem"] == {"ĐẠT": 1, "Đạt một phần": 1, "KHÔNG ĐẠT": 2, "Không áp dụng": 0, "Chưa kiểm": 2}
    assert [x["tt"] for x in kq["ha_muc"]] == [2, 3] and kq["ty_le_dat"] == 0.25 and kq["diem_tam"]
    assert [d["tt"] for d in kq["con_thieu"]] == [3, 2, 5]  # Rất cao trước
    assert kq["thieu_nguoi_han"] == [2, 5]


def test_cham_dau_hieu_lui_ngay_dung():
    kq = tkt.cham(PHIEU, kq42(("5", "Đạt", "Biên bản đối thoại ký lùi ngày 15/6", "", "", "", "")), ANH_XA, MT, HN)
    assert kq["lui_ngay"] == [5]


def test_rui_ro_lay_muc_cao_nhat():
    assert tkt.rui_ro("5;6", MT) == "Cao" and tkt.rui_ro("", MT) == "chưa xếp"


def test_excel_42(tmp_path):
    kq = tkt.cham(PHIEU, kq42(("1", "Đạt", "a.pdf", "", "", "", ""), ("3", "Không đạt", "", "chưa có", "Trình ký", "HCNS", "15/01/2027")), ANH_XA, MT, HN)
    ra = tmp_path / "p.xlsx"
    tkt.ghi_excel(kq, ra, "MAY", "21/12/2026", {"2": "Nền tảng lao động", "3": "Nội quy và quy chế", "9": "Kinh phí công đoàn"})
    w = openpyxl.load_workbook(ra)
    assert w.sheetnames == ["PHIEU", "CON_THIEU", "BANG_KE_14_NHOM", "CAP_NHAT_DL29"]
    assert [r[2] for r in w["BANG_KE_14_NHOM"].iter_rows(min_row=2, values_only=True)] == ["2 mục: 1 đủ, 1 chưa kiểm", "2 mục: 1 thiếu, 1 chưa kiểm", "Không có mục trong phiếu, rà theo BM01-TT"]
    assert [r[0] for r in w["CAP_NHAT_DL29"].iter_rows(min_row=2, values_only=True)] == [1, 4]


def test_cap_nhat_dl29_gop_mot_dong_lay_xau_nhat():
    ax = [{"TT": "1", "MUC_DL29": "15"}, {"TT": "2", "MUC_DL29": "15"}]
    kq = tkt.cham(PHIEU[:2], kq42(("1", "Đạt", "a.pdf", "", "", "", ""), ("2", "Không đạt", "", "", "Ký tiếp", "HCNS", "15/01/2027")), ax, MT, HN)
    r = tkt.cap_nhat_dl29(kq, "MAY", "21/12/2026")
    assert len(r) == 1 and r[0][:5] == [15, "1, 2", "KHÔNG ĐẠT", "HCNS", "15/01/2027"] and r[0][5].startswith("MAY:")


# ---------- 48 so_tai_san ----------
def ts(m, giu="TEST01", **k):
    return {"MA_TS": m, "PHAP_NHAN": "MAY", "LOAI": "Máy tính", "SO_MAY": "", "NGUOI_GIU": giu, "TINH_TRANG": "tốt", "NOI_DE": "Hà Nội", "PHIEU_CAP": "p.pdf"} | k


def quyen(ns, ht, **k):
    return {"MA_NS": ns, "HE_THONG": ht, "MUC": "sửa", "NGAY_CAP": "01/10/2026", "NGAY_XAC_MINH": "01/10/2026", "BANG_CHUNG_CAP": "anh.png"} | k


def test_kiem_so_tai_san():
    kq = tsan.kiem([ts("TS-1", SO_MAY="abc1"), ts("TS-1"), ts("TS-2", SO_MAY="ABC1", PHIEU_CAP=""), ts("", MO_TA="Màn hình"), ts("TS-3", giu="TEST01 và TEST02")],
                   [quyen("TEST01", "Email", BANG_CHUNG_CAP=""), quyen("TEST02", "Drive", GHI_CHU="mật khẩu: Abc@123")])
    assert kq["nghiem_trong"] and not any("Abc@123" in x for x in kq["loi"])
    assert sum("hai dòng" in x for x in kq["loi"]) == 1 and any("trùng với" in x for x in kq["loi"]) and any("nhiều người giữ" in x for x in kq["loi"])
    assert any("chưa có phiếu cấp" in x for x in kq["viec_phai_lam"]) and any("chưa xác minh" in x for x in kq["viec_phai_lam"])


def test_thu_hoi_nghi_viec():
    q = [quyen("TEST01", "Email"), quyen("TEST01", "Zalo OA", TAI_KHOAN_CHUNG="Có"), quyen("TEST01", "Cũ", NGAY_THU="01/11/2026"), quyen("TEST02", "Email")]
    kq = tsan.thu_hoi("test01", date(2026, 12, 21), HN, [ts("TS-1"), ts("TS-2", giu="TEST02"), ts("TS-3", NGAY_THU="01/11/2026")], q)
    assert len(kq["tai_san_phai_thu"]) == 1 and len(kq["quyen_phai_khoa"]) == 1 and len(kq["tai_khoan_chung_phai_doi_mat_khau"]) == 1
    assert "ngày cuối" in kq["tinh_trang"] and not kq["nghiem_trong"]
    assert tsan.thu_hoi("TEST01", date(2026, 12, 18), HN, [], q)["nghiem_trong"]


def test_ma_moi_noi_tiep():
    assert tsan.ma_moi([ts("TS-MAY-MT-004"), ts("TS-BAOBI-MT-009")], "MAY", "Máy tính") == "TS-MAY-MT-005"
    assert tsan.ma_moi([], "BAOBI", "Điện thoại") == "TS-BAOBI-DT-001"


def test_kiem_ke():
    kq = tsan.kiem_ke([ts("TS-1"), ts("TS-2"), ts("TS-3", TINH_TRANG="đã thanh lý")],
                      [{"MA_TS": "TS-1", "NGUOI_GIU": "TEST02", "NOI_DE": "Hà Nội", "TINH_TRANG": "tốt"}, {"MA_TS": "TS-9", "NGUOI_GIU": "TEST03"}])
    assert [x[1] for x in kq["lech"]] == ["LỆCH", "THIẾU", "THỪA"] and kq["khop"] == 0 and kq["so_so"] == 2


# ---------- 50 su_kien ----------
GHI = """Họp giao ban 21/12. Kho báo thiếu 2 xe nâng tay, Giám đốc đồng ý mua 1 xe trước Tết, giao Kế toán lấy 3 báo giá trước 28/12.
Sale đề nghị đổi giờ giao hàng sang 7h30, chưa thống nhất, tuần sau bàn tiếp.
HCNS gửi lịch nghỉ Tết cho các bộ phận góp ý."""


def test_bien_ban_chan_ket_luan_them():
    kq = sk.bien_ban(GHI, [
        {"ket_luan": "Mua 1 xe nâng tay", "viec": "Lấy 3 báo giá", "ai": "Kế toán", "han": "28/12/2026", "trich": "Giám đốc đồng ý mua 1 xe trước Tết"},
        {"ket_luan": "Thưởng Tết một tháng lương", "trich": "Giám đốc chốt thưởng Tết một tháng lương"},
        {"ket_luan": "Giao hàng từ 7h30", "trich": "đổi giờ giao hàng sang 7h30"},
        {"ket_luan": "Gửi lịch nghỉ Tết", "viec": "Gửi lịch nghỉ Tết", "ai": "HCNS", "han": "", "trich": "HCNS gửi lịch nghỉ Tết"}])
    assert kq["ket_luan_dat"] == [1, 4] and [x["stt"] for x in kq["bi_chan"]] == [2, 3]
    assert "chưa chốt" in kq["bi_chan"][1]["ly_do"] and len(kq["con_thieu"]) == 1


def test_moc_lui_ngay_nghi_va_gap():
    kq = sk.moc(date(2027, 1, 23), HN, {0, 1, 2, 3, 4, 5}, {date(2026, 12, 24)})
    assert [m["han"] for m in kq["moc"]] == ["23/12/2026", "09/01/2027", "16/01/2027", "22/01/2027"] and not kq["gap"]
    assert kq["moc"][0]["lui_ngay_nghi"]
    assert sk.moc(date(2027, 1, 3), HN, None, set())["moc"][0]["tinh_trang"].startswith("ĐÃ QUA")


def hm(ten, sl, dg, nguon="Báo giá 01", ut="1", pa=""):
    return {"PHUONG_AN": pa, "HANG_MUC": ten, "DON_VI": "suất", "SO_LUONG": sl, "DON_GIA": dg, "NGUON_GIA": nguon, "UU_TIEN": ut}


def test_du_toan_du_phong_thieu_gia_va_cat():
    ds = [hm("Tiệc", "30", "300.000"), hm("Quà", "30", "100k", ut="3"), hm("Âm thanh", "1", "2 triệu", ut="2"), hm("Xe", "1", "1.500.000", nguon="")]
    kq = sk.du_toan(ds, 13_000_000, 10, 30)
    p = kq["phuong_an"]["Phương án"]
    assert p["cong"] == 14_000_000 and p["tong"] == 15_400_000 and p["can_bao_gia"] == ["Xe"] and p["tong_chua_du"]
    assert p["vuot"] and p["de_xuat_cat"] == [{"hang_muc": "Quà", "giam": 3_300_000}] and p["cat_xong_con_vuot"] == 0
    with pytest.raises(SystemExit):
        sk.du_toan(ds, None, 20, 30)


def test_du_toan_excel_cong_thuc(tmp_path):
    ds = [hm("Tiệc", "30", "300.000", pa=p) for p in ("Tiết kiệm", "Vừa", "Đầy đủ")] + [hm("Nhạc", "1", "", pa="Đầy đủ")]
    kq = sk.du_toan(ds, None, 5, 30)
    assert not kq["luu_y"]
    ra = tmp_path / "dt.xlsx"
    sk.ghi_excel(kq, ra)
    ws = openpyxl.load_workbook(ra)["Đầy đủ"]
    assert ws["E3"].value == "[CẦN BÁO GIÁ]" and ws["F4"].value == "=SUM(F2:F3)" and ws["F6"].value == "=F4+F5"


def test_so_tien():
    assert [sk.so_tien(x) for x in ("1.200.000", "1,2 triệu", "350k", "45 tr", "2000000", "chưa rõ", "")] == [1_200_000, 1_200_000, 350_000, 45_000_000, 2_000_000, None, None]
