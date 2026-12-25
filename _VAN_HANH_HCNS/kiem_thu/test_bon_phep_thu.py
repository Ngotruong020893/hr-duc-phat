"""Bốn phép thử bắt buộc của đợt nâng cấp NC-20261224, chạy từ đầu tới cuối trên dữ liệu giả. Agent trong tệp này là mô phỏng.

1. Lọc CV: sáu tệp ra ba lượt đủ điều kiện, một trùng, một chờ xác minh, một lỗi đọc; bổ sung vị trí rồi chạy tiếp, không chấm lại hồ sơ cũ.
2. Đối soát: công 0 khác công trống, kỳ chưa chốt thì dừng trước lập lương; sửa một khoản lương nháp thì tìm đúng dòng và đúng số lệch.
3. Phiên bản: bản 1 đã duyệt, đổi nội dung thành bản 2 thì bằng chứng cũ bị chặn; mất kết nối rồi phát lại chỉ ra một kết quả.
4. Dashboard: tồn 5, thêm 3, mở lại 1, hoàn tất 2, hủy 1 thì còn 6, chạy lại ở phiên mới vẫn đúng 6 mã."""
import json
import sys

import openpyxl
import pytest

import dieu_phoi as dp
import ham
import mau_tac_nhan as mau
import tuyen_dung as td
from hop_dong import LoiHopDong
from nen import GOC, LoiHCNS, doc_json
from so import So
from test_dashboard import CONG, NGHI, May, doc, goc_mau, m  # noqa: F401

sys.path.insert(0, str(GOC.parent / "_CONG_CU" / "modules"))
import doi_soat  # noqa: E402

# ---------- phép thử 1 ----------
CAU = "Trực tiếp chào bán máy đóng gói cho nhà máy thực phẩm"
VT = {"VT08": "Nhân viên kinh doanh máy", "VT21": "Kế toán nội bộ"}


def _dot(goc):
    ch = goc / "cau_hinh"
    ch.mkdir(parents=True)
    for v, ten in VT.items():
        (ch / f"{v}.json").write_text(json.dumps({"ma_dot": "DOT-4PT", "phap_nhan": "MAY", "don_vi": "MAY-HN", "ma_vt": v, "ten_vi_tri": ten, "trang_thai_dot": "MO", "tieu_chi": {
            "phien_ban": "THU", "trang_thai": "ĐÃ DUYỆT", "nguoi_duyet": "giả lập", "ngay_duyet": "18/12/2026",
            "danh_sach": [{"ma": "TC1", "mo_ta": f"Đã làm việc của {ten}", "vong": "CV"}, {"ma": "TC2", "mo_ta": "Mức lương mong muốn", "vong": "SO_VAN"}]}}, ensure_ascii=False), encoding="utf-8")
    return ch


def _nhan_dinh(so, r):
    """Agent mô phỏng cho phép thử 1."""
    run, yc = r["run_id"], doc_json(so.v.goc / r["goi"] / "yeu_cau.json")
    a, p, ut = r["agent"], yc["payload"], so.chay[r["run_id"]]["doi_tuong"]
    if a == "nhan-dien-vi-tri":
        return mau.tra(so, run, "needs_input", {"position_id": None, "candidate_position_ids": list(VT)}, issue={"code": "AMBIGUOUS_POSITION", "question": f"Hồ sơ {ut} nộp vị trí nào?"})
    if a == "trich-xuat-cv":
        bc = [{"truong": t, "gia_tri": CAU if t.startswith("TC1") else None, "trich": CAU if t.startswith("TC1") else None, "vi_tri": "p1" if t.startswith("TC1") else None} for t in p["truong_can"]]
        return mau.tra(so, run, "ok", {"application_id": ut, "bang_chung": bc, "khong_doc_duoc": []}, [f"{p['cv_ref']}#p1"])
    if a == "doi-chieu-tieu-chi":
        return mau.tra(so, run, "ok", {"application_id": ut, "doi_chieu": [{"tieu_chi": "TC1", "muc_khop": "DAT", "can_cu": [CAU], "ghi_chu": "Mô phỏng"}]}, [p["ho_so_ref"]])
    return mau.tra(so, run, "ok", {"application_id": ut, "muc_tieu": "Làm rõ", "cau_hoi": [{"tieu_chi": "TC2", "cau_hoi": "Anh/chị mong muốn mức thu nhập bao nhiêu?", "vi_sao": "CV chưa nêu"}]}, [p["doi_chieu_ref"]])


def _het(so, ma):
    for _ in range(30):
        ds = [x for x in dp.chay_tiep(so, ma, 9) if x["goi"]]
        if not ds:
            return {x["doi_tuong"]: x for x in dp.chuoi(so, ma)}
        for x in ds:
            dp.nhan(so, x["run_id"], _nhan_dinh(so, x))
    raise AssertionError("Chuỗi không dừng")


def test_phep_thu_1_loc_cv(ban, tmp_path):
    cv = tmp_path / "cv"
    cv.mkdir()
    chu = lambda ten, vt: f"Hồ sơ giả của ứng viên {ten}\n{'Vị trí ứng tuyển: ' + vt if vt else 'Chưa ghi vị trí'}\nKinh nghiệm\n- {CAU}, 2022 đến 2025.\n"
    for ten, nd in {"a.txt": chu("A", VT["VT08"]), "a_gui_lai.txt": chu("A", VT["VT08"]), "b_kinh_doanh.txt": chu("B", VT["VT08"]), "b_ke_toan.txt": chu("B", VT["VT21"]), "c.txt": chu("C", "")}.items():
        (cv / ten).write_text(nd, encoding="utf-8")
    (cv / "d.pdf").write_bytes(b"tep hong, khong phai pdf")
    so = ban.so()
    w, _ = so.nhan("Lọc sáu CV của đợt thử bắt buộc", "02B", "MAY-HN", "DOT-4PT", "2027-01")
    ma = w["ma"]
    q = td.quet(so, "DOT-4PT", str(cv))
    assert q["tong_tep"] == 6 and len(q["trung"]) == 1 and len(q["chua_doc"]) == 1 and len(q["can_xu_ly"]) == 4
    moc = {k: x["ma"] for k, x in doc_json(so.v.tuyen_dung / "DOT-4PT" / "_M3" / "moc_cv.json")["tep"].items()}
    don = [("A", "a.txt", "VT08"), ("B-KD", "b_kinh_doanh.txt", "VT08"), ("B-KT", "b_ke_toan.txt", "VT21"), ("C", "c.txt", None), ("D", "d.pdf", "VT08")]
    assert {moc[t] for _, t, _ in don if t != "d.pdf"} == set(q["can_xu_ly"])
    dl = {"tep": [{"ma_tep": moc[t], "doc": "KHONG_DOC_DUOC" if t == "d.pdf" else "DOC_DUOC", "ly_do_doc": "tệp hỏng" if t == "d.pdf" else "", "trang": [] if t == "d.pdf" else [(cv / t).read_text(encoding="utf-8")]} for _, t, _ in don],
          "don": [{"ma_don": d, "tep_hien_hanh": moc[t], "dong_y_xu_ly": True, "don_vi": "MAY-HN", "ma_vt": v} for d, t, v in don]}
    (tmp_path / "danh_muc.json").write_text(json.dumps(dl, ensure_ascii=False), encoding="utf-8")
    so.xong_buoc(ma, "B1", "Đã quét sáu tệp", tep=ban.tep("nhap/quet4.md", "Đã quét sáu tệp giả", so))
    dp.nap_cv(so, ma, str(tmp_path / "danh_muc.json"), str(_dot(tmp_path)))
    ds = _het(so, ma)
    du = {k for k, x in ds.items() if x["tinh_trang"] == "CHO_BUOC"}
    assert du == {"A", "B-KD", "B-KT"} and ds["C"]["tinh_trang"] == "CHO_NGUOI" and ds["D"]["tinh_trang"] == "DUNG" and "tệp hỏng" in ds["D"]["cau_hoi"]
    # làm trọn ba hồ sơ đủ điều kiện, trong khi C vẫn chờ
    with pytest.raises(LoiHopDong) as e:  # Agent không được tự trả lời thay nhân sự
        dp.tra_loi(so, ds["C"]["run_id"], "nhan-dien-vi-tri", "tự chọn", "VT08")
    assert e.value.ma == "NOT_AUTHORIZED"
    so.xong_buoc(ma, "B2", "Ba hồ sơ rõ vị trí; C chờ ứng viên trả lời")
    ds = _het(so, ma)
    assert {k: x["tinh_trang"] for k, x in ds.items()} == {"A": "XONG", "B-KD": "XONG", "B-KT": "XONG", "C": "CHO_NGUOI", "D": "DUNG"}
    cu = {k: r["run_id"] for k, r in so.chay.items() if r["doi_tuong"] != "C"}
    # bổ sung vị trí của C ở phiên khác, chạy tiếp đúng mã việc
    dp.tra_loi(so, ds["C"]["run_id"], "HCNS", "Ứng viên trả lời qua điện thoại 09:00 ngày 04/01", "VT21")
    so = ban.so("PHIEN-SAU")
    ds = _het(so, ma)
    assert {k: x["tinh_trang"] for k, x in ds.items()} == {"A": "XONG", "B-KD": "XONG", "B-KT": "XONG", "C": "XONG", "D": "DUNG"}
    assert {k: r["run_id"] for k, r in so.chay.items() if r["doi_tuong"] != "C"} == cu  # A, B không bị chấm lại
    dem = {}
    for r in so.chay.values():
        if r["agent"] == "doi-chieu-tieu-chi":
            dem[r["doi_tuong"]] = dem.get(r["doi_tuong"], 0) + 1
    assert dem == {"A": 1, "B-KD": 1, "B-KT": 1, "C": 1}  # mỗi lượt đối chiếu đúng một lần
    assert all(x["can_cu"] == [CAU] for u in dem for x in dp._moi_nhat_dat(so, ma, "doi-chieu-tieu-chi", u)["doi_chieu"])  # có dẫn chứng chép từ CV
    assert not {b["ma"] for b in so.luong(so.lay(ma))["buoc"] if b["loai"] in ("DUYET", "NGUOI")} & set(so.lay(ma)["buoc"])  # quyết định vẫn của HR


# ---------- phép thử 2 ----------
COT = ["ma", "luong_cong", "lam_them", "phu_cap", "ho_tro", "kpi", "thuong", "bao_hiem", "thue", "khau_tru", "thuc_linh"]


def _nguoi():
    n = doc_json(GOC / "hop_dong" / "vi_du" / "lap-luong-nhap.json")["dat"]["payload"]
    return n | {"nguoi": [n["nguoi"][0] | {"MA_NS": f"T0{i}", "PHU_CAP": pc} for i, pc in ((1, "500.000"), (2, "700.000"), (3, "300.000"))]}


def _soat(goc, dong):
    """Ghi bảng nháp và nguồn phụ cấp ra tệp, rồi đối soát bằng đúng mã của Skill 28 (không dùng lại mã lập lương)."""
    for ten, tieu_de, ds in (("nhap.xlsx", COT, [[d[c] for c in COT] for d in dong]), ("phu_cap.xlsx", ["ma", "phu_cap"], [["T01", 500000], ["T02", 700000], ["T03", 300000]])):
        wb = openpyxl.Workbook()
        for x in [tieu_de, *ds]:
            wb.active.append(x)
        wb.save(goc / ten)
    return doi_soat.doi_soat({"phap_nhan": "MAY", "ky": "2026-12", "bang_luong": {"tep": "nhap.xlsx", "cot": {"ma_nv" if c == "ma" else c: c for c in COT}},
                              "cong_thuc": {"tinh_lai": "luong_cong + lam_them + phu_cap + ho_tro + kpi + thuong - bao_hiem - thue - khau_tru"}, "so_sanh": {"tinh_lai": "thuc_linh"},
                              "nguon": [{"khoan": "Phụ cấp", "truong": "phu_cap", "tep": "phu_cap.xlsx", "cot_ma": "ma", "cot_gia_tri": "phu_cap"}], "truong_thuc_nhan": "thuc_linh"}, goc)


def test_phep_thu_2_cong_va_luong(ban, tmp_path):
    so = ban.so()
    w, _ = so.nhan("Đối chiếu công tháng 12 trước khi lập lương", "05A", "MAY-HN", "", "12/2026")
    so.xong_buoc(w["ma"], "B1", "Đủ dữ liệu")
    dp.nap(so, w["ma"], str(mau.phieu_cong(ban.v.goc / "c", "2027-01-04")))
    dp.chay_tiep(so, w["ma"])
    kq = dp._moi_nhat_dat(so, w["ma"], "doi-soat-cong", "")
    assert [(d["ma_ns"], d["loai"], d["goc"], d["xac_nhan"]) for d in kq["sai_lech"]] == [("NS-02", "LECH", 0.5, 1), ("NS-03", "THIEU_GOC", None, 0)] and kq["so_dong_khop"] == 3
    with pytest.raises(LoiHopDong) as e:  # việc công không được nhảy sang lập lương
        dp.giao(so, w["ma"], "lap-luong-nhap")
    assert e.value.ma == "WRONG_WORKFLOW" and "B5" not in w["buoc"]
    tep = {"DL05-THU-v1": str(GOC / "kiem_thu" / "du_lieu" / "DL05_THAM_SO_thu.csv")}
    pl = _nguoi()
    tt, kq, loi = ham.lap_luong_nhap(pl | {"cong_da_chot": False}, tep)
    assert (tt, kq, loi["code"]) == ("blocked", None, "PERIOD_NOT_CLOSED")  # kỳ chưa chốt: không ra một con số nào
    tt, kq, _ = ham.lap_luong_nhap(pl, tep)
    dong = kq["dong"]
    assert tt == "ok" and [d["ma"] for d in dong] == ["T01", "T02", "T03"]
    r = _soat(tmp_path, dong)
    assert not r["van_de"] and r["chenh_lech"] == 0  # bộ đủ điều kiện: khớp hết
    dong[1]["phu_cap"] += 250000  # cố ý sửa một khoản của một người
    r = _soat(tmp_path, dong)
    assert {(v["van_de"], v["ma_nv"], abs(v["anh_huong"])) for v in r["van_de"]} == {("Chênh khi tính lại: thuc_linh", "T02", 250000), ("Chênh với nguồn: Phụ cấp", "T02", 250000)}
    assert r["ket_luan"] == "CHƯA TRÌNH DUYỆT CHI"


# ---------- phép thử 3 ----------
def test_phep_thu_3_phien_ban_duyet(ban, monkeypatch):
    so = ban.so()
    w, _ = so.nhan("Tờ trình mua bảo hộ, phép thử phiên bản", "10A", "MAY-HN", "TT-4PT", "2027-01")
    ma = w["ma"]
    so = ban.di(ma, dung_o="B4")
    w = so.lay(ma)
    p1 = next(ban.v.goc / b["tep"] for b in w["ban"] if b["buoc"] == "B1")
    b4 = so.trinh(ma, "B4", "Ký tờ trình bản 1") and w["trinh"]
    assert b4["ban"] == 1
    so.duyet(ma, "Giám đốc", "Tin nhắn thử 09:00 ngày 04/01", ban=1)
    ke = so.buoc_san_sang(w)[0]
    p1.write_text("Tờ trình đổi mức tiền sau khi đã duyệt", encoding="utf-8")  # đổi trường trọng yếu
    with pytest.raises(LoiHCNS, match="đã đổi sau khi Giám đốc duyệt bản 1.*Quyết định cũ chỉ gắn với bản đó"):
        so.xong_buoc(ma, ke["ma"], "Đã vào sổ", tep=ban.tep("nhap/so.md", "Đã vào sổ", so) if ke["tep"] else "", bang_chung="Phiếu thử")
    so.lam_lai(ma, "B1", "Mức tiền đổi, cần soát và duyệt lại")
    w = so.lay(ma)
    assert all(d["het_hieu_luc"] for d in w["duyet"]) and [b["ma"] for b in so.buoc_san_sang(w)] == ["B1"]  # chỉ rõ phần phải làm lại: từ B1, qua soát, tới duyệt
    with pytest.raises(LoiHCNS):  # không trình tắt, không dùng lại bằng chứng cũ
        so.trinh(ma, "B4", "Ký tờ trình")
    so = ban.di(ma, dung_o="B4")
    w = so.lay(ma)
    so.trinh(ma, "B4", "Ký tờ trình bản sửa")
    moi = w["trinh"]["ban"]
    assert moi > 1
    with pytest.raises(LoiHCNS, match="Chị duyệt bản 1 nhưng bản đang trình là"):
        so.duyet(ma, "Giám đốc", "Tin nhắn thử 09:00 ngày 04/01", ban=1)
    with pytest.raises(LoiHCNS, match="Vượt quyền"):
        so.duyet(ma, "Tổng Giám đốc", "Tin nhắn thử 10:00", ban=moi)
    so.duyet(ma, "Giám đốc", "Tin nhắn thử 10:00 ngày 04/01", ban=moi)
    # mất kết nối ngay sau khi ghi: bên gọi không nhận được trả lời nên phát lại ở phiên khác
    so = ban.di(ma, dung_o="B6")
    that = So.ghi

    def rot_mang(self, *a, **k):
        that(self, *a, **k)
        raise ConnectionError("mất kết nối")
    monkeypatch.setattr(So, "ghi", rot_mang)
    with pytest.raises(ConnectionError):
        so.xong_buoc(ma, "B6", "Đã giao tờ trình", bang_chung="Người nhận xác nhận 14:00")
    monkeypatch.setattr(So, "ghi", that)
    for i in range(3):
        so = ban.so(f"PHAT-LAI-{i}")
        assert so.xong_buoc(ma, "B6", "Đã giao tờ trình", bang_chung="Người nhận xác nhận 14:00")[1] is False
        so.hoan_tat(ma, "Người nhận tờ trình, bản có số trong hồ sơ")
    sk = [e for e in ban.so("DEM").sk if e["ma"] == ma]
    lam_lai = max(i for i, e in enumerate(sk) if e["loai"] == "LAM_LAI")
    assert sum(e["loai"] == "BUOC" and e["dl"].get("buoc") == "B6" for e in sk[lam_lai:]) == 1 and sum(e["loai"] == "XONG" for e in sk) == 1
    assert not ban.so("DEM").kiem_so()["loi"]


# ---------- phép thử 4 ----------
def test_phep_thu_4_dashboard(m):  # noqa: F811
    goi = lambda d: m.goi(d, vai="QL_HCNS")[1]
    mo = lambda: {x["ma"] for x in goi("/api/viec?chi_so=dang_mo")["viec"]}
    d = goi("/api/hom-nay")
    assert d["doi_soat"]["so"] == {"dau_ky": 5, "moi": 3, "mo_lai": 1, "hoan_tat": 2, "huy": 1, "cuoi_ky": 6} and d["doi_soat"]["khop"]
    sau = mo()
    assert len(sau) == 6
    # việc vừa quá hạn vừa chờ duyệt có mặt ở cả hai danh sách, trong tổng chỉ tính một lần
    qh, cho = ({x["ma"] for x in goi(f"/api/viec?{f}")["viec"]} for f in ("han=qh&tt=MO", "tt=CHO_DUYET"))
    assert NGHI in qh & cho and len(qh | cho | sau) == 6
    so = So(m.v, "THEM-CON")
    con, tt = so.nhan("Thu phiếu làm bù của tổ ba", "05B", "MAY-HN", "Tổ ba", "2026-12", viec_cha=CONG)
    assert tt == "MOI"
    for i in range(3):  # chạy lại ba lần, mỗi lần một phiên mới
        so = So(m.v, f"CHAY-LAI-{i}")
        assert so.nhan("Thu phiếu làm bù của tổ ba", "05B", "MAY-HN", "Tổ ba", "2026-12", viec_cha=CONG)[1] != "MOI"
        m.goi("/api/thao-tac", {"hanh": "thu-lai-tu-dong", "tac_vu": "SAP_HAN"}, vai="QL_HCNS")
        assert mo() == sau and con["ma"] not in sau
        assert goi("/api/hom-nay")["doi_soat"]["so"]["cuoi_ky"] == 6
    # đối chiếu từng mã sau khi lọc: tổng các phần bằng toàn bộ, không trùng, không sót
    for truong, gia in (("cong_ty", ("MAY", "BAOBI")), ("don_vi", ("MAY-HN", "MAY-HCM", "BAOBI-HN"))):
        phan = [{x["ma"] for x in goi(f"/api/viec?chi_so=dang_mo&{truong}={g}")["viec"]} for g in gia]
        assert set.union(*phan) == sau and sum(map(len, phan)) == 6
    that = So(m.v, "DOI-CHIEU")
    assert sau == {k for k, w in that.viec.items() if w["trang_thai"] not in ("HOAN_TAT", "DA_HUY") and not w.get("viec_cha")}
