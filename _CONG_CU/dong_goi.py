"""Đóng gói Skill để tải lên claude.ai: chép đúng module Skill gọi vào scripts/, kiểm, nén zip (bỏ evals/, tests/).

Dùng: uv run python dong_goi.py <tên-skill> [...]   hoặc   --tat-ca
Ra: _SKILL_SRC/_GOI/<tên-skill>.zip (thư mục skill nằm ở gốc zip)
"""
from __future__ import annotations

import shutil
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from kiem_skill import SRC, MODULES, kiem  # noqa: E402
from nguon_module import nguon  # noqa: E402

# Skill nào dùng module nào (một nguồn mã: _CONG_CU/modules)
MODULE = {
    "hr-lap-tieu-chi-tuyen": ["kiem_phieu_cham.py", "tu_cam.py", "ban_giao.py", "van_ban.py"],
    "hr-sang-loc-ung-vien": ["cau_hinh_dot.py", "tiep_nhan.py", "trich_dan.py", "kinh_nghiem.py", "ban_giao_so_van.py",
                             "ngay_lam_viec.py", "tu_cam.py", "van_ban.py", "ban_giao.py", "bang_theo_mau.py"],
    "hr-to-chuc-phong-van": ["tong_hop_pv.py", "tu_cam.py", "ban_giao.py", "van_ban.py"],
    "hr-tim-ung-vien": ["kiem_tin_tuyen.py", "tu_cam.py", "ban_giao.py"],
    "hr-don-nhan-vien-moi": ["ban_giao.py", "van_ban.py"],
    "hr-theo-doi-thu-viec": ["lich_thu_viec.py", "ngay_lam_viec.py", "tham_so.py", "ban_giao.py", "van_ban.py"],
    "hr-moi-nhan-viec": ["kiem_thu_moi.py", "ngay_lam_viec.py", "tham_so.py", "ban_giao.py", "van_ban.py", "tu_cam.py"],
    "hr-xay-jd": ["kiem_jd.py", "tu_cam.py", "ban_giao.py", "van_ban.py"],
    "hr-rut-kinh-nghiem": ["an_danh.py"],
    "hr-kiem-phap-ly": ["quet_phap_ly.py", "tham_so.py", "tu_cam.py", "ban_giao.py", "van_ban.py"],
    "hr-doi-soat-luong": ["doi_soat.py", "ban_giao.py"],
    "hr-tra-cuu-du-kien": ["tra_du_kien.py", "ban_giao.py"],
    "hr-quet-han": ["quet_han.py", "ngay_lam_viec.py", "ban_giao.py"],
    "loc-cv-sale-may-ha-noi": ["dl11_sang_bieu_mau.py", "bieu_mau.py"],
    "loc-cv-ke-toan-may-ha-noi": ["dl11_sang_bieu_mau.py", "bieu_mau.py"],
    "hr-bao-ve-du-lieu": ["bao_ve_du_lieu.py", "che_danh.py", "an_danh.py", "ngay_lam_viec.py", "ban_giao.py", "van_ban.py"],
    "hr-dieu-phoi-viec": ["so_viec.py", "quet_han.py", "ngay_lam_viec.py", "ban_giao.py"],
    "hr-ho-tro-quan-ly": ["ban_giao.py"],
    "hr-chuan-bi-thanh-tra": ["tu_kiem_tra.py", "quet_han.py", "ngay_lam_viec.py", "ban_giao.py", "van_ban.py"],
    "hr-quan-ly-tai-san": ["so_tai_san.py", "quet_han.py", "ngay_lam_viec.py", "ban_giao.py", "van_ban.py"],
    "hr-to-chuc-su-kien": ["su_kien.py", "trich_dan.py", "quet_han.py", "ngay_lam_viec.py", "ban_giao.py", "van_ban.py"],
    "hr-doi-thoai-lao-dong": ["lich_doi_thoai.py", "ngay_lam_viec.py", "tham_so.py", "ban_giao.py", "van_ban.py"],
    "hr-quan-ly-lao-dong-dac-thu": ["moc_dac_thu.py", "ngay_lam_viec.py", "tham_so.py", "ban_giao.py", "van_ban.py"],
    "hr-xu-ly-tai-nan": ["moc_tai_nan.py", "ngay_lam_viec.py", "tham_so.py", "ban_giao.py", "van_ban.py"],
    "hr-khao-sat-gan-ket": ["khao_sat.py", "che_danh.py", "an_danh.py", "ban_giao.py", "van_ban.py"],
    # 30 Skill xây 23/12/2026
    "hr-quan-ly-ho-so": ["ban_giao.py", "doi_soat.py"],
    "hr-quan-ly-van-thu": ["ban_giao.py", "ngay_lam_viec.py", "quet_han.py"],
    "hr-soat-truoc-ky": ["ban_giao.py", "doi_soat.py"],
    "hr-soan-van-ban": ["ban_giao.py", "van_ban.py"],
    "hr-ban-hanh-quy-che": ["ban_giao.py", "ngay_lam_viec.py", "tham_so.py", "van_ban.py"],
    "hr-truyen-thong-noi-bo": ["ban_giao.py"],
    "hr-soan-hop-dong": ["ban_giao.py", "ngay_lam_viec.py", "tham_so.py", "van_ban.py"],
    "hr-dieu-chuyen-nhan-su": ["ban_giao.py", "ngay_lam_viec.py", "tham_so.py", "van_ban.py"],
    "hr-xu-ly-nghi-viec": ["ban_giao.py", "ngay_lam_viec.py", "so_tien.py", "tham_so.py", "tro_cap.py", "van_ban.py"],
    "hr-chot-cong-phep": ["ban_giao.py", "cong.py", "ngay_lam_viec.py", "so_tien.py", "tham_so.py"],
    "hr-tinh-luong": ["ban_giao.py", "bhxh.py", "luong.py", "ngay_lam_viec.py", "so_tien.py", "tham_so.py", "thue_tncn.py"],
    "hr-tinh-thuong-phuc-loi": ["ban_giao.py", "bhxh.py", "ngay_lam_viec.py", "quy_luong.py", "so_tien.py", "tham_so.py", "thang_luong.py", "van_ban.py"],
    "hr-tinh-bao-hiem": ["ban_giao.py", "bhxh.py", "ngay_lam_viec.py", "so_tien.py", "tham_so.py"],
    "hr-tinh-thue-tncn": ["ban_giao.py", "ngay_lam_viec.py", "so_tien.py", "tham_so.py", "thue_tncn.py"],
    "hr-xay-kpi": ["ban_giao.py", "kpi.py", "ngay_lam_viec.py", "so_tien.py", "tham_so.py"],
    "hr-ra-soat-kpi": ["ban_giao.py", "kpi.py", "ngay_lam_viec.py", "so_tien.py", "tham_so.py"],
    "hr-xay-thang-luong": ["ban_giao.py", "ngay_lam_viec.py", "so_tien.py", "tham_so.py", "thang_luong.py", "van_ban.py"],
    "hr-mo-phong-quy-luong": ["ban_giao.py", "bhxh.py", "ngay_lam_viec.py", "quy_luong.py", "so_tien.py", "tham_so.py", "thang_luong.py"],
    "hr-bao-cao-bgd": ["ban_giao.py", "van_ban.py"],
    "hr-nop-bao-cao": ["ban_giao.py", "ngay_lam_viec.py", "quet_han.py", "tham_so.py", "van_ban.py"],
    "hr-giai-quyet-khieu-nai": ["ban_giao.py", "ngay_lam_viec.py", "tham_so.py", "van_ban.py"],
    "hr-quan-ly-an-toan": ["ban_giao.py", "ngay_lam_viec.py", "quet_han.py", "tham_so.py", "van_ban.py"],
    "hr-quan-ly-hanh-chinh": ["ban_giao.py", "doi_soat.py", "ngay_lam_viec.py", "quet_han.py"],
    "hr-hoach-dinh-nhan-su": ["ban_giao.py", "van_ban.py"],
    "hr-danh-gia-nam": ["ban_giao.py", "van_ban.py"],
    "hr-lap-ke-hoach-dao-tao": ["ban_giao.py"],
    "hr-to-chuc-khoa-hoc": ["ban_giao.py", "van_ban.py"],
    "hr-cai-thien-hieu-suat": ["ban_giao.py", "ngay_lam_viec.py", "van_ban.py"],
    "hr-xu-ly-ky-luat": ["ban_giao.py", "ngay_lam_viec.py", "tham_so.py", "van_ban.py"],
    "hr-giai-dap-nhan-vien": ["ban_giao.py"],
}
BO_QUA = {"evals", "tests", "__pycache__"}


def chep_module(ten: str) -> None:
    d = SRC / ten / "scripts"
    ds = MODULE.get(ten, [])
    if not ds:
        return
    d.mkdir(exist_ok=True)
    for f in ds:
        shutil.copyfile(nguon(ten, f), d / f)
    # gỡ bản chép cũ của module dùng chung mà Skill không còn dùng (chỉ tệp trùng tên với _CONG_CU/modules)
    for cu in d.glob("*.py"):
        if cu.name not in ds and (MODULES / cu.name).exists():
            cu.unlink()


def goi(ten: str) -> Path:
    thu_muc = SRC / ten
    chep_module(ten)
    loi = kiem(thu_muc)
    if loi:
        raise SystemExit(f"{ten}: chưa đạt kiem_skill, không đóng gói:\n  - " + "\n  - ".join(loi))
    ra = SRC / "_GOI" / f"{ten}.zip"
    ra.parent.mkdir(exist_ok=True)
    with zipfile.ZipFile(ra, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(thu_muc.rglob("*")):
            rel = p.relative_to(thu_muc)
            if p.is_dir() or rel.parts[0] in BO_QUA or "__pycache__" in rel.parts:
                continue
            # ngày giờ cố định để mã băm của gói chỉ đổi khi nội dung đổi
            tt = zipfile.ZipInfo((Path(ten) / rel).as_posix(), date_time=(2026, 1, 1, 0, 0, 0))
            tt.compress_type, tt.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            z.writestr(tt, p.read_bytes())
    return ra


def main(argv) -> int:
    co = {a for a in argv if a.startswith("--")}
    ds = [a for a in argv if not a.startswith("--")]
    if "--tat-ca" in co:
        ds = sorted(p.name for p in SRC.glob("hr-*") if p.is_dir())
    for ten in ds:
        if "--chi-chep" in co:
            chep_module(ten)
            continue
        print("Đã đóng gói:", goi(ten))
    return 0


if __name__ == "__main__":
    sys.exit(main([a for a in sys.argv[1:]]))
