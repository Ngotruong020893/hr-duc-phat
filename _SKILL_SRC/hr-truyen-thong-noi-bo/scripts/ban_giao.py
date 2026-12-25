"""Lập khối BÀN GIAO và dòng sổ DL34 (BAN_GIAO) đúng cột; kiểm trạng thái đầu vào.

Dùng:
  python ban_giao.py khoi --skill SK15 --stt 1 --viec "Danh sách gọi Thủ kho" --phap-nhan BAOBI --ky 2026-12 \
      --file "Bộ Não HR/03_KET_QUA/2026-12/..." --muc M2 --trang-thai NHÁP --nguon "DL11 (18/12/2026)" \
      --nhan "hr-to-chuc-phong-van" --dieu-kien "NHÁP" --cho "HCNS chọn người gọi sơ vấn"
  python ban_giao.py kiem --co "CHỜ DUYỆT" --can "ĐÃ DUYỆT"
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime

THU_TU = ["NHÁP", "ĐÃ SOÁT", "ĐÃ DUYỆT", "ĐÃ KHOÁ"]
TRANG_THAI = [*THU_TU, "THAY THẾ", "HUỶ"]  # SKILL-ARCHITECTURE 4.3
CAN_BANG_CHUNG = ("ĐÃ DUYỆT", "ĐÃ KHOÁ")
COT_DL34 = ["MA_KQ", "THOI_DIEM", "SKILL_TAO", "VIEC", "PHAP_NHAN", "KY", "FILE", "MUC_BAO_MAT", "TRANG_THAI",
            "DU_LIEU_NGUON", "SKILL_NHAN_DE_XUAT", "DIEU_KIEN_NHAN", "VIEC_CHO_NGUOI_QUYET", "BANG_CHUNG_DUYET"]
PHAP_NHAN = {"MAY", "BAOBI", "CHUNG"}  # CHUNG: chỉ cho việc dùng chung hai công ty (thư mục, kho dùng chung), không cho văn bản, lương
MUC = {"M1", "M2", "M3"}


def du_trang_thai(co: str, can: str) -> bool:
    """Trạng thái đầu vào 'co' có đạt mức tối thiểu 'can' không (theo SKILL-ARCHITECTURE 4.3)."""
    co, can = co.strip().upper(), can.strip().upper()
    if co not in THU_TU or can not in THU_TU:
        return False
    return THU_TU.index(co) >= THU_TU.index(can)


def chuan_ky(ky: str) -> str:
    """Đưa kỳ về YYYY-MM. Nhận 'YYYY-MM', 'YYYYMM', 'MM/YYYY', 'M/YYYY', 'T12/2026', 'T12-2026'."""
    import re
    s = ky.strip().upper().lstrip("T")
    m = re.fullmatch(r"(\d{4})-?(\d{2})", s)
    if m:
        y, mo = m.group(1), m.group(2)
    else:
        m = re.fullmatch(r"(\d{1,2})[/-](\d{4})", s)
        if not m:
            return ""
        y, mo = m.group(2), f"{int(m.group(1)):02d}"
    return f"{y}-{mo}" if 1 <= int(mo) <= 12 else ""


def lap(a) -> tuple[str, list]:
    loi = []
    if a.phap_nhan not in PHAP_NHAN:
        loi.append("Pháp nhân phải là MAY, BAOBI hoặc CHUNG (CHUNG chỉ cho việc dùng chung hai công ty)")
    if a.muc not in MUC:
        loi.append("Mức bảo mật phải là M1, M2 hoặc M3")
    a.trang_thai, a.bang_chung = a.trang_thai.strip().upper(), a.bang_chung.strip()
    if a.trang_thai not in TRANG_THAI:
        loi.append(f"Trạng thái '{a.trang_thai}' không có trong thang (" + ", ".join(TRANG_THAI) + "). Bản sửa sau khi duyệt, bản còn thiếu chữ ký: ghi NHÁP và nêu điều còn chờ ở --cho")
    if a.trang_thai in CAN_BANG_CHUNG and not a.bang_chung:
        loi.append(f"Không ghi {a.trang_thai} khi chưa có bằng chứng duyệt (--bang-chung)")
    if a.muc == "M3" and "/_MAT/" not in a.file.replace("\\", "/") and a.file:
        loi.append("Kết quả mức M3 phải lưu trong 03_KET_QUA/_MAT/")
    ky = chuan_ky(a.ky)
    if not ky:
        loi.append(f"Kỳ '{a.ky}' không hợp lệ (dùng YYYY-MM hoặc MM/YYYY)")
    if loi:
        raise SystemExit("LỖI: " + "; ".join(loi))
    a.ky = ky
    ma = f"KQ-{ky.replace('-', '')}-{a.skill}-{int(a.stt):02d}"
    khoi = "\n".join([
        "BÀN GIAO",
        f"- Kết quả: {ma} · {a.viec} · {a.phap_nhan} · {a.trang_thai}",
        f"- File: {a.file}",
        f"- Nguồn đã dùng: {a.nguon}",
        f"- Chờ người quyết: {a.cho or 'không'}",
        f"- Bước kế: {a.nhan or 'không có'}" + (f" (cần trạng thái {a.dieu_kien})" if a.dieu_kien else ""),
    ])
    dong = [ma, datetime.now().strftime("%Y-%m-%d %H:%M"), a.skill, a.viec, a.phap_nhan, a.ky, a.file, a.muc,
            a.trang_thai, a.nguon, a.nhan, a.dieu_kien, a.cho, a.bang_chung]
    return khoi, dong


def main(argv=None) -> int:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="lenh", required=True)
    k = sub.add_parser("khoi")
    for ten in ("skill", "stt", "viec", "phap_nhan", "ky", "file", "muc", "trang_thai", "nguon"):
        k.add_argument("--" + ten.replace("_", "-"), required=True)
    for ten in ("nhan", "dieu_kien", "cho", "bang_chung"):
        k.add_argument("--" + ten.replace("_", "-"), default="")
    c = sub.add_parser("kiem")
    c.add_argument("--co", required=True)
    c.add_argument("--can", required=True)
    a = p.parse_args(argv)
    if a.lenh == "kiem":
        ok = du_trang_thai(a.co, a.can)
        print("ĐỦ" if ok else f"CHƯA ĐỦ: đầu vào đang '{a.co}', cần tối thiểu '{a.can}'")
        return 0 if ok else 1
    khoi, dong = lap(a)
    print(khoi)
    print("\nDÒNG DL34 (JSON):")
    print(json.dumps(dict(zip(COT_DL34, dong)), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
