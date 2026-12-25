"""Kiểm lỗi cứng tiếng Việt trước khi giao tài liệu.

Quy tắc chữ đọc trực tiếp từ Skill bien-tap-tieng-viet (không chép lại ở đây). Máy chỉ bắt được lỗi cứng;
phần văn phong do người hoặc AI rà theo Skill rồi mới xác nhận.
"""
from __future__ import annotations

import csv
import re
import unicodedata
from functools import lru_cache
from html.parser import HTMLParser
from pathlib import Path

from nen import XUONG, LoiHCNS, ghi_nguyen_tu, khong_dau

SKILL = XUONG / ".claude" / "skills" / "bien-tap-tieng-viet"
CHU = "a-zA-ZÀ-ỹđĐ"
DUOI = {".md", ".txt", ".html", ".htm", ".docx", ".xlsx", ".csv", ".pdf"}
# Cụm trùng chữ với từ đúng khác, ví dụ “xác nhận chức danh” không phải “nhận chức”
NGOAI_LE = {"nhận chức": r"(?:xác|tiếp|ghi|công|nhìn) nhận chức|nhận chức (?:danh|năng|vụ)", "sử lý": r"lịch sử lý",
            "đọc giả": r"đọc giả (?:định|thiết)", "suất phát": r"suất phát (?:sinh|điện|thải)", "xuất ăn": r"xuất ăn uống"}
LAY = set("nhận luôn ngày người đều dần từ xa hay mãi thường rất nhà ai đâu đời tầng lớp vừa ngành song khăng năm tháng xanh dài đôi sớm".split())


@lru_cache(maxsize=1)
def _bang_sai() -> list[tuple[re.Pattern, str, str]]:
    ra = []
    p = SKILL / "references" / "loi-chinh-ta-thuong-gap.md"
    if not p.exists():
        raise LoiHCNS("Chưa thấy Skill Biên tập tiếng Việt trong .claude/skills. Không xác nhận biên tập được.")
    dung_bang = False
    for d in p.read_text(encoding="utf-8").splitlines():
        o = [x.strip().strip("*").lower() for x in d.strip().strip("|").split("|")] if d.strip().startswith("|") else []
        if not o:
            dung_bang = False
        elif o[:2] == ["đúng", "sai"]:
            dung_bang = True
        elif dung_bang and len(o) >= 2 and not set(o[0]) <= set("-: "):
            for s in re.split(r"[,/]", re.sub(r"\(.*?\)", "", o[1])):
                s = s.strip()
                if len(s) >= 4 and " " in s and s not in o[0]:
                    ra.append((re.compile(rf"(?<![{CHU}]){re.escape(s)}(?![{CHU}])", re.I), s, o[0]))
    return ra


@lru_cache(maxsize=1)
def _cum_tranh() -> list[tuple[re.Pattern, str, str]]:
    ra, dung_bang = [], False
    for d in (SKILL / "references" / "tu-ngu-can-tranh.md").read_text(encoding="utf-8").splitlines():
        o = [x.strip() for x in d.strip().strip("|").split("|")] if d.strip().startswith("|") else []
        if not o:
            dung_bang = False
        elif o[0].lower() == "tránh":
            dung_bang = True
        elif dung_bang and len(o) >= 2 and not set(o[0]) <= set("-: "):
            for s in o[0].split(" / "):
                s = s.strip().strip("“”\"!.*")
                if len(s.split()) >= 2 and "…" not in s:
                    ra.append((re.compile(rf"(?<![{CHU}]){re.escape(s)}(?![{CHU}])", re.I), s, o[1]))
    return ra


class _Chu(HTMLParser):
    KHOI = {"p", "div", "li", "td", "th", "tr", "h1", "h2", "h3", "h4", "br", "section", "button", "option", "label", "summary", "dt", "dd", "title"}

    def __init__(self):
        super().__init__()
        self.ra, self.bo = [""], 0

    def handle_starttag(self, tag, attrs):
        self.bo += tag in ("script", "style", "code", "pre")
        if tag in self.KHOI:
            self.ra.append("")

    def handle_endtag(self, tag):
        self.bo -= tag in ("script", "style", "code", "pre")
        if tag in self.KHOI:
            self.ra.append("")

    def handle_data(self, data):
        if not self.bo:
            self.ra[-1] += data


def doc(p: Path) -> list[tuple[str, str]]:
    """Trả danh sách (vị trí, chữ)."""
    p, duoi = Path(p), Path(p).suffix.lower()
    if not p.is_file():
        raise LoiHCNS(f"Không thấy tệp {p}. Kiểm lại đường dẫn, hoặc tạo tệp trước khi biên tập.")
    if duoi in (".md", ".txt"):
        ra, ma, dau = [], False, False
        for i, d in enumerate(p.read_text(encoding="utf-8-sig").splitlines(), 1):
            if i == 1 and d.strip() == "---":
                dau = True
                continue
            if dau:
                dau = d.strip() != "---"
                continue
            if d.lstrip().startswith("```"):
                ma = not ma
                continue
            if not ma and d.strip():
                ra.append((f"dòng {i}", d))
        return ra
    if duoi in (".html", ".htm"):
        h = _Chu()
        h.feed(p.read_text(encoding="utf-8-sig"))
        return [(f"đoạn {i}", " ".join(x.split())) for i, x in enumerate(h.ra, 1) if x.strip()]
    if duoi == ".docx":
        import docx
        d = docx.Document(str(p))
        ra = [(f"đoạn {i}", x.text) for i, x in enumerate(d.paragraphs, 1) if x.text.strip()]
        for n, t in enumerate(d.tables, 1):
            for i, r in enumerate(t.rows, 1):
                ra += [(f"bảng {n} dòng {i}", c.text) for c in dict.fromkeys(r.cells) if c.text.strip()]
        return ra
    if duoi == ".xlsx":
        import openpyxl
        wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
        ra = [(f"{ws.title}!{o.coordinate}", o.value) for ws in wb for r in ws.iter_rows() for o in r if isinstance(o.value, str) and o.value.strip()]
        ra += [("tên trang tính", ws.title) for ws in wb]
        wb.close()
        return ra
    if duoi == ".csv":
        with open(p, encoding="utf-8-sig", newline="") as f:
            return [(f"dòng {i} cột {j}", o) for i, r in enumerate(csv.reader(f), 1) for j, o in enumerate(r, 1) if o.strip()]
    if duoi == ".pdf":
        from pypdf import PdfReader
        return [(f"trang {i}", " ".join((t.extract_text() or "").split())) for i, t in enumerate(PdfReader(str(p)).pages, 1)]
    raise LoiHCNS(f"Chưa kiểm biên tập được tệp {duoi or 'không có đuôi'}. Dùng Word, Excel, PDF, HTML, Markdown hoặc CSV.")


_BO = re.compile(r"`[^`]*`|https?://\S+|\]\([^)]*\)|(?:[A-Za-z]:)?[\w.\-À-ỹ]*[\\/][\w.\\/\-À-ỹ<>]+|\b[\w\-]+\.(?:md|py|toml|csv|json|jsonl|xlsx|docx|pdf|html|txt|yaml)\b|<[^>]{1,80}>")
_KHONG_DAU = set("khong duoc nguoi viec cua nhan ngay lam trong cho cac nhung theo duyet luong hop dong tuyen dung va la chi voi truoc sau chua nay phai can".split())
_KIEU_A = re.compile(rf"(?:[òóỏõọ][ae]|[ùúủũụ]y)(?![{CHU}])", re.I)                       # hòa, khỏe, thủy
_KIEU_B = re.compile(rf"(?<![qQ])(?:o[àáảãạèéẻẽẹ]|u[ỳýỷỹỵ])(?![{CHU}])", re.I)              # hoà, khoẻ, thuỷ
_LUAT = [
    ("Ký tự lỗi mã hóa", re.compile(r"\ufffd|[\u200b\u200e\u200f\u00ad]|Ã[\u0080-\u00bf]|áº|á»|Ä‘|Æ°"), "gõ lại bằng Unicode"),
    ("Nghi chữ VNI hoặc TCVN3", re.compile(r"a[øùûõïâ]|e[øûï]|o[âøûï]|ñ[aeiouö]|[a-z][µ¸¶¹¨»¾¼½Æ][a-z ]"), "chuyển sang Unicode"),
    ("Thừa khoảng trắng trước dấu câu", re.compile(rf"(?<=[{CHU}0-9)”]) +(?:[,;:!?](?!\S)|\.(?=\s|$))"), "bỏ khoảng trắng"),
    ("Lặp dấu câu", re.compile(r"!{2,}|\?{2,}|(?<!\.)\.{4,}|,{2,}"), "giữ một dấu"),
    ("Thiếu khoảng trắng sau dấu câu", re.compile(r"[a-zà-ỹđ][,;][a-zà-ỹđ]|[a-zà-ỹđ]{2}\.[A-ZÀ-ỸĐ][a-zà-ỹđ]"), "thêm khoảng trắng"),
    ("Số viết kiểu Anh – Mỹ", re.compile(r"(?<![\d.,])\d{1,3}(?:,\d{3}){2,}(?![\d,])|(?<![\d.,])\d{1,3},000(?![\d,])|(?<![\d.,])\d+\.\d{1,2} ?%"
                                         r"|(?<![\d.,/vV])\d+\.\d{1,2} (?:triệu|tỷ|đồng|giờ|kg)"), "viết 1.000.000 và 3,5%"),
    ("Chữ giữ chỗ còn sót", re.compile(r"\bTODO\b|\bFIXME\b|(?i:lorem ipsum)|\{\{.*?\}\}"), "điền hoặc bỏ"),
]


def kiem_chu(doan: list[tuple[str, str]], bang: bool = False) -> dict:
    loi, canh = [], []
    kieu_a, kieu_b = None, None

    def them(ds, vt, loai, trich, cach):
        ds.append({"vi_tri": vt, "loai": loai, "trich": trich.strip()[:70], "cach": cach})
    for vt, s in doan:
        if unicodedata.normalize("NFC", s) != s:
            them(loi, vt, "Unicode chưa chuẩn NFC", s, "chuẩn hóa NFC")
        s = _BO.sub(lambda m: "]" if m.group().startswith("](") else "¤", unicodedata.normalize("NFC", s))
        for ten, mau, cach in _LUAT:
            for m in mau.finditer(s):
                them(loi, vt, ten, s[max(0, m.start() - 20):m.end() + 20], cach)
        if not s.lstrip().startswith("|") and re.search(rf"[{CHU}0-9,.;:] {{2,}}[{CHU}0-9]", s.strip()):
            them(loi, vt, "Hai khoảng trắng liền nhau", s, "giữ một khoảng trắng")
        for mau, sai, dung in _bang_sai():
            for m in mau.finditer(s):
                quanh = s[max(0, m.start() - 8):m.end() + 8]
                if not (sai in NGOAI_LE and re.search(NGOAI_LE[sai], quanh, re.I)):
                    them(loi, vt, f"Sai chính tả “{m.group()}”", quanh, f"viết “{dung}”")
        tu = re.findall(r"[a-zA-ZÀ-ỹđĐ]+", s)
        if len(tu) >= 5 and khong_dau(s) == s.lower() and sum(t.lower() in _KHONG_DAU for t in tu) >= 3:
            them(loi, vt, "Chữ không dấu", s, "gõ đủ dấu")
        kieu_a = kieu_a or ((vt, m.group()) if (m := _KIEU_A.search(s)) else None)
        kieu_b = kieu_b or ((vt, m.group()) if (m := _KIEU_B.search(s)) else None)
        for m in re.finditer(r"(?<![\w/_-])20\d\d-\d\d-\d\d(?![\w/_-])", s):
            them(canh, vt, "Ngày kiểu máy", m.group(), "viết dd/mm/yyyy")
        for mau, cum, cach in _cum_tranh():
            if m := mau.search(s):
                them(canh, vt, f"Cụm nên tránh “{m.group()}”", s[max(0, m.start() - 15):m.end() + 15], cach)
        for m in re.finditer(rf"(?<![{CHU}])([{CHU}]{{2,}}) \1(?![{CHU}])", s, re.I):
            if m.group(1).lower() not in LAY:
                them(canh, vt, f"Lặp từ “{m.group()}”", s[max(0, m.start() - 15):m.end() + 15], "bỏ một từ nếu thừa")
        if not s.lstrip().startswith("|"):
            for c in re.split(r"(?<=[.!?;:])\s+", s):
                if (n := len(c.split())) > 45:
                    them(canh, vt, f"Câu dài {n} từ", c, "tách câu")
    if kieu_a and kieu_b:
        them(loi, kieu_b[0], "Trộn hai kiểu đặt dấu", f"{kieu_a[1]} ({kieu_a[0]}) và {kieu_b[1]} ({kieu_b[0]})", "chọn một kiểu, khuyến nghị “hòa, khỏe, thủy”")
    elif kieu_b:
        them(canh, kieu_b[0], "Kiểu đặt dấu cũ", kieu_b[1], "khuyến nghị “hòa, khỏe, thủy”")
    return {"loi": loi, "canh_bao": canh}


def kiem_tep(p: Path) -> dict:
    p = Path(p)
    d = doc(p)
    if not d:
        raise LoiHCNS(f"“{p.name}” không có chữ đọc được. Chưa xác nhận biên tập.")
    return {"tep": p.name, "doan": len(d), **kiem_chu(d)}


def sua_an_toan(p: Path) -> int:
    """Chỉ sửa lỗi hình thức chắc chắn (NFC, khoảng trắng, dấu câu lặp) ở tệp .md, .txt. Không đổi chữ, không đổi số."""
    p = Path(p)
    if p.suffix.lower() not in (".md", ".txt"):
        raise LoiHCNS("Tự sửa chỉ dùng cho tệp .md và .txt. Tệp Word, Excel sửa ở bản nháp rồi xuất lại.")
    if not p.is_file():
        raise LoiHCNS(f"Không thấy tệp {p}. Kiểm lại đường dẫn, hoặc tạo tệp trước khi biên tập.")
    goc = p.read_text(encoding="utf-8-sig")
    ra, ma = [], False
    for d in goc.split("\n"):
        if d.lstrip().startswith("```"):
            ma = not ma
        elif not ma and "`" not in d and "http" not in d:
            d = unicodedata.normalize("NFC", d)
            d = re.sub(rf"(?<=[{CHU}0-9)”]) +([,;:!?](?!\S)|\.(?=\s|$))", r"\1", d)
            d = re.sub(r"([!?])\1+", r"\1", d)
            d = re.sub(r"(?<!\.)\.{4,}", "…", d)
            if not d.lstrip().startswith("|"):
                d = re.sub(rf"(?<=[{CHU}0-9,.;:]) {{2,}}(?=[{CHU}0-9])", " ", d)
        ra.append(d)
    moi = "\n".join(ra)
    n = sum(a != b for a, b in zip(goc.split("\n"), ra))
    if n:
        ghi_nguyen_tu(p, moi)
    return n
