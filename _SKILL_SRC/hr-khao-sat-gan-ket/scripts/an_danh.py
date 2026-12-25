"""Skill 06 hr-rut-kinh-nghiem: ẩn danh văn bản trước khi ghi phiếu bài học vào Feedback loop.

Thay: số dạng CCCD (12 chữ số), số điện thoại, email, số tài khoản, số tiền cụ thể, họ tên người (theo họ phổ biến)
bằng nhãn. Mã nhân sự (ĐPxxx), mã ứng viên (UV-…), mã vị trí (VTxx) được giữ.

Dùng: python an_danh.py <vào.txt> [ra.txt]   → in văn bản đã ẩn danh và số chỗ đã thay (stderr).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

HO = "Nguyễn|Trần|Lê|Phạm|Hoàng|Huỳnh|Phan|Vũ|Võ|Đặng|Bùi|Đỗ|Hồ|Ngô|Dương|Lý|Phùng|Đinh|Mai|Trương|Lâm|Cao|Đào|Tạ|Hà|Lương"
MAU = [
    ("[CCCD]", re.compile(r"(?<!\d)0\d{11}(?!\d)")),
    ("[EMAIL]", re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")),
    ("[SỐ TÀI KHOẢN]", re.compile(r"(?i)(?:stk|số tài khoản|tài khoản)[:\s]*\d[\d\s.-]{6,}\d")),
    ("[ĐIỆN THOẠI]", re.compile(r"(?<!\d)(?:\+84|0)(?:\s?\d){9}(?!\d)")),
    ("[SỐ TIỀN]", re.compile(r"(?<![\d.])\d{1,3}(?:[.,]\d{3}){1,}(?:\s*(?:đồng|đ|vnđ|VNĐ))?(?![\d.])")),
    ("[HỌ TÊN]", re.compile(rf"\b(?!Hà (?:Nội|Nam|Đông|Giang|Tĩnh)\b|Mai (?:Châu|Sơn)\b|Cao (?:Bằng|Lãnh)\b|Lâm Đồng\b)(?:{HO})(?:\s+[A-ZĐÀ-Ỹ][a-zà-ỹđ]+){{1,3}}")),
]


def an(van_ban: str) -> tuple[str, int]:
    dem = 0
    for nhan, re_ in MAU:
        van_ban, n = re_.subn(nhan, van_ban)
        dem += n
    return van_ban, dem


def main(argv) -> int:
    if not argv:
        raise SystemExit(__doc__)
    vb, n = an(Path(argv[0]).read_text(encoding="utf-8"))
    if len(argv) > 1:
        Path(argv[1]).write_text(vb, encoding="utf-8")
    print(vb)
    print(f"Đã thay {n} chỗ", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
