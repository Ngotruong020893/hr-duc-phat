"""Sửa 23/12/2026 theo phản biện độc lập: F03 (ĐÃ KHOÁ phải có bằng chứng, trạng thái ngoài thang bị từ chối), F11 (mã hạn ký mới)."""
import re
import subprocess
import sys
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[1]
M = GOC / "modules"
sys.path.insert(0, str(M))


def khoi(trang_thai: str, bang_chung: str = "") -> subprocess.CompletedProcess:
    a = [sys.executable, str(M / "ban_giao.py"), "khoi", "--skill", "SK23", "--stt", "1", "--viec", "Bảng công thử", "--phap-nhan", "MAY", "--ky", "2026-12",
         "--file", "a.xlsx", "--muc", "M2", "--trang-thai", trang_thai, "--nguon", "ca thử"]
    if bang_chung:
        a += ["--bang-chung", bang_chung]
    return subprocess.run(a, capture_output=True, text=True, encoding="utf-8", errors="replace", env={"PYTHONIOENCODING": "utf-8", "SYSTEMROOT": "C:/Windows"})


@pytest.mark.parametrize("tt", ["ĐÃ DUYỆT", "ĐÃ KHOÁ", " đã khoá "])
@pytest.mark.parametrize("bc", ["", "   "])
def test_duyet_khoa_phai_co_bang_chung(tt, bc):
    p = khoi(tt, bc)
    assert p.returncode != 0 and "bằng chứng" in p.stderr and "BÀN GIAO" not in p.stdout


@pytest.mark.parametrize("tt", ["ĐÃ DUYỆT", "ĐÃ KHOÁ"])
def test_co_bang_chung_thi_qua(tt):
    p = khoi(tt, "Biên bản ký 05/12/2026")
    assert p.returncode == 0 and f"· {tt}" in p.stdout


@pytest.mark.parametrize("tt", ["CHỜ DUYỆT LẠI", "CHƯA KHOÁ", "ĐÃ KHÓA", "ĐÃ CHỐT", "KHOÁ"])
def test_trang_thai_ngoai_thang(tt):
    p = khoi(tt, "có bằng chứng")
    assert p.returncode != 0 and "không có trong thang" in p.stderr


@pytest.mark.parametrize("tt", ["NHÁP", "ĐÃ SOÁT", "THAY THẾ", "HUỶ"])
def test_trang_thai_khong_can_bang_chung(tt):
    assert khoi(tt).returncode == 0


def test_khong_con_ma_ky_moi_cu():
    con = [str(p) for goc in (M, GOC.parent / "_SKILL_SRC") for d in ("*.py", "*.md") for p in goc.rglob(d) if "TS-HDLD-KYMOI" in p.read_text(encoding="utf-8", errors="replace")]
    assert con == []


def test_ma_trong_quet_han():
    assert len(re.findall("TS-HD-KYLAI", (M / "quet_han.py").read_text(encoding="utf-8"))) == 2
