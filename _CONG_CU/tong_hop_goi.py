"""Tổng hợp mọi Skill của dự án thành một thư mục để HCNS tải lên claude.ai.

Việc: đóng gói lại từng Skill bằng dong_goi.py (hr-* và loc-cv-*), kiểm từng gói theo quy định tải lên của claude.ai
(thư mục gốc trùng tên Skill, có SKILL.md, name chỉ chữ thường, số, gạch nối, tối đa 64 ký tự; description có, tối đa
1024 ký tự, không có thẻ XML; không có evals/), chép vào thư mục tải lên và lập bảng kê DANH_SACH_GOI.md.

Dùng: uv run python tong_hop_goi.py [--ra <thư mục>]   (mặc định D:\\HR Đức Phát\\_TAI_LEN_CLAUDE_AI)
"""
from __future__ import annotations

import hashlib
import re
import shutil
import sys
import zipfile
from datetime import datetime
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).parent))
from dong_goi import goi  # noqa: E402
from kiem_skill import GOC, SRC  # noqa: E402

THU_TU = [  # thứ tự tải đề xuất: nền trước, rồi chuỗi tuyển dụng, rồi lương, rồi việc hằng ngày
    "hr-tra-cuu-du-kien", "hr-kiem-phap-ly", "hr-quet-han", "hr-rut-kinh-nghiem", "hr-bao-ve-du-lieu",
    "hr-xay-jd", "hr-lap-tieu-chi-tuyen", "hr-tim-ung-vien", "hr-sang-loc-ung-vien", "loc-cv-sale-may-ha-noi",
    "loc-cv-ke-toan-may-ha-noi", "hr-to-chuc-phong-van", "hr-moi-nhan-viec", "hr-don-nhan-vien-moi",
    "hr-theo-doi-thu-viec", "hr-doi-soat-luong", "hr-dieu-phoi-viec", "hr-ho-tro-quan-ly", "hr-quan-ly-tai-san",
    "hr-to-chuc-su-kien", "hr-chuan-bi-thanh-tra",
    "hr-xu-ly-tai-nan", "hr-quan-ly-lao-dong-dac-thu", "hr-doi-thoai-lao-dong", "hr-khao-sat-gan-ket",
]


def kiem_goi(p: Path, ten: str) -> tuple[list[str], dict]:
    loi = []
    with zipfile.ZipFile(p) as z:
        ds = z.namelist()
        goc = {n.split("/")[0] for n in ds}
        if goc != {ten}:
            loi.append(f"thư mục gốc {sorted(goc)} khác tên Skill")
        if f"{ten}/SKILL.md" not in ds:
            return loi + ["thiếu SKILL.md"], {}
        if any("/evals/" in n or "/tests/" in n for n in ds):
            loi.append("gói còn evals/ hoặc tests/")
        b = z.read(f"{ten}/SKILL.md")
        if b"\r\n" in b:
            loi.append("SKILL.md xuống dòng kiểu Windows (CRLF): chuẩn hoá về LF")
        t = b.decode("utf-8").replace("\r\n", "\n")
    m = re.match(r"^---\n(.*?)\n---\n", t, re.S)
    fm = yaml.safe_load(m.group(1)) if m else {}
    if fm.get("name") != ten or not re.fullmatch(r"[a-z0-9-]{1,64}", ten):
        loi.append("name không hợp lệ hoặc khác tên thư mục")
    mo_ta = str(fm.get("description", ""))
    if not mo_ta or len(mo_ta) > 1024 or re.search(r"<[^>]+>", mo_ta):
        loi.append("description trống, quá 1024 ký tự hoặc có thẻ XML")
    pb = re.search(r"· (v\d+\.\d+) · (\d{2}/\d{2}/\d{4})", t)
    return loi, {"mo_ta": mo_ta, "phien_ban": pb.group(1) if pb else "?", "ngay": pb.group(2) if pb else "?",
                 "so_tep": len([n for n in ds if not n.endswith("/")])}


def main(argv) -> int:
    ra = Path(argv[argv.index("--ra") + 1]) if "--ra" in argv else GOC / "_TAI_LEN_CLAUDE_AI"
    co = sorted(p.name for p in SRC.iterdir() if p.is_dir() and (p.name.startswith("hr-") or p.name.startswith("loc-cv-")))
    thieu = [x for x in co if x not in THU_TU]
    ds = [x for x in THU_TU if x in co] + thieu
    if ra.exists():
        shutil.rmtree(ra)
    ra.mkdir(parents=True)
    dong, loi_tong = [], 0
    for i, ten in enumerate(ds, 1):
        p = goi(ten)
        loi, tt = kiem_goi(p, ten)
        loi_tong += len(loi)
        dich = ra / f"{i:02d}_{ten}.zip"
        shutil.copyfile(p, dich)
        dong.append(f"| {i} | `{ten}` | {tt.get('phien_ban')} ({tt.get('ngay')}) | {dich.name} | {round(dich.stat().st_size / 1024)} KB | "
                    f"{hashlib.sha256(dich.read_bytes()).hexdigest()[:12]} | {'ĐẠT' if not loi else 'LỖI: ' + '; '.join(loi)} |")
        print(f"{'ĐẠT' if not loi else 'LỖI'} {dich.name}", *loi)
    (ra / "DANH_SACH_GOI.md").write_text(
        f"# Danh sách gói Skill để tải lên claude.ai\n\nLập lúc {datetime.now():%d/%m/%Y %H:%M} bằng `_CONG_CU/tong_hop_goi.py`. "
        f"{len(ds)} gói; kiểm định dạng tải lên: {'tất cả ĐẠT' if not loi_tong else f'{loi_tong} lỗi'}.\n\n"
        "| STT | Skill | Phiên bản | Tệp | Cỡ | Mã băm (12 ký tự) | Kiểm gói |\n|---|---|---|---|---|---|---|\n" + "\n".join(dong) + "\n",
        encoding="utf-8")
    hd = Path(__file__).parent / "huong_dan_tai_len.md"
    if hd.exists():
        shutil.copyfile(hd, ra / "HUONG_DAN_TAI_LEN.md")
    print("Thư mục tải lên:", ra)
    return 1 if loi_tong else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
