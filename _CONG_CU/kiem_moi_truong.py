"""Kiểm môi trường làm việc của xưởng HR Đức Phát. Chạy ở đầu mỗi phiên.

Dùng (trong _CONG_CU):  uv run python kiem_moi_truong.py
Chỉ đọc, không sửa tệp nào (trừ thư mục thử D:\\HR_THU được tạo nếu chưa có).
Mã thoát 0 khi không có mục LỖI.
"""
from __future__ import annotations

import hashlib
import importlib
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

CONG_CU = Path(__file__).resolve().parent
GOC = CONG_CU.parent
SRC = GOC / "_SKILL_SRC"
# Thư mục có thể là của mình (My Drive) hoặc được chia sẻ (lối tắt, đổi chủ ngày 22/12/2026)
CHO_DRIVE = [os.environ.get("HR_DRIVE", ""), r"G:\My Drive\Quản Lý Nhân Sự",
             ]


def tim_drive(cho=CHO_DRIVE) -> Path:
    """Chỗ đầu tiên có Bộ Não HR/01_DU_LIEU_CHUAN; không chỗ nào có thì trả chỗ đầu tiên được khai."""
    ds = [Path(x) for x in cho if x]
    return next((p for p in ds if (p / "Bộ Não HR" / "01_DU_LIEU_CHUAN").is_dir()), ds[0])


DRIVE = tim_drive()
# 21 bảng đã nạp (xem _LAM_SACH/_DRIVE_IDS.json) = 17 bảng DLxx trong 01_DU_LIEU_CHUAN
# + 00_MUC_LUC + BAN_GIAO (DL34) + DL35 (Feedback loop) + DL36 (00_KHO_GOC)
BANG_CAN_CO = 17

ket: list[tuple[str, str, str]] = []  # (mức, mục, chi tiết)


def ghi(muc: str, ten: str, chi_tiet: str = "") -> None:
    ket.append((muc, ten, chi_tiet))


def chay(lenh: list[str], cwd: Path = CONG_CU, timeout: int = 300) -> subprocess.CompletedProcess:
    return subprocess.run(lenh, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)


def bam(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# 1. Thư viện Python
thieu = []
for m in ("openpyxl", "docx", "pypdf", "yaml", "pytest"):
    try:
        importlib.import_module(m)
    except ImportError:
        thieu.append(m)
if thieu:
    ghi("LỖI", "Thư viện Python", "thiếu " + ", ".join(thieu) + " → chạy: uv sync")
else:
    ghi("ĐẠT", "Thư viện Python", f"Python {sys.version.split()[0]}, đủ 5 thư viện")

# 2. Bộ thử module
p = chay([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider"])
dong = (p.stdout.strip().splitlines() or [""])[-1]
ghi("ĐẠT" if p.returncode == 0 else "LỖI", "Bộ thử module (_CONG_CU/tests)", dong)

# 3. Cấu trúc Skill (N1, N2)
p = chay([sys.executable, "kiem_skill.py", "--tat-ca"])
dat = len(re.findall(r"^ĐẠT", p.stdout, re.M))
tong = len(list(SRC.glob("hr-*/SKILL.md")))
ghi("ĐẠT" if p.returncode == 0 and dat == tong else "LỖI", "Cấu trúc Skill (kiem_skill)", f"{dat}/{tong} Skill đạt")

# 4. Gói zip có khớp mã nguồn mới nhất không
from dong_goi import MODULE  # noqa: E402

cu = []
for s in sorted(SRC.glob("hr-*")):
    z = SRC / "_GOI" / f"{s.name}.zip"
    if not z.exists():
        cu.append(f"{s.name} (chưa có gói)")
        continue
    tep = [f for f in s.rglob("*") if f.is_file() and "evals" not in f.parts and "__pycache__" not in f.parts]
    if tep and max(f.stat().st_mtime for f in tep) > z.stat().st_mtime:
        cu.append(f"{s.name} (nguồn sửa sau khi đóng gói)")
        continue
    for m in MODULE.get(s.name, []):
        ban = s / "scripts" / m
        if not ban.exists() or bam(ban) != bam(CONG_CU / "modules" / m):
            cu.append(f"{s.name} (module {m} đã đổi)")
            break
if cu:
    ghi("CẢNH BÁO", "Gói Skill (_SKILL_SRC/_GOI)", "cần đóng gói lại: " + "; ".join(cu) + " → uv run python dong_goi.py --tat-ca")
else:
    ghi("ĐẠT", "Gói Skill (_SKILL_SRC/_GOI)", f"{tong}/{tong} gói khớp mã nguồn")

# 5. Claude Code để chạy ca thử trên máy
from chay_thu import CC, WS  # noqa: E402

if CC.exists():
    p = chay([str(CC), "--version"], timeout=60)
    ghi("ĐẠT" if p.returncode == 0 else "LỖI", "Claude Code (chạy ca thử)", (p.stdout.strip() or p.stderr.strip())[:80])
else:
    ghi("LỖI", "Claude Code (chạy ca thử)", "không tìm thấy claude.exe → đặt biến HR_CLAUDE_EXE")
try:
    WS.mkdir(parents=True, exist_ok=True)
    ghi("ĐẠT", "Thư mục thử", str(WS))
except OSError as e:
    ghi("LỖI", "Thư mục thử", f"{WS}: {e}")

# 6. Google Drive trên máy (chỉ đọc)
chuan = DRIVE / "Bộ Não HR" / "01_DU_LIEU_CHUAN"
if not chuan.exists():
    ghi("LỖI", "Drive (ổ G:)", f"không thấy {chuan} → mở ứng dụng Google Drive trên máy")
else:
    bang = [f for f in chuan.rglob("*.gsheet") if f.stem != "00_MUC_LUC" and f.stem != "BAN_GIAO"]
    phu = {"00_MUC_LUC": chuan / "00_MUC_LUC.gsheet",
           "BAN_GIAO": chuan / "E_VAN_HANH" / "BAN_GIAO.gsheet",
           "DL35": DRIVE / "Feedback loop" / "DL35_FEEDBACK_LOOP.gsheet",
           "DL36": DRIVE / "Bộ Não HR" / "00_KHO_GOC" / "DL36_MUC_LUC_KHO_GOC.gsheet"}
    thieu_phu = [k for k, v in phu.items() if not v.exists()]
    du = len(bang) >= BANG_CAN_CO and not thieu_phu
    ghi("ĐẠT" if du else "CẢNH BÁO", "Bộ Não HR › bảng dữ liệu chuẩn",
        f"{len(bang) + len(phu) - len(thieu_phu)}/{BANG_CAN_CO + len(phu)} bảng"
        + (f"; thiếu {', '.join(thieu_phu)}" if thieu_phu else ""))
    for ten in ("00_KHO_GOC", "03_KET_QUA"):
        ghi("ĐẠT" if (DRIVE / "Bộ Não HR" / ten).exists() else "LỖI", f"Bộ Não HR › {ten}", "")
    fb = DRIVE / "Feedback loop"
    ghi("ĐẠT" if fb.exists() else "LỖI", "Feedback loop", f"{len(list(fb.iterdir())) if fb.exists() else 0} tệp")

# 7. Quy tắc xưởng: không đặt Skill HR vào .claude/skills của xưởng
sai = list((GOC / ".claude" / "skills").glob("hr-*")) if (GOC / ".claude" / "skills").exists() else []
ghi("LỖI" if sai else "ĐẠT", "Không có Skill HR trong .claude/skills của xưởng",
    ", ".join(x.name for x in sai))

# In kết quả
rong = max(len(t) for _, t, _ in ket)
print("KIỂM MÔI TRƯỜNG XƯỞNG HR ĐỨC PHÁT\n")
for muc, ten, ct in ket:
    print(f"{muc:<9} {ten:<{rong}}  {ct}")
loi = sum(1 for m, _, _ in ket if m == "LỖI")
canh = sum(1 for m, _, _ in ket if m == "CẢNH BÁO")
print(f"\nTổng: {len(ket)} mục, {loi} LỖI, {canh} CẢNH BÁO.")
sys.exit(1 if loi else 0)
