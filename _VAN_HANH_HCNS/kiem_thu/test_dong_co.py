"""Quy tắc sổ việc, bảng, biên tập và đi hết mọi luồng."""
import json
import multiprocessing as mp
import subprocess
import sys
from pathlib import Path

import pytest

import bang
import bao_cao
import bien_tap
import hcns  # noqa: E402
import quy_trinh as qt
from conftest import GOC, BanThu
from nen import DON_VI, LoiHCNS, Vung
from so import So

LUONG = list(qt.tat_ca())


def test_dac_ta_sach():
    assert qt.kiem() == []


@pytest.mark.parametrize("ma", LUONG)
def test_di_het_luong(ban, ma):
    """Mỗi luồng đi trọn từ nhận việc tới hoàn tất ở cả ba đơn vị; luồng thiếu người duyệt phải dừng, không tự qua."""
    l = qt.luong(ma)
    for dv in DON_VI:
        so = ban.so()
        w, _ = so.nhan(f"Ca thử {l['ten']}", ma, dv, doi_tuong=f"DT-{dv}", bang_chung="Thư trả lời thử")
        thieu = [b for b in l["buoc"] if b["loai"] == "DUYET" and qt.nguoi_duyet(b["quyen"], dv) == ["THIEU"]]
        if thieu:
            ban.di(w["ma"], dung_o=thieu[0]["ma"])
            so = ban.so()
            so.trinh(w["ma"], thieu[0]["ma"], "Cần người có quyền")
            for n in ("HCNS", "Giám đốc", "THIEU", ""):
                with pytest.raises(LoiHCNS, match="Vượt quyền"):
                    so.duyet(w["ma"], n, "tin nhắn")
            continue
        so = ban.di(w["ma"])
        so.hoan_tat(w["ma"], "HCNS")
        assert so.lay(w["ma"])["trang_thai"] == "HOAN_TAT"
    assert not ban.so().kiem_so()["loi"]


@pytest.mark.parametrize("ma", LUONG)
def test_cau_goi_ve_dung_luong(ma):
    for c in qt.luong(ma)["cau_goi"]:
        assert qt.chon_luong(c)[0][0] == ma, c


def test_chan_du_lieu_rieng(ban):
    so = ban.so()
    for s in ("Gọi 0912 345 678 mời phỏng vấn", "Gửi a.b@gmail.com thư mời", "Lương của NS-01 là 12 triệu", "CCCD 001099012345", "Mật khẩu: abc123"):
        with pytest.raises(LoiHCNS, match="hồ sơ hạn chế"):
            so.nhan(s, "10A", "MAY-HN")
    assert so.nhan("Soạn tờ trình 3 phương án mua bảo hộ", "10A", "MAY-HN")[1] == "MOI"


def test_tep_mat_khong_sao_chep(ban):
    so = ban.so()
    w, _ = so.nhan("Bảng lương tháng 12", "06A", "MAY-HN", ky="12/2026")
    ban.di(w["ma"], dung_o="B5")
    w = ban.so().lay(w["ma"])
    assert w["ban"] and all(not x["luu"] for x in w["ban"]) and not list((ban.v.ho_so / w["ma"]).glob("phien_ban/*"))


def test_tep_mat_phai_o_thu_muc_mat(ban):
    """Lô 12, câu W09Ac: phiếu nghỉ việc (M3) từng được ghi nhận khi đang nằm ở thư mục hồ sơ thường."""
    so = ban.so()
    ma = so.nhan("Đơn nghỉ việc NS-THU-11", "09A", "MAY-HN", doi_tuong="NS-THU-11")[0]["ma"]
    khac = so.nhan("Đơn nghỉ việc NS-THU-12", "09A", "MAY-HN", doi_tuong="NS-THU-12")[0]["ma"]
    for sai in (f"ho_so/{ma}/phieu.md", f"_M3/{khac}/phieu.md", f"_M3/../ho_so/{ma}/phieu.md"):
        with pytest.raises(LoiHCNS, match="ngoài thư mục mật"):
            so.xong_buoc(ma, "B1", "Đã lập phiếu", tep=ban.tep(sai, "Phiếu phương án", so))
    assert not so.lay(ma)["ban"]
    so.xong_buoc(ma, "B1", "Đã lập phiếu", tep=ban.tep(f"_M3/{ma}/phieu.md", "Phiếu phương án", so))
    assert so.lay(ma)["ban"][0]["tep"].startswith(f"_M3/{ma}/")
    assert str(ban.v.han_che / ma) in hcns.tom_viec(so, so.lay(ma))


def test_xung_dot_phien_ban(ban):
    so = ban.so()
    w, _ = so.nhan("Mua ghế kho", "11A", "MAY-HN")
    with pytest.raises(LoiHCNS, match="Xung đột phiên bản"):
        so.xong_buoc(w["ma"].lower(), "b1", "Cần mua", lan=w["lan"] + 1)
    so.xong_buoc(w["ma"].lower(), "b1", "Cần mua", lan=w["lan"])
    assert w["buoc"]["B1"]["tt"] == "XONG"


def _nhan_song_song(a):
    goc, i, trung = a
    so = So(Vung(duong=goc), f"P{i}")
    try:
        return so.nhan("Mua ghế kho" if trung else f"Mua vật tư số {i} loại {chr(97 + i) * 4}", "11A", "MAY-HN", doi_tuong="GHE" if trung else f"VT{i}")[1]
    except LoiHCNS:
        return "LOI"


@pytest.mark.parametrize("trung", [False, True])
def test_nhieu_phien_ghi_cung_luc(ban, trung):
    with mp.Pool(4) as p:
        kq = p.map(_nhan_song_song, [(str(ban.v.goc), i, trung) for i in range(8)], chunksize=1)
    so = ban.so()
    if trung:
        assert len(so.viec) == 1 and kq.count("MOI") == 1
    else:
        assert kq == ["MOI"] * 8 and len(so.viec) == 8
    assert not so.kiem_so()["loi"]


def test_so_bi_sua_tay(ban):
    so = ban.so()
    so.nhan("Mua ghế kho", "11A", "MAY-HN")
    so.nhan("Lên kế hoạch tất niên", "10E", "MAY-HN")
    s = ban.v.su_kien.read_text(encoding="utf-8")
    ban.v.su_kien.write_text(s.replace("ghế", "bàn", 1), encoding="utf-8")
    with pytest.raises(LoiHCNS, match="không khớp chuỗi kiểm"):
        ban.so()


def test_gio_lui(ban):
    ban.so().nhan("Mua ghế kho", "11A", "MAY-HN")
    ban.gio("2027-01-03T08:00")
    with pytest.raises(LoiHCNS, match="sớm hơn"):
        ban.so().nhan("Lên kế hoạch tất niên", "10E", "MAY-HN")


def test_vung_that_khong_gia_lap_gio(monkeypatch):
    monkeypatch.setenv("HCNS_BAY_GIO", "2027-01-01T08:00")
    with pytest.raises(LoiHCNS, match="Chỉ vùng thử"):
        Vung().bay_gio()


def test_phu_thuoc_va_uu_tien(ban):
    so = ban.so()
    a, _ = so.nhan("Chốt công tháng 12/2026", "05A", "MAY-HN", ky="12/2026", han="03/01/2027")
    b, _ = so.nhan("Bảng lương tháng 12/2026", "06A", "MAY-HN", ky="12/2026", phu_thuoc=[a["ma"]])
    c, _ = so.nhan("Lên kế hoạch tất niên", "10E", "MAY-HN")
    with pytest.raises(LoiHCNS, match="phải chờ"):
        so.xong_buoc(b["ma"], "B1", "đủ")
    with pytest.raises(LoiHCNS, match="chờ lẫn nhau"):
        so.sua(a["ma"], {"phu_thuoc": [b["ma"]]}, "thử")
    ds = bang.cac_dong(so)
    assert ds[0]["ma"] == a["ma"] and "quá hạn 1 ngày" in ds[0]["ly_do"] and "1 việc khác đang chờ" in ds[0]["ly_do"]
    assert b["ma"] not in [d["ma"] for d in bang.ba_viec(ds)] and len(bang.ba_viec(ds)) <= 3
    assert next(d for d in ds if d["ma"] == c["ma"])["han_vn"] == "Chưa xác định"


def test_hai_quyet_dinh_rieng(ban):
    """Duyệt nội dung tin chưa phải cho phép đăng."""
    so = ban.so()
    m = so.nhan("Mở đợt tuyển thủ kho", "02A", "BAOBI-HN", doi_tuong="VT32")[0]["ma"]
    ban.di(m, dung_o="B6")
    so = ban.so()
    assert so.lay(m)["buoc"]["B5"]["tt"] == "XONG"
    with pytest.raises(LoiHCNS, match="còn chờ B6"):
        so.xong_buoc(m, "B7", "đã đăng", bang_chung="liên kết")
    so.trinh(m, "B6", "Cho phép đăng ngày 06/01/2027 trên hai kênh")
    t = so.lay(m)["trinh"]
    assert "B4" in t["tep"]


def test_viec_con_cung_yeu_cau(ban):
    so = ban.so()
    y = so.tao_yeu_cau("Mua ghế kho và lên kế hoạch tất niên")
    assert so.tao_yeu_cau("Mua ghế kho và lên kế hoạch tất niên") == y
    for t, l in (("Mua ghế kho", "11A"), ("Lên kế hoạch tất niên", "10E")):
        so.nhan(t, l, "MAY-HN", yeu_cau=y)
    assert so.dem_ngay("2027-01-04")["cuoi_ngay"] == 2 and {w["yeu_cau"] for w in so.viec.values()} == {y}


def test_bang_html_va_excel(ban):
    so = ban.so()
    m = so.nhan("Mua ghế <b>kho</b> & bàn", "11A", "MAY-HCM", han="05/01/2027")[0]["ma"]
    so.nhan("Lên kế hoạch tất niên", "10E", "MAY-HN")
    h = Path(bang.ghi_html(so)).read_text(encoding="utf-8")
    assert "<b>kho</b>" not in h.split("<script>")[0] and all(c in h for c in bang.COT) and (ban.v.ho_so / m / "HO_SO.html").exists()
    import openpyxl
    wb = openpyxl.load_workbook(bang.ghi_excel(so))
    assert [o.value for o in wb["Bảng việc"][1]] == list(bang.COT) and wb["Bảng việc"].max_row == 3
    assert not bien_tap.kiem_tep(ban.v.goc / "BANG_DIEU_HANH.html")["loi"]


def test_bien_tap(ban):
    k = lambda s: {x["loai"] for x in bien_tap.kiem_chu([("1", s)])["loi"]}
    assert k("Chị bổ xung hồ sơ") and k("Số tiền 1,500,000 đồng") and k("Đạt 3.5%") and k("Xong !") and k("Tốt!!!") and k("Hoà giải, sức khỏe")
    assert not k("Bổ sung hồ sơ: 1.500.000 đồng, đạt 3,5%, xác nhận chức danh.")
    p = Path(ban.tep("a.md", "Xong  việc , tốt!!!\n```\na  , b\n```\n"))
    assert bien_tap.sua_an_toan(p) == 1 and p.read_text(encoding="utf-8") == "Xong việc, tốt!\n```\na  , b\n```\n"


@pytest.mark.parametrize("lam", [bien_tap.kiem_tep, bien_tap.sua_an_toan])
def test_bien_tap_tep_chua_co_thi_bao_ro(ban, lam):
    with pytest.raises(LoiHCNS, match="Không thấy tệp"):
        lam(ban.v.goc / "chua_co.md")


def test_phut_va_phan_hoi(ban):
    so = ban.so()
    m = so.nhan("Mua ghế kho", "11A", "MAY-HN")[0]["ma"]
    ban.di(m)
    so = ban.so()
    so.hoan_tat(m, "Kế toán")
    so.ghi_phut(m, 60, 5, 10, 15)
    bao_cao.phan_hoi(so, "thieu don vi", "Bảng thiếu tên đơn vị")
    assert bao_cao.phan_hoi(so, "THIEU-DON-VI", "Lặp lại ở bảng khác") == 2
    from datetime import date
    cs = {x["ten"]: x for x in bao_cao.chi_so(so, date(2027, 1, 4), date(2027, 1, 10))}
    assert cs["Phút tiết kiệm"]["gia_tri"] == "30 phút" and cs["Lỗi tái diễn"]["tu"] == 1 and cs["Hoàn thành đúng hạn"]["gia_tri"] == "Chưa có dữ liệu tính"


def test_chi_so_ky_dem_viec_goc_khop_doi_soat(ban):
    """Ca Agent thật ngày 23/12/2026: báo cáo tuần đối soát 6 việc còn mở nhưng bảng chỉ số ghi mẫu số 7, vì đếm cả việc con."""
    from datetime import date
    so = ban.so()
    cha = so.nhan("Kiểm tra công tháng 12", "05A", "MAY-HN", "", "2026-12", han="2027-01-02", nguon_han="Chị giao")[0]["ma"]
    so.nhan("Lấy phiếu làm bù", "05B", "MAY-HN", "Tổ hai", "2026-12", han="2027-01-02", nguon_han="Chị giao", viec_cha=cha)
    so.nhan("Mua ghế kho", "11A", "MAY-HN")
    tre = next(x for x in bao_cao.chi_so(so, date(2027, 1, 4), date(2027, 1, 10)) if x["ten"] == "Quá hạn còn mở")
    nd = bao_cao.bao_cao(so, "tuan")[0]
    assert (tre["tu"], tre["mau"]) == (1, 2) and "còn mở 2 việc, trong đó 1 việc quá hạn" in nd


def test_bo_lenh(ban):
    def chay(*a, dung=True):
        r = subprocess.run([sys.executable, str(GOC / "dong_co" / "hcns.py"), *a, "--vung", str(ban.v.goc)], capture_output=True, text=True, encoding="utf-8")
        assert (r.returncode == 0) == dung, r.stdout + r.stderr
        return r.stdout
    s = chay("nhan", "--viec", "Mua ghế kho", "--luong", "11A", "--don-vi", "Máy Sài Gòn")
    assert "V-270104-01" in s and "TP.HCM" in s
    chay("nhan", "--viec", "Mua ghế kho", "--luong", "11A", "--don-vi", "Máy", dung=False)
    chay("buoc-xong", "V-270104-01", "B1", "--ket-qua", "Kho không còn ghế")
    assert "B2" in chay("viec", "V-270104-01")
    assert json.loads(chay("bang", "--json"))["viec"][0]["ma"] == "V-270104-01"
    for c in (["mo-ngay"], ["cho-duyet"], ["qua-han"], ["bang", "--excel"], ["chot-ngay"], ["bao-cao", "tuan"], ["bao-cao", "thang"], ["kiem-so"], ["danh-muc"], ["xem-luong", "02B"]):
        s = chay(*c)
        assert not bien_tap.kiem_chu([(str(i), d) for i, d in enumerate(s.splitlines())])["loi"], c


def test_chua_du_buoc_khong_hoan_tat(ban):
    so = ban.so()
    m = so.nhan("Mua ghế kho", "11A", "MAY-HN")[0]["ma"]
    so.xong_buoc(m, "B1", "Kho không còn ghế")
    with pytest.raises(LoiHCNS, match="còn bước B2"):
        so.hoan_tat(m, "HCNS")
    assert so.lay(m)["trang_thai"] == "DANG_XU_LY"


def test_tep_trinh_bi_doi_truoc_khi_duyet(ban):
    """Người duyệt đồng ý bản 1, nhưng tệp đã bị sửa trong lúc chờ: không ghi duyệt."""
    so = ban.so()
    m = so.nhan("Lập JD vị trí VT32", "01B", "BAOBI-HN", doi_tuong="VT32")[0]["ma"]
    ban.di(m, dung_o="B4")
    so = ban.so()
    so.trinh(m, "B4", "Ký JD bản 1")
    w = so.lay(m)
    (ban.v.goc / w["ban"][0]["tep"]).write_text("JD bị sửa trong lúc chờ ký", encoding="utf-8")
    with pytest.raises(LoiHCNS, match="Tệp trình đã đổi"):
        so.duyet(m, "Tổng Giám đốc", "tin nhắn 09:00", ban=1)
    assert not so.lay(m)["duyet"]


def test_trinh_ban_chua_soat(ban):
    """Đã soát bản 1 rồi đem bản khác đi trình, kể cả bản đó đã biên tập: chặn."""
    so = ban.so()
    m = so.nhan("Lập JD vị trí VT32", "01B", "BAOBI-HN", doi_tuong="VT32")[0]["ma"]
    ban.di(m, dung_o="B4")
    so = ban.so()
    with pytest.raises(LoiHCNS, match="khác với bản đã qua các bước soát"):
        so.trinh(m, "B4", "Ký JD", tep=ban.tep("khac.md", "JD khác chưa soát", so))
    assert so.lay(m)["trang_thai"] != "CHO_DUYET"


def test_goi_y_cau_ngoai_mau():
    """Câu nói hằng ngày, không trùng câu mẫu: luồng đúng phải nằm trong bốn gợi ý của ít nhất chín phần mười số câu."""
    import csv
    ds = list(csv.DictReader(open(GOC / "kiem_thu" / "cau_ngoai_mau.csv", encoding="utf-8")))
    truot = [r["cau"] for r in ds if not set(r["luong"].split("|")) & {m for m, _ in qt.chon_luong(r["cau"], 4)}]
    assert len(truot) <= len(ds) * 0.1, truot


@pytest.mark.parametrize("cach", ["hong_giua", "xoa_het", "sua_tay"])
def test_dung_lai_tu_sao_luu(ban, cach):
    """Sổ tự chụp bản lưu mỗi 10 dòng và khi chốt ngày; hỏng kiểu nào cũng dựng lại được, bản hỏng không bị mất."""
    from so import tu_sao_luu
    so = ban.so()
    for i in range(13):
        so.ghi("PHAN_HOI", "", {"noi_dung": f"dòng {i}", "luong": "", "loai": "GOP_Y"})
    sao = list((ban.v.su_kien.parent / "sao_luu").glob("su_kien_*.jsonl"))
    assert len(sao) == 1 and len(sao[0].read_text(encoding="utf-8").splitlines()) == 10
    dong = ban.v.su_kien.read_text(encoding="utf-8").splitlines()
    if cach == "hong_giua":
        dong[4] = dong[4][:30]
    elif cach == "sua_tay":
        dong[4] = dong[4].replace("dòng 4", "dòng khác")
    ban.v.su_kien.write_text("" if cach == "xoa_het" else "\n".join(dong) + "\n", encoding="utf-8")
    kq = tu_sao_luu(ban.v)
    so = ban.so("P2")
    con = 10 if cach == "xoa_het" else 13
    assert len(so.sk) == con and not so.kiem_so()["loi"], kq
    assert ("Không mất dòng nào" in kq) == (cach != "xoa_het") and ("có thể đã mất" in kq) == (cach == "xoa_het")
    assert list(ban.v.su_kien.parent.glob("su_kien.hong_*"))
    assert "nguyên vẹn" in tu_sao_luu(ban.v)


# Người quyết theo bảng quyền trong Skill: Giám đốc (Máy), Tổng Giám đốc (Bao bì). Bước cuối cột là bước phải do người này quyết.
QUYET_CAP_TREN = {"01A": "B4", "01B": "B4", "01C": "B3", "02A": "B3 B6", "04A": "BQ", "04B": "BQ", "05B": "BT", "05C": "B2", "06A": "B6", "06B": "B4", "06C": "B4", "06E": "B2", "06F": "BT", "07A": "B2",
                  "07B": "B4", "07C": "B2", "07D": "BQ", "07E": "B2", "08A": "B6", "08B": "BQ", "08C": "BQ", "08D": "BQ", "08F": "B5", "08H": "B3", "09A": "B2", "11B": "BT", "12B": "B2",
                  "12C": "B2 B7", "12D": "B4", "12F": "B2"}


@pytest.mark.parametrize("ma,buoc", QUYET_CAP_TREN.items())
def test_dung_nguoi_quyet_tung_don_vi(ma, buoc):
    for b in map(lambda x: qt.buoc(qt.luong(ma), x), buoc.split()):
        assert qt.nguoi_duyet(b["quyen"], "BAOBI-HN") == ["TGD"], (ma, b["ma"])
        assert qt.nguoi_duyet(b["quyen"], "MAY-HN") == ["GD"] and qt.nguoi_duyet(b["quyen"], "MAY-HCM") == ["GD"], (ma, b["ma"])


def test_buoc_chi_cua_bao_bi(ban):
    so = ban.so()
    bb = so.nhan("Ký tiếp hợp đồng NS-THU-01", "04A", "BAOBI-HN", doi_tuong="NS-THU-01")[0]["ma"]
    may = so.nhan("Ký tiếp hợp đồng NS-THU-02", "04A", "MAY-HN", doi_tuong="NS-THU-02")[0]["ma"]
    ban.di(bb, dung_o="BQ")
    ban.di(may, dung_o="B5")
    so = ban.so()
    assert [b["ma"] for b in so.buoc_san_sang(so.lay(bb))] == ["BQ"] and [b["ma"] for b in so.buoc_san_sang(so.lay(may))] == ["B5"]
    assert "BQ" not in so.lay(may)["buoc"] and "BQ" not in [b["ma"] for b in so.luong(so.lay(may))["buoc"]]  # Máy không có bước này
    with pytest.raises(LoiHCNS):  # Giám đốc chưa được ký khi Tổng Giám đốc chưa quyết
        so.trinh(bb, "B5", "Ký hợp đồng")
    so.trinh(bb, "BQ", "Ký tiếp 12 tháng, giữ mức lương")
    with pytest.raises(LoiHCNS, match="Vượt quyền"):
        so.duyet(bb, "Giám đốc", "tin nhắn 09:00")
    so.duyet(bb, "Tổng Giám đốc", "tin nhắn 09:00")
    so.trinh(bb, "B5", "Ký hợp đồng")
    so.tra_lai(bb, "Giám đốc", "sai ngày hiệu lực")
    assert "BQ" not in so.lay(bb)["buoc"]  # sửa nội dung thì Tổng Giám đốc phải quyết lại


def test_viec_chung_ca_ba_don_vi(ban):
    so = ban.so()
    m = so.nhan("Viết bài mẹo phỏng vấn cho Page tuyển dụng", "02F", "CHUNG", ky="2027-01")[0]["ma"]
    so = ban.di(m)
    so.hoan_tat(m, "HCNS")
    assert bang.dong(so, so.lay(m))["ten_dv"] == "Chung cả ba đơn vị" and bang.loc_dv("cả ba đơn vị") == "CHUNG"
    assert "| Chung cả ba đơn vị | 1 | 1 | 0 | 0 |" in bao_cao.bao_cao(so, "tuan")[0]
    assert qt.nguoi_duyet("Q-NGHI-LE", "CHUNG") == ["THIEU"] and qt.nguoi_duyet("Q-TUYEN-DANG", "CHUNG") == ["HCNS"]
    with pytest.raises(LoiHCNS, match="tách từng đơn vị"):  # nghỉ lễ: người quyết khác nhau
        so.nhan("Lập lịch nghỉ lễ 30/4", "05C", "CHUNG")
    x = so.nhan("Lập lịch nghỉ lễ 30/4", "05C", "MAY-HN")[0]["ma"]
    with pytest.raises(LoiHCNS, match="tách từng đơn vị"):
        so.sua(x, {"don_vi": "CHUNG"}, "áp dụng cho cả ba")


def test_excel_in_ngang_va_khong_de_nhat_ky(ban, tmp_path):
    import openpyxl
    import thi_diem
    so = ban.so()
    so.nhan("Mua giấy in quý tới", "11A", "MAY-HN", doi_tuong="giấy in")
    td = thi_diem.lap(tmp_path / "td.xlsx")
    for t in (bang.ghi_excel(ban.so()), td):
        ws = openpyxl.load_workbook(t).worksheets[0]
        assert (ws.page_setup.orientation, ws.page_setup.fitToWidth, ws.sheet_properties.pageSetUpPr.fitToPage) == ("landscape", 1, True) and ws.print_title_rows
    thi_diem.lap(td)  # chưa ai ghi gì: lập lại được
    w = openpyxl.load_workbook(td)
    w["NHẬT KÝ"]["B2"] = "V-261224-01"
    w.save(td)
    with pytest.raises(LoiHCNS, match="không lập lại đè lên"):
        thi_diem.lap(td)


def test_nhan_ra_quyen_chua_chot(monkeypatch):
    cho = lambda: {m for m, l in qt.tat_ca().items() if qt.quyen_chua_chot(l)}
    assert cho() == set()  # 23/12/2026: chị chốt nốt hai quyền của quản lý trực tiếp
    monkeypatch.setitem(qt.tham_quyen()["Q-KPI-DIEM"], "TRANG_THAI_NGUON", "CHỜ DUYỆT")
    assert cho() == {"07B"}


def test_bay_quyet_dinh_2026_12_23():
    """Chị trả lời 23/12/2026: 04D, 05B, 07A, 07B, 08A, 09A đủ căn cứ; 06D mới chốt kỳ khai, còn thiếu danh sách người phụ thuộc."""
    l = qt.tat_ca()
    assert not any(l[m].get("cho") for m in ("04D", "05B", "07A", "07B", "08A", "09A"))
    assert "người phụ thuộc" in l["06D"]["cho"] and "CS-KPI" not in l["06A"]["cho"]
    tq = qt.tham_quyen()
    assert all(tq[q]["TRANG_THAI_NGUON"] == "ĐÃ DUYỆT" and qt.nguoi_duyet(q, d) == ["QLTT"] for q in ("Q-CONG-DON", "Q-KPI-DIEM") for d in ("BAOBI-HN", "MAY-HN", "MAY-HCM"))


@pytest.mark.parametrize("dv,tranh,ai", [("MAY-HN", ["Giám đốc"], "Tổng Giám đốc"), ("MAY-HCM", ["Giám đốc"], "Tổng Giám đốc"), ("BAOBI-HN", ["Giám đốc"], "Tổng Giám đốc"),
                                         ("BAOBI-HN", ["Tổng Giám đốc"], ""), ("MAY-HN", ["Giám đốc", "Tổng Giám đốc"], ""), ("MAY-HN", ["Tổng Giám đốc"], "Giám đốc")])
def test_nguoi_bi_phan_anh_khong_duoc_quyet(ban, dv, tranh, ai):
    """Người bị phản ánh không được trình, không được duyệt, kể cả theo ủy quyền; không còn ai có quyền thì dừng, không tự chọn."""
    so = ban.so()
    w, _ = so.nhan("Tiếp nhận vụ KN-THU-09", "08A", dv, doi_tuong="KN-THU-09")
    so.sua(w["ma"], {"ne_tranh": tranh}, "Theo phiếu tiếp nhận")
    assert not any(t in str(so.lay(w["ma"])["lich_su"]) for t in ("Giám đốc", "'GD'", "'TGD'"))  # nhật ký chung không lộ ai bị phản ánh
    so = ban.di(w["ma"], dung_o="B6")
    if not ai:
        with pytest.raises(LoiHCNS, match="chưa chốt ai quyết thay"):
            so.trinh(w["ma"], "B6", "Kết luận vụ việc")
        return
    so.trinh(w["ma"], "B6", "Kết luận vụ việc")
    assert so.lay(w["ma"])["cho_ai"] == ai
    for uq in (None, {"cua": ai, "giay": "UQ-THU-01", "den": "2027-02-01"}):
        with pytest.raises(LoiHCNS, match="liên quan tới vụ việc"):
            so.duyet(w["ma"], tranh[0], "Tin nhắn thử lúc 09:00", uy_quyen=uq)
    with pytest.raises(LoiHCNS, match="Rút bản trình"):
        so.sua(w["ma"], {"ne_tranh": []}, "Thử bỏ khi đang trình")
    so.duyet(w["ma"], ai, "Tin nhắn thử lúc 09:00")


def test_ne_tranh_chi_dung_cho_khieu_nai(ban):
    so = ban.so()
    a, _ = so.nhan("Duyệt đơn phép NS-THU-03", "05B", "MAY-HN", doi_tuong="NS-THU-03")
    with pytest.raises(LoiHCNS, match="Chỉ vụ khiếu nại"):
        so.sua(a["ma"], {"ne_tranh": ["Giám đốc"]}, "Thử")
    b, _ = so.nhan("Tiếp nhận vụ KN-THU-10", "08A", "MAY-HN", doi_tuong="KN-THU-10")
    with pytest.raises(LoiHCNS, match="ghi bằng chức danh"):
        so.sua(b["ma"], {"ne_tranh": ["Anh Tư"]}, "Thử")


def test_nguoi_quyet_chi_xac_nhan_2026_12_23():
    """Chị xác nhận 23/12/2026: Tổng Giám đốc quyết cho Bao bì, Giám đốc quyết cho Máy, gồm cả duyệt chi ở TP.HCM. HCNS duyệt xóa hồ sơ ứng viên."""
    tq = qt.tham_quyen()
    chung = [r for r in tq.values() if "PN-NGUOIDUYET" in r["NGUON"]]
    assert len(chung) == 19 and all((r["BAOBI-HN"], r["MAY-HN"], r["MAY-HCM"], r["TRANG_THAI_NGUON"]) == ("TGD", "GD", "GD", "ĐÃ DUYỆT") for r in chung)
    assert [qt.nguoi_duyet("Q-CHI", d) for d in ("BAOBI-HN", "MAY-HN", "MAY-HCM")] == [["TGD"], ["GD"], ["GD"]] and not any(qt.dung_quyen("Q-CHI", d, "HCNS") for d in ("BAOBI-HN", "MAY-HN", "MAY-HCM"))
    assert all(qt.nguoi_duyet("Q-DLCN-XOA", d) == ["HCNS"] for d in ("BAOBI-HN", "MAY-HN", "MAY-HCM"))


def test_cau_moi_duyet_dung_so_ban():
    """D1c, 23/12/2026: việc đang trình bản 2 nhưng câu mời chị lại ghi bản 1."""
    assert bang.cau_tra_loi("V-1", 2, "Quản lý nhân sự", True).startswith("“Duyệt V-1, bản 2”")
    assert bang.cau_tra_loi("V-1", 3, "Tổng Giám đốc", False).startswith("“Tổng Giám đốc đã duyệt V-1, bản 3")
    assert "bản" not in bang.cau_tra_loi("V-1", None, "Quản lý nhân sự", True)
