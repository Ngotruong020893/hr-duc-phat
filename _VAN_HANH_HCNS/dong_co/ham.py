"""Hàm xử lý nghiệp vụ: so khớp, đếm, tính. Cùng hợp đồng với Agent, không cần mô hình ngôn ngữ.

Mỗi hàm nhận payload đã qua kiểm Schema, trả (status, result, issue). Dữ liệu trống giữ nguyên là trống, không đổi thành 0.
"""
from __future__ import annotations

import csv
import sys
from collections import Counter
from datetime import date
from decimal import Decimal

from nen import SKILL_SRC


def _ok(kq: dict):
    return "ok", kq, None


def _can(ma: str, cau: str, kq: dict | None = None, tt: str = "needs_input"):
    return tt, kq, {"code": ma, "question": cau}


def _trung(ds: list) -> list:
    return sorted(k for k, n in Counter(ds).items() if n > 1)


def doi_chieu_dinh_bien(p: dict):
    if t := _trung([x["ma_vt"] for x in p["dinh_bien"]]) + _trung([x["ma_ns"] for x in p["nhan_su"]]):
        return _can("DUPLICATE_KEY", f"Mã lặp trong nguồn: {', '.join(t)}. Dòng nào đúng?")
    dem = Counter(x["ma_vt"] for x in p["nhan_su"] if x["dang_lam"] and x["ma_vt"])
    duyet = {x["ma_vt"]: x["so_duyet"] for x in p["dinh_bien"]}
    return _ok({"dong": [{"ma_vt": v, "duyet": n, "hien_co": dem[v], "chenh": dem[v] - n} for v, n in duyet.items()],
                "ngoai_dinh_bien": [{"ma_vt": v, "hien_co": n} for v, n in sorted(dem.items()) if v not in duyet],
                "chua_ro_vi_tri": [x["ma_ns"] for x in p["nhan_su"] if x["dang_lam"] and not x["ma_vt"]]})


def kiem_ho_so_tiep_nhan(p: dict):
    if t := _trung([x["ma_giay"] for x in p["danh_muc"]]) + _trung([x["ma_giay"] for x in p["da_nop"]]):
        return _can("DUPLICATE_KEY", f"Mã giấy tờ lặp: {', '.join(t)}. Dòng nào đúng?")
    nop, dm = {x["ma_giay"]: x for x in p["da_nop"]}, {x["ma_giay"]: x for x in p["danh_muc"]}
    return _ok({"ma_tiep_nhan": p["ma_tiep_nhan"], "thieu": [{"ma_giay": m, "ten": x["ten"]} for m, x in dm.items() if x["bat_buoc"] and m not in nop],
                "sai": [{"ma_giay": m, "ten": dm[m]["ten"], "ly_do": x["ghi_chu"]} for m, x in nop.items() if m in dm and x["tinh_trang"] == "SAI"],
                "chua_kiem": [m for m, x in nop.items() if m in dm and x["tinh_trang"] == "CHUA_KIEM"], "ngoai_danh_muc": [m for m in nop if m not in dm]})


def ra_han_hop_dong(p: dict):
    if t := _trung([x["ma_hd"] for x in p["hop_dong"]]):
        return _can("DUPLICATE_KEY", f"Mã hợp đồng lặp: {', '.join(t)}. Dòng nào đúng?")
    nay, ra = date.fromisoformat(p["tinh_den"]), []
    # Chọn theo tình trạng ký và ngày hiệu lực. Ngày sửa tệp không có trong gói, nên bản nháp mới hơn không thể thay bản đã ký.
    phu_luc = [x for x in p["hop_dong"] if x.get("loai") == "PHU_LUC"]
    goc = [x for x in p["hop_dong"] if x.get("loai") != "PHU_LUC"]
    if t := [x["ma_hd"] for x in phu_luc if x.get("thuoc_hd") not in {y["ma_hd"] for y in goc}]:
        return _can("ORPHAN_APPENDIX", f"Phụ lục chưa rõ thuộc hợp đồng nào: {', '.join(t)}. Phụ lục này sửa hợp đồng số mấy?")
    nhap = [x["ma_hd"] for x in p["hop_dong"] if x.get("ban") == "NHAP"]
    song = [x for x in goc if x["con_hieu_luc"] and x.get("ban") != "NHAP"]
    ap_dung, trung = [], []
    for ns in dict.fromkeys(x["ma_ns"] for x in p["hop_dong"]):
        dang = [x for x in song if x["ma_ns"] == ns and x.get("ban") == "DA_KY" and x.get("hieu_luc_tu") and x["hieu_luc_tu"] <= p["tinh_den"] and (not x["het_han"] or x["het_han"] >= p["tinh_den"])]
        if len(dang) > 1:
            trung.append(f"{ns} ({', '.join(x['ma_hd'] for x in dang)})")
        elif dang:
            pl = sorted((x for x in phu_luc if x["thuoc_hd"] == dang[0]["ma_hd"] and x.get("ban") == "DA_KY" and x.get("hieu_luc_tu") and x["hieu_luc_tu"] <= p["tinh_den"]), key=lambda x: x["hieu_luc_tu"])
            ap_dung.append({"ma_ns": ns, "ma_hd": dang[0]["ma_hd"], "phu_luc": [x["ma_hd"] for x in pl]})
    if trung:
        return _can("OVERLAP_CONTRACT", f"Có hai bản đã ký cùng hiệu lực: {'; '.join(trung)}. Bản nào đang áp dụng?")
    for x in song:
        if x["het_han"] and (con := (date.fromisoformat(x["het_han"]) - nay).days) <= p["cua_so_ngay"]:
            ra.append({"ma_hd": x["ma_hd"], "ma_ns": x["ma_ns"], "het_han": x["het_han"], "con_ngay": con, "muc": "QUA_HAN" if con < 0 else "TRONG_CUA_SO"})
    return _ok({"can_xu_ly": sorted(ra, key=lambda x: (x["con_ngay"], x["ma_hd"])), "chua_co_han": [x["ma_hd"] for x in song if not x["het_han"]], "ban_ap_dung": ap_dung, "ban_nhap": nhap,
                "chua_co_ban_ky": [n for n in dict.fromkeys(x["ma_ns"] for x in p["hop_dong"]) if n not in {x["ma_ns"] for x in ap_dung}]})


def doi_soat_cong(p: dict):
    for ten in ("goc", "xac_nhan"):
        if t := _trung([f"{x['ma_ns']} {x['ngay']}" for x in p[ten]]):
            return _can("DUPLICATE_KEY", f"Có dòng công lặp: {', '.join(t[:5])}. Dòng nào đúng?")
        if t := [f"{x['ma_ns']} {x['ngay']}" for x in p[ten] if not x["ngay"].startswith(p["ky"])]:
            return _can("PERIOD_MISMATCH", f"Dòng công ngoài kỳ {p['ky']}: {', '.join(t[:5])}. Cần dữ liệu đúng kỳ.")
    g, x = ({(d["ma_ns"], d["ngay"]): d["cong"] for d in p[t]} for t in ("goc", "xac_nhan"))
    lech, khop = [], 0
    for k in sorted(g.keys() | x.keys()):
        a, b = g.get(k), x.get(k)
        if a is not None and a == b:
            khop += 1
        else:
            lech.append({"ma_ns": k[0], "ngay": k[1], "goc": a, "xac_nhan": b, "loai": "THIEU_GOC" if a is None else "THIEU_XAC_NHAN" if b is None else "LECH"})
    return _ok({"sai_lech": lech, "so_dong_khop": khop, "so_dong": khop + len(lech)})


def lap_luong_nhap(p: dict, tep: dict):
    """Dùng lại công thức của Skill hr-tinh-luong, không chép công thức sang đây. Tham số luật đọc từ tệp trong gói (tham_so_ref)."""
    if not p["cong_da_chot"] or not p["ma_ban_cong"]:
        return _can("PERIOD_NOT_CLOSED", f"Công kỳ {p['ky']} chưa chốt. Cần mã bản công đã chốt.", tt="blocked")
    sys.path.insert(0, str(SKILL_SRC / "hr-tinh-luong" / "scripts"))
    try:
        import luong
        with open(tep[p["tham_so_ref"]], encoding="utf-8-sig", newline="") as f:
            dl05 = list(csv.DictReader(f))
        try:
            k = luong.tinh(p["nguoi"], dl05, p["ky"], date.fromisoformat(p["ngay_tra"]), Decimal(str(p["cong_chuan"])), Decimal(str(p["gio_chuan"])), p["vung"])
        except (luong.ThieuDuLieu, KeyError) as e:
            return _can("MISSING_INPUT", f"Chưa đủ dữ liệu tính lương: {e}")
    finally:
        sys.path.pop(0)
    kq = {x: k[x] for x in ("ky", "ket_luan", "dong", "tong", "diem_can_duyet", "thieu")}
    if k["thieu"]:
        return _can("MISSING_INPUT", f"{len(k['thieu'])} người thiếu dữ liệu. Bổ sung rồi tính lại.", kq)
    return ("needs_approval", kq, {"code": "NEEDS_DECISION", "question": f"Có {len(k['diem_can_duyet'])} điểm cần người có quyền quyết."}) if k["diem_can_duyet"] else _ok(kq)


def kiem_tra_luong(p: dict):
    """Đối soát độc lập: đúng phiên bản đầu vào, đủ người, khớp công, phép trừ và tổng. Không tính lại lương, không sửa bảng nháp."""
    n, lech = p["bang_nhap"], []
    them = lambda ma, loai, ct: lech.append({"ma_ns": ma, "loai": loai, "chi_tiet": ct})
    if n["phien_ban_dau_vao"] != p["phien_ban_dau_vao"]:
        them(None, "SAI_PHIEN_BAN", f"Bảng nháp dùng {n['phien_ban_dau_vao']}, đầu vào đang kiểm là {p['phien_ban_dau_vao']}")
    for t in _trung([d["ma_ns"] for d in n["dong"]]):
        them(t, "TRUNG_NGUOI", "Có hai dòng trong bảng nháp")
    cong, dong = {c["ma_ns"]: c["cong"] for c in p["cong"]}, {d["ma_ns"]: d for d in n["dong"]}
    for m in sorted(cong.keys() - dong.keys()):
        them(m, "THIEU_NGUOI", "Có công nhưng không có trong bảng nháp")
    for m in sorted(dong.keys() - cong.keys()):
        them(m, "THUA_NGUOI", "Có trong bảng nháp nhưng không có công đã chốt")
    for m, d in dong.items():
        if m in cong and d["cong"] != cong[m]:
            them(m, "LECH_CONG", f"Bảng nháp {_so(d['cong'])}, công đã chốt {_so(cong[m])}")
        if Decimal(str(d["tong_thu"])) - Decimal(str(d["khau_tru"])) != Decimal(str(d["thuc_linh"])):
            them(m, "SAI_PHEP_TINH", "Tổng thu trừ khấu trừ khác thực lĩnh")
    if sum(Decimal(str(d["thuc_linh"])) for d in n["dong"]) != Decimal(str(n["tong_thuc_linh"])):
        them(None, "LECH_TONG", "Tổng thực lĩnh khác tổng các dòng")
    return _ok({"khop": not lech, "lech": lech})


def _so(x) -> str:
    return "trống" if x is None else f"{x:g}".replace(".", ",")


def kiem_ban_giao_nghi_viec(p: dict):
    if not p["ho_so_da_duyet"]:
        return _can("CASE_NOT_APPROVED", f"Hồ sơ nghỉ việc {p['ma_ns']} chưa có quyết định chấp thuận. Ai xác nhận được?", tt="blocked")
    bn, nhom = {x["ma"]: x["bang_chung"].strip() for x in p["bien_nhan"]}, {}
    for h in p["hang_muc"]:
        if not bn.get(h["ma"]):
            nhom.setdefault(h["nguoi_phu_trach"], []).append({"ma": h["ma"], "ten": h["ten"], "ly_do": "Biên nhận không ghi bằng chứng" if h["ma"] in bn else "Chưa có biên nhận"})
    ma = {h["ma"] for h in p["hang_muc"]}
    return _ok({"ma_ns": p["ma_ns"], "chua_xac_nhan": [{"nguoi_phu_trach": n, "hang_muc": h} for n, h in nhom.items()],
                "da_co_bien_nhan": [m for m, b in bn.items() if b and m in ma], "bien_nhan_ngoai_danh_muc": [m for m in bn if m not in ma],
                "pham_vi": "Chỉ kết luận trên hồ sơ đã nhận, không xác nhận thực tế đã thu hồi hay khóa tài khoản"})


def kiem_de_nghi_dich_vu(p: dict):
    ph = p["phieu"]
    thieu = [t for t in p["truong_bat_buoc"] if ph.get(t) is None or not str(ph[t]).strip()]
    return _ok({"ma_phieu": p["ma_phieu"], "du": not thieu, "thieu": thieu, "truong_la": [t for t in ph if t not in p["truong_bat_buoc"]]})


def doi_soat_tai_san(p: dict):
    ra = [{"ma_ts": m, "loai": "TRUNG_MA", "so": None, "bien_ban": None} for m in _trung([x["ma_ts"] for x in p["so"]]) + _trung([x["ma_ts"] for x in p["bien_ban"]])]
    trung, s, b, khop = {x["ma_ts"] for x in ra}, {x["ma_ts"]: x for x in p["so"]}, {x["ma_ts"]: x for x in p["bien_ban"]}, 0
    for m in sorted((s.keys() | b.keys()) - trung):
        x, y = s.get(m), b.get(m)
        if not y:
            ra.append({"ma_ts": m, "loai": "KHONG_CO_BIEN_BAN", "so": x["nguoi_giu"], "bien_ban": None})
        elif not x:
            ra.append({"ma_ts": m, "loai": "KHONG_CO_TRONG_SO", "so": None, "bien_ban": y["nguoi_giu"]})
        else:
            lech = [(lo, k) for lo, k in (("KHAC_NGUOI_GIU", "nguoi_giu"), ("KHAC_TINH_TRANG", "tinh_trang")) if x[k] != y[k]]
            ra += [{"ma_ts": m, "loai": lo, "so": x[k], "bien_ban": y[k]} for lo, k in lech]
            khop += not lech
    return _ok({"sai_lech": ra, "so_khop": khop})


def doi_soat_bao_cao(p: dict):
    if p["bo_loc_so_tong"] != p["bo_loc_danh_sach"]:
        return _can("FILTER_MISMATCH", f"Số tổng lọc theo “{p['bo_loc_so_tong']}”, danh sách lọc theo “{p['bo_loc_danh_sach']}”. Dùng bộ lọc nào?")
    ra, khop = [], 0
    for c in p["chi_tieu"]:
        dem, trung = len(set(c["ma_nguon"])), _trung(c["ma_nguon"])
        if c["so_tong"] is not None and c["so_tong"] == dem and not trung:
            khop += 1
        else:
            ra.append({"ma": c["ma"], "so_tong": c["so_tong"], "dem_lai": dem, "chenh": None if c["so_tong"] is None else c["so_tong"] - dem, "ma_trung": trung,
                       "ghi_chu": "Báo cáo chưa có số" if c["so_tong"] is None else ""})
    return _ok({"chenh": ra, "so_khop": khop})


HAM = {n.replace("_", "-"): f for n, f in list(globals().items()) if callable(f) and not n.startswith("_") and getattr(f, "__module__", "") == __name__}


def chay(ma: str, payload: dict, tep: dict):
    """tep: mã nguồn → đường dẫn tệp trong gói."""
    f = HAM[ma]
    return f(payload, tep) if f.__code__.co_argcount == 2 else f(payload)
