"""Nén cả dự án (và bộ nhớ Claude Code của dự án) thành MỘT tệp .zip để chuyển sang máy khác.

Dùng:  uv run python nen_chuyen_may.py [--ra <đường-dẫn.zip>]
Mặc định tệp ra nằm NGOÀI thư mục dự án: <thư mục cha>\\HR_Duc_Phat_chuyen_may.zip

Bỏ qua: .venv (không chuyển được giữa máy), __pycache__, .pytest_cache.
Thêm vào gói (thư mục _CLAUDE_MAY_CU trong tệp zip):
  - memory của dự án này trong ~/.claude/projects/<tên>/memory
  - ~/.claude/CLAUDE.md (hướng dẫn chung)
Không đụng vào nguồn: chỉ đọc, rồi ghi một tệp zip mới.
CẢNH BÁO: gói chứa dữ liệu nhân sự mức mật (M3). Chỉ cất ở nơi riêng tư.
"""
import argparse
import re
import sys
import zipfile
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]  # _CONG_CU -> thư mục dự án
BO_QUA = {".venv", "__pycache__", ".pytest_cache"}
THU_MUC_CLAUDE = "_CLAUDE_MAY_CU"


def tep_trong(goc: Path):
    for p in sorted(goc.rglob("*")):
        if p.is_file() and not (set(p.relative_to(goc).parts) & BO_QUA):
            yield p


def ten_bo_nho(goc: Path) -> str:
    # Claude Code đặt tên thư mục bộ nhớ bằng đường dẫn, mọi ký tự ngoài a-z, A-Z, 0-9 thành "-"
    return re.sub(r"[^A-Za-z0-9]", "-", str(goc))


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ra", type=Path, default=GOC.parent / "HR_Duc_Phat_chuyen_may.zip")
    ra = ap.parse_args().ra.resolve()
    if GOC in ra.parents:
        print("LỖI: tệp ra không được nằm trong thư mục dự án.")
        return 2

    muc = []  # (đường dẫn thật, tên trong zip)
    for p in tep_trong(GOC):
        muc.append((p, f"{GOC.name}/{p.relative_to(GOC).as_posix()}"))
    n_du_an = len(muc)

    claude = Path.home() / ".claude"
    bo_nho = claude / "projects" / ten_bo_nho(GOC) / "memory"
    n_nho = 0
    if bo_nho.is_dir():
        for p in sorted(bo_nho.rglob("*")):
            if p.is_file():
                muc.append((p, f"{THU_MUC_CLAUDE}/memory/{p.relative_to(bo_nho).as_posix()}"))
                n_nho += 1
    else:
        print(f"Không thấy bộ nhớ Claude tại {bo_nho} (bỏ qua).")
    chung = claude / "CLAUDE.md"
    if chung.is_file():
        muc.append((chung, f"{THU_MUC_CLAUDE}/CLAUDE.md"))

    bo_sot = []
    ra.parent.mkdir(parents=True, exist_ok=True)
    da_ghi = 0
    with zipfile.ZipFile(ra, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for p, ten in muc:
            try:
                z.write(p, ten)
                da_ghi += 1
            except OSError as e:
                bo_sot.append((str(p), str(e)))

    with zipfile.ZipFile(ra) as z:
        hong = z.testzip()
        so_muc = len(z.namelist())

    print(f"Đã ghi: {ra}")
    print(f"Dung lượng: {ra.stat().st_size / 1048576:.1f} MB")
    print(f"Tệp dự án: {n_du_an}; tệp bộ nhớ Claude: {n_nho}; CLAUDE.md chung: {'có' if chung.is_file() else 'không'}")
    print(f"Đã nén: {da_ghi}/{len(muc)}; kiểm lại trong zip: {so_muc} mục; tệp hỏng: {hong or 'không'}")
    for t, e in bo_sot:
        print(f"BỎ SÓT: {t} ({e})")
    return 1 if (bo_sot or hong) else 0


if __name__ == "__main__":
    sys.exit(main())
