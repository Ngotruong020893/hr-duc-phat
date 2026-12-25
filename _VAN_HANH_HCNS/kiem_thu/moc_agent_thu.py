"""Móc dùng riêng cho phiên thử -p: phiên thử bỏ qua móc khai trong tệp Agent, nên móc này đọc tên Agent con rồi gọi đúng móc của Agent đó.

moc_agent_thu.py <thư mục bản sao>
"""
import json
import subprocess
import sys
from pathlib import Path

vao = sys.stdin.buffer.read()
ten = str(json.loads(vao.decode("utf-8") or "{}").get("agent_type") or "")
tep = Path(sys.argv[1]) / ".claude" / "agents" / f"{ten}.md"
if ten and tep.is_file():
    r = subprocess.run([sys.executable, "-B", str(Path(sys.argv[1]) / "_VAN_HANH_HCNS/dong_co/chan_quyen.py"), "viet-dang" if ten == "viet-dang-tin-tuyen-dung" else "goi"], input=vao, capture_output=True)
    sys.stderr.buffer.write(r.stderr)
    raise SystemExit(r.returncode)
