# -*- coding: utf-8 -*-
"""Tính số tháng kinh nghiệm theo quy ước của skill: chênh lệch tháng giữa mốc bắt đầu và kết thúc,
"nay" là tháng của ngày đánh giá, mốc chỉ ghi năm thì ghi "khoảng" và không tự điền tháng.
Gộp giai đoạn chồng lấn (không cộng trùng), báo khoảng cách giữa các giai đoạn như dữ kiện (không suy lý do).

    python3 tinh_thang.py --ngay 2026-12-07 "08/2011–05/2015" "07/2015–04/2019" "02/2020–nay"
    python3 tinh_thang.py --ngay 2026-12-07 --nhom "lien_quan=08/2011–05/2015,07/2015–04/2019" --nhom "khac=2009–2012"

Điều kiện tối thiểu theo tháng (ví dụ "từ 1 năm kế toán" = 12 tháng; ngưỡng lấy ở biểu mẫu dựng từ DL11):

    python3 tinh_thang.py --ngay 2026-12-18 --toi-thieu 12 --nhom "co_can_cu=03/2019–nay,2015–2016" --nhom "chua_ro=06/2014–12/2014"

  co_can_cu (tên cũ ke_toan): giai đoạn làm đúng công việc của điều kiện, có căn cứ; chua_ro: giai đoạn chưa chắc (thực tập,
  bán thời gian, kiêm nhiệm, cộng tác viên chưa rõ phạm vi).
  Ra "dieu_kien": so_thang (chắc chắn: chỉ co_can_cu, mốc chỉ có năm lấy khoảng ngắn nhất), so_thang_toi_da (co_can_cu và chua_ro,
  mốc chỉ có năm lấy khoảng dài nhất), trang_thai: Đáp ứng (chắc chắn ≥ ngưỡng), Chưa đáp ứng (tối đa < ngưỡng), Chưa xác định.

Ra JSON: từng giai đoạn (số tháng, có phải ước lượng), tổng không trùng, khoảng cách giữa các giai đoạn."""
import argparse
import datetime
import json
import re
import sys

NAY = r"(nay|hiện tại|hiện nay|bây giờ|present|now|current)"
DAP_UNG, CHUA_DAP_UNG, CHUA_XAC_DINH = "Đáp ứng", "Chưa đáp ứng", "Chưa xác định"


def _moc(s, ngay, dau):
    s = s.strip().lower()
    if re.fullmatch(NAY, s):
        return ngay.year * 12 + ngay.month - 1, False
    m = re.fullmatch(r"(\d{1,2})\s*[/.-]\s*(\d{4})", s)
    if m:
        th, nam = int(m.group(1)), int(m.group(2))
        if not 1 <= th <= 12:
            raise ValueError(f"Tháng không hợp lệ: {s}")
        return nam * 12 + th - 1, False
    m = re.fullmatch(r"(\d{4})", s)
    if m:
        # Chỉ có năm: tính từ đầu năm đến đầu năm (chênh lệch năm × 12), đánh dấu ước lượng.
        return int(m.group(1)) * 12, True
    raise ValueError(f"Không đọc được mốc: {s}")


def _tach(s):
    p = re.split(r"\s*(?:–|—|-|đến|to)\s*(?=(?:\d|nay|hiện|bây|present|now|current))", s.strip(), maxsplit=1)
    if len(p) != 2:
        raise ValueError(f"Không tách được giai đoạn: {s}")
    return p


def giai_doan(s, ngay):
    p = _tach(s)
    a, ua = _moc(p[0], ngay, True)
    b, ub = _moc(p[1], ngay, False)
    if b < a:
        raise ValueError(f"Mốc kết thúc trước mốc bắt đầu: {s}")
    return {"giai_doan": s, "tu": a, "den": b, "so_thang": b - a, "uoc_luong": ua or ub}


def ten_thang(k):
    return f"{k % 12 + 1:02d}/{k // 12}"


def gop(ds):
    ds = sorted(ds, key=lambda x: (x["tu"], x["den"]))
    khoi = []
    for x in ds:
        if khoi and x["tu"] <= khoi[-1]["den"]:
            khoi[-1]["den"] = max(khoi[-1]["den"], x["den"])
            khoi[-1]["uoc_luong"] = khoi[-1]["uoc_luong"] or x["uoc_luong"]
            khoi[-1]["chong_lan"] = True
        else:
            khoi.append({"tu": x["tu"], "den": x["den"], "uoc_luong": x["uoc_luong"], "chong_lan": False})
    tong = sum(k["den"] - k["tu"] for k in khoi)
    cach = [{"tu": ten_thang(a["den"]), "den": ten_thang(b["tu"]), "so_thang": b["tu"] - a["den"], "uoc_luong": a["uoc_luong"] or b["uoc_luong"]}
            for a, b in zip(khoi, khoi[1:]) if b["tu"] - a["den"] > 0]
    return {"tong_khong_trung": tong, "co_uoc_luong": any(k["uoc_luong"] for k in khoi), "co_chong_lan": any(k["chong_lan"] for k in khoi),
            "khoang_cach": cach}


def tinh(ds_chuoi, ngay):
    ds = [giai_doan(s, ngay) for s in ds_chuoi]
    r = gop(ds)
    r["giai_doan"] = [{"giai_doan": x["giai_doan"], "so_thang": x["so_thang"], "uoc_luong": x["uoc_luong"]} for x in ds]
    r["cong_don"] = sum(x["so_thang"] for x in ds)
    return r


# ---------- khoảng chắc chắn, khoảng tối đa (dùng cho điều kiện tối thiểu) ----------
def _bien(s, ngay, dau):
    """(sớm nhất, muộn nhất) của một mốc: tháng/năm và "nay" là một tháng; chỉ có năm thì từ tháng 1 đến tháng 12."""
    s = s.strip().lower()
    if re.fullmatch(r"(\d{4})", s):
        nam = int(s)
        return nam * 12, nam * 12 + 11
    k, _ = _moc(s, ngay, dau)
    return k, k


def _tong_khoang(khoang):
    tong, cuoi = 0, None
    for a, b in sorted(k for k in khoang if k[1] > k[0]):
        if cuoi is None or a > cuoi:
            tong += b - a
            cuoi = b
        elif b > cuoi:
            tong += b - cuoi
            cuoi = b
    return tong


def bien_thang(ds_chuoi, ngay):
    """Tổng tháng không trùng theo hai cách: ngắn nhất có thể (bắt đầu muộn nhất, kết thúc sớm nhất) và dài nhất có thể."""
    ngan, dai = [], []
    for s in ds_chuoi:
        p = _tach(s)
        a_som, a_muon = _bien(p[0], ngay, True)
        b_som, b_muon = _bien(p[1], ngay, False)
        if b_muon < a_som:
            raise ValueError(f"Mốc kết thúc trước mốc bắt đầu: {s}")
        ngan.append((a_muon, b_som))
        dai.append((a_som, b_muon))
    return _tong_khoang(ngan), _tong_khoang(dai)


def dieu_kien(chac, chua_ro, nguong, ngay):
    """Trạng thái điều kiện tối thiểu theo tháng. chac: giai đoạn có căn cứ; chua_ro: giai đoạn chưa chắc đúng công việc của điều kiện."""
    so_thang, _ = bien_thang(chac, ngay) if chac else (0, 0)
    _, toi_da = bien_thang(list(chac) + list(chua_ro), ngay) if (chac or chua_ro) else (0, 0)
    tt = DAP_UNG if so_thang >= nguong else (CHUA_DAP_UNG if toi_da < nguong else CHUA_XAC_DINH)
    return {"nguong_thang": nguong, "so_thang": so_thang, "so_thang_toi_da": toi_da, "trang_thai": tt,
            "giai_doan": list(chac), "giai_doan_chua_ro": list(chua_ro)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("giai_doan", nargs="*")
    ap.add_argument("--ngay", default=datetime.date.today().isoformat())
    ap.add_argument("--nhom", action="append", default=[], help="ten=gd1,gd2 (tính riêng từng nhóm, ví dụ kinh nghiệm liên quan)")
    ap.add_argument("--toi-thieu", type=int, help="ngưỡng tháng của điều kiện tối thiểu; dùng nhóm co_can_cu (hoặc ke_toan) và chua_ro")
    a = ap.parse_args()
    ngay = datetime.date.fromisoformat(a.ngay)
    ra = {"ngay_danh_gia": a.ngay, "quy_uoc": "Chênh lệch tháng giữa hai mốc; 'nay' = tháng của ngày đánh giá; mốc chỉ có năm là ước lượng ('khoảng')."}
    if a.giai_doan:
        ra["tat_ca"] = tinh(a.giai_doan, ngay)
    nhom = {}
    for n in a.nhom:
        ten, _, ds = n.partition("=")
        nhom[ten] = [x for x in ds.split(",") if x.strip()]
        ra[ten] = tinh(nhom[ten], ngay)
    if a.toi_thieu:
        ra["dieu_kien"] = dieu_kien(nhom.get("co_can_cu", nhom.get("ke_toan", [])), nhom.get("chua_ro", []), a.toi_thieu, ngay)
    print(json.dumps(ra, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    sys.exit(main())
