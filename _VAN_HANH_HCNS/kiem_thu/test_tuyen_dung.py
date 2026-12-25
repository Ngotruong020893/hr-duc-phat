"""Tuyển dụng: quét CV theo mốc, bốn bảng, chạy từ mở đợt tới tiếp nhận bằng chính mã của Skill lọc CV."""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import openpyxl
import pytest

import bien_tap
import tuyen_dung as td
from nen import SKILL_SRC, LoiHCNS, chuan

DOT = "DOT-THU-A"
NGUON = SKILL_SRC / "hr-sang-loc-ung-vien"


@pytest.fixture(scope="session")
def lo_a(tmp_path_factory):
    """Lọc 6 đơn giả bằng mã thật của Skill hr-sang-loc-ung-vien, chạy trên bản sao."""
    d = tmp_path_factory.mktemp("lo_a")
    shutil.copytree(NGUON / "evals" / "nghiem-thu-lo-a-6-don" / "files", d, dirs_exist_ok=True)
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1"}
    for a in (["tiep_nhan.py", "lap", "cv", "tiep_nhan.csv", "lam"],
              ["ban_giao_so_van.py", "loc", "--cau-hinh", "cau_hinh_thu.json", "--danh-muc", "lam/danh_muc.json", "--danh-gia", "danh_gia.json", "--tiep-nhan", "tiep_nhan.csv", "--so", "so.json",
               "--ra", "ra"]):
        r = subprocess.run([sys.executable, str(NGUON / "scripts" / a[0]), *a[1:]], cwd=d, env=env, capture_output=True, text=True, encoding="utf-8")
        assert r.returncode == 0, r.stdout + r.stderr
    return d


def _sua(lo: Path, dich: Path, ham) -> tuple[str, str]:
    dm, kq = (json.loads((lo / p).read_text(encoding="utf-8")) for p in ("lam/danh_muc.json", "ra/ket_qua_loc.json"))
    ham(dm, kq)
    for t, x in (("dm.json", dm), ("kq.json", kq)):
        (dich / t).write_text(json.dumps(x, ensure_ascii=False), encoding="utf-8")
    return str(dich / "dm.json"), str(dich / "kq.json")


def test_quet_cv(ban):
    so, d = ban.so(), ban.v.goc / "cv"
    d.mkdir()
    (d / "a.txt").write_text("CV A", encoding="utf-8")
    (d / "b.txt").write_text("CV B", encoding="utf-8")
    k = td.quet(so, "DOT-1", str(d))
    assert k["lan_dau"] and len(k["co_san"]) == 2 and not k["moi"]
    bao = (ban.v.tuyen_dung / "DOT-1" / "KET_QUA_QUET.md").read_text(encoding="utf-8")
    assert "không được tính là CV mới" in bao and "a.txt" not in bao and not bien_tap.kiem_chu([("1", bao)])["loi"]
    # không đổi gì: không có CV mới, nhưng tệp chưa xử lý vẫn được nhắc
    k = td.quet(so, "DOT-1", str(d))
    assert not k["moi"] and len(k["khong_doi"]) == 2 and len(k["ton_lan_truoc"]) == 2
    # thêm mới, sửa, trùng, đổi tên, hỏng, trống, không phải CV
    (d / "a.txt").write_text("CV A bản mới", encoding="utf-8")
    (d / "b.txt").rename(d / "b_moi.txt")
    (d / "c.txt").write_text("CV C", encoding="utf-8")
    (d / "c_gui_lai.txt").write_text("CV C", encoding="utf-8")
    (d / "hong.pdf").write_bytes(b"khong phai pdf")
    (d / "trong.docx").write_bytes(b"")
    (d / "loi_tat.gsheet").write_text("{}", encoding="utf-8")
    k = td.quet(so, "DOT-1", str(d))
    assert [len(k[x]) for x in ("moi", "sua", "trung", "doi_ten", "chua_doc")] == [1, 1, 1, 1, 2] and (k["khong_phai_cv"], k["tong_tep"]) == (1, 6)
    assert len(k["can_xu_ly"]) == 3
    # tệp hỏng được thay bằng tệp đọc được
    (d / "hong.pdf").unlink()
    (d / "c.txt").unlink()  # mất bản gốc khi chưa xử lý: bản trùng phải lên thay
    k = td.quet(so, "DOT-1", str(d))
    assert len(k["khong_con_thay"]) == 2 and len(k["can_xu_ly"]) == 3
    ma = [x["ma"] for x in json.loads((ban.v.tuyen_dung / "DOT-1" / "_M3" / "moc_cv.json").read_text(encoding="utf-8"))["tep"].values()]
    assert len(ma) == len(set(ma))
    with pytest.raises(LoiHCNS, match="chưa kiểm tra"):
        td.quet(so, "DOT-1", str(d / "khong_co"))


def test_doi_ten_kem_ban_sao(ban):
    so, d = ban.so(), ban.v.goc / "cv"
    d.mkdir()
    (d / "a.txt").write_text("CV A", encoding="utf-8")
    td.quet(so, "DOT-1", str(d))
    (d / "a.txt").rename(d / "x.txt")
    shutil.copy(d / "x.txt", d / "y.txt")
    k = td.quet(so, "DOT-1", str(d))
    assert len(k["doi_ten"]) == 1 and len(k["trung"]) == 1 and len(k["can_xu_ly"]) == 1


def test_bon_bang(ban, lo_a):
    so = ban.so()
    td.quet(so, DOT, str(lo_a / "cv"))
    quet_dau = (ban.v.tuyen_dung / DOT / "KET_QUA_QUET.md").read_text(encoding="utf-8")
    k = td.bon_bang(so, DOT, str(lo_a / "lam/danh_muc.json"), str(lo_a / "ra/ket_qua_loc.json"))
    assert (k["so_tep"], k["so_nguoi"], k["so_luot"]) == (7, 6, 6) and k["de_xuat"] == ["A01"]
    assert {m: t for m, t, _ in k["can_xu_ly"]} == {"A02": "Chưa đủ thông tin", "A03": "Cần rà soát", "A04": "Chưa đủ thông tin", "A05": "Dừng liên hệ", "A06": "Chưa đọc được"}
    wb = openpyxl.load_workbook(k["tep"])
    assert wb.sheetnames[:4] == ["Kết quả từng lượt", "Đối chiếu tiêu chí", "Đề xuất sơ vấn", "Cần xử lý"]
    trich = {r[0]: r[3] or "" for r in wb["Cần xử lý"].iter_rows(min_row=3, values_only=True)}
    assert "chưa từng trực tiếp lập báo giá" in trich["A03"] and not trich["A04"], trich  # chỉ trích phần chưa đạt, không trích phần đã đạt
    luot = {t: {r[0] for r in wb[t].iter_rows(min_row=3, values_only=True)} for t in wb.sheetnames[:4]}
    assert luot["Đề xuất sơ vấn"] | luot["Cần xử lý"] == luot["Kết quả từng lượt"] and not luot["Đề xuất sơ vấn"] & luot["Cần xử lý"] and luot["Đối chiếu tiêu chí"] <= luot["Kết quả từng lượt"]
    chu = chuan(" ".join(str(o) for ws in wb for r in ws.iter_rows(values_only=True) for o in r if o))
    for d in json.loads((lo_a / "lam/danh_muc.json").read_text(encoding="utf-8"))["don"]:
        for x in ("ho_ten", "dien_thoai", "email"):
            assert not d.get(x) or chuan(str(d[x])) not in chu
    assert not bien_tap.kiem_tep(Path(k["tep"]))["loi"]
    # đã xử lý xong thì lần quét sau không nhắc lại
    assert "1 tệp là bản quét hoặc ảnh" in quet_dau
    assert td.quet(so, DOT, str(lo_a / "cv"))["can_xu_ly"] == [] and len(td.quet(so, DOT, str(lo_a / "cv"), toan_kho=True)["can_xu_ly"]) > 0


def test_bon_bang_mo_ho_vi_tri(ban, lo_a):
    def ham(dm, kq):
        c = next(c for c in kq["chi_tiet"] if c["ma_don"] == "A01")
        c.update(trang_thai="CAN_RA_SOAT", ly_do="thiếu pháp nhân, đơn vị hoặc vị trí")
        next(x for x in dm["don"] if x["ma_don"] == "A01")["ma_vt"] = ""
    k = td.bon_bang(ban.so(), DOT, *_sua(lo_a, ban.v.goc, ham))
    assert k["de_xuat"] == [] and dict((m, t) for m, t, _ in k["can_xu_ly"])["A01"] == "Cần xác nhận vị trí"
    assert "A01" not in {r[0] for r in k["bang"]["Đối chiếu tiêu chí"][1]} and "A02" in {r[0] for r in k["bang"]["Đối chiếu tiêu chí"][1]}


@pytest.mark.parametrize("ham,loi", [
    (lambda dm, kq: kq["chi_tiet"].pop(), "Lệch số lượt"),
    (lambda dm, kq: kq["chi_tiet"].append(kq["chi_tiet"][0]), "lặp lại"),
    (lambda dm, kq: kq["loi"].append("câu trích không khớp"), "chưa sửa"),
    (lambda dm, kq: kq["chi_tiet"][0]["can_hoi"].append("Gọi số 0912345678"), "thông tin riêng"),
    (lambda dm, kq: kq["chi_tiet"][0]["ly_do_qua"].append("Bạn " + dm["don"][0]["ho_ten"]), "thông tin riêng")])
def test_bon_bang_chan_sai_lech(ban, lo_a, ham, loi):
    with pytest.raises(LoiHCNS, match=loi):
        td.bon_bang(ban.so(), DOT, *_sua(lo_a, ban.v.goc, ham))
    assert not list((ban.v.tuyen_dung / DOT).glob("*.xlsx"))


def test_dau_den_cuoi(ban, lo_a):
    """Mở đợt → CV mới → sơ vấn, phỏng vấn → thư mời → tiếp nhận, mỗi chặng là một việc nối nhau."""
    so = ban.so()
    a = so.nhan("Mở đợt tuyển", "02A", "MAY-HN", doi_tuong="VT-THU")[0]["ma"]
    ban.di(a)
    so = ban.so()
    so.hoan_tat(a, "HCNS")
    b = so.nhan("Xử lý CV mới", "02B", "MAY-HN", doi_tuong=DOT, ky="04/01/2027", tu_viec=a)[0]["ma"]
    td.quet(so, DOT, str(lo_a / "cv"))
    k = td.bon_bang(so, DOT, str(lo_a / "lam/danh_muc.json"), str(lo_a / "ra/ket_qua_loc.json"))
    ban.di(b, dung_o="B4")
    so = ban.so()
    from nen import bam_tep
    so.ghi("BIEN_TAP", "TEP", {"bam": bam_tep(Path(k["tep"])), "tep": "bon_bang.xlsx", "loai": "bảng", "da_ra": "thử", "canh_bao": 0})
    so.xong_buoc(b, "B4", "6 lượt, 1 đề xuất", tep=k["tep"])
    so.trinh(b, "B5", "Gọi sơ vấn A01")
    so.duyet(b, "HCNS", "Chị trả lời trong phiên lúc 09:00", "Gọi A01")
    so.hoan_tat(b, "HCNS")
    c = so.nhan("Sơ vấn, phỏng vấn", "02D", "MAY-HN", doi_tuong=DOT, tu_viec=b)[0]["ma"]
    with pytest.raises(LoiHCNS, match="chưa có kết quả QUA"):
        so.ghi_vong(c, "A01", "PHONG_VAN", "CHOT", "Hội đồng", "Biên bản")
    so.ghi_vong(c, "A01", "SO_VAN", "QUA", "HCNS", "Phiếu gọi 01")
    so.ghi_vong(c, "A01", "PHONG_VAN", "CHOT", "Hội đồng", "Biên bản 01")
    ban.di(c)
    so = ban.so()
    so.hoan_tat(c, "HCNS")
    e = so.nhan("Thư mời lượt A01", "02E", "MAY-HN", doi_tuong="A01", tu_viec=c)[0]["ma"]
    with pytest.raises(LoiHCNS, match="chưa có kết quả thư mời"):
        td.tiep_nhan(so, e, "A01", "18/01/2027")
    so.ghi_vong(e, "A01", "THU_MOI", "CHUA_TRA_LOI", "Ứng viên", "Đã gửi thư 05/01/2027")
    with pytest.raises(LoiHCNS, match="chưa trả lời"):
        td.tiep_nhan(so, e, "A01", "18/01/2027")
    with pytest.raises(LoiHCNS, match="chưa có kết quả CHOT"):
        so.ghi_vong(e, "A02", "THU_MOI", "NHAN_LOI", "Ứng viên", "Thư trả lời")
    so.ghi_vong(e, "A01", "THU_MOI", "NHAN_LOI", "Ứng viên", "Thư trả lời 06/01/2027")
    w, tt = td.tiep_nhan(so, e, "A01", "18/01/2027")
    assert tt == "MOI" and w["luong"] == "03A" and w["tu_viec"] == e and w["han"] == "2027-01-18"
    assert td.tiep_nhan(so, e, "A01", "18/01/2027")[1] == "DA_CO"
    ban.di(w["ma"])
    ban.so().hoan_tat(w["ma"], "Quản lý trực tiếp")
    assert not ban.so().kiem_so()["loi"]


def test_tac_nhan_noi_bo_loc_cv(ban, tmp_path, lo_a):
    """Đi trọn đường thật: danh mục tiếp nhận của Skill → tác nhân (mô phỏng) → danh_gia.json → mã lọc của Skill → bốn bảng."""
    import dieu_phoi as dp
    import mau_tac_nhan as mau
    from nen import doc_json
    d = tmp_path / "lo"
    shutil.copytree(lo_a, d)
    that = {x["ma_don"]: x for x in doc_json(d / "danh_gia.json")["don"]}
    so = ban.so()
    w = so.nhan("Xử lý CV đợt thử A", "02B", "MAY-HN", doi_tuong=DOT, ky="04/01/2027")[0]
    so.xong_buoc(w["ma"], "B1", "Đã quét", tep=ban.tep("nhap/quet.md", "Đã quét", so))
    dt = {x["ma"]: x for x in dp.nap_cv(so, w["ma"], str(d / "lam/danh_muc.json"), str(d / "cau_hinh_thu.json"))["doi_tuong"]}
    assert {m for m, x in dt.items() if x.get("dung")} >= {"A05", "A06"} and dt["A01"]["position_id"] == "VT-THU"
    so.xong_buoc(w["ma"], "B2", "Đã rõ vị trí")

    def tra_loi(r):
        yc = doc_json(so.v.goc / r["goi"] / "yeu_cau.json")
        p, tc = yc["payload"], that[r["doi_tuong"]]["tieu_chi"][0]
        trich = tc["bang_chung"][0]["trich"] if tc.get("bang_chung") else None
        if r["agent"] == "trich-xuat-cv":
            return mau.tra(so, r["run_id"], "ok", {"application_id": r["doi_tuong"], "khong_doc_duoc": [], "bang_chung": [
                {"truong": p["truong_can"][0], "gia_tri": trich, "trich": trich, "vi_tri": "p1" if trich else None}]})
        if r["agent"] == "doi-chieu-tieu-chi":
            muc = {"Đạt": "DAT", "Có bằng chứng chưa đạt": "TRAI"}.get(tc["ket_qua"], "CHUA_RO" if trich else "KHONG_THAY")
            return mau.tra(so, r["run_id"], "ok", {"application_id": r["doi_tuong"], "doi_chieu": [{"tieu_chi": "BG1", "muc_khop": muc, "can_cu": [trich] if trich else [], "ghi_chu": tc["dien_giai"]}]})
        return mau.tra(so, r["run_id"], "ok", {"application_id": r["doi_tuong"], "muc_tieu": "Hỏi quy mô đơn hàng", "cau_hoi": [
            {"tieu_chi": "QM1", "cau_hoi": "Đơn hàng gần nhất anh/chị báo giá có quy mô khoảng bao nhiêu?", "vi_sao": "CV chưa nêu"}]})
    for _ in range(10):
        g = [x for x in dp.chay_tiep(so, w["ma"], 9) if x["goi"]]
        for x in g:
            dp.nhan(so, x["run_id"], tra_loi(so.chay[x["run_id"]]))
        if not g:
            break
    p = dp.xuat_danh_gia(so, w["ma"], str(d / "cau_hinh_thu.json"))
    r = subprocess.run([sys.executable, str(NGUON / "scripts" / "ban_giao_so_van.py"), "loc", "--cau-hinh", "cau_hinh_thu.json", "--danh-muc", "lam/danh_muc.json", "--danh-gia", str(p), "--tiep-nhan", "tiep_nhan.csv",
                        "--so", "so2.json", "--ra", "ra2"], cwd=d, env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1"}, capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stdout + r.stderr
    td.quet(so, DOT, str(d / "cv"))
    k = td.bon_bang(so, DOT, str(d / "lam/danh_muc.json"), str(d / "ra2/ket_qua_loc.json"))
    assert k["de_xuat"] == ["A01"] and {m: t for m, t, _ in k["can_xu_ly"]}["A03"] == "Cần rà soát"
