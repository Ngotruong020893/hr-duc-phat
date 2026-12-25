"""Kiểm tra kết nối giữa quy trình, Agent, Skill, nguồn, quyền, bên nhận và ca thử. Chỉ đọc; chạy lại lúc nào cũng được.

Mức lỗi: P0 có thể làm sai quyền hoặc vượt người duyệt; P1 đứt chuỗi, việc không tới được bên nhận; P2 cần biết, chưa chặn.
Mức bằng chứng của từng chỗ nối chỉ tăng khi sổ có dấu vết, đúng phiên bản Agent đang dùng:
0 khai báo; 1 nạp được gói; 2 có kết quả hợp lệ (mẫu); 3 Agent thật trả; 4 bên nhận đã dùng kết quả của Agent thật; 5 đã chạy ở sổ thật.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import tomllib
from pathlib import Path

import danh_muc as dm
import ket_noi as kn
import quy_trinh as qt
from nen import DON_VI, GOC, SKILL_SRC, XUONG, LoiHCNS, Vung, doc_json, ghi_nguyen_tu

TEP_MOC = GOC / "tac_nhan" / "moc_ket_noi.json"
TEP_CA = GOC / "kiem_thu" / "ca_luong.toml"
MUC = ["0 Khai báo", "1 Nạp được gói", "2 Kết quả mẫu qua được máy kiểm", "3 Agent thật trả kết quả", "4 Bên nhận đã dùng", "5 Đã chạy ở sổ thật"]
KHO_GHI = {"DL35", "DL36"}  # nhật ký kết quả và kho lưu: máy và văn thư ghi, Agent không đọc


def _bam(s) -> str:
    return hashlib.sha256((s if isinstance(s, str) else json.dumps(s, ensure_ascii=False, sort_keys=True)).encode()).hexdigest()[:16]


def _skill(s: str) -> Path | None:
    return next((g / s / "SKILL.md" for g in (SKILL_SRC, XUONG / ".claude" / "skills") if (g / s / "SKILL.md").is_file()), None)


def tat_ca_tn() -> dict[str, dict]:
    return dm.tac_nhan() | dm.agent_rieng()


def phan_cong() -> list[dict]:
    """Mỗi dòng một chỗ nối: tác nhân × bước. 02C dùng chung Agent của 02B nên được tính riêng từng dòng."""
    ra = []
    for luong, l in qt.tat_ca().items():
        for b in l["buoc"]:
            for t in kn.phu_trach(luong, b["ma"]):
                ra.append({"luong": luong, "buoc": b["ma"], "agent": t["ma"], "t": t, "b": b, "l": l})
    return ra


def don_vi_cua(l: dict) -> list[str]:
    return [d for d in (l.get("chi_don_vi") or DON_VI) if d in DON_VI] or list(DON_VI)


# ---------- dấu vân tay để thấy thêm, bớt, đổi tên, đổi nội dung mà quên đổi phiên bản ----------
def dau_van_tay() -> dict:
    import sinh_tac_nhan as s
    tep = s.noi_dung()
    hd_ = {p.name.split(".")[0]: p.read_text(encoding="utf-8") for p in (GOC / "hop_dong" / "tac_nhan").glob("*.json")}
    tn = {}
    for m, t in tat_ca_tn().items():
        chu = re.sub(r"\nhooks:\n(?: .*\n)+", "\n", tep.get(f"{m}.md", "")).replace(m, "<mã>")  # móc máy kiểm riêng ở nhóm quyền, không tính là đổi cách làm.replace(f"bản {t['phien_ban']}", "bản <số>")
        tn[m] = {"phien_ban": t["phien_ban"], "than": _bam([{k: v for k, v in t.items() if k not in ("ma", "phien_ban", "bat", "trang_thai", "cho", "buoc", "dieu_kien", "loi_giao")}, chu, hd_.get(t.get("hop_dong") or m, "")]), "buoc": sorted(t["buoc"])}
    sk = {x for l in qt.tat_ca().values() for b in l["buoc"] for x in b["skill"]} | {t["skill"] for t in tat_ca_tn().values()}
    return {"tac_nhan": tn, "skill": {x: _bam(p.read_text(encoding="utf-8")) for x in sorted(sk) if (p := _skill(x))}, "quy_trinh": {m: _bam(l) for m, l in qt.tat_ca().items()}}


def so_moc() -> list[tuple[str, str]]:
    """So với mốc đã chốt lần trước."""
    if not TEP_MOC.is_file():
        return [("P1", "Chưa chốt mốc kết nối lần nào. Kiểm xong thì chạy hcns kiem-ket-noi --chot")]
    cu, moi, ra = doc_json(TEP_MOC), dau_van_tay(), []
    a, b = cu["tac_nhan"], moi["tac_nhan"]
    bot, them = set(a) - set(b), set(b) - set(a)
    for m in sorted(bot):
        if ten := next((x for x in sorted(them) if b[x]["than"] == a[m]["than"]), ""):
            them.discard(ten)
            ra.append(("P1", f"{m} đã đổi tên thành {ten}. Rà mọi nơi còn gọi tên cũ, chạy lại ca của {', '.join(b[ten]['buoc'])}, rồi chốt mốc"))
        else:
            ra.append(("P1", f"{m} đã bị gỡ. Các bước mất người làm: {', '.join(a[m]['buoc'])}"))
    ra += [("P1", f"{m} là Agent hoặc hàm mới, chưa kiểm kết nối. Bước nhận việc: {', '.join(b[m]['buoc'])}. Chạy ca thử từng bước rồi chốt mốc; có tệp chưa phải là đã nối") for m in sorted(them)]
    for m in sorted(set(a) & set(b)):
        if a[m]["than"] != b[m]["than"] and a[m]["phien_ban"] == b[m]["phien_ban"]:
            ra.append(("P1", f"{m} đổi nội dung mà vẫn ghi bản {b[m]['phien_ban']}. Tăng phiên bản, sinh lại, chạy lại ca"))
        elif a[m]["phien_ban"] != b[m]["phien_ban"]:
            ra.append(("P2", f"{m} đổi từ bản {a[m]['phien_ban']} sang {b[m]['phien_ban']}. Bằng chứng của bản cũ không còn tính. Chạy lại ca của {', '.join(b[m]['buoc'])}"))
        if a[m]["buoc"] != b[m]["buoc"]:
            ra.append(("P1", f"{m} đổi bước: thêm {', '.join(sorted(set(b[m]['buoc']) - set(a[m]['buoc']))) or 'không'}; bớt {', '.join(sorted(set(a[m]['buoc']) - set(b[m]['buoc']))) or 'không'}"))
    for x in sorted(set(cu["skill"]) | set(moi["skill"])):
        if cu["skill"].get(x) != moi["skill"].get(x):
            dung = sorted({f"{p['luong']}.{p['buoc']}" for p in phan_cong() if x in p["b"]["skill"] or x == p["t"]["skill"]})
            ra.append(("P1" if x not in moi["skill"] else "P2", f"Skill {x} {'đã mất' if x not in moi['skill'] else 'mới thêm' if x not in cu['skill'] else 'đã đổi nội dung'}. Chạy lại ca của {', '.join(dung) or 'không bước nào'}"))
    ra += [("P2", f"Quy trình {m} đã đổi. Chạy lại ca của quy trình này") for m in sorted(set(cu["quy_trinh"]) | set(moi["quy_trinh"])) if cu["quy_trinh"].get(m) != moi["quy_trinh"].get(m)]
    return ra


# ---------- kiểm tĩnh ----------
def _vong(l: dict) -> list[str]:
    ds, thay, xong = {b["ma"]: b["sau"] for b in l["buoc"]}, set(), set()

    def di(m: str, duong: tuple) -> str:
        if m in duong:
            return " → ".join([*duong[duong.index(m):], m])
        if m in xong:
            return ""
        thay.add(m)
        for s in ds.get(m, []):
            if v := di(s, (*duong, m)):
                return v
        xong.add(m)
        return ""
    return [v for v in {di(m, ()) for m in ds} if v]


def ca_thu() -> dict[str, dict] | None:
    """Ca thử theo quy trình: {mã quy trình: ca}. Bản không kèm bộ thử thì trả None."""
    if not TEP_CA.parent.is_dir():
        return None
    return {c["luong"]: c for c in tomllib.loads(TEP_CA.read_text(encoding="utf-8"))["ca"]} if TEP_CA.is_file() else {}


def kiem(moc: bool = True) -> list[dict]:
    """[{muc, nhom, cho, loi}] theo tám nhóm: đường gọi, Skill, quyền, nguồn, hợp đồng, bên nhận, vòng lặp, ca thử; thêm nhóm phiên bản."""
    import hop_dong as hd
    import lenh_tac_nhan as ltn
    import sinh_tac_nhan as s
    ra: list[dict] = []

    def ghi(muc: str, nhom: str, cho: str, loi: str) -> None:
        ra.append({"muc": muc, "nhom": nhom, "cho": cho, "loi": loi})
    pc, tep, ten = phan_cong(), s.noi_dung(), tat_ca_tn()
    for x in dm.kiem():
        ghi("P1", "danh mục", "", x)
    dieu_phoi = tep["hcns-dieu-phoi.md"]
    for m, t in ten.items():
        if t["kieu"] == "HAM":
            continue
        chu = (s.THU_MUC / f"{m}.md").read_text(encoding="utf-8") if (s.THU_MUC / f"{m}.md").is_file() else ""
        cong_cu = [x.strip() for x in (re.search(r"^tools: (.*)$", chu, re.M) or ["", ""])[1].split(",") if x.strip()]
        if not re.search(rf"[(, ]{re.escape(m)}[,)]", dieu_phoi.split("\n")[3]):
            ghi("P1", "đường gọi", m, "Điều phối chưa được phép gọi Agent này")
        if t["kieu"] == "AGENT" and cong_cu != ["Read"]:
            ghi("P0", "quyền", m, f"Agent chỉ được đọc gói mà tệp cấp {', '.join(cong_cu) or 'không rõ công cụ gì'}")
        if t["kieu"] == "RIENG" and ("Agent" in cong_cu or "Edit" in cong_cu):
            ghi("P0", "quyền", m, "Agent riêng không được gọi Agent khác hay sửa tệp có sẵn")
        if "chan_quyen.py" not in chu:
            ghi("P0", "quyền", m, "Tệp Agent thiếu móc chặn quyền")
        if t["kieu"] == "AGENT" and "chung_nhan.py" not in chu:
            ghi("P1", "quyền", m, "Tệp Agent thiếu móc kiểm kết quả, nên không có dấu đúng Agent đã trả")
        if (Path.home() / ".claude" / "agents" / f"{m}.md").is_file():
            ghi("P1", "đường gọi", m, "Máy có Agent cùng tên ở thư mục cá nhân, dễ gọi nhầm")
    for t in ten.values():
        if thieu := set(t.get("nguon_bat_buoc", [])) - set(t["nguon"]):
            ghi("P1", "nguồn", t["ma"], f"Bắt buộc có {', '.join(sorted(thieu))} nhưng không được đọc")
    if not 1 <= dm.gioi_han_tu_sua() <= 5:
        ghi("P1", "vòng lặp", "vong_soat", "Giới hạn tự sửa phải từ 1 đến 5 lượt")
    for m, l in qt.tat_ca().items():
        for v in _vong(l):
            ghi("P1", "vòng lặp", m, f"Các bước chờ nhau thành vòng: {v}")
        co = {b["ma"] for b in l["buoc"]}
        for b in l["buoc"]:
            for x in set(b["sau"]) - co:
                ghi("P1", "bên nhận", f"{m}.{b['ma']}", f"Chờ bước {x} không có trong quy trình")
            for x in b["skill"]:
                if not _skill(x):
                    ghi("P1", "Skill", f"{m}.{b['ma']}", f"Không có Skill {x}")
    lenh_co = ltn.LENH
    for p in pc:
        cho, t, b, l = f"{p['luong']}.{p['buoc']} {p['agent']}", p["t"], p["b"], p["l"]
        for d in don_vi_cua(l):
            lv = qt.theo_don_vi(l, d)
            if b["ma"] not in {x["ma"] for x in lv["buoc"]}:
                continue
            so = _SoGia(lv)
            w = {"ma": "V-000000-00", "luong": p["luong"], "don_vi": d, "buoc": {}, "ban": []}
            g = kn.lenh_goi(so, w, b, t)
            if t["kieu"] != "RIENG" and not any(f"hcns {x} " in g for x in lenh_co):
                ghi("P1", "đường gọi", cho, "Không có lệnh nào đưa bước này cho tác nhân")
            if t["kieu"] == "RIENG" and p["agent"] not in g:
                ghi("P1", "đường gọi", cho, "Lời giao không nêu tên Agent")
            for toi, nb in kn.ben_nhan(so, w, b["ma"]):
                if not nb.strip():
                    ghi("P1", "bên nhận", f"{cho} ({d})", f"Bước nhận {toi} chưa có bên nhận")
            if t.get("vai") == "SOAT" and not any(qt.buoc(lv, x)["tep"] for x in qt.to_tien(lv, b["ma"])):
                ghi("P1", "bên nhận", f"{cho} ({d})", "Cổng soát không có bước nào phía trước nộp tệp để soát")
            break
        if t["kieu"] != "RIENG":
            try:
                hd.cua(p["agent"])
            except hd.LoiHopDong as e:
                ghi("P1", "hợp đồng", cho, str(e))
        doc = {n.split(".")[0] for n in t["nguon"]}
        if t.get("vai"):
            for x in b["skill"]:
                k = _skill(x)
                muc = re.search(r"(?ims)^#+ [^\n]*(dữ liệu|nguồn|đầu vào)[^\n]*$.*?(?=^#|\Z)", k.read_text(encoding="utf-8")) if k and x.startswith("hr-") else None
                if con := {d for d in re.findall(r"DL\d{2}", muc[0] if muc else "") if any(n.startswith(d + ".") for n in dm.nguon())} - doc - KHO_GHI:
                    ghi("P2", "nguồn", cho, f"Skill {x} nhắc {', '.join(sorted(con))} mà Agent chưa được đọc. Khi cần, Agent phải hỏi, không được đoán. Muốn mở quyền thì chị quyết")
    ca = ca_thu()
    if ca is not None:
        for p in pc:
            c = ca.get(p["luong"])
            if not c or p["buoc"] not in c["buoc"]:
                ghi("P1", "ca thử", f"{p['luong']}.{p['buoc']} {p['agent']}", "Chưa có ca thử trong kiem_thu/ca_luong.toml")
        for m, c in ca.items():
            if lo := [x for x in ten if x in c["cau"]]:
                ghi("P1", "ca thử", m, f"Câu giao việc nêu sẵn tên {lo[0]}, nên không chứng minh được hệ tự chọn Agent")
            if la := set(c["buoc"]) - {b["ma"] for b in (qt.tat_ca().get(m) or {"buoc": []})["buoc"]}:
                ghi("P1", "ca thử", m, f"Ca thử nhắc bước không có: {', '.join(sorted(la))}")
        for m in sorted(set(qt.tat_ca()) - set(ca)):
            ghi("P1", "ca thử", m, "Quy trình chưa có ca thử")
    if moc:
        for muc, x in so_moc():
            ghi(muc, "phiên bản", "", x)
    return sorted(ra, key=lambda x: (x["muc"], x["nhom"], x["cho"]))


class _SoGia:
    """Vừa đủ để hỏi bên nhận và lệnh gọi của một bước, không mở sổ nào."""

    def __init__(self, l: dict):
        self._l, self.chay, self.v = l, {}, type("V", (), {"thu": True, "ten": ""})()

    def luong(self, w: dict) -> dict:
        return self._l


def chot(ds: list[dict]) -> str:
    if con := [x for x in ds if x["muc"] in ("P0", "P1") and x["nhom"] != "phiên bản"]:
        raise LoiHCNS(f"Chưa chốt được mốc: còn {len(con)} lỗi P0, P1. Lỗi đầu: {con[0]['cho']} {con[0]['loi']}")
    ghi_nguyen_tu(TEP_MOC, json.dumps(dau_van_tay(), ensure_ascii=False, indent=1, sort_keys=True) + "\n")
    return f"Đã chốt mốc kết nối cho {len(tat_ca_tn())} tác nhân, {len(qt.tat_ca())} quy trình. Mốc chỉ ghi nhận cách nối, không bật Agent nào."


# ---------- bằng chứng từ sổ ----------
def bang_chung(vung: list[Path]) -> dict[tuple[str, str, str], dict]:
    """{(quy trình, bước, tác nhân): {muc, ...}} đọc từ các sổ. Bản Agent khác bản đang dùng thì không tính."""
    from so import So
    ten, ra = tat_ca_tn(), {}
    for g in vung:
        so = So(Vung(duong=str(g)), "KIEM")
        nhan = {}
        for b in so.ban_giao.values():
            if b["ack_status"] in ("DA_NHAN", "TRA_LAI") and b.get("dung") and not b["dung"].startswith("BO_QUA"):
                nhan.setdefault(b["run_id"] or (b["ma"], b["from_step"]), []).append(b)
        for r in so.chay.values():
            if r["agent"] not in ten or r.get("phien_ban") != ten[r["agent"]]["phien_ban"]:
                continue
            c = r.get("chung_nhan") or {}
            that = bool(c) or r["kieu"] == "HAM"
            ok = r["kq"] in kn.DUOC | {"da_tra_loi", "needs_input", "needs_approval", "blocked"}
            bg = nhan.get(r["run_id"], [])
            muc = 1 + ok + (ok and that) + bool(ok and that and bg) if ok else 1
            _nang(ra, (so.viec[r["ma"]]["luong"], r["buoc"], r["agent"]), muc + (not so.v.thu and muc == 4), g.name, r["ma"], r["run_id"], bg, qua=bool(c) and str(c["agent_id"])[:8] != c["phien"], kq=r["kq"])
        for w in so.viec.values():
            for m, s in w["buoc"].items():
                for a, x in (s.get("agent") or {}).items():
                    if ten.get(a, {}).get("kieu") == "RIENG":
                        bg = nhan.get((w["ma"], m), [])
                        _nang(ra, (w["luong"], m, a), 4 if bg else 3, g.name, w["ma"], x.get("dau", ""), bg, qua=True, kq="ok")
    return ra


def _nang(ra: dict, k: tuple, muc: int, vung: str, viec: str, run: str, bg: list, qua: bool, kq: str) -> None:
    x = ra.setdefault(k, {"muc": -1, "lan": 0, "ket": {}})
    x["lan"] += 1
    x["ket"][kq] = x["ket"].get(kq, 0) + 1
    if (muc, qua) > (x["muc"], x.get("qua", False)):
        x.update(muc=muc, vung=vung, viec=viec, run=run, qua=qua, nhan="; ".join(f"{b['to_step']} {b['receiver']}: {b['ack_status']} ({b['dung']})" for b in bg))


COT = ["Mã quy trình", "Quy trình", "Bước", "Tên bước", "Đơn vị", "Điều kiện gọi", "Tác nhân", "Phiên bản", "Loại", "Skill hoặc hàm", "Nguồn được đọc", "Sản phẩm", "Bước nhận và bên nhận", "Điều kiện nhận", "Người duyệt", "Câu giao thử", "Mức bằng chứng", "Qua điều phối", "Số lần chạy", "Kết quả các lần", "Bằng chứng", "Bên nhận đã dùng"]


def ban_do(bc: dict) -> list[list]:
    ca, ra, loai = ca_thu() or {}, [], {"SOAN": "Agent soạn", "SOAT": "Agent soát"}
    for p in phan_cong():
        t, b, l = p["t"], p["b"], p["l"]
        dv = [d for d in don_vi_cua(l) if b["ma"] in {x["ma"] for x in qt.theo_don_vi(l, d)["buoc"]}]
        lv = qt.theo_don_vi(l, dv[0])
        so, w = _SoGia(lv), {"ma": "V", "luong": p["luong"], "don_vi": dv[0], "buoc": {}, "ban": []}
        duyet = next((x for x in lv["buoc"] if x["loai"] == "DUYET" and b["ma"] in qt.to_tien(lv, x["ma"])), None)
        x = bc.get((p["luong"], p["buoc"], p["agent"]), {"muc": 0, "lan": 0, "ket": {}})
        ra.append([p["luong"], l["ten"], b["ma"], b["ten"], "; ".join(dv) if len(dv) < len(DON_VI) else "Tất cả", "; ".join(y for y in (kn.dieu_kien(t, p["luong"], b["ma"]), ("Sau " + ", ".join(b["sau"])) if b["sau"] else "Khi mở việc", "Bước tùy chọn" if b["tuy_chon"] else "") if y),
                   t["ma"], t["phien_ban"], loai.get(t.get("vai")) or ("Hàm" if t["kieu"] == "HAM" else "Agent riêng" if t["kieu"] == "RIENG" else "Agent đọc hiểu"), "; ".join(b["skill"]) or t["skill"], "; ".join(t["nguon"]), b["ket_qua"],
                   "; ".join(f"{m} {n}" if m != b["ma"] else f"Kết thúc: {n}" for m, n in kn.ben_nhan(so, w, b["ma"])), f"{t['ban_giao_quy_tac']}: {b['kiem']}", f"{duyet['ma']} {qt.ten_nguoi(duyet['quyen'], dv[0])}" if duyet else "Không có bước duyệt",
                   ca.get(p["luong"], {}).get("cau", ""), MUC[max(0, x["muc"])], "Có" if x.get("qua") else "Chưa", x["lan"], "; ".join(f"{k} {v}" for k, v in x["ket"].items()), f"{x['vung']} › {x['viec']} › {x['run']}" if x.get("viec") else "", x.get("nhan", "")])
    return ra


def ghi_csv(tep: Path, dong: list[list]) -> None:
    tep.parent.mkdir(parents=True, exist_ok=True)
    with open(tep, "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows([COT, *dong])


def lenh(a) -> tuple[str, dict, int]:
    ds = kiem()
    dem = {m: sum(x["muc"] == m for x in ds) for m in ("P0", "P1", "P2")}
    pc = phan_cong()
    ra = [f"Đã kiểm {len(pc)} chỗ nối của {len(tat_ca_tn())} tác nhân trên {len(qt.tat_ca())} quy trình: P0 {dem['P0']}, P1 {dem['P1']}, P2 {dem['P2']}."]
    hien = [x for x in ds if x["muc"] != "P2" or a.du]
    ra += [f"- {x['muc']} {x['nhom']}{' · ' + x['cho'] if x['cho'] else ''}: {x['loi']}." for x in hien[:60]]
    if len(hien) > 60:
        ra.append(f"- Còn {len(hien) - 60} dòng nữa, xem ở bảng xuất (--ra).")
    if dem["P2"] and not a.du:
        ra.append("Xem các dòng P2: thêm --du.")
    if a.chot:
        ra.append(chot(ds))
        ds = [x for x in ds if x["nhom"] != "phiên bản"]
    if a.ra or a.so_viec:
        vung = [Path(x.strip()) if ("/" in x or "\\" in x) else GOC / "vung_thu" / x.strip() for x in a.so_viec.split(";") if x.strip()]
        if thieu := [str(x) for x in vung if not x.is_dir()]:
            raise LoiHCNS(f"Không thấy sổ {thieu[0]}")
        dong = ban_do(bang_chung(vung))
        tep = Path(a.ra or GOC / "tac_nhan" / "BAN_DO_KET_NOI.csv")
        ghi_csv(tep, dong)
        i = COT.index("Mức bằng chứng")
        ra.append(f"Bản đồ {len(dong)} chỗ nối: {tep}. " + "; ".join(f"mức {m}: {n}" for m in MUC if (n := sum(d[i] == m for d in dong))) + ".")
    return "\n".join(ra), {"loi": ds, "dem": dem}, int(any(x["muc"] in ("P0", "P1") for x in ds))
