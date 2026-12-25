"""Dashboard: số khớp danh sách, quyền kiểm ở máy chủ trên từng đường dẫn, thao tác đi đúng cửa."""
import http.client
import json
import shutil
import sys
import threading
import urllib.parse
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC / "dashboard"))
import du_lieu_gia  # noqa: E402
import may_chu  # noqa: E402
from nen import Vung, doc_chan  # noqa: E402
from so import So  # noqa: E402

CONG, CV, NGHI, CV_DEN, HOP, HO_SO = (f"V-270102-0{i}" for i in range(1, 7))
MAT = {NGHI}


@pytest.fixture(scope="module")
def goc_mau(tmp_path_factory):
    v = Vung(duong=str(tmp_path_factory.mktemp("db") / "goc"))
    du_lieu_gia.tao(v)
    return v.goc


class May:
    def __init__(self, v):
        self.v, self.s = v, may_chu.MayChu(0, v)
        self.cong = self.s.server_address[1]
        threading.Thread(target=self.s.serve_forever, daemon=True).start()

    def goi(self, duong, than=None, vai=None, **dau):
        c = http.client.HTTPConnection("127.0.0.1", self.cong, timeout=20)
        h = {"Host": f"127.0.0.1:{self.cong}", **({"Cookie": self.vao(vai)[0], "X-HCNS": self.vao(vai)[1]} if vai else {}), **({"Content-Type": "application/json"} if than is not None else {}), **{k.replace("_", "-"): x for k, x in dau.items()}}
        c.request("POST" if than is not None else "GET", urllib.parse.quote(duong, safe="/?=&%"), json.dumps(than).encode() if than is not None else None, h)
        r = c.getresponse()
        b = r.read()
        c.close()
        return r.status, (json.loads(b) if "json" in r.getheader("Content-Type", "") else b), r

    def vao(self, vai):
        self.nho = getattr(self, "nho", {})
        if vai not in self.nho:
            ma, _, r = self.goi("/api/vao", {"vai": vai})
            assert ma == 200
            ck = r.getheader("Set-Cookie")
            assert "HttpOnly" in ck and "SameSite=Strict" in ck
            c = ck.split(";")[0]
            self.nho[vai] = (c, self.goi("/api/toi", Cookie=c)[1]["ma_chong_gia"])
        return self.nho[vai]


@pytest.fixture
def m(goc_mau, tmp_path):
    shutil.copytree(goc_mau, tmp_path / "v")
    x = May(Vung(duong=str(tmp_path / "v")))
    yield x
    x.s.shutdown()
    x.s.server_close()


@pytest.fixture(scope="module")
def doc(goc_mau):
    """Dùng chung cho các ca chỉ đọc."""
    x = May(Vung(duong=str(goc_mau)))
    yield x
    x.s.shutdown()
    x.s.server_close()


# ---------- số và danh sách ----------
def test_doi_soat_5_3_1_2_1_bang_6(doc):
    d = doc.goi("/api/hom-nay", vai="QL_HCNS")[1]["doi_soat"]
    assert d["so"] == {"dau_ky": 5, "moi": 3, "mo_lai": 1, "hoan_tat": 2, "huy": 1, "cuoi_ky": 6} and d["khop"]


def test_su_kien_trung_va_ba_lan_chay_lai_van_6(m):
    so = So(m.v, "GIA-2")
    # chép nguyên sự kiện hoàn tất thêm một lần, và gọi lại lệnh hoàn tất
    xong = next(e for e in so.sk if e["loai"] == "XONG" and e["ma"] == HOP)
    so.ghi("XONG", HOP, {k: x for k, x in xong["dl"].items()} if "dl" in xong else {"tt": "HOAN_TAT", "ban_giao": "lặp", "mo_ta": "lặp"})
    So(m.v, "GIA-2").hoan_tat(HOP, "lặp")
    for vai_lan in range(3):
        m.goi("/api/thao-tac", {"hanh": "thu-lai-tu-dong", "tac_vu": "SAP_HAN"}, vai="QL_HCNS")
    d = m.goi("/api/hom-nay", vai="QL_HCNS")[1]
    assert d["doi_soat"]["so"]["cuoi_ky"] == 6 and d["doi_soat"]["so"]["hoan_tat"] == 2 and d["doi_soat"]["khop"]
    assert next(t["so"] for t in d["the"] if t["ma"] == "dang_mo") == 6


@pytest.mark.parametrize("vai", list(may_chu.QUYEN))
def test_moi_con_so_mo_dung_danh_sach(doc, vai):
    d = doc.goi("/api/hom-nay", vai=vai)[1]
    for ma, so in [(t["ma"], t["so"]) for t in d["the"]] + list(d["doi_soat"]["so"].items()):
        ds = doc.goi(f"/api/viec?chi_so={ma}", vai=vai)[1]["viec"]
        assert len(ds) == so, ma
        assert len({x["ma"] for x in ds}) == so


def test_loc_ket_hop_khop_so_dem(doc):
    f = "cong_ty=MAY&han=qh&tt=CHO_DUYET"
    ds = doc.goi(f"/api/viec?{f}", vai="QL_HCNS")[1]["viec"]
    assert [x["ma"] for x in ds] == [NGHI]
    d = doc.goi("/api/hom-nay?cong_ty=BAOBI", vai="QL_HCNS")[1]
    assert d["doi_soat"]["so"] == {"dau_ky": 2, "moi": 2, "mo_lai": 0, "hoan_tat": 1, "huy": 1, "cuoi_ky": 2}
    assert next(t["so"] for t in d["the"] if t["ma"] == "dang_mo") == 2 == len(doc.goi("/api/viec?cong_ty=BAOBI&chi_so=dang_mo", vai="QL_HCNS")[1]["viec"])
    for sai in ("han=zz", "chi_so=zz", "tt=zz", "don_vi=zz"):
        assert doc.goi(f"/api/viec?{sai}", vai="QL_HCNS")[1]["viec"] == []


def test_loc_ky_phu_trach_va_tim_khong_dau(doc):
    assert {x["ma"] for x in doc.goi("/api/viec?ky_viec=2026-12", vai="QL_HCNS")[1]["viec"]} == {CONG, HO_SO}
    assert len(doc.goi("/api/viec?phu_trach=HCNS&tt=MO", vai="QL_HCNS")[1]["viec"]) == 6
    assert [x["ma"] for x in doc.goi("/api/viec?tim=cong van", vai="QL_HCNS")[1]["viec"]] == [CV_DEN]


def test_viec_con_khong_vao_tong_nhung_co_trong_chi_tiet(doc):
    ds = doc.goi("/api/viec", vai="QL_HCNS")[1]["viec"]
    assert len(ds) == 9 and next(x for x in ds if x["ma"] == CONG)["con_viec"] == 1
    con = doc.goi(f"/api/viec/{CONG}", vai="QL_HCNS")[1]["viec_con"]
    assert len(con) == 1 and con[0]["ma"] not in {x["ma"] for x in ds}


def test_dung_han_va_mau_so_khong(doc):
    x = doc.goi("/api/hom-nay", vai="QL_HCNS")[1]["doi_soat"]["dung_han"]
    assert (x["tu"], x["mau"], x["thieu_han"]) == (1, 1, 1)
    assert doc.goi("/api/hom-nay?don_vi=MAY-HCM", vai="QL_HCNS")[1]["doi_soat"]["dung_han"]["gia_tri"] == "Chưa có dữ liệu tính"


@pytest.mark.parametrize("ky", ["tuan", "thang"])
def test_ky_tuan_thang_can_so(doc, ky):
    s = doc.goi(f"/api/hom-nay?ky={ky}&moc=2027-01-05", vai="QL_HCNS")[1]["doi_soat"]
    x = s["so"]
    assert x["dau_ky"] + x["moi"] + x["mo_lai"] - x["hoan_tat"] - x["huy"] == x["cuoi_ky"] == 6 and s["khop"] and s["chua_het"]


# ---------- quyền ----------
def test_chua_chon_vai_thi_khong_doc_duoc_gi(doc):
    for d in ("hom-nay", "viec", f"viec/{CONG}", "cho-duyet", "tac-nhan", "du-lieu", "bao-cao?ten=x.md", "xuat"):
        assert doc.goi(f"/api/{d}")[0] == 401
    assert doc.goi(f"/tep/{CONG}/1")[0] == 401
    assert doc.goi("/api/thao-tac", {"hanh": "duyet"})[0] == 401
    assert doc.goi("/api/viec", Cookie="hcns=doan-mo")[0] == 401


def test_giam_doc_may_khong_thay_bao_bi(doc):
    assert {x["ten_dv"] for x in doc.goi("/api/viec", vai="GD_MAY")[1]["viec"]} <= {"Máy Đức Phát – Hà Nội", "Máy Đức Phát – TP.HCM"}
    ma, d, _ = doc.goi(f"/api/viec/{CV_DEN}", vai="GD_MAY")
    ma2, d2, _ = doc.goi("/api/viec/V-999999-99", vai="GD_MAY")
    assert (ma, d) == (ma2, d2) == (404, d)  # không để lộ việc có tồn tại
    assert doc.goi("/api/viec?don_vi=BAOBI-HN", vai="GD_MAY")[1]["viec"] == []
    assert CV_DEN.encode() not in doc.goi("/api/xuat", vai="GD_MAY")[1]


def test_tong_giam_doc_bao_bi_khong_thay_may(doc):
    assert {x["ten_dv"] for x in doc.goi("/api/viec", vai="TGD_BAOBI")[1]["viec"]} == {"Bao bì Đức Phát – Hà Nội"}
    for ma in (CONG, CV, NGHI, HO_SO):
        assert doc.goi(f"/api/viec/{ma}", vai="TGD_BAOBI")[0] == 404
    assert doc.goi(f"/tep/{CONG}/2", vai="TGD_BAOBI")[0] == 404


def test_viec_mat_khong_vao_so_dem_cua_nhan_vien(doc):
    d = doc.goi("/api/hom-nay", vai="NV_HCNS")[1]
    assert d["doi_soat"]["so"]["cuoi_ky"] == 5 and NGHI not in json.dumps(d, ensure_ascii=False)
    assert doc.goi(f"/api/viec/{NGHI}", vai="NV_HCNS")[0] == 404
    assert "NS-THU-09" not in doc.goi("/api/xuat", vai="NV_HCNS")[1].decode("utf-8-sig")


@pytest.mark.parametrize("vai,duong", [("NV_HCNS", "cho-duyet"), ("NV_HCNS", "tac-nhan"), ("GD_MAY", "tac-nhan"), ("TGD_BAOBI", "tac-nhan"), ("GD_MAY", "bao-cao?ten=ngay/2027-01-04.md")])
def test_man_hinh_ngoai_quyen_bi_chan_o_may_chu(doc, vai, duong):
    assert doc.goi(f"/api/{duong}", vai=vai)[0] == 403


def test_noi_dung_tep_mat_khong_bao_gio_ra_trinh_duyet(doc):
    for vai in ("QL_HCNS", "GD_MAY"):
        w = doc.goi(f"/api/viec/{NGHI}", vai=vai)[1]
        assert w["mat"] and not any(b["mo"] for b in w["ban"])
        assert doc.goi(f"/tep/{NGHI}/1", vai=vai)[0] == 404
        assert "Phương án nghỉ việc giả" not in json.dumps([w, doc.goi("/api/cho-duyet", vai=vai)[1]], ensure_ascii=False)
    dong = next(x for x in doc.goi("/api/xuat", vai="QL_HCNS")[1].decode("utf-8-sig").splitlines() if NGHI in x)
    assert "Việc hạn chế" in dong and "NS-THU-09" not in dong


@pytest.mark.parametrize("ten", ["../so_viec/su_kien.jsonl", "..\\so_viec\\su_kien.jsonl", "C:/Windows/win.ini", "../../CLAUDE.md", "khong-co.md"])
def test_duong_dan_vuot_thu_muc_bi_chan(doc, ten):
    assert doc.goi("/api/bao-cao?ten=" + ten, vai="QL_HCNS")[0] == 404


def test_mo_duoc_ban_va_bao_cao_dung_quyen(doc):
    ma, than, r = doc.goi(f"/tep/{CONG}/2", vai="QL_HCNS")
    assert ma == 200 and "NS-02".encode() in than and r.getheader("Content-Disposition").startswith("attachment")
    ds = doc.goi("/api/du-lieu", vai="QL_HCNS")[1]["bao_cao"]
    assert ds and doc.goi("/api/bao-cao?ten=" + ds[0], vai="QL_HCNS")[0] == 200
    assert doc.goi("/api/du-lieu", vai="GD_MAY")[1]["bao_cao"] == []


def test_host_la_va_trang_khac_bi_chan(m):
    assert m.goi("/api/toi", Host="ke-la.example")[0] == 421
    than = {"hanh": "duyet", "ma": CONG, "lan": 11, "ban": 2}
    assert m.goi("/api/thao-tac", than, vai="QL_HCNS", X_HCNS="sai")[0] == 403
    assert m.goi("/api/thao-tac", than, vai="QL_HCNS", Origin="http://ke-la.example")[0] == 403
    assert So(m.v, "K").viec[CONG]["trang_thai"] == "CHO_DUYET"


def test_dau_trang_an_toan(doc):
    r = doc.goi("/")[2]
    assert "default-src 'none'" in r.getheader("Content-Security-Policy") and r.getheader("X-Frame-Options") == "DENY" and r.getheader("Cache-Control") == "no-store"
    js = (GOC / "dashboard" / "app.js").read_text(encoding="utf-8")
    assert "innerHTML" not in js and "eval(" not in js and "http://" not in js and "https://" not in js


# ---------- thao tác ----------
def _lan(m, ma=CONG):
    return So(m.v, "K").viec[ma]["lan"]


def test_duyet_thu_dung_ban_dung_lan(m):
    lan = _lan(m)
    ma, d, _ = m.goi("/api/thao-tac", {"hanh": "duyet", "ma": CONG, "lan": lan, "ban": 2}, vai="QL_HCNS")
    w = So(m.v, "K").viec[CONG]
    assert ma == 200 and "giả lập" in d["tin"] and w["buoc"]["B5"]["tt"] == "XONG" and w["duyet"][-1]["gia_lap"]
    # bấm lần hai: không thêm quyết định thứ hai
    assert m.goi("/api/thao-tac", {"hanh": "duyet", "ma": CONG, "lan": lan, "ban": 2}, vai="QL_HCNS")[0] == 403
    assert len([x for x in So(m.v, "K").viec[CONG]["duyet"] if x["quyet_dinh"] == "Đồng ý"]) == 1


@pytest.mark.parametrize("sua", [{"lan": 1}, {"ban": 1}, {"lan": None}, {"lan": "11"}])
def test_ban_cu_hoac_lan_cu_bi_tu_choi(m, sua):
    than = {"hanh": "duyet", "ma": CONG, "lan": _lan(m), "ban": 2} | sua
    assert m.goi("/api/thao-tac", than, vai="QL_HCNS")[0] in (400, 409)
    assert So(m.v, "K").viec[CONG]["trang_thai"] == "CHO_DUYET"


def test_sai_vai_khong_duyet_duoc_ke_ca_goi_thang(m):
    # người thứ nhất: nhìn thấy nhưng không có quyền quyết; người thứ hai: không được thấy
    assert m.goi("/api/thao-tac", {"hanh": "duyet", "ma": CONG, "lan": _lan(m), "ban": 2}, vai="GD_MAY")[0] == 403
    assert m.goi("/api/thao-tac", {"hanh": "duyet", "ma": NGHI, "lan": _lan(m, NGHI), "ban": 1}, vai="QL_HCNS")[0] == 403
    assert m.goi("/api/thao-tac", {"hanh": "duyet", "ma": CONG, "lan": _lan(m), "ban": 2}, vai="TGD_BAOBI")[0] == 404
    assert m.goi("/api/thao-tac", {"hanh": "duyet", "ma": CONG, "lan": _lan(m), "ban": 2}, vai="NV_HCNS")[0] == 403
    assert So(m.v, "K").viec[CONG]["trang_thai"] == So(m.v, "K").viec[NGHI]["trang_thai"] == "CHO_DUYET"
    assert {x["vai"] for x in doc_chan(m.v)} >= {"GD_MAY", "TGD_BAOBI", "NV_HCNS"}


def test_nguoi_co_quyen_duyet_duoc_viec_mat(m):
    ma, d, _ = m.goi("/api/thao-tac", {"hanh": "duyet", "ma": NGHI, "lan": _lan(m, NGHI), "ban": 1}, vai="GD_MAY")
    assert ma == 200 and So(m.v, "K").viec[NGHI]["buoc"]["B2"]["tt"] == "XONG"


@pytest.mark.parametrize("hanh,tt", [("tra-lai", "TRA_LAI"), ("tu-choi", None)])
def test_tra_lai_va_tu_choi_can_ly_do(m, hanh, tt):
    than = {"hanh": hanh, "ma": CONG, "lan": _lan(m), "ban": 2}
    assert m.goi("/api/thao-tac", than, vai="QL_HCNS")[0] == 400
    assert m.goi("/api/thao-tac", than | {"ly_do": "Thiếu xác nhận tổ hai"}, vai="QL_HCNS")[0] == 200
    w = So(m.v, "K").viec[CONG]
    assert w["trang_thai"] != "CHO_DUYET" and (tt is None or w["trang_thai"] == tt)


def test_bo_sung_va_thao_tac_la(m):
    ma = "V-270105-01"
    assert m.goi("/api/thao-tac", {"hanh": "bo-sung", "ma": ma, "lan": _lan(m, ma), "ly_do": "Đã có bản chụp trong hồ sơ việc"}, vai="QL_HCNS")[0] == 200
    assert So(m.v, "K").viec[ma]["trang_thai"] not in ("CHO_BO_SUNG", "BI_CHAN")
    for h in ("xoa", "", "hoan-tat"):
        assert m.goi("/api/thao-tac", {"hanh": h, "ma": CONG, "lan": _lan(m), "ban": 2}, vai="QL_HCNS")[0] == 400


def test_thu_lai_lan_loi_mot_lan(m):
    d = m.goi("/api/tac-nhan", vai="QL_HCNS")[1]
    lo = [r for r in d["lan_chay"] if r["thu_lai"]]
    assert len(lo) == 1 and lo[0]["kq"] == "LOI"
    so_chay = len(d["lan_chay"])
    assert m.goi("/api/thao-tac", {"hanh": "thu-lai", "run_id": lo[0]["run_id"]}, vai="GD_MAY")[0] == 403
    assert m.goi("/api/thao-tac", {"hanh": "thu-lai", "run_id": lo[0]["run_id"]}, vai="QL_HCNS")[0] == 200
    m.goi("/api/thao-tac", {"hanh": "thu-lai", "run_id": lo[0]["run_id"]}, vai="QL_HCNS")
    d = m.goi("/api/tac-nhan", vai="QL_HCNS")[1]
    assert len(d["lan_chay"]) == so_chay and not any(r["thu_lai"] for r in d["lan_chay"])


def test_man_tac_nhan_du_thong_tin(doc):
    d = doc.goi("/api/tac-nhan", vai="QL_HCNS")[1]
    assert len(d["tac_nhan"]) == 34 and len(d["tu_dong"]) == 7 and not any(t["da_bat"] for t in d["tu_dong"])
    assert {"run_id", "giay", "lan_thu", "kq", "loi_ma"} <= set(d["lan_chay"][0]) and d["bi_chan"]


def test_man_du_lieu_du_nam_loai(doc):
    d = doc.goi("/api/du-lieu", vai="QL_HCNS")[1]
    assert {"Thiếu", "Cũ", "Chưa rõ nghĩa", "Sai phạm vi"} <= {x["loai"] for x in d["van_de"]}
    assert "Mâu thuẫn" in may_chu.LOAI_VD.values()
    for c in d["chi_so"]:
        assert all(c[k] for k in ("ten", "nguon", "don_vi_dem", "moc_chot", "cong_thuc", "loai_tru"))


def test_chi_tiet_va_khac_biet_ban(doc):
    w = next(x for x in doc.goi("/api/cho-duyet", vai="QL_HCNS")[1]["viec"] if x["ma"] == CONG)
    assert w["ban"] == 2 and any(x.startswith("+") and "1 công" in x for x in w["khac"]["dong"]) and w["can_cu"] and w["anh_huong"]
    c = doc.goi(f"/api/viec/{CONG}", vai="QL_HCNS")[1]
    assert c["lich_su"] and c["nguon"] and c["ban_giao"] and c["cho_ai"] == "Quản lý nhân sự"


# ---------- sổ thật ----------
def _that(m):
    m.v.thu = False
    return m


def test_so_that_can_khoa_va_chi_doc(m, monkeypatch):
    _that(m)
    assert m.goi("/api/vao", {"vai": "QL_HCNS"})[0] == 403
    khoa = iter(["khoa-gia-1234"] * 2)
    monkeypatch.setattr(may_chu.getpass, "getpass", lambda *_: next(khoa))
    may_chu.dat_khoa(m.v, "QL_HCNS")
    assert "khoa-gia-1234" not in (m.v.goc / "khoa_vai.json").read_text(encoding="utf-8")
    ma, _, r = m.goi("/api/vao", {"vai": "QL_HCNS", "khoa": "khoa-gia-1234"})
    ck = r.getheader("Set-Cookie").split(";")[0]
    t = m.goi("/api/toi", Cookie=ck)[1]
    assert ma == 200 and not t["thu"] and [x["ma"] for x in t["chon"]] == ["QL_HCNS"]
    assert m.goi(f"/api/viec/{CONG}", Cookie=ck)[1]["thao_tac"] == []
    assert m.goi("/api/thao-tac", {"hanh": "duyet", "ma": CONG, "lan": 11, "ban": 2}, Cookie=ck, X_HCNS=t["ma_chong_gia"])[0] == 403
    assert So(m.v, "K").viec[CONG]["trang_thai"] == "CHO_DUYET"


def test_nhap_sai_khoa_nhieu_lan_bi_khoa_tam(m):
    _that(m)
    assert [m.goi("/api/vao", {"vai": "QL_HCNS", "khoa": "x"})[0] for _ in range(6)] == [403] * 5 + [429]


def test_sau_ma_giong_nhau_o_so_bao_cao_dashboard(m):
    """5 đầu ngày + 3 mới + 1 mở lại − 2 xong − 1 hủy = đúng sáu mã, ở cả ba nơi, kể cả khi thêm việc con, trùng sự kiện, mất kết nối, mở lại phiên."""
    import re

    import bao_cao
    import so as mo_so
    dung = set(So(m.v, "GIA-2").dem_ngay(m.v.ngay().isoformat())["con_mo"])
    assert len(dung) == 6

    def ba_noi(phien):
        so = So(m.v, phien)
        n = m.v.ngay().isoformat()
        trong_so = {w["ma"] for w in so.viec.values() if w["trang_thai"] not in mo_so.DONG and not w.get("viec_cha")}
        chu = bao_cao.chot_ngay(so)[0]
        dong = next(d for d in chu.splitlines() if re.match(r"\| \d+ \| \d+ \| \d+ \| \d+ \| \d+ \| \d+ \|", d))
        web = m.goi("/api/viec?chi_so=dang_mo", vai="QL_HCNS")[1]["viec"]
        return trong_so, set(so.dem_ngay(n)["con_mo"]), dong, {x["ma"] for x in web}, len(web)
    dau = ba_noi("P-A")
    assert dau == (dung, dung, "| 5 | 3 | 1 | 2 | 1 | 6 |", dung, 6)
    so = So(m.v, "P-B")
    goc = so.lay(CV)
    so.nhan("Việc con thêm để thử đếm", "12A", goc["don_vi"], "Việc con", viec_cha=CV)
    xong = next(e for e in so.sk if e["loai"] == "XONG" and so.lay(e["ma"])["trang_thai"] == "HOAN_TAT")
    so.ghi("XONG", xong["ma"], dict(xong["dl"]))
    with open(m.v.goc / "so_viec" / "su_kien.jsonl", "ab") as f:  # mất điện khi đang ghi: một dòng dở ở cuối sổ
        f.write(b'{"stt": 999999, "loai": "TA')
    from nen import LoiHCNS
    with pytest.raises((LoiHCNS, ValueError)):
        So(m.v, "P-C").ghi("TIEP", CV, {"tt": "DANG_XU_LY", "mo_ta": "x"})
    assert "Đã cắt 1 dòng ghi dở" in mo_so.phuc_hoi(m.v)
    sau = ba_noi("P-D")  # phiên mới sau sự cố
    assert sau == dau and not So(m.v, "P-D").kiem_so()["loi"]
    assert m.goi(f"/api/viec/{CV}", vai="QL_HCNS")[1]["viec_con"]
