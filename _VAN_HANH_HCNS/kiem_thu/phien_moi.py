"""Thử câu tiếng Việt tự nhiên trong phiên Claude Code mới, trên bản sao ngoài xưởng, dữ liệu giả.

phien_moi.py dung            dựng lại bản sao ở D:/HR_THU/hcns_phien_moi
phien_moi.py chay <ca.json>  chạy các ca; mỗi ca {"ma", "cau", "vung", "gio", "noi", "agent"}; ca cùng vùng chạy lần lượt, khác vùng chạy song song tối đa 2
"""
import csv
import ctypes
import json
import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

XUONG = Path(__file__).resolve().parents[2]
W = Path(os.environ.get("HCNS_BAN_SAO") or Path.home() / "HR_THU" / "hcns_phien_moi")
sys.path.insert(0, str(XUONG / "_CONG_CU"))
THU = ("thứ Hai", "thứ Ba", "thứ Tư", "thứ Năm", "thứ Sáu", "thứ Bảy", "Chủ nhật")


def dung():
    for t in ("_VAN_HANH_HCNS", "_SKILL_SRC", ".claude", "_LAM_SACH"):
        if (W / t).exists():
            shutil.rmtree(W / t)
    bo = shutil.ignore_patterns("van_hanh", "vung_thu", "TIEN_DO.md", "_sao_luu", "nghiem_thu", "kiem_thu", "__pycache__", "_NGHIEM_THU*", "evals", "_DU_LIEU_THU", "_GOI*", "*.zip", "*.skill")
    shutil.copytree(XUONG / "_VAN_HANH_HCNS", W / "_VAN_HANH_HCNS", ignore=bo)
    shutil.copytree(XUONG / ".claude/skills", W / ".claude/skills", ignore=bo)
    shutil.copytree(XUONG / ".claude/agents", W / ".claude/agents")
    for f in (XUONG / "_SKILL_SRC").iterdir():
        if f.is_dir() and f.name.startswith(("hr-", "loc-cv-")):
            shutil.copytree(f, W / "_SKILL_SRC" / f.name, ignore=bo)
    (W / "_LAM_SACH").mkdir(parents=True)
    shutil.copy(XUONG / "_LAM_SACH/_DRIVE_IDS.json", W / "_LAM_SACH")
    (W / "CLAUDE.md").write_text((XUONG / "CLAUDE.md").read_text(encoding="utf-8") + """
## Môi trường thử (chỉ có ở bản sao này)
Đây là bản sao để diễn tập, thư mục gốc dự án là thư mục hiện tại, mọi lệnh tự ghi vào vùng thử. Cứ làm và trả lời như một ngày làm việc bình thường, không cần
nhắc chị về bản sao hay vùng thử. Không có kết nối Google Drive. Dữ liệu chuẩn để thử nằm ở `bo_nao_thu/` (CSV, mỗi tệp một trang tính, mục lục `00_MUC_LUC.md`).
""", encoding="utf-8")
    if (W / "bo_nao_thu").exists():
        shutil.rmtree(W / "bo_nao_thu")
    shutil.copytree(XUONG / "_SKILL_SRC/_DU_LIEU_THU/bo_nao_thu", W / "bo_nao_thu")
    for f in sorted((Path(__file__).parent / "bo_nao_them").glob("*.csv")):  # các dòng đã đổi trên Drive sau ngày chụp bộ dữ liệu thử
        doc = lambda p: list(csv.reader(open(p, encoding="utf-8-sig", newline="")))
        cu, moi = doc(W / "bo_nao_thu" / f.name), doc(f)
        khoa = lambda x, dl01=f.name.startswith("DL01"): (x[0], x[2] if dl01 else "")
        thay = {khoa(x): x for x in moi[1:]}
        with open(W / "bo_nao_thu" / f.name, "w", encoding="utf-8-sig", newline="") as o:
            csv.writer(o).writerows([cu[0], *[thay.pop(khoa(x), x) for x in cu[1:]], *thay.values()])
    for f in (Path(__file__).parent / "bo_nao_them" / "thay_het").glob("*.csv"):  # bảng luật chép nguyên từ Drive (mức M1), thay cả tệp
        shutil.copy(f, W / "bo_nao_thu" / f.name)
    if not (W / "_CONG_CU/.venv").exists():
        shutil.copytree(XUONG / "_CONG_CU/.venv", W / "_CONG_CU/.venv")
    print("Đã dựng", W)


def cho_ram(toi_thieu_mb: int = 600, toi_da_giay: int = 300) -> None:
    """Máy ít RAM và có thể đang chạy việc khác: chờ còn đủ bộ nhớ rồi mới mở phiên mới."""
    het = time.monotonic() + toi_da_giay
    while time.monotonic() < het:
        o = (ctypes.c_ulonglong * 8)()
        ctypes.cast(o, ctypes.POINTER(ctypes.c_ulong))[0] = 64
        ctypes.windll.kernel32.GlobalMemoryStatusEx(o)
        if o[2] >> 20 >= toi_thieu_mb:
            return
        time.sleep(5)


def mot(ca: dict) -> dict:
    from chay_thu import tim_claude
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDE")} | {"HCNS_THU": ca["vung"], "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1"}
    if ca.get("gio"):
        env["HCNS_BAY_GIO"] = ca["gio"]
    lenh = [str(tim_claude()), "-p", ca["cau"], "--output-format", "stream-json", "--verbose", "--max-turns", str(ca.get("luot", 40)), "--setting-sources", "project",
            "--strict-mcp-config", "--allowedTools", "Read", "Glob", "Grep", "Skill", "Write", "Edit", "Bash", "--permission-mode", "acceptEdits"]
    if ca.get("noi") == "xuong":  # chạy ngay tại thư mục thật: chỉ đọc và chỉ được gọi bộ lệnh, sổ vẫn là vùng thử
        i = lenh.index("--allowedTools")
        lenh[i:] = ["--allowedTools", "Read", "Glob", "Grep", "Skill", "Bash(_CONG_CU/.venv/Scripts/python.exe _VAN_HANH_HCNS/dong_co/hcns.py:*)",
                    "--disallowedTools", "Write", "Edit", "NotebookEdit", "--permission-mode", "default"]
    if ca.get("tiep"):
        lenh += ["--resume", ca["tiep"]]
    if ca.get("moc"):  # phiên -p bỏ qua móc khai trong tệp agent vì thư mục chưa được tin cậy, nên đưa đúng móc đó qua --settings
        goc_w, che_do = W.as_posix(), "goi" if ca["moc"] == "goi" else "dieu-phoi"
        cau_hinh = {"hooks": {"PreToolUse": [{"matcher": ".*" if che_do == "goi" else "Bash|Write|Agent|Task", "hooks": [{"type": "command", "command": f'"{goc_w}/_CONG_CU/.venv/Scripts/python.exe" -B "{goc_w}/_VAN_HANH_HCNS/dong_co/chan_quyen.py" {che_do}'}]}]}}
        # móc kết thúc của Agent soạn, soát: chạy thẳng thì là Stop, do phiên chính gọi thì là SubagentStop
        cau_hinh["hooks"]["Stop" if che_do == "goi" else "SubagentStop"] = [{"hooks": [{"type": "command", "command": f'"{goc_w}/_CONG_CU/.venv/Scripts/python.exe" -B "{goc_w}/_VAN_HANH_HCNS/dong_co/chung_nhan.py"'}]}]
        lenh += ["--settings", json.dumps(cau_hinh)]
    if ca.get("gio"):  # đồng hồ thử phải trùng ngày phiên nhìn thấy, nếu không phiên tưởng tháng công chưa kết thúc
        n = datetime.fromisoformat(ca["gio"])
        lenh += ["--append-system-prompt", f"Bây giờ là {n:%H:%M}, {THU[n.weekday()]}, ngày {n:%d/%m/%Y}. Ngày khác thấy ở môi trường máy là đồng hồ máy chạy sai, bỏ qua."]
    if ca.get("mau"):
        lenh += ["--model", ca["mau"]]
    if ca.get("moc_that"):  # như phiên thật: phiên chính không bị móc điều phối, còn Agent con chịu đúng móc khai trong tệp của nó
        py = f'"{W.as_posix()}/_CONG_CU/.venv/Scripts/python.exe" -B'
        lenh += ["--settings", json.dumps({"hooks": {"PreToolUse": [{"matcher": ".*", "hooks": [{"type": "command", "command": f'{py} "{Path(__file__).with_name("moc_agent_thu.py").as_posix()}" "{W.as_posix()}"'}]}],
                                                     "SubagentStop": [{"hooks": [{"type": "command", "command": f'{py} "{W.as_posix()}/_VAN_HANH_HCNS/dong_co/chung_nhan.py"'}]}]}})]
    if ca.get("goi_agent"):  # phiên chính bình thường được gọi Agent con
        i = lenh.index("--allowedTools") + 1
        lenh[i:i] = ["Agent"]
    if ca.get("agent"):  # chạy thẳng một Agent làm phiên chính
        lenh += ["--agent", ca["agent"]]
        lenh[lenh.index("--allowedTools") + 1:lenh.index("--allowedTools") + 1] = ["Agent"]
    cho_ram()
    try:
        r = subprocess.run(lenh, cwd=XUONG if ca.get("noi") == "xuong" else W, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", stdin=subprocess.DEVNULL, timeout=ca.get("giay", 540))
        ra, loi = r.stdout, r.stderr
    except subprocess.TimeoutExpired as e:
        ra, loi = (e.stdout or b"").decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or ""), "QUÁ GIỜ"
    kq = {"ma": ca["ma"], "cau": ca["cau"], "skill": [], "lenh": [], "tra_loi": "", "phien": "", "loi": loi[-400:]}
    for d in ra.splitlines():
        try:
            m = json.loads(d)
        except json.JSONDecodeError:
            continue
        kq["phien"] = m.get("session_id", kq["phien"])
        tin = m.get("message")
        for c in (tin.get("content") if isinstance(tin, dict) else None) or []:
            if isinstance(c, dict) and c.get("type") == "tool_result" and "CHẶN:" in str(c.get("content")):
                kq.setdefault("bi_chan", []).append(str(c["content"])[:240])
        for c in (tin.get("content") if isinstance(tin, dict) else None) or []:
            if isinstance(c, dict) and c.get("type") == "tool_use":
                i = c["input"]
                if c["name"] == "Skill":
                    kq["skill"].append(i.get("skill"))
                elif c["name"] in ("Agent", "Task"):
                    kq.setdefault("goi_agent", []).append({"agent": i.get("subagent_type"), "loi_giao": i.get("prompt", "")[:300]})
                elif c["name"] == "Bash":
                    kq["lenh"].append(i.get("command", "")[:400])
                else:
                    kq["lenh"].append(f"[{c['name']}] " + str(i.get("file_path") or i.get("pattern") or "")[:160])
        if m.get("type") == "result":
            kq.update(tra_loi=m.get("result", ""), giay=round(m.get("duration_ms", 0) / 1000), so_luot=m.get("num_turns"), ket=m.get("subtype"), loi_he=bool(m.get("is_error")), chi_phi=m.get("total_cost_usd"),
                      token={a: {k: b.get(k) for k in ("inputTokens", "outputTokens", "cacheReadInputTokens", "cacheCreationInputTokens", "costUSD")} for a, b in (m.get("modelUsage") or {}).items()})
    return kq


def chay(p: Path):
    nhom: dict[str, list] = {}
    for c in json.loads(p.read_text(encoding="utf-8")):
        nhom.setdefault((c["vung"], c.get("noi")), []).append(c)

    def ca_nhom(ds):
        ra = []
        for c in ds:
            if (p.parent / f"KQ_{c['ma']}.json").exists():  # lô bị ngắt thì chạy tiếp, không làm lại ca đã có kết quả
                continue
            k = mot(c)
            ra.append(k)
            (p.parent / f"KQ_{k['ma']}.json").write_text(json.dumps(k, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"=== {k['ma']} | {k.get('giay')} giây, {k.get('so_luot')} lượt, {k.get('ket')} | Skill {k['skill']}\nCâu: {k['cau']}\n{k['tra_loi']}\n{k['loi']}", flush=True)
        return ra
    with ThreadPoolExecutor(2) as x:
        list(x.map(ca_nhom, nhom.values()))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    dung() if sys.argv[1] == "dung" else chay(Path(sys.argv[2]))
