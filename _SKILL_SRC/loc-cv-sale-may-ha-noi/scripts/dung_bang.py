# -*- coding: utf-8 -*-
"""Dựng bảng Excel kết quả lọc CV (Times New Roman) từ biểu mẫu và tệp kết quả đã qua kiem_phieu.py.

    python3 dung_bang.py --ket-qua ket_qua.json --ra "Kết quả lọc CV ....xlsx" [--kiem-ke kiem_ke.json]
                         --bieu-mau bieu_mau.json

bieu_mau.json do dl11_sang_bieu_mau.py dựng từ DL11 của vị trí (skill không nhúng tiêu chí).
Trang: Danh sách gọi (HCNS dùng gọi điện, có cột HCNS ghi kết quả, quyết định) · Tổng hợp (A) · Tổng kết lô (C) ·
Cách chấm · Đổi tên tệp (khi có đổi tên) · một phiếu cho mỗi ứng viên (B). Điểm nằm ở ô nền vàng của từng phiếu;
tổng, nhóm ở phiếu, Tổng hợp, Danh sách gọi và các số đếm ở Tổng kết lô là công thức, HCNS sửa điểm thì tự cập nhật.
Biểu mẫu có điều kiện tối thiểu (ví dụ trình độ, số tháng kinh nghiệm) thì phiếu, Tổng hợp, Danh sách gọi, Tổng kết lô có
thêm cột, dòng điều kiện. Tổng hợp xếp theo nhóm xử lý rồi tổng điểm giảm dần; tách riêng hồ sơ chờ bổ sung và hồ sơ
chưa thể chấm. Liên kết "Mở CV" là tên tệp tương đối: đặt bảng cùng thư mục với các CV. Sau khi dựng, chạy recalc.py
của skill xlsx."""
import argparse
import datetime
import json
import math
import os
import sys
import unicodedata

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bieu_mau as BM  # noqa: E402

GOC = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
N = lambda s: unicodedata.normalize("NFC", s) if isinstance(s, str) else s
FONT = "Times New Roman"
NAVY = "272E69"
F = lambda **k: Font(name=FONT, size=k.pop("size", 11), **k)
f_norm, f_bold = F(), F(bold=True)
f_title, f_sub = F(size=14, bold=True, color=NAVY), F(italic=True, color="404040")
f_link = F(color="0563C1", underline="single")
fill_head = PatternFill("solid", fgColor="D9E1F2")
fill_input = PatternFill("solid", fgColor="FFF2CC")
fill_label = PatternFill("solid", fgColor="F2F2F2")
fill_note = PatternFill("solid", fgColor="FCE4D6")
thin = Side(style="thin", color="A6A6A6")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(horizontal="center", vertical="top", wrap_text=True)


def put(ws, ref, val, font=None, fill=None, align=WRAP, border=True, link=None):
    cell = ws[ref]
    cell.value = N(val)
    cell.font = font or f_norm
    if fill:
        cell.fill = fill
    cell.alignment = align
    if border:
        cell.border = BORDER
    if link:
        cell.hyperlink = N(link)
        cell.font = f_link
    return cell


def merge_put(ws, rng, val, **kw):
    put(ws, rng.split(":")[0], val, **kw)
    ws.merge_cells(rng)
    if kw.get("border", True):
        for row in ws[rng]:
            for cl in row:
                cl.border = BORDER


def lines(text, width):
    if text is None:
        return 1
    cpl = max(1, int(width * 1.05))
    return sum(max(1, math.ceil(len(p) / cpl)) for p in str(text).split("\n"))


def fit(ws, row, pairs, minh=16):
    ws.row_dimensions[row].height = max(minh, 15 * max(lines(t, w) for t, w in pairs) + 4)


def widths(ws, ds):
    for i, w in enumerate(ds, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


def setup_print(ws):
    ws.page_setup.orientation = "landscape"
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def bullets(items):
    return "\n".join("- " + x for x in items) if items else "—"


def numbered(items):
    return "\n".join("%d. %s" % (i, x) for i, x in enumerate(items, 1)) if items else "—"


def ngay_vn(s):
    try:
        return datetime.date.fromisoformat(s).strftime("%d/%m/%Y")
    except (TypeError, ValueError):
        return s or ""


def cong_thuc_nhom(bm, rng, tong, n):
    ng = sorted(bm["nguong"], key=lambda x: -x["tu"])
    f = '"%s"' % ng[-1]["nhom"]
    for x in reversed(ng[:-1]):
        f = 'IF(%s>=%d,"%s",%s)' % (tong, x["tu"], x["nhom"], f)
    return '=IF(COUNT(%s)<%d,"Chưa đủ điểm",%s)' % (rng, n, f)


def dai_text(tc):
    t = " | ".join("%s: %s" % (d["nhan"], "%d–%d" % (d["tu"], d["den"]) if d["tu"] != d["den"] else "%d" % d["tu"])
                   for d in sorted(tc["dai"], key=lambda d: -d["tu"]) if not d.get("khong_dung"))
    return t + (". " + tc["ghi_chu_dai"] if tc.get("ghi_chu_dai") else "")


def dk_cua(cd, d):
    return next((x for x in cd.get("dieu_kien") or [] if isinstance(x, dict) and x.get("ma") == d["ma"]), {})


def dk_thang(x):
    a, b = x.get("so_thang"), x.get("so_thang_toi_da", x.get("so_thang"))
    if a is None and b is None:
        return ""
    return "%s tháng" % a if a == b else "%s–%s tháng" % (a if a is not None else "?", b if b is not None else "?")


def dk_mo_ta(cd, d):
    x = dk_cua(cd, d)
    st = x.get("trang_thai") or "—"
    th = (x.get("trinh_do") or "") if d.get("loai") == "TRINH_DO" else dk_thang(x)
    return "%s%s" % (st, " (%s)" % th if th else "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ket-qua", required=True)
    ap.add_argument("--ra", required=True)
    ap.add_argument("--kiem-ke")
    ap.add_argument("--bieu-mau", required=True, help="bieu_mau.json do dl11_sang_bieu_mau.py dựng từ DL11")
    a = ap.parse_args()
    bm = json.load(open(a.bieu_mau, encoding="utf-8"))
    lo = json.load(open(a.ket_qua, encoding="utf-8"))
    kk = json.load(open(a.kiem_ke, encoding="utf-8")) if a.kiem_ke else None
    TC = bm["tieu_chi"]
    DK = BM.dieu_kien_cua(bm)
    n = len(TC)
    POS = bm["vi_tri"]["ten_day_du"]
    CRIT_DOC = bm["nguon"].get("mo_ta") or 'Biểu mẫu "%s", phần %s' % (bm["nguon"]["ten"], bm["nguon"]["phan"])
    NOTE = bm.get("ghi_chu_ai") or bm.get("ghi_chu_agent") or ""
    LEGAL = bm["rui_ro_phap_ly"] + (" " + lo["rui_ro_them"] if lo.get("rui_ro_them") else "")
    D = ngay_vn(lo.get("ngay_danh_gia"))
    NG = bm.get("nhom_goi") or []
    thu_nhom = {g: i for i, g in enumerate(NG)}
    ds = lo["ung_vien"]
    na = lambda c: c.get("trang_thai_du_lieu") == BM.CHUA_THE_CHAM
    xep = lambda c: (thu_nhom.get(c.get("nhom_goi"), 99), -(BM.tong_diem(c) or 0), c["ma"])
    bo_sung = NG[2] if len(NG) > 2 else None
    scored = [c for c in ds if not na(c)]
    khoi1 = sorted([c for c in scored if c.get("nhom_goi") != bo_sung], key=xep)
    khoi2 = sorted([c for c in scored if c.get("nhom_goi") == bo_sung], key=xep)
    unscored = sorted([c for c in ds if na(c)], key=lambda c: c["ma"])
    cao_nhat = sorted(bm["nguong"], key=lambda x: -x["tu"])[0]
    ten_cu_phap = bm["ten_tep_cv"].format(ho_ten="Họ tên")
    doi_ten = [c for c in ds if N(c.get("tep")) != N(c.get("tep_goc") or c.get("tep"))]
    wb = Workbook()

    # ---------- phiếu từng ứng viên ----------
    CW = [22, 8, 7, 62, 46, 34]
    MW = sum(CW[1:])
    so_dong_tt = 7 + len(DK)            # số dòng thông tin đầu phiếu (từ dòng 3)
    RH = 3 + so_dong_tt + 1             # dòng tiêu đề bảng tiêu chí
    R0 = RH + 1                         # dòng tiêu chí đầu tiên
    RT, RG = R0 + n, R0 + n + 1         # dòng tổng, dòng nhóm
    for cd in ds:
        ws = wb.create_sheet(cd["ma"])
        widths(ws, CW)
        merge_put(ws, "A1:F1", "PHIẾU ĐÁNH GIÁ CV — BƯỚC 1: LỰA CHỌN CV", font=f_title, border=False)
        ws.row_dimensions[1].height = 22
        merge_put(ws, "A2:F2", "Vị trí: %s · Tiêu chí: %s" % (POS, CRIT_DOC), font=f_sub, border=False)
        fit(ws, 2, [(ws["A2"].value, sum(CW))])
        x = na(cd)
        goc = cd.get("tep_goc") or cd["tep"]
        if N(goc) != N(cd["tep"]):
            ghi_goc = "%s (đã đổi tên ngày %s theo cú pháp %s)" % (goc, ngay_vn(lo.get("ngay_doi_ten") or lo.get("ngay_danh_gia")), ten_cu_phap)
        elif x and BM.CO_KHONG_PHAI_CV in (cd.get("co") or []):
            ghi_goc = goc + " (giữ nguyên tên vì tệp không phải CV)"
        else:
            ghi_goc = goc
        noi_o = cd.get("noi_o") or "—"
        rows = [("Ứng viên", "%s — %s" % (cd["ma"], cd.get("ho_ten", "")), None, None),
                ("Tệp CV (bấm để mở)", cd["tep"], cd["tep"], None),
                ("Tên tệp gốc", ghi_goc, None, None),
                ("Ngày đánh giá, phạm vi đã đọc", "%s. %s" % (D, cd.get("pham_vi_doc", "")), None, None),
                ("Nơi ở theo CV", noi_o + ("" if noi_o == "—" else " Chỉ dùng để xác nhận khả năng làm việc tại Hà Nội."), None, None),
                ("Kinh nghiệm liên quan", cd.get("kinh_nghiem", ""), None, None)]
        for d in DK:
            xk = dk_cua(cd, d)
            rows.append(("%s. %s" % (d["ma"], d["ten"]), "%s. %s" % (dk_mo_ta(cd, d), xk.get("can_cu") or ""), None,
                         fill_note if xk.get("trang_thai") == BM.DK_CHUA_DAP_UNG else None))
        rows.append(("Tóm tắt mức phù hợp", cd.get("tom_tat", ""), None, None))
        for k, (lab, val, link, nen) in enumerate(rows):
            r = 3 + k
            put(ws, "A%d" % r, lab, font=f_bold, fill=fill_label)
            merge_put(ws, "B%d:F%d" % (r, r), val, link=link, font=f_bold if k == 0 else None, fill=nen)
            fit(ws, r, [(lab, CW[0]), (val, MW)])
        for i, h in enumerate(["Tiêu chí", "Điểm", "Tối đa", "Bằng chứng và vị trí trong CV", "Căn cứ chấm", "Nội dung cần làm rõ"]):
            put(ws, "%s%d" % (get_column_letter(i + 1), RH), h, font=f_bold, fill=fill_head, align=CENTER)
        theo = {t["ma"]: t for t in cd["tieu_chi"]}
        for i, tc in enumerate(TC):
            r = R0 + i
            t = theo.get(tc["ma"], {})
            lab = "%s. %s" % (tc["ma"], tc["ten"])
            put(ws, "A%d" % r, lab, font=f_bold)
            put(ws, "B%d" % r, t.get("diem"), align=CENTER, fill=fill_input)
            put(ws, "C%d" % r, tc["toi_da"], align=CENTER)
            put(ws, "D%d" % r, t.get("bang_chung", ""))
            put(ws, "E%d" % r, t.get("can_cu", ""))
            put(ws, "F%d" % r, t.get("can_lam_ro") or "—")
            fit(ws, r, [(lab, CW[0]), (t.get("bang_chung", ""), CW[3]), (t.get("can_cu", ""), CW[4]), (t.get("can_lam_ro", ""), CW[5])])
            if not x:
                v = DataValidation(type="whole", operator="between", formula1="0", formula2=str(tc["toi_da"]), allow_blank=True, showErrorMessage=True,
                                   errorTitle="Điểm ngoài thang", error="Điểm phải là số nguyên từ 0 đến %d." % tc["toi_da"])
                ws.add_data_validation(v)
                v.add("B%d" % r)
        put(ws, "A%d" % RT, "Tổng điểm", font=f_bold, fill=fill_label)
        put(ws, "B%d" % RT, BM.CHUA_THE_CHAM if x else "=SUM(B%d:B%d)" % (R0, R0 + n - 1), font=f_bold, align=CENTER)
        put(ws, "C%d" % RT, sum(tc["toi_da"] for tc in TC), align=CENTER)
        ghi_tong = "Tổng = cộng %d tiêu chí. HCNS sửa điểm ở các ô nền vàng (cột Điểm); tổng, nhóm ở phiếu này và ở trang Tổng hợp, Danh sách gọi tự cập nhật." % n
        if DK:
            ghi_tong += " Điều kiện tối thiểu xét riêng, không cộng vào điểm."
        merge_put(ws, "D%d:F%d" % (RT, RT), ghi_tong, font=f_sub)
        fit(ws, RT, [("x", 10), (ghi_tong, CW[3] + CW[4] + CW[5])])
        put(ws, "A%d" % RG, "Nhóm theo điểm", font=f_bold, fill=fill_label)
        merge_put(ws, "B%d:F%d" % (RG, RG), BM.CHUA_THE_CHAM if x else cong_thuc_nhom(bm, "B%d:B%d" % (R0, R0 + n - 1), "B%d" % RT, n), font=f_bold)
        tail = [("Trạng thái dữ liệu", cd.get("trang_thai_du_lieu")), ("Nhóm xử lý", cd.get("nhom_goi")), ("Đề xuất xử lý", cd.get("de_xuat")),
                ("Điểm phù hợp nổi bật", bullets(cd.get("diem_manh"))), ("Hạn chế, điểm chưa rõ có căn cứ", bullets(cd.get("khoang_thieu"))),
                ("Lý do chưa phù hợp", cd.get("ly_do_chua_phu_hop") or "—"), ("Câu hỏi sơ vấn", numbered(cd.get("cau_hoi")))]
        if cd.get("dieu_kien_xem_lai"):
            tail.append(("Điều kiện để HCNS xem xét lại", cd["dieu_kien_xem_lai"]))
        tail.append(("Xác nhận", NOTE + " Người đánh giá tự rà và ký; AI không ký thay."))
        for k, (lab, val) in enumerate(tail):
            r = RG + 1 + k
            put(ws, "A%d" % r, lab, font=f_bold, fill=fill_label)
            merge_put(ws, "B%d:F%d" % (r, r), val, fill=fill_note if lab == "Lý do chưa phù hợp" else None)
            fit(ws, r, [(lab, CW[0]), (val, MW)])
        r = RG + 1 + len(tail)
        put(ws, "A%d" % r, "Người đánh giá (HCNS)", font=f_bold, fill=fill_label)
        merge_put(ws, "B%d:D%d" % (r, r), None, fill=fill_input)
        put(ws, "E%d" % r, "Kết luận của HCNS", font=f_bold, fill=fill_label)
        put(ws, "F%d" % r, None, fill=fill_input)
        put(ws, "A%d" % (r + 1), "Ngày HCNS xác nhận", font=f_bold, fill=fill_label)
        merge_put(ws, "B%d:D%d" % (r + 1, r + 1), None, fill=fill_input)
        ws.freeze_panes = "A%d" % R0
        setup_print(ws)

    # ---------- Tổng hợp ----------
    ws = wb.create_sheet("Tổng hợp", 0)
    dk_cot = [(d.get("ten_ngan") or "Điều kiện %s" % d["ma"]) for d in DK]
    heads = ["Hạng theo điểm", "Mã", "Họ tên", "File nguồn (bấm để mở)", "Kinh nghiệm liên quan"] + dk_cot + \
            ["%s (%d)" % (tc["ma"], tc["toi_da"]) for tc in TC] + ["Tổng/100", "Nhóm theo điểm", "Trạng thái dữ liệu", "Nhóm xử lý", "Đề xuất xử lý", "Lý do chưa phù hợp"]
    TW = [8, 8, 20, 44, 40] + [16] * len(DK) + [7] * n + [9, 17, 17, 22, 40, 48]
    c_dk = [get_column_letter(6 + j) for j in range(len(DK))]
    cot_tc = [get_column_letter(6 + len(DK) + j) for j in range(n)]
    cT, cN, cS, cG, cD, cL = [get_column_letter(6 + len(DK) + n + k) for k in range(6)]
    last_col = cL
    widths(ws, TW)
    merge_put(ws, "A1:%s1" % last_col, "BẢNG TỔNG HỢP — BƯỚC 1: LỰA CHỌN CV · %s" % POS, font=f_title, border=False)
    ws.row_dimensions[1].height = 22
    s2 = ("Ngày đánh giá %s. Xếp theo nhóm xử lý, rồi theo tổng điểm giảm dần; hạng theo điểm tính trên mọi hồ sơ đã chấm, đồng điểm cùng hạng. "
          "Điểm lấy từ từng phiếu: sửa điểm ở phiếu thì cột điểm, tổng, nhóm, hạng ở đây tự cập nhật (thứ tự dòng không tự sắp lại). %s") % (D, NOTE)
    if DK:
        s2 += " Điều kiện tối thiểu xét riêng, không cộng vào điểm."
    merge_put(ws, "A2:%s2" % last_col, s2, font=f_sub, border=False)
    fit(ws, 2, [(s2, sum(TW))])
    khoi = [("A. Hồ sơ đã chấm (%d)" % len(khoi1), khoi1, True), ("B. Hồ sơ chờ bổ sung trước khi quyết định (%d)" % len(khoi2), khoi2, True),
            ("C. Hồ sơ chưa thể chấm (%d) — không tính tổng trên 100, không xếp hạng" % len(unscored), unscored, False)]
    r = 4
    vung = []                       # (dòng đầu, dòng cuối, có điểm) của từng khối có hồ sơ
    dong_cua = {}
    for tieu_de, ds_k, co_diem in khoi:
        merge_put(ws, "A%d:%s%d" % (r, last_col, r), tieu_de, font=f_bold, border=False)
        r += 1
        for i, h in enumerate(heads):
            put(ws, "%s%d" % (get_column_letter(i + 1), r), h, font=f_bold, fill=fill_head, align=CENTER)
        ws.row_dimensions[r].height = 32
        r += 1
        if not ds_k:
            merge_put(ws, "A%d:%s%d" % (r, last_col, r), "Không có hồ sơ.", font=f_sub)
            r += 2
            continue
        dau = r
        for cd in ds_k:
            dong_cua[cd["ma"]] = r
            r += 1
        vung.append((dau, r - 1, co_diem, ds_k))
        r += 1
    tong_rng = ["$%s$%d:$%s$%d" % (cT, a1, cT, b1) for a1, b1, cd_, _ in vung if cd_]
    for dau, cuoi, co_diem, ds_k in vung:
        for cd in ds_k:
            rr = dong_cua[cd["ma"]]
            sh = "'%s'" % cd["ma"]
            if co_diem:
                put(ws, "A%d" % rr, "=1+" + "+".join('COUNTIF(%s,">"&%s%d)' % (g, cT, rr) for g in tong_rng), align=CENTER)
            else:
                put(ws, "A%d" % rr, "—", align=CENTER)
            put(ws, "B%d" % rr, cd["ma"], align=CENTER)
            put(ws, "C%d" % rr, cd.get("ho_ten", ""))
            put(ws, "D%d" % rr, cd["tep"], link=cd["tep"])
            put(ws, "E%d" % rr, cd.get("kinh_nghiem_ngan", ""))
            for j, d in enumerate(DK):
                xk = dk_cua(cd, d)
                put(ws, "%s%d" % (c_dk[j], rr), xk.get("trang_thai") or "—", align=CENTER,
                    fill=fill_note if xk.get("trang_thai") == BM.DK_CHUA_DAP_UNG else None)
            if co_diem:
                for j in range(n):
                    put(ws, "%s%d" % (cot_tc[j], rr), "=%s!B%d" % (sh, R0 + j), align=CENTER)
                put(ws, "%s%d" % (cT, rr), "=SUM(%s%d:%s%d)" % (cot_tc[0], rr, cot_tc[-1], rr), font=f_bold, align=CENTER)
                put(ws, "%s%d" % (cN, rr), cong_thuc_nhom(bm, "%s%d:%s%d" % (cot_tc[0], rr, cot_tc[-1], rr), "%s%d" % (cT, rr), n), font=f_bold)
            else:
                merge_put(ws, "%s%d:%s%d" % (cot_tc[0], rr, cT, rr), BM.CHUA_THE_CHAM, align=CENTER)
                put(ws, "%s%d" % (cN, rr), BM.CHUA_THE_CHAM, font=f_bold)
            put(ws, "%s%d" % (cS, rr), cd.get("trang_thai_du_lieu"))
            put(ws, "%s%d" % (cG, rr), cd.get("nhom_goi"))
            put(ws, "%s%d" % (cD, rr), cd.get("de_xuat"))
            put(ws, "%s%d" % (cL, rr), cd.get("ly_do_chua_phu_hop") or "—")
            fit(ws, rr, [(cd["tep"], TW[3]), (cd.get("kinh_nghiem_ngan", ""), TW[4]), (cd.get("de_xuat", ""), TW[-2]), (cd.get("ly_do_chua_phu_hop", ""), TW[-1]),
                         (cd.get("trang_thai_du_lieu", ""), TW[-4]), (cd.get("nhom_goi", ""), TW[-3])])
    nr = r
    dong = BM.dong_diem(ds)
    notes = list(lo.get("ghi_chu_dong_hang") or [])
    for t, ms in sorted(dong.items(), key=lambda x: -x[0]):
        if not any(all(m in g for m in ms) for g in notes):
            notes.append("Đồng điểm: %s cùng %d điểm; giữ cùng hạng, không đặt thứ tự phụ. HCNS xem khác biệt ở từng phiếu." % (", ".join(ms), t))
    notes.append(" · ".join("%s: %s" % (tc["ma"], tc["ten"]) for tc in TC) + ".")
    for d in DK:
        notes.append("%s. %s: %s" % (d["ma"], d["ten"], d["khi_chua_dap_ung"]))
    notes.append(LEGAL)
    for k, t in enumerate(notes):
        merge_put(ws, "A%d:%s%d" % (nr + k, last_col, nr + k), t, font=f_sub, border=False)
        fit(ws, nr + k, [(t, sum(TW))])
    ws.freeze_panes = "D4"
    setup_print(ws)
    TH = "'Tổng hợp'!"
    vung_diem = [(a1, b1) for a1, b1, cd_, _ in vung if cd_]
    vung_tat_ca = [(a1, b1) for a1, b1, _, _ in vung]

    def dem(col, dk, ds_vung):
        if not ds_vung:
            return 0
        return "=" + "+".join('COUNTIF(%s%s%d:%s%d,"%s")' % (TH, col, a1, col, b1, dk) for a1, b1 in ds_vung)

    # ---------- Danh sách gọi ----------
    ws = wb.create_sheet("Danh sách gọi", 0)
    COT = [("STT", 5), ("Nhóm xử lý", 20), ("Mã", 8), ("Họ tên", 20), ("Điện thoại (theo CV)", 14), ("Tổng/100", 9), ("Nhóm theo điểm", 16)] + \
          [(h, 14) for h in dk_cot] + [("Trạng thái dữ liệu", 17), ("Đề xuất xử lý", 38), ("Cần hỏi khi gọi", 40), ("Mở CV", 10),
                                       ("Kết quả gọi (HCNS ghi)", 28), ("Quyết định của HCNS", 17), ("Lý do chưa phù hợp", 50)]
    L = {h: get_column_letter(i + 1) for i, (h, _) in enumerate(COT)}
    LAST = get_column_letter(len(COT))
    DW = [w for _, w in COT]
    widths(ws, DW)
    merge_put(ws, "A1:%s1" % LAST, "DANH SÁCH GỌI SƠ VẤN — %s" % bm["vi_tri"]["ten"].upper(), font=f_title, border=False)
    ws.row_dimensions[1].height = 22
    so_tep = (kk or {}).get("so_tep", lo.get("so_tep", len(ds)))
    dat = [c for c in scored if BM.nhom_theo_diem(BM.tong_diem(c), bm) == cao_nhat["nhom"]]
    sub = "Đợt lọc ngày %s: %d tệp, %d hồ sơ chấm đủ, %d hồ sơ chưa thể chấm. Thứ tự theo nhóm xử lý rồi theo điểm." % (D, so_tep, len(scored), len(unscored))
    if not dat:
        sub += " Không hồ sơ nào đạt %d điểm." % cao_nhat["tu"]
    if DK:
        sub += " Hồ sơ chưa đáp ứng điều kiện tối thiểu ở nhóm \"%s\", không đề xuất mời dù điểm cao." % BM.nhom_goi_dk(bm)
    if lo.get("ghi_chu_danh_sach"):
        sub += " " + lo["ghi_chu_danh_sach"]
    sub += " %s HCNS quyết định mời hoặc loại." % NOTE
    merge_put(ws, "A2:%s2" % LAST, sub, font=f_sub, border=False)
    fit(ws, 2, [(sub, sum(DW))])
    how = ('Cách dùng: ô nền vàng do HCNS ghi. Ví dụ cột Kết quả gọi: "Đã gọi 08/12/2026, hẹn sơ vấn 10/12 lúc 9:00"; cột Quyết định của HCNS: chọn trong danh sách. '
           'Bấm "Mở CV" để mở tệp (bảng này phải nằm cùng thư mục với các CV).')
    merge_put(ws, "A3:%s3" % LAST, how, font=f_sub, border=False)
    fit(ws, 3, [(how, sum(DW))])
    merge_put(ws, "A4:%s4" % LAST, LEGAL, font=f_sub, border=False)
    fit(ws, 4, [(LEGAL, sum(DW))])
    for i, (h, _) in enumerate(COT):
        put(ws, "%s6" % get_column_letter(i + 1), h, font=f_bold, fill=fill_head, align=CENTER)
    ws.row_dimensions[6].height = 32
    dv = DataValidation(type="list", formula1='"%s"' % ",".join(bm["quyet_dinh_hr"]), allow_blank=True)
    ws.add_data_validation(dv)
    order = sorted(ds, key=lambda c: (c.get("thu_tu_goi") if c.get("thu_tu_goi") is not None else 999, c["ma"]))
    for k, cd in enumerate(order):
        r = 7 + k
        sh = "'%s'" % cd["ma"]
        x = na(cd)
        put(ws, "%s%d" % (L["STT"], r), k + 1, align=CENTER)
        put(ws, "%s%d" % (L["Nhóm xử lý"], r), cd.get("nhom_goi"), font=f_bold)
        put(ws, "%s%d" % (L["Mã"], r), cd["ma"], align=CENTER)
        put(ws, "%s%d" % (L["Họ tên"], r), cd.get("ho_ten", ""), font=f_bold)
        put(ws, "%s%d" % (L["Điện thoại (theo CV)"], r), cd.get("dien_thoai") or "—")
        put(ws, "%s%d" % (L["Tổng/100"], r), BM.CHUA_THE_CHAM if x else "=%s!B%d" % (sh, RT), align=CENTER, font=f_bold)
        put(ws, "%s%d" % (L["Nhóm theo điểm"], r), BM.CHUA_THE_CHAM if x else "=%s!B%d" % (sh, RG))
        for j, d in enumerate(DK):
            st = dk_cua(cd, d).get("trang_thai") or "—"
            put(ws, "%s%d" % (L[dk_cot[j]], r), dk_mo_ta(cd, d), align=CENTER, fill=fill_note if st == BM.DK_CHUA_DAP_UNG else None)
        put(ws, "%s%d" % (L["Trạng thái dữ liệu"], r), cd.get("trang_thai_du_lieu"))
        put(ws, "%s%d" % (L["Đề xuất xử lý"], r), cd.get("de_xuat"))
        put(ws, "%s%d" % (L["Cần hỏi khi gọi"], r), cd.get("ghi_chu_goi") or "—")
        put(ws, "%s%d" % (L["Mở CV"], r), "Mở CV", link=cd["tep"], align=CENTER)
        put(ws, "%s%d" % (L["Kết quả gọi (HCNS ghi)"], r), None, fill=fill_input)
        put(ws, "%s%d" % (L["Quyết định của HCNS"], r), None, fill=fill_input)
        dv.add("%s%d" % (L["Quyết định của HCNS"], r))
        put(ws, "%s%d" % (L["Lý do chưa phù hợp"], r), cd.get("ly_do_chua_phu_hop") or "—")
        fit(ws, r, [(cd.get("nhom_goi", ""), 20), (cd.get("de_xuat", ""), 38), (cd.get("ghi_chu_goi", ""), 40), (cd.get("ly_do_chua_phu_hop", ""), 50),
                    (cd.get("trang_thai_du_lieu", ""), 17)])
    ws.freeze_panes = "E7"
    setup_print(ws)
    DS_FIRST, DS_LAST = 7, 7 + len(order) - 1
    c_nhom_goi = L["Nhóm xử lý"]

    # ---------- Tổng kết lô ----------
    ws = wb.create_sheet("Tổng kết lô", 2)
    KW = [46, 24, 80]
    widths(ws, KW)
    merge_put(ws, "A1:C1", "C. TỔNG KẾT LÔ", font=f_title, border=False)
    ws.row_dimensions[1].height = 22
    for i, h in enumerate(["Nội dung", "Kết quả", "Ghi chú"]):
        put(ws, "%s3" % "ABC"[i], h, font=f_bold, fill=fill_head, align=CENTER)
    loai = ""
    if kk:
        anh = sum(1 for t in kk["tep"] if t["loai"] == "pdf" and t.get("so_trang") and len(t.get("trang_khong_co_chu") or []) == t["so_trang"])
        loai = ", ".join("%d %s" % (v, k.upper()) for k, v in kk["theo_loai"].items()) + (" (%d PDF dạng ảnh)" % anh if anh else "") + "."
    ng = sorted(bm["nguong"], key=lambda x: -x["tu"])
    krows = [("Vị trí", POS, ""), ("Ngày đánh giá", D, 'Mốc "đến nay" tính đến tháng của ngày đánh giá.'),
             ("Thư mục CV", lo.get("thu_muc", ""), "Thư mục HCNS giao."),
             ("Số tệp nhận được", so_tep, loai),
             ("Hồ sơ ứng viên duy nhất", lo.get("so_ho_so_duy_nhat", len(ds)), "Đối chiếu họ tên, điện thoại, email."),
             ("Hồ sơ trùng", lo.get("so_ho_so_trung", 0), lo.get("ghi_chu_trung", "")),
             ("Đã chấm đầy đủ", ("=" + "+".join("COUNT(%s%s%d:%s%d)" % (TH, cT, a1, cT, b1) for a1, b1 in vung_diem)) if vung_diem else 0, ""),
             ("Chờ bổ sung trước khi quyết định", len(khoi2), ", ".join(c["ma"] for c in khoi2)),
             ("Chưa thể chấm", len(unscored), "; ".join("%s: %s" % (c["ma"], c.get("ly_do_chua_phu_hop") or "") for c in unscored))]
    for i, x in enumerate(ng):
        tren = "%d–%d" % (x["tu"], ng[i - 1]["tu"] - 1) if i else "%d–100" % x["tu"]
        nhan = "%s (%s)" % (x["nhom"], tren) if x["tu"] else "%s (dưới %d)" % (x["nhom"], ng[i - 1]["tu"])
        ma_nhom = [c["ma"] for c in scored if BM.nhom_theo_diem(BM.tong_diem(c), bm) == x["nhom"]]
        krows.append(("Theo điểm: " + nhan, dem(cN, x["nhom"], vung_diem), ("Lúc dựng bảng: " + ", ".join(ma_nhom) + ".") if ma_nhom else ""))
    for g in NG:
        krows.append(("Nhóm xử lý: " + g, '=COUNTIF(\'Danh sách gọi\'!%s%d:%s%d,"%s")' % (c_nhom_goi, DS_FIRST, c_nhom_goi, DS_LAST, g),
                      ", ".join(c["ma"] for c in ds if c.get("nhom_goi") == g)))
    for j, d in enumerate(DK):
        for st in BM.DK_TRANG_THAI:
            krows.append(("%s (%s): %s" % (d.get("ten_ngan") or d["ma"], d["ma"], st), dem(c_dk[j], st, vung_tat_ca),
                          ", ".join(c["ma"] for c in ds if dk_cua(c, d).get("trang_thai") == st)))
    krows.append(('Trạng thái "%s"' % BM.TAM_THOI, dem(cS, BM.TAM_THOI, vung_diem), "Thiếu hoặc mâu thuẫn dữ liệu có thể làm đổi nhóm, hoặc điều kiện tối thiểu chưa xác định."))
    if doi_ten:
        krows.append(("Đổi tên tệp theo cú pháp %s" % ten_cu_phap, "Đã đổi %d/%d" % (len(doi_ten), len(scored)),
                      'Đối chiếu tên cũ, tên mới ở trang "Đổi tên tệp".'))
    if bm.get("kinh_nghiem_toi_thieu") and not DK:
        krows.append(("Mốc kinh nghiệm tối thiểu của biểu mẫu", "Không dùng để loại", bm["kinh_nghiem_toi_thieu"]))
    for x in lo.get("han_che_du_lieu", []):
        krows.append(("Hạn chế dữ liệu", "—", x))
    krows += [tuple(x) for x in lo.get("nhat_ky", [])]
    krows += [tuple(x) for x in lo.get("tong_ket_them", [])]
    krows.append(("Phần chưa xử lý", lo.get("phan_chua_xu_ly", "Không"), ""))
    for k, (x1, x2, x3) in enumerate(krows):
        r = 4 + k
        put(ws, "A%d" % r, x1, font=f_bold, fill=fill_label)
        put(ws, "B%d" % r, x2, align=CENTER, font=f_bold)
        put(ws, "C%d" % r, x3 or "—")
        fit(ws, r, [(x1, KW[0]), (str(x2), KW[1]), (x3, KW[2])])
    setup_print(ws)

    # ---------- Cách chấm ----------
    ws = wb.create_sheet("Cách chấm", 3)
    GW = [34, 9, 100]
    widths(ws, GW)
    merge_put(ws, "A1:C1", "CÁCH CHẤM VÀ QUY ƯỚC ÁP DỤNG CHUNG CHO MỌI HỒ SƠ", font=f_title, border=False)
    ws.row_dimensions[1].height = 22
    s = "Nguồn tiêu chí: %s. Giữ nguyên %d nhóm, điểm tối đa và các dải; không thêm tiêu chí, không đổi trọng số, không cộng điểm thưởng." % (CRIT_DOC, n)
    merge_put(ws, "A2:C2", s, font=f_sub, border=False)
    fit(ws, 2, [(s, sum(GW))])
    for i, h in enumerate(["Tiêu chí", "Tối đa", "Dải điểm theo biểu mẫu"]):
        put(ws, "%s4" % "ABC"[i], h, font=f_bold, fill=fill_head, align=CENTER)
    for k, tc in enumerate(TC):
        r = 5 + k
        put(ws, "A%d" % r, "%s. %s" % (tc["ma"], tc["ten"]), font=f_bold)
        put(ws, "B%d" % r, tc["toi_da"], align=CENTER)
        put(ws, "C%d" % r, dai_text(tc))
        fit(ws, r, [(ws["A%d" % r].value, GW[0]), (dai_text(tc), GW[2])])
    r = 5 + n
    put(ws, "A%d" % r, "Tổng", font=f_bold, fill=fill_label)
    put(ws, "B%d" % r, "=SUM(B5:B%d)" % (4 + n), font=f_bold, align=CENTER)
    put(ws, "C%d" % r, "Ngưỡng: " + " · ".join(("%d–%d %s" % (x["tu"], ng[i - 1]["tu"] - 1, x["nhom"]) if i else "%d–100 %s" % (x["tu"], x["nhom"])) if x["tu"] else "dưới %d %s" % (ng[i - 1]["tu"], x["nhom"]) for i, x in enumerate(ng)) + ".")
    for d in DK:
        r += 1
        txt = "Xét riêng, không cộng vào điểm. Căn cứ: %s %s %s Chưa xác định: %s" % (d["can_cu"], d.get("cach_tinh", ""), d["khi_chua_dap_ung"], d["khi_chua_xac_dinh"])
        put(ws, "A%d" % r, "%s. %s" % (d["ma"], d["ten"]), font=f_bold, fill=fill_label)
        put(ws, "B%d" % r, "—", align=CENTER)
        put(ws, "C%d" % r, txt)
        fit(ws, r, [(txt, GW[2])])
    rules = [tuple(x) for x in bm["quy_uoc"]]
    if lo.get("kiem_bang_chung"):
        rules.append(("Kiểm bằng chứng", lo["kiem_bang_chung"]))
    if lo.get("chi_dan_la"):
        rules.append(("Chỉ dẫn lạ trong CV đợt này", lo["chi_dan_la"]))
    rules += [("Xác nhận", NOTE + " AI không gửi thư mời, thư từ chối, không cập nhật trạng thái tuyển dụng; HCNS quyết định mời hoặc loại cuối cùng."), ("Rủi ro pháp lý", LEGAL)]
    for k, (x1, x2) in enumerate(rules):
        rr = r + 2 + k
        put(ws, "A%d" % rr, x1, font=f_bold, fill=fill_label)
        merge_put(ws, "B%d:C%d" % (rr, rr), x2)
        fit(ws, rr, [(x1, GW[0]), (x2, GW[1] + GW[2])])
    setup_print(ws)

    # ---------- Đổi tên tệp ----------
    if doi_ten or lo.get("da_doi_ten"):
        ws = wb.create_sheet("Đổi tên tệp", 4)
        RW = [8, 20, 62, 54, 40]
        widths(ws, RW)
        merge_put(ws, "A1:E1", "ĐỔI TÊN TỆP CV (ĐÃ THỰC HIỆN NGÀY %s)" % ngay_vn(lo.get("ngay_doi_ten") or lo.get("ngay_danh_gia")), font=f_title, border=False)
        ws.row_dimensions[1].height = 22
        note = ('Theo yêu cầu của HCNS: tệp CV đặt tên theo cú pháp "%s". Đã đổi %d/%d tệp CV; liên kết "Mở CV" trong bảng này đã trỏ theo tên mới.'
                % (ten_cu_phap, len(doi_ten), len(scored)))
        merge_put(ws, "A2:E2", note, font=f_sub, border=False)
        fit(ws, 2, [(note, sum(RW))])
        for i, h in enumerate(["Mã", "Họ tên", "Tên tệp gốc", "Tên tệp hiện tại (bấm để mở)", "Ghi chú"]):
            put(ws, "%s4" % "ABCDE"[i], h, font=f_bold, fill=fill_head, align=CENTER)
        for k, cd in enumerate(ds):
            r = 5 + k
            if cd in doi_ten:
                gc = "Đã đổi tên; họ tên lấy từ nội dung CV."
            elif na(cd) and BM.CO_KHONG_PHAI_CV in (cd.get("co") or []):
                gc = "Tệp không phải CV; giữ tên, chờ ứng viên gửi CV."
            else:
                gc = "Giữ tên."
            put(ws, "A%d" % r, cd["ma"], align=CENTER)
            put(ws, "B%d" % r, cd.get("ho_ten", ""))
            put(ws, "C%d" % r, cd.get("tep_goc") or cd["tep"])
            put(ws, "D%d" % r, cd["tep"], link=cd["tep"])
            put(ws, "E%d" % r, gc)
            fit(ws, r, [(cd.get("tep_goc") or cd["tep"], RW[2]), (cd["tep"], RW[3]), (gc, RW[4])])
        setup_print(ws)

    del wb["Sheet"]
    wb.active = 0
    wb.save(a.ra)
    print("Đã dựng", a.ra, "—", len(wb.sheetnames), "trang:", ", ".join(wb.sheetnames[:6]), "...")


if __name__ == "__main__":
    sys.exit(main())
