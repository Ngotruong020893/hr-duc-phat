"""Tạo tệp Word để trình ký từ đúng bản nháp đã soát, rồi đọc lại tệp Word và so chữ với bản đó."""
from __future__ import annotations

import importlib.util
import re
from collections import Counter
from pathlib import Path

import quy_trinh as qt
import soan_soat as ss
from nen import SKILL_SRC, LoiHCNS, bam_tep


def _chuyen():
    p = SKILL_SRC / "hr-soan-van-ban" / "scripts" / "van_ban.py"
    s = importlib.util.spec_from_file_location("van_ban_word", p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m.chuyen


def _tu(chu: str) -> Counter:
    """Từng chữ, từng số của văn bản; bỏ dấu trình bày và số thứ tự đầu dòng vì Word tự đánh số."""
    chu = re.sub(r"(?m)^\s*(?:#{1,4}|>|[-*]|\d+\.)\s+", "", chu)
    chu = re.sub(r"(?m)^\s*\|?[\s:|-]+\|?\s*$", "", chu)
    chu = re.sub(r"(?m)^\[Dòng \d+\]|<br\s*/?>|[*|_`]", " ", chu)
    return Counter(re.findall(r"\w+(?:[.,/:]\w+)*", chu))


def lech(goc: Path, word: Path) -> tuple[list[str], list[str]]:
    """(chữ có ở bản đã soát mà Word thiếu, chữ Word thừa)."""
    import docx
    from docx.table import Table
    d, ra = docx.Document(str(word)), []
    for x in d.iter_inner_content():
        ra += [o.text for h in x.rows for o in h.cells] if isinstance(x, Table) else [x.text]
    a, b = _tu(goc.read_text(encoding="utf-8-sig")), _tu("\n".join(ra))
    return sorted((a - b).elements()), sorted((b - a).elements())


def tao(so, ma: str) -> tuple[str, dict]:
    w = so.lay(ma)
    l, xong = so.luong(w), lambda m: w["buoc"].get(m, {}).get("tt") in ("XONG", "BO_QUA")
    x = next((x for x in reversed(w["ban"]) if qt.buoc(l, x["buoc"])["loai"] == "NHAP" and w["buoc"].get(x["buoc"], {}).get("ban") == x["so"]), None)
    if not x:
        raise LoiHCNS("Việc này chưa có bản nháp nào đã ghi xong bước soạn.")
    if cong := [b["ma"] for b in l["buoc"] if b["loai"] == "CONG" and x["buoc"] in qt.to_tien(l, b["ma"]) and not xong(b["ma"])]:
        raise LoiHCNS(f"Chưa tạo Word để trình ký: cổng soát {', '.join(cong)} chưa đạt. Soát xong mới tạo, để tệp Word đúng bản đã soát.")
    p = Path(x["tep"]) if Path(x["tep"]).is_absolute() else so.v.goc / x["tep"]
    if p.suffix.lower() == ".docx":
        return f"Bản {x['so']} đã là tệp Word: {p}", {"tep": str(p), "ban": x["so"]}
    if p.suffix.lower() not in (".md", ".txt"):
        raise LoiHCNS(f"Bản {x['so']} là tệp {p.suffix}, không chuyển sang Word bằng lệnh này.")
    if not p.is_file() or bam_tep(p) != x["bam"]:
        raise LoiHCNS(f"Tệp của bản {x['so']} đã mất hoặc đổi sau khi ghi sổ. Ghi lại bước {x['buoc']} rồi soát lại.")
    if x["bam"] not in so.bien_tap:
        raise LoiHCNS("Bản này chưa qua bước biên tập. Chạy hcns bien-tap trước.")
    ra = p.with_name(f"{p.stem}_ban{x['so']}.docx")
    if not ra.exists():
        _chuyen()(p.read_text(encoding="utf-8-sig"), ra)
    thieu, thua = lech(p, ra)
    if thieu or thua:
        ra.unlink()
        raise LoiHCNS("Tệp Word không khớp bản đã soát, đã bỏ tệp vừa tạo. " + (f"Thiếu: {', '.join(thieu[:8])}. " if thieu else "") + (f"Thừa: {', '.join(thua[:8])}." if thua else ""))
    bam = bam_tep(ra)
    if bam not in so.bien_tap:
        so.ghi("BIEN_TAP", "TEP", {"bam": bam, "tep": ra.name, "loai": "Word để trình ký", "da_ra": f"Tạo từ bản {x['so']} đã soát, đọc lại khớp từng chữ", "canh_bao": 0})
    return f"Đã tạo tệp Word từ bản {x['so']} của bước {x['buoc']}: {ra}\nMáy đã đọc lại: khớp từng chữ với bản đã soát. Chưa xem được bản in; nhờ chị mở xem bố cục trước khi trình ký.", {"tep": str(ra), "ban": x["so"], "bam": bam}
