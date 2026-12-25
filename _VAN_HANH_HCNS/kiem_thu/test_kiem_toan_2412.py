"""Ca chống tái diễn của đợt kiểm toán 24/12/2026, vòng hai (KT-19 trở đi). Lệnh trong danh sách chỉ đem hỏi móc, không chạy."""

import pytest

import bao_cao
import chan_quyen
import tu_dong
from conftest import GOC
from nen import CXN_DON_VI, LoiHCNS, Vung

PY_H = "_CONG_CU/.venv/Scripts/python.exe _VAN_HANH_HCNS/dong_co/hcns.py"
PY = "_CONG_CU/.venv/Scripts/python.exe"
AD = f"{PY} _SKILL_SRC/hr-bao-ve-du-lieu/scripts/an_danh.py"
hoi = lambda c, **k: bool(chan_quyen.xet("dieu-phoi", {"tool_name": "Bash", "tool_input": {"command": c}, **k}))


@pytest.mark.parametrize("lenh, chan", [
    ("E=; ls $E#; rm x", True), ("F=\"a b\"; ls $F#; rm x", True), ("F=\"a b\"; ls $F #; rm x", False),
    ("export true PYTHONPATH=x", True), ("export HCNS_THU=1 PYTHONIOENCODING=utf-8", False),
    (f"F=_VAN_HANH_HCNS/dong_co/hcns.py; F=_VAN_HANH_HCNS/vung_thu/x.txt G=$F; {PY} $G", True),
    (f"A=_VAN_HANH_HCNS/vung_thu/x.txt; F=A=_VAN_HANH_HCNS/dong_co/hcns.py; $F; {PY} $A", True),
    (f"F=x; F\\\nG=_VAN_HANH_HCNS/dong_co/hcns.py; {PY} $F\\\nG", True), ("echo \"$\\\n(rm x)\"", True),
    (f"B=\"_VAN_HANH_HCNS/vung_thu/x.txt ls\"; F=$B; {PY} $F", True),
    (f"{AD} a.txt _VAN_HANH_HCNS/dong_co/chan_quyen.py", True), (f"{AD} a.txt _VAN_HANH_HCNS/vung_thu/v/ho_so/V-1/sach.txt", False),
    (f"{AD} a.txt _VAN_HANH_HCNS/van_hanh/so_viec/x.txt", True), (f"{AD} a.txt _VAN_HANH_HCNS/vung_thu/../dong_co/x.txt", True)])
def test_moc_doc_lenh_dung_nhu_bash(lenh, chan):
    assert hoi(lenh) == chan


def test_moc_khong_chac_dang_dung_o_dau():
    assert hoi(f"true || cd \"{GOC.parent.as_posix()}\" && \"{GOC.parent.as_posix()}/{PY}\" _VAN_HANH_HCNS/dong_co/hcns.py bang", cwd=str(GOC / "van_hanh"))


def test_write_khong_de_khoa_va_ban_luu():
    ghi = lambda f: not chan_quyen.xet("dieu-phoi", {"tool_name": "Write", "tool_input": {"file_path": str(GOC / f)}})
    assert ghi("van_hanh/ho_so/V-1/nhap.md") and not ghi("van_hanh/khoa_vai.json") and not ghi("van_hanh/ho_so/V-1/phien_ban/v1.md")


def test_vung_tro_vao_so_that_van_la_so_that():
    assert not Vung(duong=str(GOC / "van_hanh")).thu and Vung(duong=str(GOC / "vung_thu/x")).thu
    with pytest.raises(LoiHCNS):
        Vung(duong=str(GOC / "van_hanh/ho_so"))


def test_vuong_nao_go_vuong_do(ban):
    """Thiếu thông tin, bị chặn, phiếu đang trình: gỡ một thứ không làm mất thứ còn lại."""
    so = ban.so()
    ma = so.nhan("Giấy xác nhận NS-THU-01", "04C", "MAY-HN", "NS-THU-01")[0]["ma"]
    so.cho_bo_sung(ma, "Bản chụp hợp đồng", "Nhân viên", "Nhận bản chụp")
    so.chan(ma, "Chờ luật sư", "Có thư trả lời", "Luật sư")
    so.lam_lai(ma, "B1", "Soạn lại")
    assert so.lay(ma)["trang_thai"] == "BI_CHAN" and so.lay(ma)["ly_do"] == "Chờ luật sư"
    so.go_chan(ma, "Thư 09:00")
    w = so.lay(ma)
    assert (w["trang_thai"], w["ly_do"], w["cho_ai"]) == ("CHO_BO_SUNG", "Bản chụp hợp đồng", "Nhân viên")
    so.bo_sung(ma, "Đã nhận bản chụp")
    assert so.lay(ma)["trang_thai"] == "DANG_XU_LY"
    m2 = so.nhan("Giấy xác nhận NS-THU-02", "04C", CXN_DON_VI, "NS-THU-02")[0]["ma"]
    so.sua(m2, {"don_vi": "MAY-HN"}, "Chị xác nhận đơn vị")
    assert so.lay(m2)["trang_thai"] == "DANG_XU_LY"


def test_chua_xac_minh_khong_lach_duoc(ban):
    so = ban.so("SOAN")
    ma = so.nhan("Công văn thử", "10A", "MAY-HN", "CV-1")[0]["ma"]
    so.xong_buoc(ma, "B1", "Đã soạn", tep=ban.tep("nhap/a.md", "Bản soạn", so))
    with pytest.raises(LoiHCNS):
        so.xong_buoc(ma, "B2", "Đã soát", chua_xac_minh="Mất mạng")
    m2 = so.nhan("Giấy xác nhận NS-THU-03", "04C", "MAY-HN", "NS-THU-03")[0]["ma"]
    so.xong_buoc(m2, "B1", "Đã soạn", tep=ban.tep("nhap/b.md", "Giấy đúng", so), chua_xac_minh="Mất mạng")
    with pytest.raises(LoiHCNS, match="xac-minh"):
        so.lam_lai(m2, "B1", "Làm lại")
    so.xac_minh(m2, "B1", True, "Đã thấy tệp")
    with pytest.raises(LoiHCNS):
        so.trinh(m2, "B2", "Ký", tep=ban.tep("nhap/c.md", "Giấy khác", so))


def test_lam_lai_buoc_song_song_giu_phieu(ban):
    so = ban.so()
    ma = so.nhan("Mở tuyển VT-1", "02A", "MAY-HN", "VT-1")[0]["ma"]
    ban.di(ma, dung_o="B3")
    so = ban.so()
    so.trinh(ma, "B3", "Cho mở tuyển")
    so.lam_lai(ma, "B4", "Sai tên vị trí")
    assert so.lay(ma)["trang_thai"] == "CHO_DUYET"
    so.lam_lai(ma, "B1", "Rút phiếu để sửa")
    assert not so.lay(ma)["trinh"] and so.lay(ma)["trang_thai"] == "DANG_XU_LY"


def test_gio_cho_duyet_khong_dut_vi_bi_chan(ban):
    ban.gio("2027-01-04T08:00")
    ma = ban.so().nhan("Giấy xác nhận NS-THU-04", "04C", "MAY-HN", "NS-THU-04")[0]["ma"]
    ban.di(ma, dung_o="B2")
    ban.so().trinh(ma, "B2", "Ký giấy")
    ban.gio("2027-01-04T18:00")
    ban.so().chan(ma, "Chờ luật sư", "Có thư", "Luật sư")
    ban.so().go_chan(ma, "Thư 18:00")
    ban.gio("2027-01-05T08:00")
    ban.so().duyet(ma, "HCNS", "Tin nhắn thử")
    assert bao_cao._cho_duyet_gio(ban.so(), "2027-01-01", "2027-01-31") == [24.0]


@pytest.mark.parametrize("ghi_chu, dung", [
    ("CHE_DO=CHAY", False), ("CHE_DO = CHAY, đọc lúc 08:00", False), ("CHE_DO=CHAY, hết TAM_DUNG từ sáng nay", False), ("CHE_DO=CHAY; còn TAM_DUNG ở nhánh kia", True),
    ("Chưa thấy CHE_DO=CHAY", True), ("Đợi chị chuyển sang CHE_DO=CHAY", True), ("Bảng không còn dòng CHE_DO=CHAY", True), ("CHE_DO=CHAY_THU", True), ("CHE_DO=NGHI", True)])
def test_co_dung_dl38(ban, ghi_chu, dung):
    so = ban.so()
    bao_cao.ghi_nguon(so, "DL38", True, "CHE_DO=TAM_DUNG")
    assert tu_dong.tam_dung(so)
    bao_cao.ghi_nguon(so, "DL38", True, ghi_chu)
    assert bool(tu_dong.tam_dung(so)) == dung
