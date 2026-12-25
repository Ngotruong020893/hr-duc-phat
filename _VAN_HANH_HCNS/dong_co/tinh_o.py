"""Điền kết quả cho ô công thức Excel mà chưa phần mềm nào tính.

Tệp do Python tạo chỉ có công thức, không có kết quả, nên bước sau đọc ra ô trống và dễ hiểu nhầm thành 0. Ở đây máy tính các hàm hay dùng rồi ghi kết quả
cạnh công thức, công thức giữ nguyên. Hàm nào chưa biết thì để nguyên và báo tên ô, không đoán."""
from __future__ import annotations

import io
import re
import xml.etree.ElementTree as ET
import zipfile
from decimal import ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_UP, ROUND_DOWN, ROUND_UP, Decimal
from pathlib import Path
from xml.sax.saxutils import escape

_TU = re.compile(r"""\s*(?:(?P<so>\d+(?:\.\d+)?(?:[eE][+-]?\d+)?)|(?P<chu>"(?:[^"]|"")*")|(?P<o>(?:(?:'(?:[^']|'')+'|[^\W\d][\w.]*)!)?\$?[A-Za-z]{1,3}\$?\d+(?::\$?[A-Za-z]{1,3}\$?\d+)?(?![\w(]))|(?P<ten>[A-Za-z][\w.]*)|(?P<dau><>|<=|>=|[-+*/^&=<>(),;%]))""")
_O_CT = re.compile(r"<c\b([^>]*)>(\s*<f\b[^>]*>(?:[^<]*)</f>)\s*(?:<v\s*/>|<v>\s*</v>)?\s*</c>")


class KhongTinh(Exception):
    """Công thức ngoài phạm vi máy tính được."""


def _so(x) -> float:
    if x is None or x == "":
        return 0.0
    if isinstance(x, (bool, int, float)):
        return float(x)
    try:
        return float(str(x))
    except ValueError as e:
        raise KhongTinh(f"chữ “{str(x)[:20]}” trong phép tính") from e


def _phang(ds) -> list:
    return [y for x in ds for y in (_phang(x) if isinstance(x, list) else [x])]


def _cac_so(ds) -> list[float]:
    """Như Excel: trong vùng ô thì bỏ qua chữ và ô trống, đối số viết thẳng thì phải là số."""
    return [float(y) for x in ds for y in (_phang(x) if isinstance(x, list) else [_so(x)]) if isinstance(y, (int, float)) and not isinstance(y, bool)]


def _tron(x, n, cach) -> float:
    n = int(_so(n))
    return float(Decimal(f"{_so(x):.15g}").quantize(Decimal(1).scaleb(-n), rounding=cach))


def _hop(o, dk) -> bool:
    m = re.match(r"(<>|<=|>=|=|<|>)?(.*)", str(dk), re.S)
    dau, ve = m[1] or "=", m[2]
    try:
        ve = float(ve)
    except ValueError:
        if "*" in ve or "?" in ve:
            raise KhongTinh("điều kiện có ký tự thay thế") from None
        bang = str(o if o is not None else "").lower() == ve.lower()
        if dau not in ("=", "<>"):
            raise KhongTinh("so sánh chữ lớn nhỏ") from None
        return bang if dau == "=" else not bang
    if not isinstance(o, (int, float)) or isinstance(o, bool):
        return dau == "<>"
    return {"=": o == ve, "<>": o != ve, "<": o < ve, ">": o > ve, "<=": o <= ve, ">=": o >= ve}[dau]


def _sumif(v, dk, cong=None) -> float:
    v, c = _phang([v]), _phang([v if cong is None else cong])
    if len(v) != len(c):
        raise KhongTinh("hai vùng SUMIF lệch cỡ")
    return sum(float(y) for x, y in zip(v, c) if _hop(x, dk) and isinstance(y, (int, float)))


def _trungbinh(*a) -> float:
    if not (s := _cac_so(a)):
        raise KhongTinh("chia cho 0")
    return sum(s) / len(s)


_HAM = {
    "SUM": lambda *a: sum(_cac_so(a)), "MAX": lambda *a: max(_cac_so(a), default=0.0), "MIN": lambda *a: min(_cac_so(a), default=0.0), "AVERAGE": _trungbinh,
    "ROUND": lambda x, n=0: _tron(x, n, ROUND_HALF_UP), "ROUNDUP": lambda x, n=0: _tron(x, n, ROUND_UP), "ROUNDDOWN": lambda x, n=0: _tron(x, n, ROUND_DOWN),
    "INT": lambda x: _tron(x, 0, ROUND_FLOOR), "ABS": lambda x: abs(_so(x)), "MOD": lambda x, y: _so(x) - _so(y) * _tron(_so(x) / _so(y), 0, ROUND_FLOOR),
    "CEILING": lambda x, b=1: _tron(_so(x) / _so(b), 0, ROUND_CEILING) * _so(b), "SUMIF": _sumif, "COUNTIF": lambda v, dk: float(sum(_hop(x, dk) for x in _phang([v]))),
    "COUNT": lambda *a: float(len(_cac_so(a))), "COUNTA": lambda *a: float(sum(x not in (None, "") for x in _phang(a))),
    "AND": lambda *a: all(bool(_so(x)) for x in _phang(a)), "OR": lambda *a: any(bool(_so(x)) for x in _phang(a)), "NOT": lambda x: not _so(x),
}


class _May:
    def __init__(self, wb_ct, wb_kq):
        self.ct, self.kq, self.nho, self.dang = wb_ct, wb_kq, {}, set()

    def o(self, trang: str, d: str):
        k = (trang, d)
        if k in self.nho:
            return self.nho[k]
        if trang not in self.ct.sheetnames:
            raise KhongTinh(f"không có trang {trang}")
        v = self.ct[trang][d].value
        if isinstance(v, str) and v.startswith("="):
            co = self.kq[trang][d].value
            if co is not None:
                v = co
            elif k in self.dang:
                raise KhongTinh("công thức vòng")
            else:
                self.dang.add(k)
                try:
                    v = self.tinh(trang, v[1:])
                finally:
                    self.dang.discard(k)
        elif v is not None and not isinstance(v, (str, int, float)):
            raise KhongTinh("ô ngày hoặc mảng")
        if isinstance(v, str) and v.startswith("#"):
            raise KhongTinh(f"ô lỗi {v}")
        self.nho[k] = v
        return v

    def tinh(self, trang: str, ct: str):
        ds, i = [], 0
        while ct[i:].strip():
            m = _TU.match(ct, i)
            if not m:
                raise KhongTinh(f"ký hiệu lạ “{ct[i:i + 12]}”")
            ds.append((m.lastgroup, m[m.lastgroup]))
            i = m.end()
        self_i = [0]

        def xem():
            return ds[self_i[0]] if self_i[0] < len(ds) else ("", "")

        def lay(dau=None):
            t = xem()
            if dau and t[1] != dau:
                raise KhongTinh(f"thiếu “{dau}”")
            self_i[0] += 1
            return t

        def don(x):
            if isinstance(x, list):
                x = _phang([x])
                if len(x) != 1:
                    raise KhongTinh("dùng cả vùng ô như một ô")
                return x[0]
            return x

        def goc(chay):
            loai, t = lay()
            if loai == "so":
                return float(t)
            if loai == "chu":
                return t[1:-1].replace('""', '"')
            if loai == "o":
                tr, _, d = t.rpartition("!")
                tr, d = (tr[1:-1].replace("''", "'") if tr.startswith("'") else tr) or trang, d.replace("$", "").upper()
                if not chay:
                    return 0.0
                if ":" not in d:
                    return self.o(tr, d)
                if tr not in self.ct.sheetnames:
                    raise KhongTinh(f"không có trang {tr}")
                return [[self.o(tr, c.coordinate) for c in h] for h in self.ct[tr][d]]
            if t == "(":
                x = so_sanh(chay)
                lay(")")
                return x
            if loai == "ten":
                ten = t.upper()
                if ten in ("TRUE", "FALSE") and xem()[1] != "(":
                    return ten == "TRUE"
                lay("(")
                return goi_ham(ten, chay)
            raise KhongTinh(f"ký hiệu “{t}”")

        def goi_ham(ten, chay):
            if ten == "IF":
                dk = bool(_so(don(so_sanh(chay))))
                lay_phay()
                a = so_sanh(chay and dk)
                b = False
                if xem()[1] in (",", ";"):
                    lay()
                    b = so_sanh(chay and not dk)
                lay(")")
                return a if dk else b
            if ten == "IFERROR":
                vt = self_i[0]
                try:
                    a, loi = so_sanh(chay), False
                except (KhongTinh, ZeroDivisionError):
                    a, loi = None, True
                    self_i[0] = vt
                    so_sanh(False)
                lay_phay()
                b = so_sanh(chay and loi)
                lay(")")
                return b if loi else a
            if ten not in _HAM:
                raise KhongTinh(f"hàm {ten}")
            a = []
            while xem()[1] != ")":
                a.append(so_sanh(chay))
                if xem()[1] in (",", ";"):
                    lay()
            lay(")")
            try:
                return _HAM[ten](*a) if chay else 0.0
            except TypeError as e:
                raise KhongTinh(f"hàm {ten} sai số đối số") from e

        def lay_phay():
            if lay()[1] not in (",", ";"):
                raise KhongTinh("thiếu dấu phẩy")

        def dau(chay):
            if xem()[1] in ("-", "+"):  # Excel gắn dấu âm trước khi tính lũy thừa: -2^2 = 4
                am = lay()[1] == "-"
                x = _so(don(dau(chay)))
                return -x if am else x
            x = goc(chay)
            while xem()[1] == "%":
                lay()
                x = _so(don(x)) / 100
            return x

        def mu(chay):
            x = dau(chay)
            while xem()[1] == "^":
                lay()
                x = _so(don(x)) ** _so(don(dau(chay)))
            return x

        def nhan(chay):
            x = mu(chay)
            while xem()[1] in ("*", "/"):
                d, y = lay()[1], None
                y = _so(don(mu(chay)))
                if d == "/" and y == 0:
                    if chay:
                        raise KhongTinh("chia cho 0")
                    y = 1.0
                x = _so(don(x)) * y if d == "*" else _so(don(x)) / y
            return x

        def cong(chay):
            x = nhan(chay)
            while xem()[1] in ("+", "-"):
                d = lay()[1]
                y = _so(don(nhan(chay)))
                x = _so(don(x)) + y if d == "+" else _so(don(x)) - y
            return x

        def noi(chay):
            x = cong(chay)
            while xem()[1] == "&":
                lay()
                chu = lambda z: "" if z is None else f"{z:.15g}" if isinstance(z, float) else str(z)  # noqa: E731
                x = chu(don(x)) + chu(don(cong(chay)))
            return x

        def so_sanh(chay):
            x = noi(chay)
            while xem()[1] in ("=", "<>", "<", ">", "<=", ">="):
                d = lay()[1]
                a, b = don(x), don(noi(chay))
                a, b = (("" if isinstance(b, str) else 0.0) if a is None else a), (("" if isinstance(a, str) else 0.0) if b is None else b)
                a, b = (a.lower() if isinstance(a, str) else float(a)), (b.lower() if isinstance(b, str) else float(b))
                if isinstance(a, str) != isinstance(b, str):  # Excel xếp mọi chữ lớn hơn mọi số
                    a, b = float(isinstance(a, str)), float(isinstance(b, str))
                x = {"=": a == b, "<>": a != b, "<": a < b, ">": a > b, "<=": a <= b, ">=": a >= b}[d]
            return x
        x = don(so_sanh(True))
        if self_i[0] != len(ds):
            raise KhongTinh("còn thừa ký hiệu")
        return 0.0 if x is None else x


def _duong_trang(z: zipfile.ZipFile) -> dict[str, str]:
    r = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"
    noi = {x.get("Id"): x.get("Target") for x in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
    ra = {}
    for x in ET.fromstring(z.read("xl/workbook.xml")).iter("{http://schemas.openxmlformats.org/spreadsheetml/2006/main}sheet"):
        t = noi[x.get(r)]
        ra[x.get("name")] = t.lstrip("/") if t.startswith("/") else "xl/" + t
    return ra


def dien(p: Path) -> tuple[int, list[str]]:
    """Điền kết quả ngay trong tệp. Trả (số ô đã điền, ô không tính được kèm lý do)."""
    import openpyxl

    from nen import ghi_nguyen_tu
    goc = p.read_bytes()
    ct, kq = openpyxl.load_workbook(io.BytesIO(goc)), openpyxl.load_workbook(io.BytesIO(goc), data_only=True)
    may, moi, hong = _May(ct, kq), {}, []
    for s in ct.worksheets:
        for h in s.iter_rows():
            for c in h:
                if c.data_type == "f" and kq[s.title][c.coordinate].value is None:
                    if not isinstance(c.value, str):
                        hong.append(f"{s.title}!{c.coordinate}: công thức mảng")
                        continue
                    try:
                        moi[(s.title, c.coordinate)] = may.o(s.title, c.coordinate)
                    except (KhongTinh, ZeroDivisionError, OverflowError, RecursionError) as e:
                        hong.append(f"{s.title}!{c.coordinate}: {e}")
    if not moi:
        return 0, hong
    ra, dem = io.BytesIO(), 0
    with zipfile.ZipFile(io.BytesIO(goc)) as z, zipfile.ZipFile(ra, "w", zipfile.ZIP_DEFLATED) as y:
        trang = {b: a for a, b in _duong_trang(z).items()}
        for f in z.infolist():
            d = z.read(f)
            if f.filename in trang:
                ten = trang[f.filename]

                def thay(m, ten=ten):
                    nonlocal dem
                    o = re.search(r'\br="([A-Z]+\d+)"', m[1])
                    if not o or (ten, o[1]) not in moi:
                        return m[0]
                    v, tt = moi[(ten, o[1])], re.sub(r'\s+t="[^"]*"', "", m[1])
                    dem += 1
                    if isinstance(v, bool):
                        return f'<c{tt} t="b">{m[2]}<v>{int(v)}</v></c>'
                    return f'<c{tt} t="str">{m[2]}<v>{escape(v)}</v></c>' if isinstance(v, str) else f"<c{tt}>{m[2]}<v>{v:.15g}</v></c>"
                d = _O_CT.sub(thay, d.decode("utf-8")).encode("utf-8")
            y.writestr(f, d)
    lai = openpyxl.load_workbook(io.BytesIO(ra.getvalue()), data_only=True)  # đọc lại, lệch một ô thì không ghi đè tệp
    lech = [f"{t}!{o}: ghi rồi đọc lại không khớp" for (t, o), v in moi.items() if (x := lai[t][o].value) != v and not (isinstance(v, float) and isinstance(x, (int, float)) and abs(x - v) <= 1e-9 * max(1, abs(v))) and not (v == "" and x is None)]
    if lech or dem != len(moi):
        return 0, hong + (lech or [f"máy tính được {len(moi)} ô nhưng chỉ ghi được {dem}"])
    ghi_nguyen_tu(p, ra.getvalue())
    return dem, hong


def chua_tinh(p: Path) -> list[str]:
    """Các ô có công thức mà chưa có kết quả."""
    import openpyxl
    if p.suffix.lower() not in (".xlsx", ".xlsm"):
        return []
    ct, kq = openpyxl.load_workbook(p), openpyxl.load_workbook(p, data_only=True)
    return [f"{s.title}!{c.coordinate}" for s in ct.worksheets for h in s.iter_rows() for c in h if c.data_type == "f" and kq[s.title][c.coordinate].value is None]
