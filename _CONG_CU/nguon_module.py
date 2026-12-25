"""Skill nào lấy module dùng chung từ đâu.

Ba module trong modules_cho_duyet/ (van_ban, doi_soat, quet_han) là bản sửa ngày 22/12/2026, đang chờ HCNS duyệt cho 23 Skill cũ.
30 Skill xây ngày 23/12/2026 dùng ngay bản sửa; 23 Skill cũ giữ bản trong modules/ tới khi duyệt.
Khi duyệt: chép các tệp của modules_cho_duyet/ vào modules/, bỏ thư mục modules_cho_duyet/, chạy dong_goi.py --chi-chep --tat-ca. Không cần sửa mã.
"""
from pathlib import Path

GOC = Path(__file__).resolve().parent
MODULES, CHO_DUYET = GOC / "modules", GOC / "modules_cho_duyet"
XAY_23_12 = set("""hr-soat-truoc-ky hr-bao-cao-bgd hr-hoach-dinh-nhan-su hr-quan-ly-ho-so hr-nop-bao-cao hr-soan-hop-dong hr-dieu-chuyen-nhan-su
hr-xu-ly-nghi-viec hr-chot-cong-phep hr-xay-kpi hr-ra-soat-kpi hr-danh-gia-nam hr-tinh-luong hr-tinh-thuong-phuc-loi hr-tinh-bao-hiem hr-tinh-thue-tncn
hr-xay-thang-luong hr-mo-phong-quy-luong hr-lap-ke-hoach-dao-tao hr-to-chuc-khoa-hoc hr-cai-thien-hieu-suat hr-ban-hanh-quy-che hr-giai-quyet-khieu-nai
hr-xu-ly-ky-luat hr-quan-ly-an-toan hr-soan-van-ban hr-quan-ly-van-thu hr-quan-ly-hanh-chinh hr-giai-dap-nhan-vien hr-truyen-thong-noi-bo""".split())


def nguon(skill: str, tep: str) -> Path:
    moi = CHO_DUYET / tep
    return moi if skill in XAY_23_12 and moi.exists() else MODULES / tep
