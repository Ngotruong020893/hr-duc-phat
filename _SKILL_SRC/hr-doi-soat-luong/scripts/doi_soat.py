"""Skill 28 hr-doi-soat-luong: đối soát bảng lương kỳ trước khi Giám đốc duyệt chi. Chủ module `doi_soat` (R01).

Tính lại ĐỘC LẬP từng dòng theo công thức trong tệp cấu hình (không dùng module lương của Skill 27), đối chiếu từng
khoản với tệp nguồn, so với kỳ trước, soi công thức Excel của bảng lương; ghi Excel 4 trang tính
TONG_QUAN, VAN_DE, DOI_CHIEU, KIEM_TRA_CONG_THUC. Không sửa bảng lương. Chênh quá 1 đồng là CHÊNH.
Khai "tinh_theo_nguon": true thì công, KPI, người phụ thuộc… lấy theo tệp nguồn đã khoá khi tính lại; mỗi người chênh
thực nhận chỉ còn một dòng VAN_DE, số tiền là đồng. Vấn đề Skill tự đọc ra khai ở "van_de_them", không sửa tay tệp Excel.
Không chứa tham số, chính sách: công thức, tên cột, ngưỡng biến động lấy từ tệp cấu hình (HCNS xác nhận theo quy chế lương).

Dùng: python doi_soat.py --cau-hinh cau_hinh.json --ra <DoiSoat.xlsx>
In JSON tóm tắt. Mã thoát: 0 khớp hết; 1 còn vấn đề TRUNG BÌNH/THẤP; 2 có vấn đề CAO.

Cấu hình (JSON):
{"phap_nhan": "MAY", "ky": "2026-12",
 "bang_luong": {"tep": "...xlsx|csv", "trang": "TỔNG HỢP", "cot": {"ma_nv": "Mã NV", "<trường>": "<tiêu đề cột>", ...},
                "cot_phap_nhan": "", "gia_tri_phap_nhan": {"MAY": "Máy"}},
 "cong_thuc": {"<trường tính>": "<biểu thức theo tên trường>", ...},   # vd "luong_cong": "luong_hd * cong_tt / cong_chuan"
 "so_sanh": {"<trường tính>": "<trường trong bảng lương>"},             # cặp cần khớp, vd {"thuc_nhan_tinh": "thuc_nhan"}
 "nguon": [{"khoan": "Doanh số máy", "truong": "ds_may", "tep": "...", "trang": "", "cot_ma": "Mã NV", "cot_gia_tri": "..."}],
 "ky_truoc": {"tep": "...", "trang": "", "cot": {"ma_nv": "...", "thuc_nhan": "..."}}, "nguong_bien_dong": 0.2,
                                                                       # bỏ trống "cot" thì dùng đúng các cột của kỳ này
 "thanh_phan_chenh": {"Lương và phụ cấp theo công": "<biểu thức>", "Bảo hiểm": "-bhxh_tinh"},   # tách chênh tổng hai kỳ, dấu theo thực nhận
 "truong_thuc_nhan": "thuc_nhan", "tu_khoa_phat": ["phạt"],
 "tinh_theo_nguon": true,                                               # tính lại bằng số của tệp nguồn đã khoá
 "kiem_phap_nhan": {"tep": "...csv", "trang": "", "cot_ma": "Mã", "cot_gia_tri": "Pháp nhân", "gia_tri": {"MAY": "Máy"}},
 "dau_vao_chua_khoa": ["KPI T12 chưa đủ chữ ký"],                       # có mục nào thì chưa trình duyệt chi
 "van_de_them": [{"muc": "CAO", "van_de": "...", "ma_nv": "...", "anh_huong": 0, "phat_hien": "...", "khuyen_nghi": "..."}],
 "ghi_chu": ["..."]}                                                    # thêm dòng ghi chú ở TONG_QUAN
Hàm dùng được trong biểu thức: min, max, abs, round, neu(điều_kiện, a, b).
"""
from __future__ import annotations

import argparse
import ast
import csv
import json
import re
import sys
from collections import Counter
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

SAI_SO = 1.0  # đồng
CA_BANG = "(cả bảng)"
MUC = ("CAO", "TRUNG BÌNH", "THẤP")
RE_O = re.compile(r"(\$?)([A-Z]{1,3})(\$?)(\d+)")


# ---------- đọc bảng ----------
def _tim_dong_tieu_de(rows: list[list], cot_can: list[str]) -> int:
    can = {c.strip().lower() for c in cot_can if c}
    for i, r in enumerate(rows[:30]):
        o = {str(x).strip().lower() for x in r if x not in (None, "")}
        if can and can <= o:
            return i
    raise SystemExit(f"Không tìm thấy dòng tiêu đề có đủ cột: {sorted(can)}")


def doc_bang(tep: str, trang: str, cot_can: list[str], dong_tong: list | None = None) -> tuple[list[str], list[list], int]:
    """Trả (tiêu đề, các dòng dữ liệu, số dòng Excel của tiêu đề). Dòng 'Tổng' (cất vào dong_tong nếu có) và dòng trống bị bỏ."""
    p = Path(tep)
    if p.suffix.lower() == ".csv":
        with open(p, encoding="utf-8-sig", newline="") as f:
            rows = [list(r) for r in csv.reader(f)]
    else:
        wb = openpyxl.load_workbook(p, data_only=True, read_only=True)
        ws = wb[trang] if trang else wb.worksheets[0]
        rows = [list(r) for r in ws.iter_rows(values_only=True)]
        wb.close()
    h = _tim_dong_tieu_de(rows, cot_can)
    tieu_de = [str(x).strip() if x is not None else "" for x in rows[h]]
    du = []
    for r in rows[h + 1:]:
        if not any(x not in (None, "") for x in r):
            continue
        if any(isinstance(x, str) and re.match(r"^\s*(tổng|cộng)\b", x, re.I) for x in r[:3]):
            if dong_tong is not None:
                dong_tong.append(r)
            continue
        du.append(r)
    return tieu_de, du, h + 1


def so(x):
    if x is None or x == "":
        return None
    if isinstance(x, (int, float)):
        return float(x)
    s = str(x).strip().replace(" ", "")
    if re.fullmatch(r"-?\d{1,3}(\.\d{3})+(,\d+)?", s):  # 1.234.567,5
        s = s.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"-?\d{1,3}(,\d{3})+(\.\d+)?", s):  # 1,234,567.5
        s = s.replace(",", "")
    else:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def viet_so(x) -> str:
    """1234567 → 1.234.567; 22.5 → 22,5 (cách viết số tiếng Việt)."""
    if x is None:
        return "trống"
    if abs(x - round(x)) < 0.005 or abs(x) >= 1000:
        return f"{x:,.0f}".replace(",", ".")
    return f"{x:.2f}".rstrip("0").rstrip(".").replace(".", ",")


def bang_theo_ma(tieu_de, du, cot: dict) -> dict[str, dict]:
    ix = {k: tieu_de.index(v) for k, v in cot.items() if v in tieu_de}
    thieu = [v for k, v in cot.items() if v not in tieu_de]
    if thieu:
        raise SystemExit(f"Bảng thiếu cột: {thieu}")
    ra = {}
    for r in du:
        ma = str(r[ix["ma_nv"]]).strip() if r[ix["ma_nv"]] not in (None, "") else ""
        if not ma:
            continue
        d = {k: (r[i] if k == "ma_nv" else so(r[i])) for k, i in ix.items()}
        if ma in ra:  # giữ dòng đầu để tính lại, cất dòng thừa để báo và cộng vào tổng trên bảng
            ra[ma]["_trung"].append(d)
            continue
        d["_trung"] = []
        ra[ma] = d
    return ra


# ---------- biểu thức ----------
CHO_PHEP = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Num if hasattr(ast, "Num") else ast.Constant, ast.Constant,
            ast.Name, ast.Load, ast.Call, ast.Compare, ast.BoolOp, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.FloorDiv,
            ast.Mod, ast.USub, ast.UAdd, ast.Gt, ast.GtE, ast.Lt, ast.LtE, ast.Eq, ast.NotEq, ast.And, ast.Or)
HAM = {"min": min, "max": max, "abs": abs, "round": round, "neu": lambda dk, a, b: a if dk else b}


def tinh_bieu_thuc(bt: str, bien: dict):
    cay = ast.parse(bt, mode="eval")
    for n in ast.walk(cay):
        if not isinstance(n, CHO_PHEP):
            raise ValueError(f"Biểu thức không được phép: {bt}")
        if isinstance(n, ast.Call) and not (isinstance(n.func, ast.Name) and n.func.id in HAM):
            raise ValueError(f"Hàm không được phép trong: {bt}")
    ten = {n.id for n in ast.walk(cay) if isinstance(n, ast.Name)} - set(HAM)
    thieu = [t for t in ten if bien.get(t) is None]
    if thieu:
        return None, thieu
    try:
        return float(eval(compile(cay, "<bt>", "eval"), {"__builtins__": {}}, {**HAM, **bien})), []
    except ZeroDivisionError:
        return None, ["chia cho 0"]


# ---------- soi công thức Excel ----------
def _tuong_doi(ct: str, hang: int, cot: int) -> str:
    def thay(m):
        c = openpyxl.utils.column_index_from_string(m.group(2))
        r = int(m.group(4))
        cc = m.group(2) if m.group(1) else f"C[{c - cot}]"
        rr = m.group(4) if m.group(3) else f"R[{r - hang}]"
        return f"{cc}{rr}"
    return RE_O.sub(thay, ct.upper())


def soi_cong_thuc(tep: str, trang: str, dong_tieu_de: int, so_dong_du_lieu: int, cot_ma: str = "") -> list[dict]:
    if Path(tep).suffix.lower() != ".xlsx":
        return [{"o": "", "cot": "", "loai": "KHÔNG KIỂM ĐƯỢC", "noi_dung": "Bảng lương không phải .xlsx: không soi được công thức", "pho_bien": ""}]
    wb_f = openpyxl.load_workbook(tep, data_only=False)
    wb_v = openpyxl.load_workbook(tep, data_only=True)
    ws, wv = (wb_f[trang], wb_v[trang]) if trang else (wb_f.worksheets[0], wb_v.worksheets[0])
    dau, cuoi = dong_tieu_de + 1, dong_tieu_de + so_dong_du_lieu
    ra = []
    i_ma = next((c.column for c in wv[dong_tieu_de] if c.value is not None and str(c.value).strip() == cot_ma), 0) if cot_ma else 0
    for row in ws.iter_rows():
        for c in row:
            v = wv[c.coordinate].value
            if isinstance(v, str) and v.startswith("#"):
                ra.append({"o": c.coordinate, "cot": c.column_letter, "loai": "Ô lỗi", "noi_dung": f"{c.value} → {v}", "pho_bien": ""})
            if isinstance(c.value, str) and c.value.startswith("=") and "#REF!" in c.value.upper():
                ra.append({"o": c.coordinate, "cot": c.column_letter, "loai": "Tham chiếu hỏng", "noi_dung": c.value, "pho_bien": ""})
    for ci in range(1, ws.max_column + 1):
        o = [ws.cell(r, ci) for r in range(dau, cuoi + 1)]
        ct = [x for x in o if isinstance(x.value, str) and x.value.startswith("=")]
        so_tay = [x for x in o if isinstance(x.value, (int, float)) and not isinstance(x.value, bool)]
        if len(ct) >= max(2, len(o) // 2):
            mau = Counter(_tuong_doi(x.value, x.row, x.column) for x in ct)
            pho, _ = mau.most_common(1)[0]
            for x in ct:
                if _tuong_doi(x.value, x.row, x.column) != pho:
                    ra.append({"o": x.coordinate, "cot": x.column_letter, "loai": "Công thức khác các dòng còn lại",
                               "noi_dung": x.value, "pho_bien": pho})
            for x in so_tay:
                ra.append({"o": x.coordinate, "cot": x.column_letter, "loai": "Số gõ tay giữa cột công thức",
                           "noi_dung": str(x.value), "pho_bien": pho})
        for r in range(cuoi + 1, min(ws.max_row, cuoi + 5) + 1):  # dòng tổng ngay dưới dữ liệu
            x = ws.cell(r, ci)
            if isinstance(x.value, str) and x.value.upper().startswith("=SUM("):
                m = re.search(r"SUM\(\$?[A-Z]+\$?(\d+):\$?[A-Z]+\$?(\d+)\)", x.value.upper())
                if m and (int(m.group(1)) > dau or int(m.group(2)) < cuoi):
                    ra.append({"o": x.coordinate, "cot": x.column_letter, "loai": "Tổng không phủ hết các dòng",
                               "noi_dung": x.value, "pho_bien": f"cần phủ dòng {dau}–{cuoi}"})
    for x in ra:  # mã người của ô nằm trong vùng dữ liệu
        r = int(re.sub(r"\D", "", x["o"]) or 0)
        ma = wv.cell(r, i_ma).value if i_ma and dau <= r <= cuoi else None
        x["ma_nv"] = str(ma).strip() if ma not in (None, "") else ""
    return ra


# ---------- tách chênh hai kỳ ----------
def tach_chenh_ky(ch: dict, nv: dict, truoc: dict, tinh: dict, de_nghi: dict, tinh_het, tt: str, tong_hien: float) -> dict:
    """Vì sao tổng thực nhận khác kỳ trước: người mới, người không còn, từng thành phần của người ở lại, chỗ sai trên bảng.
    Các dòng cộng lại đúng bằng chênh; phần thành phần khai chưa đủ hiện thành một dòng riêng, không giấu."""
    def cu(d):
        return (d.get(tt) or 0) + sum(x.get(tt) or 0 for x in d["_trung"])
    moi, nghi, o_lai = sorted(set(nv) - set(truoc)), sorted(set(truoc) - set(nv)), sorted(set(nv) & set(truoc))
    tong_truoc, dong = round(sum(map(cu, truoc.values()))), []

    def them(nhom, so_nguoi, so_tien, chi_tiet=""):
        dong.append({"nhom": nhom, "so_nguoi": so_nguoi, "so_tien": round(so_tien), "chi_tiet": chi_tiet})

    def dem(hieu, gi="thực nhận "):
        tang, giam = [v for v in hieu if v > 0.005], [v for v in hieu if v < -0.005]
        cau = [f"{len(n)} người {gi}{chu} {viet_so(abs(sum(n)))}" for n, chu in ((tang, "tăng"), (giam, "giảm")) if n]
        return len(tang) + len(giam), "; ".join(cau + [f"{len(hieu) - len(tang) - len(giam)} người không đổi"])

    if moi:
        them("Người mới", len(moi), sum(de_nghi[m] for m in moi), ", ".join(moi))
    if nghi:
        them("Người không còn", len(nghi), -sum(cu(truoc[m]) for m in nghi), ", ".join(nghi))
    tp, truong_doi = ch.get("thanh_phan_chenh") or {}, {}
    if tp and o_lai:
        cu_tinh = {m: tinh_het(truoc[m])[0] for m in o_lai}
        ten_tinh = {v: k for k, v in ch.get("so_sanh", {}).items()}  # cột kết quả trên bảng → bước tính lại

        def quy(bt):  # khai theo cột trên bảng thì đổi sang bước tính lại, để chỗ sai trên bảng không bị đếm hai lần
            cay = ast.parse(bt, mode="eval")
            for t in ast.walk(cay):
                if isinstance(t, ast.Name):
                    t.id = ten_tinh.get(t.id, t.id)
            return ast.unparse(cay)

        for ten, bt in ((t, quy(b)) for t, b in tp.items()):
            cap = {m: (tinh_bieu_thuc(bt, tinh[m])[0], tinh_bieu_thuc(bt, cu_tinh[m])[0]) for m in o_lai}
            hieu = [a - b for a, b in cap.values() if a is not None and b is not None]
            thieu = [m for m, (a, b) in cap.items() if a is None or b is None]
            n, chu = dem(hieu)
            them(ten, n, sum(hieu), chu + (f"; thiếu dữ liệu: {', '.join(thieu)}" if thieu else ""))
        dung = {t.id for bt in ch.get("cong_thuc", {}).values() for t in ast.walk(ast.parse(bt, mode="eval")) if isinstance(t, ast.Name)}
        for k, cot in ch["bang_luong"]["cot"].items():  # cột đầu vào nào đổi, đổi ở bao nhiêu người
            if k in dung and all(k in truoc[m] for m in o_lai):
                truong_doi[cot] = dem([(tinh[m].get(k) or 0) - (truoc[m].get(k) or 0) for m in o_lai], "")[1]
        t_net = next((k for k, v in ch.get("so_sanh", {}).items() if v == tt), "")
        lech_truoc = sum((cu_tinh[m][t_net] - cu(truoc[m])) for m in o_lai if cu_tinh[m].get(t_net) is not None)
        if abs(lech_truoc) > len(o_lai):
            them("Kỳ trước: số trên bảng khác số tính lại", len(o_lai), lech_truoc, "Bảng kỳ trước có dòng không khớp công thức đang khai; kiểm bảng kỳ trước")
    elif o_lai:
        n, chu = dem([de_nghi[m] - cu(truoc[m]) for m in o_lai])
        them("Người ở lại (chưa tách thành phần)", n, sum(de_nghi[m] - cu(truoc[m]) for m in o_lai), chu)
    sai = tong_hien - sum(de_nghi.values())
    if abs(sai) >= 1:
        them("Chỗ sai trên bảng kỳ này", sum(1 for v in nv if abs((nv[v].get(tt) or 0) - de_nghi[v]) > SAI_SO), sai, "Xem VAN_DE")
    chenh = round(tong_hien) - tong_truoc
    con = chenh - sum(d["so_tien"] for d in dong)
    khop = abs(con) <= max(1, len(nv))
    if con:
        them("Làm tròn" if khop else "Chưa giải thích được", 0, con, "" if khop else "Thành phần khai chưa đủ hoặc thiếu dữ liệu; chưa được kết luận nguyên nhân")
    return {"tong_ky_truoc": tong_truoc, "tong_ky_nay": round(tong_hien), "chenh": chenh, "khop": khop, "dong": dong, "cot_dau_vao_doi": truong_doi}


# ---------- đối soát ----------
def doi_soat(ch: dict, goc: Path) -> dict:
    bl = ch["bang_luong"]
    tep = str((goc / bl["tep"]).resolve())
    cot = dict(bl["cot"])
    if bl.get("cot_phap_nhan"):
        cot["_pn"] = bl["cot_phap_nhan"]
    dong_tong: list = []
    td, du, h = doc_bang(tep, bl.get("trang", ""), list(cot.values()), dong_tong)
    if bl.get("cot_phap_nhan"):
        i_pn = td.index(bl["cot_phap_nhan"])
        muon = bl.get("gia_tri_phap_nhan", {}).get(ch["phap_nhan"], ch["phap_nhan"])
        khac = [r for r in du if str(r[i_pn]).strip() != str(muon)]
        du = [r for r in du if str(r[i_pn]).strip() == str(muon)]
        cot.pop("_pn")
    else:
        khac = []
    nv = bang_theo_ma(td, du, cot)
    van_de, doi_chieu = [], []
    theo_nguon, gt_nguon, lech_nguon = bool(ch.get("tinh_theo_nguon")), {}, {}
    tt = ch.get("truong_thuc_nhan", "thuc_nhan")

    def vd(muc, van, ma, anh_huong, phat_hien, khuyen):
        van_de.append({"muc": muc, "van_de": van, "ma_nv": ma, "anh_huong": anh_huong, "phat_hien": phat_hien,
                       "khuyen_nghi": khuyen, "trang_thai": "CHỜ XỬ LÝ"})

    if khac:
        vd("THẤP", "Bảng có dòng của pháp nhân khác", "", None, f"{len(khac)} dòng bị tách ra, không đối soát ở đây",
           "Đối soát riêng cho pháp nhân kia")
    i_ma, i_tt = td.index(bl["cot"]["ma_nv"]), td.index(bl["cot"][tt]) if tt in bl["cot"] else None
    tien = (lambda r: so(r[i_tt]) or 0) if i_tt is not None else (lambda r: 0)
    for ma, d in nv.items():
        if d["_trung"]:
            thua = sum(x.get(tt) or 0 for x in d["_trung"])
            vd("CAO", "Trùng mã nhân sự trong bảng lương", ma, thua, f"Mã xuất hiện {len(d['_trung']) + 1} dòng; số tiền là thực nhận của dòng lặp", "HCNS kiểm DL12, bỏ dòng thừa")
    khong_ma = [r for r in du if r[i_ma] in (None, "") and tien(r)]
    if khong_ma:
        vd("CAO", "Dòng có tiền nhưng không có mã nhân sự", "", sum(map(tien, khong_ma)), f"{len(khong_ma)} dòng, chưa đối soát được", "Bổ sung mã nhân sự theo DL12 rồi đối soát lại")
    thieu_tt = [ma for ma, d in nv.items() if tt in bl["cot"] and d.get(tt) is None]
    if thieu_tt:
        ca = len(thieu_tt) == len(nv)
        vd("CAO", "Không đọc được số thực nhận", "" if ca else ", ".join(thieu_tt), None, "Cả bảng chưa có giá trị tính sẵn" if ca else f"{len(thieu_tt)} người để trống",
           "Mở bảng lương bằng Excel, lưu lại rồi đối soát lại" if ca else "Người lập bảng điền thực nhận hoặc ghi rõ lý do để trống")
    ghi_tong = [so(r[i_tt]) for r in dong_tong if i_tt is not None and len(r) > i_tt and so(r[i_tt]) is not None]
    cong_dong = sum(tien(r) for r in du) + sum(tien(r) for r in khac)
    if ghi_tong and abs(ghi_tong[-1] - cong_dong) > SAI_SO:
        vd("CAO", "Dòng tổng của bảng lương không bằng tổng các dòng", "", ghi_tong[-1] - cong_dong, f"Dòng tổng {viet_so(ghi_tong[-1])}, cộng các dòng {viet_so(cong_dong)}", "Sửa công thức dòng tổng cho đủ các dòng")
    # nguồn
    for ng in ch.get("nguon", []):
        p = str((goc / ng["tep"]).resolve())
        if not Path(p).exists():
            vd("CAO", f"Thiếu tệp nguồn: {ng['khoan']}", "", None, ng["tep"], "Đưa tệp nguồn đã xác nhận vào trước khi duyệt")
            continue
        tdn, dun, _ = doc_bang(p, ng.get("trang", ""), [ng["cot_ma"], ng["cot_gia_tri"]])
        ngu = bang_theo_ma(tdn, dun, {"ma_nv": ng["cot_ma"], "gt": ng["cot_gia_tri"]})
        for ma, d in ngu.items():
            if d["_trung"]:
                vd("CAO", f"Tệp nguồn có mã trùng: {ng['khoan']}", ma, None, "Các dòng: " + ", ".join(viet_so(x.get("gt")) for x in [d, *d["_trung"]]) + "; đang lấy dòng đầu", "Người giữ nguồn chốt dòng đúng")
        for ma, d in nv.items():
            trong = d.get(ng["truong"])
            theo = ngu.get(ma, {}).get("gt")
            if (trong or 0) == 0 and theo is None:
                continue
            doi_chieu.append({"khoan": ng["khoan"], "ma_nv": ma, "trong_bang": trong, "tinh_lai": theo,
                              "nguon": f"{Path(ng['tep']).name}" + (f" › {ng['trang']}" if ng.get("trang") else "")})
            if theo is None:
                vd("CAO", f"Khoản không có chứng từ nguồn: {ng['khoan']}", ma, trong, "Có trong bảng lương, không có trong tệp nguồn",
                   "Bổ sung chứng từ hoặc bỏ khoản; người có thẩm quyền quyết")
            elif theo_nguon and abs((trong or 0) - theo) > float(ng.get("sai_so", 0.001)):
                lech_nguon.setdefault(ma, []).append(f"{ng['khoan']}: bảng {viet_so(trong or 0)}, nguồn {viet_so(theo)}")
            elif not theo_nguon and abs((trong or 0) - theo) > SAI_SO:
                vd("CAO", f"Chênh với nguồn: {ng['khoan']}", ma, (trong or 0) - theo, f"Bảng {viet_so(trong or 0)}, nguồn {viet_so(theo)}",
                   "Sửa bảng lương theo nguồn đã xác nhận hoặc giải thích")
            if theo is not None:
                gt_nguon.setdefault(ma, {})[ng["truong"]] = theo
        for ma in set(ngu) - set(nv):
            vd("TRUNG BÌNH", f"Có trong nguồn nhưng không có trong bảng lương: {ng['khoan']}", ma, ngu[ma].get("gt"),
               "Thiếu dòng lương", "Kiểm danh sách nhân sự kỳ (DL12)")
    if not ch.get("nguon"):
        vd("CAO", "Chưa đối chiếu tệp nguồn nào", "", None, "Cấu hình chưa khai tệp công, KPI hay khoản nào có chứng từ", "Khai mục nguon rồi chạy lại; chưa trình duyệt chi")
    if tt not in ch.get("so_sanh", {}).values():
        vd("CAO", "Chưa tính lại số thực nhận", "", None, "Cấu hình chưa có cặp so_sanh cho thực nhận", "Khai công thức và so_sanh rồi chạy lại")
    # tính lại độc lập
    tinh, so_sanh = {}, ch.get("so_sanh", {})

    def tinh_het(dau_vao: dict) -> tuple[dict, list]:
        bien, hong = {k: v for k, v in dau_vao.items() if not k.startswith("_") and k != "ma_nv"}, []
        for ten, bt in ch.get("cong_thuc", {}).items():
            bien[ten], thieu = tinh_bieu_thuc(bt, bien)
            if thieu:
                hong.append((ten, thieu))
        return bien, hong

    for ma, d in nv.items():
        theo_bang, hong = tinh_het(d)
        bien, hong = tinh_het({**d, **gt_nguon.get(ma, {})}) if theo_nguon else (theo_bang, hong)
        for ten, thieu in hong:
            vd("TRUNG BÌNH", f"Không tính lại được {ten}", ma, None, f"Thiếu: {', '.join(thieu)}", "Bổ sung dữ liệu đầu vào")
        tinh[ma] = bien
        lech, trong_bang_sai = {}, []
        for t_tinh, t_bang in so_sanh.items():
            a, b = d.get(t_bang), bien.get(t_tinh)
            doi_chieu.append({"khoan": f"{t_bang} (tính lại: {t_tinh})", "ma_nv": ma, "trong_bang": a, "tinh_lai": b,
                              "nguon": f"Công thức cấu hình: {ch['cong_thuc'].get(t_tinh, t_tinh)}" + ("; đầu vào theo tệp nguồn" if theo_nguon else "")})
            if a is not None and b is not None and abs(a - b) > SAI_SO:
                lech[t_bang] = (a, b)
            c = theo_bang.get(t_tinh)
            if t_bang != tt and a is not None and c is not None and abs(a - c) > SAI_SO:
                trong_bang_sai.append(f"{bl['cot'].get(t_bang, t_bang)}: bảng {viet_so(a)}, đúng công thức {viet_so(c)}")
        if theo_nguon and tt in lech:  # một người chênh thực nhận: một dòng, đủ nguyên nhân
            a, b = lech[tt]
            ly_do = lech_nguon.pop(ma, []) + trong_bang_sai or ["Số thực nhận trên bảng không theo công thức (gõ tay hoặc công thức khác)"]
            vd("CAO", f"Chênh khi tính lại: {bl['cot'].get(tt, tt)}", ma, a - b, f"Bảng {viet_so(a)}, tính lại {viet_so(b)}. " + "; ".join(ly_do),
               "Người lập bảng sửa theo nguồn đã khoá hoặc khôi phục công thức; không tự sửa bảng lương")
        else:
            for t_bang, (a, b) in lech.items():
                vd("CAO", f"Chênh khi tính lại: {t_bang}", ma, a - b, f"Bảng {viet_so(a)}, tính lại {viet_so(b)}",
                   "Tìm nguyên nhân (công, công thức, nhập tay); không tự sửa bảng lương")
    for ma, ds_lech in lech_nguon.items():  # khác nguồn nhưng chưa làm đổi thực nhận
        vd("CAO", "Chênh với nguồn, chưa làm đổi thực nhận", ma, 0, "; ".join(ds_lech), "Sửa bảng lương theo nguồn đã xác nhận hoặc giải thích")
    # khoản phạt: soi mọi cột của bảng, kể cả cột chưa khai trong cấu hình; bỏ cột đếm số lần, số phút
    tu_phat = {t.lower() for t in ch.get("tu_khoa_phat", [])} | {"phạt", "đi muộn", "về sớm", "vi phạm"}
    for i, ten_cot in enumerate(td):
        if any(t in str(ten_cot).lower() for t in tu_phat):
            co = [(str(r[i_ma]).strip(), so(r[i])) for r in du if r[i_ma] not in (None, "") and abs(so(r[i]) or 0) >= 1000]
            if co:
                ten_vd = "Khoản phạt tiền trong lương" if "phạt" in str(ten_cot).lower() else "Khoản trừ nghi là phạt tiền"
                vd("CAO", f"{ten_vd} (cột {ten_cot})", ", ".join(dict.fromkeys(m for m, _ in co)), sum(v for _, v in co),
                   "; ".join(f"{m}: {viet_so(v)}" for m, v in co[:20]), "Không trừ phạt vào lương; đối chiếu DL06 › DK-BLLD-127 và quyết định của Giám đốc")
    # kỳ trước
    kt, truoc = ch.get("ky_truoc"), None
    if kt and Path(goc / kt["tep"]).exists():
        cot_kt = kt.get("cot") or bl["cot"]
        tdk, duk, _ = doc_bang(str((goc / kt["tep"]).resolve()), kt.get("trang", ""), list(cot_kt.values()))
        if bl.get("cot_phap_nhan") in tdk:  # kỳ này đã tách theo pháp nhân thì kỳ trước cũng tách
            i_pn = tdk.index(bl["cot_phap_nhan"])
            duk = [r for r in duk if str(r[i_pn]).strip() == str(muon)]
        truoc = bang_theo_ma(tdk, duk, cot_kt)
        ng = float(ch.get("nguong_bien_dong", 0.2))
        for ma in sorted(set(nv) - set(truoc)):
            vd("THẤP", "Người mới so với kỳ trước", ma, nv[ma].get(tt), "Có kỳ này, không có kỳ trước", "Đối chiếu quyết định tiếp nhận, HĐ")
        for ma in sorted(set(truoc) - set(nv)):
            vd("THẤP", "Người không còn so với kỳ trước", ma, None, "Có kỳ trước, không có kỳ này", "Đối chiếu quyết định nghỉ việc, thanh toán cuối")
        for ma in sorted(set(nv) & set(truoc)):
            a, b = nv[ma].get(tt), truoc[ma].get(tt)
            if a and b and abs(a - b) / b > ng:
                vd("TRUNG BÌNH", "Biến động thực nhận lớn so với kỳ trước", ma, a - b, f"{(a - b) / b:+.0%}", "Ghi lý do (công, thưởng, điều chỉnh lương)")
    elif kt:
        vd("THẤP", "Thiếu bảng lương kỳ trước", "", None, kt["tep"], "Không so được biến động")
    # công thức
    ct = soi_cong_thuc(tep, bl.get("trang", ""), h, len(du) + len(khac), bl["cot"].get("ma_nv", ""))
    for x in ct:
        muc = "CAO" if x["loai"] in ("Ô lỗi", "Tham chiếu hỏng", "Tổng không phủ hết các dòng") else "TRUNG BÌNH"
        if x["loai"] != "KHÔNG KIỂM ĐƯỢC":
            vd(muc, f"Công thức: {x['loai']}", x.get("ma_nv", ""), None, f"{x['o']}: {x['noi_dung']}", "Sửa ở công cụ lập lương; Skill này không sửa")
    tong_hien = sum(d.get(tt) or 0 for d in nv.values()) + sum(x.get(tt) or 0 for d in nv.values() for x in d["_trung"]) + sum(map(tien, khong_ma))
    tong_de_nghi, de_nghi = 0.0, {}
    for ma, d in nv.items():
        b = tinh[ma].get(next((k for k, v in ch.get("so_sanh", {}).items() if v == tt), "_"), None)
        de_nghi[ma] = b if b is not None else (d.get(tt) or 0)
        tong_de_nghi += de_nghi[ma]
    chenh_ky = tach_chenh_ky(ch, nv, truoc, tinh, de_nghi, tinh_het, tt, tong_hien) if truoc is not None else None
    # người thuộc pháp nhân khác theo hồ sơ nhân sự (bảng lương không có cột pháp nhân)
    tach, kp = [], ch.get("kiem_phap_nhan")
    if kp:
        p = str((goc / kp["tep"]).resolve())
        if not Path(p).exists():
            vd("CAO", "Thiếu tệp pháp nhân theo mã nhân sự", "", None, kp["tep"], "Lấy cột mã và pháp nhân của DL12 rồi chạy lại")
        else:
            tdp, dup, _ = doc_bang(p, kp.get("trang", ""), [kp["cot_ma"], kp["cot_gia_tri"]])
            i, j = tdp.index(kp["cot_ma"]), tdp.index(kp["cot_gia_tri"])
            pn = {str(r[i]).strip(): str(r[j]).strip() for r in dup if r[i] not in (None, "") and r[j] not in (None, "")}
            muon = str(kp.get("gia_tri", {}).get(ch["phap_nhan"], ch["phap_nhan"])).strip()
            nhom: dict[str, list] = {}
            for ma in nv:
                nhom.setdefault(pn.get(ma, "chưa có trong hồ sơ nhân sự"), []).append(ma)
            for ten, ds_ma in sorted(nhom.items(), key=lambda x: x[0] != muon):
                tong_n = sum(nv[m].get(tt) or 0 for m in ds_ma)
                tach.append({"phap_nhan": ten, "so_nguoi": len(ds_ma), "tong_bang": round(tong_n), "tong_tinh_lai": round(sum(de_nghi[m] for m in ds_ma))})
                if ten != muon:
                    vd("CAO", "Người trong bảng không thuộc pháp nhân này theo hồ sơ nhân sự", ", ".join(ds_ma), tong_n,
                       f"Hồ sơ nhân sự ghi: {ten}. {len(ds_ma)} người, số tiền là tổng thực nhận trên bảng",
                       "HCNS xác minh; tách sang bảng của công ty kia hoặc đưa văn bản cho phép chi hộ")
    for x in ch.get("dau_vao_chua_khoa", []):
        vd("CAO", "Đầu vào chưa khoá", "", None, str(x), "Khoá đầu vào, đủ chữ ký rồi đối soát lại")
    for x in ch.get("van_de_them", []):
        if x.get("muc") not in MUC or not x.get("van_de"):
            raise SystemExit(f"van_de_them cần 'muc' thuộc {MUC} và 'van_de': {x}")
        vd(x["muc"], x["van_de"], x.get("ma_nv", ""), x.get("anh_huong"), x.get("phat_hien", ""), x.get("khuyen_nghi", ""))
    dem = Counter(v["muc"] for v in van_de)
    ket = ("CHƯA TRÌNH DUYỆT CHI" if dem["CAO"] else ("TRÌNH DUYỆT ĐƯỢC SAU KHI GIẢI THÍCH" if dem["TRUNG BÌNH"] else "KHỚP – TRÌNH DUYỆT CHI"))
    return {"phap_nhan": ch["phap_nhan"], "ky": ch["ky"], "so_nguoi": len(nv), "tong_hien_tai": round(tong_hien),
            "tong_de_nghi_chi": round(tong_de_nghi), "chenh_lech": round(tong_hien - tong_de_nghi), "ket_luan": ket,
            "dem_van_de": dict(dem), "van_de": van_de, "doi_chieu": doi_chieu, "cong_thuc": ct,
            "chenh_ky": chenh_ky, "tach_phap_nhan": tach, "ghi_chu": [str(x) for x in ch.get("ghi_chu", [])], "theo_nguon": theo_nguon}


# ---------- ghi Excel ----------
def ghi_excel(kq: dict, ra: Path) -> None:
    wb = openpyxl.Workbook()
    dam, nen = Font(bold=True), PatternFill("solid", fgColor="DDEBF7")

    def tieu_de(ws, cot):
        ws.append(cot)
        for c in ws[ws.max_row]:
            c.font, c.fill = dam, nen
        ws.freeze_panes = f"A{ws.max_row + 1}"  # không gọi ws.cell(): sẽ tạo ô rỗng làm lệch dòng ghi

    ws = wb.active
    ws.title = "TONG_QUAN"
    ws.append([f"ĐỐI SOÁT BẢNG LƯƠNG {kq['ky']} – {kq['phap_nhan']} – NHÁP (mức mật M3)"])
    ws["A1"].font = Font(bold=True, size=13)
    ws.append(["Kết luận", kq["ket_luan"]])
    ws.append(["Số người đối soát", kq["so_nguoi"]])
    ws.append(["Tổng thực nhận hiện tại (đ)", kq["tong_hien_tai"]])
    ws.append(["Tổng tính lại (đ)", kq["tong_de_nghi_chi"]])
    ws.append(["Chênh lệch (đ)", "=B4-B5"])
    ws.append(["Vấn đề mức CAO", '=COUNTIF(VAN_DE!A:A,"CAO")'])
    ws.append(["Vấn đề mức TRUNG BÌNH", '=COUNTIF(VAN_DE!A:A,"TRUNG BÌNH")'])
    ws.append(["Vấn đề mức THẤP", '=COUNTIF(VAN_DE!A:A,"THẤP")'])
    ws.append(["Dòng đối chiếu CHÊNH", '=COUNTIF(DOI_CHIEU!F:F,"CHÊNH")'])
    ws.append(["Ghi chú", "Skill đối soát không sửa bảng lương. Mọi khoản chênh, thiếu chứng từ do người có thẩm quyền quyết."])
    if kq["ket_luan"].startswith("CHƯA"):
        ws.append(["Lưu ý", "'Tổng tính lại' chưa phải số đề nghị chi: còn khoản phải quyết riêng (thiếu chứng từ, khoản trừ trái luật, người của pháp nhân khác), xem VAN_DE."])
    if kq.get("theo_nguon"):
        ws.append(["Cơ sở tính lại", "Công, KPI, người phụ thuộc và các khoản có khai nguồn lấy theo tệp nguồn; khoản khác lấy theo bảng lương."])
    for x in kq.get("ghi_chu", []):
        ws.append(["Ghi chú", x])
    if kq.get("tach_phap_nhan"):
        ws.append([])
        ws.append(["Pháp nhân theo hồ sơ nhân sự", "Số người", "Tổng thực nhận trên bảng (đ)", "Tổng tính lại (đ)"])
        for c in ws[ws.max_row]:
            c.font, c.fill = dam, nen
        for x in kq["tach_phap_nhan"]:
            ws.append([x["phap_nhan"], x["so_nguoi"], x["tong_bang"], x["tong_tinh_lai"]])
            for c in (3, 4):
                ws.cell(ws.max_row, c).number_format = "#,##0"
        ws.column_dimensions["C"].width, ws.column_dimensions["D"].width = 30, 22
        if len(kq["tach_phap_nhan"]) > 1:
            ws.append(["Lưu ý", "Tổng tính lại còn gồm người hồ sơ ghi thuộc pháp nhân khác hoặc chưa rõ, nên chưa phải số đề nghị chi."])
    ck = kq.get("chenh_ky")
    if ck:
        ws.append([])
        ws.append(["Vì sao tổng khác kỳ trước", "Số người có thay đổi", "Ảnh hưởng tới tổng thực nhận (đ)", "Chi tiết"])
        for c in ws[ws.max_row]:
            c.font, c.fill = dam, nen
        dau = ws.max_row + 1
        for x in ck["dong"]:
            ws.append([x["nhom"], x["so_nguoi"] or "", x["so_tien"], x["chi_tiet"]])
        ws.append(["Cộng các dòng", "", f"=SUM(C{dau}:C{ws.max_row})", f"Tổng kỳ này {viet_so(ck['tong_ky_nay'])} trừ kỳ trước {viet_so(ck['tong_ky_truoc'])} = {viet_so(ck['chenh'])}"])
        for r in range(dau, ws.max_row + 1):
            ws.cell(r, 3).number_format = "#,##0"
            ws.cell(r, 4).alignment = Alignment(wrap_text=True, vertical="top")
        for ten, chu in ck["cot_dau_vao_doi"].items():
            ws.append([f"Cột {ten}", chu])
        ws.column_dimensions["C"].width, ws.column_dimensions["D"].width = 30, 60
    ws.column_dimensions["A"].width, ws.column_dimensions["B"].width = 38, 60
    for r in range(4, 7):
        ws.cell(r, 2).number_format = "#,##0"

    ws = wb.create_sheet("VAN_DE")
    tieu_de(ws, ["Mức", "Vấn đề", "Mã NV", "Ảnh hưởng (đ)", "Phát hiện", "Khuyến nghị", "Trạng thái xử lý"])
    thu = {"CAO": 0, "TRUNG BÌNH": 1, "THẤP": 2}
    for v in sorted(kq["van_de"], key=lambda x: thu[x["muc"]]):
        ws.append([v["muc"], v["van_de"], v["ma_nv"] or CA_BANG, "chưa tính" if v["anh_huong"] is None else round(v["anh_huong"]),
                   v["phat_hien"], v["khuyen_nghi"], v["trang_thai"]])
        ws.cell(ws.max_row, 4).number_format = "#,##0"
    ws = wb.create_sheet("DOI_CHIEU")
    tieu_de(ws, ["Khoản", "Mã NV", "Trong bảng lương", "Tính lại / theo nguồn", "Chênh lệch", "Trạng thái", "Nguồn"])
    for d in kq["doi_chieu"]:
        r = ws.max_row + 1
        ws.append([d["khoan"], d["ma_nv"], d["trong_bang"], d["tinh_lai"], f"=IF(OR(C{r}=\"\",D{r}=\"\"),\"\",C{r}-D{r})",
                   f"=IF(D{r}=\"\",\"THIẾU NGUỒN\",IF(ABS(C{r}-D{r})<=1,\"KHỚP\",\"CHÊNH\"))", d["nguon"]])
        for c in (3, 4, 5):
            ws.cell(r, c).number_format = "#,##0"
    ws = wb.create_sheet("KIEM_TRA_CONG_THUC")
    tieu_de(ws, ["Ô", "Cột", "Loại", "Công thức / giá trị", "Công thức phổ biến của cột", "Ghi chú"])
    for x in kq["cong_thuc"]:
        ws.append([x["o"], x["cot"], x["loai"], "'" + str(x["noi_dung"]) if str(x["noi_dung"]).startswith("=") else x["noi_dung"],
                   "'" + x["pho_bien"] if x["pho_bien"].startswith("=") else x["pho_bien"], f"Dòng của {x['ma_nv']}" if x.get("ma_nv") else ""])
    if not kq["cong_thuc"]:
        ws.append(["", "", "Không phát hiện", "", "", ""])
    rong = {"VAN_DE": [12, 38, 26, 16, 60, 46, 16], "DOI_CHIEU": [34, 14, 18, 20, 16, 14, 60], "KIEM_TRA_CONG_THUC": [10, 8, 32, 30, 34, 22]}
    for w in wb.worksheets[1:]:
        for i, r in enumerate(rong[w.title], 1):
            w.column_dimensions[get_column_letter(i)].width = r
        for hang in w.iter_rows(min_row=1, max_row=w.max_row):
            for c in hang:
                c.alignment = Alignment(wrap_text=True, vertical="top")
    for c in wb["TONG_QUAN"]["B"]:
        c.alignment = Alignment(wrap_text=True, vertical="top", horizontal="left")
    ra.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(ra))


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--cau-hinh", required=True)
    ap.add_argument("--ra", required=True)
    a = ap.parse_args(argv)
    p = Path(a.cau_hinh)
    ch = json.loads(p.read_text(encoding="utf-8"))
    kq = doi_soat(ch, p.parent)
    ghi_excel(kq, Path(a.ra))
    tom = {k: kq[k] for k in ("ket_luan", "phap_nhan", "ky", "so_nguoi", "tong_hien_tai", "tong_de_nghi_chi", "chenh_lech", "dem_van_de")}
    tom["van_de_cao"] = [f"{v['van_de']} {v['ma_nv']}".strip() + (f": {viet_so(v['anh_huong'])} đ" if v["anh_huong"] else "") for v in kq["van_de"] if v["muc"] == "CAO"][:20]
    tom["tach_phap_nhan"] = kq["tach_phap_nhan"]
    tom["chenh_ky"] = kq["chenh_ky"]
    tom["tep"] = str(a.ra)
    print(json.dumps(tom, ensure_ascii=False, indent=1))
    return 2 if kq["dem_van_de"].get("CAO") else (1 if kq["van_de"] else 0)


if __name__ == "__main__":
    sys.exit(main())
