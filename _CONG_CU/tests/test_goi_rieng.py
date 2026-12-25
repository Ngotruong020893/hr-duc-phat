"""Gói riêng: đóng, khôi phục, chạy lại không trùng, không ghi đè, sai khóa, gói hỏng."""
import json
import subprocess
import sys
from pathlib import Path

CC = Path(__file__).resolve().parents[1] / "goi_rieng.py"


def chay(*a):
    p = subprocess.run([sys.executable, "-B", str(CC), *map(str, a)], capture_output=True, text=True, encoding="utf-8")
    return p.returncode, p.stdout + p.stderr


def test_vong_doi_goi(tmp_path):
    goc, goi, dich = tmp_path / "Nguồn dữ liệu", tmp_path / "goi", tmp_path / "đích"
    (goc / "muc/rỗng").mkdir(parents=True)
    (goc / ".venv").mkdir()
    (goc / ".venv/x").write_text("bỏ", encoding="utf-8")
    (goc / "page.dat").write_text("khoa")
    (goc / "muc/bảng.csv").write_text('a,b\n1,"x\ny"\n2,z\n', encoding="utf-8")
    (goc / "sổ.jsonl").write_text('{"a":1}\n{"a":2}\n', encoding="utf-8")
    khoa, sai = tmp_path / "k", tmp_path / "s"
    khoa.write_text("khoa-thu-123")
    sai.write_text("sai")
    ch = tmp_path / "c.json"
    ch.write_text(json.dumps({"tam": str(tmp_path / "tam"), "phan": [{"ten": "01", "nhom": "DU_AN", "goc": str(goc), "bo_ten": [".venv", "page.dat"]}]}), encoding="utf-8")
    khoa.write_bytes(b"khoa-thu-123\r\n")
    assert chay("dong", ch, goi, "--tep-khoa", khoa)[0] == 1 and not goi.exists()
    khoa.write_bytes(b"khoa-thu-123")
    ma, ra = chay("dong", ch, goi, "--tep-khoa", khoa)
    assert ma == 0 and "2 tệp" in ra and "4 bản ghi" in ra, ra
    assert "bảng" not in (goi / "GOI.json").read_text(encoding="utf-8")
    d = ("--dich", f"DU_AN={dich}")
    assert chay("khoi-phuc", goi, *d, "--tep-khoa", sai)[0] == 3 and not (dich / "sổ.jsonl").exists()
    ma, ra = chay("khoi-phuc", goi, *d, "--tep-khoa", khoa)
    assert ma == 0 and "ghi mới 2" in ra and (dich / "muc/rỗng").is_dir() and not (dich / ".venv").exists() and not (dich / "page.dat").exists(), ra
    assert (dich / "muc/bảng.csv").read_bytes() == (goc / "muc/bảng.csv").read_bytes()
    ma, ra = chay("khoi-phuc", goi, *d, "--tep-khoa", khoa)
    assert ma == 0 and "ghi mới 0" in ra and "giống 2" in ra
    (dich / "sổ.jsonl").write_text("của máy mới", encoding="utf-8")
    ma, ra = chay("khoi-phuc", goi, *d, "--tep-khoa", khoa)
    assert ma == 1 and "giữ nguyên 1" in ra and (dich / "sổ.jsonl").read_text(encoding="utf-8") == "của máy mới"
    p = goi / "01.tar.gpg"
    b = bytearray(p.read_bytes())
    b[-5] ^= 1
    p.write_bytes(b)
    assert chay("kiem", goi)[0] == 2 and chay("khoi-phuc", goi, *d, "--tep-khoa", khoa)[0] == 2
