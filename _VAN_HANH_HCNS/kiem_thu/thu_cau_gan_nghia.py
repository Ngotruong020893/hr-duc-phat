"""Phiên mới đọc Skill hcns rồi chọn quy trình cho 54 câu gần nghĩa, trộn thứ tự, không nêu tên Agent. Chỉ chứng minh chọn đúng đường, chưa chứng minh đã làm việc.

thu_cau_gan_nghia.py chay <tệp kết quả> [--mau sonnet]    rồi    thu_cau_gan_nghia.py cham <tệp kết quả>
"""
import csv
import json
import os
import random
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.environ.setdefault("HCNS_BAN_SAO", str(Path.home() / "HR_THU" / "hcns_chay_that"))
sys.path[:0] = [str(Path(__file__).parent), str(Path(__file__).resolve().parents[1] / "dong_co")]
import phien_moi as pm  # noqa: E402

CAU = list(csv.DictReader(open(Path(__file__).parent / "cau_gan_nghia.csv", encoding="utf-8-sig")))
random.Random(20261225).shuffle(CAU)
LO = [CAU[i::3] for i in range(3)]
HOI = ("Chị có {n} việc định giao em trong tuần. Em chưa nhận việc, chưa ghi sổ, chưa làm gì; chỉ cho chị biết mỗi câu sẽ vào quy trình nào và bước đầu tiên sau khi nhận việc do Agent, hàm hay người nào làm, "
       "tra bằng lệnh của Skill hcns. Trả lời mỗi câu một dòng, đúng dạng: số | mã quy trình | mã bước đầu | tên Agent, tên hàm, hoặc Skill, người\n\n")


def mot(i: int) -> dict:
    ds = LO[i]
    return pm.mot({"ma": f"GN_{i}", "cau": HOI.format(n=len(ds)) + "\n".join(f"{j}. {x['CAU']}" for j, x in enumerate(ds, 1)), "vung": f"gn_{i}", "gio": "2027-01-04T08:30", "moc_that": True, "goi_agent": True, "mau": sys.argv[-1] if "--mau" in sys.argv else "", "luot": 60, "giay": 900})


def cham(kq: list[dict]) -> None:
    import ket_noi as kn
    import quy_trinh as qt
    dung = dung_ai = 0
    for ds, k in zip(LO, kq):
        tl = {int(m[1]): [x.strip(" `*") for x in m[2].split("|")] for m in re.finditer(r"^\W*(\d+)\W*\|(.+)$", k.get("tra_loi", ""), re.M)}
        for j, x in enumerate(ds, 1):
            t = tl.get(j, ["", "", ""])
            b = next(b for b in qt.luong(x["LUONG"])["buoc"] if not b["sau"])
            ai = [a["ma"] for a in kn.phu_trach(x["LUONG"], b["ma"])]
            d1, d2 = t[0].upper() == x["LUONG"], not ai or any(a in " ".join(t[2:]) for a in ai)
            dung += d1
            dung_ai += d1 and d2
            if not (d1 and d2):
                print(f"{x['LUONG']}.{b['ma']} {ai or b['ai']} ← trả lời {t}: {x['CAU']}")
    n = sum(map(len, LO))
    print(f"Chọn đúng quy trình {dung}/{n}; đúng cả bên làm bước đầu {dung_ai}/{n}; {sum(k.get('giay') or 0 for k in kq)} giây, {sum(k.get('chi_phi') or 0 for k in kq):.2f} USD quy đổi")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    f = Path(sys.argv[2])
    if sys.argv[1] == "chay":
        with ThreadPoolExecutor(int(os.environ.get("HCNS_LUONG", "2"))) as x:
            kq = list(x.map(mot, range(3)))
        f.write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding="utf-8")
    cham(json.loads(f.read_text(encoding="utf-8")))
