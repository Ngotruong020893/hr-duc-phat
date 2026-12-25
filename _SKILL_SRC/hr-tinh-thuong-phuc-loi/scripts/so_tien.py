"""Hạ tầng: đọc số tiền kiểu Việt Nam, làm tròn đồng, đọc bảng csv/json/xlsx, lấy đúng một tham số DL05 theo ngày.

Dùng chung cho cong, kpi, bhxh, thue_tncn, luong, tro_cap, thang_luong, quy_luong. Không chứa tham số luật hay chính sách.
Ô trống trả về None, không coi là 0. Hàm: so_vn · tron · tien · doc · tham_so_ngay · can_cot
"""
from __future__ import annotations

import re
import sys
from datetime import date
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tham_so import doc_bang, tra  # noqa: E402


class ThieuDuLieu(Exception):
    """Thiếu hoặc sai đầu vào: Skill phải dừng phần đó và hỏi, không tự điền."""


def so_vn(x) -> Decimal | None:
    """'5.310.000 đồng' → 5310000; '0,5' → 0.5; '21.5' → 21.5; trống → None. Không đọc được thì báo lỗi."""
    if x is None or (isinstance(x, str) and not x.strip()):
        return None
    if isinstance(x, bool):
        raise ThieuDuLieu(f"Không phải số: {x}")
    if isinstance(x, (int, float, Decimal)):
        return Decimal(str(x))
    s = re.sub(r"(đồng|vnđ|vnd|đ|%|/tháng|/ngày|\s|\u00a0)", "", str(x).strip().lstrip("'").lower())
    if "." in s and "," in s:
        s = s.replace(".", "").replace(",", ".") if s.rfind(",") > s.rfind(".") else s.replace(",", "")
    elif re.fullmatch(r"-?\d{1,3}(\.\d{3})+", s):
        s = s.replace(".", "")
    elif re.fullmatch(r"-?\d{1,3}(,\d{3}){2,}", s):
        s = s.replace(",", "")
    else:
        s = s.replace(",", ".")
    try:
        return Decimal(s)
    except InvalidOperation:
        raise ThieuDuLieu(f"Không đọc được số: '{x}'") from None


def tron(d) -> int:
    return int(Decimal(d).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def tien(n) -> str:
    return f"{tron(n):,}".replace(",", ".")


def doc(tep: str, trang: str | None = None) -> list[dict]:
    if str(tep).lower().endswith((".xlsx", ".xlsm")):
        from openpyxl import load_workbook

        ws = load_workbook(tep, data_only=True, read_only=True)
        sh = ws[trang] if trang else ws.worksheets[0]
        hang = [list(r) for r in sh.iter_rows(values_only=True)]
        ws.close()
        hang = [r for r in hang if any(c not in (None, "") for c in r)]
        if not hang:
            return []
        cot = [str(c or "").strip() for c in hang[0]]
        return [{k: ("" if v is None else v if isinstance(v, (int, float)) else str(v).strip()) for k, v in zip(cot, r) if k}
                for r in hang[1:]]
    return doc_bang(str(tep))


def can_cot(bang: list[dict], *cot: str) -> None:
    if not bang:
        raise ThieuDuLieu("Tệp không có dòng dữ liệu nào")
    thieu = [c for c in cot if c not in bang[0]]
    if thieu:
        raise ThieuDuLieu("Thiếu cột: " + ", ".join(thieu))


def tham_so_ngay(dl05: list[dict], ma: str, tai: date, chua: str = "") -> Decimal:
    """Giá trị của đúng một dòng ĐÃ TRA còn hiệu lực; chua: chữ phải có trong PHAM_VI khi một mã có nhiều phạm vi."""
    ds = [r for r in tra(dl05, ma, tai) if r["MA_TS"] == ma and chua.lower() in r["PHAM_VI"].lower()]
    if not ds:
        raise ThieuDuLieu(f"DL05 không có dòng ĐÃ TRA còn hiệu lực của {ma} tại {tai:%d/%m/%Y}: chuyển hr-kiem-phap-ly tra")
    if len(ds) > 1:
        raise ThieuDuLieu(f"DL05 có {len(ds)} dòng {ma} cùng hiệu lực tại {tai:%d/%m/%Y}: cần chọn phạm vi")
    return so_vn(ds[0]["GIA_TRI"])
