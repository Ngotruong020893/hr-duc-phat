# -*- coding: utf-8 -*-
"""Tự kiểm kết quả lọc CV trước khi dựng bảng và bàn giao.

    python3 kiem_phieu.py --ket-qua ket_qua.json [--van-ban <ra>/van_ban] [--kiem-ke <ra>/kiem_ke.json]
                          --bieu-mau bieu_mau.json [--bao-cao kiem.json]

bieu_mau.json do dl11_sang_bieu_mau.py dựng từ DL11 của vị trí (skill không nhúng tiêu chí).

Kiểm: biểu mẫu (NT-TD15-01..07), từng hồ sơ (NT-TD05-01..07: đủ tiêu chí, điểm trong thang và dải, trích dẫn có
nguyên văn đúng trang, tổng, chưa thể chấm không cho 0, nhóm khớp ngưỡng, lý do chưa phù hợp, thuộc tính được bảo vệ,
cờ dữ liệu, điều kiện tối thiểu), cả lô (NT-TD18-01..04: nhóm gọi, mã, kiểm kê, đồng điểm), tên tệp theo cú pháp khi lô
ghi đã đổi tên. Điều kiện tối thiểu theo tháng (THANG_KINH_NGHIEM): tính lại số tháng chắc chắn, số tháng tối đa
và trạng thái từ giai_doan, giai_doan_chua_ro bằng tinh_thang.py, so với số ghi. Lô ghi bieu_mau_dau_van_tay thì
phải khớp dấu của biểu mẫu đang dùng (DL11 đổi sau khi chấm thì báo lỗi).
Mã thoát 1 khi còn lỗi. In số trích dẫn đã kiểm để ghi vào dòng "Kiểm bằng chứng" của bảng."""
import argparse
import datetime
import json
import os
import sys
import unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bieu_mau as BM  # noqa: E402
import tinh_thang  # noqa: E402

GOC = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
NFC = lambda s: unicodedata.normalize("NFC", s or "")


def doc(p):
    return json.load(open(p, encoding="utf-8"))


def ten_dung(uv, bm):
    goc = uv.get("tep_goc") or uv.get("tep") or ""
    duoi = os.path.splitext(goc)[1]
    return NFC(bm["ten_tep_cv"].format(ho_ten=uv.get("ho_ten", "")) + duoi)


def kiem_dieu_kien(uv, bm, ngay):
    """Tính lại điều kiện tối thiểu theo tháng từ giai đoạn ghi trong hồ sơ; trả danh sách lỗi."""
    loi = []
    ghi = {x.get("ma"): x for x in uv.get("dieu_kien") or [] if isinstance(x, dict)}
    for d in BM.dieu_kien_cua(bm):
        x = ghi.get(d["ma"])
        if d.get("loai") != "THANG_KINH_NGHIEM" or x is None or uv.get("trang_thai_du_lieu") == BM.CHUA_THE_CHAM:
            continue
        if "giai_doan" not in x:
            loi.append(f"{d['ma']}: thiếu giai_doan (các giai đoạn có căn cứ) để tính lại số tháng")
            continue
        try:
            r = tinh_thang.dieu_kien(x.get("giai_doan") or [], x.get("giai_doan_chua_ro") or [], d["nguong_thang"], ngay)
        except ValueError as e:
            loi.append(f"{d['ma']}: không đọc được giai đoạn: {e}")
            continue
        for k in ("so_thang", "so_thang_toi_da", "trang_thai"):
            v = x.get(k, x.get("so_thang") if k == "so_thang_toi_da" else None)
            if v != r[k]:
                loi.append(f"{d['ma']}: ghi {k} = {v}, tính lại = {r[k]}")
    return loi


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ket-qua", required=True)
    ap.add_argument("--bieu-mau", required=True, help="bieu_mau.json do dl11_sang_bieu_mau.py dựng từ DL11")
    ap.add_argument("--van-ban")
    ap.add_argument("--kiem-ke")
    ap.add_argument("--bao-cao")
    a = ap.parse_args()
    bm, lo = doc(a.bieu_mau), doc(a.ket_qua)
    kk = doc(a.kiem_ke) if a.kiem_ke else None
    co_kk = {x["ma"]: x.get("co") or [] for x in (kk or {}).get("tep", [])}
    bc = {"bieu_mau": BM.kiem_bieu_mau(bm), "ho_so": {}, "lo": None, "ten_tep": [], "trich_dan": {}, "dieu_kien": {}}
    try:
        ngay = datetime.date.fromisoformat(lo.get("ngay_danh_gia") or "")
    except ValueError:
        ngay = None
        bc["bieu_mau"].append({"id": "NGAY_DANH_GIA", "ket_qua": "FAIL", "chi_tiet": "Lô thiếu ngay_danh_gia dạng YYYY-MM-DD (mốc tính tháng)"})
    if lo.get("bieu_mau_id") not in (None, bm["id"]):
        bc["bieu_mau"].append({"id": "KHOP_BIEU_MAU", "ket_qua": "FAIL", "chi_tiet": f"Lô ghi {lo.get('bieu_mau_id')}, biểu mẫu {bm['id']}"})
    if lo.get("bieu_mau_dau_van_tay") and bm.get("dau_van_tay") and lo["bieu_mau_dau_van_tay"] != bm["dau_van_tay"]:
        bc["bieu_mau"].append({"id": "KHOP_BIEU_MAU", "ket_qua": "FAIL", "chi_tiet": f"Lô chấm theo biểu mẫu dấu {lo['bieu_mau_dau_van_tay']}, "
                               f"biểu mẫu hiện tại dấu {bm['dau_van_tay']}: DL11 đã đổi, chấm lại theo biểu mẫu mới"})
    tong_td = {}
    for uv in lo.get("ung_vien", []):
        trang = None
        if a.van_ban:
            p = os.path.join(a.van_ban, f"{uv['ma']}.json")
            if os.path.isfile(p):
                trang = doc(p).get("trang")
        co = [c for c in co_kk.get(uv["ma"], []) if c in BM.CO_DU_LIEU]
        kq, td = BM.kiem_ung_vien(uv, bm, trang=trang, co=co)
        bc["ho_so"][uv["ma"]] = kq
        for x in td:
            tong_td[x["ket_qua"]] = tong_td.get(x["ket_qua"], 0) + 1
        bc["trich_dan"][uv["ma"]] = td
        if ngay:
            bc["dieu_kien"][uv["ma"]] = kiem_dieu_kien(uv, bm, ngay)
    bc["lo"] = BM.kiem_lo(lo, bm, so_tep=(kk or {}).get("so_tep"))
    if lo.get("da_doi_ten"):
        for uv in lo.get("ung_vien", []):
            if uv.get("trang_thai_du_lieu") == BM.CHUA_THE_CHAM:
                continue
            if NFC(uv.get("tep")) != ten_dung(uv, bm):
                bc["ten_tep"].append(f"{uv['ma']}: tên tệp '{uv.get('tep')}' khác cú pháp '{ten_dung(uv, bm)}'")
    if kk:
        co_ten = {NFC(x["tep"]) for x in kk["tep"]}
        for uv in lo.get("ung_vien", []):
            if NFC(uv.get("tep")) not in co_ten and NFC(uv.get("tep_goc")) not in co_ten:
                bc["ten_tep"].append(f"{uv['ma']}: không thấy tệp '{uv.get('tep')}' (hoặc tên gốc) trong kiểm kê")
    loi = [f"biểu mẫu {x['id']}: {x['chi_tiet']}" for x in bc["bieu_mau"] if x["ket_qua"] != "PASS"]
    for m, ds in bc["ho_so"].items():
        loi += [f"{m} {x['id']}: {x['chi_tiet']}" for x in ds if x["ket_qua"] != "PASS"]
    for m, ds in bc["dieu_kien"].items():
        loi += [f"{m} điều kiện tối thiểu: {x}" for x in ds]
    loi += [f"lô {x['id']}: {x['chi_tiet']}" for x in bc["lo"] if x["ket_qua"] != "PASS"]
    loi += [f"tên tệp: {x}" for x in bc["ten_tep"]]
    bc["tong_trich_dan"] = tong_td
    bc["loi"] = loi
    so_hs = len(lo.get("ung_vien", []))
    print(f"Biểu mẫu {bm['id']} bản {bm['phien_ban']}: {sum(x['ket_qua'] == 'PASS' for x in bc['bieu_mau'])}/{len(bc['bieu_mau'])} phép kiểm đạt")
    print(f"Hồ sơ: {so_hs}; đạt đủ phép kiểm NT-TD05-01..07: {sum(all(x['ket_qua'] == 'PASS' for x in ds) for ds in bc['ho_so'].values())}")
    for d in BM.dieu_kien_cua(bm):
        dem = {t: sum(1 for uv in lo.get("ung_vien", []) for x in uv.get("dieu_kien") or [] if x.get("ma") == d["ma"] and x.get("trang_thai") == t) for t in BM.DK_TRANG_THAI}
        print(f"Điều kiện {d['ma']} ({d['ten']}): " + ", ".join(f"{t} {v}" for t, v in dem.items()))
    print("Trích dẫn đã kiểm: " + (", ".join(f"{k} {v}" for k, v in sorted(tong_td.items())) or "chưa có văn bản để đối chiếu (--van-ban)"))
    print(f"Cả lô: {sum(x['ket_qua'] == 'PASS' for x in bc['lo'])}/{len(bc['lo'])} phép kiểm đạt")
    for uv in lo.get("ung_vien", []):
        t = BM.tong_diem(uv)
        dk = ", ".join(f"{x.get('ma')} {x.get('trang_thai')}" for x in uv.get("dieu_kien") or [] if isinstance(x, dict))
        print(f"  {uv['ma']}: tổng {t if t is not None else '—'} · {BM.nhom_theo_diem(t, bm) if uv.get('trang_thai_du_lieu') != BM.CHUA_THE_CHAM else BM.CHUA_THE_CHAM} · {uv.get('trang_thai_du_lieu')} · {uv.get('nhom_goi')}" + (f" · {dk}" if dk else ""))
    if loi:
        print(f"\nCÒN {len(loi)} LỖI:")
        for x in loi:
            print("  - " + x)
    else:
        print("\nKhông còn lỗi.")
    if a.bao_cao:
        json.dump(bc, open(a.bao_cao, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return 1 if loi else 0


if __name__ == "__main__":
    sys.exit(main())
