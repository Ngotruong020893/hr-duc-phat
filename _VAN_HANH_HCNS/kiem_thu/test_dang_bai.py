import re

import pytest

import chan_quyen
import dang_bai as db
from nen import GOC, LoiHCNS

XUONG = GOC.parent
BANG = """| Vị trí | Công ty | Nơi làm | Hồ sơ | Hạn nhận hồ sơ | Trạng thái | Người xác nhận | Ngày xác nhận |
|---|---|---|---|---|---|---|---|
| Nhân viên Kinh doanh Máy | Máy Đức Phát | Hà Nội | X | Chưa báo | {tt} | HR | {ngay} |
"""


def bai(ma="T1", nhom="2. Chuyện nghề", chu="Hai hũ cùng dung tích, hai cỡ nắp khác nhau.", tt="Sẵn sàng trình duyệt", dv="Máy Đức Phát", anh="Chưa có"):
    return f"# {ma} | Bài thử\n\n## Bản đăng Facebook\n\n{chu}\n\n## Phiếu cho HR\n\n| Mục | Nội dung |\n|---|---|\n| Trạng thái | {tt} |\n| Đơn vị | {dv} |\n| Nhóm bài | {nhom} |\n| Ảnh chính, ảnh phụ | {anh} |\n"


TUYEN = dict(nhom="1. Vị trí đang tuyển", chu="Máy Đức Phát đang tuyển Nhân viên Kinh doanh Máy, làm tại Hà Nội.\nGửi CV về thu@example.test")


def duyet(ban, chu, gio, luong="02F", nguoi_cp=None):
    so = ban.so()
    dv = "CHUNG" if luong == "02F" else "MAY-HN"
    ma = so.nhan("Bài Page thử", luong, dv, "PAGE-1")[0]["ma"]
    soan, nd, cp, _ = db.BUOC[luong]
    if luong == "02A":
        ban.di(ma, dung_o="B4")
        so = ban.so()
        if so.lay(ma)["buoc"].get("B3", {}).get("tt") != "XONG":
            raise AssertionError("chưa duyệt tiêu chí")
    t = ban.tep("nhap/bai.md", chu, so)
    so.xong_buoc(ma, soan, "Đã soạn", tep=t)
    for b, n, q in ((nd, "HCNS", "Đồng ý"), (cp, nguoi_cp or ("HCNS" if luong == "02F" else "Giám đốc"), gio)):
        so.trinh(ma, b, "Duyệt", tep=t)
        so.duyet(ma, n, "Tin nhắn thử 08:00", q)
    return ma


class Dem(db.FacebookThu):
    lan, loi = 0, None

    def dang(self, chu, luc):
        self.lan += 1
        if self.loi:
            raise self.loi
        return super().dang(chu, luc)


def test_hen_roi_doi_chieu(ban):
    ma = duyet(ban, bai(), "Cho đăng T1 lúc 19:30 ngày 05/01/2027")
    so = ban.so()
    fb = Dem(so)
    ds = db.gui(so, ma, fb)[1]
    assert ds[0]["ghi"]["tt"] == "DA_HEN" and "B4" not in so.lay(ma)["buoc"]
    db.gui(so, ma, fb)
    assert fb.lan == 1
    ban.gio("2027-01-05T19:31")
    db.doi_chieu(so, ma, fb)
    assert so.lay(ma)["buoc"]["B4"]["tt"] == "XONG" and "example.test" in so.lay(ma)["buoc"]["B4"]["bang_chung"]


def test_chua_cho_phep_thi_khong_dang(ban):
    so = ban.so()
    ma = so.nhan("Viết bài Page thử", "02F", "CHUNG", "P")[0]["ma"]
    t = ban.tep("nhap/b.md", bai(), so)
    so.xong_buoc(ma, "B1", "Xong", tep=t)
    so.trinh(ma, "B2", "Duyệt nội dung")
    so.duyet(ma, "HCNS", "Tin nhắn thử")
    with pytest.raises(LoiHCNS, match="chưa cho phép đăng"):
        db.gui(so, ma, Dem(so))


def test_khong_co_gio_thi_dung(ban):
    ma = duyet(ban, bai(), "Đồng ý")
    with pytest.raises(LoiHCNS, match="chưa ghi giờ"):
        db.ke_hoach(ban.so(), ma)


@pytest.mark.parametrize("sua, mong", [
    (dict(tt="Chờ dữ liệu"), "trạng thái"), (dict(anh="IMG_1.jpg"), "có ảnh"), (dict(chu="Gửi CV cho mình nhé"), "nộp hồ sơ"), (TUYEN, "Mở đợt"),
    (dict(nhom="8. Pháp luật lao động"), "số hiệu"), (dict(chu="Xem mã VT08 nhé"), "Mã dữ liệu")])
def test_chan_bai_khong_dat(ban, sua, mong):
    ma = duyet(ban, bai(**sua), "T1 lúc 19:30 05/01/2027")
    so = ban.so()
    fb = Dem(so)
    ds = db.gui(so, ma, fb)[1]
    assert fb.lan == 0 and any(mong in x for x in ds[0]["loi"]), ds[0]["loi"]


@pytest.mark.parametrize("tt, ngay, dat", [("ĐANG TUYỂN", "30/12/2026", True), ("ĐANG TUYỂN", "01/12/2026", False), ("ĐÃ ĐÓNG", "30/12/2026", False)])
def test_tin_tuyen(ban, tt, ngay, dat):
    ban.tep("DOT_TUYEN_DANG_MO.md", BANG.format(tt=tt, ngay=ngay))
    ma = duyet(ban, bai(**TUYEN), "T1 lúc 19:30 05/01/2027", "02A")
    so = ban.so()
    fb = Dem(so)
    ds = db.gui(so, ma, fb)[1]
    assert (fb.lan == 1) is dat and bool(ds[0]["loi"]) is not dat, ds[0]["loi"]


def test_hcns_khong_cho_phep_dang_tin_tuyen(ban):
    with pytest.raises(LoiHCNS, match="Vượt quyền"):
        duyet(ban, bai(**TUYEN), "T1 lúc 19:30 05/01/2027", "02A", nguoi_cp="HCNS")


def test_mat_mang_khong_dang_hai_lan(ban):
    ma = duyet(ban, bai(), "T1 lúc 19:30 05/01/2027")
    so = ban.so()
    fb = Dem(so)
    fb.loi = db.ChuaRo("mất mạng")
    assert db.gui(so, ma, fb)[1][0]["ghi"]["tt"] == "DANG_GUI"
    fb.loi = None
    db.FacebookThu.dang(fb, "Hai hũ cùng dung tích, hai cỡ nắp khác nhau.", db.doc_gio("T1 lúc 19:30 05/01/2027", "T1"))  # thật ra Facebook đã nhận
    db.gui(so, ma, fb)
    assert fb.lan == 1
    ban.gio("2027-01-04T08:20")
    assert db.doi_chieu(so, ma, fb)[1][0]["ghi"]["tt"] == "DA_HEN" and fb.lan == 1


def test_huy_lich(ban):
    ma = duyet(ban, bai(), "T1 lúc 19:30 05/01/2027")
    so = ban.so()
    fb = Dem(so)
    db.gui(so, ma, fb)
    db.huy(so, ma, "T1", fb)
    assert not fb.gan_day() and "hủy" in db.gui(so, ma, fb)[1][0]["loi"][0] and fb.lan == 1


def test_lam_lai_thi_het_phep(ban):
    ma = duyet(ban, bai(), "T1 lúc 19:30 05/01/2027")
    so = ban.so()
    so.lam_lai(ma, "B1", "Sửa câu")
    with pytest.raises(LoiHCNS, match="chưa đủ hai quyết định"):
        db.ke_hoach(so, ma)


def test_qua_gio_va_trung_viec(ban):
    ma = duyet(ban, bai(), "T1 lúc 07:00 04/01/2027")
    so = ban.so()
    fb = Dem(so)
    ds = db.gui(so, ma, fb)[1]
    assert ds[0]["ghi"]["tt"] == "DA_DANG" and fb.lan == 1
    ban.gio("2027-01-04T12:00")
    m2 = so.nhan("Bài khác", "02F", "CHUNG", "PAGE-2", khac_viec="đăng lại")[0]["ma"]
    t = ban.tep("nhap/bai2.md", bai(ma="T9"), so)
    so.xong_buoc(m2, "B1", "Xong", tep=t)
    for b, q in (("B2", "Đồng ý"), ("B3", "T9 lúc 11:30 04/01/2027")):
        so.trinh(m2, b, "Duyệt")
        so.duyet(m2, "HCNS", "Tin nhắn thử", q)
    assert "nguyên chữ" in db.gui(so, m2, fb)[1][0]["loi"][0] and fb.lan == 1 and "B4" not in so.lay(m2)["buoc"]


def test_page_that_can_cong_tac(ban, monkeypatch):
    monkeypatch.setattr(ban.v, "thu", False)
    monkeypatch.setattr(db, "cau_hinh", lambda: {"bat": False, "nguoi_quyet": "", "bang_chung": ""})
    with pytest.raises(LoiHCNS, match="đang tắt"):
        db.ket_noi(ban.so())


def test_sai_page_thi_dung(monkeypatch):
    monkeypatch.setattr(db.Facebook, "goi", lambda *a: {"id": "1", "name": "Page khác"})
    with pytest.raises(LoiHCNS, match="không phải Page"):
        db.Facebook("khoa-gia")


def test_ma_hoa_khoa():
    k = b"khoa-gia-123"
    m = db._dpapi("CryptProtectData", k)
    assert k not in m and db._dpapi("CryptUnprotectData", m) == k


def test_bai_that_doc_duoc():
    for ten in ("HAI_BAI_TUYEN_KINH_DOANH.md", "BA_BAI_MAU.md", "BAI_LUAT_LUONG_TOI_THIEU_2027.md"):
        ds = db.tach_bai((XUONG / "_NOI_DUNG_PAGE_TUYEN_DUNG" / ten).read_text(encoding="utf-8"))
        assert ds and all(b["chu"] and re.match(r"T\d", b["ma"]) and b["phieu"]["Nhóm bài"] for b in ds)


PY, HC = "_CONG_CU/.venv/Scripts/python.exe", "_VAN_HANH_HCNS/dong_co/hcns.py"


@pytest.mark.parametrize("cc, vao, duoc", [
    ("Bash", {"command": f"{PY} {HC} dang-bai V-1 --gui"}, True), ("Bash", {"command": f"{PY} -B {HC} viec V-1"}, True),
    ("Bash", {"command": f"{PY} {chan_quyen.RA_BAI} _NOI_DUNG_PAGE_TUYEN_DUNG/a.md --khong-tuyen"}, True),
    ("Bash", {"command": f"{PY} {HC} duyet V-1 --nguoi HCNS --bang-chung x"}, False), ("Bash", {"command": f"{PY} {HC} trinh V-1 B3 --can-quyet x"}, False),
    ("Bash", {"command": f"{PY} {HC} viec V-1 && {PY} {HC} duyet V-1"}, False), ("Bash", {"command": f"{PY} -c 'print(1)'"}, False), ("Bash", {"command": "curl https://graph.facebook.com"}, False),
    ("Bash", {"command": f"{PY} _VAN_HANH_HCNS/dong_co/dang_bai.py x"}, False),
    ("Write", {"file_path": str(XUONG / "_NOI_DUNG_PAGE_TUYEN_DUNG/V-1_moi_v1.md")}, True), ("Write", {"file_path": str(XUONG / "_NOI_DUNG_PAGE_TUYEN_DUNG/DOT_TUYEN_DANG_MO.md")}, False),
    ("Write", {"file_path": str(GOC / "cau_hinh/dang_bai.toml")}, False), ("WebFetch", {"url": "https://vanban.chinhphu.vn/a"}, True),
    ("WebFetch", {"url": "https://vbpl.vn.ke-gian.test/a"}, False), ("WebFetch", {"url": "https://baobiducphat.com/?q=du-lieu"}, False), ("Agent", {}, False)])
def test_moc_agent(cc, vao, duoc):
    assert (not chan_quyen.xet("viet-dang", {"tool_name": cc, "tool_input": vao, "cwd": str(XUONG)})) is duoc
