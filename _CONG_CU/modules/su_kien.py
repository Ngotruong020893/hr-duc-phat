"""Skill 50 hr-to-chuc-su-kien: kiểm biên bản họp với ghi chép gốc, tính mốc chuẩn bị, lập dự toán sự kiện.

Lệnh:
  bien-ban --ghi-chep <ghi_chep.txt> --ket-luan <kl.json>
           kl.json: [{"ket_luan","viec","ai","han","trich"}]; "trich" là nguyên văn câu trong ghi chép làm căn cứ.
           Kết luận không có câu trích khớp ghi chép thì KHÔNG được đưa vào biên bản.
  moc      --ngay dd/mm/yyyy --hom-nay dd/mm/yyyy [--tuan-lam T2-T7] [--ngay-nghi <tệp hoặc chuỗi>]
  du-toan  --hang-muc <hm.csv> [--ngan-sach <số>] [--du-phong 10] [--so-nguoi N] [--ra <du_toan.xlsx>]
           hm.csv: PHUONG_AN (để trống nếu chỉ một), HANG_MUC, DON_VI, SO_LUONG, DON_GIA, NGUON_GIA, UU_TIEN (1 bắt buộc, 2 nên có, 3 cắt được)
           Dòng thiếu đơn giá hoặc nguồn giá ghi [CẦN BÁO GIÁ], không cộng vào tổng và báo rõ tổng chưa đủ.
In JSON. Mã thoát: 0 đạt; 1 còn thiếu (giá, người, hạn, mốc đã qua); 2 bị chặn (kết luận không có trong ghi chép, vượt ngân sách).
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ngay_lam_viec import doc_ngay, doc_ngay_nghi, doc_tuan, lien_truoc  # noqa: E402
from quet_han import doc_bang  # noqa: E402
from trich_dan import chuan  # noqa: E402

TRANH_LUAN = re.compile(r"(chưa thống nhất|chưa chốt|để bàn thêm|bàn tiếp|xem lại sau|còn tranh luận|chưa quyết|tính sau|suy nghĩ thêm)", re.I)
VIEC_MOC = {30: "Chốt ngân sách, ngày, địa điểm; lấy báo giá", 14: "Đặt cọc, chốt danh sách người dự, gửi thông báo",
            7: "Chốt thực đơn, kịch bản, phân công; kiểm phương án mưa", 1: "Kiểm hiện trường, đồ dùng, thuốc sơ cứu, danh sách đưa đón"}


def so_tien(s) -> float | None:
    """Đọc số kiểu Việt Nam: 1.200.000 · 1200000 · 1,2 triệu · 350k. Không đọc được thì trả None."""
    t = str(s or "").strip().lower().replace("đ", "").replace("vnd", "").strip()
    if not t:
        return None
    m = re.fullmatch(r"([\d.,]+)\s*(triệu|tr|k|nghìn|ngàn)?", t)
    if not m:
        return None
    so, dv = m.groups()
    if dv:
        return float(so.replace(",", ".")) * (1e6 if dv in ("triệu", "tr") else 1e3)
    if re.fullmatch(r"\d{1,3}([.,]\d{3})+", so):
        return float(re.sub(r"[.,]", "", so))
    try:
        return float(so.replace(",", "."))
    except ValueError:
        return None


def bien_ban(ghi_chep: str, ket_luan: list[dict]) -> dict:
    goc = chuan(ghi_chep)
    dat, chan, hoi = [], [], []
    for i, k in enumerate(ket_luan, 1):
        k = {a: str(b or "").strip() for a, b in k.items()}
        tr = chuan(k.get("trich", ""))
        if len(tr) < 8 or tr not in goc:
            chan.append({"stt": i, "ket_luan": k.get("ket_luan"), "ly_do": "không có câu trích" if len(tr) < 8 else "câu trích không có trong ghi chép",
                         "lam_gi": "Bỏ khỏi phần kết luận; cần thì hỏi người chủ trì"})
            continue
        cau = next((c for c in re.split(r"[\n.;]", ghi_chep) if tr in chuan(c)), "")
        if TRANH_LUAN.search(k["trich"]) or TRANH_LUAN.search(cau):
            chan.append({"stt": i, "ket_luan": k.get("ket_luan"), "ly_do": "ghi chép nói điểm này chưa chốt", "lam_gi": "Chuyển sang mục Còn tranh luận"})
            continue
        dat.append(i)
        for cot, ten in (("ai", "ai làm"), ("han", "hạn ngày nào")):
            if k.get("viec") and (not k.get(cot) or "cần chốt" in k[cot].lower()):
                hoi.append(f"Việc '{k['viec'][:60]}': {ten}?")
    return {"ket_luan_dat": dat, "bi_chan": chan, "con_thieu": hoi, "so_ket_luan": len(ket_luan)}


def moc(ngay: date, hn: date, tuan: set[int] | None, nghi: set[date]) -> dict:
    ra = []
    for n in (30, 14, 7, 1):
        d = ngay - timedelta(days=n)
        d2 = lien_truoc(d, tuan, nghi) if tuan else d
        ra.append({"truoc_ngay": n, "han": f"{d2:%d/%m/%Y}", "viec": VIEC_MOC[n], "tinh_trang": "ĐÃ QUA, làm gộp ngay" if d2 < hn else
                   ("hôm nay" if d2 == hn else f"còn {(d2 - hn).days} ngày"), "lui_ngay_nghi": d2 != d})
    return {"ngay_su_kien": f"{ngay:%d/%m/%Y}", "con_ngay": (ngay - hn).days, "moc": ra,
            "gap": (ngay - hn).days < 30, "canh_bao": [] if tuan else ["Chưa có tuần làm việc (DL08 › CS-GIOLAM): mốc tính theo ngày lịch"]}


def du_toan(hm: list[dict], ngan_sach: float | None, du_phong: float, so_nguoi: int) -> dict:
    if not 5 <= du_phong <= 10:
        raise SystemExit("LỖI: dự phòng phải từ 5 đến 10%")
    pa: dict[str, dict] = {}
    for r in hm:
        ten = r.get("PHUONG_AN") or "Phương án"
        p = pa.setdefault(ten, {"dong": [], "can_bao_gia": [], "cong": 0.0})
        sl, dg = so_tien(r.get("SO_LUONG")), so_tien(r.get("DON_GIA"))
        co_gia = dg is not None and sl is not None and bool(r.get("NGUON_GIA", "").strip())
        tt = sl * dg if co_gia else None
        ut = re.sub(r"\D", "", r.get("UU_TIEN", "")) or "2"
        p["dong"].append({"hang_muc": r.get("HANG_MUC", ""), "don_vi": r.get("DON_VI", ""), "so_luong": sl, "don_gia": dg if co_gia else None,
                          "nguon_gia": r.get("NGUON_GIA", "") or "[CẦN BÁO GIÁ]", "thanh_tien": tt, "uu_tien": int(ut)})
        if co_gia:
            p["cong"] += tt
        else:
            p["can_bao_gia"].append(r.get("HANG_MUC", ""))
    for p in pa.values():
        p["du_phong"] = round(p["cong"] * du_phong / 100)
        p["tong"] = round(p["cong"] + p["du_phong"])
        p["moi_nguoi"] = round(p["tong"] / so_nguoi) if so_nguoi else None
        p["tong_chua_du"] = bool(p["can_bao_gia"])
        if ngan_sach:
            p["chenh"] = round(ngan_sach - p["tong"])
            p["vuot"] = p["chenh"] < 0
            cat, con = [], -p["chenh"]
            if p["vuot"]:
                for d in sorted((x for x in p["dong"] if x["uu_tien"] > 1 and x["thanh_tien"]), key=lambda x: (-x["uu_tien"], -x["thanh_tien"])):
                    if con <= 0:
                        break
                    giam = round(d["thanh_tien"] * (1 + du_phong / 100))
                    cat.append({"hang_muc": d["hang_muc"], "giam": giam})
                    con -= giam
                p["de_xuat_cat"], p["cat_xong_con_vuot"] = cat, max(0, con)
    return {"ngan_sach": ngan_sach, "du_phong_phan_tram": du_phong, "so_nguoi": so_nguoi, "phuong_an": pa,
            "luu_y": [] if ngan_sach or len(pa) >= 3 else ["Chưa có ngân sách: trình ba mức để người quyết chọn (hiện có "
                                                          f"{len(pa)} phương án)"]}


def ghi_excel(kq: dict, ra: Path) -> None:
    import openpyxl
    from openpyxl.styles import Font
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for ten, p in kq["phuong_an"].items():
        ws = wb.create_sheet(re.sub(r"[\\/*?:\[\]]", " ", ten)[:31])
        ws.append(["STT", "Hạng mục", "Đơn vị", "Số lượng", "Đơn giá", "Thành tiền", "Nguồn giá", "Ưu tiên (3 = cắt được)"])
        for i, d in enumerate(p["dong"], 1):
            h = ws.max_row + 1
            ws.append([i, d["hang_muc"], d["don_vi"], d["so_luong"], d["don_gia"] if d["don_gia"] is not None else "[CẦN BÁO GIÁ]",
                       f'=IF(ISNUMBER(E{h}),D{h}*E{h},0)', d["nguon_gia"], d["uu_tien"]])
        cuoi = ws.max_row
        ws.append(["", "Cộng", "", "", "", f"=SUM(F2:F{cuoi})"])
        ws.append(["", "Dự phòng", "", kq["du_phong_phan_tram"] / 100, "", f"=ROUND(F{cuoi + 1}*D{cuoi + 2},0)"])
        ws.cell(cuoi + 2, 4).number_format = "0%"
        ws.append(["", "TỔNG", "", "", "", f"=F{cuoi + 1}+F{cuoi + 2}"])
        if kq["ngan_sach"]:
            ws.append(["", "Ngân sách", "", "", "", kq["ngan_sach"]])
            ws.append(["", "Còn lại (âm là vượt)", "", "", "", f"=F{cuoi + 4}-F{cuoi + 3}"])
        if p["can_bao_gia"]:
            ws.append([])
            ws.append(["", "Tổng CHƯA ĐỦ: còn chờ báo giá " + ", ".join(p["can_bao_gia"])])
        for hang in (1, cuoi + 1, cuoi + 3):
            for c in ws[hang]:
                c.font = Font(bold=True)
        for r in ws.iter_rows(min_row=2, min_col=5, max_col=6):
            for c in r:
                c.number_format = "#,##0"
        for cot, rong in zip("ABCDEFGH", (6, 36, 10, 10, 16, 18, 34, 14)):
            ws.column_dimensions[cot].width = rong
        ws.freeze_panes = "A2"
    ra.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(ra))


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("lenh", choices=["bien-ban", "moc", "du-toan"])
    for k in ("ghi_chep", "ket_luan", "ngay", "hom_nay", "tuan_lam", "ngay_nghi", "hang_muc", "ngan_sach", "ra"):
        ap.add_argument("--" + k.replace("_", "-"), default="")
    ap.add_argument("--du-phong", type=float, default=10)
    ap.add_argument("--so-nguoi", type=int, default=0)
    a = ap.parse_args(argv)
    if a.lenh == "bien-ban":
        kq = bien_ban(Path(a.ghi_chep).read_text(encoding="utf-8-sig"), json.loads(Path(a.ket_luan).read_text(encoding="utf-8-sig")))
        rc = 2 if kq["bi_chan"] else (1 if kq["con_thieu"] else 0)
    elif a.lenh == "moc":
        ngay = doc_ngay(a.ngay)
        if not ngay:
            raise SystemExit("LỖI: cần --ngay dd/mm/yyyy")
        kq = moc(ngay, doc_ngay(a.hom_nay) or date.today(), doc_tuan(a.tuan_lam) if a.tuan_lam else None,
                 doc_ngay_nghi(a.ngay_nghi) if a.ngay_nghi else set())
        rc = 1 if kq["gap"] else 0
    else:
        ns = so_tien(a.ngan_sach)
        if a.ngan_sach and ns is None:
            raise SystemExit(f"LỖI: không đọc được ngân sách '{a.ngan_sach}'")
        kq = du_toan(doc_bang(a.hang_muc), ns, a.du_phong, a.so_nguoi)
        if a.ra:
            ghi_excel(kq, Path(a.ra))
            kq["excel"] = a.ra
        ds = kq["phuong_an"].values()
        rc = 2 if ns and all(p["vuot"] for p in ds) else (1 if any(p["can_bao_gia"] for p in ds) or kq["luu_y"] else 0)
    print(json.dumps(kq, ensure_ascii=False, indent=1))
    return rc


if __name__ == "__main__":
    sys.exit(main())
