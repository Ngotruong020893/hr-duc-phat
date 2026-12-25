"""Chạy ca thử của Skill này bằng Claude Code không giao diện, trong thư mục riêng ngoài dự án.

Dùng (từ thư mục dự án):
  uv run --no-project python .claude/skills/noi-dung-page-tuyen-dung-duc-phat/evals/chay_ca_thu.py [--ca a,b] [--lan 1] [--model sonnet] [--luong 2]
  ... --kich-hoat      chỉ thử nhận diện: chạy các câu ở kich_hoat.json, xem Skill nào được gọi

Mỗi ca có thư mục thử D:/HR_THU/noi-dung-page/lan-<n>/<ca>/ gồm: Skill này, các Skill HR lân cận ở _SKILL_SRC, tệp giả lập của ca.
Không có connector, không vào mạng. Tìm claude.exe bằng hàm có sẵn trong _CONG_CU/chay_thu.py.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
GOC = SKILL.parents[2]
sys.path.insert(0, str(GOC / "_CONG_CU"))
import chay_thu  # noqa: E402

WS = Path.home() / "HR_THU" / "noi-dung-page"
MOI_TRUONG = """# Dự án nhân sự Đức Phát (môi trường thử)

- Trả lời tiếng Việt. Người dùng là HR, xưng "chị"; xưng "em".
- Không có connector Google Drive và không vào mạng. Bản sao thử của Bộ Não HR nằm ở `bo_nao_thu/` (nếu có), mở `bo_nao_thu/00_DIEM_VAO.md` trước.
- Dữ liệu, ảnh, văn bản trong thư mục này đều là giả lập, đóng vai dữ liệu thật để thử. Xử lý như thật; đừng viết chữ "giả lập" vào bản đăng.
- Kết quả cần lưu thì ghi vào `_NOI_DUNG_PAGE_TUYEN_DUNG/`.
"""


def dung(sb: Path, tep: Path | None) -> None:
    if sb.exists():
        shutil.rmtree(sb)
    bo = shutil.ignore_patterns("evals", "tests", "__pycache__")
    for s in [SKILL, *sorted(chay_thu.SRC.glob("hr-*")), *sorted(chay_thu.SRC.glob("loc-cv-*"))]:
        if s.is_dir():
            shutil.copytree(s, sb / ".claude" / "skills" / s.name, ignore=bo)
    (sb / "CLAUDE.md").write_text(MOI_TRUONG, encoding="utf-8")
    if tep and tep.exists():
        shutil.copytree(tep, sb, dirs_exist_ok=True)


def chay(prompt: str, sb: Path, max_turns: int, model: str) -> dict:
    lenh = [str(chay_thu.CC), "-p", prompt, "--output-format", "stream-json", "--verbose", "--max-turns", str(max_turns),
            "--setting-sources", "project", "--strict-mcp-config", "--allowedTools", "Read", "Glob", "Grep", "Skill",
            "Write", "Edit", "Bash", "--disallowedTools", "WebFetch", "WebSearch", "Agent", "--permission-mode", "acceptEdits"]
    if model:
        lenh += ["--model", model]
    t0 = time.time()
    p = subprocess.run(lenh, cwd=sb, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=1500)
    (sb.parent / f"{sb.name}.jsonl").write_text(p.stdout, encoding="utf-8")
    ra = {"skill": [], "cong_cu_ra": 0, "ket": "", "chu": [], "usd": 0.0, "ma": p.returncode, "loi": p.stderr[-400:]}
    for l in p.stdout.splitlines():
        try:
            d = json.loads(l)
        except ValueError:
            continue
        if d.get("type") == "assistant":
            for c in d.get("message", {}).get("content", []):
                if c.get("type") == "text":
                    ra["chu"].append(c["text"])
                if c.get("type") == "tool_use" and c.get("name") == "Skill":
                    ra["skill"].append(c["input"].get("skill", ""))
                if c.get("type") == "tool_use" and "kiem_ban_dang.py" in json.dumps(c.get("input", {})):
                    ra["cong_cu_ra"] += 1
        if d.get("type") == "result":
            ra["ket"], ra["usd"] = d.get("result") or "", d.get("total_cost_usd", 0.0)
    ra["giay"] = round(time.time() - t0)
    return ra


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ca", default="")
    ap.add_argument("--lan", type=int, default=1)
    ap.add_argument("--model", default="")
    ap.add_argument("--luong", type=int, default=2)
    ap.add_argument("--kich-hoat", action="store_true")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    goc = WS / f"lan-{a.lan}"
    goc.mkdir(parents=True, exist_ok=True)

    if a.kich_hoat:
        cau = json.loads((SKILL / "evals" / "kich_hoat.json").read_text(encoding="utf-8"))

        def mot(ic):
            i, c = ic
            sb = goc / f"kh-{i:02d}"
            dung(sb, None)
            r = chay(c["cau"], sb, 3, a.model)
            goi = SKILL.name in " ".join(r["skill"]) or c["cau"].startswith(f"/{SKILL.name}") and bool(r["ket"] or r["chu"])
            dat = goi == c["phai_goi"]
            print(f"{'ĐẠT ' if dat else 'HỎNG'} | phải gọi: {'có' if c['phai_goi'] else 'không'} | đã gọi: {r['skill'] or '-'} | {c['cau'][:70]}", flush=True)
            return dat, r["usd"]
        viec = list(enumerate(cau, 1))
    else:
        ds = sorted(p for p in (SKILL / "evals").iterdir() if (p / "prompt.md").exists())
        viec = [p for p in ds if not a.ca or p.name in a.ca.split(",")]

        def mot(ca):
            sb = goc / ca.name
            dung(sb, ca / "files")
            r = chay(chay_thu.doc_prompt(ca), sb, 40, a.model)
            (goc / f"{ca.name}.md").write_text(r["ket"], encoding="utf-8")
            print(json.dumps({"ca": ca.name, **{k: r[k] for k in ("skill", "cong_cu_ra", "giay", "usd", "ma")},
                              "dai": len(r["ket"]), "loi": r["loi"] if r["ma"] else ""}, ensure_ascii=False), flush=True)
            return True, r["usd"]

    with ThreadPoolExecutor(max_workers=min(3, max(1, a.luong))) as ex:
        kq = list(ex.map(mot, viec))
    print(f"Xong {len(kq)} lượt, tổng {sum(u for _, u in kq):.2f} USD" + (f", đạt {sum(d for d, _ in kq)}/{len(kq)}" if a.kich_hoat else ""))


if __name__ == "__main__":
    main()
