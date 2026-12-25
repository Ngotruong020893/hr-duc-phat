"""Skill 23 hr-chot-cong-phep: cộng bảng công tháng theo 11 ký hiệu, soát làm thêm giờ, tính phép năm.

Ký hiệu theo mẫu bảng công của công ty: X đủ công, CT công tác tỉnh, P phép năm, L lễ tết, R việc riêng có lương, NN ngừng việc,
Ô ốm, TS thai sản, KL không lương, KP không phép, 1/2 làm nửa ngày. Nửa ngày còn lại ghi kèm: 1/2P, 1/2KL, 1/2R, 1/2Ô.
Script không chứa trần giờ hay số ngày phép: đọc từ DL05 (TS-LAMTHEM-*, TS-PHEP-*). Không điền công thay người.
Dùng:
  python cong.py tong-hop --cong <tệp MA_NS,1..31> --ky 2026-12 --tuan-lam T2-T7 --cong-t7 <0,5|1> --cong-chuan <số> [--ngay-nghi "…"]
  python cong.py lam-them --phieu <tệp> --dl05 <tệp> --ky 2026-12 --tuan-lam T2-T7 --ngay-nghi "…" [--luy-ke <MA_NS,GIO_NAM>]
         (cột phiếu: MA_NS, NGAY, GIO, LOAI NGAYTHUONG|NGHITUAN|LE, GIO_DEM, NGAY_LAP, NLD_DONG_Y, NGUOI_DUYET)
  python cong.py phep --dl05 <tệp> --vao-lam … --den … --da-nghi … [--thang-khong-tinh 0] [--chuyen-sang 0]
Mã thoát 0 đạt; 1 có việc phải hỏi; 2 lỗi.
"""
from __future__ import annotations

import argparse
import calendar
import json
import sys
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ngay_lam_viec import doc_ngay, doc_ngay_nghi, doc_tuan, them_thang  # noqa: E402
from so_tien import ThieuDuLieu, can_cot, doc, so_vn, tham_so_ngay  # noqa: E402
from tham_so import doc_bang  # noqa: E402

CO_LUONG = ("X", "CT", "P", "L", "R", "NN")
KY_HIEU = CO_LUONG + ("Ô", "TS", "KL", "KP")
NUA = Decimal("0.5")


def doc_ky(s: str) -> tuple[int, int]:
    a, _, b = s.partition("-")
    if not (a.isdigit() and b.isdigit() and 1 <= int(b) <= 12):
        raise ThieuDuLieu(f"Kỳ '{s}' không đọc được (dùng 2026-12)")
    return int(a), int(b)


def tach(o: str, du: Decimal) -> tuple[dict[str, Decimal], str]:
    """Trả {ký hiệu: phần công} và câu hỏi nếu ô chưa đủ nghĩa. du: công của ngày đó khi làm đủ."""
    o = str(o or "").upper().replace(" ", "").replace("O", "Ô") if str(o or "").upper().strip() == "O" else str(o or "").upper().replace(" ", "")
    if not o:
        return {}, "ô trống"
    if o in KY_HIEU:
        return {o: du}, ""
    if "1/2" in o:
        con = o.replace("1/2", "").strip("+,;")
        if con in KY_HIEU and con != "X":
            return {"X": du / 2, con: du / 2}, ""
        return {"X": du / 2}, "nửa ngày còn lại chưa ghi loại nghỉ" if not con else f"ký hiệu '{o}' không có trong mẫu"
    return {}, f"ký hiệu '{o}' không có trong mẫu"


def tong_hop(bang: list[dict], ky: str, tuan: set[int], cong_t7: Decimal, cong_chuan: Decimal, nghi: set[date]) -> dict:
    nam, thang = doc_ky(ky)
    so_ngay = calendar.monthrange(nam, thang)[1]
    can_cot(bang, "MA_NS", *[str(i) for i in range(1, so_ngay + 1)])
    lich = {i: (cong_t7 if date(nam, thang, i).weekday() == 5 else Decimal(1)) for i in range(1, so_ngay + 1)
            if date(nam, thang, i).weekday() in tuan}
    theo_lich = sum(lich.values())
    dong, hoi, da = [], [], set()
    for r in bang:
        ma = r["MA_NS"]
        if ma in da:
            raise ThieuDuLieu(f"{ma} có hai dòng công: gộp hoặc bỏ dòng trùng trước")
        da.add(ma)
        k = {x: Decimal(0) for x in KY_HIEU}
        for i in range(1, so_ngay + 1):
            o, d = r[str(i)], date(nam, thang, i)
            if i not in lich:
                if str(o).strip():
                    hoi.append({"ma": ma, "ngay": f"{d:%d/%m/%Y}", "van_de": f"Ngày nghỉ tuần có ghi '{o}': làm thêm thì cần phiếu, không cộng vào công"})
                continue
            phan, cau = tach(o, lich[i])
            for x, v in phan.items():
                k[x] += v
            if cau:
                hoi.append({"ma": ma, "ngay": f"{d:%d/%m/%Y}", "van_de": cau})
            if d in nghi and phan and "L" not in phan:
                hoi.append({"ma": ma, "ngay": f"{d:%d/%m/%Y}", "van_de": f"Ngày lễ ghi '{o}': đi làm ngày lễ thì cần phiếu làm thêm, vẫn giữ L"})
            if "L" in phan and d not in nghi:
                hoi.append({"ma": ma, "ngay": f"{d:%d/%m/%Y}", "van_de": "Ghi L nhưng không phải ngày lễ trong danh sách"})
        huong = sum(k[x] for x in CO_LUONG)
        dong.append({"ma": ma, **{x: so(k[x]) for x in KY_HIEU}, "cong_thuc_te": so(k["X"] + k["CT"]), "cong_huong_luong": so(huong),
                     "nghi_khong_huong_luong": so(k["KL"] + k["KP"]), "chua_ro": so(theo_lich - sum(k.values()))})
    kq = {"ky": ky, "cong_theo_lich": so(theo_lich), "cong_chuan": so(cong_chuan), "dong": dong, "phai_hoi": hoi, "canh_bao": []}
    if theo_lich != cong_chuan:
        kq["canh_bao"].append(f"Công chuẩn {so(cong_chuan)} khác số công theo lịch {so(theo_lich)}: người làm đủ tháng sẽ không ra đúng một tháng lương; "
                              "hỏi HCNS mức công chuẩn áp dụng")
    kq["ket_luan"] = "ĐỦ ĐỂ TRÌNH KHOÁ" if not hoi else f"CHƯA KHOÁ ĐƯỢC: còn {len(hoi)} ô phải hỏi"
    return kq


def so(d: Decimal) -> float | int:
    d = Decimal(d)
    return int(d) if d == d.to_integral_value() else float(d)


def lam_them(phieu: list[dict], dl05: list[dict], ky: str, tuan: set[int], nghi: set[date], luy_ke: dict[str, Decimal]) -> dict:
    can_cot(phieu, "MA_NS", "NGAY", "GIO", "LOAI", "NGAY_LAP", "NLD_DONG_Y", "NGUOI_DUYET")
    nam, thang = doc_ky(ky)
    cuoi = date(nam, thang, calendar.monthrange(nam, thang)[1])
    tran_t, tran_n = tham_so_ngay(dl05, "TS-LAMTHEM-THANG", cuoi), tham_so_ngay(dl05, "TS-LAMTHEM-NAM", cuoi)
    nguoi, chua, vuot = {}, [], []
    for r in phieu:
        ma, d, gio, loai = r["MA_NS"], doc_ngay(r["NGAY"]), so_vn(r["GIO"]), str(r["LOAI"]).upper()
        ly_do = []
        if not d or gio is None:
            chua.append({"ma": ma, "ngay": str(r["NGAY"]), "gio": None, "ly_do": ["thiếu ngày hoặc số giờ"]})
            continue
        dung = "LE" if d in nghi else "NGAYTHUONG" if d.weekday() in tuan and not (d.weekday() == 5 and loai == "NGHITUAN") else "NGHITUAN"
        if (d.year, d.month) != (nam, thang):
            ly_do.append(f"không thuộc kỳ {ky}")
        if loai != dung:
            ly_do.append(f"loại ngày ghi {loai or 'trống'}, theo lịch là {dung}")
        lap = doc_ngay(r["NGAY_LAP"])
        if not lap or lap > d:
            ly_do.append("phiếu không ghi ngày lập" if not lap else "phiếu lập sau ngày làm thêm")
        if str(r["NLD_DONG_Y"]).strip().upper() not in ("CO", "CÓ", "X"):
            ly_do.append("chưa có chữ ký đồng ý của người lao động")
        if not str(r["NGUOI_DUYET"]).strip():
            ly_do.append("chưa có người duyệt")
        if ly_do:
            chua.append({"ma": ma, "ngay": f"{d:%d/%m/%Y}", "gio": so(gio), "ly_do": ly_do})
            continue
        n = nguoi.setdefault(ma, {"NGAYTHUONG": Decimal(0), "NGHITUAN": Decimal(0), "LE": Decimal(0), "GIO_DEM": Decimal(0)})
        n[loai] += gio
        n["GIO_DEM"] += so_vn(r.get("GIO_DEM", "")) or 0
    ra = []
    for ma, n in sorted(nguoi.items()):
        t = n["NGAYTHUONG"] + n["NGHITUAN"] + n["LE"]
        nam_truoc = luy_ke.get(ma)
        dong = {"ma": ma, **{k: so(v) for k, v in n.items()}, "tong_thang": so(t), "con_duoc_trong_thang": so(tran_t - t)}
        if nam_truoc is None:
            dong["luy_ke_nam"] = "CHƯA CÓ số giờ từ đầu năm"
        else:
            dong["luy_ke_nam"], dong["con_duoc_trong_nam"] = so(nam_truoc + t), so(tran_n - nam_truoc - t)
            if nam_truoc + t > tran_n:
                vuot.append({"ma": ma, "van_de": f"{so(nam_truoc + t)} giờ một năm, vượt trần {so(tran_n)}"})
        if t > tran_t:
            vuot.append({"ma": ma, "van_de": f"{so(t)} giờ một tháng, vượt trần {so(tran_t)}"})
        ra.append(dong)
    return {"ky": ky, "hop_le": ra, "chua_hop_le": chua, "vuot_tran": vuot,
            "ghi_chu": "Giờ chưa hợp lệ tách riêng, không tự lập phiếu bù; giờ đã làm thật thì hỏi HCNS cách trả. Trần theo ngày kiểm tay trên lịch."}


def thang_lam(vao: date, den: date, nua: Decimal) -> int:
    """Số tháng làm việc trong năm của den: tháng vào hoặc nghỉ giữa chừng tính là một tháng khi đủ tỷ lệ ngày trong tháng.
    Đếm theo ngày lịch từ thứ Hai đến thứ Bảy; ca giáp ranh thì đối chiếu bảng công thật."""
    dau, n = max(vao, date(den.year, 1, 1)), 0
    for m in range(dau.month, den.month + 1):
        a, b = date(den.year, m, 1), date(den.year, m, calendar.monthrange(den.year, m)[1])
        tong = sum(1 for i in range((b - a).days + 1) if (a + timedelta(i)).weekday() < 6)
        lam = sum(1 for i in range((min(b, den) - max(a, dau)).days + 1) if (max(a, dau) + timedelta(i)).weekday() < 6)
        n += lam * 100 >= tong * nua
    return n


def phep(dl05: list[dict], vao: date, den: date, da_nghi: Decimal, thang_khong_tinh: int = 0, chuyen_sang: Decimal = Decimal(0),
         ma_muc: str = "TS-PHEP-THUONG") -> dict:
    if den < vao:
        raise ThieuDuLieu("Ngày tính đến trước ngày vào làm")
    muc, tn, nua = tham_so_ngay(dl05, ma_muc, den), tham_so_ngay(dl05, "TS-PHEP-THAMNIEN", den), tham_so_ngay(dl05, "TS-PHEP-NUATHANG", den)
    them = 0
    while them_thang(vao, int(tn) * 12 * (them + 1)) - timedelta(1) <= den:
        them += 1
    so_thang = max(0, thang_lam(vao, den, nua) - thang_khong_tinh)
    duoc = ((muc + them) * so_thang / 12).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return {"muc_nam": so(muc), "them_tham_nien": them, "so_thang_tinh": so_thang, "duoc_huong": so(duoc), "chuyen_sang": so(chuyen_sang),
            "da_nghi": so(da_nghi), "con_lai": so(duoc + chuyen_sang - da_nghi),
            "ghi_chu": "Không làm tròn. " + ("Đã nghỉ quá số được hưởng: không tự trừ lương, hỏi HCNS." if duoc + chuyen_sang < da_nghi else "")}


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="lenh", required=True)
    a = sub.add_parser("tong-hop")
    for x in ("--cong", "--ky", "--tuan-lam", "--cong-t7", "--cong-chuan"):
        a.add_argument(x, required=True)
    a.add_argument("--ngay-nghi", default="")
    b = sub.add_parser("lam-them")
    for x in ("--phieu", "--dl05", "--ky", "--tuan-lam"):
        b.add_argument(x, required=True)
    b.add_argument("--ngay-nghi", default="")
    b.add_argument("--luy-ke", default="")
    c = sub.add_parser("phep")
    for x in ("--dl05", "--vao-lam", "--den", "--da-nghi"):
        c.add_argument(x, required=True)
    c.add_argument("--thang-khong-tinh", type=int, default=0)
    c.add_argument("--chuyen-sang", default="0")
    c.add_argument("--ma-muc", default="TS-PHEP-THUONG")
    n = p.parse_args(argv)
    try:
        if n.lenh == "phep":
            v, d = doc_ngay(n.vao_lam), doc_ngay(n.den)
            if not v or not d:
                raise ThieuDuLieu("Ngày vào làm hoặc ngày tính đến không đọc được")
            kq = phep(doc_bang(n.dl05), v, d, so_vn(n.da_nghi), n.thang_khong_tinh, so_vn(n.chuyen_sang), n.ma_muc)
            ma = 1 if kq["con_lai"] < 0 else 0
        else:
            nghi = doc_ngay_nghi(n.ngay_nghi) if n.ngay_nghi else set()
            tuan = doc_tuan(n.tuan_lam)
            if n.lenh == "tong-hop":
                kq = tong_hop(doc(n.cong), n.ky, tuan, so_vn(n.cong_t7), so_vn(n.cong_chuan), nghi)
                ma = 1 if kq["phai_hoi"] or kq["canh_bao"] else 0
            else:
                lk = {r["MA_NS"]: so_vn(r["GIO_NAM"]) for r in doc(n.luy_ke)} if n.luy_ke else {}
                kq = lam_them(doc(n.phieu), doc_bang(n.dl05), n.ky, tuan, nghi, {k: v for k, v in lk.items() if v is not None})
                ma = 1 if kq["chua_hop_le"] or kq["vuot_tran"] else 0
        print(json.dumps(kq, ensure_ascii=False, indent=1))
        return ma
    except (ThieuDuLieu, ValueError) as e:
        print(json.dumps({"loi": str(e)}, ensure_ascii=False))
        return 2


if __name__ == "__main__":
    sys.exit(main())
