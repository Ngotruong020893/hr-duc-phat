"""Skill 53 hr-khao-sat-gan-ket: tổng hợp phiếu khảo sát và phiếu thôi việc mà không làm lộ người trả lời.

Chặn lộ danh tính:
- Dưới --toi-thieu người trả lời: không tính điểm, không in câu nào.
- Nhóm dưới --toi-thieu người được gộp. Nếu chỉ ẩn một nhóm nhỏ thì lấy tổng trừ các nhóm còn lại vẫn suy ra được, nên
  gộp thêm nhóm nhỏ kế tiếp cho đến khi nhóm gộp đủ số.
- Chủ đề dưới --toi-thieu người trả lời (như câu chỉ dành cho kho): ẩn điểm. Nếu chỉ một nhóm thiếu người ở chủ đề đó thì
  ẩn chủ đề ấy ở mọi nhóm, vì lấy điểm chung trừ các nhóm còn lại vẫn suy ra được.
- Cột nhận dạng (họ tên, mã, email, điện thoại, dấu thời gian) làm script dừng: bỏ cột rồi chạy lại.
- Câu trả lời mở: quét họ tên, số, email bằng che_danh; câu còn dấu hiệu nhận dạng không được in, chỉ báo số dòng.
- Ngưỡng ẩn danh không hạ xuống dưới 5.

CSV khảo sát: mỗi dòng một người; cột câu hỏi tên C01, C02… (điểm 1–5, bỏ trống nếu không trả lời); cột câu mở bắt đầu
bằng MO (MO1…); tuỳ chọn cột NHOM. Bảng câu hỏi (CSV): CAU,CHU_DE,NOI_DUNG,DAO_CHIEU (x nếu điểm cao là xấu).
CSV phiếu thôi việc: cột LY_DO (nhiều lý do cách nhau bằng dấu ;), tuỳ chọn cột MO*.

Dùng:
  python khao_sat.py tong-hop --tra-loi <kq.csv> --cau-hoi <cau.csv> --so-moi 26 [--toi-thieu 5] [--ky-truoc <json kỳ trước>]
  python khao_sat.py thoi-viec --phieu <phieu.csv> --so-nghi 7 [--toi-thieu 5]
In JSON. Mã thoát 0; 2 khi quá ít người trả lời hoặc còn dữ liệu nhận dạng.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from che_danh import quet  # noqa: E402

NGUONG = 5
NHAN_DANG = re.compile(r"\b(ho ten|ho va ten|ten|ma ns|ma nhan su|ma nv|email|thu dien tu|dien thoai|sdt|zalo|timestamp|"
                       r"dau thoi gian|cccd|ngay sinh)\b")


def khong_dau(s: str) -> str:
    s = unicodedata.normalize("NFD", s.replace("đ", "d").replace("Đ", "D"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn").replace("_", " ").lower()


def doc(p: str) -> tuple[list[str], list[dict]]:
    with open(p, encoding="utf-8-sig", newline="") as f:
        r = csv.DictReader(f)
        ds = [{(k or "").strip(): (v or "").strip() for k, v in d.items() if k} for d in r]
        return [c.strip() for c in (r.fieldnames or [])], [d for d in ds if any(d.values())]


def cot_nhan_dang(cot: list[str]) -> list[str]:
    return [c for c in cot if NHAN_DANG.search(khong_dau(c))]


def dung(*loi: str) -> dict:
    return {"ket_luan": "DỪNG", "loi": list(loi)}


def gop_nhom(dem: Counter, toi_thieu: int) -> dict[str, str]:
    """Nhóm gốc → nhóm báo cáo. Rỗng nếu không tách được nhóm nào an toàn."""
    thu_tu = sorted(dem, key=lambda n: (dem[n], n))
    gop = [n for n in thu_tu if dem[n] < toi_thieu]
    if not gop:
        return {n: n for n in dem}
    for n in thu_tu[len(gop):]:
        if sum(dem[x] for x in gop) >= toi_thieu:
            break
        gop.append(n)
    if len(gop) == len(thu_tu):
        return {}
    return {n: ("Nhóm gộp" if n in gop else n) for n in dem}


def cau_mo(ds: list[dict], cot: list[str]) -> dict:
    sach, giu_lai = [], set()
    for i, d in enumerate(ds, start=2):
        for c in cot:
            if d.get(c) and quet(d[c]):
                giu_lai.add(i)
            elif d.get(c):
                sach.append(d[c])
    return {"cau_tra_loi_mo": sorted(sach), "dong_con_dau_hieu_nhan_dang": sorted(giu_lai),
            "luu_y": "Diễn đạt lại khi trích: bỏ tên người, tên khách, sự việc chỉ một người biết"}


def diem(ds: list[dict], cau: list[dict], toi_thieu: int = NGUONG) -> dict[str, dict]:
    cd: dict[str, list[float]] = {}
    nguoi: dict[str, set[int]] = {}
    for c in cau:
        for i, d in enumerate(ds):
            v = d.get(c["CAU"], "")
            if not v:
                continue
            x = float(v.replace(",", "."))
            if not 1 <= x <= 5:
                raise SystemExit(f"LỖI: {c['CAU']} có điểm {v} ngoài thang 1–5")
            cd.setdefault(c["CHU_DE"], []).append(6 - x if (c.get("DAO_CHIEU") or "").lower() == "x" else x)
            nguoi.setdefault(c["CHU_DE"], set()).add(i)
    return {k: {"diem": round(sum(v) / len(v), 2), "so_luot": len(v), "so_nguoi": len(nguoi[k])} if len(nguoi[k]) >= toi_thieu
            else {"diem": None, "ly_do": f"Dưới {toi_thieu} người trả lời chủ đề này: không báo điểm"} for k, v in cd.items()}


def an_chu_de_thieu(theo_nhom: dict[str, dict]) -> list[str]:
    """Ẩn ở mọi nhóm các chủ đề có nhóm dưới ngưỡng. Trả về tên chủ đề đã ẩn."""
    an = sorted({k for g in theo_nhom.values() for k, v in g["diem_chu_de"].items() if v["diem"] is None})
    for g in theo_nhom.values():
        g["diem_chu_de"] = {k: v for k, v in g["diem_chu_de"].items() if k not in an}
    return an


def tong_hop(cot: list[str], ds: list[dict], cau: list[dict], so_moi: int, toi_thieu: int = NGUONG, ky_truoc: dict | None = None) -> dict:
    nd = cot_nhan_dang(cot)
    if nd:
        return dung(f"Tệp có cột nhận dạng người trả lời: {', '.join(nd)}. Bỏ các cột này rồi chạy lại")
    n = len(ds)
    if so_moi <= 0 or n > so_moi:
        return dung(f"{n} phiếu so với {so_moi} người được mời: kiểm số người mời, phiếu trùng")
    ty_le = round(n * 100 / so_moi, 1)
    if n < toi_thieu:
        return {"ket_luan": "QUÁ ÍT", "so_tra_loi": n, "so_moi": so_moi, "ty_le": ty_le,
                "loi": [f"Mới {n} người trả lời, dưới {toi_thieu}: không báo điểm, không trích câu nào. "
                        "Kéo dài thời gian, nhắc một lần, hỏi vì sao ít người trả lời"]}
    thieu = [c["CAU"] for c in cau if c["CAU"] not in cot]
    if thieu:
        return dung(f"Tệp trả lời thiếu cột {', '.join(thieu)}")
    chung = diem(ds, cau, toi_thieu)
    xep = sorted(((k, v) for k, v in chung.items() if v["diem"] is not None), key=lambda kv: kv[1]["diem"])
    kq = {"ket_luan": "ĐỦ ĐỂ XEM XU HƯỚNG", "so_tra_loi": n, "so_moi": so_moi, "ty_le": ty_le, "diem_chu_de": chung,
          "ba_chu_de_thap_nhat": [k for k, _ in xep[:3]], "loi": []}
    if ky_truoc:
        cu = ky_truoc.get("diem_chu_de", {})
        kq["so_voi_ky_truoc"] = {k: round(v["diem"] - cu[k]["diem"], 2) for k, v in chung.items()
                                 if v["diem"] is not None and cu.get(k, {}).get("diem") is not None}
    else:
        kq["so_voi_ky_truoc"] = "Chưa có kỳ trước: lấy kỳ này làm gốc"
    if "NHOM" in cot:
        nhom = [d.get("NHOM") or "Không ghi nhóm" for d in ds]
        dem = Counter(nhom)
        bang = gop_nhom(dem, toi_thieu)
        if len(set(bang.values())) > 1:
            kq["theo_nhom"] = {g: {"so_nguoi": sum(dem[x] for x in bang if bang[x] == g),
                                   "diem_chu_de": diem([d for d, t in zip(ds, nhom) if bang[t] == g], cau, toi_thieu)}
                               for g in sorted(set(bang.values()))}
            an = an_chu_de_thieu(kq["theo_nhom"])
            if an:
                kq["chu_de_khong_tach_nhom"] = f"{', '.join(an)}: có nhóm dưới {toi_thieu} người trả lời, chỉ xem điểm chung"
            if "Nhóm gộp" in bang.values():
                kq["gop"] = "Đã gộp: " + ", ".join(sorted(x for x in bang if bang[x] == "Nhóm gộp"))
        else:
            kq["theo_nhom"] = f"Không tách nhóm: tách sẽ lộ nhóm dưới {toi_thieu} người"
    mo = [c for c in cot if c.upper().startswith("MO")]
    return kq | cau_mo(ds, mo) if mo else kq


def thoi_viec(cot: list[str], ds: list[dict], so_nghi: int, toi_thieu: int = NGUONG) -> dict:
    nd = cot_nhan_dang(cot)
    if nd:
        return dung(f"Tệp có cột nhận dạng: {', '.join(nd)}. Bỏ các cột này rồi chạy lại")
    if "LY_DO" not in cot:
        return dung("Thiếu cột LY_DO")
    if len(ds) < toi_thieu:
        return {"ket_luan": "QUÁ ÍT", "so_phieu": len(ds), "so_nghi": so_nghi,
                "loi": [f"Mới {len(ds)} phiếu, dưới {toi_thieu}: gộp nhiều kỳ cho đủ, chưa báo lý do"]}
    dem = Counter(x for d in ds for x in {y.strip() for y in d["LY_DO"].split(";")} if x)
    kq = {"ket_luan": "ĐỦ ĐỂ XEM XU HƯỚNG", "so_phieu": len(ds), "so_nghi": so_nghi,
          "ly_do": [{"ly_do": k, "so_nguoi_nhac": v} for k, v in sorted(dem.items(), key=lambda x: (-x[1], x[0])) if v > 1], "loi": []}
    mot = sum(v == 1 for v in dem.values())
    if mot:
        kq["ly_do_chi_mot_nguoi_nhac"] = f"{mot} lý do chỉ một người nhắc: không nêu tên lý do"
    mo = [c for c in cot if c.upper().startswith("MO")]
    return kq | cau_mo(ds, mo) if mo else kq


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="lenh", required=True)
    a = sub.add_parser("tong-hop")
    a.add_argument("--tra-loi", required=True)
    a.add_argument("--cau-hoi", required=True)
    a.add_argument("--so-moi", type=int, required=True)
    a.add_argument("--ky-truoc", default="")
    b = sub.add_parser("thoi-viec")
    b.add_argument("--phieu", required=True)
    b.add_argument("--so-nghi", type=int, required=True)
    for x in (a, b):
        x.add_argument("--toi-thieu", type=int, default=NGUONG)
    n = p.parse_args(argv)
    if n.toi_thieu < NGUONG:
        raise SystemExit(f"LỖI: không hạ ngưỡng ẩn danh xuống dưới {NGUONG}")
    if n.lenh == "tong-hop":
        cot, ds = doc(n.tra_loi)
        kq = tong_hop(cot, ds, doc(n.cau_hoi)[1], n.so_moi, n.toi_thieu,
                      json.loads(Path(n.ky_truoc).read_text(encoding="utf-8")) if n.ky_truoc else None)
    else:
        cot, ds = doc(n.phieu)
        kq = thoi_viec(cot, ds, n.so_nghi, n.toi_thieu)
    print(json.dumps(kq, ensure_ascii=False, indent=1))
    return 2 if kq["loi"] else 0


if __name__ == "__main__":
    sys.exit(main())
