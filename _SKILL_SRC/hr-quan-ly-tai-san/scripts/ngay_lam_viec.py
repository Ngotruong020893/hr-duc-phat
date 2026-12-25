"""Module ngày làm việc và hạn. Chủ: Skill 03 hr-quet-han. Skill gọi: 19, 22, 23, 38, 39, 40, 41, 45.

Không chứa ngày lễ hay lịch tuần làm việc của công ty: ngày nghỉ truyền vào (từ DL05 › TS-LE-NGAY-<năm>, DL08 › CS-TET-<năm>);
tuần làm việc truyền vào (DL08 › CS-GIOLAM; XUNG ĐỘT hoặc thiếu thì Skill phải hỏi).

Hàm: doc_ngay(s) · la_ngay_lam_viec(d, tuan, nghi) · lien_truoc(d, ...) · lien_sau(d, ...) · cong(d, n, ...) · dem(a, b, ...)
· them_thang(d, n) · het_ky_thang(bat_dau, n)
Tuần làm việc viết dạng "T2-T6", "T2-T7", hoặc liệt kê "T2,T3,T4,T5,T6,T7". Chủ nhật là "CN".
Dùng: python ngay_lam_viec.py <lệnh> ... (xem --help). In JSON.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

THU = {"T2": 0, "T3": 1, "T4": 2, "T5": 3, "T6": 4, "T7": 5, "CN": 6}


def doc_ngay(s) -> date | None:
    if isinstance(s, datetime):
        return s.date()
    if isinstance(s, date):
        return s
    s = str(s or "").strip().lstrip("'")
    m = re.search(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b", s)
    if m:
        try:
            return date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
        except ValueError:
            return None
    m = re.search(r"\b(\d{4})-(\d{2})-(\d{2})\b", s)
    if m:
        return date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    return None


def doc_tuan(tuan: str) -> set[int]:
    tuan = (tuan or "").upper().replace(" ", "")
    m = re.fullmatch(r"(T[2-7]|CN)-(T[2-7]|CN)", tuan)
    if m:
        a, b = THU[m.group(1)], THU[m.group(2)]
        return set(range(a, b + 1))
    ds = {THU[x] for x in tuan.split(",") if x in THU}
    if not ds:
        raise ValueError(f"Tuần làm việc không đọc được: '{tuan}' (dùng T2-T6, T2-T7 hoặc liệt kê)")
    return ds


def doc_ngay_nghi(tep_hoac_chuoi: str) -> set[date]:
    """Nhận đường dẫn tệp (mỗi dòng hoặc mỗi ô một ngày) hoặc chuỗi 'dd/mm/yyyy; dd/mm/yyyy'."""
    p = Path(tep_hoac_chuoi)
    chu = p.read_text(encoding="utf-8") if p.exists() else tep_hoac_chuoi
    return {d for d in (doc_ngay(x) for x in re.findall(r"\d{1,2}/\d{1,2}/\d{4}|\d{4}-\d{2}-\d{2}", chu)) if d}


def them_thang(d: date, n: int) -> date:
    """Ngày tương ứng sau n tháng; tháng đích không có ngày đó thì lấy ngày cuối tháng đích."""
    t = d.month - 1 + n
    nam, thang = d.year + t // 12, t % 12 + 1
    ngay = d.day
    while True:
        try:
            return date(nam, thang, ngay)
        except ValueError:
            ngay -= 1


def het_ky_thang(bat_dau: date, n: int) -> date:
    """Ngày cuối của kỳ n tháng, tính cả ngày bắt đầu: ngày liền trước ngày tương ứng của tháng thứ n.
    Cách đếm thận trọng (tháng đích thiếu ngày thì kỳ ngắn hơn). Dùng cho giới hạn của công ty, không cho mốc luật."""
    return them_thang(bat_dau, n) - timedelta(days=1)


def la_ngay_lam_viec(d: date, tuan: set[int], nghi: set[date]) -> bool:
    return d.weekday() in tuan and d not in nghi


def lien_truoc(d: date, tuan: set[int], nghi: set[date]) -> date:
    while not la_ngay_lam_viec(d, tuan, nghi):
        d -= timedelta(days=1)
    return d


def lien_sau(d: date, tuan: set[int], nghi: set[date]) -> date:
    while not la_ngay_lam_viec(d, tuan, nghi):
        d += timedelta(days=1)
    return d


def cong(d: date, n: int, tuan: set[int], nghi: set[date]) -> date:
    """Ngày làm việc thứ n sau ngày d (n > 0) hoặc trước (n < 0); không tính chính ngày d."""
    buoc = 1 if n >= 0 else -1
    con = abs(n)
    while con:
        d += timedelta(days=buoc)
        if la_ngay_lam_viec(d, tuan, nghi):
            con -= 1
    return d


def dem(a: date, b: date, tuan: set[int], nghi: set[date]) -> int:
    """Số ngày làm việc trong (a, b], âm nếu b trước a."""
    if b < a:
        return -dem(b, a, tuan, nghi)
    return sum(1 for i in range(1, (b - a).days + 1) if la_ngay_lam_viec(a + timedelta(days=i), tuan, nghi))


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("lenh", choices=["kiem", "lien-truoc", "lien-sau", "cong", "dem"])
    ap.add_argument("--ngay", required=True)
    ap.add_argument("--den", default="")
    ap.add_argument("--n", type=int, default=0)
    ap.add_argument("--tuan-lam", required=True)
    ap.add_argument("--ngay-nghi", default="")
    a = ap.parse_args(argv)
    d, tuan, nghi = doc_ngay(a.ngay), doc_tuan(a.tuan_lam), doc_ngay_nghi(a.ngay_nghi) if a.ngay_nghi else set()
    if not d:
        raise SystemExit("Ngày không đọc được")
    canh_bao = [] if nghi else ["Chưa có danh sách ngày nghỉ lễ đã tra: kết quả chưa trừ ngày lễ"]
    if a.lenh == "kiem":
        kq = {"ngay": f"{d:%d/%m/%Y}", "la_ngay_lam_viec": la_ngay_lam_viec(d, tuan, nghi)}
    elif a.lenh == "lien-truoc":
        kq = {"ngay": f"{lien_truoc(d, tuan, nghi):%d/%m/%Y}"}
    elif a.lenh == "lien-sau":
        kq = {"ngay": f"{lien_sau(d, tuan, nghi):%d/%m/%Y}"}
    elif a.lenh == "cong":
        kq = {"ngay": f"{cong(d, a.n, tuan, nghi):%d/%m/%Y}"}
    else:
        kq = {"so_ngay_lam_viec": dem(d, doc_ngay(a.den), tuan, nghi), "so_ngay_lich": (doc_ngay(a.den) - d).days}
    kq["canh_bao"] = canh_bao
    print(json.dumps(kq, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
