"""Kiểm cấu trúc một Skill trong _SKILL_SRC theo SKILL-BUILD-PLAN (N1, N2) và yêu cầu 15 nội dung (FROMDT).

Dùng: uv run python kiem_skill.py <thư mục skill> [<thư mục skill> ...]   (hoặc --tat-ca)
Mã thoát 0 khi mọi skill đạt.
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nguon_module import nguon  # noqa: E402

GOC = Path(__file__).resolve().parents[1]
SRC = GOC / "_SKILL_SRC"
MODULES = Path(__file__).resolve().parent / "modules"

# 15 nội dung bắt buộc (FROMDT mục 2): mỗi mục cần ít nhất một tiêu đề/cụm khớp trong SKILL.md + references/
NOI_DUNG = {
    "01 name, description": None,  # kiểm riêng
    "02 mục tiêu, người dùng": r"(?i)mục tiêu",
    "03 phạm vi, loại trừ, bàn giao": r"(?i)(không làm|phạm vi)",
    "04 đầu vào": r"(?i)đầu vào",
    "05 nguồn chuẩn": r"(?i)nguồn chuẩn|DL\d{2}",
    "06 công cụ, dự phòng": r"(?i)công cụ",
    "07 trình tự": r"(?i)quy trình|trình tự",
    "08 quy tắc nghiệp vụ": r"(?i)quy tắc",
    "09 dữ liệu thiếu, sai, trùng, mâu thuẫn": r"(?i)(thiếu|mâu thuẫn|xung đột)",
    "10 đầu ra": r"(?i)đầu ra",
    "11 tiêu chí hoàn thành": r"(?i)tiêu chí hoàn thành",
    "12 tự kiểm": r"(?i)tự kiểm",
    "13 điều kiện dừng, thẩm quyền": r"(?i)(điều kiện dừng|dừng)",
    "14 phản hồi, bài học": r"(?i)(phản hồi|bài học)",
    "15 kiểm thử": None,  # kiểm thư mục evals
}
RE_CCCD = re.compile(r"(?<!\d)0\d{11}(?!\d)")
RE_TIEN = re.compile(r"(?<![\d.])\d{1,3}(?:\.\d{3}){2,}(?![\d.])")  # 5.700.000
RE_TEN = re.compile(r"\b(Nguyễn|Trần|Lê|Phạm|Hoàng|Huỳnh|Vũ|Võ|Đặng|Bùi|Đỗ|Ngô|Dương|Phùng|Đinh)\s+[A-ZĐ][a-zà-ỹ]+\s+[A-ZĐ][a-zà-ỹ]+")


def doc_frontmatter(t: str):
    m = re.match(r"^---\n(.*?)\n---\n", t, re.S)
    if not m:
        return None, t
    try:
        return yaml.safe_load(m.group(1)), t[m.end():]
    except yaml.YAMLError:
        return None, t


def kiem(thu_muc: Path) -> list[str]:
    loi = []
    sk = thu_muc / "SKILL.md"
    if not sk.exists():
        return ["Thiếu SKILL.md"]
    t = sk.read_text(encoding="utf-8")
    fm, than = doc_frontmatter(t)
    if not fm:
        return ["YAML frontmatter không hợp lệ"]
    if fm.get("name") != thu_muc.name:
        loi.append(f"name '{fm.get('name')}' khác tên thư mục '{thu_muc.name}'")
    mo_ta = str(fm.get("description", ""))
    if not mo_ta:
        loi.append("Thiếu description")
    if len(mo_ta) > 250:
        loi.append(f"description {len(mo_ta)} ký tự (> 250, N1)")
    if "Dùng khi" not in mo_ta or "Không dùng" not in mo_ta:
        loi.append("description thiếu 'Dùng khi' hoặc 'Không dùng khi' (N1)")
    so_dong = len(t.splitlines())
    if so_dong > 150:
        loi.append(f"SKILL.md {so_dong} dòng (> 150, N1)")
    if not re.search(r"^# .+ · v\d+\.\d+ · \d{2}/\d{2}/\d{4}", than, re.M):
        loi.append("Dòng tiêu đề phải có dạng '# Tên · vX.Y · dd/mm/yyyy'")
    if not (thu_muc / "BAI-HOC.md").exists():
        loi.append("Thiếu BAI-HOC.md")
    # tự học bắt buộc (24/12/2026): đọc bài có hiệu lực lúc đầu, rút kinh nghiệm lúc cuối
    if thu_muc.name != "hr-rut-kinh-nghiem" and not re.search(r"ĐÃ KIỂM CHỨNG hoặc ĐÃ DUYỆT.*\n?.*nguyên tắc 14 của hướng dẫn Project", t):
        loi.append("Thiếu cơ chế tự học: đọc bài học ĐÃ KIỂM CHỨNG hoặc ĐÃ DUYỆT và rút kinh nghiệm theo nguyên tắc 14")
    # tệp được nhắc tới phải tồn tại
    for ref in set(re.findall(r"(references/[\w\-.]+\.md|scripts/[\w\-.]+\.py|assets/[\w\-.]+)", t)):
        if not (thu_muc / ref).exists():
            loi.append(f"SKILL.md nhắc tới '{ref}' nhưng không có tệp")
    van_ban = t
    for r in sorted((thu_muc / "references").glob("*.md")):
        rt = r.read_text(encoding="utf-8")
        van_ban += "\n" + rt
        if len(rt.splitlines()) > 200:
            loi.append(f"{r.name}: > 200 dòng")
        for ref in set(re.findall(r"(references/[\w\-.]+\.md|scripts/[\w\-.]+\.py)", rt)):
            if not (thu_muc / ref).exists():
                loi.append(f"{r.name} nhắc tới '{ref}' nhưng không có tệp")
    # N2: không chứa dữ liệu thật
    for ten, re_ in (("số dạng CCCD", RE_CCCD), ("số tiền cụ thể", RE_TIEN), ("họ tên người", RE_TEN)):
        for m in re_.finditer(van_ban):
            loi.append(f"N2: có {ten} '{m.group(0)}' trong SKILL.md/references (chỉ ghi mã tham chiếu)")
    # 15 nội dung
    for muc, mau in NOI_DUNG.items():
        if mau and not re.search(mau, van_ban):
            loi.append(f"Thiếu nội dung bắt buộc: {muc}")
    # module trong scripts/ phải trùng bản gốc _CONG_CU
    for s in (thu_muc / "scripts").glob("*.py"):
        goc = nguon(thu_muc.name, s.name)
        if goc.exists() and hashlib.sha256(goc.read_bytes()).digest() != hashlib.sha256(s.read_bytes()).digest():
            loi.append(f"scripts/{s.name} lệch bản gốc _CONG_CU/modules (chạy dong_goi.py, không sửa tay)")
    # kiểm thử: ít nhất 5 ca (3 nghiệm thu + 2 ranh giới), mỗi ca đủ tệp
    ca = [p for p in (thu_muc / "evals").glob("*") if p.is_dir()] if (thu_muc / "evals").exists() else []
    if len(ca) < 5:
        loi.append(f"evals/ có {len(ca)} ca (cần ≥ 5: thường, thiếu dữ liệu, phải từ chối, 2 ranh giới)")
    for c in ca:
        for f in ("prompt.md", "case.yaml"):
            if not (c / f).exists():
                loi.append(f"evals/{c.name}: thiếu {f}")
        if not list((c / "graders").glob("*.md")):
            loi.append(f"evals/{c.name}: thiếu graders/")
    return loi


def main(argv) -> int:
    ds = sorted(p for g in ("hr-*", "loc-cv-*") for p in SRC.glob(g) if p.is_dir()) if argv == ["--tat-ca"] else [Path(a) for a in argv]
    tong = 0
    for d in ds:
        loi = kiem(d)
        tong += len(loi)
        print(f"{'ĐẠT ' if not loi else 'LỖI '} {d.name}")
        for x in loi:
            print("   -", x)
    return 1 if tong else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
