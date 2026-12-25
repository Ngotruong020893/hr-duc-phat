# -*- coding: utf-8 -*-
"""Đổi tên tệp CV theo cú pháp ten_tep_cv của biểu mẫu (ví dụ "CV-<Họ tên>-<tên vị trí>.<đuôi gốc>").
Chỉ chạy khi HCNS giao đổi tên trong phiên. Không xóa, không ghi đè tệp có sẵn.

Bước 1, ở thư mục làm việc: lập kế hoạch từ kết quả chấm
    python3 doi_ten.py lap --ket-qua ket_qua.json --ra ke_hoach.json --bieu-mau bieu_mau.json
Bước 2, nơi có thư mục CV (máy HCNS hoặc công cụ có quyền trên thư mục đó): chạy thử rồi chạy thật
    python3 doi_ten.py chay --thu-muc "<thư mục CV>" --ke-hoach ke_hoach.json            # chỉ in, không đổi
    python3 doi_ten.py chay --thu-muc "<thư mục CV>" --ke-hoach ke_hoach.json --thuc-hien --nhat-ky doi_ten_log.json
Bước 3: cập nhật ket_qua.json (`ap --ket-qua ket_qua.json --ke-hoach ke_hoach.json`: tep = tên mới, tep_goc = tên cũ,
da_doi_ten = true), dựng lại bảng để liên kết "Mở CV" trỏ theo tên mới.

Bỏ qua hồ sơ "Chưa thể chấm" (tệp không phải CV giữ tên). Chỉ dùng thư viện chuẩn, chạy được trên máy không có skill."""
import argparse
import datetime
import json
import os
import re
import sys
import unicodedata

NFC = lambda s: unicodedata.normalize("NFC", s or "")
CAM_WIN = r'[\\/:*?"<>|\x00-\x1f]'


def ten_moi(uv, mau):
    goc = uv.get("tep_goc") or uv["tep"]
    ho_ten = re.sub(r"\s+", " ", re.sub(CAM_WIN, " ", NFC(uv["ho_ten"]))).strip().rstrip(".")
    return NFC(mau.format(ho_ten=ho_ten) + os.path.splitext(goc)[1].lower())


def lap(a):
    lo = json.load(open(a.ket_qua, encoding="utf-8"))
    bm = json.load(open(a.bieu_mau, encoding="utf-8"))
    kh, loi = [], []
    for uv in lo["ung_vien"]:
        if uv.get("trang_thai_du_lieu") == "Chưa thể chấm":
            continue
        if not (uv.get("ho_ten") or "").strip() or uv["ho_ten"] == "—":
            loi.append(f"{uv['ma']}: chưa có họ tên trong CV")
            continue
        tu, den = NFC(uv.get("tep_goc") or uv["tep"]), ten_moi(uv, bm["ten_tep_cv"])
        if NFC(uv["tep"]) == den:
            continue
        kh.append({"ma": uv["ma"], "tu": tu, "den": den})
    dich = [x["den"].casefold() for x in kh]
    loi += [f"tên mới trùng nhau: {d}" for d in sorted({d for d in dich if dich.count(d) > 1})]
    json.dump({"ngay": datetime.date.today().isoformat(), "doi": kh}, open(a.ra, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for x in kh:
        print(f"{x['ma']}: {x['tu']}  →  {x['den']}")
    print(f"{len(kh)} tệp cần đổi; kế hoạch: {a.ra}")
    for x in loi:
        print("LỖI:", x)
    return 1 if loi else 0


def chay(a):
    kh = json.load(open(a.ke_hoach, encoding="utf-8"))["doi"]
    co = {NFC(f): f for f in os.listdir(a.thu_muc)}
    ket, loi = [], []
    for x in kh:
        tu, den = co.get(NFC(x["tu"])), NFC(x["den"])
        if tu is None:
            if den in co:
                ket.append({**x, "ket_qua": "DA_DOI_TRUOC_DO"})
            else:
                loi.append(f"{x['ma']}: không thấy tệp '{x['tu']}'")
            continue
        if den in co or den.casefold() in {k.casefold() for k in co}:
            loi.append(f"{x['ma']}: đã có tệp tên '{den}', không ghi đè")
            continue
        if a.thuc_hien:
            os.rename(os.path.join(a.thu_muc, tu), os.path.join(a.thu_muc, den))
            co[den] = den
            co.pop(NFC(tu), None)
        ket.append({**x, "ket_qua": "DA_DOI" if a.thuc_hien else "SE_DOI"})
    for x in ket:
        print(f"{x['ket_qua']:16} {x['ma']}: {x['tu']}  →  {x['den']}")
    for x in loi:
        print("LỖI:", x)
    if a.thuc_hien and a.nhat_ky:
        json.dump({"thoi_diem": datetime.datetime.now().isoformat(timespec="seconds"), "thu_muc": a.thu_muc, "ket_qua": ket, "loi": loi},
                  open(a.nhat_ky, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(("Đã đổi" if a.thuc_hien else "Chạy thử: sẽ đổi") + f" {sum(1 for x in ket if x['ket_qua'] in ('DA_DOI', 'SE_DOI'))} tệp; lỗi {len(loi)}")
    return 1 if loi else 0


def ap(a):
    lo = json.load(open(a.ket_qua, encoding="utf-8"))
    kh = {x["ma"]: x for x in json.load(open(a.ke_hoach, encoding="utf-8"))["doi"]}
    for uv in lo["ung_vien"]:
        if uv["ma"] in kh:
            uv["tep_goc"] = kh[uv["ma"]]["tu"]
            uv["tep"] = kh[uv["ma"]]["den"]
    lo["da_doi_ten"] = True
    lo["ngay_doi_ten"] = a.ngay or datetime.date.today().isoformat()
    json.dump(lo, open(a.ket_qua, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"Đã cập nhật {len(kh)} hồ sơ trong {a.ket_qua}")
    return 0


def main():
    ap_ = argparse.ArgumentParser()
    sp = ap_.add_subparsers(dest="lenh", required=True)
    p = sp.add_parser("lap")
    p.add_argument("--ket-qua", required=True)
    p.add_argument("--ra", required=True)
    p.add_argument("--bieu-mau", required=True, help="bieu_mau.json do dl11_sang_bieu_mau.py dựng từ DL11")
    p = sp.add_parser("chay")
    p.add_argument("--thu-muc", required=True)
    p.add_argument("--ke-hoach", required=True)
    p.add_argument("--thuc-hien", action="store_true")
    p.add_argument("--nhat-ky")
    p = sp.add_parser("ap")
    p.add_argument("--ket-qua", required=True)
    p.add_argument("--ke-hoach", required=True)
    p.add_argument("--ngay")
    a = ap_.parse_args()
    return {"lap": lap, "chay": chay, "ap": ap}[a.lenh](a)


if __name__ == "__main__":
    sys.exit(main())
