"""Tự động hóa: đúng giờ, một lần, chạy bù, thử lại, danh sách lỗi, tạm dừng, bật tắt, phiếu bổ sung và duyệt."""
import json
import subprocess
import sys

import pytest

import tu_dong as t
from nen import GOC, LoiHCNS
from so import So


@pytest.fixture
def nhanh(monkeypatch):
    """Chạy tác vụ ngay trong tiến trình cho nhanh; ca riêng ở dưới chạy tiến trình con thật."""
    monkeypatch.setattr(t, "_tien_trinh", lambda so, tv, ky, lenh: (True, t.lam(So(so.v, "CON"), tv["ma"], ky), False))
    for x in t.lich().values():
        monkeypatch.setitem(x, "cho_giua_lan_giay", 0)


def bat(so, *ma):
    for m in ma:
        t.dat(so, m, True, "HCNS", "Chị nhắn thử 08:00")


def test_cau_hinh_du_muc():
    can = {"khi", "nguon", "pham_vi", "khoa", "gio", "mui_gio", "quyen", "timeout_giay", "so_lan_thu", "cach_dung", "chay_bu", "nguoi_xu_ly", "dau_ra"}
    assert len(t.lich()) == 7 and all(can <= set(x) and x["bat"] is False for x in t.lich().values())


def test_mac_dinh_tat(ban):
    so = ban.so()
    assert t.den_han(so) == [] and not any(x["da_bat"] or x["da_quan_sat"] for x in t.tinh_trang(so)) and not so.sk
    assert t.chay(so, "MO_NGAY", "LICH")["kq"] == "DANG_TAT"
    with pytest.raises(LoiHCNS, match="người có chức danh"):
        t.dat(so, "MO_NGAY", True, "Claude", "tự bật")


def test_dung_gio_mot_lan_va_chay_bu(ban, nhanh):
    so = ban.so()
    bat(so, "MO_NGAY", "CHOT_NGAY", "BAO_CAO_TUAN", "BAO_CAO_THANG")
    ban.gio("2027-01-04T07:30")
    assert {x["tac_vu"] for x in t.den_han(ban.so())} == {"BAO_CAO_TUAN", "BAO_CAO_THANG"}  # bù tuần trước, tháng 12; chưa tới giờ mở ngày
    ban.gio("2027-01-04T10:20")  # máy mở muộn: mở ngày chạy bù một lần
    x = {y["tac_vu"]: y["kq"] for y in t.den_han(ban.so())}
    assert x == {"MO_NGAY": "THANH_CONG", "BAO_CAO_TUAN": "DA_CO", "BAO_CAO_THANG": "DA_CO"}
    ban.gio("2027-01-04T10:50")
    assert {y["kq"] for y in t.den_han(ban.so())} == {"DA_CO"}
    ban.gio("2027-01-04T17:20")
    assert {y["tac_vu"] for y in t.den_han(ban.so()) if y["kq"] == "THANH_CONG"} == {"CHOT_NGAY"}
    ban.gio("2027-01-10T09:00")  # Chủ nhật: không mở ngày, báo cáo tuần chạy cho tuần vừa xong
    x = {y["tac_vu"]: y for y in t.den_han(ban.so())}
    assert "MO_NGAY" not in x and x["BAO_CAO_TUAN"]["ky"] == "2027-01-04" and x["BAO_CAO_THANG"]["kq"] == "DA_CO"
    assert len(list((ban.v.bao_cao / "ngay").glob("*mo_ngay.md"))) == 1


def test_tam_dung_dl38(ban, nhanh):
    import bao_cao
    so = ban.so()
    bat(so, "MO_NGAY")
    bao_cao.ghi_nguon(so, "DL38", True, "CHE_DO=TAM_DUNG, lượt cuối 22/12")
    assert t.den_han(so)[0]["kq"] == "TAM_DUNG" and t.chay(so, "MO_NGAY")["kq"] == "TAM_DUNG"
    bao_cao.ghi_nguon(so, "DL38", True, "CHE_DO=CHAY, lượt cuối 04/01")
    assert t.den_han(so)[0]["kq"] == "THANH_CONG"


@pytest.mark.parametrize("ma_con,lan,tin", [
    ("import time; time.sleep(9)", 2, "Quá 1 giây"),                                             # quá giờ: tạm thời, thử lại
    ("print('CHƯA LÀM: Sổ việc đang được phiên khác ghi.'); raise SystemExit(2)", 2, "phiên khác"),  # khóa: tạm thời
    ("print('CHƯA LÀM: Vượt quyền'); raise SystemExit(2)", 1, "Vượt quyền")])                       # thiếu quyền: không tự lặp
def test_thu_lai_va_danh_sach_loi(ban, monkeypatch, ma_con, lan, tin):
    for k, v in (("cho_giua_lan_giay", 0), ("timeout_giay", 1)):
        monkeypatch.setitem(t.lich()["MO_NGAY"], k, v)
    so = ban.so()
    lenh = [sys.executable, "-X", "utf8", "-c", ma_con]
    x = t.chay(so, "MO_NGAY", lenh_con=lenh)
    assert x["kq"] == "LOI" and x["lan_thu"] == lan and tin in x["tin"] and len(t.loi_cho(so)) == 1
    assert t.chay(so, "MO_NGAY", lenh_con=lenh)["kq"] == "DA_CO" and len(t.loi_cho(so)) == 1  # không tự lặp
    monkeypatch.setitem(t.lich()["MO_NGAY"], "timeout_giay", 60)
    assert t.chay(so, "MO_NGAY", nguoi="HCNS", lenh_con=[sys.executable, "-c", "print('ok')"])["kq"] == "THANH_CONG" and not t.loi_cho(so)


def test_tien_trinh_chet_giua_chung(ban, nhanh):
    so = ban.so()
    ky = "2027-01-04"
    so.ghi("TU_DONG", "MO_NGAY", {"tac_vu": "MO_NGAY", "khoa": f"MO_NGAY|{t.lich()['MO_NGAY']['pham_vi'][:9]}|{ky}|1", "ky": ky, "cach": "LICH", "cfg": "x", "kq": "DANG_CHAY", "lan_thu": 0, "tin": ""})
    assert t.chay(so, "MO_NGAY")["tin"] == "Tiến trình khác đang chạy"
    ban.gio("2027-01-04T09:00")
    assert t.chay(ban.so(), "MO_NGAY")["kq"] == "THANH_CONG"


def test_hai_lich_cung_luc_tien_trinh_that(ban):
    """Bốn tiến trình cùng gọi một tác vụ: một lần chạy, sổ nguyên vẹn. Đây cũng là ca chạy tiến trình con thật."""
    lenh = [sys.executable, "-B", str(GOC / "dong_co" / "hcns.py"), "tu-dong", "chay", "--tac-vu", "MO_NGAY", "--vung", str(ban.v.goc), "--json"]
    ps = [subprocess.Popen(lenh, stdout=subprocess.PIPE, stderr=subprocess.PIPE) for _ in range(4)]
    ra = [json.loads(p.communicate(timeout=100)[0].decode("utf-8")) for p in ps]
    assert sorted(x["kq"] for x in ra) == ["DA_CO"] * 3 + ["THANH_CONG"], ra
    so = ban.so()
    assert not so.kiem_so()["loi"] and sum(e["loai"] == "MO_NGAY" for e in so.sk) == 1


def test_ho_so_moi(ban, nhanh):
    so, d = ban.so(), ban.v.goc / "cv"
    d.mkdir()
    (d / "a.txt").write_text("CV A", encoding="utf-8")
    p = ban.v.goc / "tu_dong" / "theo_doi.json"
    p.parent.mkdir(exist_ok=True)
    p.write_text(json.dumps({"DOT-1": {"thu_muc": str(d), "don_vi": "MAY-HN"}}), encoding="utf-8")
    assert t.chay(so, "HO_SO_MOI")["kq"] == "THANH_CONG" and t.chay(ban.so(), "HO_SO_MOI")["kq"] == "DA_CO"
    (d / "a.txt").write_text("CV A bản hai", encoding="utf-8")
    assert "gộp vào việc" in t.chay(ban.so(), "HO_SO_MOI")["tin"]
    so = ban.so()
    assert len(so.viec) == 1
    w = next(iter(so.viec.values()))
    so.xong_buoc(w["ma"], "B1", "Đã quét", tep=ban.tep("nhap/q.md", "quét", so))
    (d / "b.txt").write_text("CV B", encoding="utf-8")
    ban.gio("2027-01-05T08:00")
    t.chay(ban.so(), "HO_SO_MOI")
    assert len(ban.so().viec) == 2  # việc cũ đã qua bước quét: hồ sơ mới thành việc mới, không chạy lại bước đã đạt


def phieu(bt, ten, **x):
    p = bt.v.goc / "tu_dong" / "hop_nhan" / f"{ten}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(x, ensure_ascii=False), encoding="utf-8")


def test_bo_sung_va_duyet(ban, nhanh):
    so = ban.so()
    assert t.chay(so, "BO_SUNG_DUYET")["kq"] == "KHONG_CO_GI"
    w, _ = so.nhan("Kiểm tra công tháng 12", "05A", "MAY-HN", "", "2026-12")
    so.cho_bo_sung(w["ma"], "Bảng công ngày 31/12", "Quản lý trực tiếp")
    dl = dict(loai="BO_SUNG", ma=w["ma"], nguoi="Quản lý trực tiếp", noi_dung="Đã gửi bảng công ngày 31/12", lan=so.lay(w["ma"])["lan"])
    phieu(ban, "a", **dl)
    assert t.chay(so, "BO_SUNG_DUYET")["kq"] == "THANH_CONG"
    so = ban.so()
    assert so.lay(w["ma"])["trang_thai"] == "DANG_XU_LY"
    lan = so.lay(w["ma"])["lan"]
    phieu(ban, "b", **dl)  # cùng nội dung gửi lại dưới tên khác
    t.chay(so, "BO_SUNG_DUYET", nguoi="HCNS")
    assert ban.so().lay(w["ma"])["lan"] == lan and not list((ban.v.goc / "tu_dong" / "hop_nhan").glob("*.json"))
    so = ban.di(w["ma"], "B5")
    so.trinh(w["ma"], "B5", "Chốt công")
    x = so.lay(w["ma"])
    sai = dict(loai="DUYET", ma=w["ma"], nguoi="Kế toán", bang_chung="Tin nhắn", noi_dung="", ban=x["trinh"]["ban"], lan=x["lan"])
    phieu(ban, "c", **sai)
    with pytest.raises(LoiHCNS, match="Vượt quyền"):
        t._hop_nhan(ban.so(), "")
    phieu(ban, "d", **sai | {"nguoi": x["trinh"]["nguoi"], "lan": x["lan"] - 1})
    with pytest.raises(LoiHCNS, match="lần cập nhật"):
        t._hop_nhan(ban.so(), "")
    phieu(ban, "e", **sai | {"nguoi": x["trinh"]["nguoi"]})
    assert "duyệt giả lập" in t._hop_nhan(ban.so(), "")
    assert ban.so().lay(w["ma"])["buoc"]["B5"]["tt"] == "XONG"


def test_so_that_khong_tu_duyet(ban, monkeypatch):
    so = ban.di(ban.so().nhan("Kiểm tra công tháng 12", "05A", "MAY-HN", "", "2026-12")[0]["ma"], "B5")
    w = next(iter(so.viec.values()))
    so.trinh(w["ma"], "B5", "Chốt công")
    x = so.lay(w["ma"])
    monkeypatch.setattr(so.v, "thu", False)
    assert "chờ người điều phối" in t._mot_phieu(so, dict(loai="DUYET", ma=w["ma"], nguoi=x["trinh"]["nguoi"], bang_chung="Tin nhắn", ban=None, lan=x["lan"]))
    assert so.lay(w["ma"])["trang_thai"] == "CHO_DUYET"


def test_theo_doi_han(ban, nhanh):
    so = ban.so()
    so.nhan("Việc quá hạn", "05A", "MAY-HN", "", "2026-11", han="2027-01-02", nguon_han="Chị giao")
    so.nhan("Việc đến hạn", "05A", "MAY-HCM", "", "2026-11", han="2027-01-04", nguon_han="Chị giao")
    x = t.chay(so, "SAP_HAN")
    assert "quá hạn: 1" in x["tin"] and "đến hạn hôm nay: 1" in x["tin"] and t.chay(ban.so(), "SAP_HAN")["kq"] == "DA_CO"
    so = ban.so()
    so.nhan("Việc thêm", "05A", "BAOBI-HN", "", "2026-11", han="2027-01-05", nguon_han="Chị giao")
    assert t.chay(so, "SAP_HAN")["kq"] == "THANH_CONG"


def test_phieu_sai_khong_bi_che(ban):
    """Một phiếu đạt đi cùng một phiếu sai: phiếu đạt được ghi, phiếu sai vẫn vào danh sách lỗi cho tới khi có người xem."""
    so = ban.so()
    w, _ = so.nhan("Kiểm tra công tháng 12", "05A", "MAY-HN", "", "2026-12")
    so.cho_bo_sung(w["ma"], "Bảng công ngày 31/12", "Quản lý trực tiếp")
    dl = dict(loai="BO_SUNG", ma=w["ma"], nguoi="Quản lý trực tiếp", noi_dung="Đã gửi", lan=so.lay(w["ma"])["lan"])
    phieu(ban, "a", **dl)
    phieu(ban, "b", **dl | {"ma": "V-KHONG-CO"})
    x = t.chay(so, "BO_SUNG_DUYET")
    so = ban.so()
    assert x["kq"] == "LOI" and x["lan_thu"] == 1 and "V-KHONG-CO" in x["tin"] and so.lay(w["ma"])["trang_thai"] == "DANG_XU_LY" and len(t.loi_cho(so)) == 1
    with pytest.raises(LoiHCNS):
        t.da_xem(so, "BO_SUNG_DUYET", "Claude", "bỏ qua")
    assert t.da_xem(so, "BO_SUNG_DUYET", "HCNS", "Phiếu ghi sai mã, đã báo người gửi") == 1 and not t.loi_cho(ban.so())
