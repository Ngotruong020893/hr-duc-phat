"""Skill 31 hr-tinh-thue-tncn: khấu trừ thuế thu nhập cá nhân hằng tháng từ tiền lương, tiền công của người cư trú.

Giảm trừ, biểu thuế, mức khấu trừ vãng lai đọc từ DL05 theo ngày trả thu nhập (TS-GTGC, TS-BIEUTHUE-BAC*, TS-THUE-KHAUTRU-VANGLAI,
TS-THUE-VANGLAI-NGUONG). Tệp vào: MA_NS, PHAP_NHAN, LOAI, THU_NHAP, MIEN_THUE, BAO_HIEM, SO_NPT, GIAM_KHAC.
  LOAI: HOPDONG (hợp đồng từ 3 tháng, luỹ tiến) | VANGLAI (dưới 3 tháng hoặc không ký hợp đồng) | KHONGCUTRU (dừng, hỏi Kế toán)
  THU_NHAP: tổng tiền chi trả trong tháng. MIEN_THUE: phần miễn thuế hoặc không tính thuế, có bảng kê. SO_NPT trống: vào mục thiếu.
Dùng: python thue_tncn.py thang --dl05 <tệp> --ds <tệp> --ngay <ngày trả lương>
      python thue_tncn.py nguoi --dl05 <tệp> --ngay … --thu-nhap … --mien-thue 0 --bao-hiem … --npt 0
Mã thoát 0; 1 có dòng thiếu; 2 lỗi.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ngay_lam_viec import doc_ngay  # noqa: E402
from so_tien import ThieuDuLieu, can_cot, doc, so_vn, tham_so_ngay, tron  # noqa: E402
from tham_so import doc_bang, tra  # noqa: E402


def doc_bieu(dl05: list[dict], tai: date) -> list[tuple[Decimal | None, Decimal]]:
    """[(mức trên của bậc theo đồng, thuế suất %)…], bậc cuối mức trên là None. Đọc mốc từ cột PHAM_VI."""
    ds = sorted(tra(dl05, "TS-BIEUTHUE-BAC", tai), key=lambda r: int(re.search(r"(\d+)$", r["MA_TS"]).group(1)))
    if not ds:
        raise ThieuDuLieu(f"DL05 không có biểu thuế ĐÃ TRA còn hiệu lực tại {tai:%d/%m/%Y}: chuyển hr-kiem-phap-ly tra")
    ra, duoi = [], Decimal(0)
    for i, r in enumerate(ds):
        moc = [so_vn(x) * 1_000_000 for x in re.findall(r"\d+(?:,\d+)?", r["PHAM_VI"])]
        cuoi = i == len(ds) - 1
        if (cuoi and moc != [duoi]) or (not cuoi and i and (len(moc) != 2 or moc[0] != duoi)) or (i == 0 and not cuoi and len(moc) != 1):
            raise ThieuDuLieu(f"Biểu thuế trong DL05 không liền bậc ở {r['MA_TS']} ('{r['PHAM_VI']}')")
        tren = None if cuoi else moc[-1]
        ra.append((tren, so_vn(r["GIA_TRI"])))
        duoi = tren
    return ra


def luy_tien(tntt, bieu) -> Decimal:
    thue, duoi = Decimal(0), Decimal(0)
    for tren, ts in bieu:
        if tntt <= duoi:
            break
        thue += ((tntt if tren is None else min(tntt, tren)) - duoi) * ts / 100
        duoi = tren if tren is not None else tntt
    return thue


def tinh_nguoi(thu_nhap, mien_thue, bao_hiem, npt: int, ts: dict, giam_khac=0) -> dict:
    chiu = Decimal(thu_nhap) - Decimal(mien_thue)
    if chiu < 0:
        raise ThieuDuLieu("Phần miễn thuế lớn hơn thu nhập: kiểm lại bảng kê")
    gt = ts["BANTHAN"] + ts["NPT"] * npt
    tntt = max(Decimal(0), chiu - gt - Decimal(bao_hiem) - Decimal(giam_khac))
    return {"chiu_thue": tron(chiu), "giam_tru": tron(gt), "bao_hiem": tron(bao_hiem), "giam_khac": tron(giam_khac),
            "tinh_thue": tron(tntt), "thue": tron(luy_tien(tntt, ts["BIEU"]))}


def lay_tham_so(dl05: list[dict], tai: date) -> dict:
    return {"BANTHAN": tham_so_ngay(dl05, "TS-GTGC", tai, "bản thân"), "NPT": tham_so_ngay(dl05, "TS-GTGC", tai, "phụ thuộc"),
            "BIEU": doc_bieu(dl05, tai)}


def thang(ds: list[dict], dl05: list[dict], tai: date) -> dict:
    can_cot(ds, "MA_NS", "PHAP_NHAN", "LOAI", "THU_NHAP", "MIEN_THUE", "BAO_HIEM", "SO_NPT")
    ts = lay_tham_so(dl05, tai)
    dong, thieu, tong = [], [], {}
    for r in ds:
        ma, pn, loai = r["MA_NS"], r["PHAP_NHAN"], str(r["LOAI"]).upper()
        tn, mien, bh = so_vn(r["THU_NHAP"]), so_vn(r["MIEN_THUE"]), so_vn(r["BAO_HIEM"])
        con = [t for t, v in (("thu nhập", tn), ("phần miễn thuế (không có thì ghi 0)", mien)) if v is None]
        if loai == "HOPDONG":
            con += [t for t, v in (("bảo hiểm đã trừ", bh), ("số người phụ thuộc đã đăng ký", so_vn(r["SO_NPT"]))) if v is None]
        elif loai != "VANGLAI":
            con.append("loại hợp đồng" if not loai else f"cách tính cho loại {loai}: hỏi Kế toán")
        if con:
            thieu.append({"ma": ma, "phap_nhan": pn, "thieu": ", ".join(con)})
            continue
        if loai == "HOPDONG":
            k = tinh_nguoi(tn, mien, bh, int(so_vn(r["SO_NPT"])), ts, so_vn(r.get("GIAM_KHAC", "")) or 0)
        else:
            ng, tl = tham_so_ngay(dl05, "TS-THUE-VANGLAI-NGUONG", tai), tham_so_ngay(dl05, "TS-THUE-KHAUTRU-VANGLAI", tai)
            chiu = tn - mien
            k = {"chiu_thue": tron(chiu), "giam_tru": 0, "bao_hiem": 0, "giam_khac": 0, "tinh_thue": tron(chiu),
                 "thue": tron(chiu * tl / 100) if chiu >= ng else 0}
        dong.append({"ma": ma, "phap_nhan": pn, "loai": loai, **k})
        t = tong.setdefault(pn, {"so_nguoi": 0, "so_nguoi_co_thue": 0, "chiu_thue": 0, "thue": 0})
        t["so_nguoi"] += 1
        t["so_nguoi_co_thue"] += 1 if k["thue"] else 0
        t["chiu_thue"] += k["chiu_thue"]
        t["thue"] += k["thue"]
    return {"ngay_tra": f"{tai:%d/%m/%Y}", "dong": dong, "tong": tong, "thieu": thieu}


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="lenh", required=True)
    a = sub.add_parser("thang")
    a.add_argument("--ds", required=True)
    b = sub.add_parser("nguoi")
    for x in ("--thu-nhap", "--mien-thue", "--bao-hiem", "--npt"):
        b.add_argument(x, required=True)
    for s in (a, b):
        s.add_argument("--dl05", required=True)
        s.add_argument("--ngay", required=True)
    n = p.parse_args(argv)
    try:
        tai = doc_ngay(n.ngay)
        if not tai:
            raise ThieuDuLieu("Ngày trả thu nhập không đọc được")
        dl05 = doc_bang(n.dl05)
        kq = thang(doc(n.ds), dl05, tai) if n.lenh == "thang" else tinh_nguoi(
            so_vn(n.thu_nhap), so_vn(n.mien_thue), so_vn(n.bao_hiem), int(n.npt), lay_tham_so(dl05, tai))
        print(json.dumps(kq, ensure_ascii=False, indent=1))
        return 1 if kq.get("thieu") else 0
    except ThieuDuLieu as e:
        print(json.dumps({"loi": str(e)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    sys.exit(main())
