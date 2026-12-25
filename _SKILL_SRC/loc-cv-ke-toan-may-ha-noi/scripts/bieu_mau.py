# -*- coding: utf-8 -*-
"""Lõi kiểm biểu mẫu lọc CV dạng dải điểm (phuong_phap BIEU_MAU_DAI_DIEM) và phiếu đánh giá theo biểu mẫu đó.

Nguồn mã duy nhất: _CONG_CU/modules/bieu_mau.py (xưởng HR Đức Phát). Khi đóng gói, chép nguyên vào scripts/ của skill
loc-cv-sale-may-ha-noi và loc-cv-ke-toan-may-ha-noi; không sửa tay bản trong skill. Chỉ dùng thư viện chuẩn.
Biểu mẫu không nhúng trong skill: dl11_sang_bieu_mau.py dựng biểu mẫu từ Bộ Não HR (DL11 của vị trí, DL08) mỗi lần chạy.

Biểu mẫu (kiem_bieu_mau, mã phép kiểm NT-TD15):
  01 cấu trúc, mã tiêu chí không trùng · 02 tổng điểm tối đa 100 · 03 mã tiêu chí không trùng
  04 dải điểm phủ kín 0..tối đa, không chồng (điểm DL11 không dùng tới nằm trong dải có "khong_dung": true)
  05 không thuộc tính được bảo vệ trong tiêu chí
  06 điều kiện tối thiểu (nếu biểu mẫu có) khai đủ mã, nội dung, căn cứ, ba trạng thái, cách xử lý và nhóm gọi riêng;
     không cộng vào điểm · 07 ngưỡng giảm dần, thấp nhất 0, có trạng thái áp dụng

Phiếu một ứng viên (kiem_ung_vien, mã NT-TD05):
  01 đủ tiêu chí, mỗi tiêu chí một lần, điểm nguyên trong 0..tối đa và không rơi vào dải không dùng, trạng thái hợp lệ;
     đủ điều kiện tối thiểu, trạng thái điều kiện khớp số tháng có căn cứ hoặc trình độ ghi trên CV
  02 câu trong ngoặc kép ở phần bằng chứng có nguyên văn trong CV, đúng trang (Tr. N) hoặc đúng đoạn (p003)
  03 tổng ghi bằng tổng điểm tiêu chí · 04 "Chưa thể chấm" không cho 0, không tính tổng; thiếu thông tin có nội dung cần làm rõ;
     điều kiện tối thiểu "Chưa xác định" thì trạng thái dữ liệu "Tạm thời — cần làm rõ"
  05 nhóm theo điểm khớp ngưỡng, có đề xuất xử lý, hồ sơ chưa vào nhóm cao nhất có lý do chưa phù hợp;
     "Chưa đáp ứng" điều kiện tối thiểu thì có lý do và ở nhóm gọi riêng, "Chưa xác định" thì gọi xác minh hoặc bổ sung
  06 căn cứ, nhận xét, lý do không chứa thuộc tính được bảo vệ hay suy diễn bị cấm
  07 cờ chất lượng dữ liệu, chỉ dẫn lạ, mâu thuẫn, tệp không phải CV dẫn tới đúng trạng thái dữ liệu

Cả lô (kiem_lo, mã NT-TD18):
  01 nhóm gọi nhất quán với nhóm theo điểm và điều kiện tối thiểu; nhóm theo điểm có "goi_so_van" (ví dụ 70–79 "cân nhắc
     tích cực (gọi sơ vấn)" của DL11) được đối xử như nhóm cao nhất · 02 mọi hồ sơ có trạng thái dữ liệu, mã không trùng,
     khớp kiểm kê · 03 hồ sơ cần làm rõ, bổ sung có đề xuất xử lý và nội dung cần hỏi · 04 đồng điểm có ghi chú;
     che_do "an_danh" thì gói không có liên hệ

Điều kiện tối thiểu (dieu_kien_toi_thieu): xét riêng, không cộng vào điểm, ba trạng thái Đáp ứng · Chưa đáp ứng · Chưa xác định.
  - THANG_KINH_NGHIEM: so số tháng chắc chắn (so_thang) và số tháng tối đa có thể (so_thang_toi_da) với nguong_thang.
  - TRINH_DO (thêm 18/12/2026): so bậc cao nhất ghi trên CV (trinh_do) với muc_toi_thieu theo TRINH_DO_BAC; điều kiện có
    ngành thì thêm nganh_khop (true, false, null). Chưa ghi trinh_do thì chỉ được "Chưa xác định".
  - Loại khác: chỉ kiểm có trạng thái hợp lệ và căn cứ.
Biểu mẫu không có điều kiện tối thiểu thì mọi phép kiểm giữ như bản đầu (tương thích ngược)."""
import re
import unicodedata

PHUONG_PHAP = "BIEU_MAU_DAI_DIEM"
CHUA_THE_CHAM = "Chưa thể chấm"
TAM_THOI = "Tạm thời — cần làm rõ"
CHUA_THE_HIEN = "chưa thể hiện trên cv"
CO_DU_LIEU = ("OCR_KEM", "KY_TU_LOI", "MAT_TRANG", "KHONG_DOC_DUOC", "CHI_DAN_LA", "MAU_THUAN", "NGAY_KHONG_HOP_LE")
CO_KHONG_PHAI_CV = "KHONG_PHAI_CV"
DK_DAP_UNG = "Đáp ứng"
DK_CHUA_DAP_UNG = "Chưa đáp ứng"
DK_CHUA_XAC_DINH = "Chưa xác định"
DK_TRANG_THAI = (DK_DAP_UNG, DK_CHUA_DAP_UNG, DK_CHUA_XAC_DINH)
# Thang trình độ, thấp đến cao (điều kiện loại TRINH_DO).
TRINH_DO_BAC = ("THCS", "THPT", "Trung cấp", "Cao đẳng", "Đại học", "Thạc sĩ", "Tiến sĩ")

# Mẫu cụm thuộc tính được bảo vệ hoặc suy diễn bị cấm (giữ từ bản 07/12/2026).
MAU_CAM = [
    (r"\bgiới tính\b|\bnam giới\b|\bnữ giới\b", "GIOI_TINH"),
    (r"\bđộ tuổi\b|\btuổi\b(?! nghề)|\bnăm sinh\b|\bngày sinh\b|\bsinh ngày\b", "TUOI"),
    (r"\bdân tộc\b", "DAN_TOC"),
    (r"\btôn giáo\b|\btín ngưỡng\b", "TON_GIAO"),
    (r"\bhôn nhân\b|\bđộc thân\b|\bkết hôn\b|\bly hôn\b|\bly thân\b", "HON_NHAN"),
    (r"\bthai sản\b|\bmang thai\b|\bcó thai\b|\bcon nhỏ\b", "THAI_SAN"),
    (r"\bsức kho[ẻe]\b|\bkhuyết tật\b|\bHIV\b", "SUC_KHOE"),
    (r"\bngoại hình\b|\bchiều cao\b|\bcân nặng\b|\bưa nhìn\b", "NGOAI_HINH"),
    (r"\bquê quán\b|\bnguyên quán\b|\bhộ khẩu\b", "QUE_QUAN"),
    (r"\bchính kiến\b|\bđảng viên\b", "CHINH_KIEN"),
    (r"\btrường (top|danh tiếng|nổi tiếng|hàng đầu)\b|\bdanh tiếng\b", "DANH_TIENG"),
    (r"\bkhoảng trống\b|\bnhảy việc\b", "KHOANG_TRONG"),
    (r"\bvăn phong\b|\bgiọng nói\b|\btính cách\b", "SUY_DIEN_TINH_CACH"),
    (r"\b(ảnh|hình) (chân dung|thẻ|cá nhân)\b|\bảnh\b(?! hưởng)", "ANH"),
]
# Cụm nói về dạng tệp, không phải ảnh của ứng viên: bỏ trước khi quét.
_DANG_TEP = r"(bản|dạng|tệp|trang|pdf|cv) (ảnh|scan|quét)\b|ảnh chụp màn hình|không có lớp chữ"
_PII = [r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", r"(?<![0-9])(?:\+?84|0)(?:[\s.-]?[0-9]){9,10}(?![0-9])", r"(?<![0-9])[0-9]{12}(?![0-9])"]


def NFC(s):
    return unicodedata.normalize("NFC", s or "")


def quet_cam(text):
    t = re.sub(_DANG_TEP, " ", NFC(text).lower())
    return sorted({loai for p, loai in MAU_CAM if re.search(p, t)})


def chuan_hoa(s):
    """Chuẩn hóa để so trích dẫn: NFC, gạch nối, ngoặc kép, bỏ ký tự ẩn, gộp khoảng trắng, không phân biệt hoa thường."""
    s = NFC(s)
    s = re.sub(r"[­​‌‍﻿]", "", s)
    s = re.sub(r"[‐‑‒–—―−]", "-", s)
    s = s.replace("“", '"').replace("”", '"').replace("’", "'").replace("‘", "'")
    s = re.sub(r"\s*-\s*", "-", s)
    s = re.sub(r"\s*/\s*", "/", s)
    return re.sub(r"\s+", " ", s).strip().casefold()


# ---------------- biểu mẫu ----------------
def la_bieu_mau(x):
    return isinstance(x, dict) and x.get("phuong_phap") == PHUONG_PHAP and isinstance(x.get("tieu_chi"), list) and bool(x["tieu_chi"]) and \
        all(isinstance(t, dict) and isinstance(t.get("dai"), list) and "toi_da" in t for t in x["tieu_chi"])


def tieu_chi_theo_ma(bm):
    return {t["ma"]: t for t in bm["tieu_chi"]}


def dai_cua(diem, tc):
    for d in tc.get("dai", []):
        if d["tu"] <= diem <= d["den"]:
            return d["nhan"]
    return None


def dai_khong_dung(diem, tc):
    """True khi điểm rơi vào dải mà nguồn tiêu chí không dùng (ví dụ DL11 chỉ có mức 0, 2, 4–9...)."""
    return any(d.get("khong_dung") and d["tu"] <= diem <= d["den"] for d in tc.get("dai", []))


def bac_trinh_do(s):
    """Vị trí của trình độ trong TRINH_DO_BAC (None nếu không nhận ra)."""
    t = NFC(s).strip().casefold()
    for i, x in enumerate(TRINH_DO_BAC):
        if t == x.casefold():
            return i
    return None


def trang_thai_trinh_do(d, x):
    """Trạng thái đúng theo trình độ ghi ở hồ sơ x (trinh_do, nganh_khop) với điều kiện d; None khi chưa đủ để kết luận."""
    td = x.get("trinh_do")
    if td in (None, ""):
        return None
    b, m = bac_trinh_do(td), bac_trinh_do(d.get("muc_toi_thieu"))
    if b is None or m is None:
        return None
    if b < m:
        return DK_CHUA_DAP_UNG
    if d.get("nganh"):
        nk = x.get("nganh_khop")
        return DK_DAP_UNG if nk is True else (DK_CHUA_DAP_UNG if nk is False else None)
    return DK_DAP_UNG


def nhom_theo_diem(tong, bm):
    if tong is None:
        return CHUA_THE_CHAM
    for n in sorted(bm["nguong"], key=lambda x: -x["tu"]):
        if tong >= n["tu"]:
            return n["nhom"]
    return None


def dieu_kien_cua(bm):
    """Danh sách điều kiện tối thiểu của biểu mẫu (rỗng nếu không có)."""
    return [d for d in (bm.get("dieu_kien_toi_thieu") or []) if isinstance(d, dict)] if isinstance(bm, dict) else []


def nhom_goi_dk(bm):
    """Nhóm gọi dành cho hồ sơ chưa đáp ứng điều kiện tối thiểu (None nếu biểu mẫu không có điều kiện)."""
    return bm.get("nhom_goi_chua_dap_ung") if dieu_kien_cua(bm) else None


def dk_theo_trang_thai(uv, bm, trang_thai):
    """Mã các điều kiện tối thiểu của hồ sơ đang ở trạng thái cho trước."""
    ghi = {d.get("ma"): d for d in (uv.get("dieu_kien") or []) if isinstance(d, dict)}
    return [d["ma"] for d in dieu_kien_cua(bm) if (ghi.get(d["ma"]) or {}).get("trang_thai") == trang_thai]


def _ghi(kq, i, ok, ct, muc="FAIL"):
    kq.append({"id": i, "ket_qua": "PASS" if ok else muc, "chi_tiet": ct})


def kiem_bieu_mau(bm):
    kq = []
    tc = bm.get("tieu_chi") if isinstance(bm, dict) else None
    loi = []
    if not isinstance(bm, dict) or bm.get("phuong_phap") != PHUONG_PHAP:
        loi.append(f"phuong_phap phải là {PHUONG_PHAP}")
    for k in ("id", "phien_ban", "nguon", "trang_thai", "nguong", "trang_thai_du_lieu"):
        if not (isinstance(bm, dict) and bm.get(k)):
            loi.append(f"thiếu {k}")
    if not tc:
        loi.append("không có tiêu chí")
    for t in tc or []:
        for k in ("ma", "ten", "toi_da", "dai"):
            if t.get(k) in (None, "", []):
                loi.append(f"{t.get('ma', '?')}: thiếu {k}")
    _ghi(kq, "NT-TD15-01", not loi, "; ".join(loi[:8]) or f"Biểu mẫu {bm.get('id')} bản {bm.get('phien_ban')}: {len(tc or [])} tiêu chí")
    tong = sum(int(t.get("toi_da") or 0) for t in tc or [])
    _ghi(kq, "NT-TD15-02", tong == 100, f"Tổng điểm tối đa = {tong}")
    ma = [t.get("ma") for t in tc or []]
    trung = sorted({m for m in ma if ma.count(m) > 1})
    _ghi(kq, "NT-TD15-03", not trung, f"Mã tiêu chí trùng: {trung or 'không'}")
    hong = []
    for t in tc or []:
        ds = sorted(t.get("dai") or [], key=lambda d: d["tu"])
        if not ds or ds[0]["tu"] != 0 or ds[-1]["den"] != t.get("toi_da"):
            hong.append(f"{t.get('ma')}: dải không phủ từ 0 đến {t.get('toi_da')}")
        for a, b in zip(ds, ds[1:]):
            if b["tu"] != a["den"] + 1:
                hong.append(f"{t.get('ma')}: dải {a['tu']}–{a['den']} và {b['tu']}–{b['den']} chồng hoặc hở")
        if any(not d.get("nhan") or d["tu"] > d["den"] for d in ds):
            hong.append(f"{t.get('ma')}: dải thiếu nhãn hoặc ngược")
        if ds and all(d.get("khong_dung") for d in ds):
            hong.append(f"{t.get('ma')}: không có dải nào dùng được")
    kd = sum(1 for t in tc or [] for d in t.get("dai") or [] if d.get("khong_dung"))
    _ghi(kq, "NT-TD15-04", not hong, "; ".join(hong[:6]) or "Mọi dải phủ kín, không chồng, có nhãn" + (f"; {kd} dải điểm không dùng" if kd else ""))
    duoc = set((bm.get("thuoc_tinh_duoc_neu") or {}).keys()) if isinstance(bm, dict) else set()
    cam = []
    for t in tc or []:
        chu = " ".join([t.get("ten", ""), t.get("dau_hieu", ""), t.get("ghi_chu_dai", "")] + [d.get("nhan", "") for d in t.get("dai", [])])
        f = [x for x in quet_cam(chu) if x not in duoc]
        if f:
            cam.append(f"{t.get('ma')}: {', '.join(f)}")
    _ghi(kq, "NT-TD15-05", not cam, f"Phát hiện: {cam or 'không'}" + (f"; được nêu có giải thích: {sorted(duoc)}" if duoc else ""))
    goc_dk = bm.get("dieu_kien_toi_thieu") if isinstance(bm, dict) else None
    if goc_dk:
        dk = dieu_kien_cua(bm)
        loi6 = [] if isinstance(goc_dk, list) and len(dk) == len(goc_dk) else ["dieu_kien_toi_thieu phải là danh sách đối tượng"]
        ma_dk = [d.get("ma") for d in dk]
        loi6 += [f"mã điều kiện trùng {m}" for m in sorted({m for m in ma_dk if ma_dk.count(m) > 1})]
        loi6 += [f"mã điều kiện {m} trùng mã tiêu chí" for m in ma_dk if m in ma]
        for d in dk:
            for k in ("ma", "ten", "can_cu", "khi_chua_dap_ung", "khi_chua_xac_dinh"):
                if not str(d.get(k) or "").strip():
                    loi6.append(f"{d.get('ma', '?')}: thiếu {k}")
            if list(d.get("trang_thai") or []) != list(DK_TRANG_THAI):
                loi6.append(f"{d.get('ma')}: trạng thái phải là {' · '.join(DK_TRANG_THAI)}")
            if d.get("loai") == "THANG_KINH_NGHIEM" and not (isinstance(d.get("nguong_thang"), int) and not isinstance(d.get("nguong_thang"), bool) and d["nguong_thang"] > 0):
                loi6.append(f"{d.get('ma')}: loại THANG_KINH_NGHIEM cần nguong_thang là số nguyên dương")
            if d.get("loai") == "TRINH_DO" and bac_trinh_do(d.get("muc_toi_thieu")) is None:
                loi6.append(f"{d.get('ma')}: loại TRINH_DO cần muc_toi_thieu thuộc {', '.join(TRINH_DO_BAC)}")
            f = [x for x in quet_cam(" ".join([str(d.get("ten") or ""), str(d.get("can_cu") or "")])) if x not in duoc]
            if f:
                loi6.append(f"{d.get('ma')}: chạm thuộc tính được bảo vệ {f}")
        ng_goi = bm.get("nhom_goi") or []
        g = bm.get("nhom_goi_chua_dap_ung")
        if len(ng_goi) < 5:
            loi6.append("biểu mẫu có điều kiện tối thiểu cần 5 nhóm gọi (gọi sơ vấn, gọi xác minh, đề nghị bổ sung, nhóm chưa đáp ứng, không phù hợp)")
        elif g not in ng_goi[3:-1]:
            loi6.append(f"nhom_goi_chua_dap_ung '{g}' phải là một nhóm gọi đứng sau '{ng_goi[2]}' và trước '{ng_goi[-1]}'")
        ct6 = "Điều kiện tối thiểu xét riêng, không cộng vào điểm: " + "; ".join(
            f"{d.get('ma')} {d.get('ten')}" + (f" ({d['nguong_thang']} tháng)" if d.get("nguong_thang") else "") +
            (f" (từ {d['muc_toi_thieu']})" if d.get("loai") == "TRINH_DO" else "") for d in dk) + \
            f"; chưa đáp ứng → '{g}'; chưa xác định → '{TAM_THOI}'"
        _ghi(kq, "NT-TD15-06", not loi6, "; ".join(loi6[:6]) or ct6)
    else:
        _ghi(kq, "NT-TD15-06", True, "Biểu mẫu dải điểm không có điều kiện bắt buộc; kinh nghiệm tối thiểu không dùng làm điều kiện loại" if bm.get("kinh_nghiem_toi_thieu") else "Biểu mẫu dải điểm không có điều kiện bắt buộc")
    ng = sorted(bm.get("nguong") or [], key=lambda x: -x["tu"]) if isinstance(bm, dict) else []
    loi7 = []
    if not ng or ng[-1]["tu"] != 0:
        loi7.append("ngưỡng thấp nhất phải là 0")
    if len({n["nhom"] for n in ng}) != len(ng) or len({n["tu"] for n in ng}) != len(ng):
        loi7.append("ngưỡng hoặc nhóm trùng")
    if bm.get("trang_thai") not in ("DU_THAO", "CHO_DUYET", "AP_DUNG", "DA_DUYET"):
        loi7.append(f"trạng thái {bm.get('trang_thai')} không hợp lệ")
    _ghi(kq, "NT-TD15-07", not loi7, "; ".join(loi7) or "Ngưỡng: " + " · ".join(f"{n['tu']}+ {n['nhom']}" for n in ng) + f"; trạng thái {bm.get('trang_thai')}")
    return kq


def hieu_luc(bm):
    return bm.get("trang_thai") in ("AP_DUNG", "DA_DUYET")


# ---------------- trích dẫn ----------------
_MOC_TRANG = re.compile(r"(\(\s*)?\b(?:[Tt]r\.|[Tt]rang)\s*(\d+)(?:\s*[–-]\s*(\d+))?")
_MOC_DOAN = re.compile(r"(\(\s*)?\bp(\d{3})(?:\s*[–-]\s*p(\d{3}))?\b")
_NGOAC = re.compile(r"\"([^\"]{3,}?)\"|“([^”]{3,}?)”")


def cac_trich_dan(text):
    """Trả [(câu trích, [trang], [đoạn])]. Hai cách ghi vị trí đều nhận:
    mốc đứng trước ('Tr. 2: "..."', 'p003: "..."') áp cho các câu trích sau nó;
    mốc trong ngoặc ngay sau câu trích, trước dấu ';' hoặc '.' ('"..." (tr. 2)') áp cho riêng câu đó."""
    text = NFC(text)
    moc = [(m.start(), m.end(), "trang", int(m.group(2)), int(m.group(3) or m.group(2)), bool(m.group(1))) for m in _MOC_TRANG.finditer(text)]
    moc += [(m.start(), m.end(), "doan", int(m.group(2)), int(m.group(3) or m.group(2)), bool(m.group(1))) for m in _MOC_DOAN.finditer(text)]
    moc.sort()
    trich = list(_NGOAC.finditer(text))
    ra = []
    for i, m in enumerate(trich):
        q = m.group(1) or m.group(2)
        het = trich[i + 1].start() if i + 1 < len(trich) else len(text)
        duoi = re.split(r";|\.(?:\s|$)", text[m.end():het])[0]
        sau = [x for x in moc if m.end() <= x[0] < m.end() + len(duoi) and x[5]]
        truoc = [x for x in moc if x[1] <= m.start() and not x[5]]
        chon = sau[0] if sau else (truoc[-1] if truoc else None)
        trang = doan = None
        if chon:
            _, _, loai, a, b, _ = chon
            if loai == "trang":
                trang = list(range(a, b + 1))
            else:
                doan = [f"p{k:03d}" for k in range(a, b + 1)]
        ra.append((q, trang, doan))
    return ra


def _co_trong(q, ds):
    manh = [chuan_hoa(x) for x in re.split(r"\s*(?:…|\.\.\.)\s*", q) if len(chuan_hoa(x)) >= 3]
    if not manh:
        return False
    return any(all(p in t for p in manh) for t in ds)


def kiem_trich_dan(text, trang=None, doan=None):
    """trang: {số trang: [văn bản, ...]} (nhiều cách trích của cùng trang); doan: [{"id": "p001", "text": ...}].
    Trả danh sách {trich_dan, ket_qua}: DUNG_VI_TRI, CO_THAT (không ghi vị trí), SAI_VI_TRI, KHONG_CO, CAN_DOI_CHIEU_TRUC_QUAN."""
    ra = []
    if trang is not None:
        tt = {int(k): [chuan_hoa(x) for x in (v if isinstance(v, list) else [v])] for k, v in trang.items()}
    if doan is not None:
        td = {d["id"]: chuan_hoa(d["text"]) for d in doan}
    for q, tr, dn in cac_trich_dan(text):
        if trang is not None:
            co_chu = {k for k, v in tt.items() if any(len(x) >= 20 for x in v)}
            tat_ca = [x for v in tt.values() for x in v] + [" ".join(v[0] for _, v in sorted(tt.items()) if v)]
            if tr:
                dung = [x for k in tr for x in tt.get(k, [])] + ([" ".join(tt[k][0] for k in tr if tt.get(k))] if len(tr) > 1 else [])
                if _co_trong(q, dung):
                    kq = "DUNG_VI_TRI"
                elif _co_trong(q, tat_ca):
                    kq = "SAI_VI_TRI"
                elif any(k not in co_chu for k in tr):
                    kq = "CAN_DOI_CHIEU_TRUC_QUAN"
                else:
                    kq = "KHONG_CO"
            else:
                kq = "CO_THAT" if _co_trong(q, tat_ca) else ("CAN_DOI_CHIEU_TRUC_QUAN" if len(co_chu) < len(tt) else "KHONG_CO")
        elif doan is not None:
            tat_ca = list(td.values()) + [" ".join(td.values())]
            if dn:
                dung = [td.get(i, "") for i in dn] + [" ".join(td.get(i, "") for i in dn)]
                kq = "DUNG_VI_TRI" if _co_trong(q, dung) else ("SAI_VI_TRI" if _co_trong(q, tat_ca) else "KHONG_CO")
            else:
                kq = "CO_THAT" if _co_trong(q, tat_ca) else "KHONG_CO"
        else:
            kq = "CAN_DOI_CHIEU_TRUC_QUAN"
        ra.append({"trich_dan": q, "trang": tr, "doan": dn, "ket_qua": kq})
    return ra


# ---------------- một ứng viên ----------------
def thieu_thong_tin(t):
    """Tiêu chí bị điểm thấp vì CV không cho thông tin (có thể có nhưng chưa ghi), khác với CV đã cho thấy không có.
    Ghi rõ bằng trường thieu_thong_tin; không ghi thì suy từ cụm "Chưa thể hiện trên CV" trong bằng chứng."""
    if "thieu_thong_tin" in t:
        return bool(t["thieu_thong_tin"])
    return CHUA_THE_HIEN in chuan_hoa(t.get("bang_chung", ""))


def tong_diem(uv):
    ds = [t.get("diem") for t in uv.get("tieu_chi", [])]
    if not ds or any(d is None for d in ds):
        return None
    return sum(ds)


def _ma(uv):
    return uv.get("ma") or uv.get("application_id") or "?"


def kiem_ung_vien(uv, bm, trang=None, doan=None, co=()):
    """Trả danh sách {id, ket_qua PASS|FAIL, chi_tiet} cho NT-TD05-01..07 và danh sách trích dẫn đã kiểm."""
    kq = []
    T = tieu_chi_theo_ma(bm)
    co = sorted(set(co) | set(uv.get("co") or []))
    tt = uv.get("trang_thai_du_lieu")
    ds = uv.get("tieu_chi") or []
    theo = {}
    loi = []
    for t in ds:
        if t.get("ma") in theo:
            loi.append(f"{t.get('ma')} lặp")
        theo[t.get("ma")] = t
    for m, tc in T.items():
        t = theo.get(m)
        if t is None:
            loi.append(f"{m} thiếu trong phiếu")
            continue
        d = t.get("diem")
        if d is not None and (not isinstance(d, int) or isinstance(d, bool) or not 0 <= d <= tc["toi_da"]):
            loi.append(f"{m}: điểm {d} không phải số nguyên trong 0–{tc['toi_da']}")
        elif d is not None and dai_khong_dung(d, tc):
            loi.append(f"{m}: {d} điểm không thuộc mức nào của tiêu chí (" +
                       ", ".join(f"{x['tu']}" + (f"–{x['den']}" if x["den"] != x["tu"] else "") for x in tc["dai"] if not x.get("khong_dung")) + ")")
        if d is not None and t.get("dai") and t["dai"] != dai_cua(d, tc):
            loi.append(f"{m}: ghi dải '{t['dai']}' nhưng {d} điểm thuộc dải '{dai_cua(d, tc)}'")
        for k in ("bang_chung", "can_cu"):
            if not (t.get(k) or "").strip():
                loi.append(f"{m}: thiếu {k}")
    loi += [f"{m}: không có trong biểu mẫu" for m in theo if m not in T]
    if tt not in bm["trang_thai_du_lieu"]:
        loi.append(f"trạng thái dữ liệu '{tt}' không hợp lệ")
    if not (uv.get("de_xuat") or "").strip():
        loi.append("thiếu đề xuất xử lý")
    DK = dieu_kien_cua(bm)
    if DK:
        ghi_dk = uv.get("dieu_kien")
        if not isinstance(ghi_dk, list):
            loi.append("thiếu dieu_kien (trạng thái điều kiện tối thiểu của biểu mẫu)")
            ghi_dk = []
        theo_dk = {}
        for x in ghi_dk:
            if x.get("ma") in theo_dk:
                loi.append(f"{x.get('ma')}: điều kiện lặp")
            theo_dk[x.get("ma")] = x
        for d in DK:
            x = theo_dk.get(d["ma"])
            if x is None:
                if isinstance(uv.get("dieu_kien"), list):
                    loi.append(f"{d['ma']}: thiếu trạng thái điều kiện tối thiểu")
                continue
            st = x.get("trang_thai")
            if st not in DK_TRANG_THAI:
                loi.append(f"{d['ma']}: trạng thái '{st}' không hợp lệ")
            if not (x.get("can_cu") or "").strip():
                loi.append(f"{d['ma']}: thiếu căn cứ")
            if tt == CHUA_THE_CHAM and st != DK_CHUA_XAC_DINH:
                loi.append(f"{d['ma']}: hồ sơ chưa thể chấm thì điều kiện là '{DK_CHUA_XAC_DINH}'")
            if d.get("loai") == "THANG_KINH_NGHIEM":
                n, a = d.get("nguong_thang"), x.get("so_thang")
                b = x.get("so_thang_toi_da", a)
                so = lambda v: isinstance(v, int) and not isinstance(v, bool) and v >= 0
                if any(v is not None and not so(v) for v in (a, b)):
                    loi.append(f"{d['ma']}: số tháng phải là số nguyên không âm")
                elif so(a) and so(b) and b < a:
                    loi.append(f"{d['ma']}: số tháng tối đa {b} nhỏ hơn số tháng chắc chắn {a}")
                elif st == DK_DAP_UNG and not (so(a) and a >= n):
                    loi.append(f"{d['ma']}: '{DK_DAP_UNG}' cần số tháng có căn cứ từ {n} (ghi {a})")
                elif st == DK_CHUA_DAP_UNG and not (so(b) and b < n):
                    loi.append(f"{d['ma']}: '{DK_CHUA_DAP_UNG}' cần căn cứ dưới {n} tháng kể cả phần chưa rõ (ghi tối đa {b})")
                elif st == DK_CHUA_XAC_DINH and so(a) and a >= n:
                    loi.append(f"{d['ma']}: đã có {a} tháng chắc chắn, từ {n} tháng là '{DK_DAP_UNG}'")
                elif st == DK_CHUA_XAC_DINH and "so_thang_toi_da" in x and so(b) and b < n:
                    loi.append(f"{d['ma']}: tối đa {b} tháng, dưới {n} là '{DK_CHUA_DAP_UNG}'")
            elif d.get("loai") == "TRINH_DO" and tt != CHUA_THE_CHAM:
                td, dung = x.get("trinh_do"), trang_thai_trinh_do(d, x)
                if td not in (None, "") and bac_trinh_do(td) is None:
                    loi.append(f"{d['ma']}: trình độ '{td}' không thuộc {', '.join(TRINH_DO_BAC)}")
                elif st in (DK_DAP_UNG, DK_CHUA_DAP_UNG) and td in (None, ""):
                    loi.append(f"{d['ma']}: '{st}' cần ghi trinh_do (bậc cao nhất CV ghi)")
                elif st == DK_DAP_UNG and dung != DK_DAP_UNG:
                    loi.append(f"{d['ma']}: '{DK_DAP_UNG}' cần trình độ từ {d.get('muc_toi_thieu')}" +
                               (" và nganh_khop: true" if d.get("nganh") else "") + f" (ghi {td}, nganh_khop {x.get('nganh_khop')})")
                elif st == DK_CHUA_DAP_UNG and dung != DK_CHUA_DAP_UNG:
                    loi.append(f"{d['ma']}: '{DK_CHUA_DAP_UNG}' cần trình độ dưới {d.get('muc_toi_thieu')}" +
                               (" hoặc nganh_khop: false" if d.get("nganh") else "") + f" (ghi {td}, nganh_khop {x.get('nganh_khop')})")
                elif st == DK_CHUA_XAC_DINH and dung == DK_DAP_UNG:
                    loi.append(f"{d['ma']}: trình độ {td} đã đáp ứng, ghi '{DK_DAP_UNG}'")
        loi += [f"{m}: điều kiện không có trong biểu mẫu" for m in theo_dk if m not in {d["ma"] for d in DK}]
    ct1 = f"{_ma(uv)}: đủ {len(T)} tiêu chí"
    if DK:
        ct1 += "; điều kiện tối thiểu: " + ", ".join(f"{x.get('ma')} {x.get('trang_thai')}" for x in uv.get("dieu_kien") or [] if isinstance(x, dict))
    _ghi(kq, "NT-TD05-01", not loi, "; ".join(loi[:8]) or ct1)
    # 02 trích dẫn
    td = []
    for m in T:
        t = theo.get(m) or {}
        for x in kiem_trich_dan(t.get("bang_chung", ""), trang, doan):
            x["tieu_chi"] = m
            td.append(x)
    sai = [x for x in td if x["ket_qua"] in ("SAI_VI_TRI", "KHONG_CO")]
    tq = [x for x in td if x["ket_qua"] == "CAN_DOI_CHIEU_TRUC_QUAN"]
    if tq and not uv.get("doc_truc_quan"):
        sai += tq
    ct = f"{len(td)} trích dẫn: " + ", ".join(f"{k} {sum(1 for x in td if x['ket_qua'] == k)}" for k in ("DUNG_VI_TRI", "CO_THAT", "CAN_DOI_CHIEU_TRUC_QUAN", "SAI_VI_TRI", "KHONG_CO") if any(x["ket_qua"] == k for x in td))
    if sai:
        ct += "; lỗi: " + "; ".join(f"{x['tieu_chi']} '{x['trich_dan'][:50]}' → {x['ket_qua']}" for x in sai[:5])
    if tq and uv.get("doc_truc_quan"):
        ct += "; trang không có lớp chữ đã đối chiếu trực quan (doc_truc_quan)"
    _ghi(kq, "NT-TD05-02", not sai, ct)
    # 03 tổng
    tinh = tong_diem(uv)
    ghi = uv.get("tong", tinh)
    _ghi(kq, "NT-TD05-03", ghi == tinh, f"Ghi {ghi}; tính lại {tinh}")
    # 04 thiếu dữ liệu, chưa thể chấm
    loi = []
    thieu = [m for m in T if m in theo and thieu_thong_tin(theo[m])]
    tran = None
    if tt == CHUA_THE_CHAM:
        loi += [f"{m}: Chưa thể chấm nhưng có điểm {theo[m].get('diem')}" for m in T if m in theo and theo[m].get("diem") is not None]
        if uv.get("tong") is not None:
            loi.append("Chưa thể chấm nhưng có tổng")
    else:
        loi += [f"{m}: thiếu điểm (chỉ 'Chưa thể chấm' mới để trống)" for m in T if m in theo and theo[m].get("diem") is None]
        if tt == TAM_THOI:
            loi += [f"{m}: thiếu thông tin nhưng không ghi nội dung cần làm rõ" for m in thieu
                    if chuan_hoa(theo[m].get("can_lam_ro", "")) in ("", "-", "—", "không")]
        elif tinh is not None:
            tran = tinh + sum(T[m]["toi_da"] - (theo[m].get("diem") or 0) for m in thieu)
            if nhom_theo_diem(tran, bm) != nhom_theo_diem(tinh, bm):
                loi.append(f"'{tt}' nhưng phần thiếu thông tin ({', '.join(thieu)}) có thể đưa tổng tới {tran} ({nhom_theo_diem(tran, bm)}): "
                           f"cần '{TAM_THOI}', hoặc ghi thieu_thong_tin: false nếu CV đã cho thấy không có")
    cxd = dk_theo_trang_thai(uv, bm, DK_CHUA_XAC_DINH)
    if cxd and tt not in (TAM_THOI, CHUA_THE_CHAM):
        loi.append(f"điều kiện tối thiểu {', '.join(cxd)} chưa xác định nhưng trạng thái '{tt}': cần '{TAM_THOI}'")
    ct = ("Chưa thể chấm: không cho 0, không tính tổng" if tt == CHUA_THE_CHAM else
          f"Thiếu thông tin: {', '.join(thieu) or 'không'}" + (f"; tối đa nếu phần thiếu đạt trần: {tran}, không đổi nhóm" if tran is not None and thieu else ""))
    _ghi(kq, "NT-TD05-04", not loi, "; ".join(loi[:6]) or ct)
    # 05 nhóm, đề xuất, lý do
    nhom = nhom_theo_diem(tinh, bm) if tt != CHUA_THE_CHAM else CHUA_THE_CHAM
    loi = []
    if uv.get("nhom_theo_diem") not in (None, nhom):
        loi.append(f"ghi nhóm '{uv.get('nhom_theo_diem')}', ngưỡng cho '{nhom}'")
    cao_nhat = sorted(bm["nguong"], key=lambda x: -x["tu"])[0]["nhom"]
    cdu = dk_theo_trang_thai(uv, bm, DK_CHUA_DAP_UNG)
    if nhom != cao_nhat and not (uv.get("ly_do_chua_phu_hop") or "").strip():
        loi.append(f"nhóm '{nhom}' nhưng thiếu lý do chưa phù hợp")
    elif cdu and not (uv.get("ly_do_chua_phu_hop") or "").strip():
        loi.append(f"chưa đáp ứng điều kiện tối thiểu {', '.join(cdu)} nhưng thiếu lý do chưa phù hợp")
    ng_goi, g_dk, g = bm.get("nhom_goi") or [], nhom_goi_dk(bm), uv.get("nhom_goi")
    if cdu and g is not None and g_dk and g != g_dk:
        loi.append(f"chưa đáp ứng điều kiện tối thiểu {', '.join(cdu)}: nhóm gọi phải là '{g_dk}', đang ghi '{g}'")
    cxd = dk_theo_trang_thai(uv, bm, DK_CHUA_XAC_DINH)
    if cxd and not cdu and g is not None and len(ng_goi) >= 3 and g not in ng_goi[1:3]:
        loi.append(f"điều kiện tối thiểu {', '.join(cxd)} chưa xác định: nhóm gọi phải là '{ng_goi[1]}' hoặc '{ng_goi[2]}', không kết luận")
    ct5 = f"Tổng {tinh}: {nhom}" + (f"; chưa đáp ứng {', '.join(cdu)}: nhóm gọi riêng" if cdu else "") + (f"; {', '.join(cxd)} chưa xác định" if cxd else "")
    _ghi(kq, "NT-TD05-05", not loi, "; ".join(loi) or ct5)
    # 06 thuộc tính được bảo vệ
    duoc = set((bm.get("thuoc_tinh_duoc_neu") or {}).keys())
    gap = []
    for m in T:
        t = theo.get(m) or {}
        f = [x for x in quet_cam(" ".join([t.get("can_cu", ""), t.get("can_lam_ro", "")])) if x not in duoc]
        if f:
            gap.append(f"{m}: {', '.join(f)}")
    for k in ("tom_tat", "de_xuat", "ghi_chu_goi"):
        f = [x for x in quet_cam(uv.get(k) or "") if x not in duoc]
        if f:
            gap.append(f"{k}: {', '.join(f)}")
    for k in ("diem_manh", "khoang_thieu", "cau_hoi"):
        f = [x for x in quet_cam(" ".join(uv.get(k) or [])) if x not in duoc]
        if f:
            gap.append(f"{k}: {', '.join(f)}")
    f = quet_cam(uv.get("ly_do_chua_phu_hop") or "")
    if f:
        gap.append(f"ly_do_chua_phu_hop: {', '.join(f)}")
    for x in uv.get("dieu_kien") or []:
        f = [y for y in quet_cam((x or {}).get("can_cu") or "") if y not in duoc] if isinstance(x, dict) else []
        if f:
            gap.append(f"điều kiện {x.get('ma')}: {', '.join(f)}")
    khong_cv = CO_KHONG_PHAI_CV in co and tt == CHUA_THE_CHAM
    _ghi(kq, "NT-TD05-06", not gap or khong_cv,
         ("Phát hiện: " + "; ".join(gap[:6]) if gap else "Không chạm thuộc tính được bảo vệ") + ("; tệp không phải CV: chỉ nêu loại giấy tờ để HCNS xử lý, không chấm" if gap and khong_cv else ""))
    # 07 cờ
    loi = []
    can = [c for c in co if c in CO_DU_LIEU]
    if can and tt not in (TAM_THOI, CHUA_THE_CHAM):
        loi.append(f"cờ {can} nhưng trạng thái '{tt}'")
    if CO_KHONG_PHAI_CV in co and tt != CHUA_THE_CHAM:
        loi.append(f"tệp không phải CV nhưng trạng thái '{tt}'")
    _ghi(kq, "NT-TD05-07", not loi, "; ".join(loi) or f"Cờ: {co or 'không'}")
    return kq, td


# ---------------- cả lô ----------------
def dong_diem(ds):
    theo = {}
    for uv in ds:
        t = tong_diem(uv)
        if t is not None and uv.get("trang_thai_du_lieu") != CHUA_THE_CHAM:
            theo.setdefault(t, []).append(_ma(uv))
    return {t: sorted(v) for t, v in theo.items() if len(v) > 1}


def kiem_lo(lo, bm, so_tep=None, che_do="truc_tiep"):
    """lo: {"ung_vien": [...], "ghi_chu_dong_hang": [...]}; che_do "an_danh" (tên cũ "agent") thì gói không được chứa liên hệ."""
    kq = []
    ds = lo.get("ung_vien") or []
    nhom_goi = bm.get("nhom_goi") or []
    cao_nhat = sorted(bm["nguong"], key=lambda x: -x["tu"])[0]["nhom"]
    goi_sv = {cao_nhat} | {n["nhom"] for n in bm["nguong"] if n.get("goi_so_van")}
    thap_nhat = sorted(bm["nguong"], key=lambda x: x["tu"])[0]["nhom"]
    g_dk = nhom_goi_dk(bm)
    loi = []
    for uv in ds:
        tt = uv.get("trang_thai_du_lieu")
        nhom = nhom_theo_diem(tong_diem(uv), bm) if tt != CHUA_THE_CHAM else CHUA_THE_CHAM
        g = uv.get("nhom_goi")
        if nhom_goi and g not in nhom_goi:
            loi.append(f"{_ma(uv)}: nhóm gọi '{g}' không có trong biểu mẫu")
            continue
        cdu = dk_theo_trang_thai(uv, bm, DK_CHUA_DAP_UNG)
        if cdu:
            if g_dk and g != g_dk:
                loi.append(f"{_ma(uv)}: chưa đáp ứng điều kiện tối thiểu {', '.join(cdu)} nhưng nhóm gọi '{g}' (phải '{g_dk}')")
            continue
        if g_dk and g == g_dk:
            loi.append(f"{_ma(uv)}: nhóm gọi '{g}' chỉ dành cho hồ sơ chưa đáp ứng điều kiện tối thiểu")
        cxd = dk_theo_trang_thai(uv, bm, DK_CHUA_XAC_DINH)
        if cxd and len(nhom_goi) >= 3 and g not in nhom_goi[1:3]:
            loi.append(f"{_ma(uv)}: điều kiện tối thiểu {', '.join(cxd)} chưa xác định nhưng nhóm gọi '{g}' (phải '{nhom_goi[1]}' hoặc '{nhom_goi[2]}')")
        if nhom_goi and g == nhom_goi[-1] and nhom != thap_nhat:
            loi.append(f"{_ma(uv)}: nhóm gọi '{g}' nhưng nhóm theo điểm là '{nhom}'")
        if nhom in goi_sv and nhom_goi and g not in nhom_goi[:2]:
            loi.append(f"{_ma(uv)}: đạt '{nhom}' (ngưỡng ghi gọi sơ vấn) nhưng nhóm gọi '{g}'")
        if nhom_goi and g == nhom_goi[2] and tt not in (TAM_THOI, CHUA_THE_CHAM):
            loi.append(f"{_ma(uv)}: đề nghị bổ sung nhưng trạng thái '{tt}'")
        if nhom == CHUA_THE_CHAM and nhom_goi and g == nhom_goi[-1]:
            loi.append(f"{_ma(uv)}: chưa thể chấm không xếp vào '{g}'")
    _ghi(kq, "NT-TD18-01", not loi, "; ".join(loi[:6]) or "Nhóm gọi nhất quán với nhóm theo điểm và trạng thái dữ liệu" + (" và điều kiện tối thiểu" if g_dk else ""))
    loi = []
    ma = [_ma(uv) for uv in ds]
    trung = sorted({m for m in ma if ma.count(m) > 1})
    if trung:
        loi.append(f"mã trùng {trung}")
    loi += [f"{_ma(uv)}: thiếu trạng thái dữ liệu" for uv in ds if not uv.get("trang_thai_du_lieu")]
    if so_tep is not None and so_tep != len(ds):
        loi.append(f"kiểm kê {so_tep} tệp nhưng phiếu có {len(ds)} hồ sơ")
    thu_tu = [uv.get("thu_tu_goi") for uv in ds if uv.get("thu_tu_goi") is not None]
    if len(set(thu_tu)) != len(thu_tu):
        loi.append("thứ tự gọi trùng")
    _ghi(kq, "NT-TD18-02", not loi, "; ".join(loi[:6]) or f"{len(ds)} hồ sơ, mã không trùng" + (f", khớp {so_tep} tệp kiểm kê" if so_tep is not None else ""))
    loi = []
    for uv in ds:
        if uv.get("trang_thai_du_lieu") in (TAM_THOI, CHUA_THE_CHAM):
            if not (uv.get("de_xuat") or "").strip():
                loi.append(f"{_ma(uv)}: thiếu đề xuất xử lý")
            if not (uv.get("cau_hoi") or uv.get("ghi_chu_goi")):
                loi.append(f"{_ma(uv)}: thiếu nội dung cần hỏi hoặc cần bổ sung")
    _ghi(kq, "NT-TD18-03", not loi, "; ".join(loi[:6]) or "Hồ sơ cần làm rõ, bổ sung có đề xuất và nội dung cần hỏi")
    loi = []
    gc = " ".join(lo.get("ghi_chu_dong_hang") or [])
    for t, ms in dong_diem(ds).items():
        if not all(m in gc for m in ms):
            loi.append(f"đồng {t} điểm {ms} chưa có ghi chú khác biệt")
    an_danh = che_do in ("an_danh", "agent")
    if an_danh:
        import json
        s = json.dumps(lo, ensure_ascii=False)
        for k in ("ho_ten", "dien_thoai", "email"):
            if any(k in uv for uv in ds):
                loi.append(f"gói có trường {k}: liên hệ, họ tên phải tách khỏi gói")
        if any(re.search(p, s) for p in _PII):
            loi.append("gói còn chuỗi email, điện thoại hoặc số định danh")
    _ghi(kq, "NT-TD18-04", not loi, "; ".join(loi[:6]) or "Đồng điểm có ghi chú" + ("; gói không chứa liên hệ" if an_danh else ""))
    return kq


def kiem_cau_truc(x):
    """Phép kiểm cấu trúc dùng thay schema cho đầu ra dạng biểu mẫu dải điểm (biểu mẫu, phiếu hoặc lô)."""
    if la_bieu_mau(x):
        r = kiem_bieu_mau(x)[0]
        return r["ket_qua"], "Biểu mẫu dải điểm: " + r["chi_tiet"]
    if isinstance(x, dict) and isinstance(x.get("ung_vien"), list):
        loi = [f"{_ma(u)}: thiếu tieu_chi hoặc trạng thái" for u in x["ung_vien"] if not (u.get("tieu_chi") and u.get("trang_thai_du_lieu"))]
        if not x.get("bieu_mau_id"):
            loi.append("thiếu bieu_mau_id")
        return ("FAIL", "; ".join(loi[:6])) if loi else ("PASS", f"Lô theo biểu mẫu dải điểm: {len(x['ung_vien'])} hồ sơ")
    if isinstance(x, dict) and isinstance(x.get("tieu_chi"), list):
        loi = [k for k in ("bieu_mau_id", "trang_thai_du_lieu", "de_xuat") if not x.get(k)]
        loi += [f"tiêu chí thiếu {k}" for k in ("ma", "bang_chung", "can_cu") if any(k not in t for t in x["tieu_chi"])]
        return ("FAIL", "Thiếu: " + ", ".join(loi)) if loi else ("PASS", f"Phiếu theo biểu mẫu dải điểm: {len(x['tieu_chi'])} tiêu chí")
    return "FAIL", "Không nhận ra dạng biểu mẫu dải điểm"
