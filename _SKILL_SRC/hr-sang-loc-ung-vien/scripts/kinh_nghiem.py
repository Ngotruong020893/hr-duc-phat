"""Tính số tháng kinh nghiệm liên quan từ các giai đoạn trên CV: gộp tháng chồng lấn, tách phần chắc chắn và phần có thể.

Giai đoạn nhận: "03/2019–12/2022", "3/2019-nay", "2021–2023", "2021-nay", "05/2024" (một tháng).
Mốc chỉ có năm: phần chắc chắn lấy khoảng ngắn nhất (tháng 12 năm đầu → tháng 1 năm cuối),
phần có thể lấy khoảng dài nhất (tháng 1 năm đầu → tháng 12 năm cuối). Tính cả tháng đầu và tháng cuối.
Không có mốc thời gian thì không tính, chỉ báo khoảng có thể xác nhận.

Dùng: python kinh_nghiem.py <ngày đánh giá YYYY-MM-DD> "03/2019–12/2022" "06/2022–nay" ...
"""
from __future__ import annotations

import json
import re
import sys
from datetime import date

_RE = re.compile(r"^\s*(?:(\d{1,2})[/.-])?(\d{4})\s*(?:[-–—]|đến)\s*(?:(?:(\d{1,2})[/.-])?(\d{4})|(nay|hiện tại|present|now))\s*$", re.I)
_RE_MOT = re.compile(r"^\s*(\d{1,2})[/.-](\d{4})\s*$")


def _so(y: int, m: int) -> int:
    return y * 12 + (m - 1)


def doc(gd: str, nay: date) -> tuple[tuple[int, int], tuple[int, int]] | None:
    """Trả ((đầu_chắc, cuối_chắc), (đầu_có_thể, cuối_có_thể)) theo số tháng tuyệt đối; None nếu không đọc được."""
    m1 = _RE_MOT.match(gd)
    if m1:
        k = _so(int(m1.group(2)), int(m1.group(1)))
        return (k, k), (k, k)
    m = _RE.match(gd)
    if not m:
        return None
    t1, y1, t2, y2, den_nay = m.groups()
    y1 = int(y1)
    if den_nay:
        cuoi = _so(nay.year, nay.month)
        c_cuoi = k_cuoi = cuoi
    else:
        y2 = int(y2)
        c_cuoi = _so(y2, int(t2)) if t2 else _so(y2, 1)
        k_cuoi = _so(y2, int(t2)) if t2 else _so(y2, 12)
    c_dau = _so(y1, int(t1)) if t1 else _so(y1, 12)
    k_dau = _so(y1, int(t1)) if t1 else _so(y1, 1)
    if k_dau > k_cuoi:
        return None
    chac = (c_dau, c_cuoi) if c_dau <= c_cuoi else None
    return chac, (k_dau, k_cuoi)


def _gop(khoang: list[tuple[int, int]]) -> int:
    tong, cuoi = 0, None
    for a, b in sorted(khoang):
        if cuoi is None or a > cuoi:
            tong += b - a + 1
            cuoi = b
        elif b > cuoi:
            tong += b - cuoi
            cuoi = b
    return tong


def tinh(giai_doan: list[str], nay: date) -> dict:
    chac, co_the, loi = [], [], []
    for g in giai_doan:
        r = doc(g, nay)
        if r is None:
            loi.append(g)
            continue
        if r[0]:
            chac.append(r[0])
        co_the.append(r[1])
    tong_rieng = sum(b - a + 1 for a, b in chac)
    gop = _gop(chac)
    return {"thang_chac": gop, "thang_co_the": _gop(co_the), "thang_neu_cong_don": tong_rieng,
            "chong_lan": tong_rieng - gop, "khong_doc_duoc": loi}


if __name__ == "__main__":
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    print(json.dumps(tinh(sys.argv[2:], date.fromisoformat(sys.argv[1])), ensure_ascii=False))
