"""Skill 03 hr-quet-han: quét hạn của hai pháp nhân từ các sổ nguồn tại một ngày; tính lại mỗi lần, không lưu sổ riêng.

Nguồn (truyền tệp nào có; tệp không có thì nhóm đó ghi "không có sổ"):
  --dl07     DL07 › LICH (MA, VIEC, MOC, ...): lịch định kỳ, đọc mốc dạng "Ngày 07", "Ngày 01–02", "Ngày 20–25 tháng sau",
             "Ngày 12 tháng 1, 4, 7, 10", "Trước dd/mm/yyyy". Mốc "trùng ngày nghỉ thì ... liền trước" được lùi về ngày làm việc.
  --dl33     DL33 › VIEC_TON (Mã, Việc phải làm, Ai làm, Hạn, Trạng thái): việc tồn có hạn đọc được; hạn bằng chữ → cần xác nhận.
  --thu-viec DL16 › THU_VIEC: thông báo kết quả trước NGAY_KET_THUC (khi KET_LUAN trống); nhắc NGAY_NHAC_TRUOC_10.
  --thu-moi  DL16 › THU_MOI: HAN_TRA_LOI khi TRANG_THAI chưa có kết quả.
  --xoa-cv   DL16 › XOA_CV: HAN_XOA khi NGAY_DA_XOA trống.
  --dl14     DL14 (sổ hợp đồng): NGAY_HET_HAN. Hợp đồng không ghi ngày hết hạn được liệt kê riêng ở hop_dong_chua_ro_han, không bỏ qua.
             Bản soạn, bản nháp chưa ký (cột BAN_KY hoặc TRANG_THAI) và phụ lục không được coi là hợp đồng đang áp dụng: người đó vẫn bị nhắc theo
             bản đã có trước, bản nháp liệt kê ở hop_dong_ban_nhap, phụ lục ở hop_dong_phu_luc. Chọn theo ngày hiệu lực, không theo ngày sửa tệp.
  --nghi-viec DL25 › NGHI_VIEC: hợp đồng của người đã nghỉ chuyển sang nhóm hop_dong_nguoi_da_nghi, không tính quá hạn.
  --so-khac  các sổ khác có cột hạn, cách nhau dấu phẩy (DL24 › NHOM_DAI_DIEN, DOI_THOAI; DL25 › TAI_NAN, KHIEU_NAI, KY_LUAT, DAC_THU;
             DL26 › THE_VA_CHUNG_NHAN, KHAM_SUC_KHOE, THIET_BI_KIEM_DINH; DL27 › YEU_CAU, SU_CO, XOA; DL31 › DICH_VU).
Tham số: --hom-nay dd/mm/yyyy · --cua-so 30 (ngày nhìn trước) · --tuan-lam T2-T6|T2-T7 (DL08 › CS-GIOLAM) ·
         --ngay-nghi <tệp hoặc chuỗi ngày> (DL05 › TS-LE-NGAY-<năm>, DL08 › CS-TET-<năm>) · --phap-nhan MAY|BAOBI ·
         --nguoi-mac-dinh "HCNS" (người làm cho lịch DL07 không ghi người) · --excel <tệp> (ghi Excel khi > 15 dòng) ·
         --ky-moi-ngay <số ngày> (DL05 › TS-HD-KYLAI, dòng ĐÃ TRA): tính hạn ký mới cho hợp đồng xác định thời hạn đã hết hạn.
Sổ có tệp nhưng chưa có dòng nào ghi "sổ trống": chưa quét được, không phải không có hạn.
Mức: QUÁ HẠN (đã qua) · KHẨN (còn 0–3 ngày) · SẮP (4–14) · THEO DÕI (15 đến hết cửa sổ). In JSON.
Mã thoát: 2 có QUÁ HẠN; 1 có KHẨN; 0 còn lại.
"""
from __future__ import annotations

import argparse
import calendar
import csv
import json
import re
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ngay_lam_viec import doc_ngay, doc_ngay_nghi, doc_tuan, la_ngay_lam_viec, lien_truoc  # noqa: E402

XONG = re.compile(r"(✅|\bxong\b|hoàn thành|đã nộp|đã làm|đã gửi|đã xoá|đã xóa)", re.I)
BAN_NHAP = re.compile(r"bản soạn|bản nháp|\bnháp\b|dự thảo|chờ ký|chưa ký", re.I)
PHU_LUC = re.compile(r"^\s*(phụ lục|PLHĐ)", re.I)
HAN_KY = re.compile(r"(trước)?\s*(tháng|quý|quí|\bq)\s*(\d{1,2}|iv|i{1,3})\s*[/-]\s*(\d{4})", re.I)
HAN_HANG_NAM = re.compile(r"(\d{1,2})/(\d{1,2})\s*hằng năm", re.I)
HAN_TUONG_DOI = re.compile(r"(trong tuần|tuần này|\bngay\b(?!\s+khi)|\bgấp\b|phiên sau|càng sớm)", re.I)


def han_tu_chu(s: str, hn: date) -> date | None:
    """Hạn ghi bằng chữ có tháng hoặc quý: đổi ra ngày MUỘN NHẤT còn đúng nghĩa, nên đã báo quá hạn là chắc chắn quá hạn.
    'Trong tháng 8/2026' → 31/08/2026; 'Trước Q4/2026' → 30/09/2026; '05/01 hằng năm' → lần tới. Không đổi được: None."""
    m = HAN_KY.search(s or "")
    if m:
        so = {"i": 1, "ii": 2, "iii": 3, "iv": 4}.get(m.group(3).lower()) or int(re.sub(r"\D", "", m.group(3)) or 0)
        nam, quy = int(m.group(4)), not m.group(2).lower().startswith("th")
        if not 1 <= so <= (4 if quy else 12):
            return None
        dau, cuoi = (3 * so - 2, 3 * so) if quy else (so, so)
        return date(nam, dau, 1) - timedelta(days=1) if m.group(1) else date(nam, cuoi, calendar.monthrange(nam, cuoi)[1])
    m = HAN_HANG_NAM.search(s or "")
    if m:
        for nam in (hn.year, hn.year + 1):
            d = doc_ngay(f"{m.group(1)}/{m.group(2)}/{nam}")
            if d and d >= hn:
                return d
    return None


def doc_bang(tep: str) -> list[dict]:
    p = Path(tep)
    if p.suffix.lower() == ".json":
        d = json.loads(p.read_text(encoding="utf-8"))
        rows = d.get("values", []) if isinstance(d, dict) else d
    elif p.suffix.lower() == ".xlsx":
        import openpyxl
        rows = [list(r) for r in openpyxl.load_workbook(p, read_only=True, data_only=True).worksheets[-1].iter_rows(values_only=True)]
    else:
        with open(p, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.reader(f))
    cot = [str(c).strip() for c in rows[0]] if rows else []
    return [dict(zip(cot, [("" if x is None else str(x)).strip().lstrip("'") for x in r] + [""] * len(cot)))
            for r in rows[1:] if any(str(x or "").strip() for x in r)]


def _ngay_trong_thang(y: int, m: int, d: int) -> date:
    return date(y, m, min(d, calendar.monthrange(y, m)[1]))


def moc_dinh_ky(moc: str, tu: date, den: date) -> list[date]:
    """Các ngày hạn của một mốc định kỳ trong [tu, den]. Khoảng 'Ngày 01–02' lấy ngày cuối."""
    s = moc.replace("–", "-")
    d = doc_ngay(s)
    if d and re.search(r"trước|hạn|ngày\s+\d{1,2}/", s, re.I):
        return [d]
    m = re.search(r"[Nn]gày\s+(\d{1,2})(?:\s*-\s*(\d{1,2}))?", s)
    if not m:
        return []
    ngay = int(m.group(2) or m.group(1))  # "tháng sau" vẫn là một hạn mỗi tháng dương lịch vào ngày này
    thang = None
    mt = re.search(r"tháng\s+((?:\d{1,2}\s*,\s*)+\d{1,2})", s)
    if mt:
        thang = {int(x) for x in re.findall(r"\d{1,2}", mt.group(1))}
    ra = []
    y, mo = tu.year, tu.month
    for _ in range(14):
        h = _ngay_trong_thang(y, mo, ngay)
        if (thang is None or mo in thang) and tu <= h <= den:
            ra.append(h)
        mo += 1
        if mo > 12:
            y, mo = y + 1, 1
    return ra


def muc(con: int) -> str:
    return "QUÁ HẠN" if con < 0 else ("KHẨN" if con <= 3 else ("SẮP" if con <= 14 else "THEO DÕI"))


def la_ban_nhap(r: dict) -> bool:
    """Dòng sổ hợp đồng ghi rõ là bản soạn hoặc bản nháp. "Chưa thấy bản ký" không phải bản nháp: hợp đồng có thể đã ký nhưng chưa tìm được bản."""
    return bool(BAN_NHAP.search(r.get("BAN_KY", "")) or BAN_NHAP.search(r.get("TRANG_THAI", "")))


def chong_ngay(ds: list) -> list[str]:
    """Mã các hợp đồng có thời gian hiệu lực đè lên nhau. Mỗi phần tử: (mã, từ ngày hoặc None, đến ngày hoặc None)."""
    ra = []
    for i, (m, tu, den) in enumerate(ds):
        if any(i != j and (tu or date.min) <= (d2 or date.max) and (t2 or date.min) <= (den or date.max) for j, (_m, t2, d2) in enumerate(ds)):
            ra.append(m)
    return ra


def quet(a) -> dict:
    for k, v in (("nghi_viec", ""), ("so_khac", ""), ("day_du", False), ("ky_moi_ngay", 0)):  # người gọi cũ chưa có các tham số này
        if not hasattr(a, k):
            setattr(a, k, v)
    hn = doc_ngay(a.hom_nay) if a.hom_nay else date.today()
    den = hn + timedelta(days=a.cua_so)
    tu_dinh_ky = hn - timedelta(days=7)  # mốc định kỳ trong 7 ngày qua: hỏi đã làm chưa
    nghi = doc_ngay_nghi(a.ngay_nghi) if a.ngay_nghi else set()
    tuan = doc_tuan(a.tuan_lam) if a.tuan_lam else None
    dong, hoi, nhom = [], [], {}
    canh_bao = []
    if not nghi:
        canh_bao.append("Chưa có danh sách ngày nghỉ lễ đã tra (DL05 › TS-LE-NGAY-<năm>): chưa kiểm hạn rơi vào ngày lễ")
    if not tuan:
        canh_bao.append("Chưa có tuần làm việc (DL08 › CS-GIOLAM): số ngày là ngày lịch, không lùi hạn theo ngày làm việc")

    def them(nhom_ten, viec, han, nguoi, tre, buoc, pn="", nguon=""):
        if a.phap_nhan and pn and pn.upper() not in (a.phap_nhan, "CHUNG"):
            return
        con = (han - hn).days
        ghi_chu = ""
        if tuan and not la_ngay_lam_viec(han, tuan, nghi):
            ghi_chu = "hạn rơi vào ngày nghỉ"
        dong.append({"muc": muc(con), "viec": viec, "phap_nhan": pn or "chưa ghi", "han": f"{han:%d/%m/%Y}", "con_ngay": con,
                     "nguoi_lam": nguoi or "CHƯA CÓ NGƯỜI", "tre_thi_sao": tre, "buoc_ke": buoc, "nhom": nhom_ten,
                     "nguon": nguon, "ghi_chu": ghi_chu})

    # DL07 lịch định kỳ
    if a.dl07 and Path(a.dl07).exists():
        n = 0
        for r in doc_bang(a.dl07):
            for h in moc_dinh_ky(r.get("MOC", ""), tu_dinh_ky, den):
                if h > den:
                    continue
                if tuan and re.search(r"liền\s+trước", r.get("MOC", ""), re.I):
                    h = lien_truoc(h, tuan, nghi)
                if h < hn and not doc_ngay(r.get("MOC", "")):
                    hoi.append(f"{r.get('VIEC')} (mốc {h:%d/%m/%Y}) đã làm chưa?")
                    continue
                them("Lịch định kỳ DL07", r.get("VIEC", ""), h, a.nguoi_mac_dinh, "Trễ chuỗi việc tháng hoặc hạn nộp",
                     f"Làm theo {r.get('MA', '')}", "CHUNG", f"DL07 › {r.get('MA', '')} ({r.get('TRANG_THAI', '')})")
                n += 1
        nhom["Lịch định kỳ DL07"] = n
    else:
        nhom["Lịch định kỳ DL07"] = "không có sổ"
    # DL25 người đã nghỉ, để không báo hợp đồng của họ như việc phải ký tiếp
    da_nghi = {}
    if a.nghi_viec and Path(a.nghi_viec).exists():
        for r in doc_bang(a.nghi_viec):
            if r.get("MA_NS") and (r.get("NGAY_CHAM_DUT") or r.get("SO_QUYET_DINH") or r.get("NGAY_LAM_CUOI")):
                da_nghi[r["MA_NS"]] = r.get("NGAY_CHAM_DUT") or r.get("NGAY_LAM_CUOI") or "chưa ghi ngày"
    elif a.dl14:
        canh_bao.append("Chưa đối chiếu DL25 › NGHI_VIEC (--nghi-viec): hợp đồng quá hạn có thể là của người đã nghỉ")
    chua_ro_han, hd_nguoi_nghi, hd_trung, kxd, can_ky_moi, tre_hd = [], [], [], [], [], {}
    hd_nhap, hd_phu_luc, bo_han = [], [], set()  # bo_han: dòng không dùng hạn để nhắc
    if a.dl14 and Path(a.dl14).exists():
        theo_nguoi, het_han_xd = {}, {}
        so14 = doc_bang(a.dl14)
        co_ban_khac = {r.get("MA_NS") for r in so14 if r.get("MA_NS") and not la_ban_nhap(r) and not PHU_LUC.search(r.get("LOAI", ""))
                       and (doc_ngay(r.get("NGAY_HET_HAN", "")) or re.search(r"không xác định thời hạn|KXĐTH", r.get("LOAI", ""), re.I))}
        tiep = [(r["MA_NS"], doc_ngay(r.get("HIEU_LUC_TU", ""))) for r in so14 if r.get("MA_NS") in co_ban_khac and not la_ban_nhap(r) and not PHU_LUC.search(r.get("LOAI", ""))]
        for i, r in enumerate(so14):
            pn, m = r.get("PHAP_NHAN", ""), r.get("MA_NS") or r.get("MA_HD") or "chưa mã"
            if a.phap_nhan and pn and pn.upper() not in (a.phap_nhan, "CHUNG"):
                continue
            het, loai = doc_ngay(r.get("NGAY_HET_HAN", "")), r.get("LOAI", "")
            if r.get("MA_NS") in da_nghi:
                hd_nguoi_nghi.append({"ma": m, "phap_nhan": pn, "cham_dut": da_nghi[m], "het_han_ghi_trong_so": r.get("NGAY_HET_HAN", "")})
                continue
            if PHU_LUC.search(loai):
                bo_han.add(i)
                hd_phu_luc.append({"ma": m, "phu_luc": r.get("MA_HD") or "không số", "hieu_luc_tu": r.get("HIEU_LUC_TU", ""), "da_ky": not la_ban_nhap(r)})
                if het:
                    hoi.append(f"{m}: phụ lục {r.get('MA_HD', '')} ghi ngày hết hạn {het:%d/%m/%Y}; không dùng phụ lục để đổi thời hạn hợp đồng, cần xem lại")
                continue
            if het and any(n == r.get("MA_NS") and tu and tu > het for n, tu in tiep):
                bo_han.add(i)  # đã có hợp đồng kế tiếp bắt đầu sau ngày hết hạn này
            if la_ban_nhap(r):
                hd_nhap.append({"ma": m, "hop_dong": r.get("MA_HD") or "không số", "hieu_luc_tu": r.get("HIEU_LUC_TU", ""), "het_han": r.get("NGAY_HET_HAN", ""),
                                "ban_dang_ap_dung": "có bản khác trong sổ" if r.get("MA_NS") in co_ban_khac else "chưa có"})
                if r.get("MA_NS") in co_ban_khac:
                    bo_han.add(i)
                    continue
                if not het:
                    chua_ro_han.append({"ma": m, "phap_nhan": pn, "loai": (loai[:60] or "không ghi loại") + " (bản nháp, chưa ký)"})
                continue
            if not het and re.search(r"không xác định thời hạn|KXĐTH", loai, re.I):
                if not re.search(r"ĐÃ DUYỆT|ĐÃ ĐỐI CHIẾU", r.get("TRANG_THAI", "")):
                    kxd.append(m)  # nguồn xếp là không xác định thời hạn nhưng chưa thấy bản ký
            elif not het:
                chua_ro_han.append({"ma": m, "phap_nhan": pn, "loai": loai[:80] or "không ghi loại"})
            if not het or het >= hn:
                theo_nguoi.setdefault(m, []).append((r.get("MA_HD") or loai[:30] or "không số", doc_ngay(r.get("HIEU_LUC_TU", "")), het))
            elif re.search(r"xác định thời hạn|XĐTH", loai, re.I) and not re.search(r"không xác định|KXĐTH", loai, re.I) and het > het_han_xd.get(m, (date.min,))[0]:
                het_han_xd[m] = (het, pn)
        hd_trung = [{"ma": m, "hop_dong": c} for m, ds in theo_nguoi.items() if re.search(r"\d", m) and (c := chong_ngay(ds))]
        for m, (het, pn) in het_han_xd.items():
            if m in theo_nguoi:  # đã có hợp đồng khác còn hạn
                continue
            moc = het + timedelta(days=a.ky_moi_ngay) if a.ky_moi_ngay else None
            con = (moc - hn).days if moc else None
            tre_hd[m] = (f"Hạn ký mới {moc:%d/%m/%Y}, " + (f"còn {con} ngày" if con >= 0 else f"đã qua {-con} ngày")) if moc else "Chưa có mốc ký mới (DL05 › TS-HD-KYLAI), cần tra ngay"
            if nh := [x["hop_dong"] for x in hd_nhap if x["ma"] == m]:
                tre_hd[m] += f"; mới có bản nháp {', '.join(nh)}, chưa ký"
            can_ky_moi.append({"ma": m, "phap_nhan": pn, "het_han": f"{het:%d/%m/%Y}", "han_ky_moi": f"{moc:%d/%m/%Y}" if moc else "", "con_ngay": con, "tinh_trang": tre_hd[m]})
        can_ky_moi.sort(key=lambda x: (x["con_ngay"] is None, (x["con_ngay"] or 0) < 0, abs(x["con_ngay"] or 0)))
    # Các sổ khác có cột hạn (DL24–DL28, DL31…)
    COT_HAN = ("HAN_GIAI_QUYET", "HAN_THOI_HIEU", "HAN_XOA_KY_LUAT", "HAN_BIEN_BAN", "HET_HAN_DANH_SACH", "NGAY_KHAM_KE_TIEP", "HAN_KIEM_DINH",
               "NGAY_HET_HAN", "NGAY_HET_HAN_TRONG_TEP", "HAN_TRA_LOI", "HAN_BAO", "HAN_XOA", "HAN", "DEN_NGAY", "NGAY_MOC")
    COT_XONG = ("NGAY_TRA_LOI", "NGAY_DA_XOA", "NGAY_XONG", "NGAY_THU")
    for tep in [x.strip() for x in a.so_khac.split(",") if x.strip()]:
        ten = Path(tep).stem
        if not Path(tep).exists():
            nhom[ten] = "không có sổ"
            continue
        n, bang = 0, doc_bang(tep)
        for r in bang:
            if any(r.get(c) for c in COT_XONG) or XONG.search(r.get("TRANG_THAI", "")):
                continue
            for c in COT_HAN:
                h = doc_ngay(r.get(c, "")) if r.get(c) else None
                if h and h <= den:
                    dau = [v for k, v in r.items() if v and k not in (c, "PHAP_NHAN", "NGUON", "TRANG_THAI", "GHI_CHU")][:2]
                    them(ten, " ".join(dau)[:120], h, r.get("NGUOI_LAM", "") or a.nguoi_mac_dinh, (r.get("GHI_CHU", "") or "Quá hạn mà chưa xử lý")[:100],
                         "Mở sổ, xác nhận tình trạng thật rồi xử lý", r.get("PHAP_NHAN", ""), f"{ten} › {c} ({r.get('TRANG_THAI', '') or 'chưa ghi trạng thái'})")
                    n += 1
        nhom[ten] = n if n else ("sổ trống" if not bang else "không có hạn trong cửa sổ")
    # DL33 việc tồn
    chua_ngay = []
    if a.dl33 and Path(a.dl33).exists():
        n = 0
        for r in doc_bang(a.dl33):
            tt = r.get("Trạng thái", "")
            if XONG.search(tt):
                continue
            han = doc_ngay(r.get("Hạn", "")) or han_tu_chu(r.get("Hạn", ""), hn)
            viec = r.get("Việc phải làm", "")[:120]
            if han and not doc_ngay(r.get("Hạn", "")):
                viec += f" (sổ ghi hạn: {r['Hạn'][:30]})"
            if not han:
                chua_ngay.append({"ma": r.get("Mã", ""), "viec": viec, "han_ghi": r.get("Hạn", "").strip() or "(trống)", "nguoi_lam": r.get("Ai làm", ""),
                                  "phap_nhan": r.get("PHAP_NHAN", ""), "tre_thi_sao": r.get("Vì sao — rủi ro nếu bỏ qua", "")[:100]})
                hoi.append(f"{r.get('Mã', '')}: hạn '{r.get('Hạn', '')[:40]}' chưa rõ ngày")
                continue
            if han > den:
                continue
            them("Việc tồn DL33", viec, han, r.get("Ai làm", ""), r.get("Vì sao — rủi ro nếu bỏ qua", "")[:100],
                 "Cập nhật trạng thái hoặc dời hạn (người quyết)", r.get("PHAP_NHAN", ""), f"DL33 › {r.get('Mã', '')}")
            n += 1
        nhom["Việc tồn DL33"] = n
    else:
        nhom["Việc tồn DL33"] = "không có sổ"
    # DL16 thử việc, thư mời, xoá CV; DL14 hợp đồng
    nguon16 = [
        ("Thử việc DL16", a.thu_viec, lambda r: [] if r.get("KET_LUAN") else
         [("Thông báo kết quả thử việc " + r.get("MA_NS", ""), r.get("NGAY_KET_THUC"), "Quá thời hạn mà chưa thông báo kết quả",
           "Lấy phiếu đánh giá, gọi hr-theo-doi-thu-viec"),
          ("Nhắc lấy đánh giá thử việc " + r.get("MA_NS", ""), r.get("NGAY_NHAC_TRUOC_10"), "Không kịp đánh giá trước hạn",
           "Gửi quản lý phiếu đánh giá")]),
        ("Thư mời DL16", a.thu_moi, lambda r: [] if XONG.search(r.get("TRANG_THAI", "")) or re.search(r"nhận lời|từ chối", r.get("TRANG_THAI", ""), re.I) else
         [("Hạn trả lời thư mời " + r.get("MA_UV", ""), r.get("HAN_TRA_LOI"), "Mất ứng viên hoặc giữ chỗ quá lâu", "Liên hệ ứng viên")]),
        ("Xoá CV DL16", a.xoa_cv, lambda r: [] if r.get("NGAY_DA_XOA") else
         [("Xoá CV hết hạn lưu " + r.get("MA_UV", ""), r.get("HAN_XOA"), "Giữ dữ liệu cá nhân quá hạn", "Xoá theo quy trình, ghi NGAY_DA_XOA")]),
        ("Hợp đồng DL14", a.dl14, lambda r: [("HĐLĐ hết hạn " + r.get("MA_NS", r.get("Mã", "")), r.get("NGAY_HET_HAN"),
                                              tre_hd.get(r.get("MA_NS"), "Hết hạn mà chưa ký tiếp hoặc thông báo"), "Gọi hr-soan-hop-dong")]),
    ]
    for ten, tep, ham in nguon16:
        if not (tep and Path(tep).exists()):
            nhom[ten] = "không có sổ"
            continue
        n, bang = 0, doc_bang(tep)
        for i, r in enumerate(bang):
            if ten.startswith("Hợp đồng") and (r.get("MA_NS") in da_nghi or i in bo_han):
                continue
            for viec, han_s, tre, buoc in ham(r):
                han = doc_ngay(han_s)
                if not han:
                    if han_s:
                        hoi.append(f"{viec}: hạn '{han_s}' không đọc được")
                    continue
                if han > den:
                    continue
                nguoi = a.nguoi_mac_dinh + (f" (người quyết: {r['NGUOI_QUYET']})" if r.get("NGUOI_QUYET") else "")
                them(ten, viec, han, nguoi, tre, buoc, r.get("PHAP_NHAN", ""), ten)
                n += 1
        nhom[ten] = n if n else ("sổ trống" if not bang else "không có hạn trong cửa sổ")
    thu = {"QUÁ HẠN": 0, "KHẨN": 1, "SẮP": 2, "THEO DÕI": 3}
    dong.sort(key=lambda x: (thu[x["muc"]], x["con_ngay"]))
    qua, khan = sum(x["muc"] == "QUÁ HẠN" for x in dong), sum(x["muc"] == "KHẨN" for x in dong)
    lam_truoc = dong[0]["viec"] if dong else "không có"
    if can_ky_moi and can_ky_moi[0]["con_ngay"] is not None and can_ky_moi[0]["con_ngay"] >= 0:
        lam_truoc = f"ký mới hợp đồng {can_ky_moi[0]['ma']}, hạn {can_ky_moi[0]['han_ky_moi']}"
    return {"hom_nay": f"{hn:%d/%m/%Y}", "den": f"{den:%d/%m/%Y}", "dong_dau": f"{qua} việc quá hạn, {khan} việc khẩn; làm trước: {lam_truoc}",
            "dong": dong, "nhom": nhom, "viec_chua_co_ngay": chua_ngay, "can_xac_nhan": hoi if a.day_du else hoi[:5], "so_cau_hoi_con_lai": 0 if a.day_du else max(0, len(hoi) - 5),
            "hop_dong_can_ky_moi": can_ky_moi, "hop_dong_chua_ro_han": chua_ro_han, "khong_xac_dinh_thoi_han_cho_xac_nhan": kxd, "hop_dong_nguoi_da_nghi": hd_nguoi_nghi, "hop_dong_trung_thoi_gian": hd_trung,
            "hop_dong_ban_nhap": hd_nhap, "hop_dong_phu_luc": hd_phu_luc,
            "chua_co_nguoi": sum(x["nguoi_lam"] == "CHƯA CÓ NGƯỜI" for x in dong), "canh_bao": canh_bao}


def ghi_excel(kq: dict, ra: Path) -> None:
    import openpyxl
    from openpyxl.styles import Alignment, Font
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "HAN"
    cot = ["Mức", "Việc", "Pháp nhân", "Hạn", "Còn (ngày)", "Người làm", "Trễ thì sao", "Bước kế", "Nguồn", "Ghi chú"]
    ws.append(cot)
    for c in ws[1]:
        c.font = Font(bold=True)
    for x in kq["dong"]:
        ws.append([x["muc"], x["viec"], x["phap_nhan"], x["han"], x["con_ngay"], x["nguoi_lam"], x["tre_thi_sao"], x["buoc_ke"],
                   x["nguon"], x["ghi_chu"]])
    ws.freeze_panes = "A2"
    # Ba trang phụ để người chỉ mở tệp cũng thấy: hợp đồng phải xem tay, việc sổ chưa ghi ngày, nhóm nào chưa quét được
    hd = [("Hết hạn, cần ký mới", x["ma"], x["phap_nhan"], f"Hết hạn {x['het_han']}. {x['tinh_trang']}") for x in kq.get("hop_dong_can_ky_moi", [])]
    hd += [("Chưa rõ hạn", x["ma"], x["phap_nhan"], x["loai"]) for x in kq.get("hop_dong_chua_ro_han", [])]
    hd += [("Hai hợp đồng cùng hiệu lực", x["ma"], "", " và ".join(x["hop_dong"])) for x in kq.get("hop_dong_trung_thoi_gian", [])]
    hd += [("Ghi không xác định thời hạn, chưa thấy bản ký", m, "", "") for m in kq.get("khong_xac_dinh_thoi_han_cho_xac_nhan", [])]
    hd += [("Bản nháp, chưa ký", x["ma"], "", f"{x['hop_dong']}, dự kiến từ {x['hieu_luc_tu'] or 'chưa ghi'}; bản đang áp dụng: {x['ban_dang_ap_dung']}") for x in kq.get("hop_dong_ban_nhap", [])]
    hd += [("Người đã nghỉ, chỉ cập nhật sổ", x["ma"], x["phap_nhan"], f"Chấm dứt {x['cham_dut']}") for x in kq.get("hop_dong_nguoi_da_nghi", [])]
    nghia = {"sổ trống": "Chưa quét được: sổ chưa có dòng nào", "không có sổ": "Chưa quét được: chưa đưa sổ", "không có hạn trong cửa sổ": "Đã quét, không có hạn trong thời gian xem"}
    for ten, tieu_de, rows in (("HOP_DONG_CAN_XEM", ["Nhóm", "Mã", "Pháp nhân", "Chi tiết"], hd),
                               ("VIEC_CHUA_CO_NGAY", ["Mã", "Việc", "Hạn ghi trong sổ", "Người làm", "Pháp nhân", "Trễ thì sao", "Ngày chốt (HCNS điền)"],
                                [(x["ma"], x["viec"], x["han_ghi"], x["nguoi_lam"], x["phap_nhan"], x["tre_thi_sao"], "") for x in kq.get("viec_chua_co_ngay", [])]),
                               ("DA_QUET", ["Nhóm hạn", "Kết quả", "Nghĩa là"], [(k, v, nghia.get(v, f"{v} hạn")) for k, v in kq.get("nhom", {}).items()])):
        w2 = wb.create_sheet(ten)
        w2.append(tieu_de)
        for c in w2[1]:
            c.font = Font(bold=True)
        for r in rows:
            w2.append(list(r))
        w2.freeze_panes = "A2"
    for tr in wb:
        for cot in tr.columns:
            tr.column_dimensions[cot[0].column_letter].width = min(max(len(str(c.value or "")) for c in cot) + 2, 48)
            for c in cot:
                c.alignment = Alignment(wrap_text=True, vertical="top")
    ra.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(ra))


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    for k in ("dl07", "dl33", "thu_viec", "thu_moi", "xoa_cv", "dl14", "nghi_viec", "so_khac", "ngay_nghi", "tuan_lam", "hom_nay", "excel"):
        ap.add_argument("--" + k.replace("_", "-"), default="")
    ap.add_argument("--cua-so", type=int, default=30)
    ap.add_argument("--ky-moi-ngay", type=int, default=0)
    ap.add_argument("--day-du", action="store_true", help="in hết câu cần xác nhận, không cắt ở 5")
    ap.add_argument("--phap-nhan", default="", choices=["", "MAY", "BAOBI"])
    ap.add_argument("--nguoi-mac-dinh", default="HCNS")
    a = ap.parse_args(argv)
    kq = quet(a)
    if a.excel and (len(kq["dong"]) > 15 or len(kq["viec_chua_co_ngay"]) > 5):
        ghi_excel(kq, Path(a.excel))
        kq["excel"] = a.excel
    chua = kq["viec_chua_co_ngay"]
    if not a.day_du and len(chua) > 8:  # in gọn ra màn hình, danh sách đủ nằm ở trang VIEC_CHUA_CO_NGAY
        gap = [x for x in chua if HAN_TUONG_DOI.search(x["han_ghi"])]
        kq = {**kq, "viec_chua_co_ngay": (gap or chua)[:8], "so_viec_chua_co_ngay": len(chua)}
    print(json.dumps(kq, ensure_ascii=False, indent=1))
    return 2 if any(x["muc"] == "QUÁ HẠN" for x in kq["dong"]) else (1 if any(x["muc"] == "KHẨN" for x in kq["dong"]) else 0)


if __name__ == "__main__":
    sys.exit(main())
