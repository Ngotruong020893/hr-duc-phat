"""Danh mục tác nhân, quy tắc, nguồn chuẩn: đọc, kiểm chéo, sinh ma trận. Mỗi thứ chỉ khai báo ở một tệp."""
from __future__ import annotations

import csv
import re
import tomllib
import unicodedata
from functools import lru_cache

import quy_trinh as qt
from nen import DON_VI, GOC, SKILL_SRC, XUONG

TEP_TN, TEP_QT, TEP_NG = GOC / "tac_nhan" / "tac_nhan.toml", GOC / "quy_tac" / "quy_tac.toml", GOC / "nguon_chuan" / "sources.csv"
TEP_TM = GOC / "cau_hinh" / "thu_muc_vi_tri.toml"
CHE_DO = GOC / "cau_hinh" / "che_do_tac_nhan.toml"
DUNG_LENH = {"02B.B1", "02B.B4", "02C.B1", "02C.B2", "02C.B3", "02C.B4"}  # tiếp nhận và lập bảng CV làm bằng lệnh cv-quet, cv-bang; 02C dùng chung ba Agent của 02B
TINH_TRANG = {"CO", "TRONG", "CHUA_CO", "CHUA_DU"}


def _gop(p, khoa: str) -> dict[str, dict]:
    d = tomllib.loads(p.read_text(encoding="utf-8"))
    ds = [d["mac_dinh"] | x for x in d[khoa]]
    if trung := {x["ma"] for x in ds if sum(y["ma"] == x["ma"] for y in ds) > 1}:
        raise ValueError(f"{p.name}: mã lặp {', '.join(sorted(trung))}")
    return {x["ma"]: x for x in ds}


@lru_cache(maxsize=1)
def tac_nhan() -> dict[str, dict]:
    return _gop(TEP_TN, "tac_nhan")


@lru_cache(maxsize=1)
def agent_rieng() -> dict[str, dict]:
    """Agent có công cụ riêng, không chạy qua gói. Cùng tệp khai báo nên không có danh mục thứ hai."""
    d = tomllib.loads(TEP_TN.read_text(encoding="utf-8"))
    return {x["ma"]: d["mac_dinh"] | {"kieu": "RIENG"} | x for x in d.get("agent_rieng", [])}


def gioi_han_tu_sua() -> int:
    return tomllib.loads(TEP_TN.read_text(encoding="utf-8"))["vong_soat"]["tu_sua_toi_da"]


@lru_cache(maxsize=1)
def quy_tac() -> dict[str, dict]:
    return _gop(TEP_QT, "quy_tac")


@lru_cache(maxsize=1)
def nguon() -> dict[str, dict]:
    with open(TEP_NG, encoding="utf-8-sig", newline="") as f:
        return {r["MA"]: r for r in csv.DictReader(f)}


@lru_cache(maxsize=1)
def skill_vi_tri() -> dict[str, dict]:
    """Mã vị trí → Skill riêng và tệp quy ước đưa vào gói Agent."""
    ds = tomllib.loads(TEP_TN.read_text(encoding="utf-8")).get("skill_vi_tri", [])
    return {x["ma"]: x for x in ds}


@lru_cache(maxsize=1)
def thu_muc_vi_tri() -> list[dict]:
    return tomllib.loads(TEP_TM.read_text(encoding="utf-8"))["thu_muc"]


def theo_thu_muc(ten: str) -> dict:
    """Tên thư mục CV → {'vi_tri': [...]} hoặc {'cho': lý do}. Nhiều thư mục cách nhau bằng ' | '. Không khớp thì {}."""
    vt, cho, la = set(), [], False
    for x in filter(None, (unicodedata.normalize("NFC", y).strip() for y in (ten or "").split(" | "))):
        d = next((d for d in thu_muc_vi_tri() if re.search(d["mau"], x, re.I)), None)
        if not d:
            la = True
        elif d.get("cho"):
            cho.append(d["cho"])
        else:
            vt |= set(d["vi_tri"])
    if la or (cho and vt):
        return {}
    return {"cho": "; ".join(dict.fromkeys(cho))} if cho else {"vi_tri": sorted(vt)} if vt else {}


def che_do() -> dict:
    return tomllib.loads(CHE_DO.read_text(encoding="utf-8"))


def kiem_che_do(c: dict) -> list[str]:
    """Bật ở sổ thật phải có danh sách rõ, người quyết và bằng chứng."""
    loi = [f"che_do_tac_nhan.toml: không có tác nhân {m}" for m in c["bat"] if m not in tac_nhan()]
    if c["chay_that"]:
        loi += [f"che_do_tac_nhan.toml: đã bật nhưng thiếu {k}" for k in ("nguoi_quyet", "bang_chung", "bat") if not c[k]]
    return loi


def cua_buoc(luong: str, buoc: str) -> list[dict]:
    """Các tác nhân phục vụ một bước, theo thứ tự."""
    return sorted((t for t in tac_nhan().values() if f"{luong}.{buoc}" in t["buoc"]), key=lambda t: t.get("thu_tu", 1))


def _co_ca(c: str) -> bool:
    """Ca thử ghi ở quy tắc phải có thật. Bản sao không kèm bộ thử thì bỏ qua phần này."""
    if c.startswith("vi_du/"):
        return (GOC / "hop_dong" / c).is_file()
    if "::" in c and (GOC / "kiem_thu").is_dir():
        t, f = c.split("::")
        p = GOC / "kiem_thu" / f"{t}.py"
        return p.is_file() and f"def {f}(" in p.read_text(encoding="utf-8")
    return True


def kiem() -> list[str]:
    """Kiểm chéo: tham chiếu thiếu, hai chủ cho một đầu ra, sai phiên bản, thiếu hợp đồng hay ví dụ."""
    import ham
    import hop_dong as hd
    loi, chu = [], {}
    for m, t in tac_nhan().items():
        for k in ("muc_tieu", "goi_khi", "loai_tru", "dau_ra", "nguon", "quyen", "cam", "khi_loi", "noi_nhan", "nguoi_kiem", "nguoi_quyet", "quy_tac", "buoc"):
            if not t.get(k):
                loi.append(f"{m}: thiếu mục {k}")
        if t["trang_thai"] == "CHO_DU_LIEU" and not t.get("cho"):
            loi.append(f"{m}: chờ dữ liệu nhưng chưa ghi chờ gì")
        loi += [f"{m}: không có nguồn {n} trong sources.csv" for n in t["nguon"] if n not in nguon()]
        loi += [f"{m}: không có quy tắc {q}" for q in t["quy_tac"] + [t["ban_giao_quy_tac"]] if q not in quy_tac()]
        if not (SKILL_SRC / t["skill"]).is_dir():
            loi.append(f"{m}: không có Skill {t['skill']}")
        if (t["kieu"] == "HAM") != (m in ham.HAM):
            loi.append(f"{m}: kiểu {t['kieu']} không khớp với mã trong ham.py")
        if (vai := t.get("vai")) and vai not in ("SOAN", "SOAT"):
            loi.append(f"{m}: vai {vai} không có")
        for b in t["buoc"]:
            l, _, x = b.partition(".")
            try:
                if qt.luong(l)["nhom"] != t["nhom"] and vai != "SOAT":  # ba Agent soát phục vụ cổng của mọi nhóm
                    if t["nhom"] not in {"04", "10"}:  # quét hạn hợp đồng và kiểm phiếu dịch vụ dùng cho hai nhóm
                        loi.append(f"{m}: bước {b} thuộc nhóm khác")
                bc = qt.buoc(qt.luong(l), x)
                if vai == "SOAT" and (bc["loai"] != "CONG" or t["skill"] not in bc["skill"]):
                    loi.append(f"{m}: bước {b} không phải cổng soát của Skill {t['skill']}")
                elif vai != "SOAT" and bc["loai"] in ("DUYET", "CONG") and m != "kiem-tra-luong":
                    loi.append(f"{m}: bước {b} là bước duyệt hoặc cổng soát, tác nhân không được làm")
                if vai == "SOAN" and (bc["loai"] not in ("TU", "NHAP") or not any(s.startswith("hr-") for s in bc["skill"])):
                    loi.append(f"{m}: bước {b} không phải bước soạn có Skill")
            except Exception as e:
                loi.append(f"{m}: {e}")
            for k in ((b, "đầu ra " + t["dau_ra"]), (b, f"thứ tự {t.get('thu_tu', 1)}")):
                if k in chu:
                    loi.append(f"Bước {b} có hai chủ cho cùng {k[1]}: {chu[k]} và {m}")
                chu[k] = m
        if t["noi_nhan"] in tac_nhan() and t["noi_nhan"] == m:
            loi.append(f"{m}: tự nhận kết quả của mình")
        try:
            hd.cua(m)
            vd = hd._doc(f"vi_du/{m}.json")
            loi += [f"{m}: ví dụ đạt sai hợp đồng: {x}" for p in ("payload", "result") for x in hd.kiem(vd["dat"][p], hd.cua(m)[p], p)]
            if not hd.kiem(vd["tu_choi"]["payload"], hd.cua(m)["payload"]):
                loi.append(f"{m}: ví dụ từ chối lại qua được hợp đồng")
        except hd.LoiHopDong as e:
            loi.append(f"{m}: {e}")
    co_hd = set(tac_nhan()) | {t["hop_dong"] for t in tac_nhan().values() if t.get("hop_dong")}
    loi += [f"Hợp đồng {p.stem} không có trong danh mục tác nhân" for p in (GOC / "hop_dong" / "tac_nhan").glob("*.json") if p.name.split(".")[0] not in co_hd]
    loi += [f"Bước {m}.{b['ma']} có Skill {', '.join(b['skill'])} nhưng chưa Agent hay hàm nào phục vụ" for m, l in qt.tat_ca().items() for b in l["buoc"]
            if b["loai"] in ("TU", "NHAP", "CONG") and any(s.startswith("hr-") for s in b["skill"]) and f"{m}.{b['ma']}" not in DUNG_LENH and not cua_buoc(m, b["ma"])]
    loi += [f"Thiếu tác nhân phục vụ nhóm {n}" for n in sorted(set(qt.nhom()) - {t["nhom"] for t in tac_nhan().values()})]
    for m, q in quy_tac().items():
        loi += [f"{m}: thiếu mục {k}" for k in ("khi", "lam", "pham_vi", "hieu_luc_tu", "nguoi_duyet", "bang_chung", "ca_thu") if not q.get(k)]
        loi += [f"{m}: không có ca thử {c}" for c in q.get("ca_thu", "").split("; ") if c and not _co_ca(c)]
        if set(q["pham_vi"]) - set(DON_VI):
            loi.append(f"{m}: phạm vi có đơn vị lạ")
    for m, t in agent_rieng().items():
        loi += [f"{m}: thiếu mục {k}" for k in ("muc_tieu", "goi_khi", "loai_tru", "dau_ra", "buoc", "nguoi_quyet", "cam", "skill", "loi_giao") if not t.get(k)]
        loi += [f"{m}: mã trùng với tác nhân khác"] if m in tac_nhan() else []
        loi += [f"{m}: không có nguồn {n} trong sources.csv" for n in t["nguon"] if n not in nguon()]
        if not any((g / t["skill"] / "SKILL.md").is_file() for g in (SKILL_SRC, XUONG / ".claude" / "skills")):
            loi.append(f"{m}: không có Skill {t['skill']}")
        for b in t["buoc"]:
            l, _, x = b.partition(".")
            if l not in qt.tat_ca() or x not in {y["ma"] for y in qt.luong(l)["buoc"]}:
                loi.append(f"{m}: không có bước {b}")
            elif qt.buoc(qt.luong(l), x)["loai"] in ("DUYET", "CONG"):
                loi.append(f"{m}: bước {b} là bước duyệt hoặc cổng soát, Agent không được làm")
            elif (khac := cua_buoc(l, x)) and not (t.get("dieu_kien", {}).get(b) and all(k.get("dieu_kien", {}).get(b) for k in khac)):
                loi.append(f"Bước {b} có hai chủ ({m}, {', '.join(k['ma'] for k in khac)}) mà chưa ghi điều kiện gọi của từng bên")
    dung = {q for t in tac_nhan().values() for q in t["quy_tac"] + [t["ban_giao_quy_tac"]]}
    loi += [f"Quy tắc {q} không ai dùng" for q in sorted(set(quy_tac()) - dung)]
    for m, n in nguon().items():
        if n["TINH_TRANG"] not in TINH_TRANG or n["PHAM_VI"] not in {"CHUNG", "TUNG_DON_VI", "TUNG_PHAP_NHAN"} or not re.fullmatch("M[1-3]", n["MAT"]) or not n["HAN_DO_CU_NGAY"].isdigit():
            loi.append(f"Nguồn {m}: sai tình trạng, phạm vi, mức mật hoặc giới hạn độ cũ")
        loi += [f"Nguồn {m}: thiếu {k}" for k in ("TRUONG", "KHOA", "ID_TEP", "CHU", "DOC", "GHI") if not n[k]]
        doc = {x.strip() for x in n["DOC"].split(";")} & set(tac_nhan())
        can = {t["ma"] for t in tac_nhan().values() if m in t["nguon"]}
        loi += [f"Nguồn {m}: {x} khai được đọc ở một nơi nhưng nơi kia không có" for x in sorted(doc ^ can)]
        if n["CHU"].startswith("hr-") and not (SKILL_SRC / n["CHU"]).is_dir():
            loi.append(f"Nguồn {m}: chủ dữ liệu {n['CHU']} không có trong _SKILL_SRC")
    for v, s in skill_vi_tri().items():
        if not (SKILL_SRC / s["skill"] / s["tep"]).is_file():
            loi.append(f"Skill riêng của {v}: không có tệp {s['skill']}/{s['tep']}")
        loi += [f"Skill riêng của {v}: không có tác nhân {x}" for x in s["tac_nhan"] if x not in tac_nhan()]
    for d in thu_muc_vi_tri():
        if bool(d.get("vi_tri")) == bool(d.get("cho")):
            loi.append(f"thu_muc_vi_tri.toml: dòng {d['mau']} phải có đúng một trong hai mục vi_tri, cho")
    return loi + kiem_che_do(che_do()) + kiem_agent()


def kiem_agent() -> list[str]:
    """Tệp .claude/agents phải đúng bản sinh từ danh mục, không ai sửa tay."""
    import sinh_tac_nhan as s
    loi = []
    for ten, chu in s.noi_dung().items():
        p = s.THU_MUC / ten
        if not p.exists():
            loi.append(f"Chưa sinh {ten}")
        elif p.read_text(encoding="utf-8") != chu:
            loi.append(f"{ten} khác bản sinh từ danh mục. Chạy lại lệnh sinh-tac-nhan")
    la = {p.name for p in s.THU_MUC.glob("*.md")} - set(s.noi_dung()) if s.THU_MUC.exists() else set()
    return loi + [f"Tác nhân lạ trong .claude/agents: {x}" for x in sorted(la)]


def ma_tran() -> list[dict]:
    """Nghiệp vụ → Workflow → bước → đầu ra → người chịu trách nhiệm → Skill hoặc tác nhân → nguồn → bước nhận → tình trạng."""
    ra = []
    for m, l in qt.tat_ca().items():
        for b in l["buoc"]:
            tn = cua_buoc(m, b["ma"]) + [t for t in agent_rieng().values() if f"{m}.{b['ma']}" in t["buoc"]]
            sau = [x["ma"] for x in l["buoc"] if b["ma"] in x["sau"]]
            chiu = " / ".join(dict.fromkeys(qt.ten_nguoi(b["quyen"], d) for d in b["chi_dv"] or DON_VI)) if b["loai"] == "DUYET" else \
                "Phiên soát riêng" if b["loai"] == "CONG" else b["ai"] if b["loai"] == "NGUOI" else "HCNS"
            ra.append({"nhom": f"{l['nhom']} {qt.nhom()[l['nhom']]['ten']}", "luong": f"{m} {l['ten']}", "buoc": f"{b['ma']} {b['ten']}", "loai": qt.LOAI[b["loai"]], "dau_ra": b["ket_qua"],
                       "chiu_trach_nhiem": chiu, "thuc_hien": "; ".join(f"{t['ma']} ({'hàm' if t['kieu'] == 'HAM' else 'Agent'})" + (f" khi {dk}" if (dk := t.get("dieu_kien", {}).get(f"{m}.{b['ma']}")) else "") for t in tn) or b["ai"],
                       "nguon": "; ".join(dict.fromkeys(n for t in tn for n in t["nguon"])) or b["du_lieu"], "nhan": ", ".join(sau) or f"Kết thúc luồng: {l['ket_thuc']}",
                       "tinh_trang": "Chờ dữ liệu" if any(t["trang_thai"] != "SAN_SANG" for t in tn) else f"Chờ: {l['cho']}" if l.get("cho") else "Có tác nhân" if tn else "Dùng Skill, lệnh hoặc người"})
    return ra
