"""Máy đối chiếu bản nháp với nguồn: số, ngày, số văn bản, điều luật, mã người; tính lại phép tính; soi lỗi hình thức trước khi ký.

Hai lớp số. Lớp CỨNG (tiền, số từ 1.000, số trong câu nói về lương, bảo hiểm, thuế, luật): phải có trong nguồn hoặc là kết quả phép tính đã kiểm.
Lớp MỀM (ngày, giờ, buổi, điểm, phần trăm…): thêm hai đường nữa là có trong Skill, hoặc được khai rõ là số đề xuất để người quyết thấy.
Số nhỏ không kèm đơn vị (số thứ tự, số điều khoản) không xét.
"""
from __future__ import annotations

import ast
import re
import unicodedata
from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation

from hop_dong import LoiHopDong
from nen import chuan

NGAY_SO = re.compile(r"(?<!\d)(\d{1,2})\s?[/.-]\s?(\d{1,2})\s?[/.-]\s?(20\d\d|19\d\d)(?!\d)")
NGAY_ISO = re.compile(r"(?<!\d)(20\d\d|19\d\d)-(\d{1,2})-(\d{1,2})(?!\d)")
NGAY_CHU = re.compile(r"(?i)ngày\s+(\d{1,2})\s+tháng\s+(\d{1,2})(?:\s+năm\s+(20\d\d|19\d\d))?")
NGAY_NGAN = re.compile(r"(?i)(?:(?<=ngày )|(?<=ngày, )|(?<=trước )|(?<=đến )|(?<=từ )|(?<=sáng )|(?<=chiều ))(\d{1,2})/(\d{1,2})(?![/\d%])")
THANG = re.compile(r"(?i)(?:tháng\s+(\d{1,2})\s+năm\s+(20\d\d|19\d\d))|(?<![\d/])(0?[1-9]|1[0-2])/(20\d\d|19\d\d)(?!\d)|(?<!\d)(20\d\d)-(0[1-9]|1[0-2])(?![\d-])")
NAM = re.compile(r"(?<![\d./,])(20\d\d|19\d\d)(?![\d./,]*\d)")
GIO = re.compile(r"(?i)(?<!\d)([01]?\d|2[0-4])(?:\s?h\s?([0-5]\d)?|:([0-5]\d)|\s?giờ\s([0-5]\d))(?![\d\w])")
VAN_BAN = re.compile(r"(?<![\w/])\d{1,4}(?:/\d{4})?/[A-ZĐ][\wĐđ]*(?:-[\wĐđ]+)*")
MA = re.compile(r"(?<![\w-])([A-ZĐ]{2,8}(?:-[A-ZĐ]{2,8})*)-?(\d{2,6})(?![\w])")
SO = re.compile(r"\d+(?:[.,]\d+)*")
DON_VI_TIEN = r"đồng|đ(?![\wÀ-ỹ])|₫|VNĐ|VND|triệu|tỷ|tỉ|nghìn|ngàn|tr(?![\wÀ-ỹ])|k(?![\wÀ-ỹ])"
DON_VI_KHAC = r"%|phần trăm|ngày|tháng|năm|tuần|giờ|phút|tiếng|buổi|người|nhân sự|lao động|điểm|lần|vòng|câu|suất|bộ|chiếc|cái|km|m2|m²|kg|sao|bậc|ca|công"
SAU = re.compile(rf"(?i)\s{{0,2}}(?:({DON_VI_TIEN})|({DON_VI_KHAC}))(?![\wÀ-ỹ])|\s{{0,2}}(%)")
THU_TU = re.compile(r"(?i)(?:điều|khoản|điểm|mục|chương|phần|bước|phụ lục|mẫu|câu|trang|vòng|lần|lần thứ|bậc|hạng|tuần|buổi|nhóm|cấp|loại|tầng|quý|bản|phiên bản|thứ|số|kỳ|đợt|ca|kho|cột|dòng|ô|bảng|hình|việc|ý|mức|tiêu chí|nhiệm vụ|năng lực|giai đoạn|v)\s*$")
CAU_CUNG = re.compile(r"(?i)lương|bảo hiểm|bhxh|bhyt|bhtn|thuế|trợ cấp|phụ cấp|tiền thưởng|phạt|lãi suất|bồi thường|theo (?:bộ )?luật|nghị định|thông tư|pháp luật|luật định|thử việc")
DIEU_LUAT = re.compile(r"(?i)\bđiều\s+(\d{1,3})\b(?=[^.;\n]{0,50}(?:bộ luật|blld|bllđ|luật|nghị định|thông tư))|(?:bộ luật|blld|bllđ|luật|nghị định|thông tư)[^.;\n]{0,50}\bđiều\s+(\d{1,3})\b")
HE_SO = {"triệu": 10**6, "tr": 10**6, "tỷ": 10**9, "tỉ": 10**9, "nghìn": 10**3, "ngàn": 10**3, "k": 10**3}
_CHU = r"(?:không|một|mốt|hai|ba|bốn|tư|năm|lăm|nhăm|sáu|bảy|bẩy|tám|chín|mười|mươi|trăm|nghìn|ngàn|triệu|tỷ|tỉ|linh|lẻ)"
SO_CHU = re.compile(rf"(?i)(?<![\wÀ-ỹ])(?<!\d )({_CHU}(?:\s+{_CHU})+)(?![\wÀ-ỹ])")
O_TRONG = re.compile(r"\[(?:CẦN ĐIỀN|CẦN BỔ SUNG|CHỜ)[^\]\n]{0,300}\]")


def _loi(ma: str, cau: str):
    raise LoiHopDong(ma, cau)


def sach(s: str) -> str:
    return unicodedata.normalize("NFC", s or "").replace("\u00a0", " ").replace("\u202f", " ").replace("\u2013", "-").replace("\u2014", "-")


def gia_tri(tok: str) -> set[Decimal]:
    """Mọi cách đọc hợp lý của một số viết kiểu Việt Nam hoặc kiểu máy."""
    ra = set()
    if re.fullmatch(r"\d{1,3}(?:\.\d{3})+(?:,\d+)?", tok):
        ra.add(Decimal(tok.replace(".", "").replace(",", ".")))
    if re.fullmatch(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?", tok):
        ra.add(Decimal(tok.replace(",", "")))
    if re.fullmatch(r"\d+,\d+", tok):
        ra.add(Decimal(tok.replace(",", ".")))
    if re.fullmatch(r"\d+(?:\.\d+)?", tok):
        ra.add(Decimal(tok))
    return {x.normalize() for x in ra}


@dataclass
class Kho:
    """Những gì một nhóm nguồn có nói tới."""
    ngay: set = field(default_factory=set)
    thang: set = field(default_factory=set)
    nam: set = field(default_factory=set)
    gio: set = field(default_factory=set)
    so: set = field(default_factory=set)
    chu: str = ""
    van_ban: set = field(default_factory=set)
    ma: set = field(default_factory=set)

    def them_ngay(self, y, m, d) -> None:
        self.ngay.add((y, m, d))
        self.thang.add((y, m))
        if y:
            self.nam.add(y)


def _tach_ngay(s: str) -> tuple[list[tuple], str]:
    """Rút mọi ngày, tháng, năm; trả danh sách (kiểu, giá trị, chữ gốc) và phần chữ còn lại."""
    ds = []

    def xoa(loai, lay):
        def f(m):
            v = lay(m)
            if v is None:
                return m[0]
            ds.append((loai, v, m[0]))
            return " " * 3
        return f

    def dung(y, m, d):
        return (y, m, d) if 1 <= m <= 12 and 1 <= d <= 31 else None
    s = NGAY_CHU.sub(xoa("ngay", lambda m: dung(int(m[3]) if m[3] else None, int(m[2]), int(m[1]))), s)
    s = NGAY_ISO.sub(xoa("ngay", lambda m: dung(int(m[1]), int(m[2]), int(m[3]))), s)
    s = NGAY_SO.sub(xoa("ngay", lambda m: dung(int(m[3]), int(m[2]), int(m[1]))), s)
    s = THANG.sub(xoa("thang", lambda m: (int(m[2] or m[4] or m[5]), int(m[1] or m[3] or m[6]))), s)
    s = NGAY_NGAN.sub(xoa("ngay", lambda m: dung(None, int(m[2]), int(m[1]))), s)
    return ds, s


def kho(*chuoi: str) -> Kho:
    s, k = sach("\n".join(chuoi)), Kho()
    k.chu = chuan(s)
    k.van_ban = {x.upper() for x in VAN_BAN.findall(s)}
    k.ma = {(a, b) for a, b in MA.findall(s)}
    ds, con = _tach_ngay(VAN_BAN.sub(" ", s))
    for loai, v, _ in ds:
        if loai == "ngay":
            k.them_ngay(*v)
        else:
            k.thang.add(v)
            k.nam.add(v[0])
    k.nam |= {int(x) for x in NAM.findall(con)}
    k.gio = {(int(a), int(b or c or d or 0)) for a, b, c, d in GIO.findall(con)}
    for m in SO.finditer(con):
        gt = gia_tri(m[0])
        if not gt or not re.fullmatch(r"\d+(?:[.,]\d+)?|\d{1,3}(?:[.,]\d{3})+(?:[.,]\d+)?", m[0]):
            gt |= {v for x in m[0].split(",") for v in gia_tri(x)}  # ô bảng dính liền nhau
        dv = SAU.match(con, m.end())
        k.so |= gt
        if dv and (hs := HE_SO.get((dv[1] or "").lower())):
            k.so |= {(x * hs).normalize() for x in gt}
        if dv and (dv[3] or (dv[2] or "").lower() in ("%", "phần trăm")):
            k.so |= {(x / 100).normalize() for x in gt}
    k.so |= {(x * 100).normalize() for x in k.so if 0 < x < 1} | {Decimal(v).normalize() for _, v in so_bang_chu(con)}
    return k


def so_bang_chu(s: str) -> list[tuple[str, int]]:
    """Các số từ một nghìn trở lên viết bằng chữ: “tám triệu sáu trăm nghìn” → 8600000."""
    return [(m[1], v) for m in SO_CHU.finditer(s) if (v := doc_chu(m[1])) and v >= 1000]


_COT = [(re.compile(r"(?i)%|tỷ lệ|tỉ lệ|trọng số"), "%"), (re.compile(r"(?i)số ngày|\(ngày\)"), "ngày"), (re.compile(r"(?i)số giờ|\(giờ\)|thời lượng"), "giờ"), (re.compile(r"(?i)\(phút\)"), "phút"),
        (re.compile(r"(?i)số người|quân số"), "người"), (re.compile(r"(?i)^điểm|\(điểm\)|số điểm"), "điểm"), (re.compile(r"(?i)số tiền|\(đồng\)|đơn giá|chi phí|ngân sách|thành tiền|mức lương|dự toán"), "đồng")]


def _bang_kem_don_vi(s: str) -> str:
    """Ô bảng chỉ có số thì gắn đơn vị ở tiêu đề cột, để số trong bảng cũng được đối chiếu."""
    ra, dv = [], []
    ds = s.split("\n")
    for i, x in enumerate(ds):
        if not x.strip().startswith("|"):
            dv = []
        elif i + 1 < len(ds) and re.fullmatch(r"\s*\|?[\s:|-]+\|?\s*", ds[i + 1]) and "-" in ds[i + 1]:
            dv = [next((d for r, d in _COT if r.search(c)), "") for c in x.strip().strip("|").split("|")]
        elif dv:
            o = x.strip().strip("|").split("|")
            o = [f" {c.strip()} {dv[j]} " if j < len(dv) and dv[j] and re.fullmatch(r"\d+(?:[.,]\d+)*", c.strip()) else c for j, c in enumerate(o)]
            x = "|" + "|".join(o) + "|"
        ra.append(x)
    return "\n".join(ra)


def _cau_chua(s: str, i: int) -> str:
    a = max(s.rfind(c, 0, i) for c in "\n;") + 1
    b = min([x for x in (s.find(c, i) for c in "\n;") if x >= 0] or [len(s)])
    return s[a:b]


_CO_QUAN = re.compile(r"-(?:CP|TTG|QH\d*|UBND|HĐND|VPCP|TLĐ|BHXH|B[A-ZĐ]{1,8})$")


def _so_moi_cua_cong_ty(x: str, nguon: Kho, tinh_: Kho, de_xuat: Kho, nam_nay: int) -> bool:
    """Số văn bản đi kế tiếp do Agent đề xuất: đã khai ở de_xuat, số thứ tự có phép tính, cùng năm, cùng đuôi với văn bản công ty trong nguồn.
    Đánh riêng từng loại (DL08 › CS-SO-VB): phải bằng số lớn nhất của đúng loại đó trong năm cộng 1, loại chưa có số thì là 01. Số văn bản luật không bao giờ đi đường này."""
    x, mau = x.upper(), re.compile(r"0*(\d{1,4})(/\d{4}/.+-([^-/]+))")
    m = mau.fullmatch(x)
    if not (m and x in de_xuat.van_ban and not _CO_QUAN.search(x) and Decimal(m[1]).normalize() in tinh_.so and f"/{nam_nay}/" in x
            and any(v != x and v.endswith("-" + m[3]) for v in nguon.van_ban)):
        return False
    da_co = [int(k[1]) for k in map(mau.fullmatch, nguon.van_ban) if k and k[2] == m[2]]
    return int(m[1]) == max(da_co, default=0) + 1


def doi_chieu(nhap: str, nguon: Kho, skill: Kho, tinh_: Kho, de_xuat: Kho, nam_nay: int) -> list[str]:
    """Trả các chỗ trong bản nháp không truy được về nguồn. Rỗng là đạt."""
    s, loi = O_TRONG.sub(" ", _bang_kem_don_vi(sach(nhap))), []
    for x in dict.fromkeys(VAN_BAN.findall(s)):
        if x.upper() not in nguon.van_ban and chuan(x) not in nguon.chu and not _so_moi_cua_cong_ty(x, nguon, tinh_, de_xuat, nam_nay):
            loi.append(f"số văn bản “{x}” không có trong nguồn")
    for m in DIEU_LUAT.finditer(s):
        so = m[1] or m[2]
        if not re.search(rf"\b(?:dieu {so}|dk [a-z]+ {so})\b", nguon.chu):
            loi.append(f"“{m[0][:60].strip()}”: Điều {so} không có trong căn cứ đã giao")
    dau_ma = {a for a, _ in nguon.ma}
    for m in MA.finditer(s):
        if m[1] in dau_ma and (m[1], m[2]) not in nguon.ma and (m[1], m[2]) not in skill.ma and re.search(r"(?i)NV|TEST|^UV|^MA|^DP|^ĐP", m[1]):
            loi.append(f"mã “{m[0]}” không có trong nguồn")
    ds, con = _tach_ngay(MA.sub(" ", VAN_BAN.sub(" ", s)))
    for loai, v, goc in ds:
        if loai == "ngay":
            co = any((v[0] is None or n[0] is None or n[0] == v[0]) and n[1:] == v[1:] for k in (nguon, tinh_, de_xuat) for n in k.ngay)
        else:
            co = any(v in k.thang for k in (nguon, tinh_, de_xuat))
        if not co:
            loi.append(f"ngày, tháng “{goc.strip()}” không có trong nguồn, phép tính hay mục đề xuất")
    for y in dict.fromkeys(NAM.findall(con)):
        if int(y) not in nguon.nam | tinh_.nam | de_xuat.nam | {nam_nay}:
            loi.append(f"năm {y} không có trong nguồn")
    con = NAM.sub("   ", con)
    for m in GIO.finditer(con):
        g = (int(m[1]), int(m[2] or m[3] or m[4] or 0))
        if not any(g in k.gio for k in (nguon, skill, de_xuat)):
            loi.append(f"giờ “{m[0].strip()}” không có trong nguồn hay mục đề xuất")
    con = GIO.sub("   ", con)
    for goc, v in so_bang_chu(con):
        if Decimal(v).normalize() not in nguon.so | tinh_.so:
            loi.append(f"số viết bằng chữ “{goc[:80]}” không có trong nguồn")
    for m in SO.finditer(con):
        truoc = con[max(0, m.start() - 14):m.start()]
        if re.search(r"[\wÀ-ỹ]$", truoc) or re.search(r"(?:^|\n)[\s#>*|-]*$", truoc) and re.match(r"[.)]\s", con[m.end():m.end() + 2]):
            continue  # số nằm trong một chữ, hoặc số thứ tự đầu dòng
        gt, dv = gia_tri(m[0]), SAU.match(con, m.end())
        if not gt:
            continue
        lon = max(gt) >= 1000
        if not dv and not lon:
            continue
        cau = _cau_chua(con, m.start())
        tien = bool(dv and dv[1]) or lon
        hs = HE_SO.get((dv[1] or "").lower(), 1) if dv else 1
        pt = bool(dv and (dv[3] or (dv[2] or "").lower() in ("%", "phần trăm")))
        can = {(x * hs).normalize() for x in gt} | ({(x / 100).normalize() for x in gt} if pt else set()) | (gt if hs == 1 else set())
        if THU_TU.search(truoc) and not tien and not pt:
            continue  # tuần 1, buổi 2, bậc 3: số thứ tự
        cung = tien or bool(CAU_CUNG.search(cau))
        duoc = nguon.so | tinh_.so
        if not tien and not (cung and pt):
            duoc = duoc | skill.so
        if not cung:
            duoc = duoc | de_xuat.so
        if not can & duoc:
            loi.append(f"số “{(m[0] + (dv[0] if dv else '')).strip()}” trong câu “{' '.join(cau.split())[:90]}” không có trong nguồn" + ("" if cung else ", Skill hay mục đề xuất"))
    return list(dict.fromkeys(loi))


# ---------- phép tính ----------
_HAM = {"tong", "min", "max", "lam_tron", "ngay", "so_ngay", "them_thang"}
HANG = {Decimal(x) for x in (0, 1, 2, 12, 100, 1000)}


def tinh(bieu_thuc: str, nguon: Kho, truoc: Kho) -> Decimal | date:
    """Tính lại một biểu thức. Mọi số và ngày trong đó phải có trong nguồn hoặc là kết quả phép tính đứng trước."""
    def ngay_(s: str) -> date:
        try:
            d = date.fromisoformat(s)
        except ValueError:
            _loi("BAD_CALC", f"Ngày “{s}” trong phép tính phải ghi dạng 2026-12-24")
        if not any(n[1:] == (d.month, d.day) and n[0] in (None, d.year) for k in (nguon, truoc) for n in k.ngay):
            _loi("CALC_INPUT_NOT_FOUND", f"Ngày {s} dùng trong phép tính không có trong nguồn")
        return d

    def so_(v) -> Decimal:
        d = Decimal(str(v)).normalize()
        if d not in HANG and d not in nguon.so and d not in truoc.so:
            _loi("CALC_INPUT_NOT_FOUND", f"Số {v} dùng trong phép tính “{bieu_thuc[:60]}” không có trong nguồn")
        return d

    def f(n):
        if isinstance(n, ast.Expression):
            return f(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)) and not isinstance(n.value, bool):
            return so_(ast.get_source_segment(bieu_thuc, n).replace("_", ""))
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            return -f(n.operand)
        if isinstance(n, ast.BinOp):
            a, b = f(n.left), f(n.right)
            if isinstance(a, date) and isinstance(b, Decimal) and isinstance(n.op, (ast.Add, ast.Sub)):
                return a + timedelta(days=int(b) * (1 if isinstance(n.op, ast.Add) else -1))
            if isinstance(a, Decimal) and isinstance(b, Decimal):
                if isinstance(n.op, ast.Add):
                    return a + b
                if isinstance(n.op, ast.Sub):
                    return a - b
                if isinstance(n.op, ast.Mult):
                    return a * b
                if isinstance(n.op, ast.Div) and b:
                    return a / b
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in _HAM and not n.keywords:
            h, a = n.func.id, n.args
            if h == "ngay" and len(a) == 1 and isinstance(a[0], ast.Constant):
                return ngay_(str(a[0].value))
            if h == "lam_tron" and 1 <= len(a) <= 2:
                return f(a[0]).quantize(Decimal(1).scaleb(-(ast.literal_eval(a[1]) if len(a) == 2 else 0)), rounding=ROUND_HALF_UP)
            if h == "them_thang" and len(a) == 2:
                d, k = f(a[0]), int(f(a[1]))
                y, m = divmod(d.month - 1 + k, 12)
                for ngay_cuoi in (d.day, 30, 29, 28):
                    try:
                        return date(d.year + y, m + 1, ngay_cuoi)
                    except ValueError:
                        continue
            v = [f(x) for x in a]
            if h == "so_ngay" and len(v) == 2 and all(isinstance(x, date) for x in v):
                return Decimal((v[1] - v[0]).days)
            if h in ("tong", "min", "max") and v and all(isinstance(x, Decimal) for x in v):
                return sum(v, Decimal(0)) if h == "tong" else min(v) if h == "min" else max(v)
        _loi("BAD_CALC", f"Phép tính “{bieu_thuc[:80]}” có phần không đọc được. Chỉ dùng + - * / ( ), tong, min, max, lam_tron, ngay, so_ngay, them_thang; số viết liền, dấu chấm thập phân")
    try:
        return f(ast.parse(bieu_thuc.strip(), mode="eval"))
    except (SyntaxError, InvalidOperation, ArithmeticError, TypeError, ValueError):
        _loi("BAD_CALC", f"Phép tính “{bieu_thuc[:80]}” sai cú pháp. Số viết liền, dấu chấm thập phân, ví dụ 5310000*0.08")


def kiem_phep_tinh(ds: list[dict], nguon: Kho) -> Kho:
    """Tính lại từng phép; sai thì từ chối. Trả kho các kết quả đã kiểm."""
    k = Kho()
    for x in ds:
        v, kq = tinh(x["bieu_thuc"], nguon, k), sach(str(x["ket_qua"])).strip()
        if isinstance(v, date):
            co, _ = _tach_ngay(kq)
            if (v.year, v.month, v.day) not in [n for loai, n, _ in co if loai == "ngay"]:
                _loi("CALC_WRONG", f"“{x['bieu_thuc'][:70]}” ra {v:%d/%m/%Y}, kết quả ghi {kq[:40]}")
            k.them_ngay(v.year, v.month, v.day)
            continue
        m = SO.search(kq)
        gt = gia_tri(m[0]) if m else set()
        gt = {-g for g in gt} | gt if "-" in kq else gt
        sai = Decimal("0.5") if abs(v) >= 1000 else Decimal("0.01")
        if "%" in kq:
            gt |= {g / 100 for g in gt}
        if not any(abs(g - v) <= sai for g in gt):
            _loi("CALC_WRONG", f"“{x['bieu_thuc'][:70]}” ra {v:f}, kết quả ghi {kq[:40]}"[:300])
        k.so |= {g.normalize() for g in gt} | {abs(g).normalize() for g in gt} | {v.normalize()}
    k.so |= {(x * 100).normalize() for x in k.so if 0 < x < 1}
    return k


# ---------- soi hình thức trước khi ký ----------
_CHU_SO = {"khong": 0, "mot": 1, "hai": 2, "ba": 3, "bon": 4, "tu": 4, "nam": 5, "lam": 5, "nham": 5, "sau": 6, "bay": 7, "tam": 8, "chin": 9}
_CHU_TIEN = re.compile(r"(?i)(\d{1,3}(?:[.,]\d{3})+|\d{4,})\s*(?:đồng|đ|VNĐ|VND)?[^()\n\d]{0,25}\(?\s*(?:viết\s+)?bằng chữ\s*:?\s*([^).;\n]{4,200})")


def doc_chu(s: str) -> int | None:
    """Đọc số tiền viết bằng chữ. Có chữ lạ thì trả None."""
    tong, nhom, cho = 0, 0, None
    for t in chuan(s).replace("viet nam", " ").split():
        if t in ("linh", "le", "va"):
            continue
        if t in ("dong", "chan"):
            break
        if t in _CHU_SO:
            nhom, cho = nhom + (cho or 0), _CHU_SO[t]
        elif t == "muoi":  # mười và mươi cùng một cách viết không dấu
            nhom, cho = nhom + (10 if cho is None else cho * 10), None
        elif t == "tram":
            nhom, cho = nhom + (cho or 0) * 100, None
        elif t in ("nghin", "ngan", "trieu", "ty", "ti"):
            tong, nhom, cho = tong + (nhom + (cho or 0)) * {"nghin": 10**3, "ngan": 10**3, "trieu": 10**6}.get(t, 10**9), 0, None
        else:
            return None
    return tong + nhom + (cho or 0)


_THU = {"hai": 0, "ba": 1, "tu": 2, "nam": 3, "sau": 4, "bay": 5, "2": 0, "3": 1, "4": 2, "5": 3, "6": 4, "7": 5, "cn": 6}
_THU_NGAY = re.compile(r"(?i)(?:thứ\s+(hai|ba|tư|năm|sáu|bảy|[2-7])|(chủ nhật))[,\s]*(?:\(?\s*ngày\s+|\(\s*)?(\d{1,2})(?:/|\s+tháng\s+)(\d{1,2})(?:/|\s+năm\s+)(20\d\d)")
_DE_TRONG = re.compile(r"\[(?:CẦN ĐIỀN|CẦN BỔ SUNG|CHỜ)[^\]\n]*\]|\[(?:…|\.\.\.)\]|…{2,}|\.{5,}|_{4,}")


def soi_hinh_thuc(trang: list[str], ma_nhan_su: set[str] | None = None) -> list[dict]:
    """Lỗi máy thấy chắc: ngày không có thật, sai thứ, số khác chữ, chỗ trống, điều và phụ lục dẫn mà không có, mã người lạ."""
    ds, het = [], "\n".join(trang)
    dieu = [int(x) for x in re.findall(r"(?im)^[\s#*]*điều\s+(\d{1,3})\s*[.:)]", het)]
    phu_luc = {x.lstrip("0").upper() for x in re.findall(r"(?im)^[\s#*]*phụ lục\s+(?:số\s+)?(\d+|[IVX]+)\b", het)}

    def them(nhom, muc, i, trich, goi_y):
        ds.append({"nhom": nhom, "muc": muc, "vi_tri": f"p{i}", "trich": " ".join(trich.split())[:200], "goi_y": goi_y})
    for i, t in enumerate(trang, 1):
        t = sach(t)
        for m in list(NGAY_SO.finditer(t)) + list(NGAY_CHU.finditer(t)):
            if m[3]:
                try:
                    date(int(m[3]), int(m[2]), int(m[1]))
                except ValueError:
                    them("Ngày không có thật", "CHẶN", i, m[0], "Sửa đúng ngày theo hồ sơ gốc")
        for m in _THU_NGAY.finditer(t):
            try:
                d = date(int(m[5]), int(m[4]), int(m[3]))
            except ValueError:
                continue
            if d.weekday() != _THU["cn" if m[2] else chuan(m[1])]:
                them("Thứ không khớp ngày", "CẦN SỬA", i, m[0], f"Ngày {d:%d/%m/%Y} là {['thứ Hai', 'thứ Ba', 'thứ Tư', 'thứ Năm', 'thứ Sáu', 'thứ Bảy', 'Chủ nhật'][d.weekday()]}")
        for m in _CHU_TIEN.finditer(t):
            v, so = doc_chu(m[2]), max(gia_tri(m[1]) or {Decimal(0)})
            if v is not None and Decimal(v) != so:
                them("Số tiền bằng số khác bằng chữ", "CHẶN", i, m[0], f"Phần chữ đọc ra {v:,} đồng".replace(",", "."))
        for m in list(_DE_TRONG.finditer(t))[:12]:
            them("Chỗ để trống", "CẦN SỬA", i, _cau_chua(t, m.start()).strip() or m[0], "Điền hoặc bỏ trước khi trình; ô dành cho người ký tự ghi thì nêu rõ là để trống có chủ ý")
        for m in re.finditer(r"(?i)\bđiều\s+(\d{1,3})\s+(?:của\s+|tại\s+|trong\s+)?(?:hợp đồng|quy chế|nội quy|quyết định|thỏa thuận|thoả thuận|quy định|phụ lục)\s+này", t):
            if dieu and int(m[1]) not in dieu:
                them("Dẫn điều không có trong bài", "CẦN SỬA", i, m[0], f"Bài chỉ có các điều {', '.join(map(str, sorted(set(dieu))))}")
        for m in re.finditer(r"(?i)\bphụ lục\s+(?:số\s+)?(\d+|[IVX]+)\b", t):
            if m[1].lstrip("0").upper() not in phu_luc:
                them("Nhắc phụ lục chưa thấy trong tệp", "CẦN SỬA", i, m[0], "Đính kèm phụ lục hoặc bỏ câu dẫn")
        if ma_nhan_su:
            dau = {re.match(r"\D*", x)[0] for x in ma_nhan_su}
            for m in MA.finditer(t):
                if any(m[0].startswith(d) and d for d in dau) and m[0] not in ma_nhan_su:
                    them("Mã nhân sự không có trong DL12", "CHẶN", i, _cau_chua(t, m.start()), "Tra lại mã ở DL12")
    if dieu:
        if lap := sorted({x for x in dieu if dieu.count(x) > 1}):
            them("Trùng số điều", "CẦN SỬA", 1, f"Điều {lap[0]}", f"Điều {', '.join(map(str, lap))} xuất hiện hơn một lần")
        if thieu := sorted(set(range(1, max(dieu) + 1)) - set(dieu)):
            them("Nhảy số điều", "CẦN SỬA", 1, f"Điều {max(dieu)}", f"Thiếu Điều {', '.join(map(str, thieu[:5]))}")
    ra, da = [], set()
    for x in ds:
        if (k := (x["nhom"], x["vi_tri"], x["trich"])) not in da:
            da.add(k)
            ra.append(x)
    return ra


def soi_tong(bang: list[tuple[str, list[list[str]]]]) -> list[dict]:
    """Cộng lại các cột của bảng có dòng Tổng, Cộng."""
    ds = []
    for i, (ten, hang) in enumerate(bang, 1):
        for h, x in enumerate(hang):
            if not any(re.match(r"(?i)\s*(tổng|cộng)", str(c)) for c in x[:4]):
                continue
            dau = next((k + 1 for k in range(h - 1, -1, -1) if any(re.match(r"(?i)\s*(tổng|cộng)", str(c)) for c in hang[k][:4])), 0)
            for c in range(1, len(x)):
                tg = [max(g) for g in (gia_tri(str(x[c]).strip()),) if g]
                v = [max(g) for k in range(dau, h) if c < len(hang[k]) and (g := gia_tri(str(hang[k][c]).strip()))]
                if tg and len(v) > 1 and abs(sum(v) - tg[0]) > 1:
                    ds.append({"nhom": "Dòng tổng khác cộng dòng", "muc": "CHẶN", "vi_tri": f"p{i}", "trich": " | ".join(str(o) for o in x if str(o).strip())[:200],
                               "goi_y": f"Trang {ten}, cột {c + 1}: cộng lại được {sum(v):f}, bảng ghi {tg[0]:f}"})
    return ds
