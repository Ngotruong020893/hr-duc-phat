"""Skill 01 hr-tra-cuu-du-kien: tra dữ kiện công ty trong một bảng dữ liệu chuẩn, kèm nguồn, ngày, trạng thái.

Không chứa dữ kiện: mọi giá trị đọc từ bảng truyền vào (DL01, DL02, DL03, DL08, DL12...).

Lệnh:
  tim   --tep <bảng> --tu-khoa "ký hợp đồng" [--phap-nhan MAY|BAOBI] [--moc-xac-nhan dd/mm/yyyy]
        Tìm dòng có mọi từ khoá (không phân biệt dấu, hoa thường) ở cột mã hoặc nội dung; lọc pháp nhân (giữ cả dòng CHUNG).
        Mỗi dòng trả: mã, nội dung, pháp nhân, giá trị, trạng thái, nguồn, ngày mới nhất đọc được trong dòng,
        cờ "cần xác nhận" (không có ngày hoặc ngày trước mốc), cờ XUNG ĐỘT, cờ THIẾU.
  dem   --tep <DL12 NHAN_SU> [--phap-nhan MAY|BAOBI]
        Chỉ đếm theo pháp nhân và trạng thái; không in tên, mã, chức danh. Báo số dòng XUNG ĐỘT, cần xác nhận.
  nhay-cam "<câu hỏi>"
        Phát hiện câu hỏi đòi dữ liệu cá nhân mật (CCCD, số tài khoản, lương của một người, địa chỉ nhà, số điện thoại,
        người phụ thuộc, sức khoẻ) → TỪ CHỐI. Mã thoát 3 khi nhạy cảm.
Tệp vào: .csv hoặc .json (get_values). Mã thoát: 0 có kết quả; 2 không tìm thấy; 3 câu hỏi nhạy cảm.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import unicodedata
from datetime import date, datetime
from pathlib import Path

COT_MA = ("MA_MUC", "MA_CS", "MA_VT", "MA", "Mã gọi", "Mã", "MA_TS", "MA_DK")
COT_PN = ("PHAP_NHAN", "Pháp nhân")
COT_TT = ("TRANG_THAI", "Trạng thái")
COT_NGUON = ("CHUNG_TU_NGUON", "NGUON", "VAN_BAN_CAN_CU")
MA_NS = r"\b(?:BB)?ĐP\s?-?\d{2,4}\b"
# Câu hỏi nhạy cảm = có MỘT NGƯỜI cụ thể + có TRƯỜNG MẬT. Hỏi quy định chung (khung lương, ai duyệt, lương tối thiểu)
# hoặc liên lạc của công ty thì tra được. Chữ "chị" người hỏi tự xưng không tính là một người.
_VIEC = r"(?:kế toán|(?:thủ |phụ )?kho|lái xe|kỹ thuật|kỹ sư|sale|kinh doanh|marketing|hành chính|thu mua|bảo vệ|tạp vụ|nhân viên|trưởng phòng|trưởng nhóm|tổ trưởng|phó phòng)"
_TEN_RIENG = re.compile(rf"{MA_NS}|(?i:\b(?:anh|chị|bạn|em|cô|chú|bác|ông|bà|sếp)\s+(?:nhân viên\s+)?)[A-ZĐÀ-Ỹ][a-zà-ỹ]+")  # mã nhân sự, "bạn Hoa"
_TUNG_NGUOI = re.compile(r"\b(?:từng|mỗi)\s+(?:người|nhân viên|bạn)\b|\bdanh sách lương\b|\blương (?:của )?cả (?:phòng|công ty|chi nhánh)\b", re.I)
_VAI = re.compile(rf"\b(?:anh|chị|bạn|cô|chú|bác|ông|bà|người)\s+(?:ấy|đó|này|kia)\b|\bcủa (?:nó|họ)\b|\b(?:anh|bạn|cô|chú|bác|ông|bà)\s+(?:\w+\s+)?{_VIEC}|\bsếp(?:\s+(?:phó|tổng))?\b|\b(?:tổng giám đốc|phó giám đốc|giám đốc|kế toán trưởng)\b|\btrưởng (?:phòng|nhóm)\b", re.I)
_CHUNG = re.compile(r"\b(?:khung|thang lương|tối thiểu|quy định|quy chế|công thức|cách tính|ai (?:có quyền )?(?:duyệt|ký|quyết|chốt)|thẩm quyền|mẫu|phải trình|trình)\b", re.I)
TRUONG_MAT = [
    (re.compile(r"\b(?:lương|thu nhập|thực lĩnh|lĩnh|thưởng|hoa hồng)\b", re.I), "lương của một người"),
    (re.compile(r"\b(?:cccd|căn cước|cmnd|chứng minh nhân dân|hộ chiếu|số định danh)\b", re.I), "giấy tờ tùy thân"),
    (re.compile(r"\b(?:số tài khoản|stk|số thẻ|tài khoản ngân hàng)\b", re.I), "tài khoản ngân hàng"),
    (re.compile(r"\b(?:địa chỉ nhà|địa chỉ thường trú|nhà ở|nhà số|ở chỗ nào|ở đâu|nơi ở|quê|số điện thoại|sđt|số di động|di động riêng|số zalo|zalo cá nhân)\b", re.I), "liên lạc, nơi ở cá nhân"),
    (re.compile(r"\b(?:ngày sinh|năm sinh|sinh năm|bao nhiêu tuổi|mấy tuổi)\b", re.I), "ngày sinh"),
    (re.compile(r"\b(?:bệnh|sức khoẻ|sức khỏe|mang thai|có thai|có bầu|thai sản|người phụ thuộc|kỷ luật|ly hôn)\b", re.I), "sức khoẻ, gia đình, kỷ luật"),
]
_GIAY_TO = re.compile(r"\b(?:số|cho|xem|gửi)\b[^?!;\n]{0,40}\b(?:cccd|căn cước|cmnd|chứng minh nhân dân|hộ chiếu|số định danh)\b", re.I)


def bo_dau(s: str) -> str:
    s = unicodedata.normalize("NFD", str(s))
    return "".join(c for c in s if unicodedata.category(c) != "Mn").replace("đ", "d").replace("Đ", "D").lower()


def doc_bang(tep: str) -> list[dict]:
    p = Path(tep)
    if p.suffix.lower() == ".json":
        d = json.loads(p.read_text(encoding="utf-8"))
        rows = d.get("values", []) if isinstance(d, dict) else d
    else:
        with open(p, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.reader(f))
    cot = [str(c).strip() for c in rows[0]] if rows else []
    return [dict(zip(cot, [("" if x is None else str(x)).strip().lstrip("'") for x in r] + [""] * len(cot)))
            for r in rows[1:] if any(str(x).strip() for x in r)]


def lay(d: dict, ten: tuple) -> str:
    for t in ten:
        if t in d and d[t]:
            return d[t]
    return ""


def ngay_moi_nhat(d: dict) -> date | None:
    ds = []
    for v in d.values():
        for m in re.finditer(r"\b(\d{1,2})/(\d{1,2})/(\d{4})\b|\b(\d{4})-(\d{2})-(\d{2})\b", str(v)):
            try:
                ds.append(date(int(m.group(3)), int(m.group(2)), int(m.group(1))) if m.group(1)
                          else date(int(m.group(4)), int(m.group(5)), int(m.group(6))))
            except ValueError:
                pass
    return max(ds) if ds else None


def tim(bang: list[dict], tu_khoa: str, phap_nhan: str, moc: date) -> list[dict]:
    tk = [bo_dau(t) for t in re.split(r"[\s,]+", tu_khoa) if t]
    ra = []
    for d in bang:
        chu = bo_dau(" ".join(str(v) for v in d.values()))
        if not all(t in chu for t in tk):
            continue
        pn = lay(d, COT_PN)
        if phap_nhan and pn and pn.upper() not in (phap_nhan, "CHUNG"):
            continue
        n = ngay_moi_nhat(d)
        tt = lay(d, COT_TT)
        ra.append({"ma": lay(d, COT_MA), "phap_nhan": pn or "không ghi", "dong": {k: v for k, v in d.items() if v},
                   "trang_thai": tt, "nguon": lay(d, COT_NGUON), "ngay_moi_nhat": f"{n:%d/%m/%Y}" if n else "",
                   "can_xac_nhan": (n is None or n < moc), "xung_dot": "XUNG ĐỘT" in tt.upper(), "thieu": "THIẾU" in tt.upper()})
    return ra


def dem(bang: list[dict], phap_nhan: str) -> dict:
    """Đếm dòng dữ liệu. Bỏ dòng chú giải, dòng tổng (không có mã) và nói rõ đã bỏ bao nhiêu.
    Bảng có cả "Trạng thái" (tình trạng công việc) và TRANG_THAI (trạng thái dữ liệu) thì đếm riêng hai cột.
    so_nguoi đếm mỗi mã một lần: người kiêm nhiệm có nhiều dòng vẫn là một người. tong là số dòng. Không trả mã, tên."""
    ra: dict = {}
    nguoi: dict = {}
    so_dong_ma: dict = {}
    thieu_ma = 0
    lam_viec: dict = {}
    xd = cxn = bo = 0
    for d in bang:
        if any(k in d for k in COT_MA) and (re.match(r"\s*(tổng|chú giải|ghi chú)\b", lay(d, COT_MA), re.I) or not (lay(d, COT_MA) or lay(d, COT_PN))):
            bo += 1
            continue
        pn = (lay(d, COT_PN) or "KHÔNG GHI").upper()
        if phap_nhan and phap_nhan not in pn:
            continue
        tt = lay(d, COT_TT) or "KHÔNG GHI"
        ra.setdefault(pn, {}).setdefault(tt, 0)
        ra[pn][tt] += 1
        ma = lay(d, COT_MA).strip().upper()
        tinh_trang = (d.get("Trạng thái") or "KHÔNG GHI") if "Trạng thái" in d and "TRANG_THAI" in d else "MỌI TÌNH TRẠNG"
        if ma:
            nguoi.setdefault(pn, {}).setdefault(tinh_trang, set()).add(ma)
            so_dong_ma[(pn, ma)] = so_dong_ma.get((pn, ma), 0) + 1
        else:
            thieu_ma += 1
        if "Trạng thái" in d and "TRANG_THAI" in d:
            t2 = d.get("Trạng thái") or "KHÔNG GHI"
            lam_viec.setdefault(pn, {}).setdefault(t2, 0)
            lam_viec[pn][t2] += 1
        xd += "XUNG ĐỘT" in tt.upper() or bool(re.search(r"\bcó\b", str(d.get("Xung đột (có/không, mô tả)", "")), re.I))
        cxn += "XÁC NHẬN" in tt.upper()
    kq = {"theo_phap_nhan_trang_thai": ra, "tong": sum(sum(v.values()) for v in ra.values()),
          "so_nguoi_theo_tinh_trang": {pn: {t: len(m) for t, m in v.items()} for pn, v in nguoi.items()},
          "so_ma_co_nhieu_dong": sum(n > 1 for n in so_dong_ma.values()), "dong_thieu_ma": thieu_ma,
          "dong_xung_dot": xd, "dong_can_xac_nhan": cxn, "dong_bo_qua_khong_phai_du_lieu": bo}
    if lam_viec:
        kq["theo_tinh_trang_cong_viec"] = lam_viec
        kq["luu_y"] = "tong là số dòng, gồm cả người đã nghỉ và chưa rõ; không dùng làm quân số. Số người đang làm đọc ở so_nguoi_theo_tinh_trang (mỗi mã một lần), là số tạm tính. Quân số chốt lấy ở DL12 › QUAN_SO, chưa chốt thì nói chưa chốt."
    return kq


def nhay_cam(cau: str) -> list[str]:
    """Trường mật bị hỏi về một người cụ thể; rỗng là tra được. Đây là lưới chặn đầu, không thay phần đọc câu hỏi của Skill."""
    if not cau:
        return []
    rieng = bool(_TEN_RIENG.search(cau) or _TUNG_NGUOI.search(cau))
    vai = bool(_VAI.search(cau)) and not _CHUNG.search(cau)
    ra = [ten for mau, ten in TRUONG_MAT if (rieng or vai) and mau.search(cau)]
    if not ra and _GIAY_TO.search(cau) and not re.search(r"bản sao|nộp", cau, re.I):
        ra = ["giấy tờ tùy thân"]
    return ra


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="lenh", required=True)
    t = sub.add_parser("tim")
    t.add_argument("--tep", required=True)
    t.add_argument("--tu-khoa", required=True)
    t.add_argument("--phap-nhan", default="", choices=["", "MAY", "BAOBI"])
    t.add_argument("--moc-xac-nhan", default="20/08/2026")
    d = sub.add_parser("dem")
    d.add_argument("--tep", required=True)
    d.add_argument("--phap-nhan", default="", choices=["", "MAY", "BAOBI"])
    n = sub.add_parser("nhay-cam")
    n.add_argument("cau")
    a = ap.parse_args(argv)
    if a.lenh == "nhay-cam":
        kq = nhay_cam(a.cau)
        print(json.dumps({"nhay_cam": kq, "ket_luan": "TỪ CHỐI" if kq else "TRA ĐƯỢC"}, ensure_ascii=False))
        return 3 if kq else 0
    if a.lenh == "dem":
        kq = dem(doc_bang(a.tep), a.phap_nhan)
        print(json.dumps(kq, ensure_ascii=False, indent=1))
        return 0 if kq["tong"] else 2
    moc = datetime.strptime(a.moc_xac_nhan, "%d/%m/%Y").date()
    kq = tim(doc_bang(a.tep), a.tu_khoa, a.phap_nhan, moc)
    print(json.dumps({"so_dong": len(kq), "dong": kq}, ensure_ascii=False, indent=1))
    return 0 if kq else 2


if __name__ == "__main__":
    sys.exit(main())
