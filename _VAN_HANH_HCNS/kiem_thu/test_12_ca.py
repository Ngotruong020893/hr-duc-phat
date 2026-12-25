"""Mười hai ca bắt buộc của FROMDT mục 8 và kịch bản hai ngày."""
import json

import pytest

import bang
import bao_cao
import quy_trinh as qt
import tuyen_dung as td
from nen import LoiHCNS


def jd(so, don_vi="BAOBI-HN", dt="VT32", **k):
    return so.nhan(f"Lập JD vị trí {dt}", "01B", don_vi, doi_tuong=dt, **k)


def test_01_du_du_lieu(ban):
    so = ban.so()
    w, tt = jd(so, han="10/01/2027", nguon_han="chị giao")
    assert tt == "MOI" and w["ma"] == "V-270104-01"
    so = ban.di(w["ma"])
    so.hoan_tat(w["ma"], "HCNS; JD ở hồ sơ việc")
    w = ban.so().lay(w["ma"])
    assert w["trang_thai"] == "HOAN_TAT" and len(w["duyet"]) == 1 and w["duyet"][0]["nguoi"] == "TGD"  # JD Bao bì do Tổng Giám đốc duyệt


def test_02_thieu_truong_bat_buoc(ban):
    so = ban.so()
    w, _ = jd(so, don_vi="")
    assert w["trang_thai"] == "CHO_BO_SUNG" and "đơn vị" in w["ly_do"]
    with pytest.raises(LoiHCNS, match="chờ bổ sung"):
        so.xong_buoc(w["ma"], "B1", "xong")
    so.sua(w["ma"], {"don_vi": "BAOBI-HN"}, "chị xác nhận")
    assert w["trang_thai"] == "DANG_XU_LY"
    with pytest.raises(LoiHCNS, match="phải có tệp"):
        so.xong_buoc(w["ma"], "B1", "xong")
    with pytest.raises(LoiHCNS, match="chưa qua Biên tập"):
        so.xong_buoc(w["ma"], "B1", "xong", tep=ban.tep("a.md", "JD nháp"))
    with pytest.raises(LoiHCNS, match="nhận việc"):
        so.nhan("Tiếp nhận nhân viên mới lượt A09", "03A", "MAY-HN", doi_tuong="A09")


def test_03_nham_don_vi(ban):
    so = ban.so()
    a, _ = jd(so, don_vi="MAY-HN")
    b, tt = jd(so, don_vi="MAY-HCM")
    assert tt == "MOI" and a["ma"] != b["ma"]
    so.xong_buoc(a["ma"], "B1", "JD nháp", tep=ban.tep("a.md", "JD", so))
    with pytest.raises(LoiHCNS, match="đơn vị cũ"):
        so.sua(a["ma"], {"don_vi": "BAOBI-HN"}, "nhầm")
    with pytest.raises(LoiHCNS, match="không có"):
        jd(so, don_vi="CTY-KHAC")
    assert qt.nguoi_duyet("Q-TUYEN-MO", "BAOBI-HN") == ["TGD"] and qt.nguoi_duyet("Q-TUYEN-MO", "MAY-HN") == ["GD"]


def test_04_nguon_mau_thuan(ban):
    so = ban.so()
    w, _ = so.nhan("Làm phiếu hiếu hỉ cho NS-THU-04", "06B", "MAY-HN", doi_tuong="NS-THU-04")
    so.cho_bo_sung(w["ma"], "Hai văn bản nêu hai mức khác nhau (DL08 › CS-PHUCLOI-2024)", "Giám đốc", "Giám đốc chọn mức áp dụng")
    d = bang.dong(so, w)
    assert d["cho_ai"] == "Giám đốc" and "Hai văn bản" in d["tiep"]
    with pytest.raises(LoiHCNS):
        so.xong_buoc(w["ma"], "B1", "tự chọn mức cao")


def test_05_trung(ban):
    so = ban.so()
    w, _ = jd(so)
    n = len(so.sk)
    w2, tt = jd(so)
    assert tt == "DA_CO" and w2 is w and len(so.sk) == n
    x, _ = so.nhan("Mua ghế xoay văn phòng tầng hai", "11A", "MAY-HN")
    with pytest.raises(LoiHCNS, match="Nghi trùng"):
        so.nhan("Mua ghế xoay cho văn phòng tầng hai", "11A", "MAY-HN")
    y, tt = so.nhan("Mua ghế xoay cho văn phòng tầng hai", "11A", "MAY-HN", khac_viec="đợt mua thứ hai, phòng khác")
    assert tt == "MOI" and y["ma"] != x["ma"]


def test_06_doi_noi_dung_sau_duyet(ban):
    so = ban.so()
    w, _ = jd(so)
    m = w["ma"]
    ban.di(m, dung_o="B5")
    so = ban.so()
    w = so.lay(m)
    assert w["buoc"]["B4"]["tt"] == "XONG"
    p = ban.v.goc / w["ban"][0]["tep"]
    p.write_text("JD đã bị sửa sau khi ký", encoding="utf-8")
    with pytest.raises(LoiHCNS, match="đã đổi sau khi"):
        so.xong_buoc(m, "B5", "khớp", bang_chung="bản quét")
    so.lam_lai(m, "B1", "đổi nhiệm vụ sau khi ký")
    assert w["duyet"][0]["het_hieu_luc"] and set(w["buoc"]) == set()
    so = ban.di(m)
    so.hoan_tat(m, "HCNS")
    assert [d["ban"] for d in so.lay(m)["duyet"]] == [1, 2]


def test_07_vuot_quyen(ban):
    so = ban.so()
    w, _ = jd(so, don_vi="MAY-HN")
    m = w["ma"]
    ban.di(m, dung_o="B4")
    so = ban.so()
    w = so.lay(m)
    with pytest.raises(LoiHCNS, match="quyết định của"):
        so.xong_buoc(m, "B4", "đã ký")
    so.trinh(m, "B4", "Ký JD bản 1")
    with pytest.raises(LoiHCNS, match="Vượt quyền"):
        so.duyet(m, "HCNS", "chị nói")
    with pytest.raises(LoiHCNS, match="Im lặng"):
        so.duyet(m, "Giám đốc", "không phản đối")
    with pytest.raises(LoiHCNS, match="bản đang trình là 1"):
        so.duyet(m, "Giám đốc", "tin nhắn 09:00", ban=2)
    with pytest.raises(LoiHCNS, match="hết hạn"):
        so.duyet(m, "Phó Giám đốc", "tin nhắn", uy_quyen={"cua": "Giám đốc", "giay": "UQ-01", "den": "01/01/2027"})
    with pytest.raises(LoiHCNS, match="không có quyền"):
        so.duyet(m, "Kế toán", "tin nhắn", uy_quyen={"cua": "HCNS", "giay": "UQ-01", "den": "01/02/2027"})
    so.duyet(m, "Phó Giám đốc", "tin nhắn 10:00", uy_quyen={"cua": "Giám đốc", "giay": "UQ-02", "den": "31/01/2027"})
    assert "UQ-02" in w["duyet"][0]["nguoi"]
    with pytest.raises(LoiHCNS, match="không ở trạng thái chờ duyệt"):
        so.duyet(m, "Giám đốc", "tin nhắn")


def test_08_cong_cu_loi(ban):
    so = ban.so()
    w, _ = jd(so)
    m = w["ma"]
    ban.di(m, dung_o="B6")
    so = ban.so()
    w = so.lay(m)
    so.xong_buoc(m, "B6", "Ghi dòng sổ công văn", chua_xac_minh="mất kết nối khi ghi")
    assert w["trang_thai"] == "BI_CHAN" and w["buoc"]["B6"]["tt"] == "CHUA_XAC_MINH"
    for f in (lambda: so.xong_buoc(m, "B6", "ghi lại"), lambda: so.go_chan(m, "thử lại"), lambda: so.hoan_tat(m, "HCNS")):
        with pytest.raises(LoiHCNS):
            f()
    so.xac_minh(m, "B6", True, "Mở sổ thấy đúng một dòng")
    so.hoan_tat(m, "HCNS")
    assert w["trang_thai"] == "HOAN_TAT"


def test_09_ngat_giua_chung(ban):
    so = ban.so()
    w, _ = jd(so)
    so.xong_buoc(w["ma"], "B1", "JD nháp", tep=ban.tep("a.md", "JD", so))
    with open(ban.v.su_kien, "a", encoding="utf-8") as f:
        f.write('{"stt": 99, "loai": "BUO')
    with pytest.raises(LoiHCNS, match="ghi dở"):
        ban.so()
    from so import phuc_hoi
    assert "Đã cắt 1 dòng" in phuc_hoi(ban.v)
    so = ban.so("P2")
    assert so.lay(w["ma"])["buoc"]["B1"]["tt"] == "XONG" and not so.kiem_so()["loi"]
    assert list(ban.v.su_kien.parent.glob("su_kien.hong_*"))


def test_10_chay_lai_phien_moi(ban):
    so = ban.so("P1")
    w, _ = jd(so)
    m, t = w["ma"], ban.tep("a.md", "JD", so)
    so.xong_buoc(m, "B1", "JD nháp", tep=t)
    with pytest.raises(LoiHCNS, match="phiên khác phiên soạn"):
        so.xong_buoc(m, "B2", "đạt")
    s2 = ban.so("P2")
    n = len(s2.sk)
    _, moi = s2.xong_buoc(m, "B1", "JD nháp", tep=t)
    assert not moi and len(s2.sk) == n
    s2.xong_buoc(m, "B2", "đạt")
    assert so.lay(m)["buoc"].get("B2") is None  # phiên cũ chưa đọc lại
    with pytest.raises(LoiHCNS, match="phiên khác cập nhật"):
        so.cho_bo_sung(m, "Thiếu chữ ký", "HCNS")
    assert w["buoc"]["B2"]["tt"] == "XONG"  # đã đọc lại, thấy dữ liệu mới


def test_11_chuyen_ky(ban):
    so = ban.so()
    a, _ = so.nhan("Chốt công tháng 12/2026", "05A", "MAY-HN", ky="12/2026", han="07/01/2027", nguon_han="DL07 › LICH-CHOT-CONG")
    b, tt = so.nhan("Chốt công tháng 01/2027", "05A", "MAY-HN", ky="01/2027", han="07/02/2027", nguon_han="DL07 › LICH-CHOT-CONG")
    assert tt == "MOI" and a["ma"] != b["ma"]
    ban.gio("2027-02-01T08:00")
    so = ban.so()
    d = so.dem_ngay("2027-02-28", "2027-02-01")
    assert d["dau_ngay"] == 2 and d["moi"] == [] and d["khop"]
    assert bang.dong(so, so.lay(a["ma"]))["qua_han"] and not bang.dong(so, so.lay(b["ma"]))["qua_han"]
    c, _ = so.nhan("Mua giấy in tháng 02", "11A", "MAY-HN")
    assert c["ma"] == "V-270201-01"


def test_12_khong_co_viec_moi(ban):
    s = bao_cao.mo_ngay(ban.so())
    assert "Đang mở 0 việc" in s and "Phạm vi chưa kiểm tra" in s and "Chưa kiểm tra lần nào" in s
    so = ban.so()
    n = len(so.sk)
    bao_cao.mo_ngay(so)
    assert len(so.sk) == n
    nd, moi, _ = bao_cao.chot_ngay(so)
    assert "0 + 0 + 0 − 0 − 0 = 0" in nd and moi
    assert not bao_cao.chot_ngay(so)[1]


def test_hai_ngay_gia_lap(ban):
    """Ngày 1: nhận 3 việc, trả lại 1, chốt hai lần. Ngày 2, phiên mới: làm tiếp, hoàn tất 1, hủy 1, chốt."""
    so = ban.so("N1")
    bao_cao.mo_ngay(so)
    a = jd(so, han="05/01/2027")[0]["ma"]
    b = so.nhan("Mua ghế cho kho", "11A", "MAY-HCM")[0]["ma"]
    c = so.nhan("Lên kế hoạch tất niên", "10E", "MAY-HN", han="04/01/2027")[0]["ma"]
    ban.di(a, dung_o="B4", phien="N1")
    so = ban.so("N1")
    so.trinh(a, "B4", "Ký JD")
    so.tra_lai(a, so.lay(a)["trinh"]["nguoi"], "thiếu nhiệm vụ kiểm kê")
    assert so.lay(a)["trang_thai"] == "TRA_LAI" and so.buoc_san_sang(so.lay(a))[0]["ma"] == "B1"
    nd, moi, p = bao_cao.chot_ngay(so)
    assert moi and "0 + 3 + 0 − 0 − 0 = 3" in nd
    n = len(so.sk)
    nd2, moi2, p2 = bao_cao.chot_ngay(ban.so("N1"))
    assert not moi2 and nd2 == nd and p2 == p and len(ban.so().sk) == n
    ban.gio("2027-01-05T08:10")
    so = ban.so("N2")
    s = bao_cao.mo_ngay(so)
    assert "Đang mở 3 việc: 1 quá hạn" in s and c in s.split("### Quá hạn")[1]
    ban.di(a, phien="N2")
    so = ban.so("N2")
    so.hoan_tat(a, "HCNS")
    so.huy(b, "HCNS", "kho còn ghế")
    nd, moi, _ = bao_cao.chot_ngay(so)
    assert moi and "3 + 0 + 0 − 1 − 1 = 1" in nd and not bao_cao.chot_ngay(ban.so("N2"))[1]
    bc, _ = bao_cao.bao_cao(ban.so("N2"), "tuan")
    assert "| 0 | 3 | 0 | 1 | 1 | 1 |" in bc and "| Hoàn thành đúng hạn | 100% | 1 | 1 |" in bc and "| Tỷ lệ trả lại | 50% | 1 | 2 |" in bc and "| Phút tiết kiệm | Chưa có dữ liệu tính |" in bc
    # việc phát sinh sau khi chốt: chốt lại thành lần 2, không cộng dồn
    so = ban.so("N2")
    so.nhan("Làm biên bản họp giao ban", "10C", "MAY-HN", ky="05/01/2027")
    nd, moi, _ = bao_cao.chot_ngay(so)
    assert moi and "Chốt lần 2" in nd and "3 + 1 + 0 − 1 − 1 = 2" in nd
