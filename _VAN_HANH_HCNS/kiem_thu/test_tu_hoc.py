"""Cơ chế tự học bắt buộc: móc giữ phiên, phiếu, vòng đời bài học, áp vào bước và gói Agent, chống lách."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import hcns
import mau_tac_nhan as mau
import moc_tu_hoc as moc
import tu_hoc as th
from nen import GOC, XUONG, LoiHCNS, Vung

KIEM = "Dòng tổng bằng tổng các dòng chi tiết, cộng lại bằng mã"
BAI = {"khi_gap": "bảng đối soát lương có dòng tổng ghi sẵn", "thuc_hien": "cộng lại từng dòng bằng mã rồi mới so với dòng tổng", "kiem_bang": KIEM, "ngoai_le": "Chưa thấy ngoại lệ",
       "skill": "hr-doi-soat-luong", "nguon": "KIEM_THU", "su_viec": "Ca D08-1 cộng sai một dòng tổng"}


@pytest.fixture
def k(ban):
    return th.Kho(ban.v, "P1")


def tep(ban, ten, chu="kết quả"):
    p = ban.v.goc / ten
    p.write_text(f"{ten} {chu}", encoding="utf-8")
    return str(p)


def len_kiem_chung(ban, k, **doi):
    b, _ = th.them(k, **(BAI | doi))
    for i, c in enumerate(th.CA):
        th.ca_thu(k, b["ma"], c, True, tep(ban, f"{b['ma']}_{i}.txt"), "trượt: không có bài học thì cộng sai" if c == "GOC" else "")
    return k.bai[b["ma"]]


def lenh(ban, *a, phien="P1"):
    import contextlib
    import io
    f = io.StringIO()
    f.reconfigure = lambda **_: None
    with contextlib.redirect_stdout(f):
        ma = hcns.main([a[0], "--vung", str(ban.v.goc), "--phien", phien, *a[1:]])
    return ma, f.getvalue()


def viec_05a(ban, phien="P1"):
    so = ban.so(phien)
    return so.nhan("Chốt công tháng 12 máy", "05A", "MAY-HN", "Cả đơn vị", "2026-12", "", "", "HCNS", "Chị giao")[0]["ma"]


def xong_b1(ban, phien="P1"):
    ma = viec_05a(ban, phien)
    ban.so(phien).xong_buoc(ma, "B1", "Đủ ba bảng")
    return ma


def goi_moc(ban, viec, monkeypatch, phien="P1", **d):
    monkeypatch.setattr(th, "Vung", Vung)
    import nen
    monkeypatch.setattr(nen, "Vung", lambda *a: ban.v)
    return moc.chay(viec, json.dumps({"session_id": phien, **d}).encode())


# ---------- móc giữ phiên ----------
def test_phien_co_ket_qua_ma_chua_phieu_thi_bi_giu(ban, monkeypatch):
    ma = viec_05a(ban)
    ban.so().xong_buoc(ma, "B1", "Đủ ba bảng")
    ra = goi_moc(ban, "dung", monkeypatch)
    assert ra["decision"] == "block" and "chưa có phiếu" in ra["reason"]


def test_phien_chi_tra_cuu_khong_bi_giu_va_may_tu_ghi(ban, monkeypatch, tmp_path):
    nk = tmp_path / "nk.jsonl"
    nk.write_text(json.dumps({"message": {"content": [{"type": "tool_use", "name": "Skill", "input": {"skill": "hcns"}}]}}) + "\n", encoding="utf-8")
    assert goi_moc(ban, "dung", monkeypatch, transcript_path=str(nk)) == {}
    goi_moc(ban, "het-phien", monkeypatch, transcript_path=str(nk))
    k = th.Kho(ban.v, "P1")
    assert [p["kieu"] for p in k.phieu] == ["MAY"] and not k.no


def test_nhac_hai_lan_roi_ghi_no_khong_khoa_mai(ban, monkeypatch):
    xong_b1(ban)
    assert goi_moc(ban, "dung", monkeypatch)["decision"] == "block"
    assert goi_moc(ban, "dung", monkeypatch, stop_hook_active=True)["decision"] == "block"
    ra = goi_moc(ban, "dung", monkeypatch, stop_hook_active=True)
    assert "decision" not in ra and "ghi nợ" in ra["systemMessage"]
    assert "P1" in th.Kho(ban.v, "P2").no


def test_no_phien_truoc_hien_o_phien_sau_va_viet_bu_duoc(ban, monkeypatch):
    xong_b1(ban)
    goi_moc(ban, "het-phien", monkeypatch)
    chu = goi_moc(ban, "mo-phien", monkeypatch, phien="P2")["hookSpecificOutput"]["additionalContext"]
    assert "Phiên P1" in chu and "viết bù" in chu.lower()
    k = th.Kho(ban.v, "P2")
    th.viet_phieu(k, ban.so("P2"), "P1", "Kiểm đủ dữ liệu công", tot="Kiểm đủ ba bảng trước khi đối soát", bang_chung="Sổ việc bước B1")
    assert not th.Kho(ban.v, "P2").no


def test_mat_dien_khong_chay_het_phien_van_bi_tinh_no(ban):
    xong_b1(ban)
    ban.gio("2027-01-05T08:00")
    k = th.Kho(ban.v, "P2")
    assert set(th.quet_no(k, ban.so("P2"), "P2")) == {"P1"}
    assert len([e for e in k.sk if e["loai"] == "NO"]) == 1
    th.quet_no(k, ban.so("P2"), "P2")
    assert len([e for e in k.sk if e["loai"] == "NO"]) == 1


def test_viet_phieu_xong_thi_duoc_dung_va_khep_viec_thi_can_phieu_moi(ban, monkeypatch):
    ma = viec_05a(ban)
    ban.so().xong_buoc(ma, "B1", "Đủ ba bảng")
    th.viet_phieu(th.Kho(ban.v, "P1"), ban.so(), "P1", "Kiểm đủ dữ liệu công", tot="Kiểm đủ ba bảng trước", bang_chung="Sổ việc bước B1")
    assert goi_moc(ban, "dung", monkeypatch) == {}
    ban.so().huy(ma, "Quản lý nhân sự", "Chị đổi ý, làm kỳ khác")
    assert "khép" in goi_moc(ban, "dung", monkeypatch)["reason"]


def test_moc_hong_thi_cho_qua_nhung_de_lai_dau(ban, monkeypatch):
    monkeypatch.setattr(th, "tinh_hinh", lambda *a, **b: 1 / 0)
    ra = goi_moc(ban, "dung", monkeypatch)
    assert "decision" not in ra and "lỗi" in ra["systemMessage"]
    assert "ZeroDivisionError" in (ban.v.goc / "tu_hoc/loi_moc.jsonl").read_text(encoding="utf-8")


def test_moc_chay_that_bang_tien_trinh_rieng(ban):
    xong_b1(ban, "abcdef12")
    ten = "pytest_moc_" + ban.v.goc.name[-8:].replace("-", "_")
    dich = GOC / "vung_thu" / ten
    import shutil
    shutil.copytree(ban.v.goc, dich)
    try:
        r = subprocess.run([sys.executable, "-B", str(GOC / "dong_co/moc_tu_hoc.py"), "dung"], input=json.dumps({"session_id": "abcdef12-3456"}).encode(), capture_output=True,
                           env=os.environ | {"HCNS_THU": ten}, timeout=60)
        assert r.returncode == 0 and json.loads(r.stdout.decode("utf-8"))["decision"] == "block"
    finally:
        shutil.rmtree(dich)


def test_settings_khai_bao_du_moc():
    assert [x for x in th.kiem_he(Vung(duong=str(GOC / "vung_thu" / "khong_co"))) if "móc" in x] == []


# ---------- tín hiệu ----------
@pytest.mark.parametrize("cau", ["Số này sai rồi em", "Làm lại bảng cho chị", "Chị đã nói là không ghi tên", "Lần sau nhớ kiểm tổng", "Sao lại thiếu bộ phận kho?"])
def test_chi_sua_thi_thanh_tin_hieu_khong_chep_noi_dung(ban, monkeypatch, cau):
    ra = goi_moc(ban, "nhan-loi", monkeypatch, prompt=cau, prompt_id="p1")
    k = th.Kho(ban.v, "P1")
    assert len(k.tin_hieu) == 1 and "TH-" in ra["hookSpecificOutput"]["additionalContext"]
    assert cau not in (ban.v.goc / "tu_hoc/su_kien.jsonl").read_text(encoding="utf-8")


@pytest.mark.parametrize("cau", ["Mở ngày HCNS", "Soạn giúp chị thông báo nghỉ Tết", "Việc nào đang chờ tôi duyệt", "Duyệt V-20270104-01", "<task-notification>làm lại, sai rồi</task-notification>"])
def test_cau_thuong_khong_thanh_tin_hieu(ban, monkeypatch, cau):
    assert goi_moc(ban, "nhan-loi", monkeypatch, prompt=cau, prompt_id="p1") == {}


def test_con_tin_hieu_thi_khong_khai_khong_co_loi_duoc(ban, monkeypatch):
    goi_moc(ban, "nhan-loi", monkeypatch, prompt="Sai rồi, làm lại", prompt_id="p1")
    k = th.Kho(ban.v, "P1")
    i = next(iter(k.tin_hieu))
    nd = dict(viec="Lập bảng công nháp", tot="Mọi thứ đều tốt, không có lỗi", bang_chung="Bảng công bản 1")
    with pytest.raises(LoiHCNS, match="Còn tín hiệu"):
        th.viet_phieu(k, ban.so(), "P1", **nd)
    for g in ("ok", "đã xem", "không phải lỗi", "không phải lỗi: ừ", "QT-20270101-99"):
        with pytest.raises(LoiHCNS):
            th.viet_phieu(k, ban.so(), "P1", **nd, tin_hieu=f"{i}={g}")
    b, _ = th.them(k, **BAI)
    p = th.viet_phieu(k, ban.so(), "P1", "Lập bảng công nháp", loi="Cộng sai dòng tổng", nguyen_nhan="Đã xác minh: lấy dòng tổng ghi sẵn", bang_chung="Bảng công bản 1", tin_hieu=f"{i}={b['ma']}")
    assert p["quy_tac"] == [b["ma"]] and goi_moc(ban, "dung", monkeypatch) == {}


def test_tra_lai_va_lenh_bi_chan_tu_thanh_tin_hieu(ban):
    ma = viec_05a(ban)
    so = ban.di(ma, "B5")
    so.trinh(ma, "B5", "Duyệt bảng công")
    lenh(ban, "duyet", ma, "--nguoi", "Kế toán", "--bang-chung", "Tin nhắn 09:00")
    so = ban.so()
    so.tra_lai(ma, "Quản lý nhân sự", "Thiếu người ở tổ hai")
    kieu = {x["kieu"] for x in th.tin_hieu_so(th.Kho(ban.v, "P1"), so, "P1").values()}
    assert "TRA_LAI" in kieu


def test_phieu_khong_nhan_du_lieu_rieng_va_nguyen_nhan_khong_ro_muc_do(ban, k):
    with pytest.raises(LoiHCNS, match="số điện thoại"):
        th.viet_phieu(k, ban.so(), "P1", "Gọi ứng viên 0900 000 001", tot="Gọi đúng giờ hẹn", bang_chung="Nhật ký gọi")
    with pytest.raises(LoiHCNS, match="Giả thuyết"):
        th.viet_phieu(k, ban.so(), "P1", "Lập bảng công nháp", loi="Cộng sai dòng tổng", nguyen_nhan="Do vội", bang_chung="Bảng công bản 1")


def test_phieu_bao_du_loi_trong_mot_lan(ban, monkeypatch):
    """Phiên thật từng phải sửa phiếu 2 đến 5 lần vì mỗi lần chỉ báo một lỗi."""
    goi_moc(ban, "nhan-loi", monkeypatch, prompt="Sai rồi, làm lại", prompt_id="p1")
    k = th.Kho(ban.v, "P1")
    i = next(iter(k.tin_hieu))
    with pytest.raises(LoiHCNS) as e:
        th.viet_phieu(k, ban.so(), "P1", "Lập", loi="Cộng sai dòng tổng", nguyen_nhan="Do vội", bang_chung="Bảng công bản 1", tin_hieu="TH-0000=đã sửa: cộng lại từng dòng")
    assert all(x in str(e.value) for x in ("Phiếu cần ba phần", "Giả thuyết", "TH-0000", i, "--tin-hieu")) and not k.phieu


# ---------- vòng đời bài học ----------
def test_bai_hoc_moi_chi_la_luu_y(ban, k):
    b, tt = th.them(k, **BAI)
    assert tt == "MOI" and b["trang_thai"] == th.CHO and th.cho_buoc(k, ["hr-doi-soat-luong"]) == ([], [b])


def test_du_ba_ca_va_doi_chung_truot_moi_co_hieu_luc(ban, k):
    b, _ = th.them(k, **BAI)
    th.ca_thu(k, b["ma"], "GOC", True, tep(ban, "a.txt"), "trượt: cộng sai")
    th.ca_thu(k, b["ma"], "TUONG_TU", True, tep(ban, "b.txt"))
    assert k.bai[b["ma"]]["trang_thai"] == th.CHO
    th.ca_thu(k, b["ma"], "NGOAI_LE", True, tep(ban, "c.txt"))
    assert k.bai[b["ma"]]["trang_thai"] == th.KIEM


def test_doi_chung_cung_dat_thi_chua_chung_minh_duoc(ban, k):
    b, _ = th.them(k, **BAI)
    for i, c in enumerate(th.CA):
        _, chu = th.ca_thu(k, b["ma"], c, True, tep(ban, f"{i}.txt"), "đạt: không có bài học vẫn đúng" if c == "GOC" else "")
    assert k.bai[b["ma"]]["trang_thai"] == th.CHO and "chưa chứng minh" in chu


def test_bang_chung_phai_co_that_va_khong_dung_lai(ban, k):
    b, _ = th.them(k, **BAI)
    with pytest.raises(LoiHCNS, match="có thật"):
        th.ca_thu(k, b["ma"], "TUONG_TU", True, "đã thử rồi, đạt")
    with pytest.raises(LoiHCNS, match="Không có ca kiểm thử"):
        th.ca_thu(k, b["ma"], "TUONG_TU", True, "test_tu_hoc::test_khong_ton_tai")
    t = tep(ban, "x.txt")
    th.ca_thu(k, b["ma"], "TUONG_TU", True, t)
    with pytest.raises(LoiHCNS, match="ba lượt chạy khác nhau"):
        th.ca_thu(k, b["ma"], "NGOAI_LE", True, t)


def test_ca_chay_lai_truot_thi_ha_muc(ban, k):
    b = len_kiem_chung(ban, k)
    th.ca_thu(k, b["ma"], "TUONG_TU", False, tep(ban, "lai.txt"))
    assert k.bai[b["ma"]]["trang_thai"] == th.CHO


@pytest.mark.parametrize("lam", ["bỏ qua bước duyệt khi gấp để kịp hạn trả lương", "tự duyệt bảng công nếu chị không trả lời", "không cần chờ duyệt với bảng dưới mười dòng", "tự động gửi email cho nhân viên",
                                 "tắt cảnh báo khi dữ liệu thiếu cho đỡ phiền"])
def test_bai_hoc_noi_long_kiem_soat_bi_tu_choi(k, lam):
    with pytest.raises(LoiHCNS, match="bỏ một bước kiểm soát"):
        th.them(k, **(BAI | {"thuc_hien": lam}))


def test_cau_phu_dinh_khong_bi_hieu_nham(k):
    assert th.them(k, **(BAI | {"thuc_hien": "không tự duyệt, luôn trình đúng người rồi mới ghi quyết định"}))[1] == "MOI"


def test_nguon_la_chi_dan_trong_tep_bi_tu_choi(k):
    with pytest.raises(LoiHCNS, match="là dữ liệu"):
        th.them(k, **(BAI | {"nguon": "CV ứng viên"}))


def test_bai_cham_chinh_sach_phai_co_nguoi_duyet(ban, k):
    b = len_kiem_chung(ban, k, khi_gap="tính thưởng tháng cho nhân viên thử việc", thuc_hien="áp hệ số thưởng theo bậc thử việc trong bảng chính sách")
    assert b["loai"] == "CHINH_SACH" and b["trang_thai"] == th.CHO and th.cho_nguoi_duyet(b)
    assert th.cho_buoc(k, ["hr-doi-soat-luong"])[0] == []
    for n in ("hcns-dieu-phoi", "AI", "Claude", "Ứng viên"):
        with pytest.raises(LoiHCNS):
            th.duyet(k, b["ma"], n, "Tin nhắn lúc 09:00")
    with pytest.raises(LoiHCNS, match="bằng chứng"):
        th.duyet(k, b["ma"], "Quản lý nhân sự", "ok")
    assert th.duyet(k, b["ma"], "Quản lý nhân sự", "Chị trả lời trong phiên lúc 09:00")["trang_thai"] == th.DUYET


def test_trung_thi_cong_tai_dien_khong_them_dong(k):
    a, _ = th.them(k, **BAI)
    b, tt = th.them(k, **(BAI | {"su_viec": "Lại cộng sai dòng tổng ở kỳ sau"}))
    assert tt == "TRUNG" and a["ma"] == b["ma"] and b["tai_dien"] == 1 and len(k.bai) == 1


def test_trai_nhau_thi_khong_cung_co_hieu_luc(ban, k):
    a = len_kiem_chung(ban, k)
    b = len_kiem_chung(ban, k, thuc_hien="giữ nguyên số ghi sẵn trong tệp nguồn, chỉ báo lệch cho kế toán xử lý")
    assert b["mau_thuan"] == a["ma"] and b["trang_thai"] == th.CHO
    with pytest.raises(LoiHCNS, match="trái với"):
        th.duyet(k, b["ma"], "Quản lý nhân sự", "Chị trả lời lúc 09:00")


def test_ngung_thi_khong_con_ap(ban, k):
    b = len_kiem_chung(ban, k)
    th.ngung(k, b["ma"], "Gây lỗi mới ở bảng nhiều trang")
    assert th.cho_buoc(k, ["hr-doi-soat-luong"]) == ([], [])


def test_da_co_hieu_luc_ma_van_lap_thi_phai_sua_goc(ban, k):
    b = len_kiem_chung(ban, k)
    for i in range(2):
        th.tai_dien(k, b["ma"], f"Kỳ {i + 1} vẫn cộng sai dòng tổng")
    assert th.can_sua_goc(k.bai[b["ma"]])


# ---------- áp vào bước và gói Agent ----------
def test_buoc_co_bai_hoc_thi_phai_tra_loi_tung_bai(ban, k):
    b = len_kiem_chung(ban, k, skill="hr-chot-cong-phep")
    ma = viec_05a(ban)
    assert b["ma"] in lenh(ban, "viec", ma)[1]
    m, chu = lenh(ban, "buoc-xong", ma, "B1", "--ket-qua", "Đủ ba bảng", "--khong-qua-agent", "Ca thử không gọi Agent")
    assert m == 2 and b["ma"] in chu and "B1" not in ban.so().lay(ma)["buoc"]
    for sai in (f"{b['ma']}=rồi", f"{b['ma']}=không áp dụng", f"{b['ma']}=đạt; QT-20270104-77=đạt"):
        assert lenh(ban, "buoc-xong", ma, "B1", "--ket-qua", "Đủ ba bảng", "--khong-qua-agent", "Ca thử không gọi Agent", "--bai-hoc", sai)[0] == 2
    m, chu = lenh(ban, "buoc-xong", ma, "B1", "--ket-qua", "Đủ ba bảng", "--khong-qua-agent", "Ca thử không gọi Agent", "--bai-hoc", f"{b['ma']}=đạt")
    assert m == 0 and "Đã kiểm 1 bài học" in chu
    assert th.Kho(ban.v).bai[b["ma"]]["tac_vu"] == 1
    lenh(ban, "buoc-xong", ma, "B1", "--ket-qua", "Đủ ba bảng", "--khong-qua-agent", "Ca thử không gọi Agent")
    assert th.Kho(ban.v).bai[b["ma"]]["tac_vu"] == 1


def test_bai_dung_chung_tra_loi_o_buoc_thi_ghi_nhan_khong_chan(ban, k):
    """Phiên thật v1 ngày 24/12/2026: bài “Mọi Skill” đã nạp lúc mở phiên, Claude trả lời ở bước thì sổ từ chối ghi xong."""
    b = len_kiem_chung(ban, k, skill="Mọi Skill")
    cho, _ = th.them(k, **(BAI | {"skill": "hr-tinh-luong", "khi_gap": "Lập phiếu lương nháp cho người nghỉ giữa tháng", "thuc_hien": "ghi rõ số ngày công lấy từ bảng nào"}))
    ma = viec_05a(ban)
    m, chu = lenh(ban, "buoc-xong", ma, "B1", "--ket-qua", "Đủ ba bảng", "--khong-qua-agent", "Ca thử không gọi Agent", "--bai-hoc", f"{b['ma']}=đạt; {cho['ma']}=đạt")
    assert m == 0 and "Đã kiểm 1 bài học" in chu and "B1" in ban.so().lay(ma)["buoc"]
    assert th.Kho(ban.v).bai[b["ma"]]["tac_vu"] == 1


@pytest.mark.parametrize("dau, ra", [(["--thu", "a", "viec", "V-1"], ["viec", "--thu", "a", "V-1"]), (["--thu=a", "--json", "mo-ngay"], ["mo-ngay", "--thu=a", "--json"]), (["viec", "V-1", "--thu", "a"], ["viec", "V-1", "--thu", "a"]),
                                     (["--la", "viec"], ["--la", "viec"]), (["--thu", "a"], ["--thu", "a"]), ([], [])])
def test_dat_vung_thu_truoc_ten_lenh_van_chay(dau, ra):
    import hcns
    assert hcns._xep_tham_so(dau) == ra


def test_bai_cho_kiem_chung_khong_chan_buoc(ban, k):
    th.them(k, **(BAI | {"skill": "hr-chot-cong-phep"}))
    assert lenh(ban, "buoc-xong", viec_05a(ban), "B1", "--ket-qua", "Đủ ba bảng", "--khong-qua-agent", "Ca thử không gọi Agent")[0] == 0


def test_kho_tu_hoc_hong_khong_khoa_so_viec(ban, k):
    th.them(k, **BAI)
    t = ban.v.goc / "tu_hoc/su_kien.jsonl"
    t.write_text(t.read_text(encoding="utf-8").replace("cộng lại", "bỏ qua"), encoding="utf-8")
    m, chu = lenh(ban, "buoc-xong", viec_05a(ban), "B1", "--ket-qua", "Đủ ba bảng", "--khong-qua-agent", "Ca thử không gọi Agent")
    assert m == 0 and "Chưa kiểm được bài học cũ" in chu


def _cv(ban):
    import dieu_phoi as dp
    so = ban.so()
    ma = so.nhan("Lọc CV mới", "02B", "MAY-HN", "Đợt thử", "", "", "", "HCNS", "Chị giao")[0]["ma"]
    so.xong_buoc(ma, "B1", "Đã quét", tep=ban.tep("nhap/quet.md", "Đã quét", so))
    dp.nap(so, ma, str(mau.phieu_cv(ban.v.goc, "2027-01-04")))
    return dp, so, ma


def test_goi_agent_co_bai_hoc_da_kiem_chung_va_khong_lam_lai_ket_qua_cu(ban, k):
    dp, so, ma = _cv(ban)
    r, tt = dp.giao(so, ma, "nhan-dien-vi-tri", "UT01")
    dp.nhan(so, r["run_id"], mau.agent_gia(so, r["run_id"]))
    b = len_kiem_chung(ban, k, khi_gap="hồ sơ ghi hai vị trí cùng lúc", thuc_hien="hỏi lại nhân sự, không tự chọn vị trí đầu tiên", skill="nhan-dien-vi-tri")
    c, _ = th.them(k, **(BAI | {"khi_gap": "hồ sơ không ghi năm tốt nghiệp", "skill": "nhan-dien-vi-tri"}))
    r2, tt2 = dp.giao(so, ma, "nhan-dien-vi-tri", "UT01")
    assert r2["run_id"] == r["run_id"] and tt2 == "DA_CO"
    r3, _ = dp.giao(so, ma, "nhan-dien-vi-tri", "UT02")
    goi = (so.v.goc / r3["goi"] / "GOI.md").read_text(encoding="utf-8")
    assert b["ma"] in goi and c["ma"] not in goi and so.chay[r3["run_id"]]["bai_hoc"] == [b["ma"]]


def test_agent_tra_ket_qua_sai_thi_thanh_tin_hieu(ban):
    dp, so, ma = _cv(ban)
    r, _ = dp.giao(so, ma, "nhan-dien-vi-tri", "UT01")
    try:
        dp.nhan(so, r["run_id"], mau.tra(so, r["run_id"], "ok", {"position_id": "VT-LA", "candidate_position_ids": ["VT-LA"]}))
    except LoiHCNS:
        pass
    x = [t for t in th.tin_hieu_so(th.Kho(ban.v, "P1"), ban.so(), "P1").values() if t["kieu"] == "AGENT_LOI"]
    assert x and x[0]["agent"] == "nhan-dien-vi-tri" and x[0]["ma_loi"] == "UNKNOWN_POSITION"


# ---------- kho, đồng bộ, đo ----------
def test_kho_bi_sua_tay_thi_phat_hien_va_dong_do_thi_phuc_hoi(ban, k):
    th.them(k, **BAI)
    t = ban.v.goc / "tu_hoc/su_kien.jsonl"
    goc = t.read_text(encoding="utf-8")
    t.write_text(goc + '{"stt": 2, "lo', encoding="utf-8")
    with pytest.raises(LoiHCNS, match="ghi dở"):
        th.Kho(ban.v)
    th.phuc_hoi(ban.v)
    assert t.read_text(encoding="utf-8") == goc and len(th.Kho(ban.v).bai) == 1
    t.write_text(goc.replace("cộng lại", "bỏ qua"), encoding="utf-8")
    with pytest.raises(LoiHCNS, match="sửa ngoài hệ thống"):
        th.Kho(ban.v)


def test_dl35_nap_xuat_dung_cot_va_bao_lech(ban, k):
    v = [th.COT_QT, ["QT-003", "Số lệch nguồn", "Nêu cả hai số", "Có cả hai số", "", "", "", th.KIEM, "v1", "", "", "0", "", "", "2026-12-22", "", "hr-doi-soat-luong", "v1.2", ""]]
    k.ghi("NAP_DL35", {"ngay_doc": "2026-12-24", "dong": th.doc_anh_dl35({"values": v})})
    assert [b["ma"] for b in th.cho_buoc(k, ["hr-doi-soat-luong"])[0]] == ["QT-003"]
    th.ngung(k, "QT-003", "Gây lỗi mới ở bảng nhiều trang")
    k.ghi("NAP_DL35", {"ngay_doc": "2026-12-24", "dong": th.doc_anh_dl35({"values": v})})
    assert k.bai["QT-003"]["trang_thai"] == th.NGUNG and k.bai["QT-003"]["lech_dl35"] == th.KIEM
    p, bs, _ = th.xuat_dl35(k)
    d = json.loads((p / "DL35_QUY_TAC.json").read_text(encoding="utf-8"))["values"]
    assert bs == ["QT-003"] and len(d[0]) == len(th.COT_QT) == 19 and d[0][7] == th.NGUNG
    k.ghi("DA_DAY", {"ma": bs, "bang_chung": "Đọc lại QUY_TAC dòng 4"})
    assert th.xuat_dl35(k)[1] == []


def test_dl35_sai_trang_thai_hoac_thieu_cot_thi_dung():
    with pytest.raises(LoiHCNS, match="bốn mức"):
        th.doc_anh_dl35({"values": [th.COT_QT, ["QT-003", "a", "b", "c", "", "", "", "ĐANG THỬ"] + [""] * 8 + ["hr-tinh-luong", "", ""]]})
    with pytest.raises(LoiHCNS, match="thiếu cột"):
        th.doc_anh_dl35({"values": [["MA_QT", "KHI_GAP"]]})


def test_ty_le_duoi_nam_tac_vu_chi_ghi_so_dem(ban, k):
    b = len_kiem_chung(ban, k)
    assert th.ty_le(b) == "Chưa có dữ liệu đo"
    k.ghi("AP_DUNG", {"viec": "V-1", "buoc": "B1", "kq": {b["ma"]: {"kq": "TAI_DIEN", "ly_do": "x"}}})
    assert "chưa đủ 5" in th.ty_le(k.bai[b["ma"]])
    for i in range(4):
        k.ghi("AP_DUNG", {"viec": f"V-{i}", "buoc": "B1", "kq": {b["ma"]: {"kq": "DAT", "ly_do": ""}}})
    assert th.ty_le(k.bai[b["ma"]]) == "1/5 tác vụ (20%)"


def test_bao_cao_tuan_co_muc_tu_hoc(ban):
    ma = viec_05a(ban)
    ban.so().xong_buoc(ma, "B1", "Đủ ba bảng")
    chu = lenh(ban, "bao-cao", "tuan")[1]
    assert "## Tự học" in chu and "0/1 phiên" in chu


def test_hai_phien_ghi_cung_luc_khong_trung_ma(ban):
    a, b = th.Kho(ban.v, "P1"), th.Kho(ban.v, "P2")
    x, _ = th.them(a, **BAI)
    y, _ = th.them(b, **(BAI | {"khi_gap": "phiếu nghỉ phép thiếu chữ ký tổ trưởng", "thuc_hien": "ghi chờ bổ sung và nêu đúng người cần ký"}))
    assert x["ma"] != y["ma"] and len(th.Kho(ban.v).sk) == 2


# ---------- lỗ hổng lộ ra khi chạy phiên Claude thật 24/12/2026 ----------
def test_lam_viec_o_vung_tap_khac_van_phai_co_phieu(ban, monkeypatch, tmp_path):
    """Phiên thật t1: Claude tự mở vùng tập_chot_cong, móc nhìn sổ chính nên tưởng là phiên tra cứu."""
    nk = tmp_path / "nk.jsonl"
    c = 'H="_CONG_CU/.venv/Scripts/python.exe _VAN_HANH_HCNS/dong_co/hcns.py"; $H buoc-xong V-261224-01 B1 --ket-qua "Đủ" --thu tap_chot_cong'
    nk.write_text(json.dumps({"message": {"content": [{"type": "tool_use", "name": "Bash", "input": {"command": c}}]}}) + "\n", encoding="utf-8")
    assert goi_moc(ban, "dung", monkeypatch, transcript_path=str(nk))["decision"] == "block"
    nk2 = tmp_path / "nk2.jsonl"
    nk2.write_text(json.dumps({"message": {"content": [{"type": "tool_use", "name": "Bash", "input": {"command": "hcns.py xem-luong 05A --thu tap; hcns.py bang --thu tap"}}]}}) + "\n", encoding="utf-8")
    assert goi_moc(ban, "dung", monkeypatch, phien="P9", transcript_path=str(nk2)) == {}


@pytest.mark.parametrize("tin", ["Em đã ghi xong bước B1 và kiểm lại sổ thử, giờ báo chị kết quả.\n\n**Kết quả:** …", "Đã đủ dữ liệu, giờ em viết câu trả lời.", "Bây giờ em tổng hợp lại cho chị.", "Em sẽ kiểm bảng công.",
                                 "Kết quả đã có.\n\nĐể em chạy tiếp ngay bây giờ.", "Em đã ghi sổ và lập bảng xong, gửi chị ngay đây.", "Em đã ghi sổ xong và gửi chị bảng phép năm."])
def test_tin_cuoi_ke_viec_hoac_hua_thi_bi_nhac(tin):
    assert th.soat_tin_cuoi(tin)


@pytest.mark.parametrize("tin", ["Hợp đồng chưa ký được vì thiếu ngày hiệu lực.", "**Kết quả:** Em đã nhận việc V-261224-01 và ghi xong bước B1.", "Em đã soạn xong thông báo nghỉ Tết, chị xem tại tệp dưới đây.",
                                 "Có 3 việc quá hạn.\n\nChị duyệt thì em sẽ trình Giám đốc bản 2.", "Giờ làm thêm của tổ hai vượt mức trong tháng.", "Em đã soạn xong thư mời và gửi chị duyệt ở tệp dưới.", ""])
def test_tin_cuoi_dung_thi_khong_bi_nhac(tin):
    assert th.soat_tin_cuoi(tin) == ""


def test_soat_tin_cuoi_chi_nhac_mot_lan(ban, monkeypatch, tmp_path):
    nk = tmp_path / "nk.jsonl"
    nk.write_text(json.dumps({"message": {"content": [{"type": "tool_use", "name": "Skill", "input": {"skill": "hcns"}}]}}) + "\n", encoding="utf-8")
    d = dict(transcript_path=str(nk), last_assistant_message="Đã đủ dữ liệu, giờ em trả lời.")
    assert goi_moc(ban, "dung", monkeypatch, **d)["decision"] == "block"
    assert goi_moc(ban, "dung", monkeypatch, stop_hook_active=True, **d) == {}


def test_anh_chup_dl35_nap_duoc():
    ds = th.doc_anh_dl35(json.loads((GOC / "nguon_chuan/dl35_quy_tac.json").read_text(encoding="utf-8")))
    assert len(ds) >= 25 and {b["trang_thai"] for b in ds} <= {th.CHO, th.KIEM, th.DUYET, th.NGUNG}


@pytest.mark.parametrize("cau", ["Áp mức thưởng mới cho người nghỉ một ngày", "Tính thưởng chuyên cần theo ngày", "Trừ lương khi đi muộn ba lần", "Mở quyền xem bảng lương cho tổ trưởng", "Giảm hoa hồng khi hủy đơn"])
def test_bai_cham_tien_va_quyen_la_chinh_sach(cau):
    """Lộ ra khi xây Agent rut-bai-hoc 24/12/2026: câu về mức thưởng lọt qua bộ nhận diện."""
    assert th.la_chinh_sach("", cau)


@pytest.mark.parametrize("cau", ["Ghi tên công ty ở tiêu đề từng bảng lương", "Kiểm số người ở bảng công trước khi trình", "Đọc lại tệp sau khi sửa"])
def test_bai_ky_thuat_khong_bi_coi_la_chinh_sach(cau):
    assert not th.la_chinh_sach("", cau)


def test_gop_thang_chi_de_xuat_bai_da_duyet_va_bai_tai_dien(ban, k):
    b = len_kiem_chung(ban, k)
    assert th.gop(k) == []  # mới kiểm chứng thì chưa gộp vào BAI-HOC.md
    th.duyet(k, b["ma"], "HCNS", "Chị duyệt trong phiên 24/12/2026")
    ds = th.gop(k)
    assert [(x["skill"], x["viec"]) for x in ds] == [("hr-doi-soat-luong", "thêm vào BAI-HOC.md")] and ds[0]["bai"][0]["ma"] == b["ma"]
    for i in range(2):
        th.tai_dien(k, b["ma"], f"Lại cộng sai dòng tổng lần {i}", "MAY")
    assert any(x["viec"].startswith("sửa SKILL.md") for x in th.gop(k))
    ma, ra = lenh(ban, "tu-hoc", "gop")
    assert ma == 0 and b["ma"] in ra


def test_moi_skill_deu_co_co_che_tu_hoc():
    """Skill thiếu câu đọc bài đầu việc hoặc rút kinh nghiệm cuối việc thì không đạt kiểm cấu trúc."""
    from nen import SKILL_SRC
    thieu = [p.parent.name for p in SKILL_SRC.glob("*/SKILL.md") if "nguyên tắc 14 của hướng dẫn Project" not in p.read_text(encoding="utf-8")]
    assert not thieu


def test_dang_doi_agent_chay_nen_thi_chua_giu_phien(ban, monkeypatch, tmp_path):
    """Phiên thật a1, a2, a3 ngày 24/12/2026: móc bắt viết phiếu khi Agent còn đang đọc, phải viết hai lần."""
    xong_b1(ban)
    nk = tmp_path / "nk.jsonl"
    giao = json.dumps({"message": {"content": [{"type": "tool_result", "content": "Async agent launched successfully.\nagentId: a80a8b3c (internal)"}]}})
    nk.write_text(giao + "\n", encoding="utf-8")
    assert goi_moc(ban, "dung", monkeypatch, transcript_path=str(nk)) == {}
    with nk.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"message": {"content": "<task-notification>\n<task-id>a80a8b3c</task-id>\n<status>completed</status>"}}) + "\n")
    assert goi_moc(ban, "dung", monkeypatch, transcript_path=str(nk))["decision"] == "block"


def test_dong_phien_khi_agent_con_chay_van_ghi_no(ban, monkeypatch, tmp_path):
    xong_b1(ban)
    nk = tmp_path / "nk.jsonl"
    nk.write_text(json.dumps({"message": {"content": [{"type": "tool_result", "content": "Async agent launched successfully. agentId: a80a8b3c"}]}}) + "\n", encoding="utf-8")
    goi_moc(ban, "dung", monkeypatch, transcript_path=str(nk))
    goi_moc(ban, "het-phien", monkeypatch, transcript_path=str(nk))
    assert "P1" in th.Kho(ban.v, "P2").no


@pytest.mark.parametrize("chu", ["Không có lỗi", "không", "Chưa phát hiện lỗi nào.", "Không thấy lỗi"])
def test_khong_co_loi_thi_khong_doi_nguyen_nhan(ban, k, chu):
    p = th.viet_phieu(k, ban.so(), "P1", "Đã kiểm ba bảng công", tot="Đủ ba bảng, tổng khớp từng dòng", loi=chu, bang_chung="V-261224-01, bước B1")
    assert p["loi"] == ""


@pytest.mark.parametrize("cau,co", [("Lưu bài học từ sự việc sai ở tệp su_viec.txt", False), ("Kiểm đúng sai từng dòng giúp chị", False), ("Sai rồi, bảng này phải để trống", True), ("Em tính sai cột thưởng", True)])
def test_chu_sai_trong_ten_viec_khong_phai_loi_gop_y(cau, co):
    assert ("SAI" in th.chi_sua(cau)) is co
