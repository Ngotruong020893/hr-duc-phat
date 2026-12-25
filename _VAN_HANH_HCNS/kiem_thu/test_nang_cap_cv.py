"""Nâng cấp 24/12/2026: vị trí theo tên thư mục, tên trường khi trích CV, Skill riêng theo vị trí, nạp nhiều vị trí khi rà kho."""
import copy
import json

import pytest

import danh_muc as dm
import dieu_phoi as dp
import hau_kiem as hk
import mau_tac_nhan as mau
from hop_dong import LoiHopDong
from nen import doc_json


@pytest.mark.parametrize("ten,mong", [
    ("CV TRƯỞNG NHÓM HCNS - VNWs", ["VT06"]), ("CV TN HCNS ĐỢT 3 - VNWs | CV Trưởng nhóm HCNS", ["VT06"]), ("SALE MÁY - HCM 1305", ["VT09"]), ("ADS/CV SALE - HCM", ["VT09"]),
    ("CV SALE - MÁY HN", ["VT08"]), ("ADS/CV SALE MÁY - HN", ["VT08"]), ("CV KẾ TOÁN MÁY ĐP", ["VT21"]), ("CV KẾ TOÁN NỘI BỘ BB", ["VT22"]), ("ADS/KẾ TOÁN HN", ["VT21", "VT22"]),
    ("THU MUA BB 1-11-2026", ["VT19", "VT20"]), ("CV Thu mua Tiếng Trung BB", ["VT19"]), ("CV KẾ TOÁN BB | CV KẾ TOÁN MÁY ĐP", ["VT21", "VT22"]), ("CV KỸ THUẬT HN - 9-9", ["VT16"]),
    ("CV TN Kế toán Máy HN", "Trưởng nhóm kế toán"), ("CV TRƯỞNG NHÓM KT HN", "Trưởng nhóm kế toán"), ("CV HCNS 6-8", "Hành chính nhân sự"), ("CV - HCNS -T09-2026", "Hành chính nhân sự"),
    ("CV TN Kế toán Máy HN | CV KẾ TOÁN BB", None), ("CV KẾ TOÁN HCM", None), ("", None), ("Linh tinh", None)])
def test_thu_muc(ten, mong):
    r = dm.theo_thu_muc(ten)
    assert r.get("vi_tri") == mong if isinstance(mong, list) else mong in r["cho"] if mong else r == {}


def _yc(**them):
    return {"agent": "nhan-dien-vi-tri", "payload": {"application_id": "A", "cv_ref": "CV", "open_roles_ref": "DS", **them}}


def test_nhan_dien_khong_ra_ngoai_thu_muc():
    ng = {"CV": {"trang": ["x"]}, "DS": {"trang": [""], "dl": [{"ma_vt": m} for m in ("VT21", "VT22", "VT08")]}}
    kq = {"status": "ok", "result": {"position_id": "VT08", "candidate_position_ids": ["VT08"]}}
    hk.nhan_dien_vi_tri(_yc(), kq, ng)
    with pytest.raises(LoiHopDong) as e:
        hk.nhan_dien_vi_tri(_yc(vi_tri_theo_thu_muc=["VT21", "VT22"]), kq, ng)
    assert e.value.ma == "OUTSIDE_FOLDER"


@pytest.fixture
def lo(ban, tmp_path):
    """Một đợt rà kho 02C, ba vị trí, sáu hồ sơ giả ở các thư mục khác nhau."""
    ch = tmp_path / "cau_hinh"
    ch.mkdir()
    for vt, ten in (("VT08", "Nhân viên Kinh doanh – Máy"), ("VT21", "Kế toán nội bộ – Máy"), ("VT16", "Kỹ sư kỹ thuật")):
        (ch / f"{vt}.json").write_text(json.dumps({"ma_dot": "DOT-THU-RA", "phap_nhan": "MAY", "don_vi": "MAY-HN", "ma_vt": vt, "ten_vi_tri": ten, "trang_thai_dot": "MO", "tieu_chi": {
            "phien_ban": "THU", "trang_thai": "ĐÃ DUYỆT", "nguoi_duyet": "giả lập", "ngay_duyet": "18/12/2026",
            "danh_sach": [{"ma": "TC1", "mo_ta": f"Kinh nghiệm {ten}", "vong": "CV"}, {"ma": "TC2", "mo_ta": "Kết quả", "vong": "CV"}]}}, ensure_ascii=False), encoding="utf-8")
    thu_muc = {"U1": "CV SALE MÁY - HN", "U2": "CV KẾ TOÁN MÁY ĐP", "U3": "CV TN Kế toán Máy HN", "U4": "CV HCNS 6-8", "U5": "KẾ TOÁN HN", "U6": "CV KẾ TOÁN BB"}
    d = {"tep": [{"ma_tep": f"T{u}", "doc": "DOC_DUOC", "ly_do_doc": "", "trang": [f"Hồ sơ giả {u}. Trực tiếp chào bán máy cho nhà máy thực phẩm, 2022 - 2025"]} for u in thu_muc],
         "don": [{"ma_don": u, "tep_hien_hanh": f"T{u}", "dong_y_xu_ly": True, "don_vi": "MAY-HN", "thu_muc": t} for u, t in thu_muc.items()]}
    mo = tmp_path / "vi_tri.json"
    mo.write_text(json.dumps({"vi_tri": [{"ma_vt": v, "ten": t} for v, t in (("VT08", "Kinh doanh Máy"), ("VT16", "Kỹ thuật"), ("VT21", "Kế toán Máy"), ("VT22", "Kế toán Bao bì"))]}, ensure_ascii=False), encoding="utf-8")
    dm_tep = tmp_path / "danh_muc.json"
    dm_tep.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    so = ban.so()
    w, _ = so.nhan("Rà kho đợt thử", "02C", "MAY-HN", "DOT-THU-RA", "2027-01")
    so.xong_buoc(w["ma"], "B1", "Đã quét", tep=ban.tep("nhap/quet.md", "Đã quét", so))
    return so, w["ma"], {x["ma"]: x for x in dp.nap_cv(so, w["ma"], str(dm_tep), str(ch), str(mo))["doi_tuong"]}


def test_ra_kho_theo_thu_muc(lo):
    so, ma, dt = lo
    assert dt["U1"]["position_id"] == "VT08" and dt["U2"]["position_id"] == "VT21"
    assert "Trưởng nhóm kế toán" in dt["U3"]["dung"] and "Hành chính nhân sự" in dt["U4"]["dung"] and "VT22" in dt["U6"]["dung"]
    assert dt["U5"]["position_id"] is None and dt["U5"]["vi_tri_theo_thu_muc"] == ["VT21", "VT22"]
    ds = {x["doi_tuong"]: x for x in dp.chay_tiep(so, ma, 9)}
    assert ds["U5"]["agent"] == "nhan-dien-vi-tri" and ds["U5"]["goi"]  # Agent nhận diện chạy được ở quy trình rà kho
    chu = (so.v.goc / ds["U5"]["goi"] / "GOI.md").read_text(encoding="utf-8")
    assert [n["loai"] for n in dp.dau_vao(so, ma)["nguon"] if n["ref"].startswith("VTMO")] == ["DL11.VI_TRI"]
    dp.nhan(so, ds["U5"]["run_id"], mau.tra(so, ds["U5"]["run_id"], "needs_input", {"position_id": None, "candidate_position_ids": ["VT21", "VT22"]},
                                            issue={"code": "AMBIGUOUS_POSITION", "question": "Hồ sơ này nộp Kế toán Máy hay Kế toán Bao bì?"}))
    assert "KẾ TOÁN HN" in chu and "ưu tiên hơn chức danh cũ" in chu


def _goi_trich(so, ma, u):
    so.xong_buoc(ma, "B2", "Đã rõ vị trí")
    r, _ = dp.giao(so, ma, "trich-xuat-cv", u)
    return r, (so.v.goc / r["goi"] / "GOI.md").read_text(encoding="utf-8")


@pytest.mark.parametrize("u,skill", [("U1", "loc-cv-sale-may-ha-noi"), ("U2", "loc-cv-ke-toan-may-ha-noi")])
def test_skill_rieng_theo_vi_tri(lo, u, skill):
    so, ma, _ = lo
    r, chu = _goi_trich(so, ma, u)
    assert skill in chu and r["skill_rieng"].startswith(skill + "@")
    assert dp._skill_rieng("trich-xuat-cv", "VT16") is None and dp._skill_rieng("nhan-dien-vi-tri", "VT08") is None


def test_ghi_chu_va_ten_truong(lo):
    so, ma, _ = lo
    r, _ = _goi_trich(so, ma, "U1")
    run, yc = r["run_id"], doc_json(so.v.goc / r["goi"] / "yeu_cau.json")
    t1, t2 = yc["payload"]["truong_can"]
    kq = mau.tra(so, run, "ok", {"application_id": "U1", "khong_doc_duoc": [], "ghi_chu": ["p1: mốc thời gian tách khỏi tên công ty"], "bang_chung": [
        {"truong": "TC1", "gia_tri": "Bán máy cho nhà máy", "trich": "Trực tiếp chào bán máy cho nhà máy thực phẩm", "vi_tri": "p1"}, {"truong": t2, "gia_tri": None, "trich": None, "vi_tri": None}]})
    for sua, loi in ((lambda k: k["result"].update(khong_doc_duoc=["Trang 1: bố cục lẫn dòng"]), "FIELD_NOT_REQUESTED"), (lambda k: k["result"].update(ghi_chu=["x"] * 6), "TOO_MANY_NOTES"),
                     (lambda k: k["result"]["bang_chung"].append(k["result"]["bang_chung"][0]), "DUPLICATE_FIELD"),
                     (lambda k: k["result"]["bang_chung"].append(k["result"]["bang_chung"][0] | {"gia_tri": None, "trich": None, "vi_tri": None}), "DUPLICATE_FIELD")):
        k = copy.deepcopy(kq)
        sua(k)
        with pytest.raises(LoiHopDong) as e:
            hk.trich_xuat_cv(yc, hk.du_ten_truong(k, yc), {n["ref"]: dp.doc_cho_goi(n) for n in dp._nguon_cua(so, r)})
        assert e.value.ma == loi
    hai = copy.deepcopy(kq)  # một trường gồm nhiều ý thì được trích nhiều câu
    hai["result"]["bang_chung"].append(hai["result"]["bang_chung"][0] | {"trich": "chào bán máy cho nhà máy"})
    hk.trich_xuat_cv(yc, hk.du_ten_truong(hai, yc), {n["ref"]: dp.doc_cho_goi(n) for n in dp._nguon_cua(so, r)})
    assert dp.nhan(so, run, kq)[1] == "MOI"
    luu = doc_json(so.v.goc / so.chay[run]["artifact"])["result"]
    assert luu["bang_chung"][0]["truong"] == t1 and luu["ghi_chu"]
    assert dp.nhan(so, run, kq)[1] == "DA_CO"  # nhận lại đúng bản Agent trả thì không ghi thêm
