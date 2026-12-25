"""Nối Agent với bước quy trình: ai làm bước nào, kết quả đi đâu, bên nhận đã dùng chưa.

Bốn mốc của một bàn giao theo bước (Agent soạn, soát và Agent riêng):
- DA_TAO: Agent đã trả kết quả, máy đã nhận. Chưa ai dùng.
- DA_CHUYEN: bước được ghi xong và tệp đã nộp đúng là bản Agent soạn (so chữ).
- DA_NHAN: bên nhận đã dùng: gói của Agent sau có nội dung đó, người có quyền đã quyết, hoặc bước sau đã ghi xong.
- TRA_LAI: bên nhận trả sửa, hoặc bước bị mở lại khi chưa ai nhận.
Không có bằng chứng thì mốc đứng yên, máy không tự nâng.
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

import danh_muc as dm
import quy_trinh as qt
from nen import LoiHCNS, bam_tep, chan_rieng, chuan, doc_json

DUOC = {"ok", "da_xac_nhan"}
KHOP_TOI_THIEU = 0.5  # tệp nộp giữ được ít nhất nửa số chữ của bản Agent soạn mới tính là dùng kết quả của Agent
TRAN_KQ = 40_000


# ---------- ai làm bước nào ----------
def phu_trach(luong: str, buoc: str) -> list[dict]:
    """Tác nhân của một bước theo thứ tự gọi, gồm cả Agent riêng. 02C dùng chung Agent của 02B."""
    goc = "02B" if luong == "02C" else luong
    return dm.cua_buoc(goc, buoc) + [t for t in dm.agent_rieng().values() if f"{goc}.{buoc}" in t["buoc"]]


def dang_bat(so, t: dict) -> bool:
    """Vùng thử không cần bật. Ở sổ thật theo che_do_tac_nhan.toml; Agent riêng có công tắc ở chính mục khai báo."""
    if so.v.thu:
        return True
    if t["kieu"] == "RIENG":
        return bool(t["bat"])
    c = dm.che_do()
    return c["chay_that"] and t["ma"] in c["bat"] and t["trang_thai"] == "SAN_SANG"


def dieu_kien(t: dict, luong: str, buoc: str) -> str:
    return t.get("dieu_kien", {}).get(f"{luong}.{buoc}", "")


def lenh_goi(so, w: dict, b: dict, t: dict) -> str:
    """Câu lệnh đầu tiên để đưa bước cho đúng tác nhân."""
    ma, vung = w["ma"], f" --thu {so.v.ten}" if so.v.thu and so.v.ten else ""
    if t["kieu"] == "RIENG":
        return f"giao Agent `{t['ma']}`: “{(t['loi_giao'].get(w['luong'] + '.' + b['ma']) or t['loi_giao'][b['ma']]).format(ma=ma)}{' Việc chạy thử, thêm' + vung + ' vào mỗi lệnh.' if vung else ''}”"
    if t.get("vai"):
        them = "".join(f" --nguon \"{n}=<tệp>\"" for n in t.get("nguon_bat_buoc", [])[:1]) if t["vai"] == "SOAT" else " --yeu-cau \"<lời giao và dữ kiện chị đã cho>\""
        return f"hcns nap-buoc {ma} --buoc {b['ma']}{them}{vung}, rồi hcns chay-tiep {ma}{vung}"
    if t["ma"] in ("nhan-dien-vi-tri", "trich-xuat-cv", "doi-chieu-tieu-chi", "soan-phieu-so-van"):
        return f"hcns cv-nap {ma} --danh-muc <tệp> --cau-hinh <tệp>{vung}, rồi hcns chay-tiep {ma}{vung}"
    if t["ma"] in ("doc-cong-van", "tach-viec-hop", "rut-bai-hoc"):
        return f"hcns van-ban-nap {ma} --tep <tệp>{vung}, rồi hcns chay-tiep {ma}{vung}"
    if t["kieu"] == "HAM":
        return f"hcns nap-dau-vao {ma} --ham {t['ma']} --tep <số liệu JSON> --nguon \"{t['nguon'][0]}=<tệp>\"{vung}, rồi hcns chay-tiep {ma}{vung}. Bỏ --tep thì lệnh in khuôn số liệu"
    return f"hcns nap-dau-vao {ma} --tep <phiếu JSON có mục payload.{t['ma']}>{vung}, rồi hcns chay-tiep {ma}{vung}"


def chi_dan(so, w: dict, b: dict) -> str:
    """Dòng “Agent phụ trách” in ở từng bước đang tới lượt."""
    ra = []
    for t in phu_trach(w["luong"], b["ma"]):
        dk, bat = dieu_kien(t, w["luong"], b["ma"]), dang_bat(so, t)
        loai = {"SOAN": "Agent soạn", "SOAT": "Agent soát"}.get(t.get("vai"), "Hàm" if t["kieu"] == "HAM" else "Agent")
        r = lan_dung(so, w, b, t)
        dau = f"- {loai} phụ trách{' (khi ' + dk + ')' if dk else ''}: `{t['ma']}` bản {t['phien_ban']}"
        if not bat:
            ra.append(f"{dau}, đang tắt{': ' + t['cho'] if t.get('cho') else ''}. Làm theo Skill.")
        elif r:
            ra.append(f"{dau}, đã có kết quả đạt ở {r['run_id']}. Ghi bước xong bằng đúng bản đó.")
        else:
            nguon = f" Nguồn bắt buộc: {', '.join(t['nguon_bat_buoc'])}." if t.get("nguon_bat_buoc") else ""
            ra.append(f"{dau}. Gọi: {lenh_goi(so, w, b, t)}.{nguon}")
    return "\n".join(ra)


# ---------- lần chạy mà bước đang dựa vào ----------
def lan_dung(so, w: dict, b: dict, t: dict, bam: list[str] | None = None) -> dict | None:
    """Lần chạy đạt mới nhất của tác nhân ở bước này, tính từ lần mở lại gần nhất. Agent soát thì phải đúng bản đang ở cổng."""
    if t.get("vai") == "SOAT":
        if bam is None:
            import soan_soat as ss
            bam = [x["bam"][:12] for x in ss.ban_hien_tai(so, w, b)]
        return next((r for r in reversed(so.chay.values()) if (r["ma"], r["buoc"], r["agent"]) == (w["ma"], b["ma"], t["ma"]) and r.get("ban_soat") == bam and r["kq"] in DUOC | {"da_tra_loi"}), None)
    tu = w.get("mo_stt", {}).get(b["ma"], 0)
    return next((r for r in reversed(so.chay.values()) if (r["ma"], r["buoc"], r["agent"]) == (w["ma"], b["ma"], t["ma"]) and r["stt"] > tu and r["kq"] in DUOC), None)


def _tu(chu: str) -> Counter:
    return Counter(re.findall(r"\w+", chuan(chu)))


def do_khop(ban_agent: list[str], tep: Path) -> float:
    """Phần chữ của bản Agent soạn còn lại trong tệp nộp, từ 0 đến 1."""
    import soan_soat as ss
    from hop_dong import LoiHopDong
    try:
        co = _tu("\n".join(ss.doc_tep(tep)))
    except (LoiHopDong, OSError, ValueError):
        return 0.0
    ra = 0.0
    for x in [*ban_agent, "\n".join(ban_agent)]:
        if n := sum((a := _tu(x)).values()):
            ra = max(ra, sum((a & co).values()) / n)
    return round(ra, 2)


def gan_agent(so, w: dict, b: dict, tep: Path | None) -> dict:
    """{mã Agent: {run, khop}}: các lần chạy mà bước đang ghi xong thật sự dùng tới. Tệp nộp khác hẳn bản Agent soạn thì không gắn."""
    ra = {}
    for t in phu_trach(w["luong"], b["ma"]):
        if t["kieu"] == "RIENG":
            if tep and (d := dau_rieng(so, t["ma"], tep)):
                ra[t["ma"]] = {"run": "", "dau": d["agent_id"], "khop": 1.0}
            continue
        r = lan_dung(so, w, b, t)
        if not r:
            continue
        x = {"run": r["run_id"]}
        if t.get("vai") == "SOAN" and b["tep"]:
            d = doc_json(so.v.goc / r["artifact"])["result"]
            x["khop"] = do_khop([n["noi_dung"] for n in d["ban_nhap"]], tep) if tep and d and d["ban_nhap"] else 0.0
            if x["khop"] < KHOP_TOI_THIEU:
                continue
        ra[t["ma"]] = x
    return ra


def kiem_qua_agent(so, w: dict, b: dict, tep: str, ly_do: str) -> None:
    """Bước đã có Agent đang bật thì phải dùng kết quả của Agent đó. Làm cách khác thì ghi lý do, để sổ không nhận nhầm là Agent đã làm."""
    can = [t for t in phu_trach(w["luong"], b["ma"]) if t["kieu"] != "HAM" and dang_bat(so, t)]
    if b["loai"] not in ("TU", "NHAP", "CONG") or not can:
        return
    if ly_do.strip():
        cuoi = next((r for r in reversed(so.chay.values()) if (r["ma"], r["buoc"]) == (w["ma"], b["ma"]) and r["agent"] in {t["ma"] for t in can if t["kieu"] != "RIENG"}), None)
        if cuoi and cuoi["kq"] in ("needs_input", "blocked"):  # Agent dừng đúng thì phiên chính không được làm thay để đi tiếp
            raise LoiHCNS(f"{cuoi['agent']} đang dừng ở bước {b['ma']} để hỏi: {(cuoi.get('cau_hoi') or 'xem kết quả ' + cuoi['run_id'])[:300]} Không làm thay khi câu này chưa có trả lời của người có quyền. "
                          f"Ghi trả lời bằng lệnh tra-loi {cuoi['run_id']} (ai nói, lúc nào), rồi giao lại cho Agent. Chưa có trả lời thì ghi cho-bo-sung.")
        return
    p = so._tep(w, tep)[0] if tep else None
    if gan_agent(so, w, b, p):
        return
    co = [t for t in can if t["kieu"] != "RIENG" and lan_dung(so, w, b, t)]
    if co:
        raise LoiHCNS(f"Tệp nộp ở bước {b['ma']} khác hẳn bản {co[0]['ma']} đã soạn, nên chưa ghi là kết quả của Agent. Nộp đúng bản đã soạn (được sửa câu chữ), hoặc thêm --khong-qua-agent “lý do”.")
    raise LoiHCNS(f"Bước {b['ma']} có Agent phụ trách mà chưa có kết quả đạt. " + " Hoặc ".join(f"{t['ma']}{' khi ' + dieu_kien(t, w['luong'], b['ma']) if dieu_kien(t, w['luong'], b['ma']) else ''}: {lenh_goi(so, w, b, t)}." for t in can)
                  + " Không dùng được Agent thì thêm --khong-qua-agent “lý do”.")


# ---------- dấu của Agent riêng ----------
def _tep_dau(so, agent: str, tep: Path) -> Path:
    return tep.parent / "_DAU" / f"{agent}__{tep.stem}.json"


def ghi_dau_rieng(agent: str, tep: Path, agent_id: str, phien: str, luc: str) -> None:
    """Móc quyền gọi khi Agent riêng tạo tệp kết quả: để lại dấu đúng Agent đó đã viết tệp này."""
    import json

    from nen import ghi_nguyen_tu
    p = tep.parent / "_DAU" / f"{agent}__{tep.stem}.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    ghi_nguyen_tu(p, json.dumps({"agent": agent, "tep": tep.name, "agent_id": agent_id, "phien": phien, "luc": luc}, ensure_ascii=False))


def dau_rieng(so, agent: str, tep: Path) -> dict | None:
    p = _tep_dau(so, agent, tep)
    return doc_json(p) if p.is_file() else None


# ---------- kết quả bước trước đi sang bước sau ----------
def _chu_result(d: dict | None) -> str:
    """Kết quả của tác nhân viết thành chữ để bước sau đọc. Agent soạn thì giữ đủ bản nháp, dữ kiện, phép tính, chỗ thiếu."""
    import json
    if not d:
        return ""
    if "ket_luan" not in d or "ban_nhap" not in d:  # hàm cũng có trường ban_nhap nhưng không theo khuôn Agent soạn
        return json.dumps(d, ensure_ascii=False, indent=1)
    ra = [d["ket_luan"]]
    ra += [f"\n## {x['ten']} ({x['loai']})\n{x['noi_dung']}" for x in d["ban_nhap"]]
    for ten, ds in (("Dữ kiện đã dùng", [f"{x['gia_tri']}: “{x['trich']}”" for x in d["du_kien"]]), ("Phép tính máy đã tính lại", [f"{x['ten']}: {x['bieu_thuc']} = {x['ket_qua']}" for x in d["phep_tinh"]]),
                    ("Số Agent đề xuất, chưa có trong nguồn", [f"{x['gia_tri']}: {x['ly_do']}" for x in d["de_xuat"]]), ("Còn thiếu", [f"{x['muc']}: {x['hoi']} (hỏi {x['ai']})" for x in d["con_thieu"]]),
                    ("Cần người có quyền quyết", [f"{x['viec']} (người quyết: {x['ai']}). Phương án: {'; '.join(x['phuong_an']) or 'chưa nêu'}" for x in d["can_quyet"]])):
        if ds:
            ra += [f"\n## {ten}", *(f"- {x}" for x in ds)]
    return "\n".join(ra)


def ket_qua_truoc(so, w: dict, buoc: str) -> list[dict]:
    """Kết quả của tác nhân ở các bước trước mà chưa nằm trong tệp nộp: [{buoc, agent, run, chu}]."""
    l, ra = so.luong(w), []
    for m in qt.to_tien(l, buoc):
        s, b = w["buoc"].get(m, {}), qt.buoc(l, m)
        if s.get("tt") != "XONG" or b["loai"] in ("CONG", "DUYET") or (b["tep"] and s.get("ban")):
            continue
        for agent, x in (s.get("agent") or {}).items():
            r = so.chay.get(x.get("run", ""))
            if not r or not r.get("artifact"):
                continue
            p = so.v.goc / r["artifact"]
            if not p.is_file() or bam_tep(p) != r["bam_kq"]:
                raise LoiHCNS(f"Tệp kết quả {r['run_id']} của bước {m} bị mất hoặc đã đổi sau khi nhận. Mở lại bước {m} rồi giao lại.")
            chu = _chu_result(doc_json(p)["result"])
            if len(chu) > TRAN_KQ:
                chu = chu[:TRAN_KQ] + f"\n(Máy cắt bớt {len(chu) - TRAN_KQ} ký tự. Bản đủ ở {r['artifact']}; cần phần đã cắt thì ghi vào mục còn thiếu.)"
            ra.append({"buoc": m, "agent": agent, "run": r["run_id"], "mat": r["mat"], "chu": chu})
    return ra


def _lan_soat_loi(so, w: dict, buoc: str) -> list[dict]:
    """Các lần Agent soát trả sửa ở những cổng đứng sau bước này, tính từ lần người có quyền xem gần nhất."""
    from soan_soat import MA_SUA
    l = so.luong(w)
    cong = {b["ma"] for b in l["buoc"] if b["loai"] == "CONG" and buoc in qt.to_tien(l, b["ma"])}
    ds = [r for r in so.chay.values() if r["ma"] == w["ma"] and r["buoc"] in cong and r.get("vai") == "SOAT" and r["loi_ma"] == MA_SUA]
    xem = max((i for i, r in enumerate(ds) if r.get("da_xem")), default=-1)
    return [r for r in ds[xem + 1:] if r["kq"] in ("needs_input", "blocked")]


def loi_soat(so, w: dict, buoc: str) -> str:
    """Lỗi còn lại của lần soát mới nhất ở từng cổng, có mã, để bước soạn sửa đúng chỗ."""
    from soan_soat import MA_SUA
    tu = max((r["stt"] for r in so.chay.values() if (r["ma"], r["buoc"]) == (w["ma"], buoc) and r["kq"] in DUOC), default=0)  # lần soạn mới nhất đã sửa thì lỗi cũ không gửi lại
    l, moi = so.luong(w), {}
    for r in so.chay.values():
        if r["ma"] == w["ma"] and r.get("vai") == "SOAT" and r["loi_ma"] == MA_SUA and r["kq"] in ("needs_input", "blocked") and r["stt"] > tu and buoc in qt.to_tien(l, r["buoc"]):
            moi[r["buoc"]] = r
    ra = []
    for m, r in moi.items():
        d = doc_json(so.v.goc / r["artifact"])["result"]
        ra += [f"Cổng {m} ({r['agent']}, lần chạy {r['run_id']}) trả sửa: {d['ly_do']}"]
        ra += [f"[{x['ma']}] Mức {x['muc']}. Chỗ sai: “{x['trich']}”. Vì sao: {x['van_de']}. Sửa: {x['cau_sua']}{'. Căn cứ: ' + x['can_cu'] if x['can_cu'] else ''}" for x in d["loi"]]
        ra += [f"Chưa kiểm được: {x['muc']}. Cần {x['can_gi']}" for x in d["khong_kiem_duoc"]]
        if r.get("da_xem"):
            ra.append(f"Hướng xử lý của người có quyền: {r['da_xem']}")
    return "\n".join(ra)


def kiem_vong_soat(so, w: dict, buoc: str) -> None:
    """Hai lượt tự sửa. Bản thứ ba vẫn bị trả thì dừng và chuyển người, kèm lỗi còn lại."""
    ds = _lan_soat_loi(so, w, buoc)
    if len({tuple(r.get("ban_soat") or [r["run_id"]]) for r in ds}) <= dm.gioi_han_tu_sua():
        return
    r = ds[-1]
    d = doc_json(so.v.goc / r["artifact"])["result"]
    from hop_dong import LoiHopDong
    con = "" if w.get("mat") == "M3" else " Lỗi còn lại: " + "; ".join(f"[{x['ma']}] {x['van_de']}" for x in d["loi"][:6]) + "."
    raise LoiHopDong("REVIEW_LIMIT", f"Bước {buoc} đã qua {dm.gioi_han_tu_sua()} lượt tự sửa mà Agent soát vẫn trả lại. Dừng để người có quyền xem.{con} Xem xong thì ghi hướng xử lý: hcns thu-lai {r['run_id']} --nguoi \"HCNS\" --ly-do \"<hướng sửa>\"")


def sau_soat_loi(so, r: dict) -> str:
    """Lệnh kế tiếp sau khi Agent soát chưa cho đạt: trả sửa thì về đúng bước soạn; còn lại thì hỏi người có dữ liệu."""
    from soan_soat import MA_SUA
    w, vung = so.lay(r["ma"]), f" --thu {so.v.ten}" if so.v.thu and so.v.ten else ""
    ma, l = w["ma"], so.luong(w)
    if r["loi_ma"] != MA_SUA:
        return f"Bước sau: hỏi người có dữ liệu đúng câu ở trên, rồi nạp lại cổng kèm phần đã có: hcns nap-buoc {ma} --buoc {r['buoc']} …{vung}. Cổng chưa đóng được."
    d = doc_json(so.v.goc / r["artifact"])["result"]
    truoc = [m for m in qt.to_tien(l, r["buoc"]) if qt.buoc(l, m)["loai"] == "NHAP"]
    sai = [m for m in truoc if any(x["nguon"].startswith(f"NHAP-{m}-") for x in d["loi"])] or truoc[-1:]
    if not sai:
        return "Bước sau: sửa bản, ghi lại bước soạn rồi nạp soát lại. Cổng chưa đóng được."
    ds = _lan_soat_loi(so, w, sai[0])
    if len({tuple(x.get("ban_soat") or [x["run_id"]]) for x in ds}) > dm.gioi_han_tu_sua():
        return f"Đã hết {dm.gioi_han_tu_sua()} lượt tự sửa. Dừng, chuyển HCNS xem các lỗi còn lại ở trên. Có hướng xử lý thì ghi: hcns thu-lai {r['run_id']} --nguoi \"HCNS\" --ly-do \"<hướng sửa>\"{vung}, rồi mới sửa tiếp."
    return f"Bước sau: hcns lam-lai {ma} --ve-buoc {sai[0]} --ly-do \"Soát trả sửa {', '.join(x['ma'] for x in d['loi'])}\"{vung}, rồi hcns nap-buoc {ma} --buoc {sai[0]} …{vung} (lỗi có mã tự đi kèm). Cổng chưa đóng được."


# ---------- bàn giao theo bước ----------
def ben_nhan(so, w: dict, buoc: str) -> list[tuple[str, str]]:
    """[(bước nhận, bên nhận)] theo đúng quy trình của đơn vị. Bước cuối thì HCNS nhận và giao cho người dùng."""
    l, ra = so.luong(w), []
    ke, bo = [b["ma"] for b in l["buoc"] if buoc in b["sau"]], lambda m: w["buoc"].get(m, {}).get("tt") == "BO_QUA"
    while any(bo(m) for m in ke):  # bước tùy chọn đã bỏ qua thì kết quả đi thẳng tới bước đứng sau nó
        ke = list(dict.fromkeys(y for m in ke for y in ([b["ma"] for b in l["buoc"] if m in b["sau"]] if bo(m) else [m])))
    for b in [b for b in l["buoc"] if b["ma"] in ke]:
        if b["loai"] == "DUYET":
            ra.append((b["ma"], qt.ten_nguoi(b["quyen"], w["don_vi"], w.get("ne_tranh", ()))))
        elif ds := [t for t in phu_trach(w["luong"], b["ma"]) if dang_bat(so, t)]:
            ra.append((b["ma"], next((t["ma"] for t in ds if t.get("vai")), ds[0]["ma"])))
        else:
            ra.append((b["ma"], b["ai"] or "HCNS"))
    return ra or [(buoc, "HCNS")]


def _cua(so, w: dict, tt: tuple[str, ...], tu: str = "", toi: str = "") -> list[dict]:
    """Bàn giao theo bước của các lần chạy đang dùng."""
    dung = {x.get("run") for s in w["buoc"].values() for x in (s.get("agent") or {}).values()}
    return [b for b in so.ban_giao.values() if b["ma"] == w["ma"] and b.get("theo_buoc") and b["ack_status"] in tt and (not tu or b["from_step"] == tu) and (not toi or b["to_step"] == toi)
            and (tt != ("DA_CHUYEN",) or b["run_id"] in dung or not b["run_id"])]


def _xn(so, ds: list[dict], tt: str, nguoi: str, bang_chung: str = "", ly_do: str = "", dung: str = "") -> None:
    if ds:
        so.ghi("BG_XN", ds[0]["ma"], {"handoff_ids": [b["handoff_id"] for b in ds], "ack_status": tt, "nguoi": nguoi, "bang_chung": bang_chung[:300], "ly_do": ly_do[:300], **({"dung": dung} if dung else {})})
        import dieu_phoi as dp
        dp.dl34(so)


def sau_khi_xong(so, w: dict, b: dict, agent: dict) -> None:
    """Bước vừa ghi xong: kết quả của Agent bước này chuyển đi; kết quả của bước trước coi như đã được dùng ở bước này."""
    run = {x["run"] for x in agent.values() if x.get("run")}
    _xn(so, [x for x in _cua(so, w, ("DA_TAO",), tu=b["ma"]) if x["run_id"] in run], "DA_CHUYEN", "HCNS", f"Bước {b['ma']} đã ghi xong bằng kết quả này")
    for ma, x in agent.items():
        if not x.get("run"):  # Agent riêng không chạy qua gói: lập bàn giao từ bản đã nộp
            import dieu_phoi as dp
            dp.ban_giao_rieng(so, w, b, ma, x)
    _xn(so, _cua(so, w, ("DA_CHUYEN",), toi=b["ma"]), "DA_NHAN", next(iter(agent), "") or b["ai"] or "HCNS", w["buoc"][b["ma"]].get("bang_chung") or f"Bước {b['ma']} ghi xong: {w['buoc'][b['ma']].get('ket_qua', '')}", dung=f"BUOC {b['ma']}")
    _dung_ban_ky_nhan(so, w, b["ma"], f"BUOC {b['ma']}")
    thuong = [x for x in so.ban_giao.values() if x["ma"] == w["ma"] and not x.get("theo_buoc") and not x["bat_buoc"] and x["from_step"] == b["ma"] and x["receiver"] == "HCNS" and x["ack_status"] == "DA_CHUYEN"]
    _xn(so, thuong, "DA_NHAN", "HCNS", f"Dùng để ghi xong bước {b['ma']}", dung=f"BUOC {b['ma']}")


def khi_giao(so, w: dict, r: dict, nguon: list[dict]) -> None:
    """Agent sau đã được giao gói có nội dung của bước trước: đó là lúc bên nhận nhận đúng bản."""
    if not r.get("vai"):
        return
    co = {m[1] for n in nguon if (m := re.match(r"(?:NHAP|KQ)-(B[0-9A-ZĐ]{1,3})-", n["ref"]))}
    if r["agent"] == "doi-soat-luong":  # máy đọc bảng thay Agent, mã băm của bảng nằm ở ban_soat
        co |= {b["buoc"] for b in w["ban"] if b["bam"][:12] in (r.get("ban_soat") or [])}
    dung = {x.get("run") for s in w["buoc"].values() for x in (s.get("agent") or {}).values()}
    lai = [b for b in _cua(so, w, ("TRA_LAI",), toi=r["buoc"]) if b["run_id"] in dung]  # bản từng bị trả mà vẫn đang dùng thì lần giao này là nhận lại
    _xn(so, [b for b in _cua(so, w, ("DA_CHUYEN",), toi=r["buoc"]) + lai if b["from_step"] in co and b["receiver"] == r["agent"]], "DA_NHAN", r["agent"], f"{r['run_id']} nhận đúng nội dung trong gói", dung=r["run_id"])


def khi_soat_loi(so, w: dict, r: dict) -> None:
    """Agent soát trả sửa: bàn giao tới cổng đó chuyển sang trả lại, kèm mã lỗi. Chỉ hỏi thêm dữ liệu thì bản vẫn là đã nhận."""
    from soan_soat import MA_SUA
    if r["kq"] == "needs_input" and r["loi_ma"] != MA_SUA:
        return
    d = doc_json(so.v.goc / r["artifact"])["result"] if r.get("artifact") else None
    if d and r.get("vai") == "SOAT" and r["kq"] in ("needs_input", "blocked"):
        _xn(so, [b for b in _cua(so, w, ("DA_NHAN",), toi=r["buoc"]) if b.get("dung") == r["run_id"]], "TRA_LAI", r["agent"], ly_do=f"{r['run_id']}: " + (", ".join(x["ma"] for x in d["loi"]) or d["ket_luan"]), dung=r["run_id"])


def thay_moi(so, b: dict) -> bool:
    """Cùng Agent, cùng nơi nhận, cùng đối tượng đã có bàn giao mới hơn: bản này không còn ai phải nhận."""
    k = lambda x: (x["ma"], x["from_step"], x["to_step"], x["receiver"], x.get("doi_tuong"), so.chay.get(x["run_id"], {}).get("agent"))
    ds = list(so.ban_giao.values())
    return any(k(x) == k(b) for x in ds[ds.index(b) + 1:])


def ky_nhan(so, w: dict, toi: str = "") -> list[dict]:
    """Bàn giao buộc có người ký nhận mà chưa ai nhận, bỏ bản đã có bản mới thay."""
    return [b for b in so.ban_giao.values() if b["ma"] == w["ma"] and b["bat_buoc"] and b["ack_status"] != "DA_NHAN" and (not toi or b["to_step"] == toi) and not thay_moi(so, b)]


def _dung_ban_ky_nhan(so, w: dict, buoc: str, dung: str) -> None:
    """Người nhận đã ký nhận rồi bước nhận mới xong: ghi rõ kết quả đã được dùng ở bước đó."""
    for b in [b for b in so.ban_giao.values() if b["ma"] == w["ma"] and b["bat_buoc"] and b["to_step"] == buoc and b["ack_status"] == "DA_NHAN" and not b.get("dung") and not thay_moi(so, b)]:
        _xn(so, [b], "DA_NHAN", b.get("nguoi") or b["receiver"], b.get("bang_chung") or f"Bước {buoc} đã xong", dung=dung)


def khi_quyet(so, w: dict, buoc: str, nguoi: str, bang_chung: str) -> None:
    _xn(so, _cua(so, w, ("DA_CHUYEN",), toi=buoc), "DA_NHAN", nguoi, bang_chung, dung=f"QUYET {buoc}")
    # đúng người phải ký nhận vừa quyết bước này, có bằng chứng: quyết định đó cũng là lời nhận. Người khác quyết thì vẫn phải ký nhận riêng
    chuc, nguyen = qt.ma_chuc(nguoi), lambda b: (p := so.v.goc / b["artifact_ref"]).is_file() and bam_tep(p) == b["bam_kq"]
    _xn(so, [b for b in ky_nhan(so, w, buoc) if bang_chung and chuc and b["ack_status"] == "DA_CHUYEN" and chuc == qt.ma_chuc(b["receiver"]) and nguyen(b)], "DA_NHAN", nguoi, bang_chung, dung=f"QUYET {buoc}")
    _dung_ban_ky_nhan(so, w, buoc, f"QUYET {buoc}")


def khi_bo_qua(so, w: dict, buoc: str, ly_do: str) -> None:
    """Bước nhận không áp dụng: đóng bàn giao, ghi rõ là không được dùng ở bước đó."""
    ds = _cua(so, w, ("DA_CHUYEN",), toi=buoc)
    _xn(so, ds, "DA_NHAN", "HCNS", f"Bước {buoc} không áp dụng: {ly_do}", dung=f"BO_QUA {buoc}")
    import dieu_phoi as dp
    for x in ds:  # chuyển tiếp cho bên đứng sau bước bỏ qua
        dp.chuyen_tiep(so, w, x, ben_nhan(so, w, x["from_step"]))


def khi_mo_lai(so, w: dict, mo: list[str], nguoi: str, ly_do: str, toi: str = "") -> None:
    """Mở lại bước: bàn giao chưa ai nhận của các bước đó, và bản đang trình người quyết, chuyển sang trả lại."""
    ds = [b for b in so.ban_giao.values() if b["ma"] == w["ma"] and b.get("theo_buoc") and b["ack_status"] in ("DA_TAO", "DA_CHUYEN") and (b["from_step"] in mo or toi and b["to_step"] == toi)]
    _xn(so, ds, "TRA_LAI", nguoi, ly_do=ly_do)


def con_treo(so, w: dict) -> list[dict]:
    """Kết quả đang dùng mà bên nhận chưa nhận. Còn dòng nào thì việc chưa được hoàn tất. Bước cuối do lệnh hoàn tất xác nhận."""
    dung = {x.get("run") for s in w["buoc"].values() for x in (s.get("agent") or {}).values()} - {"", None}
    return [b for b in so.ban_giao.values() if b["ma"] == w["ma"] and b.get("theo_buoc") and b["run_id"] in dung and b["ack_status"] in ("DA_TAO", "DA_CHUYEN") and b["to_step"] != b["from_step"]]


def khi_hoan_tat(so, w: dict, noi_nhan: str) -> None:
    _xn(so, [b for b in so.ban_giao.values() if b["ma"] == w["ma"] and b.get("theo_buoc") and b["ack_status"] == "DA_CHUYEN" and b["to_step"] == b["from_step"]], "DA_NHAN", "HCNS", noi_nhan, dung="HOAN_TAT")


def kiem_ly_do(ly_do: str) -> str:
    chan_rieng(ly_do)
    return ly_do.strip()[:300]
