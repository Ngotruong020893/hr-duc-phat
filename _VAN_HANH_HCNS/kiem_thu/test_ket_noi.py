"""Kết nối Agent với quy trình: đi hết từng quy trình, thiếu dữ liệu, bị trả lại, và lệnh kiểm tra kết nối. Dữ liệu bịa.

Kết quả của Agent ở đây là mẫu. Ca này thử đường nối: ai được gọi, gói có gì của bước trước, bên nào nhận, trả về đâu. Agent thật thử bằng chay_chuoi.py.
"""
import json
import re
from pathlib import Path

import pytest

import danh_muc as dm
import dieu_phoi as dp
import hcns
import hop_dong as hd
import ket_noi as kn
import kiem_ket_noi as kk
import quy_trinh as qt
import soan_soat as ss
import test_15_agent as t15
from nen import DON_VI, LoiHCNS, bam_tep, doc_json

CA = kk.ca_thu()
VET = "Dấu vết {}{} của chuỗi thử"


def mo_viec(ban, luong):
    c = CA[luong]
    return ban.so("P1").nhan(f"Việc thử luồng {luong}", luong, c["don_vi"], c["doi_tuong"], ky=c["ky"], bang_chung=c.get("mo", ""))[0]["ma"]


def goi(so, r):
    return (so.v.goc / r["goi"] / "GOI.md").read_text(encoding="utf-8")


def tra_soan(so, r, vet="", status="ok"):
    yc = json.loads((so.v.goc / r["goi"] / "yeu_cau.json").read_text(encoding="utf-8"))
    p = yc["payload"]
    dong = next(x for x in json.loads(next(Path(n["tep"]) for n in dp.dau_vao(so, r["ma"])["nguon"] if n["ref"] == p["yeu_cau_ref"]).read_text(encoding="utf-8"))["trang"][0].split("\n") if len(x) > 12)
    thieu = [] if status == "ok" else [{"muc": "Ngày hiệu lực", "hoi": "Ngày hiệu lực là ngày nào?", "ai": "HCNS", "chan": True}]
    kq = {"buoc": r["buoc"], "ket_luan": vet or "Đã làm", "ban_nhap": [{"ten": f"Nháp {r['buoc']}", "loai": "phiếu", "noi_dung": f"# Phiếu thử nghiệm\n\n{vet or 'Nội dung thử'}\n"}], "du_kien": [{"gia_tri": "yêu cầu", "nguon": p["yeu_cau_ref"] + "#p1", "trich": dong[:80]}],
          "phep_tinh": [], "de_xuat": [], "con_thieu": thieu, "can_quyet": [], "tu_kiem": [{"muc": "Đủ nội dung", "dat": status == "ok", "ghi_chu": "" if status == "ok" else "Thiếu ngày"}]}
    ma = {"needs_input": "MISSING_INPUT"}
    return {k: yc[k] for k in ("schema_version", "task_id", "run_id", "step_id", "agent", "scope", "expected_revision", "rule_refs")} | \
        {"status": status, "result": kq, "issue": None if status == "ok" else {"code": ma[status], "question": "Ngày hiệu lực là ngày nào?"}, "evidence_refs": [p["yeu_cau_ref"]], "artifact_ref": None}


def tra_soat(so, r, loi=""):
    p = json.loads((so.v.goc / r["goi"] / "yeu_cau.json").read_text(encoding="utf-8"))["payload"]
    kq = json.loads(json.dumps(t15.VD[r["agent"]]["dat"]["result"], ensure_ascii=False).replace("YC-vidu01", p["yeu_cau_ref"]))
    dat = not loi
    ref = (p.get("ban_refs") or [p["may_kiem_ref"]])[0]
    trang = json.loads(next(Path(n["tep"]) for n in dp.dau_vao(so, r["ma"])["nguon"] if n["ref"] == ref).read_text(encoding="utf-8"))["trang"][0]
    kq.update(ban_bam=p["ban_bam"], buoc=r["buoc"], ket_luan="DAT" if dat else "SUA", khong_kiem_duoc=[],
              loi=[] if dat else [{"ma": "L1", "muc": "CAN_SUA", "nguon": ref + "#p1", "trich": next(x for x in trang.split("\n") if len(x) >= 12)[:60], "van_de": loi, "cau_sua": "Viết lại theo mẫu", "can_cu": ""}],
              may_kiem=[{"stt": i + 1, "xu_ly": "KHONG_PHAI_LOI" if dat else "LOI", "ma_loi": "" if dat else "L1", "ly_do": "Dữ liệu thử, đã đối chiếu với nguồn trong gói"} for i in range(p["so_phat_hien"])])
    for i, x in enumerate(kq["da_kiem"]):
        x["ket_qua"], x["ghi_chu"] = ("CO_LOI" if not dat and i == 0 else "DAT"), ""
    return kq, p


def nop_soat(so, r, loi=""):
    kq, p = tra_soat(so, r, loi)
    return t15.nop(so, r["run_id"], kq, p, *(("needs_input", {"code": ss.MA_SUA, "question": "Sửa lỗi L1 rồi soát lại"}) if loi else ()))


def nguon_soat(agent):
    return t15.NGUON[agent] if agent != "doi-soat-luong" else []


def chay_ham(ban, so, ma, agent, w):
    """Nạp cho hàm đúng câu lệnh in ở bước: số liệu + LOẠI=tệp, máy tự điền công ty, đơn vị, ngày."""
    t = dm.tac_nhan()[agent]
    loai = next((n for n in t["nguon"] if dm.nguon()[n]["PHAM_VI"] != "CHUNG" and n != "YEU_CAU.VIEC"), t["nguon"][0])
    f, g = so.v.goc / f"so_lieu_{agent}.json", so.v.goc / f"nguon_{agent}.csv"
    f.write_text(json.dumps(hd._doc(f"vi_du/{agent}.json")["dat"]["payload"], ensure_ascii=False), encoding="utf-8")
    g.write_text("MA,GIA_TRI\nTEST01,1\n", encoding="utf-8")
    ky = f"@{w['ky']}" if dm.nguon()[loai]["THEO_KY"] == "CO" else ""
    dp.nap_ham(so, ma, agent, str(f), [f"{loai}{ky}={g}"], duyet=[f"{loai}=HCNS duyệt, tin nhắn thử 09:00"])
    r, tt = dp.chay_ham(so, ma, agent)
    assert tt in ("MOI", "DA_CO") and r["kq"] == "ok", (agent, r["kq"], r.get("loi_ma"), r.get("cau_hoi"))
    return r


def lam_buoc(ban, ma, b, thay=None):
    """Đi một bước như ngoài đời: Agent soạn, Agent soát, người duyệt hay người làm. Trả (lần chạy, gói) của Agent nếu có."""
    so = ban.so("P1")
    w = so.lay(ma)
    luong, ts = w["luong"], [t for t in kn.phu_trach(w["luong"], b["ma"]) if t.get("vai")]
    vet = VET.format(b["ma"], thay or "")
    if b["loai"] == "DUYET":
        so.trinh(ma, b["ma"], f"Trình {b['ten'].lower()}")
        so.duyet(ma, qt.nguoi_duyet(b["quyen"], w["don_vi"], w.get("ne_tranh", ()))[0], "Tin nhắn thử lúc 09:00")
        return None
    if (h := next((t for t in kn.phu_trach(luong, b["ma"]) if t["kieu"] == "HAM"), None)) and h["ma"] not in ("lap-luong-nhap", "kiem-tra-luong"):  # hai hàm lương cần bộ tham số, thử ở test_bon_phep_thu
        r = chay_ham(ban, so, ma, h["ma"], w)
        t = ban.tep(f"{'_M3/' + ma if w.get('mat') == 'M3' else 'nhap'}/{ma}_{b['ma']}{thay or ''}.md", vet, so) if b["tep"] else ""
        ban.so("P1").xong_buoc(ma, b["ma"], vet, tep=t, bang_chung="Phiếu thử" if b["loai"] == "NGUOI" else "")
        so = ban.so("P1")
        for x in [x for x in so.ban_giao.values() if x["run_id"] == r["run_id"] and x["bat_buoc"]]:  # đối soát công, bàn giao nghỉ việc: người ký nhận riêng
            dp.xac_nhan(so, x["handoff_id"], x["receiver"], True, "Tin nhắn thử 09:00")
        return ban.so("P1").chay[r["run_id"]], vet
    if not ts:
        t = ban.tep(f"{'_M3/' + ma if w.get('mat') == 'M3' else 'nhap'}/{ma}_{b['ma']}{thay or ''}.md", vet, so) if b["tep"] else ""
        so.xong_buoc(ma, b["ma"], vet, tep=t, bang_chung="Phiếu thử" if b["loai"] == "NGUOI" else "", khong_qua_agent="Bước này thử ở bộ khác" if b["loai"] != "NGUOI" else "")
        return None
    t = ts[0]
    if t["vai"] == "SOAT" and (kn.phu_trach(luong, b["ma"])[0]["ma"] == "kiem-tra-luong"):  # đối soát bảng lương cần tệp cấu hình thật, thử ở test_15_agent
        ban.so("CONG").xong_buoc(ma, b["ma"], "Kết luận đạt", khong_qua_agent="Cổng này thử ở test_15_agent")
        return None
    ss.nap_buoc(so, ma, b["ma"], "" if t["vai"] == "SOAT" else "Yêu cầu thử, không có số liệu.", nguon=nguon_soat(t["ma"]) if t["vai"] == "SOAT" else ())
    r, tt = dp.giao(so, ma, t["ma"], "", b["ma"])
    assert tt == "MOI"
    g = goi(so, r)  # nhận kết quả xong thì gói được dọn
    if t["vai"] == "SOAT":
        assert nop_soat(so, r)["kq"] == "ok"
        ban.so("CONG-" + b["ma"]).xong_buoc(ma, b["ma"], "Kết luận đạt")
    else:
        dp.nhan(so, r["run_id"], tra_soan(so, r, vet))
        p = ss.tep_nhap(so, so.chay[r["run_id"]])[0] if b["tep"] else ""
        if p:
            so.ghi("BIEN_TAP", "TEP", {"bam": bam_tep(p), "tep": p.name, "loai": "thử", "da_ra": "thử", "canh_bao": 0})
        so.xong_buoc(ma, b["ma"], vet, tep=str(p))
    return ban.so("P1").chay[r["run_id"]], g


# ---------- đi hết từng quy trình ----------
@pytest.mark.parametrize("luong", [m for m in qt.tat_ca() if m not in ("02B", "02C")])  # chuỗi CV thử ở test_dieu_phoi, test_nang_cap_cv
def test_di_het_quy_trinh(ban, luong):
    ma = mo_viec(ban, luong)
    so = ban.so("P1")
    l, chay = so.luong(so.lay(ma)), {}
    for b in l["buoc"]:
        so = ban.so("P1")
        w = so.lay(ma)
        if b["tuy_chon"]:
            so.bo_qua(ma, b["ma"], "Không áp dụng ở ca thử")
            continue
        chu = hcns.chi_tiet_buoc(so, w)
        ds = kn.phu_trach(luong, b["ma"])
        assert all(t["ma"] in chu for t in ds), f"{b['ma']}: chị mở việc mà không thấy {[t['ma'] for t in ds]}"
        k = lam_buoc(ban, ma, b)
        if k:
            r, g = k
            chay[b["ma"]] = r
            truoc = [m for m in qt.to_tien(l, b["ma"]) if so.lay(ma)["buoc"].get(m, {}).get("tt") == "XONG" and qt.buoc(l, m)["loai"] not in ("CONG", "DUYET")]
            for m in truoc:
                if r["agent"] != "doi-soat-luong" and r.get("vai") and (r.get("vai") == "SOAN" or qt.buoc(l, m)["tep"] or m in chay):
                    assert VET.format(m, "") in g, f"Gói của {b['ma']} không có kết quả của {m}"
    so = ban.so("P1")
    for m, r in chay.items():
        bg = [x for x in so.ban_giao.values() if x["run_id"] == r["run_id"]]
        if dm.tac_nhan()[r["agent"]].get("can_xac_nhan"):
            assert len(bg) == 1 and bg[0]["ack_status"] == "DA_NHAN" and bg[0]["receiver"] == dm.tac_nhan()[r["agent"]]["noi_nhan"]
            continue
        assert sorted((x["to_step"], x["receiver"]) for x in bg if not x.get("dung", "").startswith("BO_QUA")) == sorted(kn.ben_nhan(so, so.lay(ma), m))
        assert all(x["ack_status"] == "DA_NHAN" for x in bg if x["to_step"] != m), [(x["to_step"], x["ack_status"]) for x in bg]
        assert so.lay(ma)["buoc"][m]["agent"][r["agent"]]["run"] == r["run_id"]
    so.hoan_tat(ma, "Đã giao người dùng")
    so = ban.so("P1")
    assert not [x for x in so.ban_giao.values() if x["ma"] == ma and x["ack_status"] != "DA_NHAN"] and not so.kiem_so()["loi"]


def _buoc_soan_dau(so, ma):
    l = so.luong(so.lay(ma))
    return next((b for b in l["buoc"] if not b["tuy_chon"] and any(t.get("vai") == "SOAN" for t in kn.phu_trach(l["ma"], b["ma"]))), None)


def toi(ban, ma, dich):
    l = (so := ban.so("P1")).luong(so.lay(ma))
    for b in [qt.buoc(l, m) for m in qt.to_tien(l, dich)]:
        if b["tuy_chon"]:
            ban.so("P1").bo_qua(ma, b["ma"], "Không áp dụng ở ca thử")
        else:
            lam_buoc(ban, ma, b)


CO_SOAN = [m for m, l in qt.tat_ca().items() if any(t.get("vai") == "SOAN" for b in l["buoc"] if not b["tuy_chon"] for t in kn.phu_trach(m, b["ma"]))]


@pytest.mark.parametrize("luong", CO_SOAN)
def test_thieu_du_lieu_thi_dung_o_ma_cu(ban, luong):
    """Agent báo thiếu: không ghi được bước xong, việc giữ nguyên mã; có thêm dữ liệu thì chạy lần mới, kết quả cũ không dùng lại."""
    ma = mo_viec(ban, luong)
    b = _buoc_soan_dau(ban.so(), ma)
    toi(ban, ma, b["ma"])
    so = ban.so("P1")
    t = next(t for t in kn.phu_trach(luong, b["ma"]) if t.get("vai"))
    ss.nap_buoc(so, ma, b["ma"], "Soạn giúp chị.")
    r, _ = dp.giao(so, ma, t["ma"], "", b["ma"])
    dp.nhan(so, r["run_id"], tra_soan(so, r, status="needs_input"))
    assert so.chay[r["run_id"]]["kq"] == "needs_input" and not [x for x in so.ban_giao.values() if x["run_id"] == r["run_id"]]
    with pytest.raises(LoiHCNS, match="Agent phụ trách"):
        kn.kiem_qua_agent(so, so.lay(ma), b, "", "")
    assert any(x["tinh_trang"] == "CHO_NGUOI" and ("Ngày hiệu lực" in x["cau_hoi"] or so.lay(ma).get("mat") == "M3") for x in dp.chuoi(so, ma))  # việc mật: câu hỏi nằm trong hồ sơ hạn chế, sổ chung chỉ ghi có câu hỏi
    ss.nap_buoc(so, ma, b["ma"], "Soạn giúp chị. Ngày hiệu lực 15/01/2027.")
    r2, tt = dp.giao(so, ma, t["ma"], "", b["ma"])
    assert tt == "MOI" and r2["run_id"] != r["run_id"] and "15/01/2027" in goi(so, r2) and so.lay(ma)["ma"] == ma


def _duyet_sau_soan(l):
    """Bước duyệt đầu tiên nhận trực tiếp kết quả của Agent soạn hoặc Agent soát."""
    return next((b for b in l["buoc"] if b["loai"] == "DUYET" and any(t.get("vai") for m in b["sau"] for t in kn.phu_trach(l["ma"], m)) and any(t.get("vai") == "SOAN" for m in qt.to_tien(l, b["ma"]) for t in kn.phu_trach(l["ma"], m))), None)


@pytest.mark.parametrize("luong", [m for m in CO_SOAN if m != "06A" and _duyet_sau_soan(qt.theo_don_vi(qt.luong(m), CA[m]["don_vi"]))])  # cổng 06A cần tệp cấu hình thật
def test_bi_tra_lai_thi_huy_dung_phan_phu_thuoc(ban, luong):
    """Người quyết trả lại: bàn giao ghi trả sửa, kết quả cũ không còn dùng cho lần làm mới, soát cũ không tính cho bản mới."""
    ma = mo_viec(ban, luong)
    so = ban.so("P1")
    l = so.luong(so.lay(ma))
    dich = _duyet_sau_soan(l)
    toi(ban, ma, dich["ma"])
    so = ban.so("P1")
    so.trinh(ma, dich["ma"], "Trình thử")
    ve = next(m for m in reversed(qt.to_tien(l, dich["ma"])) if any(t.get("vai") == "SOAN" for t in kn.phu_trach(luong, m)))
    agent = next(t["ma"] for t in kn.phu_trach(luong, ve) if t.get("vai"))
    cu = so.lay(ma)["buoc"][ve]["agent"][agent]["run"]
    so.tra_lai(ma, qt.nguoi_duyet(dich["quyen"], so.lay(ma)["don_vi"], so.lay(ma).get("ne_tranh", ()))[0], "Thiếu phần kết quả phải đạt", ve_buoc=ve)
    so = ban.so("P1")
    bg = [x["ack_status"] for x in so.ban_giao.values() if x["ma"] == ma and x.get("theo_buoc") and x["to_step"] == dich["ma"]]
    assert bg and set(bg) == {"TRA_LAI"}
    assert kn.lan_dung(so, so.lay(ma), qt.buoc(l, ve), dm.tac_nhan()[agent]) is None
    ss.nap_buoc(so, ma, ve, "Sửa theo ý người duyệt")
    r, tt = dp.giao(so, ma, agent, "", ve)
    assert tt == "MOI" and r["run_id"] != cu and "Thiếu phần kết quả phải đạt" in goi(so, r)


# ---------- bàn giao, vòng soát, phần phụ thuộc ----------
def den_soat(ban, luong="10A", buoc="B2"):
    ma = mo_viec(ban, luong)
    toi(ban, ma, buoc)
    so = ban.so("P1")
    agent = kn.phu_trach(luong, buoc)[0]["ma"]
    ss.nap_buoc(so, ma, buoc, nguon=nguon_soat(agent))
    return so, ma, dp.giao(so, ma, agent, "", buoc)[0]


def test_soat_tra_sua_co_ma_loi_ve_dung_buoc(ban):
    so, ma, r = den_soat(ban)
    nop_soat(so, r, "Sai thể thức dòng đầu")
    bg = next(x for x in so.ban_giao.values() if x["to_step"] == "B2")
    assert bg["ack_status"] == "TRA_LAI" and "L1" in bg["ly_do"]
    chu = kn.sau_soat_loi(so, so.chay[r["run_id"]])
    assert f"lam-lai {ma} --ve-buoc B1" in chu
    so.lam_lai(ma, "B1", "Soát trả sửa L1")
    so = ban.so("P1")
    ss.nap_buoc(so, ma, "B1", "Sửa theo lỗi soát")
    r2 = dp.giao(so, ma, "soan-hanh-chinh", "", "B1")[0]
    assert all(x in goi(so, r2) for x in ("[L1]", "Sai thể thức dòng đầu", "Viết lại theo mẫu"))


def test_tham_so_lap_khong_bi_mat_lang_le(capsys):
    """Phiên thật ngày 25/12/2026: ghi --tep hai lần thì chỉ tệp cuối được nạp, Agent phải hỏi lại bảng công gốc."""
    import hcns
    p = hcns.bo_lenh()
    a = p.parse_args(["nap-buoc", "V-1", "--buoc", "B1", "--tep", "a.csv", "--tep", "b.csv", "--nguon", "X=1", "--nguon", "Y=2;Z=3"])
    assert (a.tep, a.nguon, a.loc) == ("a.csv;b.csv", "X=1;Y=2;Z=3", "")
    with pytest.raises(SystemExit):
        p.parse_args(["nap-buoc", "V-1", "--buoc", "B1", "--buoc", "B2"])
    assert "ghi hai lần" in capsys.readouterr().err


def test_soat_hoi_them_thi_ban_van_la_da_nhan(ban):
    """Phiên thật 10A ngày 25/12/2026: Agent soát hỏi thêm dữ liệu, soát lại đúng bản đó thì đạt, mà sổ vẫn ghi bản soạn bị trả sửa."""
    so, ma, r = den_soat(ban)
    tt = lambda so: [b["ack_status"] for b in so.ban_giao.values() if b["ma"] == ma and b["from_step"] == "B1"]
    kq, p = tra_soat(so, r)
    kq.update(ket_luan="CHUA_KET_LUAN", khong_kiem_duoc=[{"muc": "Căn cứ", "can_gi": "Biên bản họp", "ai": "HCNS", "chan": True}])
    t15.nop(so, r["run_id"], kq, p, "needs_input", {"code": "MISSING_INPUT", "question": "HCNS đưa giúp biên bản họp được không?"})
    assert tt(ban.so("P1")) == ["DA_NHAN"]


def test_ban_bi_tra_ma_van_dang_dung_thi_nhan_lai_duoc(ban):
    so, ma, r = den_soat(ban)
    b = next(b for b in so.ban_giao.values() if b["ma"] == ma and b["from_step"] == "B1")
    kn._xn(so, [b], "TRA_LAI", "soat-truoc-ky", ly_do="ca thử")
    so = ban.so("P1")
    kn.khi_giao(so, so.lay(ma), so.chay[r["run_id"]], [{"ref": "NHAP-B1-v1-abc"}])
    assert ban.so("P1").ban_giao[b["handoff_id"]]["ack_status"] == "DA_NHAN"


def test_hai_luot_tu_sua_roi_chuyen_nguoi(ban):
    so, ma, r = den_soat(ban)
    for i in range(3):
        nop_soat(so, r, f"Lỗi lần {i}")
        so.lam_lai(ma, "B1", "Soát trả sửa")
        so = ban.so("P1")
        if i == 2:
            break
        lam_buoc(ban, ma, qt.buoc(qt.luong("10A"), "B1"), thay=f" lần {'ab'[i]}")
        so = ban.so("P1")
        ss.nap_buoc(so, ma, "B2", nguon=nguon_soat("soat-truoc-ky"))
        r = dp.giao(so, ma, "soat-truoc-ky", "", "B2")[0]
    with pytest.raises(LoiHCNS) as e:
        ss.nap_buoc(so, ma, "B1", "Sửa tiếp")
    assert e.value.ma == "REVIEW_LIMIT" and "Lỗi lần 2" in str(e.value)
    dp.thu_lai(so, r["run_id"], "HCNS", "Chị bảo dùng mẫu cũ")
    ss.nap_buoc(so, ma, "B1", "Sửa tiếp")
    r = dp.giao(so, ma, "soan-hanh-chinh", "", "B1")[0]
    assert "Chị bảo dùng mẫu cũ" in goi(so, r)


def test_ket_qua_soat_ban_cu_khong_dung_cho_ban_moi(ban):
    so, ma, r = den_soat(ban)
    so.lam_lai(ma, "B1", "Đổi ngày")
    lam_buoc(ban, ma, qt.buoc(qt.luong("10A"), "B1"), thay=" mới")
    so = ban.so("P1")
    with pytest.raises(LoiHCNS) as e:
        nop_soat(so, r)
    assert e.value.ma in ("STALE_RESULT", "LATE_RESULT", "ARTIFACT_CHANGED", "REQUEST_CHANGED", "SOURCE_CHANGED")
    with pytest.raises(LoiHCNS):
        ban.so("CONG").xong_buoc(ma, "B2", "Kết luận đạt")
        ban.so("P1").trinh(ma, "B4", "Trình")
        raise AssertionError("đóng cổng được bằng kết quả của bản cũ")


def test_buoc_song_song_khong_lam_hong_nhau(ban):
    ma = mo_viec(ban, "03A")
    toi(ban, ma, "B3")
    so, chay = ban.so("P1"), {}
    for b in ("B3", "B4"):
        ss.nap_buoc(so, ma, b, "Yêu cầu thử")
        chay[b] = dp.giao(so, ma, "soan-hoi-nhap", "", b)[0]
    for b, r in chay.items():
        dp.nhan(so, r["run_id"], tra_soan(so, r, VET.format(b, "")))
        so.xong_buoc(ma, b, "Đã lập phiếu")
    assert all(so.lay(ma)["buoc"][b]["agent"]["soan-hoi-nhap"]["run"] == r["run_id"] for b, r in chay.items())


def test_doi_buoc_truoc_thi_ket_qua_dang_cho_bi_tu_choi(ban):
    ma = mo_viec(ban, "03A")
    toi(ban, ma, "B3")
    so = ban.so("P1")
    ss.nap_buoc(so, ma, "B3", "Yêu cầu thử")
    r = dp.giao(so, ma, "soan-hoi-nhap", "", "B3")[0]
    so.lam_lai(ma, "B2", "Đổi ngày đi làm")
    with pytest.raises(LoiHCNS) as e:
        dp.nhan(so, r["run_id"], tra_soan(so, r))
    assert e.value.ma == "STALE_RESULT"


def test_tep_khac_ban_agent_thi_khong_nhan_la_cua_agent(ban):
    ma = mo_viec(ban, "10A")
    so = ban.so("P1")
    ss.nap_buoc(so, ma, "B1", "Yêu cầu thử")
    r = dp.giao(so, ma, "soan-hanh-chinh", "", "B1")[0]
    dp.nhan(so, r["run_id"], tra_soan(so, r, "Nội dung rất riêng gồm tám chín từ khác nhau hoàn toàn"))
    b = qt.buoc(qt.luong("10A"), "B1")
    t = ban.tep("nhap/khac.md", "Bài này phiên chính tự viết lại từ đầu về lịch bảo trì", so)
    with pytest.raises(LoiHCNS, match="khác hẳn bản"):
        kn.kiem_qua_agent(so, so.lay(ma), b, t, "")
    so.xong_buoc(ma, "B1", "Tự viết", tep=t, khong_qua_agent="Chị đọc cho viết")
    s = ban.so("P1").lay(ma)["buoc"]["B1"]
    assert not s["agent"] and s["khong_qua_agent"] == "Chị đọc cho viết"


def test_bo_qua_buoc_tuy_chon_thi_chuyen_tiep(ban):
    """10A bỏ kiểm pháp lý: bản đã soát phải tới thẳng người ký, không dừng ở bước đã bỏ."""
    ma = mo_viec(ban, "10A")
    toi(ban, ma, "B4")
    bg = {(x["from_step"], x["to_step"]): (x["receiver"], x["ack_status"], x.get("dung", "")) for x in ban.so().ban_giao.values()}
    assert bg[("B2", "B3")][2] == "BO_QUA B3" and bg[("B2", "B4")] == (qt.ten_nguoi(qt.buoc(qt.luong("10A"), "B4")["quyen"], "MAY-HN"), "DA_CHUYEN", "")


def test_chua_co_ben_nhan_thi_chua_hoan_tat(ban):
    ma = mo_viec(ban, "08E")
    toi(ban, ma, "B3")
    so = ban.so("P1")
    lam_buoc(ban, ma, qt.buoc(qt.luong("08E"), "B3"))
    so = ban.so("P1")
    bg = next(x for x in so.ban_giao.values() if x["to_step"] == "B2")
    so.ban_giao[bg["handoff_id"]]["ack_status"] = "DA_CHUYEN"  # giả lập mất xác nhận
    with pytest.raises(LoiHCNS, match="chưa có bên nhận"):
        so.hoan_tat(ma, "Đã giao")


def test_agent_page_phai_co_dau_moi_duoc_tinh(ban, tmp_path):
    ma = mo_viec(ban, "02F")
    so = ban.so("P1")
    t = Path(ban.tep("nhap/bai.md", "Bài thử", so))
    b = qt.buoc(qt.luong("02F"), "B1")
    with pytest.raises(LoiHCNS, match="viet-dang-tin-tuyen-dung"):
        kn.kiem_qua_agent(so, so.lay(ma), b, str(t), "")
    kn.ghi_dau_rieng("viet-dang-tin-tuyen-dung", t, "agent-thu-1", "phien001", "2027-01-04T09:00")
    kn.kiem_qua_agent(so, so.lay(ma), b, str(t), "")
    so.xong_buoc(ma, "B1", "Đã soạn bài", tep=str(t))
    x = [x for x in ban.so("P1").ban_giao.values() if x["ma"] == ma]
    assert len(x) == 1 and (x[0]["to_step"], x[0]["ack_status"], x[0]["agent"]) == ("B2", "DA_CHUYEN", "viet-dang-tin-tuyen-dung")


# ---------- lệnh kiểm tra kết nối ----------
def loi(muc=("P0", "P1")):
    return [x for x in kk.kiem() if x["muc"] in muc]


def test_he_dang_dung_khong_con_loi_noi():
    assert not loi(), loi()[:3]


def test_moi_cho_noi_deu_co_ca_va_khong_neu_ten_agent():
    assert len(kk.phan_cong()) == sum(len(kn.phu_trach(m, b["ma"])) for m, l in qt.tat_ca().items() for b in l["buoc"]) >= 138
    for m, c in CA.items():
        assert not [a for a in kk.tat_ca_tn() if a in c["cau"]], m
        l = qt.luong(m)
        ng = {b["ma"] for b in l["buoc"] if b["loai"] == "NGUOI"}
        assert ng <= set(c.get("nguoi", {})) | set(), f"{m}: thiếu kết quả của người ở {ng - set(c.get('nguoi', {}))}"


@pytest.fixture
def sua_dm(monkeypatch):
    """Sửa danh mục trong bộ nhớ, trả lại nguyên sau ca."""
    import copy
    tn, rieng = copy.deepcopy(dm.tac_nhan()), copy.deepcopy(dm.agent_rieng())
    monkeypatch.setattr(dm, "tac_nhan", lambda: tn)
    monkeypatch.setattr(dm, "agent_rieng", lambda: rieng)
    return tn, rieng


def co(chu, muc="P1"):
    ds = [x for x in kk.kiem() if x["muc"] == muc and re.search(chu, f"{x['cho']} {x['loi']}")]
    assert ds, [x for x in kk.kiem() if x["muc"] in ("P0", "P1")][:6]
    return ds


def test_thay_agent_moi_doi_ten_go_bo(sua_dm):
    tn, _ = sua_dm
    tn["soan-hanh-chinh-2"] = tn.pop("soan-hanh-chinh") | {"ma": "soan-hanh-chinh-2"}
    co("soan-hanh-chinh đã (đổi tên thành soan-hanh-chinh-2|bị gỡ)")
    co("soan-hanh-chinh-2")
    tn.pop("soan-hanh-chinh-2")
    co("soan-hanh-chinh đã bị gỡ.*10A.B1")


def test_thay_mat_buoc_va_doi_ma_quen_doi_ban(sua_dm):
    tn, _ = sua_dm
    tn["soan-tai-san"]["buoc"] = [b for b in tn["soan-tai-san"]["buoc"] if b != "11A.B3"]
    co("11A.B3")
    tn["soan-to-chuc"]["muc_tieu"] = "Việc khác"
    co("soan-to-chuc đổi nội dung mà vẫn ghi bản")


def test_thay_thieu_nguon_skill_ca_thu(sua_dm, monkeypatch):
    tn, _ = sua_dm
    tn["kiem-phap-ly"]["nguon"] = [n for n in tn["kiem-phap-ly"]["nguon"] if n != "DL06.VAN_BAN"]
    co("DL06.VAN_BAN")
    ca = {k: dict(v) for k, v in CA.items()}
    ca["10A"]["buoc"] = ["B1"]
    ca["10C"]["cau"] = "Gọi soan-hanh-chinh làm biên bản"
    monkeypatch.setattr(kk, "ca_thu", lambda: ca)
    co("10A.B2 soat-truoc-ky")
    co("10C.*nêu sẵn tên")
    goc = kk._skill
    monkeypatch.setattr(kk, "_skill", lambda s: None if s == "hr-soan-van-ban" else goc(s))
    co("Không có Skill hr-soan-van-ban")


def test_thay_agent_duoc_cap_qua_quyen(monkeypatch, tmp_path):
    import shutil

    import sinh_tac_nhan as s
    shutil.copytree(s.THU_MUC, tmp_path / "agents")
    p = tmp_path / "agents" / "soan-luong-phuc-loi.md"
    p.write_text(p.read_text(encoding="utf-8").replace("tools: Read\n", "tools: Read, Bash\n"), encoding="utf-8")
    monkeypatch.setattr(s, "THU_MUC", tmp_path / "agents")
    co("soan-luong-phuc-loi.*Bash", "P0")


def test_thay_buoc_cho_nhau_thanh_vong(monkeypatch):
    l = {**qt.luong("11A"), "buoc": [{**b, "sau": ["B6"]} if b["ma"] == "B1" else b for b in qt.luong("11A")["buoc"]]}
    assert kk._vong(l) and not kk._vong(qt.luong("11A"))


def test_bang_chung_dung_phien_ban_va_ben_nhan_dung(ban):
    ma = mo_viec(ban, "08E")
    toi(ban, ma, "B3")
    k = ("08E", "B1", "soan-quan-he-lao-dong")
    x = kk.bang_chung([ban.v.goc])[k]
    assert x["muc"] == 2 and not x["qua"]  # kết quả mẫu, không có dấu Agent thật: không được tính là gọi thật
    r = next(iter(ban.so().chay.values()))
    so = ban.so()
    so.ghi("TRA_LOI", ma, {"run_id": r["run_id"], "chung_nhan": {"agent_id": "a1b2c3d4e5", "phien": "phien001", "luc": "2027-01-04T09:00"}})
    x = kk.bang_chung([ban.v.goc])[k]
    assert x["muc"] == 4 and x["qua"] and "B2" in x["nhan"]
    so.ghi("TRA_LOI", ma, {"run_id": r["run_id"], "phien_ban": "0.9"})
    assert k not in kk.bang_chung([ban.v.goc])


def test_xuat_ban_do(ban, tmp_path):
    dong = kk.ban_do({})
    kk.ghi_csv(tmp_path / "bd.csv", dong)
    assert len(dong) == len(kk.phan_cong()) and all(len(d) == len(kk.COT) for d in dong) and all(d[kk.COT.index("Bước nhận và bên nhận")] for d in dong)


@pytest.mark.parametrize("don_vi", DON_VI)
def test_ben_nhan_theo_tung_don_vi(don_vi):
    for m, l in qt.tat_ca().items():
        lv = qt.theo_don_vi(l, don_vi)
        so = kk._SoGia(lv)
        for b in lv["buoc"]:
            for toi_, nb in kn.ben_nhan(so, {"ma": "V", "luong": m, "don_vi": don_vi, "buoc": {}, "ban": []}, b["ma"]):
                assert nb and (toi_ == b["ma"] or b["ma"] in qt.buoc(lv, toi_)["sau"])


# ---------- tệp Word để trình ký ----------
def _ban_thong_bao(ban, chu):
    ma = mo_viec(ban, "10A")
    so = ban.so("P1")
    t = Path(ban.tep(f"nhap/{ma}.md", chu, so))
    so.xong_buoc(ma, "B1", "Đã soạn", tep=str(t), khong_qua_agent="Ca thử lệnh tạo Word")
    return ma, t


def test_tao_word_chi_khi_da_soat_va_khop_tung_chu(ban):
    import docx
    import xuat_word
    chu = "# THÔNG BÁO\n\nTừ ngày **15/01/2027**, ca chiều bắt đầu lúc 13:30.\n\n- Áp dụng cho xưởng 1\n- Mức hỗ trợ 25.000 đồng\n\n| Bộ phận | Giờ vào |\n|---|---|\n| Kho | 13:30 |\n"
    ma, t = _ban_thong_bao(ban, chu)
    with pytest.raises(LoiHCNS, match="B2.*chưa đạt|chưa đạt"):
        xuat_word.tao(ban.so("P1"), ma)
    for b in ("B2", "B3"):
        x = qt.buoc(qt.luong("10A"), b)
        if x["tuy_chon"]:
            ban.so("CONG").bo_qua(ma, b, "Không áp dụng ở ca thử")
        else:
            ban.so("CONG").xong_buoc(ma, b, "Kết luận đạt", khong_qua_agent="Ca thử lệnh tạo Word")
    so = ban.so("P2")
    noi, kq = xuat_word.tao(so, ma)
    assert "khớp từng chữ" in noi and Path(kq["tep"]).is_file() and kq["bam"] in ban.so().bien_tap
    d = docx.Document(kq["tep"])
    d.paragraphs[1].add_run(" 30.000")
    d.save(kq["tep"])
    with pytest.raises(LoiHCNS, match="Thừa: 30.000"):
        xuat_word.tao(ban.so("P2"), ma)
    assert not Path(kq["tep"]).exists()
    t.write_text(chu.replace("15/01", "16/01"), encoding="utf-8")
    with pytest.raises(LoiHCNS, match="đổi sau khi ghi sổ"):
        xuat_word.tao(ban.so("P2"), ma)


# ---------- nạp dữ liệu cho hàm ----------
def test_nap_ham_bao_du_mot_lan(ban):
    """Phiên thật đã ba lần bị từ chối rồi làm tắt ở 10D.B1: lệnh phải in khuôn, nguồn được đọc, và nhận lời giao làm nguồn."""
    ma, so = mo_viec(ban, "10D"), ban.so("P1")
    b = qt.buoc(so.luong(so.lay(ma)), "B1")
    assert "--ham kiem-de-nghi-dich-vu" in hcns.chi_tiet_buoc(so, so.lay(ma)) and b["ma"] == "B1"
    with pytest.raises(LoiHCNS, match="ma_phieu.*truong_bat_buoc"):
        dp.nap_ham(so, ma, "kiem-de-nghi-dich-vu")
    f = so.v.goc / "phieu.json"
    f.write_text('{"ma_phieu": "CT-01"}', encoding="utf-8")
    with pytest.raises(LoiHCNS, match="thiếu trường truong_bat_buoc.*thiếu trường phieu"):
        dp.nap_ham(so, ma, "kiem-de-nghi-dich-vu", str(f))
    f.write_text(json.dumps({"ma_phieu": "CT-01", "truong_bat_buoc": ["noi_den", "ngay_ve"], "phieu": {"noi_den": "Hải Phòng", "ngay_ve": None}}), encoding="utf-8")
    with pytest.raises(LoiHCNS, match="Chưa có nguồn"):
        dp.nap_ham(so, ma, "kiem-de-nghi-dich-vu", str(f))
    dp.nap_ham(so, ma, "kiem-de-nghi-dich-vu", str(f), yeu_cau="Hai bạn đi Hải Phòng lắp máy, chưa rõ ngày về")
    r, _ = dp.chay_ham(so, ma, "kiem-de-nghi-dich-vu")
    assert r["kq"] == "ok" and doc_json(so.v.goc / r["artifact"])["result"]["thieu"] == ["ngay_ve"]


def test_nap_ham_giu_quyen(ban):
    """Đường nạp dễ hơn không được nới quyền: nguồn lạ, bảng của công ty kia, nguồn chưa duyệt vẫn bị chặn."""
    ma, so = mo_viec(ban, "01A"), ban.so("P1")
    f, g = so.v.goc / "sl.json", so.v.goc / "db.csv"
    f.write_text(json.dumps(hd._doc("vi_du/doi-chieu-dinh-bien.json")["dat"]["payload"], ensure_ascii=False), encoding="utf-8")
    g.write_text("PHAP_NHAN,MA_VT\nBAOBI,VT01\n", encoding="utf-8")
    ky = so.lay(ma)["ky"]
    for ng, loi in ((f"DL21.BANG_LUONG={g}", "SOURCE_NOT_ALLOWED"), (f"DL02.DINH_BIEN@{ky}={g}", "ENTITY_MISMATCH")):
        with pytest.raises(LoiHCNS, match=loi):
            dp.nap_ham(so, ma, "doi-chieu-dinh-bien", str(f), [ng])
    with pytest.raises(LoiHCNS, match="SOURCE_NOT_ALLOWED"):
        dp.nap_ham(so, ma, "doi-chieu-dinh-bien", str(f), yeu_cau="Kho xin thêm người")
    g.write_text("PHAP_NHAN,MA_VT\nMAY,VT01\n", encoding="utf-8")
    with pytest.raises(LoiHCNS, match="SOURCE_NOT_APPROVED.*Tệp thuộc loại khác thì ghi đúng loại: DL12.NHAN_SU"):
        dp.nap_ham(so, ma, "doi-chieu-dinh-bien", str(f), [f"DL02.DINH_BIEN@{ky}={g}"])
    assert not (dp.kho(so, ma) / "dau_vao.json").exists()


def test_ban_giao_tra_nhieu_ma_van_viet_duoc_phieu(ban):
    """Phiên thật ngày 25/12/2026: bàn giao trả lại nhiều mã một lần làm lệnh ghi phiếu rút kinh nghiệm hỏng."""
    import tu_hoc as th
    so, ma, _ = den_soat(ban)
    so = ban.so("P1")
    ds = [b for b in so.ban_giao.values() if b["ma"] == ma]
    assert ds
    kn._xn(so, ds, "TRA_LAI", "HCNS", ly_do="Sai ngày")
    so = ban.so("P1")
    x = [t for t in th.tin_hieu_so(th.Kho(ban.v, "P1"), so, "P1").values() if t["kieu"] == "BAN_GIAO_TRA"]
    assert x and "BG-" in x[0]["mo_ta"]


def test_thieu_ngay_hieu_luc_thi_hoi_va_chua_tao_word(ban, capsys):
    """Phiên thật ngày 25/12/2026: thiếu ngày áp dụng mà vẫn tạo tệp Word nháp bằng mã của Skill. Gói dặn trả thiếu, máy báo chỗ trống và chỉ một đường tạo Word."""
    ma, so = mo_viec(ban, "10A"), ban.so("P1")
    ss.nap_buoc(so, ma, "B1", "Soạn thông báo đổi giờ kho.")
    r, _ = dp.giao(so, ma, "soan-hanh-chinh", "", "B1")
    assert ss.THIEU_CHAN in goi(so, r)
    d = tra_soan(so, r)
    d["result"]["con_thieu"] = [{"muc": "Nơi nhận", "hoi": "Gửi cho ai?", "ai": "HCNS", "chan": False}]
    (so.v.goc / r["goi"] / "ket_qua.json").write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    assert hcns.main(["nhan-ket-qua", r["run_id"], "--vung", str(ban.v.goc), "--phien", "P1"]) == 0
    ra = capsys.readouterr().out
    assert "Còn trống: Nơi nhận" in ra and "tao-word sau khi soát đạt" in ra
    assert hcns.main(["tao-word", ma, "--vung", str(ban.v.goc), "--phien", "P1"]) != 0 and not list(so.v.goc.rglob("*.docx"))


def test_goi_soat_cu_khong_con_hien_dang_chay(ban):
    """Phiên thật 06D ngày 25/12/2026: bản nháp đổi khi gói soát cũ chưa trả, việc đã xong mà sổ vẫn ghi hai lần soát đang chạy."""
    so, ma, r = den_soat(ban)
    so.lam_lai(ma, "B1", "Đổi số liệu")
    lam_buoc(ban, ma, qt.buoc(qt.luong("10A"), "B1"), thay=" bản hai")
    so = ban.so("P1")
    ss.nap_buoc(so, ma, "B2", nguon=nguon_soat(r["agent"]))
    moi = dp.giao(so, ma, r["agent"], "", "B2")[0]
    so = ban.so("P1")
    assert (so.chay[r["run_id"]]["kq"], so.chay[r["run_id"]]["loi_ma"], so.chay[moi["run_id"]]["kq"]) == ("THAY_THE", "SUPERSEDED", "DANG_CHAY")
    with pytest.raises(LoiHCNS) as e:
        nop_soat(so, r)
    assert e.value.ma == "LATE_RESULT" and ban.so("P1").chay[r["run_id"]]["kq"] == "THAY_THE"
    so.huy(ma, "HCNS", "Ca thử đóng việc")
    assert ban.so("P1").chay[moi["run_id"]]["kq"] == "THAY_THE"


def _hoi(ban):
    """Agent soạn dừng để hỏi một điểm chặn ở bước 10A.B1."""
    ma, so = mo_viec(ban, "10A"), ban.so("P1")
    ss.nap_buoc(so, ma, "B1", "Soạn thông báo đổi giờ kho.")
    r, _ = dp.giao(so, ma, "soan-hanh-chinh", "", "B1")
    d = tra_soan(so, r)
    d["status"], d["issue"] = "needs_input", {"code": "MISSING_INPUT", "question": "Áp dụng từ ngày nào?"}
    d["result"]["con_thieu"] = [{"muc": "Ngày áp dụng", "hoi": "Áp dụng từ ngày nào?", "ai": "HCNS", "chan": True}]
    dp.nhan(so, r["run_id"], d)
    assert so.chay[r["run_id"]]["kq"] == "needs_input"
    return ma, so, r["run_id"]


def test_agent_dang_hoi_thi_phien_chinh_khong_lam_thay(ban):
    """Phiên thật 03B ngày 25/12/2026: Agent dừng đúng vì 60 ngày vượt trần 30 ngày, phiên chính vẫn soạn thay theo 60 ngày."""
    ma, so, run = _hoi(ban)
    b, t = qt.buoc(qt.luong("10A"), "B1"), ban.tep("nhap/tu_viet.md", "Phiên chính tự viết", so)
    with pytest.raises(LoiHCNS, match="đang dừng ở bước B1 để hỏi"):
        kn.kiem_qua_agent(so, so.lay(ma), b, t, "Agent hỏi nhiều quá")
    dp.tra_loi(so, run, "Quản lý nhân sự", "Chị nhắn lúc 09:00 ngày 25/12/2026", "Từ ngày 11/01/2027")
    kn.kiem_qua_agent(so, so.lay(ma), b, t, "Chị bảo tự viết")


def test_cau_tra_loi_vao_goi_giao_lai(ban):
    ma, so, run = _hoi(ban)
    dp.tra_loi(so, run, "Quản lý nhân sự", "Chị nhắn lúc 09:00 ngày 25/12/2026", "Từ ngày 11/01/2027")
    ss.nap_buoc(so, ma, "B1", "Soạn thông báo đổi giờ kho.")
    r, moi = dp.giao(so, ma, "soan-hanh-chinh", "", "B1")
    g = goi(so, r)
    assert r["run_id"] != run and "Áp dụng từ ngày nào? Trả lời (Quản lý nhân sự): Từ ngày 11/01/2027" in g


@pytest.mark.parametrize("so_vb, de_xuat, tinh_ra, dat", [
    ("05/2027/MTCV-ĐP", True, "5", True),
    ("05/2027/MTCV-ĐP", False, "5", False),  # chưa khai là số đề xuất
    ("06/2027/MTCV-ĐP", True, "5", False),  # số thứ tự không theo phép tính
    ("06/2027/MTCV-ĐP", True, "6", False),  # nhảy số trong cùng một loại
    ("01/2027/QĐ-ĐP", True, "1", True),  # đánh riêng từng loại: loại chưa có số thì bắt đầu từ 01
    ("05/2027/QĐ-ĐP", True, "5", False),  # nối số của loại khác
    ("08/2027/PL-HĐLĐ-ĐP", True, "8", True),  # loại có gạch nối vẫn đếm riêng
    ("05/2026/MTCV-ĐP", True, "5", False),  # sai năm
    ("05/2027/MTCV-XYZ", True, "5", False),  # đuôi không phải của công ty
    ("05/2027/NĐ-CP", True, "5", False),  # văn bản luật không được đề xuất số
])
def test_so_van_ban_ke_tiep_do_agent_de_xuat(so_vb, de_xuat, tinh_ra, dat):
    import kiem_so as ks
    nguon = ks.kho("Sổ văn bản đi năm 2027: 03/2027/MTCV-ĐP, 04/2027/MTCV-ĐP, 09/2027/HĐLĐ-ĐP, 07/2027/PL-HĐLĐ-ĐP, 12/2026/MTCV-ĐP; căn cứ 145/2020/NĐ-CP")
    loi = ks.doi_chieu(f"Số đề xuất {so_vb}", nguon, ks.kho(""), ks.kho(tinh_ra), ks.kho(so_vb if de_xuat else ""), 2027)
    assert (not [x for x in loi if "số văn bản" in x]) is dat


def test_soat_truoc_ky_giao_phan_hieu_luc_luat_cho_cong_sau():
    """Mỗi bước soát trước ký có cổng pháp lý đứng sau; gói dặn phần hiệu lực để cổng đó, chính cổng đó không được dặn vậy."""
    t = dm.tac_nhan()["soat-truoc-ky"]
    assert "DL06.VAN_BAN" not in t["nguon"]  # không mở thêm quyền đọc cho Agent soát
    for o in t["buoc"]:
        lg, b = o.split(".")
        dong = ss._viec_cua_cong_sau("soat-truoc-ky", qt.luong(lg), b)
        assert len(dong) == 1 and "kiểm pháp lý ở bước" in dong[0], o
    for o in dm.tac_nhan()["kiem-phap-ly"]["buoc"]:
        lg, b = o.split(".")
        assert not ss._viec_cua_cong_sau("kiem-phap-ly", qt.luong(lg), b), o
