"""Skill 32 hr-xay-thang-luong (chủ), 33 gọi: kiểm thang lương với lương tối thiểu, khoảng cách bậc; so thang cũ, mới; xếp bậc từng mã.

Lương tối thiểu đọc DL05 › TS-LTT theo ngày áp dụng và vùng. Mức từng bậc do Giám đốc, Tổng Giám đốc quyết: script chỉ kiểm.
Dùng:
  python thang_luong.py kiem --thang <NHOM,BAC,MUC[,TY_LE_GHI]> --dl05 … --ngay 01/01/2027 --vung "Vùng I"
  python thang_luong.py so-sanh --cu <tệp> --moi <tệp>
  python thang_luong.py xep-bac --nguoi <MA_NS,NHOM,BAC,LUONG_HIEN_TAI> --thang <tệp> --dl05 … --ngay … --vung "Vùng I"
BAC ghi số hoặc La Mã I–X. Mã thoát 0 đạt; 1 có điểm phải sửa; 2 lỗi.
"""
from __future__ import annotations

import argparse
import json
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ngay_lam_viec import doc_ngay  # noqa: E402
from so_tien import ThieuDuLieu, can_cot, doc, so_vn, tham_so_ngay, tien, tron  # noqa: E402
from tham_so import doc_bang  # noqa: E402

LA_MA = {"I": 1, "II": 2, "III": 3, "IV": 4, "V": 5, "VI": 6, "VII": 7, "VIII": 8, "IX": 9, "X": 10}


def bac_so(b) -> int:
    b = str(b).strip().upper().removesuffix(".0")
    if b in LA_MA:
        return LA_MA[b]
    if b.isdigit():
        return int(b)
    raise ThieuDuLieu(f"Bậc '{b}' không đọc được")


def doc_thang(bang: list[dict]) -> dict[tuple[str, int], dict]:
    can_cot(bang, "NHOM", "BAC", "MUC")
    ra = {}
    for r in bang:
        k = (r["NHOM"], bac_so(r["BAC"]))
        m = so_vn(r["MUC"])
        if k in ra:
            raise ThieuDuLieu(f"Nhóm {k[0]} bậc {k[1]} có hai dòng")
        if m is None:
            raise ThieuDuLieu(f"Nhóm {k[0]} bậc {k[1]} chưa có mức tiền")
        ra[k] = {"muc": m, "ghi": so_vn(r.get("TY_LE_GHI", "") if str(r.get("TY_LE_GHI", "")).strip() not in ("—", "-") else "")}
    return ra


def kiem(thang: dict, ltt: Decimal) -> dict:
    ra, loi = [], []
    for nhom in dict.fromkeys(k[0] for k in thang):
        truoc = None
        for b in sorted(k[1] for k in thang if k[0] == nhom):
            o = thang[(nhom, b)]
            dong = {"nhom": nhom, "bac": b, "muc": tien(o["muc"])}
            if o["muc"] < ltt:
                loi.append(f"{nhom} bậc {b}: {tien(o['muc'])} thấp hơn lương tối thiểu {tien(ltt)}, thiếu {tien(ltt - o['muc'])} đồng")
            if truoc:
                if b != truoc[0] + 1:
                    loi.append(f"{nhom}: thiếu bậc giữa {truoc[0]} và {b}")
                tl = (o["muc"] / truoc[1] - 1) * 100
                dong["tang_so_bac_truoc"] = round(float(tl), 2)
                if o["muc"] <= truoc[1]:
                    loi.append(f"{nhom} bậc {b}: không cao hơn bậc {truoc[0]}")
                if o["ghi"] is not None:
                    ghi = o["ghi"] * 100 if abs(o["ghi"]) < 1 else o["ghi"]
                    if abs(ghi - tl) > Decimal("0.1"):
                        loi.append(f"{nhom} bậc {b}: bảng ghi tăng {round(float(ghi), 2)}%, tính lại là {round(float(tl), 2)}%")
            truoc = (b, o["muc"])
            ra.append(dong)
    return {"luong_toi_thieu": tien(ltt), "thang": ra, "phai_sua": loi, "ket_luan": "ĐẠT" if not loi else "CHƯA ĐẠT"}


def so_sanh(cu: dict, moi: dict) -> dict:
    ra, giam = [], []
    for k in sorted(set(cu) | set(moi)):
        a, b = cu.get(k, {}).get("muc"), moi.get(k, {}).get("muc")
        ra.append({"nhom": k[0], "bac": k[1], "cu": None if a is None else tron(a), "moi": None if b is None else tron(b),
                   "chenh": None if a is None or b is None else tron(b - a)})
        if a is not None and b is not None and b < a:
            giam.append(f"{k[0]} bậc {k[1]} giảm {tien(a - b)} đồng")
        if b is None:
            giam.append(f"{k[0]} bậc {k[1]} có ở thang cũ, không có ở thang mới")
    return {"bang": ra, "phai_xem": giam}


def xep_bac(nguoi: list[dict], thang: dict, ltt: Decimal) -> dict:
    can_cot(nguoi, "MA_NS", "NHOM", "BAC", "LUONG_HIEN_TAI")
    ra, viec = [], []
    for r in nguoi:
        ht = so_vn(r["LUONG_HIEN_TAI"])
        if ht is None or not str(r["BAC"]).strip():
            viec.append({"ma": r["MA_NS"], "van_de": "thiếu mức lương hiện tại hoặc bậc"})
            continue
        o = thang.get((r["NHOM"], bac_so(r["BAC"])))
        if not o:
            viec.append({"ma": r["MA_NS"], "van_de": f"nhóm {r['NHOM']} bậc {r['BAC']} không có trong thang"})
            continue
        moi = max(o["muc"], ht)
        dong = {"ma": r["MA_NS"], "nhom": r["NHOM"], "bac": bac_so(r["BAC"]), "cu": tron(ht), "theo_thang": tron(o["muc"]), "de_xuat": tron(moi), "chenh": tron(moi - ht)}
        if o["muc"] < ht:
            viec.append({"ma": r["MA_NS"], "van_de": f"thang mới thấp hơn lương đang hưởng {tien(ht - o['muc'])} đồng: giữ mức cũ, hỏi cách xếp bậc"})
        if moi < ltt:
            viec.append({"ma": r["MA_NS"], "van_de": f"mức đề xuất dưới lương tối thiểu {tien(ltt - moi)} đồng: phải nâng"})
        ra.append(dong)
    return {"bang": ra, "tong_tang_thang": sum(x["chenh"] for x in ra), "phai_xem": viec, "ket_luan": "ĐẠT" if not viec else f"CÒN {len(viec)} người phải xem"}


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="lenh", required=True)
    a, b, c = sub.add_parser("kiem"), sub.add_parser("so-sanh"), sub.add_parser("xep-bac")
    b.add_argument("--cu", required=True)
    b.add_argument("--moi", required=True)
    c.add_argument("--nguoi", required=True)
    for s in (a, c):
        for x in ("--thang", "--dl05", "--ngay", "--vung"):
            s.add_argument(x, required=True)
    n = p.parse_args(argv)
    try:
        if n.lenh == "so-sanh":
            kq = so_sanh(doc_thang(doc(n.cu)), doc_thang(doc(n.moi)))
            ma = 1 if kq["phai_xem"] else 0
        else:
            tai = doc_ngay(n.ngay)
            if not tai:
                raise ThieuDuLieu("Ngày áp dụng không đọc được")
            ltt, th = tham_so_ngay(doc_bang(n.dl05), "TS-LTT", tai, n.vung), doc_thang(doc(n.thang))
            kq = kiem(th, ltt) if n.lenh == "kiem" else xep_bac(doc(n.nguoi), th, ltt)
            ma = 0 if kq["ket_luan"] == "ĐẠT" else 1
        print(json.dumps(kq, ensure_ascii=False, indent=1))
        return ma
    except ThieuDuLieu as e:
        print(json.dumps({"loi": str(e)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    sys.exit(main())
