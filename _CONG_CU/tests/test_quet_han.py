"""Bộ thử module Skill 03 (ngay_lam_viec, quet_han). Dữ liệu giả; ngày nghỉ giả, không phải lịch lễ thật."""
import csv
import sys
from argparse import Namespace
from datetime import date
from pathlib import Path

M = Path(__file__).resolve().parents[1] / "modules"
sys.path.insert(0, str(M))

import ngay_lam_viec as nlv  # noqa: E402
import quet_han as qh  # noqa: E402

T26 = nlv.doc_tuan("T2-T6")
NGHI = {date(2027, 1, 1)}  # giả


def test_doc_tuan():
    assert nlv.doc_tuan("T2-T7") == {0, 1, 2, 3, 4, 5} and nlv.doc_tuan("T2,T4") == {0, 2}


def test_lien_truoc_va_cong():
    # 10/01/2027 là Chủ nhật → ngày làm việc liền trước (T2-T6) là Thứ Sáu 08/01/2027
    assert nlv.lien_truoc(date(2027, 1, 10), T26, NGHI) == date(2027, 1, 8)
    assert nlv.lien_truoc(date(2027, 1, 10), nlv.doc_tuan("T2-T7"), NGHI) == date(2027, 1, 9)
    # 31/12/2026 (T5) + 1 ngày làm việc: 01/01 nghỉ giả → 04/01/2027 (T2)
    assert nlv.cong(date(2026, 12, 31), 1, T26, NGHI) == date(2027, 1, 4)
    assert nlv.dem(date(2026, 12, 31), date(2027, 1, 8), T26, NGHI) == 5
    assert nlv.dem(date(2027, 1, 8), date(2026, 12, 31), T26, NGHI) == -5


def test_doc_ngay_nghi_chuoi():
    assert nlv.doc_ngay_nghi("01/01/2027; 2027-02-05") == {date(2027, 1, 1), date(2027, 2, 5)}


def test_moc_dinh_ky():
    tu, den = date(2026, 12, 11), date(2027, 1, 17)
    assert qh.moc_dinh_ky("Ngày 07", tu, den) == [date(2027, 1, 7)]
    assert qh.moc_dinh_ky("Ngày 01–02 hằng tháng", tu, den) == [date(2027, 1, 2)]
    assert qh.moc_dinh_ky("Ngày 12 tháng 1, 4, 7, 10", tu, den) == [date(2027, 1, 12)]
    assert qh.moc_dinh_ky("Ngày 20–25 tháng sau", tu, den) == [date(2026, 12, 25)]
    assert qh.moc_dinh_ky("Trước 10/01/2027", tu, den) == [date(2027, 1, 10)]
    assert qh.moc_dinh_ky("Khi có yêu cầu", tu, den) == []


def ghi(p, cot, dong):
    with open(p, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(cot)
        w.writerows(dong)


def ns(tmp, **k):
    d = dict(dl07="", dl33="", thu_viec="", thu_moi="", xoa_cv="", dl14="", ngay_nghi="", tuan_lam="", hom_nay="18/12/2026",
             excel="", cua_so=30, phap_nhan="", nguoi_mac_dinh="HCNS")
    d.update(k)
    return Namespace(**d)


def test_quet_du_nhom(tmp_path):
    ghi(tmp_path / "dl07.csv", ["MA", "VIEC", "MOC", "NGUON", "TRANG_THAI"],
        [["LICH-CHOT-CONG", "Chốt công", "Ngày 07", "x", "CHỜ DUYỆT"],
         ["LICH-TRA-LUONG", "Trả lương", "Ngày 10; trùng ngày nghỉ thì trả ngày làm việc liền trước", "x", "CHỜ DUYỆT"],
         ["LICH-BC-GD", "Báo cáo Giám đốc", "Ngày 15", "x", "CHỜ DUYỆT"],
         ["HAN-ATVSLD", "Báo cáo an toàn năm", "Trước 10/01/2027", "x", "CHỜ DUYỆT"]])
    ghi(tmp_path / "dl33.csv", ["Mã", "Việc phải làm", "Ai làm", "Hạn", "Trạng thái", "Vì sao — rủi ro nếu bỏ qua"],
        [["V1", "Việc quá hạn", "HCNS", "QUÁ HẠN 05/12/2026", "⬜ Chưa làm", "Phạt"],
         ["V2", "Việc đã xong", "HCNS", "01/12/2026", "✅ Xong 16/8", ""],
         ["V3", "Việc hạn chữ", "Sếp", "Trong tuần", "⬜ Chưa làm", ""],
         ["V4", "Việc khẩn", "", "20/12/2026", "🟡 Đang xử lý", "Trễ"]])
    ghi(tmp_path / "tv.csv", ["MA_NS", "MA_VT", "PHAP_NHAN", "NGAY_BAT_DAU", "NGAY_KET_THUC", "NGAY_NHAC_TRUOC_10", "KET_LUAN", "NGUOI_QUYET"],
        [["TEST01", "VT32", "BAOBI", "05/12/2026", "03/01/2027", "24/12/2026", "", "Tổng Giám đốc"],
         ["TEST02", "VT21", "MAY", "01/11/2026", "30/12/2026", "20/12/2026", "ĐẠT", "Giám đốc"]])
    kq = qh.quet(ns(tmp_path, dl07=str(tmp_path / "dl07.csv"), dl33=str(tmp_path / "dl33.csv"), thu_viec=str(tmp_path / "tv.csv"),
                    tuan_lam="T2-T6", ngay_nghi="01/01/2027"))
    viec = {x["viec"]: x for x in kq["dong"]}
    assert viec["Việc quá hạn"]["muc"] == "QUÁ HẠN" and viec["Việc khẩn"]["muc"] == "KHẨN"
    assert viec["Việc khẩn"]["nguoi_lam"] == "CHƯA CÓ NGƯỜI" and kq["chua_co_nguoi"] == 1
    assert "Việc đã xong" not in viec
    assert viec["Trả lương"]["han"] == "08/01/2027"  # 10/01/2027 Chủ nhật → liền trước
    assert viec["Thông báo kết quả thử việc TEST01"]["han"] == "03/01/2027"
    assert not any("TEST02" in v for v in viec)  # đã có kết luận
    assert any("V3" in h for h in kq["can_xac_nhan"])
    assert kq["nhom"]["Thư mời DL16"] == "không có sổ" and kq["nhom"]["Hợp đồng DL14"] == "không có sổ"
    assert kq["dong"][0]["muc"] == "QUÁ HẠN" and kq["dong_dau"].startswith("1 việc quá hạn")
    assert "Báo cáo Giám đốc" in viec  # ngày 15/01/2027 trong cửa sổ 30 ngày


def test_quet_khong_co_gi_va_canh_bao(tmp_path):
    kq = qh.quet(ns(tmp_path))
    assert kq["dong"] == [] and all(v == "không có sổ" for v in kq["nhom"].values()) and len(kq["canh_bao"]) == 2


def test_quet_loc_phap_nhan(tmp_path):
    ghi(tmp_path / "tv.csv", ["MA_NS", "PHAP_NHAN", "NGAY_KET_THUC", "NGAY_NHAC_TRUOC_10", "KET_LUAN"],
        [["TEST01", "BAOBI", "03/01/2027", "", ""], ["TEST03", "MAY", "05/01/2027", "", ""]])
    kq = qh.quet(ns(tmp_path, thu_viec=str(tmp_path / "tv.csv"), phap_nhan="MAY"))
    assert [x["viec"] for x in kq["dong"]] == ["Thông báo kết quả thử việc TEST03"]


def test_excel_khi_nhieu_dong(tmp_path):
    ghi(tmp_path / "dl33.csv", ["Mã", "Việc phải làm", "Ai làm", "Hạn", "Trạng thái"],
        [[f"V{i}", f"Việc {i}", "HCNS", f"{i:02d}/01/2027", "⬜ Chưa làm"] for i in range(1, 18)])
    a = ns(tmp_path, dl33=str(tmp_path / "dl33.csv"), excel=str(tmp_path / "han.xlsx"))
    assert qh.main([f"--{k.replace('_', '-')}={v}" for k, v in vars(a).items() if v not in ("", None)]) in (0, 1, 2)
    assert (tmp_path / "han.xlsx").exists()


# ---- 24/12/2026 (DB-20261224): bản ký, bản nháp, phụ lục trong sổ hợp đồng
COT_KY = ["MA_HD", "PHAP_NHAN", "MA_NS", "LOAI", "HIEU_LUC_TU", "NGAY_HET_HAN", "BAN_KY", "TRANG_THAI"]
KY, NHAP, N1 = "Có, đủ chữ ký và dấu", "Bản soạn, chờ ký", "Xác định thời hạn 1 năm"


def _so_hd(tmp_path, dong, hom_nay="20/01/2027"):
    import csv as _csv
    import json as _json
    import subprocess as _sp
    import sys as _sys
    from pathlib import Path as _P
    f = tmp_path / "hd.csv"
    with open(f, "w", encoding="utf-8-sig", newline="") as o:
        _csv.writer(o).writerows([COT_KY, *dong])
    m = _P(__file__).resolve().parents[1] / "modules" / "quet_han.py"
    r = _sp.run([_sys.executable, "-X", "utf8", str(m), "--dl14", str(f), "--hom-nay", hom_nay, "--ky-moi-ngay", "30"], capture_output=True, text=True, encoding="utf-8")
    assert r.stdout, r.stderr
    return _json.loads(r.stdout)


def test_ban_nhap_moi_hon_khong_che_ban_ky_da_het_han(tmp_path):
    k = _so_hd(tmp_path, [["A1", "MAY", "NS-901", N1, "15/01/2026", "14/01/2027", KY, ""], ["A2", "MAY", "NS-901", N1, "15/01/2027", "14/01/2028", NHAP, ""]])
    assert [x["ma"] for x in k["hop_dong_can_ky_moi"]] == ["NS-901"] and "bản nháp A2, chưa ký" in k["hop_dong_can_ky_moi"][0]["tinh_trang"]
    assert [x["hop_dong"] for x in k["hop_dong_ban_nhap"]] == ["A2"] and k["hop_dong_trung_thoi_gian"] == []
    assert [x["han"] for x in k["dong"]] == ["14/01/2027"]


def test_ban_ky_tiep_thi_khong_nhac_nua(tmp_path):
    k = _so_hd(tmp_path, [["A1", "MAY", "NS-901", N1, "15/01/2026", "14/01/2027", KY, ""], ["A2", "MAY", "NS-901", N1, "15/01/2027", "14/01/2028", KY, ""]], "20/01/2027")
    assert k["dong"] == [] and k["hop_dong_can_ky_moi"] == [] and k["hop_dong_trung_thoi_gian"] == [] and k["hop_dong_ban_nhap"] == []


def test_chua_thay_ban_ky_khong_phai_ban_nhap(tmp_path):
    k = _so_hd(tmp_path, [["A1", "MAY", "NS-901", N1, "15/01/2026", "14/01/2027", "Chưa thấy bản ký", "CẦN XÁC NHẬN"]])
    assert k["hop_dong_ban_nhap"] == [] and [x["ma"] for x in k["hop_dong_can_ky_moi"]] == ["NS-901"]


def test_chi_co_ban_nhap_van_giu_han(tmp_path):
    k = _so_hd(tmp_path, [["T1", "MAY", "NS-903", "Thử việc", "01/12/2026", "30/01/2027", NHAP, ""]])
    assert [x["han"] for x in k["dong"]] == ["30/01/2027"] and k["hop_dong_ban_nhap"][0]["ban_dang_ap_dung"] == "chưa có"


def test_phu_luc_khong_keo_dai_thoi_han(tmp_path):
    k = _so_hd(tmp_path, [["A1", "MAY", "NS-901", N1, "15/01/2026", "14/01/2027", KY, ""], ["PL1", "MAY", "NS-901", "Phụ lục điều chỉnh lương", "01/07/2026", "14/01/2028", KY, ""]])
    assert [x["ma"] for x in k["hop_dong_can_ky_moi"]] == ["NS-901"] and k["hop_dong_phu_luc"][0]["phu_luc"] == "PL1" and any("PL1" in c for c in k["can_xac_nhan"])


def test_hai_ban_ky_de_ngay_van_bao_trung(tmp_path):
    k = _so_hd(tmp_path, [["A1", "MAY", "NS-901", N1, "15/06/2026", "14/06/2027", KY, ""], ["A2", "MAY", "NS-901", N1, "01/01/2027", "31/12/2027", KY, ""]])
    assert k["hop_dong_trung_thoi_gian"] == [{"ma": "NS-901", "hop_dong": ["A1", "A2"]}]
