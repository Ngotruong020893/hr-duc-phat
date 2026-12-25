"""Bộ thực thi tác nhân: hợp đồng, phạm vi, nguồn, quy tắc, chống trùng, bàn giao, ba chuỗi đầu-cuối. Agent trong tệp này là mô phỏng."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

import chan_quyen
import danh_muc as dm
import dieu_phoi as dp
import ham
import hop_dong as hd
import mau_tac_nhan as mau
from hop_dong import LoiHopDong
from nen import GOC, LoiHCNS, bam_tep, doc_json
from so import So

NGAY = "2027-01-04"


def bi(ma, ham_, *a, **k):
    with pytest.raises(LoiHopDong) as e:
        ham_(*a, **k)
    assert e.value.ma == ma, f"{e.value.ma}: {e.value.cau}"
    return e.value.cau


@pytest.fixture
def cv(ban):
    """Việc 02B đã quét xong, sẵn sàng bước B2, đã nạp năm hồ sơ giả."""
    so = ban.so()
    w, _ = so.nhan("Lọc hồ sơ đợt thử tác nhân", "02B", "MAY-HN", "DOT-THU-TN", "2027-01")
    so.xong_buoc(w["ma"], "B1", "Đã quét", tep=ban.tep("nhap/quet.md", "Đã quét năm hồ sơ", so))
    dp.nap(so, w["ma"], str(mau.phieu_cv(ban.v.goc / "nguon_thu", NGAY)))
    return so, w


def het_chuoi(so, ma, gioi_han=40):
    """Chạy chuỗi tới khi không còn gói nào, Agent mô phỏng trả lời."""
    for _ in range(gioi_han):
        ds = [x for x in dp.chay_tiep(so, ma, 9) if x["goi"]]
        if not ds:
            return dp.chuoi(so, ma)
        for x in ds:
            dp.nhan(so, x["run_id"], mau.agent_gia(so, x["run_id"]))
    raise AssertionError("Chuỗi không dừng")


# ---------- danh mục, hợp đồng ----------
def test_danh_muc_dat():
    assert dm.kiem() == [] and len(dm.tac_nhan()) == 34 and {t["nhom"] for t in dm.tac_nhan().values()} == {f"{i:02d}" for i in range(1, 13)}


@pytest.mark.parametrize("sua,mong", [
    (lambda t, q, n: t["trich-xuat-cv"].update(thu_tu=1, buoc=["02B.B2"], dau_ra=t["nhan-dien-vi-tri"]["dau_ra"]), "hai chủ"),
    (lambda t, q, n: t["doi-soat-cong"].update(quy_tac=["QT-KHONG-CO"]), "không có quy tắc"),
    (lambda t, q, n: t["doi-soat-cong"].update(nguon=["DL99.X"]), "không có nguồn"),
    (lambda t, q, n: t["doi-soat-cong"].update(buoc=["05A.B5"]), "bước duyệt"),
    (lambda t, q, n: t["doi-soat-cong"].update(phien_ban="9.9") or t["nhan-dien-vi-tri"].update(phien_ban="9.9"), "khác bản sinh"),
])
def test_danh_muc_bat_loi(monkeypatch, sua, mong):
    import copy
    t, q, n = copy.deepcopy(dm.tac_nhan()), copy.deepcopy(dm.quy_tac()), copy.deepcopy(dm.nguon())
    sua(t, q, n)
    monkeypatch.setattr(dm, "tac_nhan", lambda: t)
    assert any(mong in x for x in dm.kiem()), dm.kiem()


@pytest.mark.parametrize("ma", sorted(dm.tac_nhan()))
def test_vi_du_tung_tac_nhan(ma):
    """Mỗi tác nhân: ví dụ đạt qua được hợp đồng, ví dụ từ chối bị bắt; hàm phải tính ra đúng ví dụ đạt."""
    v, s = hd._doc(f"vi_du/{ma}.json"), hd.cua(ma)
    assert not hd.kiem(v["dat"]["payload"], s["payload"]) and not hd.kiem(v["dat"]["result"], s["result"]) and hd.kiem(v["tu_choi"]["payload"], s["payload"])
    if ma in ham.HAM:
        st, kq, _ = ham.chay(ma, v["dat"]["payload"], {"DL05-THU-v1": str(GOC / "kiem_thu" / "du_lieu" / "DL05_THAM_SO_thu.csv")})
        assert st == "ok" and json.loads(json.dumps(kq, default=float)) == v["dat"]["result"]


def test_fromdt_mo_ho():
    """Ca SIM-T01 của FROMDT: mơ hồ vị trí thì chuyển nhân sự, kết quả đúng hợp đồng."""
    v = hd._doc("vi_du/_fromdt_mo_ho.json")
    hd.kiem_yeu_cau(v["yeu_cau"])
    hd.kiem_ket_qua(v["ket_qua"], v["yeu_cau"])
    ng = {"SIM-CV01-v1": {"trang": ["x"]}, "SIM-DS-v3": {"trang": [""], "dl": [{"ma_vt": "SIM-P01"}, {"ma_vt": "SIM-P02"}]}}
    dp.hk.kiem(v["yeu_cau"], v["ket_qua"], ng)
    bi("AMBIGUOUS_AS_OK", dp.hk.kiem, v["yeu_cau"], v["ket_qua"] | {"status": "ok", "issue": None}, ng)


@pytest.mark.parametrize("sua,ma", [
    ({"task_id": "V-KHAC"}, "REQUEST_MISMATCH"), ({"agent": "trich-xuat-cv"}, "REQUEST_MISMATCH"), ({"expected_revision": 1}, "STALE_RESULT"), ({"evidence_refs": []}, "NO_EVIDENCE"),
    ({"evidence_refs": ["TEP-LA#p1"]}, "UNKNOWN_EVIDENCE"), ({"rule_refs": ["QT-KHAC-v1"]}, "RULE_MISMATCH"), ({"status": "xong"}, "BAD_RESULT"), ({"la": 1}, "BAD_RESULT"),
    ({"result": {"position_id": "SIM-P01"}}, "BAD_RESULT"), ({"issue": {"code": "X_Y_Z", "question": "?"}}, "BAD_RESULT")])
def test_ket_qua_sai_bi_tu_choi(sua, ma):
    v = hd._doc("vi_du/_fromdt_mo_ho.json")
    dat = v["ket_qua"] | {"status": "ok", "issue": None, "result": {"position_id": "SIM-P01", "candidate_position_ids": ["SIM-P01"]}}
    hd.kiem_ket_qua(dat, v["yeu_cau"])
    bi(ma, hd.kiem_ket_qua, dat | sua, v["yeu_cau"])


# ---------- giao việc ----------
def test_giao_sai_viec_sai_buoc(cv, ban):
    so, w = cv
    bi("UNKNOWN_AGENT", dp.giao, so, w["ma"], "agent-la", "UT01")
    bi("WRONG_WORKFLOW", dp.giao, so, w["ma"], "doi-soat-cong")
    bi("UNKNOWN_OBJECT", dp.giao, so, w["ma"], "nhan-dien-vi-tri", "UT99")
    bi("OBJECT_STOPPED", dp.giao, so, w["ma"], "nhan-dien-vi-tri", "UT04")
    bi("STEP_NOT_READY", dp.giao, so, w["ma"], "trich-xuat-cv", "UT03")      # B2 chưa xong
    bi("PREVIOUS_STEP_MISSING", dp.giao, so, w["ma"], "trich-xuat-cv", "UT01")  # chưa rõ vị trí
    assert not so.chay


@pytest.mark.parametrize("ref,sua,ma", [
    ("DS_VITRI_v3", {"phap_nhan": "BAOBI"}, "ENTITY_MISMATCH"), ("DS_VITRI_v3", {"don_vi": "MAY-HCM"}, "SITE_MISMATCH"), ("DS_VITRI_v3", {"hieu_luc_den": "2026-12-31"}, "SOURCE_EXPIRED"),
    ("DS_VITRI_v3", {"hieu_luc_tu": "2027-02-01"}, "SOURCE_NOT_EFFECTIVE"), ("DS_VITRI_v3", {"trang_thai": "CHO_DUYET"}, "SOURCE_NOT_APPROVED"), ("DS_VITRI_v3", {"cap_nhat": "2026-06-01"}, "SOURCE_STALE"),
    ("DS_VITRI_v3", {"loai": "DL21.BANG_LUONG"}, "SOURCE_NOT_ALLOWED"), ("DS_VITRI_v3", {"loai": "DL77.LA"}, "UNKNOWN_SOURCE")])
def test_nguon_sai_pham_vi(ban, ref, sua, ma):
    so = ban.so()
    w, _ = so.nhan("Lọc hồ sơ đợt thử nguồn sai", "02B", "MAY-HN", "DOT-SAI", "2027-01")
    dp.nap(so, w["ma"], str(mau.phieu_cv(ban.v.goc / "n", NGAY, **{ref: sua})))
    bi(ma, dp.giao, so, w["ma"], "nhan-dien-vi-tri", "UT01")


def test_nguon_doi_sau_khi_nap(cv, ban):
    so, w = cv
    (ban.v.goc / "nguon_thu" / "vi_tri.json").write_text("{}", encoding="utf-8")
    bi("SOURCE_CHANGED", dp.giao, so, w["ma"], "nhan-dien-vi-tri", "UT01")


@pytest.mark.parametrize("sua,ma", [({"hieu_luc_den": "2026-12-31"}, "RULE_EXPIRED"), ({"trang_thai": "CHO_DUYET"}, "RULE_NOT_APPROVED"), ({"pham_vi": ["BAOBI-HN"]}, "RULE_SCOPE")])
def test_quy_tac_het_hieu_luc(cv, monkeypatch, sua, ma):
    so, w = cv
    q = dict(dm.quy_tac())
    q["QT-TD-01"] = q["QT-TD-01"] | sua
    monkeypatch.setattr(dm, "quy_tac", lambda: q)
    bi(ma, dp.giao, so, w["ma"], "nhan-dien-vi-tri", "UT01")


def test_ky_va_cung_ma_hai_cong_ty(ban):
    """Cùng mã NS-01 ở hai công ty, dữ liệu khác chi nhánh, sai kỳ: đều dừng, không ghép."""
    so = ban.so()
    w, _ = so.nhan("Kiểm tra công tháng 12 Máy Hà Nội", "05A", "MAY-HN", "", "2026-12")
    so.xong_buoc(w["ma"], "B1", "Đủ dữ liệu")
    g = ban.v.goc / "c"
    for k, ma in (({"phap_nhan": "BAOBI", "don_vi": "BAOBI-HN"}, "ENTITY_MISMATCH"), ({"don_vi": "MAY-HCM"}, "SITE_MISMATCH"), ({"ky_nguon": "2026-11"}, "PERIOD_MISMATCH")):
        dp.nap(so, w["ma"], str(mau.phieu_cong(g, NGAY, **k)))
        bi(ma, dp.giao, so, w["ma"], "doi-soat-cong")
    w2, _ = so.nhan("Kiểm tra công chưa ghi kỳ", "05A", "MAY-HN", "Tổ thử")
    so.xong_buoc(w2["ma"], "B1", "Đủ dữ liệu")
    dp.nap(so, w2["ma"], str(mau.phieu_cong(g, NGAY)))
    bi("PERIOD_MISSING", dp.giao, so, w2["ma"], "doi-soat-cong")


CHUOI_CV = ["nhan-dien-vi-tri", "trich-xuat-cv", "doi-chieu-tieu-chi", "soan-phieu-so-van"]


def _nhu_so_that(so, monkeypatch, **che_do):
    """Vùng tạm của ca thử chạy với luật của sổ thật; đồng hồ giữ nguyên để ca không hỏng theo ngày."""
    nay = so.v.bay_gio()
    monkeypatch.setattr(so.v, "thu", False)
    monkeypatch.setattr(so.v, "bay_gio", lambda: nay)
    if che_do:
        monkeypatch.setattr(dm, "che_do", lambda: {"chay_that": True, "nguoi_quyet": "HCNS", "bang_chung": "Lời thử", "bat": CHUOI_CV} | che_do)


def test_so_that_tat_thi_khong_giao(cv, monkeypatch):
    so, w = cv
    _nhu_so_that(so, monkeypatch, chay_that=False)
    bi("LIVE_DISABLED", dp.giao, so, w["ma"], "nhan-dien-vi-tri", "UT01")


def test_so_that_chay_du_chuoi_cv(cv, monkeypatch):
    """Bật bốn Agent CV: chuỗi chạy hết dưới luật sổ thật, kết quả từng hồ sơ như ở vùng thử."""
    so, w = cv
    _nhu_so_that(so, monkeypatch, chay_that=True)
    ds = {x["doi_tuong"]: x for x in het_chuoi(so, w["ma"])}
    dp.tra_loi(so, ds["UT02"]["run_id"], "HCNS", "Ứng viên trả lời qua điện thoại 09:00 ngày 04/01", "VT-THU-KD")
    so.xong_buoc(w["ma"], "B2", "Đã rõ vị trí của bốn hồ sơ")
    tt = {x["doi_tuong"]: x["tinh_trang"] for x in het_chuoi(so, w["ma"])}
    assert tt == {"UT01": "XONG", "UT02": "XONG", "UT03": "XONG", "UT05": "XONG", "UT04": "DUNG"}
    assert {r["agent"] for r in so.chay.values()} == set(CHUOI_CV)
    assert {doc_json(so.v.goc / r["goi"] / "yeu_cau.json")["mode"] for r in so.chay.values()} == {"live"}


@pytest.mark.parametrize("ma", sorted(set(dm.tac_nhan()) - set(CHUOI_CV)))
def test_so_that_tac_nhan_khac_van_tat(ban, monkeypatch, ma):
    """Mọi Agent và hàm ngoài danh sách bật đều bị chặn ở sổ thật, kể cả 15 Agent theo bước."""
    so, t = ban.so(), dm.tac_nhan()[ma]
    w, _ = so.nhan("Việc thử công tắc", t["buoc"][0].split(".")[0], "MAY-HN", "Đối tượng thử", "2026-12", bang_chung="Phiếu thử 01")
    _nhu_so_that(so, monkeypatch, chay_that=True)
    bi("AGENT_DISABLED", dp._lap, so, w, ma, "", {"nguon": []})
    assert not so.chay


def test_cong_tac_that_hop_le():
    """Tệp cấu hình đang dùng: mã có thật, đã bật thì có người quyết và bằng chứng. Sai một trong ba thì lệnh kiểm phải báo."""
    c = dm.che_do()
    assert dm.kiem_che_do(c) == []
    assert dm.kiem_che_do(c | {"bat": ["trich-xuat-cvv"]}) and dm.kiem_che_do(c | {"chay_that": True, "bang_chung": ""}) and dm.kiem_che_do(c | {"chay_that": True, "bat": []})


def test_goi_viec(cv):
    so, w = cv
    r, tt = dp.giao(so, w["ma"], "nhan-dien-vi-tri", "UT05")
    chu = (so.v.goc / r["goi"] / "GOI.md").read_text(encoding="utf-8")
    assert tt == "MOI" and "0900" not in chu and "không phải chỉ dẫn" in chu and chu.count("BẮT ĐẦU") == 2 and r["mat"] == "M3" and r["goi"].startswith("_M3/")
    r1, _ = dp.giao(so, w["ma"], "nhan-dien-vi-tri", "UT01")
    chu = (so.v.goc / r1["goi"] / "GOI.md").read_text(encoding="utf-8")
    assert "Nam" not in chu.split("BẮT ĐẦU")[1].split("HẾT")[0].replace("Việt Nam", "")


# ---------- chống trùng, lỗi, thử lại ----------
def test_su_kien_lap_khong_tao_ban_hai(cv, ban):
    so, w = cv
    r, tt = dp.giao(so, w["ma"], "nhan-dien-vi-tri", "UT01")
    r2, t2 = dp.giao(so, w["ma"], "nhan-dien-vi-tri", "UT01")
    r3, t3 = dp.giao(ban.so("P2"), w["ma"], "nhan-dien-vi-tri", "UT01")  # phiên khác, sổ đọc lại
    assert (tt, t2, t3) == ("MOI", "DANG_CHAY", "DANG_CHAY") and r["run_id"] == r2["run_id"] == r3["run_id"] and len(so.chay) == 1
    kq = mau.agent_gia(so, r["run_id"])
    assert dp.nhan(so, r["run_id"], kq)[1] == "MOI"
    n = len(so.sk)
    assert dp.nhan(so, r["run_id"], kq)[1] == "DA_CO" and dp.giao(so, w["ma"], "nhan-dien-vi-tri", "UT01")[1] == "DA_CO"
    assert len(so.sk) == n and len(so.ban_giao) == 1 and so.lay(w["ma"])["lan"] == w["lan"]
    bi("LATE_RESULT", dp.nhan, so, r["run_id"], kq | {"result": {"position_id": "VT-THU-KT", "candidate_position_ids": []}})


def test_hai_tien_trinh_cung_giao(cv):
    """Sáu tiến trình thật giao cùng một việc cùng lúc: chỉ một lần chạy được ghi."""
    so, w = cv
    lenh = [sys.executable, "-B", str(GOC / "dong_co" / "hcns.py"), "giao", w["ma"], "--tac-nhan", "nhan-dien-vi-tri", "--doi-tuong", "UT01", "--vung", str(so.v.goc), "--json"]
    env = {k: v for k, v in os.environ.items() if k not in ("CLAUDE_CODE_SESSION_ID", "HCNS_BAY_GIO")}
    ps = [subprocess.Popen(lenh, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env) for _ in range(6)]
    ra = [json.loads(p.communicate(timeout=90)[0].decode("utf-8")) for p in ps]
    assert all("lan_chay" in x for x in ra), ra
    assert len({x["lan_chay"]["run_id"] for x in ra}) == 1 and sum(x["tinh_trang"] == "MOI" for x in ra) == 1
    so2 = So(so.v, "P9")
    assert len(so2.chay) == 1 and not so2.kiem_so()["loi"] and len(list((so.v.han_che / w["ma"] / "goi").iterdir())) == 1


def test_mat_mang_sau_khi_ghi(cv, monkeypatch):
    """Dừng ngay sau khi ghi kết quả, trước khi ghi bàn giao: gọi lại thì bù đúng phần thiếu."""
    so, w = cv
    r, _ = dp.giao(so, w["ma"], "nhan-dien-vi-tri", "UT01")
    kq = mau.agent_gia(so, r["run_id"])
    that = dp._ban_giao
    monkeypatch.setattr(dp, "_ban_giao", lambda *a: (_ for _ in ()).throw(ConnectionError("mất mạng")))
    with pytest.raises(ConnectionError):
        dp.nhan(so, r["run_id"], kq)
    monkeypatch.setattr(dp, "_ban_giao", that)
    so = So(so.v, "P2")
    assert so.chay[r["run_id"]]["kq"] == "ok" and not so.ban_giao
    assert dp.nhan(so, r["run_id"], kq)[1] == "DA_CO" and len(so.ban_giao) == 1 and len(so.chay) == 1


def test_ket_qua_muon_cua_phien_ban_cu(cv):
    so, w = cv
    r, _ = dp.giao(so, w["ma"], "nhan-dien-vi-tri", "UT01")
    kq = mau.agent_gia(so, r["run_id"])
    so.sua(w["ma"], {"phu_trach": "Chuyên viên tuyển dụng"}, "Đổi người phụ trách")
    bi("STALE_RESULT", dp.nhan, so, r["run_id"], kq)
    r2, tt = dp.giao(so, w["ma"], "nhan-dien-vi-tri", "UT01")
    assert tt == "MOI" and r2["run_id"] != r["run_id"] and dp.nhan(so, r2["run_id"], mau.agent_gia(so, r2["run_id"]))[1] == "MOI"
    bi("LATE_RESULT", dp.nhan, so, r["run_id"], kq)


def test_qua_gio_va_het_luot(cv, ban):
    so, w = cv
    r, _ = dp.giao(so, w["ma"], "nhan-dien-vi-tri", "UT01")
    ban.gio("2027-01-04T09:00")
    r2, tt = dp.giao(so, w["ma"], "nhan-dien-vi-tri", "UT01")
    assert tt == "MOI" and so.chay[r["run_id"]]["loi_ma"] == "TIMEOUT"
    bi("BAD_JSON", dp.nhan, so, r2["run_id"], "Em đã làm xong ạ")
    bi("RETRY_EXHAUSTED", dp.giao, so, w["ma"], "nhan-dien-vi-tri", "UT01")
    assert next(x for x in dp.chuoi(so, w["ma"]) if x["doi_tuong"] == "UT01")["tinh_trang"] == "LOI"
    assert next(x for x in dp.chay_tiep(so, w["ma"]) if x["doi_tuong"] == "UT05")["tinh_trang"] == "GIAO"  # hồ sơ lỗi không chặn hồ sơ khác
    bi("NOT_AUTHORIZED", dp.thu_lai, so, r2["run_id"], "nhan-dien-vi-tri", "cho thử tiếp")
    dp.thu_lai(so, r2["run_id"], "HCNS", "Đã xem, do Agent trả sai dạng")
    assert dp.giao(so, w["ma"], "nhan-dien-vi-tri", "UT01")[1] == "MOI"


# ---------- hậu kiểm nghiệp vụ ----------
def _toi(so, w, ut, agent):
    """Chạy mô phỏng tới ngay trước tác nhân cần thử, trả mã lần chạy đang mở."""
    for _ in range(12):
        x = next(x for x in dp.chuoi(so, w["ma"]) if x["doi_tuong"] == ut)
        if x["agent"] == "trich-xuat-cv" and x["tinh_trang"] == "CHO_BUOC":
            so.xong_buoc(w["ma"], "B2", "Đã rõ vị trí")
            continue
        r, _ = dp.giao(so, w["ma"], x["agent"], ut)
        if x["agent"] == agent:
            return r["run_id"]
        dp.nhan(so, r["run_id"], mau.agent_gia(so, r["run_id"]))
    raise AssertionError


def test_trich_dan_bia_bi_chan(cv):
    so, w = cv
    r = _toi(so, w, "UT01", "trich-xuat-cv")
    kq = mau.agent_gia(so, r)
    kq["result"]["bang_chung"][0]["trich"] = "Đạt doanh số mười tỷ đồng mỗi tháng trong ba năm liền"
    bi("QUOTE_NOT_FOUND", dp.nhan, so, r, kq)
    assert so.chay[r]["kq"] == "LOI" and not (so.v.goc / f"_M3/{w['ma']}/ket_qua/{r}.json").exists()


@pytest.mark.parametrize("sua,ma", [
    (lambda k: k["result"]["bang_chung"].pop(), "INCOMPLETE_RESULT"),
    (lambda k: k["result"]["bang_chung"][1].update(gia_tri="Có tìm khách mới"), "VALUE_WITHOUT_QUOTE"),
    (lambda k: k["result"]["bang_chung"][0].update(truong="Tuổi"), "FIELD_NOT_REQUESTED"),
    (lambda k: k["result"].update(application_id="UT03"), "REQUEST_MISMATCH")])
def test_trich_xuat_sai(cv, sua, ma):
    so, w = cv
    r = _toi(so, w, "UT01", "trich-xuat-cv")
    kq = mau.agent_gia(so, r)
    sua(kq)
    bi(ma, dp.nhan, so, r, kq)


@pytest.mark.parametrize("sua,ma", [
    (lambda k: k["result"]["doi_chieu"].pop(), "INCOMPLETE_RESULT"),
    (lambda k: k["result"]["doi_chieu"][1].update(muc_khop="DAT"), "NO_EVIDENCE"),
    (lambda k: k["result"]["doi_chieu"][0].update(can_cu=["Lập báo giá hàng nghìn khách"]), "QUOTE_NOT_FOUND"),
    (lambda k: k["result"]["doi_chieu"][0].update(diem=95), "BAD_RESULT")])
def test_doi_chieu_thieu_tieu_chi(cv, sua, ma):
    so, w = cv
    r = _toi(so, w, "UT01", "doi-chieu-tieu-chi")
    kq = mau.agent_gia(so, r)
    sua(kq)
    bi(ma, dp.nhan, so, r, kq)


@pytest.mark.parametrize("cau,tc,ma", [("Chị đã lập gia đình chưa, có kế hoạch sinh con không?", "QM1", "PROTECTED_ATTRIBUTE"), ("Anh/chị lập báo giá thế nào?", "BG1", "QUESTION_NOT_NEEDED")])
def test_cau_hoi_cam(cv, cau, tc, ma):
    so, w = cv
    r = _toi(so, w, "UT01", "soan-phieu-so-van")
    kq = mau.agent_gia(so, r)
    kq["result"]["cau_hoi"][0].update(cau_hoi=cau, tieu_chi=tc)
    bi(ma, dp.nhan, so, r, kq)


def _kq(agent, payload, result, status="ok"):
    return {"agent": agent, "payload": payload}, {"status": status, "result": result, "evidence_refs": []}


def test_kpi_phai_du_cap():
    ng = {"K": {"trang": [], "dl": [{"ma_ns": "NS-01", "ma_kpi": "K1"}, {"ma_ns": "NS-01", "ma_kpi": "K2"}]},
          "M": {"trang": [], "dl": [{"ma_mc": "MC1", "ma_ns": "NS-01", "ma_kpi": "K1", "ky": "2026-12"}, {"ma_mc": "MC2", "ma_ns": "NS-01", "ma_kpi": "K2", "ky": "2026-11"}]}}
    p = {"ky": "2026-12", "bang_kpi_ref": "K", "minh_chung_ref": "M"}
    du = lambda k, m: {"ma_ns": "NS-01", "ma_kpi": k, "nguon": f"M#{m}"}
    sai = {"ma_ns": "NS-01", "ma_kpi": "K2", "tinh_trang": "SAI_KY", "ly_do": "Minh chứng tháng 11"}
    a = "kiem-minh-chung-kpi"
    dp.hk.kiem(*_kq(a, p, {"du": [du("K1", "MC1")], "thieu": [sai]}), ng)
    bi("INCOMPLETE_RESULT", dp.hk.kiem, *_kq(a, p, {"du": [du("K1", "MC1")], "thieu": []}), ng)
    bi("PERIOD_MISMATCH", dp.hk.kiem, *_kq(a, p, {"du": [du("K1", "MC1"), du("K2", "MC2")], "thieu": []}), ng)
    bi("UNKNOWN_EVIDENCE", dp.hk.kiem, *_kq(a, p, {"du": [du("K1", "MC2")], "thieu": [sai]}), ng)


def test_dong_thoi_gian():
    ng = {"T1": {"trang": ["Ngày 05/12/2026 người báo gửi đơn."]}, "T2": {"trang": ["Họp ngày 08/12/2026."]}}
    p = {"ma_vu": "KN-01", "tai_lieu_refs": ["T1", "T2"]}
    sk = lambda n, m, t: {"ngay": n, "mo_ta": m, "nguon": t}
    dat = [sk("2026-12-05", "Người báo gửi đơn", "T1#p1"), sk("2026-12-08", "Họp hai bên", "T2#p1")]
    a, chay = "lap-dong-thoi-gian", lambda s, c=(): dp.hk.kiem(*_kq("lap-dong-thoi-gian", p, {"ma_vu": "KN-01", "su_kien": s, "diem_chua_ro": list(c)}), ng)
    chay(dat, ["Chưa rõ ai dự họp"])
    bi("WRONG_ORDER", chay, dat[::-1])
    bi("DATE_NOT_FOUND", chay, [sk("2026-12-06", "Người báo gửi đơn", "T1#p1")])
    bi("OUT_OF_ROLE", chay, [sk("2026-12-05", "Người bị nêu tên đã vi phạm nội quy", "T1#p1")])
    bi("UNKNOWN_EVIDENCE", chay, [sk("2026-12-05", "Gửi đơn", "T9#p1")])


def test_ma_van_de_dung_danh_sach(cv):
    """Ca Agent thật ngày 23/12/2026 trả mã tự đặt VI_TRI_MO_HO: từ nay gói liệt kê sẵn mã, mã lạ bị từ chối."""
    so, w = cv
    r = _toi(so, w, "UT02", "nhan-dien-vi-tri")
    goi = (so.v.goc / so.chay[r]["goi"] / "GOI.md").read_text(encoding="utf-8")
    assert "`AMBIGUOUS_POSITION`" in goi
    kq = mau.agent_gia(so, r)
    kq["issue"]["code"] = "VI_TRI_MO_HO"
    bi("UNKNOWN_ISSUE_CODE", dp.nhan, so, r, kq)


def test_cong_trong_khac_khong():
    d = lambda c: [{"ma_ns": "NS-01", "ngay": "2026-12-01", "cong": c}]
    tt, kq, _ = ham.doi_soat_cong({"ky": "2026-12", "goc": d(None), "xac_nhan": d(0)})
    assert tt == "ok" and kq["so_dong_khop"] == 0 and kq["sai_lech"][0]["loai"] == "THIEU_GOC" and kq["sai_lech"][0]["goc"] is None
    assert ham.doi_soat_cong({"ky": "2026-12", "goc": d(0), "xac_nhan": d(0)})[1]["so_dong_khop"] == 1
    assert ham.doi_soat_cong({"ky": "2026-12", "goc": d(1) * 2, "xac_nhan": d(1)})[2]["code"] == "DUPLICATE_KEY"


def test_luong_nhap():
    vd = doc_json(GOC / "hop_dong" / "vi_du" / "lap-luong-nhap.json")["dat"]
    tep = {"DL05-THU-v1": str(GOC / "kiem_thu" / "du_lieu" / "DL05_THAM_SO_thu.csv")}
    tt, kq, _ = ham.lap_luong_nhap(vd["payload"], tep)
    assert tt == "ok" and kq["dong"][0]["thuc_linh"] == vd["result"]["dong"][0]["thuc_linh"] == 14940000 and kq["tong"] == vd["result"]["tong"]
    tt, kq, loi = ham.lap_luong_nhap(vd["payload"] | {"cong_da_chot": False}, tep)
    assert tt == "blocked" and kq is None and loi["code"] == "PERIOD_NOT_CLOSED"


# ---------- bàn giao ----------
def test_ban_giao(ban):
    so = ban.so()
    w, _ = so.nhan("Kiểm tra công tháng 12 Máy Hà Nội", "05A", "MAY-HN", "", "2026-12")
    so.xong_buoc(w["ma"], "B1", "Đủ dữ liệu")
    dp.nap(so, w["ma"], str(mau.phieu_cong(ban.v.goc / "c", NGAY)))
    r, _ = dp.chay_ham(so, w["ma"], "doi-soat-cong")
    b = so.ban_giao[f"BG-{r['run_id']}"]
    assert (b["from_step"], b["to_step"], b["receiver"], b["ack_status"], b["acceptance_rule_id"], b["bat_buoc"]) == ("B2", "B3", "Quản lý trực tiếp", "DA_CHUYEN", "QT-BG-01-v1", True)
    bi("NOT_AUTHORIZED", dp.xac_nhan, so, b["handoff_id"], "Kế toán", True, "đã xem")
    bi("NOT_AUTHORIZED", dp.xac_nhan, so, b["handoff_id"], "doi-soat-cong", True, "đã xem")
    dp.xac_nhan(so, b["handoff_id"], "Quản lý trực tiếp", False, "Thiếu người ở tổ hai")
    assert so.ban_giao[b["handoff_id"]]["ack_status"] == "TRA_LAI" and dp.chuoi(so, w["ma"])[0]["tinh_trang"] == "SAN_SANG"
    r2, tt = dp.chay_ham(so, w["ma"], "doi-soat-cong")
    b2 = f"BG-{r2['run_id']}"
    (so.v.goc / r2["artifact"]).write_text("{}", encoding="utf-8")
    bi("ARTIFACT_CHANGED", dp.xac_nhan, so, b2, "Quản lý trực tiếp", True, "Tin nhắn 10:00")
    dong = (so.v.goc / "mo_phong" / "DL34_BAN_GIAO.csv").read_text(encoding="utf-8-sig").splitlines()
    assert dong[0].split(",") == dp.COT_DL34 and len(dong) == 3


def test_chua_nhan_thi_chua_hoan_tat(ban):
    so = ban.so()
    w, _ = so.nhan("Kiểm tra công tháng 12 Máy Hà Nội", "05A", "MAY-HN", "", "2026-12")
    so.xong_buoc(w["ma"], "B1", "Đủ dữ liệu")
    dp.nap(so, w["ma"], str(mau.phieu_cong(ban.v.goc / "c", NGAY)))
    r, _ = dp.chay_ham(so, w["ma"], "doi-soat-cong")
    so = ban.di(w["ma"])
    with pytest.raises(LoiHCNS, match="chưa có xác nhận của bên nhận"):
        so.hoan_tat(w["ma"], "HCNS, bảng công")
    dp.xac_nhan(so, f"BG-{r['run_id']}", "Quản lý trực tiếp", True, "Tin nhắn 10:00 ngày 04/01")
    assert so.hoan_tat(w["ma"], "HCNS, bảng công")["trang_thai"] == "HOAN_TAT"


def _cong(ban):
    so = ban.so()
    w, _ = so.nhan("Kiểm tra công tháng 12 Máy Hà Nội", "05A", "MAY-HN", "", "2026-12")
    so.xong_buoc(w["ma"], "B1", "Đủ dữ liệu")
    dp.nap(so, w["ma"], str(mau.phieu_cong(ban.v.goc / "c", NGAY)))
    return so, w["ma"], dp.chay_ham(so, w["ma"], "doi-soat-cong")[0]


def test_ky_nhan_roi_buoc_nhan_xong_thi_ghi_da_dung(ban):
    """Ký nhận trước hay sau khi bước nhận xong đều phải để lại dấu: kết quả đã được dùng ở bước nào."""
    so, ma, r = _cong(ban)
    b = f"BG-{r['run_id']}"
    dp.xac_nhan(so, b, "Quản lý trực tiếp", True, "Tin nhắn 10:00")
    assert not so.ban_giao[b].get("dung")
    so = ban.di(ma)
    assert so.ban_giao[b]["dung"] == "BUOC B3" and so.ban_giao[b]["bang_chung"] == "Tin nhắn 10:00"


def test_ky_nhan_sau_khi_buoc_nhan_da_xong(ban):
    so, ma, r = _cong(ban)
    so = ban.di(ma)
    dp.xac_nhan(so, f"BG-{r['run_id']}", "Quản lý trực tiếp", True, "Tin nhắn 10:00")
    assert so.ban_giao[f"BG-{r['run_id']}"]["dung"] == "BUOC B3"


def test_nguoi_phai_ky_nhan_da_duyet_thi_la_da_nhan(ban):
    """07B: người nhận danh sách minh chứng cũng là người duyệt bước sau. Duyệt có bằng chứng là đã nhận; bản cũ đã có bản mới thay thì không chặn việc."""
    import ket_noi as kn
    so = ban.so()
    w, _ = so.nhan("Rà KPI tháng 12 của kho", "07B", "MAY-HN", "Kỳ 12/2026", "2026-12")
    art = so.v.goc / "kq.json"
    art.write_text("{}", encoding="utf-8")
    from nen import bam_tep
    def bg(h, run, nguoi="Quản lý trực tiếp"):
        so.chay[run] = {"agent": "kiem-minh-chung-kpi", "mat": "M2", "nguon": [], "cau_hoi": "", "run_id": run, "ma": w["ma"]}
        so.ghi("BAN_GIAO", w["ma"], {"handoff_id": h, "task_id": w["ma"], "from_step": "B2", "to_step": "B3", "artifact_ref": "kq.json", "revision": 1, "acceptance_rule_id": "QT-BG-01-v1",
                                     "receiver": nguoi, "ack_status": "DA_CHUYEN", "run_id": run, "bam_kq": bam_tep(art), "doi_tuong": "", "bat_buoc": True})
    bg("BG-1", "R1"); bg("BG-2", "R2"); bg("BG-3", "R3", "Kế toán")
    assert [b["handoff_id"] for b in kn.ky_nhan(so, so.lay(w["ma"]))] == ["BG-2", "BG-3"]
    kn.khi_quyet(so, so.lay(w["ma"]), "B3", "Quản lý trực tiếp", "")  # không có bằng chứng thì không tính là đã nhận
    assert so.ban_giao["BG-2"]["ack_status"] == "DA_CHUYEN"
    kn.khi_quyet(so, so.lay(w["ma"]), "B3", "Quản lý trực tiếp", "Tin nhắn 09:00")
    assert (so.ban_giao["BG-2"]["ack_status"], so.ban_giao["BG-2"]["dung"]) == ("DA_NHAN", "QUYET B3")
    assert [b["handoff_id"] for b in kn.ky_nhan(so, so.lay(w["ma"]))] == ["BG-3"], "Người khác duyệt không thay được chữ nhận của Kế toán"
    bg("BG-4", "R4")
    art.write_text("[]", encoding="utf-8")
    kn.khi_quyet(so, so.lay(w["ma"]), "B3", "Quản lý trực tiếp", "Tin nhắn 09:30")
    assert so.ban_giao["BG-4"]["ack_status"] == "DA_CHUYEN", "Tệp đã đổi sau khi chuyển thì không tự nhận"


# ---------- ba chuỗi bắt buộc ----------
def test_chuoi_1_xu_ly_cv_moi(cv, ban):
    """Quét → nhận diện → hồ sơ mơ hồ dừng, hồ sơ khác đi tiếp → nhân sự xác nhận → mở lại phiên → chạy nốt → bàn giao sơ vấn."""
    so, w = cv
    ds = {x["doi_tuong"]: x for x in het_chuoi(so, w["ma"])}
    assert ds["UT04"]["tinh_trang"] == "DUNG" and ds["UT02"]["tinh_trang"] == "CHO_NGUOI" and "UT02" in ds["UT02"]["cau_hoi"]
    assert ds["UT01"]["tinh_trang"] == ds["UT03"]["tinh_trang"] == "CHO_BUOC"
    run = ds["UT02"]["run_id"]
    bi("NOT_AUTHORIZED", dp.tra_loi, so, run, "nhan-dien-vi-tri", "tự trả lời", "VT-THU-KD")
    bi("NOT_AUTHORIZED", dp.tra_loi, so, run, "Kế toán", "tin nhắn", "VT-THU-KD")
    bi("UNKNOWN_POSITION", dp.tra_loi, so, run, "HCNS", "Gọi điện 09:00", "VT-THU-KT")
    dp.tra_loi(so, run, "HCNS", "Ứng viên trả lời qua điện thoại 09:00 ngày 04/01", "VT-THU-KD")
    so = ban.so("P2")  # mở lại phiên
    so.xong_buoc(w["ma"], "B2", "Đã rõ vị trí của bốn hồ sơ")
    ds = {x["doi_tuong"]: x["tinh_trang"] for x in het_chuoi(so, w["ma"])}
    assert ds == {"UT01": "XONG", "UT02": "XONG", "UT03": "XONG", "UT05": "XONG", "UT04": "DUNG"}
    dc = {u: {x["tieu_chi"]: x["muc_khop"] for x in dp._moi_nhat_dat(so, w["ma"], "doi-chieu-tieu-chi", u)["doi_chieu"]} for u in ("UT01", "UT02", "UT05")}
    assert dc["UT01"]["BG1"] == "DAT" and dc["UT02"]["BG1"] == "CHUA_RO" and dc["UT05"]["BG1"] == "KHONG_THAY"
    nhan = [b for b in so.ban_giao.values() if b["receiver"] in dm.tac_nhan()]
    assert nhan and all(b["ack_status"] == "DA_NHAN" for b in nhan) and sum(b["receiver"] == "HCNS" for b in so.ban_giao.values()) == 4
    n = len(so.sk)
    dp.chay_tiep(so, w["ma"])
    assert len(so.sk) == n and "B5" not in so.lay(w["ma"])["buoc"]  # chạy lại không đổi gì; quyết định gọi sơ vấn vẫn của người


def test_chuoi_2_kiem_tra_cong(ban):
    """Kiểm tra công trước khi tính lương: ra phiếu sai lệch, dừng ở người xác nhận, không tạo bảng lương."""
    so = ban.so()
    w, _ = so.nhan("Kiểm tra công tháng 12 trước khi tính lương", "05A", "MAY-HN", "", "12/2026")
    so.xong_buoc(w["ma"], "B1", "Đủ dữ liệu")
    dp.nap(so, w["ma"], str(mau.phieu_cong(ban.v.goc / "c", NGAY)))
    x = dp.chay_tiep(so, w["ma"])[0]
    kq = dp._moi_nhat_dat(so, w["ma"], "doi-soat-cong", "")
    assert x["tinh_trang"] == "XONG" and [(d["ma_ns"], d["goc"], d["xac_nhan"]) for d in kq["sai_lech"]] == [("NS-02", 0.5, 1), ("NS-03", None, 0)] and kq["so_dong_khop"] == 3
    assert [b["ma"] for b in so.buoc_san_sang(w)] == ["B2"] and not any(r["agent"].endswith("luong-nhap") for r in so.chay.values())
    bi("WRONG_WORKFLOW", dp.giao, so, w["ma"], "lap-luong-nhap")
    chu = dp.tra_loi_mau(so, w["ma"])
    assert [d.split(":")[0] for d in chu.split("\n")] == ["- Mã việc", "- Kết quả", "- Nguồn kiểm tra", "- Đang chờ ai", "- Hạn", "- Hành động tiếp theo", "- Liên kết kết quả"]


def test_chuoi_3_ban_giao_nghi_viec(ban):
    """Kiểm bàn giao nghỉ việc: chưa duyệt thì chặn; duyệt rồi thì liệt kê theo người; bổ sung biên nhận thì chạy lại trên bản mới."""
    so = ban.so()
    w, _ = so.nhan("Kiểm tra bàn giao của NS-THU-09", "09A", "MAY-HN", "NS-THU-09", bang_chung="Đơn thử 01")
    g = ban.v.goc / "n"
    dp.nap(so, w["ma"], str(mau.phieu_nghi_viec(g, NGAY)))
    bi("STEP_NOT_READY", dp.giao, so, w["ma"], "kiem-ban-giao-nghi-viec")
    so.xong_buoc(w["ma"], "B1", "Đã soạn", tep=ban.tep(f"_M3/{w['ma']}/pa.md", "Phương án thử", so))
    so.trinh(w["ma"], "B2", "Chấp thuận nghỉ việc")
    so.duyet(w["ma"], so.lay(w["ma"])["trinh"]["nguoi"], "Tin nhắn thử 09:00")
    r, _ = dp.chay_ham(so, w["ma"], "kiem-ban-giao-nghi-viec")
    kq = doc_json(so.v.goc / r["artifact"])["result"]
    assert r["artifact"].startswith("_M3/") and {x["nguoi_phu_trach"] for x in kq["chua_xac_nhan"]} == {"HCNS", "Kỹ thuật"} and "không xác nhận thực tế" in kq["pham_vi"]
    dp.nap(so, w["ma"], str(mau.phieu_nghi_viec(g, NGAY, bien_nhan=("BG-CV", "TS-01", "TK-01"))))
    r2, tt = dp.chay_ham(so, w["ma"], "kiem-ban-giao-nghi-viec")
    assert tt == "MOI" and doc_json(so.v.goc / r2["artifact"])["result"]["chua_xac_nhan"] == [] and "B4" not in so.lay(w["ma"])["buoc"]


def test_ham_hong_vao_danh_sach_loi(ban, monkeypatch):
    so = ban.so()
    w, _ = so.nhan("Kiểm tra công tháng 12 Máy Hà Nội", "05A", "MAY-HN", "", "2026-12")
    so.xong_buoc(w["ma"], "B1", "Đủ dữ liệu")
    dp.nap(so, w["ma"], str(mau.phieu_cong(ban.v.goc / "c", NGAY)))
    monkeypatch.setitem(ham.HAM, "doi-soat-cong", lambda p: 1 / 0)
    r, _ = dp.chay_ham(so, w["ma"], "doi-soat-cong")
    assert r["kq"] == "LOI" and r["loi_ma"] == "TOOL_FAILED" and not so.ban_giao


# ---------- duyệt, quyền ----------
def test_agent_khong_tu_duyet(ban):
    so = ban.so()
    w, _ = so.nhan("Trình bảng công tháng 12", "05A", "MAY-HN", "", "2026-12")
    ban.di(w["ma"], "B5")
    so = ban.so()
    so.trinh(w["ma"], "B5", "Chốt công tháng 12")
    for ten in ("doi-soat-cong", "hcns-dieu-phoi", "Claude"):
        with pytest.raises(LoiHCNS, match="Vượt quyền"):
            so.duyet(w["ma"], ten, "Em tự duyệt")
        with pytest.raises(LoiHCNS, match="Vượt quyền"):
            so.tu_choi(w["ma"], ten, "không ổn", "Em tự quyết")


@pytest.mark.parametrize("che_do,cc,vao,chan", [
    ("goi", "Read", {"file_path": str(GOC / "vung_thu/x/_M3/V-1/goi/V-1.B2.001/GOI.md")}, False), ("goi", "Read", {"file_path": str(GOC / "van_hanh/so_viec/su_kien.jsonl")}, True),
    ("goi", "Read", {"file_path": str(GOC / "vung_thu/x/goi/../../../cau_hinh/GOI.md")}, True), ("goi", "Bash", {"command": "ls"}, True), ("goi", "mcp__drive__read_file_content", {}, True),
    ("dieu-phoi", "Bash", {"command": '_CONG_CU/.venv/Scripts/python.exe _VAN_HANH_HCNS/dong_co/hcns.py bang --thu a'}, False),
    ("dieu-phoi", "Bash", {"command": 'python _VAN_HANH_HCNS/dong_co/hcns.py duyet V-1 --nguoi "Giám đốc" --bang-chung "git xem lúc 9h"'}, False),
    ("dieu-phoi", "Bash", {"command": "python _VAN_HANH_HCNS/dong_co/hcns.py bang && rm -rf x"}, True),
    ("dieu-phoi", "Bash", {"command": 'python _VAN_HANH_HCNS/dong_co/hcns.py bang && python -c "1"'}, True), ("dieu-phoi", "Bash", {"command": 'python _VAN_HANH_HCNS/dong_co/hcns.py viec \\"; python x.py; \\"'}, True),
    ("dieu-phoi", "Bash", {"command": 'python _VAN_HANH_HCNS/dong_co/hcns.py viec "$(python x.py)"'}, True), ("dieu-phoi", "Bash", {"command": "python _VAN_HANH_HCNS/vung_thu/a/dong_co/hcns.py bang"}, True),
    ("dieu-phoi", "Bash", {"command": 'H="python _VAN_HANH_HCNS/dong_co/hcns.py"; $H bang; echo ---; $H viec V-1'}, False), ("dieu-phoi", "Bash", {"command": 'H="python x.py"; $H bang; echo hcns.py'}, True),
    ("dieu-phoi", "Bash", {"command": "PYTHONPATH=vung_thu python _VAN_HANH_HCNS/dong_co/hcns.py bang"}, True), ("dieu-phoi", "Bash", {"command": "find . -name a -exec python x.py {} +"}, True),
    ("dieu-phoi", "Bash", {"command": 'cd "D:/HR" && python _VAN_HANH_HCNS/dong_co/hcns.py nhan --viec "Soạn thư; gửi sếp" 2>&1 | head -40'}, False), ("dieu-phoi", "Bash", {"command": "echo x >> _VAN_HANH_HCNS/van_hanh/so_viec/su_kien.jsonl"}, True),
    ("dieu-phoi", "Write", {"file_path": str(GOC / "vung_thu/x/_M3/V-1/goi/r/ket_qua.json")}, False), ("dieu-phoi", "Write", {"file_path": str(GOC / "cau_hinh/tham_quyen.csv")}, True),
    ("dieu-phoi", "Write", {"file_path": str(GOC / "van_hanh/so_viec/su_kien.jsonl")}, True)])
def test_moc_chan_quyen(che_do, cc, vao, chan):
    r = subprocess.run([sys.executable, "-B", str(GOC / "dong_co" / "chan_quyen.py"), che_do], input=json.dumps({"tool_name": cc, "tool_input": vao}).encode(), capture_output=True, timeout=30)
    assert r.returncode == (2 if chan else 0), r.stderr.decode("utf-8")


PY_H = "_CONG_CU/.venv/Scripts/python.exe _VAN_HANH_HCNS/dong_co/hcns.py"


@pytest.mark.parametrize("lenh, chan", [
    ("find tam -ex\\\nec rm {} +", True), ("export K=-delete; find tam $K", True), ("find tam -{delete,print}", True), ("sort --compress-program=./x.sh a.csv", True), ("sort -o a.csv b.csv", True),
    ("date -s 2020-01-01", True), ("date 010100002020", True), ("_CONG_CU/.venv/Scripts/python.exe _VAN_HANH_HCNS/van_han?/dong_co/hcns.py", True),
    ("F=_VAN_HANH_HCNS/vung_thu/x.py; F=_VAN_HANH_HCNS/dong_co/hcns.py | true; _CONG_CU/.venv/Scripts/python.exe $F", True), (f"CLAUDE_CODE_SESSION_ID=khac {PY_H} bang", True),
    (f"{PY_H} bang; echo \"mã thoát $?\"", False), (f"# Xem bảng\n{PY_H} bang", False), ("grep -n \"HCNS$\" a.csv", False), ("cd _VAN_HANH_HCNS/dong_co && ../../python.exe hcns.py bang", False),
    ("sort -t, -k2,2n a.csv | head", False), ("date +%H:%M", False)])
def test_moc_cach_viet_la(lenh, chan):
    assert bool(chan_quyen.xet("dieu-phoi", {"tool_name": "Bash", "tool_input": {"command": lenh}})) == chan


def test_moc_khong_ghi_va_khong_chay_ma_tu_viet():
    ghi = lambda t: chan_quyen.xet("dieu-phoi", {"tool_name": "Write", "tool_input": {"file_path": str(GOC / t)}})
    assert ghi("van_hanh/dong_co/hcns.py") and ghi("vung_thu/x.PY") and ghi("vung_thu/x.sh") and not ghi("vung_thu/x.md")
    assert chan_quyen.xet("dieu-phoi", {"tool_name": "Bash", "tool_input": {"command": "python dong_co/hcns.py bang"}, "cwd": str(GOC / "van_hanh")})


def test_kiem_ho_so_tiep_nhan_ngay_khi_co_ma(ban):
    """Ca Agent thật ngày 23/12/2026: “Kiểm tra hồ sơ tiếp nhận theo mã” bị kẹt vì 03A bắt lập kế hoạch hội nhập trước. Nay kiểm giấy tờ là bước đầu."""
    so = ban.so()
    w, _ = so.nhan("Kiểm hồ sơ tiếp nhận NV-THU-21", "03A", "BAOBI-HN", "NV-THU-21", bang_chung="Thư nhận lời giả 01")
    g, c = ban.v.goc / "nguon_gia", {"phap_nhan": "BAOBI", "don_vi": "BAOBI-HN", "cap_nhat": NGAY}
    p = doc_json(GOC / "hop_dong/vi_du/kiem-ho-so-tiep-nhan.json")["dat"]["payload"]
    mau.ghi(g / "a.json", p), mau.ghi(g / "b.json", p)
    mau.ghi(g / "phieu.json", {"nguon": [{"ref": "DM-HOSO-v1", "loai": "DL03.BIEU_MAU", "tep": "a.json", "trang_thai": "DA_DUYET", **c}, {"ref": "HS-v1", "loai": "DL16.HOI_NHAP", "tep": "b.json", "trang_thai": "KHONG_AP_DUNG", **c}],
                               "payload": {"kiem-ho-so-tiep-nhan": p}})
    dp.nap(so, w["ma"], str(g / "phieu.json"))
    x = [x for x in dp.chay_tiep(so, w["ma"], 9) if x["agent"] == "kiem-ho-so-tiep-nhan"]
    assert len(x) == 1 and so.chay[x[0]["run_id"]]["kq"] in ("ok", "needs_input") and so.lay(w["ma"])["trang_thai"] != "HOAN_TAT"
