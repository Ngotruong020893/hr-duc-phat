"""Chạy ca thử của nhiều Skill trong một hàng chờ chung, tối đa --luong ca cùng lúc. Bỏ ca đã có kết quả của đúng lượt.

Dùng: python chay_lo.py --iteration 1 [--skill a,b] [--ca x,y] [--luong 3] [--ram-toi-thieu 1.2] [--toi-da 40] [--model sonnet]
RAM trống dưới mức thì chờ. Gặp thông báo hết hạn mức thì dừng cả lô, không ghi là kết quả. Ghi _KET_QUA_LO.jsonl ở thư mục thử.
"""
from __future__ import annotations

import argparse
import ctypes
import json
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor

from chay_thu import SRC, WS, chay_mot


HET = re.compile(r"hit your .{0,20}limit|usage limit|session limit|limit reached|Not logged in", re.I)


def ram_trong() -> float:
    class M(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong)] + [(f"x{i}", ctypes.c_ulonglong) for i in range(7)]
    m = M()
    m.dwLength = ctypes.sizeof(m)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.x1 / 2**30


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--iteration", type=int, default=1)
    ap.add_argument("--skill", default="")
    ap.add_argument("--ca", default="")
    ap.add_argument("--luong", type=int, default=3)
    ap.add_argument("--ram-toi-thieu", type=float, default=1.2)
    ap.add_argument("--toi-da", type=int, default=0, help="số ca tối đa của lần chạy này, 0 là hết")
    ap.add_argument("--model", default="sonnet")
    a = ap.parse_args()
    viec = []
    for s in (a.skill.split(",") if a.skill else sorted(p.name for p in SRC.glob("hr-*"))):
        for ca in sorted(p for p in (SRC / s / "evals").iterdir() if p.is_dir()):
            if a.ca and ca.name not in a.ca.split(","):
                continue
            if not a.skill and "bo_nao_thu_30" not in (ca / "case.yaml").read_text(encoding="utf-8"):
                continue
            kq = WS / s / f"iteration-{a.iteration}" / ca.name / "with_skill" / "ket_qua.md"
            if kq.exists() and kq.stat().st_size > 20:
                continue
            viec.append((s, ca))
    con_lai = len(viec)
    viec = viec[:a.toi_da] if a.toi_da else viec
    print(len(viec), "ca trên", con_lai, "ca còn lại", flush=True)
    dung = threading.Event()

    def mot(v):
        if dung.is_set():
            return 0
        while ram_trong() < a.ram_toi_thieu:
            time.sleep(10)
        try:
            kq = chay_mot(v[0], v[1], a.iteration, True, 40, a.model)
            tep = WS / v[0] / f"iteration-{a.iteration}" / v[1].name / "with_skill" / "ket_qua.md"
            if HET.search(tep.read_text(encoding="utf-8")[:300]):
                tep.unlink()
                dung.set()
                print("DỪNG: hết hạn mức sử dụng", flush=True)
                return 0
        except Exception as e:  # noqa: BLE001
            kq = {"ca": v[1].name, "loi": f"{type(e).__name__}: {str(e)[:200]}"}
        kq["skill"], kq["model"] = v[0], a.model
        with (WS / "_KET_QUA_LO.jsonl").open("a", encoding="utf-8") as f:
            f.write(json.dumps({**kq, "iteration": a.iteration}, ensure_ascii=False) + "\n")
        return kq.get("usd", 0)

    with ThreadPoolExecutor(max_workers=min(4, a.luong)) as ex:
        tong = sum(ex.map(mot, viec))
    print(f"XONG {len(viec)} ca, chi phí {tong:.2f} USD", flush=True)


if __name__ == "__main__":
    main()
