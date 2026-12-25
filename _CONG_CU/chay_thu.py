"""Chạy ca thử (evals/<ca>/) của Skill bằng Claude Code không giao diện, trong thư mục thử riêng.

Mỗi lần chạy:
- Tạo thư mục thử <ws>/<skill>/<iteration>/<ca>/with_skill/ chứa: .claude/skills/<mọi skill hr-* và loc-cv-* đã xây, bỏ evals>,
  CLAUDE.md = hướng dẫn Project (HUONG-DAN-PROJECT-CLAUDE-AI.md) + ghi chú môi trường thử, bo_nao_thu/, tệp đầu vào của ca.
- Chạy: claude -p <prompt> --output-format stream-json --verbose --setting-sources project --strict-mcp-config
- Ghi: transcript.jsonl, ket_qua.md (câu trả lời cuối), timing.json, skill_da_goi.txt, outputs/ (tệp sinh ra).
Mặc định 2 ca cùng lúc (--luong), tối đa 4: mỗi ca khoảng 200 MB RAM, đo 20/12/2026 trên máy 8 GB.

Dùng: uv run python chay_thu.py <skill> [--ca a,b] [--iteration 1] [--khong-skill] [--luong 2] [--model sonnet]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
SRC = GOC / "_SKILL_SRC"
def tim_claude() -> Path | None:
    """Tìm claude.exe: biến môi trường HR_CLAUDE_EXE > bản mới nhất trong Claude-Data của ứng dụng desktop > PATH.
    Không ghi cứng số phiên bản, vì ứng dụng desktop tự cập nhật Claude Code."""
    if os.environ.get("HR_CLAUDE_EXE"):
        return Path(os.environ["HR_CLAUDE_EXE"])
    goc = Path(os.environ.get("LOCALAPPDATA", str(Path.home() / "AppData" / "Local"))) / "Claude-Data"
    ds = list(goc.glob("*/claude-code/*/*/claude.exe")) if goc.exists() else []
    if ds:
        return max(ds, key=lambda p: p.stat().st_mtime)
    w = shutil.which("claude")
    return Path(w) if w else None


CC = tim_claude() or Path("claude")
# Thư mục thử cố định, nằm ngoài xưởng (từ 20/12/2026; trước đó nằm trong thư mục tạm của một phiên cũ).
# Đổi bằng biến môi trường HR_THU_WS.
WS = Path(os.environ.get("HR_THU_WS", str(Path.home() / "HR_THU")))
GHI_CHU_MOI_TRUONG = """

---
## Môi trường thử (chỉ có ở máy xưởng, không có trên claude.ai)
- Không có connector Google Drive/Sheets. Bản sao Bộ Não HR để thử nằm ở thư mục `bo_nao_thu/` (CSV, mỗi tệp một trang tính; đọc `bo_nao_thu/00_MUC_LUC.md`).
- Thay cho `Bộ Não HR/03_KET_QUA/...`: ghi tệp kết quả vào thư mục `ket_qua/` trong thư mục hiện tại. Thay cho thêm dòng BAN_GIAO: in khối BÀN GIAO trong câu trả lời.
- Chạy Python: `uv run --no-project --with openpyxl --with python-docx --with pypdf python <script> ...` (script của skill nằm ở `.claude/skills/<tên-skill>/scripts/`).
"""


def huong_dan_project() -> str:
    t = (GOC / "HUONG-DAN-PROJECT-CLAUDE-AI.md").read_text(encoding="utf-8")
    return t.split("\n---\n", 1)[1] if "\n---\n" in t else t


def doc_prompt(ca: Path) -> str:
    t = (ca / "prompt.md").read_text(encoding="utf-8")
    return re.split(r"^---\s*$", t, maxsplit=2, flags=re.M)[-1].strip()


def bo_nao_cua_ca(ca: Path) -> str:
    """Ca ghi `bo_nao: <tên>` trong case.yaml thì dùng bản sao đó; không ghi thì dùng bo_nao_thu (23 Skill đầu)."""
    m = re.search(r"^bo_nao:\s*([\w-]+)\s*$", (ca / "case.yaml").read_text(encoding="utf-8"), re.M)
    return m.group(1) if m else "bo_nao_thu"


def dung_thu_muc(sb: Path, ca: Path, co_skill: bool) -> None:
    if sb.exists():
        shutil.rmtree(sb)
    (sb / ".claude" / "skills").mkdir(parents=True)
    if co_skill:
        for s in sorted([*SRC.glob("hr-*"), *SRC.glob("loc-cv-*")]):
            if s.is_dir():
                shutil.copytree(s, sb / ".claude" / "skills" / s.name, ignore=shutil.ignore_patterns("evals", "tests", "__pycache__"))
    (sb / "CLAUDE.md").write_text(huong_dan_project() + GHI_CHU_MOI_TRUONG, encoding="utf-8")
    shutil.copytree(SRC / "_DU_LIEU_THU" / bo_nao_cua_ca(ca), sb / "bo_nao_thu")
    if (ca / "files").exists():
        shutil.copytree(ca / "files", sb, dirs_exist_ok=True)
    (sb / "ket_qua").mkdir(exist_ok=True)


def chay_mot(skill: str, ca: Path, it: int, co_skill: bool, max_turns: int, model: str = "") -> dict:
    cau_hinh = "with_skill" if co_skill else "without_skill"
    goc_ca = WS / skill / f"iteration-{it}" / ca.name
    sb = goc_ca / cau_hinh / "sandbox"
    dung_thu_muc(sb, ca, co_skill)
    prompt = doc_prompt(ca)
    (goc_ca / "eval_metadata.json").write_text(json.dumps({
        "eval_name": ca.name, "prompt": prompt,
        "assertions": [re.split(r"^---\s*$", g.read_text(encoding="utf-8"), maxsplit=2, flags=re.M)[-1].strip()
                       for g in sorted((ca / "graders").glob("*.md"))]}, ensure_ascii=False, indent=1), encoding="utf-8")
    lenh = [str(CC), "-p", prompt, "--output-format", "stream-json", "--verbose", "--max-turns", str(max_turns),
            "--setting-sources", "project", "--strict-mcp-config",
            "--allowedTools", "Read", "Glob", "Grep", "Skill", "Write", "Edit", "Bash", "--permission-mode", "acceptEdits"]
    if model:
        lenh += ["--model", model]
    t0 = time.time()
    p = subprocess.run(lenh, cwd=sb, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=1500)
    giay = round(time.time() - t0, 1)
    thu_muc_ra = goc_ca / cau_hinh
    (thu_muc_ra / "transcript.jsonl").write_text(p.stdout, encoding="utf-8")
    skill_goi, ket, chi_phi, token = [], "", 0.0, 0
    for l in p.stdout.splitlines():
        try:
            d = json.loads(l)
        except Exception:
            continue
        if d.get("type") == "assistant":
            for c in d.get("message", {}).get("content", []):
                if c.get("type") == "tool_use" and c.get("name") == "Skill":
                    skill_goi.append(c.get("input", {}).get("skill", ""))
        if d.get("type") == "result":
            ket = d.get("result", "") or ""
            chi_phi = d.get("total_cost_usd", 0.0)
            u = d.get("usage", {})
            token = sum(u.get(k, 0) for k in ("input_tokens", "output_tokens", "cache_creation_input_tokens", "cache_read_input_tokens"))
    # Gọi trực tiếp bằng lệnh "/hr-…": Claude Code nạp Skill ngay, không có lời gọi công cụ Skill trong transcript
    m = re.match(r"^/(hr-[\w-]+)", prompt)
    if m and co_skill and (sb / ".claude" / "skills" / m.group(1)).exists():
        skill_goi.insert(0, f"{m.group(1)} (gọi trực tiếp)")
    noi_tiep = 0
    ma_phien = next((m.group(1) for m in [re.search(r'"session_id":\s*"([0-9a-f-]{36})"', p.stdout)] if m), "")
    while noi_tiep < 2 and len(ket) < 600 and bi_chen_ngang(ma_phien):
        noi_tiep += 1
        q = subprocess.run([lenh[0], "-p", "Tiếp tục.", "--resume", ma_phien, *lenh[3:]], cwd=sb, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=1500)
        (thu_muc_ra / f"transcript_noi_{noi_tiep}.jsonl").write_text(q.stdout, encoding="utf-8")
        for l in q.stdout.splitlines():
            try:
                d = json.loads(l)
            except Exception:
                continue
            if d.get("type") == "result":
                ket = ket + "\n\n" + (d.get("result", "") or "")
                chi_phi += d.get("total_cost_usd", 0.0)
    (thu_muc_ra / "ket_qua.md").write_text(ket, encoding="utf-8")
    (thu_muc_ra / "skill_da_goi.txt").write_text("\n".join(skill_goi), encoding="utf-8")
    out = thu_muc_ra / "outputs"
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(sb / "ket_qua", out)
    (out / "_cau_tra_loi.md").write_text(ket, encoding="utf-8")
    tg = {"total_tokens": token, "duration_ms": int(giay * 1000), "total_duration_seconds": giay, "cost_usd": chi_phi,
          "noi_tiep_vi_bi_chen_ngang": noi_tiep}
    (thu_muc_ra / "timing.json").write_text(json.dumps(tg), encoding="utf-8")
    if p.returncode != 0:
        (thu_muc_ra / "stderr.txt").write_text(p.stderr[-5000:], encoding="utf-8")
    return {"ca": ca.name, "cau_hinh": cau_hinh, "skill_goi": skill_goi, "giay": giay, "usd": round(chi_phi, 3),
            "ma_thoat": p.returncode, "tep_ra": [x.name for x in (sb / "ket_qua").iterdir()]}


def bi_chen_ngang(ma_phien: str) -> bool:
    """Claude Code tự chèn lời nhắc "say in a few words what you're doing, then continue" (silent_turn_reminder).
    Khi chạy -p, mô hình đáp một câu ngắn rồi lượt chạy kết thúc: câu trả lời bị cụt do công cụ, không do Skill."""
    ds = list((Path.home() / ".claude" / "projects").glob(f"*/{ma_phien}.jsonl")) if ma_phien else []
    if not ds:
        return False
    loai = []
    for l in ds[0].read_text(encoding="utf-8").splitlines():
        try:
            d = json.loads(l)
        except Exception:
            continue
        if (d.get("attachment") or {}).get("type") == "silent_turn_reminder":
            loai.append("nhac")
        elif d.get("type") == "assistant":
            c = (d.get("message") or {}).get("content") or []
            loai.append("cong_cu" if any(x.get("type") == "tool_use" for x in c if isinstance(x, dict)) else
                        "chu" if any(x.get("type") == "text" for x in c if isinstance(x, dict)) else "nghi")
    con = [x for x in loai if x != "nghi"]
    return con[-2:] == ["nhac", "chu"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("skill")
    ap.add_argument("--ca", default="")
    ap.add_argument("--iteration", type=int, default=1)
    ap.add_argument("--khong-skill", action="store_true")
    ap.add_argument("--max-turns", type=int, default=40)
    ap.add_argument("--luong", type=int, default=2, help="số ca chạy cùng lúc, tối đa 4 (mỗi ca khoảng 200 MB RAM)")
    ap.add_argument("--model", default="", help="mặc định theo tài khoản; sonnet để tiết kiệm hạn mức")
    a = ap.parse_args()
    ds = sorted(p for p in (SRC / a.skill / "evals").iterdir() if p.is_dir())
    if a.ca:
        ds = [p for p in ds if p.name in a.ca.split(",")]

    def mot(ca: Path) -> float:
        kq = chay_mot(a.skill, ca, a.iteration, not a.khong_skill, a.max_turns, a.model)
        print(json.dumps(kq, ensure_ascii=False), flush=True)
        return kq["usd"]

    with ThreadPoolExecutor(max_workers=min(4, max(1, a.luong))) as ex:
        tong = sum(ex.map(mot, ds))
    print(f"TỔNG CHI PHÍ: {tong:.2f} USD", flush=True)


if __name__ == "__main__":
    main()
