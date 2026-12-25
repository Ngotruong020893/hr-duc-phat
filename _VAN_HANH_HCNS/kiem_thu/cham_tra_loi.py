"""Chấm phần máy chấm được của câu trả lời phiên mới: lỗi biên tập, từ kỹ thuật bị lộ, thông tin riêng. Phần nội dung do người đọc."""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "dong_co"))
sys.stdout.reconfigure(encoding="utf-8")
import bien_tap  # noqa: E402
from nen import tim_rieng  # noqa: E402

KY_THUAT = re.compile(r"connector|hcns\.py|su_kien|HCNS_THU|--[a-z]{3}|biến môi trường|JSON|\bCLI\b|script|rc=|vùng thử|\bhr-[a-z-]+", re.I)
for f in sorted(Path(sys.argv[1]).glob("KQ_*.json")):
    k = json.loads(f.read_text(encoding="utf-8"))
    r = bien_tap.kiem_chu([(str(i), d) for i, d in enumerate(k["tra_loi"].splitlines(), 1)])
    kt = sorted({m.group(0) for m in KY_THUAT.finditer(k["tra_loi"])})
    print(f"{k['ma']:4} {k.get('giay')} giây | Skill cổng vào: {'có' if 'hcns' in k['skill'] else 'KHÔNG'} | lỗi biên tập {len(r['loi'])} {[x['trich'] for x in r['loi']][:4]} | từ kỹ thuật {kt} | "
          f"thông tin riêng {tim_rieng(k['tra_loi']) or 'không'} | {len(k['tra_loi'].split())} chữ")
