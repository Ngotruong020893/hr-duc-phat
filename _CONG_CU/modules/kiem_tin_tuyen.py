"""Skill 14 hr-tim-ung-vien: soát tin tuyển dụng trước khi đăng theo phiếu rà soát 10 điểm (mẫu BM01-TD, DL03).

Kiểm tự động được: 6 nhóm cụm từ phân biệt đối xử (tu_cam.py); đòi bản chính giấy tờ; đòi đặt cọc, phí;
có mức hoặc khoảng lương; có thời gian thử việc; có câu miễn phí tuyển dụng; đủ mục bắt buộc của tin;
cụm từ hứa hẹn cần người xác nhận (công ty có thật sự áp dụng không).
Không thay người duyệt đăng tin. Căn cứ pháp lý của từng điểm phải tra lại (DL06, Skill 04).

Dùng: python kiem_tin_tuyen.py <tin.md|txt>   → JSON; mã thoát 0 đạt 10/10, 2 chưa đạt.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tu_cam import quet  # noqa: E402

MUC_BAT_BUOC = {
    "vị trí": r"(?i)vị trí|chức danh|tuyển dụng\s*[:：]",
    "nơi làm việc": r"(?i)(địa điểm|nơi làm|làm việc tại|địa chỉ)",
    "mô tả công việc": r"(?i)(mô tả công việc|công việc chính|nhiệm vụ)",
    "yêu cầu": r"(?i)(yêu cầu|điều kiện)",
    "thời giờ làm việc": r"(?i)(thời gian làm việc|giờ làm|thời giờ làm việc|ca làm|thứ 2|thứ hai)",
    "cách nộp, hạn nộp": r"(?i)(cách (thức )?nộp|nộp hồ sơ|gửi cv|hạn (nhận|nộp))",
}
HUA_HEN = r"(?i)(cam kết thu nhập|thu nhập không giới hạn|lương khủng|đảm bảo (thu nhập|lương)|thăng tiến nhanh|chắc chắn|100% được)"


SO_TU_TOI_DA = 800        # quy ước soạn tin (không phải luật): tin dài hơn nên rút gọn
SO_YEU_CAU_TOI_DA = 7     # quy ước soạn tin: quá nhiều yêu cầu bắt buộc làm ứng viên phù hợp ngại nộp


def canh_bao_gon(tin: str) -> list[str]:
    """Cảnh báo về độ gọn của tin; KHÔNG trừ điểm 10 điểm soát, HCNS quyết có rút gọn không."""
    cb = []
    so_tu = len(re.findall(r"\w+", tin))
    if so_tu > SO_TU_TOI_DA:
        cb.append(f"Tin dài {so_tu} từ (quy ước nên dưới {SO_TU_TOI_DA}): cân nhắc rút gọn")
    m = re.search(r"(?is)(yêu cầu|điều kiện)[^\n]*\n(.*?)(\n\s*\n|\n#|\Z)", tin)
    if m:
        dong = [x for x in m.group(2).splitlines() if re.match(r"\s*([-*•+]|\d+[.)])\s+", x)]
        if len(dong) > SO_YEU_CAU_TOI_DA:
            cb.append(f"Mục yêu cầu có {len(dong)} dòng (quy ước nên không quá {SO_YEU_CAU_TOI_DA}): chỉ giữ điều kiện tối thiểu DL11, còn lại ghi 'là lợi thế'")
    if re.search(r"(?i)(tốt nghiệp|bằng)\s+(đại học|cao đẳng)", tin) and not re.search(r"(?i)tương đương", tin):
        cb.append("Có yêu cầu bằng cấp nhưng không có 'hoặc kinh nghiệm tương đương': kiểm DL11 có bắt buộc bằng cấp không")
    return cb


def kiem(tin: str) -> dict:
    nhom = {x["nhom"] for x in quet(tin)}
    diem = [
        ("1 Không nêu giới tính", "giới tính" not in nhom),
        ("2 Không giới hạn độ tuổi", "tuổi" not in nhom),
        ("3 Không nêu hôn nhân, thai sản, con nhỏ", not ({"hôn nhân, gia đình", "thai sản, sinh con"} & nhom)),
        ("4 Không nêu quê quán, dân tộc, tôn giáo", "quê quán, nơi sinh, dân tộc, tôn giáo" not in nhom),
        ("5 Không loại trừ người khuyết tật, nhiễm HIV", not re.search(r"(?i)(không nhận|loại|không tuyển)[^.\n]{0,30}(khuyết tật|hiv)", tin)),
        ("6 Không nêu ngoại hình, chiều cao, cân nặng", "ngoại hình, sức khoẻ không gắn việc" not in nhom),
        ("7 Không đòi bản chính giấy tờ", not re.search(r"(?i)(nộp|giữ)\s+(bản chính|bản gốc)", tin)),
        ("8 Không đòi đặt cọc, ký quỹ, nộp tiền", not re.search(r"(?i)(đặt cọc|ký quỹ|phí hồ sơ|lệ phí|nộp tiền|phí đào tạo)", tin)),
        ("9 Có mức hoặc khoảng lương và thời gian thử việc",
         bool(re.search(r"(?i)\d[\d.,]*\s*(–|-|đến)?\s*\d*[\d.,]*\s*(triệu|tr\b|đồng|vnđ)", tin)) and bool(re.search(r"(?i)thử việc", tin))),
        ("10 Có câu miễn phí tuyển dụng", bool(re.search(r"(?i)không (phải )?(trả|nộp|thu) (bất kỳ )?(khoản )?(chi )?phí", tin))),
    ]
    thieu = [k for k, m in MUC_BAT_BUOC.items() if not re.search(m, tin)]
    hua = sorted({m.group(0) for m in re.finditer(HUA_HEN, tin)})
    return {
        "canh_bao_gon_tin": canh_bao_gon(tin),
        "diem_dat": sum(1 for _, ok in diem if ok), "tren": 10,
        "chi_tiet": [{"muc": k, "dat": ok} for k, ok in diem],
        "phat_hien_phan_biet": quet(tin),
        "muc_bat_buoc_thieu": thieu,
        "cum_hua_hen_can_xac_nhan": hua,
    }


def main(argv) -> int:
    if not argv:
        raise SystemExit(__doc__)
    kq = kiem(Path(argv[0]).read_text(encoding="utf-8"))
    print(json.dumps(kq, ensure_ascii=False, indent=1))
    return 0 if kq["diem_dat"] == 10 and not kq["muc_bat_buoc_thieu"] and not kq["cum_hua_hen_can_xac_nhan"] else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
