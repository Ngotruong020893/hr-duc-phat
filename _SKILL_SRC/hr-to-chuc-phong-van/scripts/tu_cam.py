"""Phát hiện tiêu chí, câu hỏi, câu chữ có dấu hiệu phân biệt đối xử trong tuyển dụng.

Dùng cho: tiêu chí chấm CV (13), tin tuyển (14), lý do loại (15), câu hỏi phỏng vấn (16).
Chỉ PHÁT HIỆN và nêu lý do; không tự kết luận vi phạm luật. Căn cứ pháp lý phải tra lại (DL06, Skill 04).

Dùng:  python tu_cam.py "<văn bản>"      hoặc   python tu_cam.py --tep <đường dẫn .txt/.md/.json>
Trả về JSON: [{"nhom": ..., "cum_tu": ..., "vi_tri": ...}], mã thoát 1 nếu có phát hiện.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

# Mỗi nhóm: danh sách mẫu regex (không phân biệt hoa thường). Mẫu viết theo ngữ cảnh để tránh bắt nhầm
# "Việt Nam", "Hoàng Mai", "nam châm"...
MAU = {
    "tuổi": [
        r"\b(dưới|trên|từ|không quá|tối đa|tối thiểu)\s*\d{2}\s*tuổi",
        r"\bđộ tuổi\b", r"\btuổi\s*(từ|dưới|trên)?\s*\d{2}\s*[-–]\s*\d{2}", r"\bsinh (năm|từ năm|sau năm|trước năm)\b",
        r"\b(trẻ trung|còn trẻ|lớn tuổi|nhiều tuổi)\b", r"\bnăm sinh\b(?!\s*\(chỉ để định danh\))",
        r"\b(gen\s?z|thế hệ\s*(9x|2k|trẻ)|đội ngũ trẻ|môi trường trẻ|tuổi đời)\b",
    ],
    "giới tính": [
        r"\b(ưu tiên|chỉ tuyển|chỉ nhận|tuyển|cần|yêu cầu|là)\s+(nam|nữ)\b(?!\s*(bộ|phần|định|giới thiệu))",
        r"\b(nam|nữ)\s+(giới|dưới|trên|từ|ưu tiên|độc thân)\b", r"\bgiới tính\s*[:=]?\s*(nam|nữ)\b",
        r"\b(phái nam|phái nữ|nữ giới|nam giới)\b",
    ],
    "hôn nhân, gia đình": [
        r"\b(độc thân|chưa lập gia đình|đã lập gia đình|chưa có gia đình|đã có gia đình|chưa chồng|chưa vợ|có chồng|có vợ)\b",
        r"\btình trạng hôn nhân\b", r"\b(con nhỏ|có con|chưa có con)\b",
    ],
    "thai sản, sinh con": [
        r"\b(mang thai|có thai|có bầu|đang bầu|sinh con|sinh em bé|kế hoạch (sinh|có) con|nghỉ thai sản)\b",
    ],
    "quê quán, nơi sinh, dân tộc, tôn giáo": [
        r"\b(quê quán|quê ở|nguyên quán|nơi sinh|người miền|hộ khẩu (hà nội|tp|thành phố)|có hộ khẩu)\b",
        r"\b(dân tộc|tôn giáo|theo đạo|đảng viên|thành phần gia đình|lý lịch gia đình)\b",
    ],
    "ngoại hình, sức khoẻ không gắn việc": [
        r"\b(ngoại hình|ưa nhìn|xinh|đẹp trai|dễ thương|chiều cao|cân nặng|cao từ|nặng dưới)\b",
        r"\b(hiv|khuyết tật|bệnh nền|xét nghiệm)\b",
    ],
}

# Ngữ cảnh được phép: câu nói rõ KHÔNG dùng tiêu chí đó (ví dụ hướng dẫn "không dùng năm sinh, giới tính để chấm").
NGU_CANH_PHU_DINH = re.compile(r"\b(không (dùng|hỏi|chấm|xét|được|phân biệt|ghi|đưa)|cấm|tránh)\b[^.\n]{0,80}$", re.I)


def quet(van_ban: str) -> list[dict]:
    ra = []
    for nhom, mau in MAU.items():
        for m in mau:
            for kq in re.finditer(m, van_ban, flags=re.I):
                dau_cau = van_ban[max(0, kq.start() - 100): kq.start()]
                dau_cau = re.split(r"[.\n;!?]", dau_cau)[-1]
                if NGU_CANH_PHU_DINH.search(dau_cau):
                    continue
                ra.append({"nhom": nhom, "cum_tu": kq.group(0), "vi_tri": kq.start(),
                           "ngu_canh": van_ban[max(0, kq.start() - 40): kq.end() + 40].replace("\n", " ")})
    ra.sort(key=lambda x: x["vi_tri"])
    return ra


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[0] == "--tep":
        vb = Path(argv[1]).read_text(encoding="utf-8")
    else:
        vb = " ".join(argv)
    kq = quet(vb)
    print(json.dumps(kq, ensure_ascii=False, indent=1))
    return 1 if kq else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
