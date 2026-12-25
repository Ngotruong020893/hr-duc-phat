"""Skill 12 hr-xay-jd: kiểm JD ký kèm hợp đồng (BM03-HD) trước khi trình.

Kiểm: 4–6 nhóm nhiệm vụ; tỷ trọng cộng đúng 100; nhiệm vụ nào cũng có kết quả kiểm chứng được (có số, mốc,
hạn, tỷ lệ hoặc chứng từ); không cụm từ phân biệt đối xử; không trùng nhiệm vụ với vị trí khác (nếu đưa danh sách).

Dùng: python kiem_jd.py <jd.json>   → JSON; mã thoát 0 đạt, 2 chưa đạt. Cấu trúc: references/dinh-dang-jd.md của Skill 12.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tu_cam import quet  # noqa: E402

DAU_HIEU_DO_DUOC = re.compile(
    r"(\d|%|không quá|tối đa|tối thiểu|đúng hạn|trước ngày|hằng (ngày|tuần|tháng|quý)|trong \d|biên bản|báo cáo|sổ|phiếu|chứng từ|đạt|không để|100)",
    re.I)
CAM_TINH = re.compile(r"(?i)^(hoàn thành (tốt )?(công )?việc được giao|chịu trách nhiệm( về)?[^.]{0,30}|làm tốt|đảm bảo chất lượng)\.?$")


def tu(s: str) -> set[str]:
    return {w for w in re.findall(r"\w+", s.lower()) if len(w) > 2}


def kiem(jd: dict) -> dict:
    loi = []
    nv = jd.get("nhiem_vu", [])
    if not 4 <= len(nv) <= 6:
        loi.append(f"Có {len(nv)} nhóm nhiệm vụ; cần 4–6 nhóm")
    tong = sum(float(x.get("ty_trong", 0)) for x in nv)
    if abs(tong - 100) > 0.01:
        loi.append(f"Tổng tỷ trọng = {tong:g}%, phải bằng 100%")
    for x in nv:
        kq = (x.get("ket_qua") or "").strip()
        if not kq:
            loi.append(f"Nhiệm vụ '{x.get('ten')}': thiếu kết quả phải đạt")
        elif CAM_TINH.match(kq) or not DAU_HIEU_DO_DUOC.search(kq):
            loi.append(f"Nhiệm vụ '{x.get('ten')}': kết quả '{kq[:60]}' chưa kiểm chứng được (cần số, hạn, tỷ lệ hoặc chứng từ)")
        if x.get("ty_trong_can_xac_nhan"):
            loi.append(f"Nhiệm vụ '{x.get('ten')}': tỷ trọng là đề xuất, cần trưởng bộ phận xác nhận") if jd.get("chot") else None
    van_ban = json.dumps(jd, ensure_ascii=False)
    for p in quet(van_ban):
        loi.append(f"Dấu hiệu phân biệt đối xử ({p['nhom']}): '{p['cum_tu']}'")
    trung = []
    for k in jd.get("vi_tri_khac", []):
        for x in nv:
            for y in k.get("nhiem_vu", []):
                a, b = tu(x.get("ten", "") + " " + x.get("mo_ta", "")), tu(y)
                if a and b and len(a & b) / len(a | b) >= 0.6:
                    trung.append(f"'{x.get('ten')}' gần trùng với nhiệm vụ của {k.get('vi_tri')}: '{y[:50]}'")
    if trung:
        loi += ["Có thể trùng việc: " + t for t in trung]
    for muc in ("vi_tri", "phap_nhan", "noi_lam", "quan_ly_truc_tiep", "quyen_han", "nang_luc"):
        if not jd.get(muc):
            loi.append(f"Thiếu mục {muc}")
    return {"dat": not loi, "tong_ty_trong": tong, "loi": loi}


def main(argv) -> int:
    if not argv:
        raise SystemExit(__doc__)
    kq = kiem(json.loads(Path(argv[0]).read_text(encoding="utf-8")))
    print(json.dumps(kq, ensure_ascii=False, indent=1))
    return 0 if kq["dat"] else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
