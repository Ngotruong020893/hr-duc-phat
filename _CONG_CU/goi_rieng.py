"""Đóng và khôi phục gói dữ liệu riêng có mã hóa (gpg, AES-256). Gói luôn nằm ngoài thư mục Git.

goi_rieng.py dong      <cau_hinh.json> <thư mục gói> --tep-khoa <tệp>   đóng gói theo cấu hình riêng
goi_rieng.py kiem      <thư mục gói>                                    kiểm dung lượng và SHA-256 của gói, không cần khóa
goi_rieng.py khoi-phuc <thư mục gói> --dich NHOM=<thư mục> [...] --tep-khoa <tệp>   (hoặc --khoa-stdin)
goi_rieng.py doi-chieu <thư mục gói> --dich NHOM=<thư mục> [...] --tep-khoa <tệp>   chỉ so, không ghi

Khôi phục không ghi đè: tệp đã có và giống thì bỏ qua; đã có mà khác thì giữ nguyên bản đang có và báo.
Không in khóa, không in tên tệp; chi tiết xung đột ghi vào tệp riêng do --bao-cao chỉ định.
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

PHIEN_BAN = 1
DANH_MUC = "__DANH_MUC__.json"
KHOI = 1 << 20


def dai(p: Path) -> str:
    """Đường dẫn dài trên Windows."""
    s = os.path.abspath(p)
    return "\\\\?\\" + s if os.name == "nt" and not s.startswith("\\\\") else s


def tim_gpg() -> str:
    for x in (shutil.which("gpg"), r"C:\Program Files\Git\usr\bin\gpg.exe", os.path.expandvars(r"%LOCALAPPDATA%\Programs\Git\usr\bin\gpg.exe")):
        if x and Path(x).exists():
            return x
    raise SystemExit("Không thấy gpg. Cài Git for Windows (có kèm gpg) rồi chạy lại.")


def bam(p: Path) -> tuple[str, int]:
    h, n = hashlib.sha256(), 0
    with open(dai(p), "rb") as f:
        while b := f.read(KHOI):
            h.update(b)
            n += len(b)
    return h.hexdigest(), n


def so_ban_ghi(p: Path) -> int | None:
    """Số dòng dữ liệu của csv (trừ dòng tiêu đề) và jsonl; loại khác trả None."""
    duoi = p.suffix.lower()
    try:
        if duoi == ".jsonl":
            with open(dai(p), "rb") as f:
                return sum(1 for d in f if d.strip())
        if duoi == ".csv":
            csv.field_size_limit(1 << 30)
            with open(dai(p), encoding="utf-8-sig", errors="replace", newline="") as f:
                return max(0, sum(1 for d in csv.reader(f) if d) - 1)
    except (csv.Error, OSError):
        return None
    return None


def dong(a) -> int:
    ch = json.loads(Path(a.cau_hinh).read_text(encoding="utf-8"))
    ra, tam = Path(a.goi), Path(ch["tam"])
    k = Path(a.tep_khoa).read_bytes()
    if not k or k != k.strip():  # gpg tính cả ký tự xuống dòng kiểu Windows vào khóa: gõ tay sẽ không mở được
        raise SystemExit("Tệp khóa trống hoặc có khoảng trắng, dấu xuống dòng. Chỉ để đúng chuỗi khóa.")
    ra.mkdir(parents=True, exist_ok=True)
    gpg, dau = tim_gpg(), {"phien_ban_goi": PHIEN_BAN, "ngay": time.strftime("%Y-%m-%d %H:%M"), "phan": []}
    tep_dau = ra / "GOI.json"
    if tep_dau.exists():
        dau["phan"] = json.loads(tep_dau.read_text(encoding="utf-8"))["phan"]
    loi = 0
    for ph in ch["phan"]:
        if a.phan and ph["ten"] not in a.phan:
            continue
        goc, bo, chi, tru = Path(ph["goc"]), set(ph.get("bo_ten", [])), ph.get("chi"), set(ph.get("tru", []))
        ds, bo_qua, moc = [], collections.Counter(), time.time() - 86400
        for r, tm, fs in os.walk(dai(goc)):
            rel = Path(os.path.relpath(r, dai(goc)))
            for d in list(tm):
                p = rel / d
                if d in bo or p.as_posix() in tru or (r == dai(goc) and chi and d not in chi) or os.path.islink(os.path.join(r, d)) or os.path.isjunction(os.path.join(r, d)):
                    if r != dai(goc) or d in bo or not chi:
                        bo_qua["thư mục " + d] += 1
                    tm.remove(d)
            if not tm and not fs:
                ds.append((rel.as_posix() + "/", None))
            for f in fs:
                p = rel / f
                if f in bo or p.as_posix() in tru:
                    bo_qua["tệp " + f] += 1
                elif not (chi and rel == Path(".") and f not in chi):
                    ds.append((p.as_posix(), Path(r) / f))
        dm, nguon = {"phien_ban_goi": PHIEN_BAN, "nhom": ph["nhom"], "bo_qua": bo_qua, "tep": []}, []
        for i, (ten, p) in enumerate(sorted(ds)):
            if p is None:
                dm["tep"].append([ten, 0, "", 0, None])
                nguon.append(None)
                continue
            st = os.stat(p)
            if ph.get("chup", True) and st.st_mtime > moc and st.st_size < 300 << 20:  # tệp còn đang được ghi: chụp lại trước rồi mới băm
                q = tam / ph["ten"] / str(i)
                q.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(p, q)
                p = q
            h, n = bam(p)
            goc_p = Path(ten)
            dm["tep"].append([ten, n, h, int(st.st_mtime), so_ban_ghi(p) if goc_p.suffix.lower() == p.suffix.lower() else dem_theo_duoi(p, goc_p.suffix)])
            nguon.append(p)
        tong = sum(t[1] for t in dm["tep"])
        dich = ra / (ph["ten"] + ".tar.gpg")
        cmd = [gpg, "--batch", "--yes", "--quiet", "--no-symkey-cache", "--pinentry-mode", "loopback", "--passphrase-file", a.tep_khoa, "--symmetric", "--cipher-algo", "AES256",
               "--s2k-digest-algo", "SHA512", "--s2k-count", "65011712", "--compress-algo", ph.get("nen", "zlib"), "-z", "3" if ph.get("nen", "zlib") != "none" else "0", "-o", str(dich)]
        g = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        doi = 0
        with tarfile.open(fileobj=g.stdin, mode="w|", format=tarfile.PAX_FORMAT, bufsize=KHOI) as t:
            b = json.dumps(dm, ensure_ascii=False).encode()
            ti = tarfile.TarInfo(DANH_MUC)
            ti.size = len(b)
            t.addfile(ti, io.BytesIO(b))
            for (ten, n, h, mt, _), p in zip(dm["tep"], nguon):
                ti = tarfile.TarInfo(ten.rstrip("/"))
                ti.mtime = mt
                if p is None:
                    ti.type = tarfile.DIRTYPE
                    t.addfile(ti)
                    continue
                ti.size = n
                with open(dai(p), "rb") as f:
                    doc = DocBam(f)
                    t.addfile(ti, doc)
                doi += doc.h.hexdigest() != h
        g.stdin.close()
        if g.wait() or doi:
            print(f"{ph['ten']}: LỖI, gpg {g.returncode}, {doi} tệp đổi khi đang đóng gói. Chạy lại phần này.", flush=True)
            loi = 1
            continue
        h, n = bam(dich)
        dau["phan"] = [x for x in dau["phan"] if x["ten"] != ph["ten"]] + [{"ten": ph["ten"], "nhom": ph["nhom"], "tep": dich.name, "byte": n, "sha256": h, "so_tep": sum(p is not None for p in nguon), "byte_goc": tong}]
        tep_dau.write_text(json.dumps(dau, ensure_ascii=False, indent=1), encoding="utf-8")
        shutil.rmtree(tam / ph["ten"], ignore_errors=True)
        print(f"{ph['ten']}: {sum(p is not None for p in nguon)} tệp, {tong:,} byte, {sum(t[4] or 0 for t in dm['tep'])} bản ghi; bỏ qua {dict(bo_qua)}", flush=True)
    return loi


def dem_theo_duoi(p: Path, duoi: str) -> int | None:
    if duoi.lower() not in (".csv", ".jsonl"):
        return None
    q = p.with_name(p.name + duoi)
    os.replace(p, q)
    n = so_ban_ghi(q)
    os.replace(q, p)
    return n


class DocBam:
    def __init__(self, f):
        self.f, self.h = f, hashlib.sha256()

    def read(self, n=-1):
        b = self.f.read(n)
        self.h.update(b)
        return b


def doc_dau(goi: Path) -> dict:
    d = json.loads((goi / "GOI.json").read_text(encoding="utf-8"))
    if d["phien_ban_goi"] != PHIEN_BAN:
        raise SystemExit(f"Gói phiên bản {d['phien_ban_goi']}, công cụ này chỉ đọc phiên bản {PHIEN_BAN}. Lấy bản mã mới nhất từ GitHub.")
    return d


def kiem(goi: Path, phan=None) -> int:
    loi = 0
    for x in doc_dau(goi)["phan"]:
        if phan and x["nhom"] not in phan:
            continue
        p = goi / x["tep"]
        dat = p.exists() and p.stat().st_size == x["byte"] and bam(p)[0] == x["sha256"]
        loi += not dat
        print(f"{'ĐẠT' if dat else 'HỎNG HOẶC THIẾU':16}{x['ten']}", flush=True)
    return loi


def khoi_phuc(a, ghi: bool) -> int:
    goi, dich = Path(a.goi), {}
    for x in a.dich:
        k, v = x.split("=", 1)
        dich[k] = Path(v)
    dau = doc_dau(goi)
    if kiem(goi, set(dich)):
        print("Gói hỏng hoặc chép thiếu. Chép lại gói rồi chạy lại. Chưa ghi gì.")
        return 2
    if ghi:
        can = collections.Counter()
        for x in dau["phan"]:
            if x["nhom"] in dich:
                can[os.path.splitdrive(os.path.abspath(dich[x["nhom"]]))[0] + os.sep] += x["byte_goc"]
        for o, n in can.items():
            if shutil.disk_usage(o).free < n * 1.1 + (1 << 30):
                print(f"Ổ {o} không đủ chỗ: cần khoảng {n * 1.1 / 1e9 + 1:.1f} GB trống. Chưa ghi gì.")
                return 2
    khoa = sys.stdin.readline().rstrip("\r\n").encode() if a.khoa_stdin else Path(a.tep_khoa).read_bytes().splitlines()[0]
    gpg, bao, ma = tim_gpg(), [], 0
    for x in dau["phan"]:
        if x["nhom"] not in dich:
            continue
        g = subprocess.Popen([gpg, "--batch", "--quiet", "--no-symkey-cache", "--pinentry-mode", "loopback", "--passphrase-fd", "0", "--decrypt", str(goi / x["tep"])],
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        g.stdin.write(khoa + b"\n")
        g.stdin.close()
        try:
            k, dm = mot_phan(g.stdout, dich[x["nhom"]], ghi, bao)
            while g.stdout.read(KHOI):
                pass
        except (tarfile.ReadError, EOFError):
            g.wait()
            print(f"{x['ten']}: không giải mã được. Kiểm lại khóa.")
            return 3
        if g.wait():
            print(f"{x['ten']}: gpg báo gói không toàn vẹn.")
            return 3
        thieu = len([t for t in dm["tep"] if t[2]]) - k["moi"] - k["giong"] - k["khac"] - k["hong"]
        ma |= bool(k["khac"] or k["hong"] or k["thieu"] or thieu)
        print(f"{x['ten']}: trong gói {x['so_tep']} tệp, {k['ban_ghi_goi']} bản ghi | {'ghi mới' if ghi else 'chưa có ở đích'} {k['moi'] if ghi else k['thieu']} | đã có và giống {k['giong']} | "
              f"đã có nhưng khác, giữ nguyên {k['khac']} | hỏng {k['hong']} | đích khớp {k['moi'] + k['giong']} tệp, {k['byte_dich']:,} byte, {k['ban_ghi_dich']} bản ghi", flush=True)
    if a.bao_cao and bao:
        Path(a.bao_cao).write_text("\n".join(bao), encoding="utf-8")
        print("Danh sách tệp lệch ghi ở tệp báo cáo riêng.")
    return ma


def mot_phan(luong, goc: Path, ghi: bool, bao: list[str]):
    k = collections.Counter()
    with tarfile.open(fileobj=luong, mode="r|", bufsize=KHOI) as t:
        dau = t.next()
        if dau is None or dau.name != DANH_MUC:
            raise tarfile.ReadError("sai khuôn")
        dm = json.loads(t.extractfile(dau).read())
        if dm["phien_ban_goi"] != PHIEN_BAN:
            raise SystemExit("Danh mục trong gói khác phiên bản.")
        tra = {x[0].rstrip("/"): x for x in dm["tep"]}
        k["ban_ghi_goi"] = sum(x[4] or 0 for x in dm["tep"])
        for m in t:
            if m.name == DANH_MUC:
                continue
            ten, n, h, mt, bg = tra[m.name]
            if ten.startswith(("/", "\\")) or ":" in ten or ".." in Path(ten).parts:
                raise SystemExit("Gói có đường dẫn không an toàn, dừng.")
            p = goc / ten
            if m.isdir():
                if ghi:
                    os.makedirs(dai(p), exist_ok=True)
                continue
            if os.path.exists(dai(p)):
                giong = os.path.getsize(dai(p)) == n and bam(p)[0] == h
                k["giong" if giong else "khac"] += 1
                if not giong:
                    bao.append(f"KHÁC\t{ten}")
                    continue
            elif not ghi:
                k["thieu"] += 1
                bao.append(f"THIẾU\t{ten}")
                continue
            else:
                os.makedirs(dai(p.parent), exist_ok=True)
                q, d = p.with_name(p.name[:80] + ".dang-chep"), DocBam(t.extractfile(m))
                with open(dai(q), "wb") as f:
                    shutil.copyfileobj(d, f, KHOI)
                if d.h.hexdigest() != h:
                    os.remove(dai(q))
                    k["hong"] += 1
                    bao.append(f"HỎNG\t{ten}")
                    continue
                os.utime(dai(q), (mt, mt))
                os.replace(dai(q), dai(p))
                k["moi"] += 1
            k["byte_dich"] += os.path.getsize(dai(p))
            k["ban_ghi_dich"] += (so_ban_ghi(p) or 0) if bg is not None else 0
    return k, dm


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = a.add_subparsers(dest="lenh", required=True)
    d = s.add_parser("dong")
    d.add_argument("cau_hinh")
    d.add_argument("goi")
    d.add_argument("--tep-khoa", required=True)
    d.add_argument("--phan", nargs="*")
    s.add_parser("kiem").add_argument("goi")
    for ten in ("khoi-phuc", "doi-chieu"):
        p = s.add_parser(ten)
        p.add_argument("goi")
        p.add_argument("--dich", action="append", required=True)
        p.add_argument("--bao-cao")
        n = p.add_mutually_exclusive_group(required=True)
        n.add_argument("--tep-khoa")
        n.add_argument("--khoa-stdin", action="store_true")
    x = a.parse_args()
    if x.lenh == "dong":
        return dong(x)
    if x.lenh == "kiem":
        return 2 if kiem(Path(x.goi)) else 0
    return khoi_phuc(x, x.lenh == "khoi-phuc")


if __name__ == "__main__":
    raise SystemExit(main())
