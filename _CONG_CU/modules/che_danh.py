"""Module che danh tính. Chủ: Skill 11 hr-bao-ve-du-lieu. Skill gọi: 07, 15, 53 (SKILL-ARCHITECTURE mục 6.2).

Ba việc:
- quet(van_ban): tìm chỗ còn dữ liệu định danh (họ tên, CCCD, điện thoại, email, số tài khoản, số tiền) theo mẫu
  của an_danh.py (Skill 06, một nguồn mẫu). Trả loại và vị trí, không in lại nguyên dữ liệu.
- quet_ten_tep(danh_sach): tên tệp chứa họ tên hoặc số định danh (bài học BH-11-01: tên người hay sót trong tên tệp).
- thay_ma(van_ban, bang): thay họ tên bằng mã theo bảng ánh xạ do HCNS đưa (tên → mã nhân sự / mã ứng viên).

Dùng:
  python che_danh.py quet <tệp.txt>
  python che_danh.py ten-tep <danh_sach_ten_tep.txt>      (mỗi dòng một tên tệp)
  python che_danh.py thay --bang <bang_ma.csv> <tệp.txt> [ra.txt]   (CSV hai cột: ho_ten,ma)
In JSON. Mã thoát 0 khi không còn dữ liệu định danh, 2 khi còn.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from an_danh import MAU  # noqa: E402


def _che(s: str) -> str:
    """Che phần lớn chuỗi khi báo vị trí, để báo cáo không lặp lại dữ liệu."""
    s = s.strip()
    return s[:2] + "…" if len(s) > 2 else "…"


def quet(van_ban: str) -> list[dict]:
    ket = []
    for nhan, re_ in MAU:
        for m in re_.finditer(van_ban):
            dong = van_ban.count("\n", 0, m.start()) + 1
            ket.append({"loai": nhan.strip("[]"), "dong": dong, "goi_y": _che(m.group(0))})
    return sorted(ket, key=lambda x: x["dong"])


def quet_ten_tep(ten_tep: list[str]) -> list[dict]:
    ket = []
    for t in ten_tep:
        t = t.strip()
        if not t:
            continue
        goc = Path(t).stem.replace("_", " ").replace("-", " ")
        loai = sorted({x["loai"] for x in quet(goc) if x["loai"] != "SỐ TIỀN"})
        if loai:
            ket.append({"ten_tep": t, "loai": loai, "viec": "Đổi tên tệp: thay họ tên, số định danh bằng mã"})
    return ket


def doc_bang(p: Path) -> dict[str, str]:
    with open(p, encoding="utf-8-sig", newline="") as f:
        return {r["ho_ten"].strip(): r["ma"].strip() for r in csv.DictReader(f) if r.get("ho_ten") and r.get("ma")}


def thay_ma(van_ban: str, bang: dict[str, str]) -> tuple[str, int]:
    dem = 0
    for ten in sorted(bang, key=len, reverse=True):  # tên dài trước để không thay nửa tên
        van_ban, n = re.subn(rf"(?<!\w){re.escape(ten)}(?!\w)", bang[ten], van_ban)
        dem += n
    return van_ban, dem


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv:
        raise SystemExit(__doc__)
    lenh = argv.pop(0)
    if lenh == "quet":
        kq = quet(Path(argv[0]).read_text(encoding="utf-8"))
        print(json.dumps({"so_cho": len(kq), "cho": kq}, ensure_ascii=False, indent=1))
        return 2 if kq else 0
    if lenh == "ten-tep":
        kq = quet_ten_tep(Path(argv[0]).read_text(encoding="utf-8").splitlines())
        print(json.dumps({"so_tep": len(kq), "tep": kq}, ensure_ascii=False, indent=1))
        return 2 if kq else 0
    if lenh == "thay":
        i = argv.index("--bang")
        bang = doc_bang(Path(argv[i + 1]))
        con = argv[:i] + argv[i + 2:]
        vb, n = thay_ma(Path(con[0]).read_text(encoding="utf-8"), bang)
        if len(con) > 1:
            Path(con[1]).write_text(vb, encoding="utf-8")
        con_lai = quet(vb)
        print(json.dumps({"da_thay": n, "con_lai": con_lai}, ensure_ascii=False, indent=1))
        return 2 if con_lai else 0
    raise SystemExit(f"Lệnh không hợp lệ: {lenh}")


if __name__ == "__main__":
    sys.exit(main())
