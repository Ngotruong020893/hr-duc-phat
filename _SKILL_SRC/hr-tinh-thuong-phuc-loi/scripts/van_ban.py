"""Chuyển bản nháp Markdown đơn giản thành Word (.docx) theo kiểu mẫu văn bản của Đức Phát: khổ A4, Times New Roman, tiêu đề xanh đậm, dòng đầu bảng nền xanh chữ trắng.

Đọc được: tiêu đề # đến ####, đoạn văn, **đậm**, gạch đầu dòng, dòng đánh số "1. ", ghi chú "> ", bảng |…| (xuống dòng trong ô: <br>).
Tự nhận: khối "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM" (xếp hai cột, tên công ty và số bên trái) và bảng chỗ ký "ký, ghi rõ họ tên" (không kẻ viền, chừa chỗ ký).
Dùng: python van_ban.py <nhap.md> <ra.docx>
Không sửa mẫu gốc, không chèn logo. Trên claude.ai có thể dùng skill docx thay cho script này.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH as CANH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

PHONG, XANH, XAM, VIEN = "Times New Roman", "272E69", "555555", "999999"
RONG = 18.0  # cm phần chữ: A4 trừ lề trái 2,0 và lề phải 1,0
QUOC_HIEU = re.compile(r"^\W*CỘNG H\S{1,3} XÃ HỘI CHỦ NGHĨA VIỆT NAM", re.I)
CHO_KY = re.compile(r"\bk[ýí]\b[^|]{0,12}(ghi rõ|đóng dấu)", re.I)


def _phong(rpr, co=None, mau=None, dam=None):
    f = rpr.find(qn("w:rFonts"))
    if f is None:
        f = OxmlElement("w:rFonts")
        rpr.insert(0, f)
    for k in list(f.attrib):
        del f.attrib[k]
    for k in ("ascii", "hAnsi", "eastAsia", "cs"):
        f.set(qn("w:" + k), PHONG)


def _kieu(d) -> None:
    s = d.sections[0]
    s.page_width, s.page_height = Cm(21.0), Cm(29.7)
    s.top_margin, s.right_margin, s.bottom_margin, s.left_margin = Cm(2.0), Cm(1.0), Cm(2.0), Cm(2.0)
    n = d.styles["Normal"]
    n.font.size = Pt(12)
    _phong(n.element.get_or_add_rPr())
    lang = OxmlElement("w:lang")
    lang.set(qn("w:val"), "vi-VN")
    n.element.get_or_add_rPr().append(lang)
    n.paragraph_format.line_spacing = 1.25
    n.paragraph_format.space_after = Pt(6)
    for cap, co in ((1, 16), (2, 13), (3, 12), (4, 12)):
        h = d.styles[f"Heading {cap}"]
        _phong(h.element.get_or_add_rPr())
        h.font.size, h.font.bold, h.font.italic, h.font.color.rgb = Pt(co), True, False, RGBColor.from_string(XANH)
        h.paragraph_format.space_before, h.paragraph_format.space_after, h.paragraph_format.keep_with_next = Pt(6), Pt(3), True


def _chu(p, s: str, co=None, mau=None, dam=False, nghieng=False) -> None:
    """Ghi chữ vào đoạn: **đậm**, <br> xuống dòng."""
    for j, phan in enumerate(re.split(r"\*\*", s)):
        for k, dong in enumerate(re.split(r"\s*<br\s*/?>\s*", phan)):
            r = p.add_run()
            if k:
                r.add_break()
            r.add_text(dong)
            r.bold = True if dam or j % 2 else None
            r.italic = True if nghieng else None
            if co:
                r.font.size = Pt(co)
            if mau:
                r.font.color.rgb = RGBColor.from_string(mau)


def _the(cha, ten: str, **thuoc):
    e = OxmlElement("w:" + ten)
    for k, v in thuoc.items():
        e.set(qn("w:" + k), str(v))
    cha.append(e)
    return e


def _be_rong(bang: list[list[str]], n: int, co: float) -> list[float]:
    """Rộng cột theo nội dung: đủ cho chữ dài nhất, phần còn lại chia theo độ dài ô."""
    don = 0.0175 * co + 0.005  # cm mỗi ký tự
    nho, can = [], []
    for c in range(n):
        o = [re.sub(r"\*\*|<br\s*/?>", " ", r[c]) if c < len(r) else "" for r in bang]
        dai = [len(w) * (1.45 if w.isupper() else 1.15 if i == 0 else 1.0) for i, x in enumerate(o) for w in x.split()]  # chữ hoa và dòng tiêu đề đậm rộng hơn
        nho.append(min(max(dai or [1]) * don * 1.12 + 0.45, 5.0))
        can.append(min(max([len(x) for x in o] or [1]), 90))
    du = RONG - sum(nho)
    if du <= 0:
        return [x * RONG / sum(nho) for x in nho]
    muon = [max(k * don * 1.05 + 0.45 - m, 0) for k, m in zip(can, nho)]  # rộng thêm để ô dài nhất vừa một dòng
    if sum(muon) <= du:
        them = (du - sum(muon)) / n
        return [m + w + them for m, w in zip(nho, muon)]
    return [m + du * w / sum(muon) for m, w in zip(nho, muon)]


def _bang(d, bang: list[list[str]], co_dau: bool, kieu: str, rong=None) -> None:
    n = max(len(r) for r in bang)
    co = 11 if n <= 5 or kieu != "ke" else 10 if n <= 7 else 9
    t = d.add_table(rows=len(bang), cols=n)
    t.autofit = False
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    if kieu == "ke":
        b = _the(t._tbl.tblPr, "tblBorders")
        for canh in ("top", "left", "bottom", "right", "insideH", "insideV"):
            _the(b, canh, val="single", sz=4, space=0, color=VIEN)
    rong = rong or (_be_rong(bang, n, co) if kieu == "ke" else [RONG / n] * n)
    ngan = [all(len(r[c]) <= 4 for r in bang if c < len(r)) for c in range(n)]
    for c, w in enumerate(rong):
        t.columns[c].width = Cm(w)
    for r, hang in enumerate(bang):
        dau = co_dau and r == 0
        trpr = t.rows[r]._tr.get_or_add_trPr()
        _the(trpr, "cantSplit")
        if dau:
            _the(trpr, "tblHeader")
        for c in range(n):
            o = t.cell(r, c)
            o.width = Cm(rong[c])
            p = o.paragraphs[0]
            p.paragraph_format.space_after, p.paragraph_format.line_spacing = Pt(1), 1.1
            s = hang[c] if c < len(hang) else ""
            if kieu == "ke":
                if dau:
                    _the(o._tc.get_or_add_tcPr(), "shd", val="clear", color="auto", fill=XANH)
                    p.alignment = CANH.CENTER
                    _chu(p, s.replace("**", ""), co, "FFFFFF", dam=True)
                else:
                    p.alignment = CANH.CENTER if ngan[c] else CANH.LEFT
                    _chu(p, s, co)
            else:
                p.alignment = CANH.CENTER
                m = re.match(r"^(.+?)\s*(\([^()]*\))\s*$", s) if kieu == "ky" and CHO_KY.search(s) else None
                if m:  # "NGƯỜI LAO ĐỘNG (ký, ghi rõ họ tên)": chức danh đậm, lời nhắc ký xuống dòng, chữ nghiêng
                    _chu(p, m.group(1).replace("**", ""), 12, dam=True)
                    p.add_run().add_break()
                    _chu(p, m.group(2), 11, nghieng=True)
                else:
                    _chu(p, s, 12 if kieu == "ky" else co, dam=dau)
                if kieu == "ky" and CHO_KY.search(s):
                    p.paragraph_format.space_after = Pt(60)  # chừa chỗ ký
    if kieu != "quoc_hieu":
        k = d.add_paragraph()
        k.paragraph_format.space_after, k.paragraph_format.line_spacing = Pt(0), 0.6


def _quoc_hieu(d, dong: list[str]) -> None:
    trai = [x for x in dong if re.match(r"\**\s*(CÔNG TY|ĐƠN VỊ|Số\s*[:.])", x, re.I)]
    phai = [x for x in dong if x not in trai]
    cot = []
    for ds in (trai, phai):
        cot.append("<br>".join(x.replace("**", "") if re.search(r"ngày", x, re.I) or re.match(r"\**\s*Số", x, re.I) else "**" + x.replace("**", "") + "**" for x in ds))
    _bang(d, [cot], False, "quoc_hieu", [8.6, 9.4])


def _chan_trang(d) -> None:
    p = d.sections[0].footer.paragraphs[0]
    p.alignment = CANH.RIGHT
    for loai, gt in (("t", "Trang "), ("f", "PAGE"), ("t", "/"), ("f", "NUMPAGES")):
        r = p.add_run(gt if loai == "t" else "")
        r.font.size, r.font.color.rgb = Pt(9), RGBColor.from_string(XAM)
        if loai == "f":
            for k in ("begin", None, "end"):
                if k:
                    _the(r._r, "fldChar", fldCharType=k)
                else:
                    _the(r._r, "instrText").text = gt


def chuyen(md: str, ra: Path) -> None:
    d = Document()
    _kieu(d)
    dong = md.splitlines()
    i, tieu_de, ngay_sau_tieu_de = 0, "", False
    while i < len(dong):
        l = dong[i].rstrip()
        s = l.strip()
        if s.startswith("|"):
            bang, co_dau = [], False
            while i < len(dong) and dong[i].strip().startswith("|"):
                o = [x.strip() for x in dong[i].strip().strip("|").split("|")]
                if all(re.fullmatch(r":?-{2,}:?", x) for x in o if x) and any(o):
                    co_dau = co_dau or len(bang) == 1
                else:
                    bang.append(o)
                i += 1
            if bang and co_dau and not any(bang[0]):  # dòng đầu để trống: bảng không có tiêu đề cột
                bang, co_dau = bang[1:], False
            if bang:
                o = [x for r in bang for x in r]
                quoc_hieu, ky = any(QUOC_HIEU.search(x) for x in o), any(CHO_KY.search(x) for x in o)
                _bang(d, bang, co_dau, "quoc_hieu" if quoc_hieu and len(bang) <= 3 else "ky" if ky and len(bang) <= 5 else "ke")
            ngay_sau_tieu_de = False
            continue
        m = re.match(r"^(#{1,6})\s+(.*)", s)
        if m:
            cap = min(len(m.group(1)), 4)
            h = d.add_heading(level=cap)
            _chu(h, m.group(2).replace("**", ""))
            if cap == 1 and not tieu_de:
                h.alignment, tieu_de, ngay_sau_tieu_de = CANH.CENTER, m.group(2).replace("**", ""), True
        elif not s or re.fullmatch(r"([-*_]\s*){3,}", s):
            pass
        elif QUOC_HIEU.search(s) and len(s) < 60:
            khoi = [s]
            while i + 1 < len(dong) and len(khoi) < 6:  # các dòng liền sau thuộc cùng khối: tiêu ngữ, số, địa danh và ngày
                t = dong[i + 1].strip()
                if t and not re.match(r"\**\s*(Độc lập|Số\s*[:.]|CÔNG TY|[^|#]{0,40}ngày\b.{0,40}(tháng|/))", t, re.I):
                    break
                khoi += [t] if t else []
                i += 1
            _quoc_hieu(d, khoi)
        elif re.match(r"\**\s*(CÔNG TY|ĐƠN VỊ)", s) and any(QUOC_HIEU.search(x) for x in dong[i + 1:i + 5]) and len(s) < 120:
            # tên công ty đứng trước quốc hiệu: dồn vào cùng khối
            j = next(k for k in range(i + 1, i + 5) if QUOC_HIEU.search(dong[k]))
            giua = [x.strip() for x in dong[i + 1:j] if x.strip()]
            dong[j + 1:j + 1] = [s, *giua]
            i = j
            continue
        else:
            thut = Cm(0.6) if re.match(r"^\s{2,}\S", l) else None
            b = re.match(r"^[-*+]\s+(.*)", s)
            so = re.match(r"^((?:\d{1,2}|[a-zđ])[.)])\s+(.*)", s)
            if b:
                p = d.add_paragraph(style="List Bullet")
                p.paragraph_format.space_after = Pt(3)
                if thut:
                    p.paragraph_format.left_indent = Cm(1.4)
                _chu(p, b.group(1))
            elif s.startswith(">"):
                p = d.add_paragraph()
                _chu(p, s.lstrip("> "), mau=XAM, nghieng=True)
            elif so:
                p = d.add_paragraph()
                p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = Cm(0.8) + (thut or 0), Cm(-0.8)
                p.paragraph_format.space_after = Pt(3)
                p.paragraph_format.tab_stops.add_tab_stop(Cm(0.8) + (thut or 0))
                _chu(p, f"**{so.group(1)}**\t{so.group(2)}")
            else:
                p = d.add_paragraph()
                if ngay_sau_tieu_de and len(s) < 220 and re.search(r"công ty|·", s, re.I):
                    p.alignment = CANH.CENTER
                    _chu(p, s, 11, "3A3B3A")
                else:
                    p.alignment = CANH.JUSTIFY if len(s) > 95 else CANH.LEFT
                    _chu(p, s)
            ngay_sau_tieu_de = False
        i += 1
    _chan_trang(d)
    d.core_properties.author, d.core_properties.title, d.core_properties.comments = "", tieu_de[:200], ""
    d.save(str(ra))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    chuyen(Path(sys.argv[1]).read_text(encoding="utf-8"), Path(sys.argv[2]))
    print("Đã ghi", sys.argv[2])
