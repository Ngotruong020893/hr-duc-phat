"""Skill 25 hr-ra-soat-kpi (chủ); 24 hr-xay-kpi, 27, 28 gọi: kiểm bộ chỉ tiêu, tính điểm và tiền KPI, ba chỉ báo cảnh báo.

Sàn, trần, danh mục được vượt trần, ngưỡng cảnh báo là chính sách ở DL08 hoặc quy chế: truyền vào, không ghi cứng.
Dùng:
  python kpi.py kiem-bo --bo <KHOA,MA_KPI,TIEU_CHI,TRONG_SO,CHUAN_DAT,NGUON_KIEM_CHUNG> [--it-nhat 3 --nhieu-nhat 6]
  python kpi.py tinh --phieu <MA_NS,MA_KPI,TRONG_SO,DIEM,MINH_CHUNG,KHONG_PHAT_SINH,NGUOI_DUYET_KPS> --san <%> --tran <%>
         [--tran-vuot <%> --ma-vuot MA1,MA2] [--nhan-su <tệp MA_NS hoặc TEST01,TEST02>] [--quy <MA_NS,QUY_KPI>]
  python kpi.py canh-bao --lich-su <KY,MA_NS,DIEM,DIEM_TU_CHAM> --nguoi-100 6 --duoi-san 3 --san <%> --binh-quan <%> --so-ky-bq 3
TRONG_SO nhận 0,35 hoặc 35 hoặc 'Ngoài thang' (tính riêng, không vào điểm chuyên môn). Mã thoát 0; 1 có dòng phải sửa; 2 lỗi.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from so_tien import ThieuDuLieu, can_cot, doc, so_vn, tron  # noqa: E402

TRU_TIEN = re.compile(r"(phạt|trừ|khấu trừ|cắt)\s+(tiền|lương|\d)", re.I)


def trong_so(x) -> Decimal | None:
    """Phần trăm; None khi ngoài thang hoặc trống."""
    if "ngoài thang" in str(x).lower():
        return None
    return so_vn(x)


def nhom(bang: list[dict], cot: str) -> dict[str, list[dict]]:
    ra: dict[str, list[dict]] = {}
    for r in bang:
        ra.setdefault(str(r[cot]), []).append(r)
    return ra


def khoa_bo(r: dict) -> str:
    """Khoá của bộ. DL10B ghi KHOA theo từng chỉ tiêu (MÃ|KỲ|MÃ_KPI) nên bỏ phần mã chỉ tiêu; một người có bộ ở hai pháp nhân thì tách."""
    k = str(r["KHOA"]).strip().removesuffix("|" + str(r["MA_KPI"]).strip())
    pn = str(r.get("PHAP_NHAN") or "").strip()
    return f"{k}|{pn}" if pn else k


def he_so(ds: list[Decimal]) -> int:
    """Trọng số ghi dạng 0,35 thì nhân 100."""
    return 100 if ds and sum(ds) <= Decimal("1.5") else 1


def phan_tram(d) -> float:
    return float(Decimal(d).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def kiem_bo(bang: list[dict], it_nhat: int, nhieu_nhat: int) -> dict:
    can_cot(bang, "KHOA", "MA_KPI", "TIEU_CHI", "TRONG_SO", "CHUAN_DAT", "NGUON_KIEM_CHUNG")
    ra = []
    for khoa, ds in nhom([{**r, "_BO": khoa_bo(r)} for r in bang], "_BO").items():
        loi = []
        ts = [t for t in (trong_so(r["TRONG_SO"]) for r in ds) if t is not None]
        tong = sum(ts) * he_so(ts)
        if abs(tong - 100) > Decimal("0.05"):
            loi.append(f"Tổng trọng số {phan_tram(tong)}%, phải bằng 100%")
        if not it_nhat <= len(ts) <= nhieu_nhat:
            loi.append(f"{len(ts)} chỉ tiêu trong thang điểm, khung là {it_nhat}–{nhieu_nhat}")
        for r in ds:
            t = f"{r['MA_KPI']}: "
            if not str(r["TRONG_SO"]).strip():
                loi.append(t + "chưa có trọng số")
            if not str(r["NGUON_KIEM_CHUNG"]).strip():
                loi.append(t + "chưa có nguồn số liệu, người làm không tự tính được")
            if not re.search(r"\d", str(r["CHUAN_DAT"])):
                loi.append(t + "mức đạt không có con số")
            if TRU_TIEN.search(f"{r['TIEU_CHI']} {r['CHUAN_DAT']}"):
                loi.append(t + "có câu trừ tiền: không đưa tiền phạt vào KPI")
        if len({r["MA_KPI"] for r in ds}) < len(ds):
            loi.append("Có mã chỉ tiêu trùng")
        ra.append({"khoa": khoa, "so_chi_tieu": len(ts), "ngoai_thang": len(ds) - len(ts), "tong_trong_so": phan_tram(tong), "loi": loi})
    return {"bo": ra, "so_bo_dat": sum(not x["loi"] for x in ra), "so_bo": len(ra)}


def tinh(phieu: list[dict], san: Decimal, tran: Decimal, tran_vuot: Decimal | None, ma_vuot: set[str], nhan_su: list[str] | None,
         quy: dict[str, Decimal]) -> dict:
    can_cot(phieu, "MA_NS", "MA_KPI", "TRONG_SO", "DIEM", "MINH_CHUNG", "KHONG_PHAT_SINH", "NGUOI_DUYET_KPS")
    if ma_vuot and tran_vuot is None:
        raise ThieuDuLieu("Có mã được vượt trần nhưng chưa có mức trần vượt")
    ra, sua = [], []
    theo = nhom(phieu, "MA_NS")
    for ma, ds in theo.items():
        ts = [t for t in (trong_so(r["TRONG_SO"]) for r in ds) if t is not None]
        hs, loi, mau, tu = he_so(ts), [], Decimal(0), Decimal(0)
        if abs(sum(ts) * hs - 100) > Decimal("0.05"):
            loi.append(("*", f"tổng trọng số {phan_tram(sum(ts) * hs)}%"))
        for r in ds:
            t = trong_so(r["TRONG_SO"])
            if t is None:
                if not str(r["TRONG_SO"]).strip():
                    loi.append((r["MA_KPI"], "chưa có trọng số"))
                continue
            if str(r["KHONG_PHAT_SINH"]).strip().upper() in ("CO", "CÓ", "X"):
                if not str(r["NGUOI_DUYET_KPS"]).strip():
                    loi.append((r["MA_KPI"], "'Không phát sinh' chưa có người duyệt"))
                elif so_vn(r["DIEM"]):
                    loi.append((r["MA_KPI"], "'Không phát sinh' mà vẫn có điểm"))
                continue
            d = so_vn(r["DIEM"])
            if d is None:
                loi.append((r["MA_KPI"], "chưa có điểm"))
                continue
            if not str(r["MINH_CHUNG"]).strip():
                loi.append((r["MA_KPI"], "chưa đủ căn cứ: thiếu minh chứng"))
            tr = tran_vuot if r["MA_KPI"] in ma_vuot else tran
            if d > tr:
                loi.append((r["MA_KPI"], f"điểm {phan_tram(d)}% quá trần {phan_tram(tr)}%, tạm tính theo trần"))
                d = tr
            mau, tu = mau + t * hs, tu + t * hs * d
        dong = {"ma": ma}
        if not mau:
            loi.append(("*", "không còn chỉ tiêu nào để tính"))
        else:
            diem = tu / mau
            dong["diem_tam"] = phan_tram(diem)
            dong["ty_le_chi"] = 0 if diem < san else phan_tram(diem)
            q = quy.get(ma)
            dong["tien_tam"] = "CHƯA CÓ quỹ KPI" if q is None else 0 if diem < san else tron(q * diem / 100)
        chan = [x for x in loi if "tạm tính theo trần" not in x[1]]
        dong["trang_thai"] = "CHƯA CHỐT" if chan else "ĐỦ CĂN CỨ, CHỜ KÝ"
        ra.append(dong)
        sua += [{"ma": ma, "tieu_chi": a, "van_de": b} for a, b in loi]
    thieu = sorted(set(nhan_su) - set(theo)) if nhan_su else []
    thua = sorted(set(theo) - set(nhan_su)) if nhan_su else []
    return {"so_phieu": len(theo), "so_nhan_su": len(nhan_su) if nhan_su else "CHƯA CÓ danh sách", "thieu_phieu": thieu, "ngoai_danh_sach": thua,
            "dong": ra, "dong_can_sua": sua, "ket_luan": "ĐỦ" if not (sua or thieu or thua) else "CHƯA CHỐT ĐƯỢC"}


def lien_tiep(ds: list[tuple[str, bool]], n: int) -> bool:
    """n kỳ cuối liền nhau đều đúng; thiếu kỳ ở giữa thì không tính là liên tiếp."""
    if len(ds) < n:
        return False
    cuoi = sorted(ds)[-n:]
    so = [int(k[:4]) * 12 + int(k[-2:]) for k, _ in cuoi]
    return all(d for _, d in cuoi) and so == list(range(so[0], so[0] + n))


def canh_bao(ls: list[dict], nguoi_100: int, duoi_san: int, san: Decimal, binh_quan: Decimal, so_ky_bq: int) -> dict:
    can_cot(ls, "KY", "MA_NS", "DIEM", "DIEM_TU_CHAM")
    ls = [{**r, "D": so_vn(r["DIEM"]), "T": so_vn(r["DIEM_TU_CHAM"])} for r in ls]
    trong = sum(r["D"] is None for r in ls)
    ls = [r for r in ls if r["D"] is not None]
    ra = []
    ky = sorted(nhom(ls, "KY").items())
    bq = [(k, sum(r["D"] for r in v) / len(v)) for k, v in ky]
    if lien_tiep([(k, b >= binh_quan) for k, b in bq], so_ky_bq):
        ra.append({"chi_bao": "Bình quân toàn công ty cao liên tục", "ai": "toàn công ty", "so": [phan_tram(b) for _, b in bq[-so_ky_bq:]]})
    for ma, ds in nhom(ls, "MA_NS").items():
        if lien_tiep([(r["KY"], r["D"] == 100) for r in ds], nguoi_100):
            ra.append({"chi_bao": f"Đúng 100% {nguoi_100} kỳ liền", "ai": ma, "viec": "xem lại bộ chỉ tiêu của vị trí"})
        if lien_tiep([(r["KY"], r["D"] < san) for r in ds], duoi_san):
            ra.append({"chi_bao": f"Dưới {phan_tram(san)}% {duoi_san} kỳ liền", "ai": ma, "viec": "xem xét hr-cai-thien-hieu-suat"})
    co = [r for r in ls if r["T"] is not None]
    if co and all(r["T"] == r["D"] for r in co):
        ra.append({"chi_bao": "Điểm tự chấm luôn bằng điểm chốt", "ai": "HCNS", "viec": f"{len(co)} dòng không ai điều chỉnh: kiểm lại việc rà soát"})
    return {"canh_bao": ra, "so_dong": len(ls), "bo_qua_vi_trong_diem": trong}


def doc_nhan_su(s: str) -> list[str] | None:
    """Nhận tệp có cột MA_NS hoặc danh sách mã cách nhau dấu phẩy."""
    if not s:
        return None
    if Path(s).suffix:
        return [r["MA_NS"] for r in doc(s)]
    return [x.strip() for x in s.split(",") if x.strip()]


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="lenh", required=True)
    a = sub.add_parser("kiem-bo")
    a.add_argument("--bo", required=True)
    a.add_argument("--it-nhat", type=int, default=3)
    a.add_argument("--nhieu-nhat", type=int, default=6)
    b = sub.add_parser("tinh")
    for x in ("--phieu", "--san", "--tran"):
        b.add_argument(x, required=True)
    for x in ("--tran-vuot", "--ma-vuot", "--nhan-su", "--quy"):
        b.add_argument(x, default="")
    c = sub.add_parser("canh-bao")
    for x in ("--lich-su", "--san", "--binh-quan"):
        c.add_argument(x, required=True)
    for x in ("--nguoi-100", "--duoi-san", "--so-ky-bq"):
        c.add_argument(x, type=int, required=True)
    n = p.parse_args(argv)
    try:
        if n.lenh == "kiem-bo":
            kq = kiem_bo(doc(n.bo), n.it_nhat, n.nhieu_nhat)
            ma = 0 if kq["so_bo_dat"] == kq["so_bo"] else 1
        elif n.lenh == "tinh":
            ns = doc_nhan_su(n.nhan_su)
            quy = {r["MA_NS"]: so_vn(r["QUY_KPI"]) for r in doc(n.quy)} if n.quy else {}
            kq = tinh(doc(n.phieu), so_vn(n.san), so_vn(n.tran), so_vn(n.tran_vuot), {x for x in n.ma_vuot.split(",") if x}, ns,
                      {k: v for k, v in quy.items() if v is not None})
            ma = 0 if kq["ket_luan"] == "ĐỦ" else 1
        else:
            kq = canh_bao(doc(n.lich_su), n.nguoi_100, n.duoi_san, so_vn(n.san), so_vn(n.binh_quan), n.so_ky_bq)
            ma = 1 if kq["canh_bao"] else 0
        print(json.dumps(kq, ensure_ascii=False, indent=1))
        return ma
    except ThieuDuLieu as e:
        print(json.dumps({"loi": str(e)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    sys.exit(main())
