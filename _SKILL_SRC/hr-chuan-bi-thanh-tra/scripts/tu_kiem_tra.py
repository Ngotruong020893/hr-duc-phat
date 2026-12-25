"""Skill 42 hr-chuan-bi-thanh-tra: chấm phiếu tự kiểm tra tuân thủ (BM02-TT) của MỘT pháp nhân, xếp chỗ thiếu theo rủi ro,
lập bảng kê 14 nhóm hồ sơ và dòng đề xuất cập nhật ma trận DL29.

Lệnh:
  muc   --phieu <BM02-TT .xlsx|.csv>                     liệt kê các mục phải chấm (đếm số dòng thật trong phiếu)
  cham  --phieu <BM02-TT> --ket-qua <kq.csv> --anh-xa <anh-xa-46-muc.csv> --phap-nhan MAY|BAOBI --ngay dd/mm/yyyy
        [--nhom <nhom-ho-so.csv>] [--dl29 <MA_TRAN.csv>] [--ra <phieu.xlsx>]
        kq.csv: TT, KET_QUA, BANG_CHUNG, GHI_NHAN, VIEC_PHAI_LAM, NGUOI, HAN
        anh-xa-46-muc.csv: TT, MUC_DL29, NHOM_HO_SO, SKILL_LO · nhom-ho-so.csv: NHOM_HO_SO, TEN_NHOM
Quy tắc: ĐẠT mà không có bằng chứng, hoặc bằng chứng mới là dự thảo, chưa ký, chỉ có lời nói → KHÔNG ĐẠT.
Không áp dụng phải có lý do. Mục trống là "Chưa kiểm", không tính là đạt. Có dấu hiệu lùi ngày → dừng (mã thoát 3).
Mã thoát: 0 mọi mục đã kiểm và đủ người, hạn; 1 còn thiếu; 2 có mục rủi ro Rất cao không đạt; 3 có dấu hiệu lùi ngày.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ngay_lam_viec import doc_ngay  # noqa: E402
from quet_han import doc_bang  # noqa: E402

THU_RR = {"Rất cao": 0, "Cao": 1, "Trung bình": 2, "Thấp": 3, "chưa xếp": 4}
CHUA_HIEU_LUC = re.compile(r"(dự thảo|duthao|bản nháp|\bnháp\b|chưa ký|chờ ký|chưa có chữ ký|không có chữ ký|bản mềm chưa|chưa đóng dấu|"
                           r"chưa ban hành|chưa đăng ký|mẫu trống|chưa điền)", re.I)
LOI_NOI = re.compile(r"^(theo lời|lời (chị|anh|hcns)|nói là|nhớ là|chắc là|hình như|có rồi|đã có|có)\W*$|^(theo lời|nói là|nhớ là|chắc là|hình như)", re.I)
LUI_NGAY = re.compile(r"(lùi ngày|ký lùi|ghi lùi|đề ngày cũ|ghi ngày cũ|hợp thức ho[áa])", re.I)


def doc_phieu(tep: str) -> list[dict]:
    p = Path(tep)
    if p.suffix.lower() == ".xlsx":
        import openpyxl
        rows = [["" if c is None else str(c).strip() for c in r]
                for r in openpyxl.load_workbook(p, data_only=True).worksheets[0].iter_rows(values_only=True)]
    else:
        with open(p, encoding="utf-8-sig", newline="") as f:
            rows = [[c.strip() for c in r] for r in csv.reader(f)]
    dau = next((i for i, r in enumerate(rows) if r and r[0].upper() == "TT"), None)
    if dau is None:
        raise SystemExit("LỖI: không thấy dòng tiêu đề có cột TT trong phiếu")
    cot = [c.lower() for c in rows[dau]]

    def vt(*ten):
        return next((i for i, c in enumerate(cot) if any(t in c for t in ten)), None)
    i_nhom, i_nd, i_bc = vt("nhóm"), vt("nội dung"), vt("bằng chứng")
    ra = []
    for r in rows[dau + 1:]:
        if r and re.fullmatch(r"\d+(\.0)?", r[0]):
            ra.append({"tt": int(float(r[0])), "nhom": r[i_nhom] if i_nhom is not None else "", "noi_dung": r[i_nd],
                       "bang_chung_can": r[i_bc] if i_bc is not None else ""})
    return ra


def chuan_kq(s: str) -> str:
    s = (s or "").strip().lower()
    if not s or "chưa kiểm" in s:
        return "Chưa kiểm"
    if "không áp dụng" in s:
        return "Không áp dụng"
    if "một phần" in s:
        return "Đạt một phần"
    if s.startswith(("không đạt", "chưa đạt", "ko đạt", "thiếu")):
        return "KHÔNG ĐẠT"
    if s.startswith("đạt"):
        return "ĐẠT"
    return "Chưa kiểm"


def rui_ro(muc_dl29: str, ma_tran: dict[str, str]) -> str:
    ds = [ma_tran[x.strip()] for x in re.split(r"[;,+]", muc_dl29 or "") if x.strip() in ma_tran]
    return min(ds, key=lambda x: THU_RR.get(x, 4)) if ds else "chưa xếp"


def cham(phieu: list[dict], kq: list[dict], anh_xa: list[dict], ma_tran: dict[str, str], hn: date) -> dict:
    theo_tt = {}
    trung_tt = []
    for r in kq:
        so = re.sub(r"\D", "", r.get("TT", ""))
        if so:
            if int(so) in theo_tt:
                trung_tt.append(int(so))
            theo_tt[int(so)] = r
    ax = {int(r["TT"]): r for r in anh_xa if r.get("TT", "").strip().isdigit()}
    dong, ha_muc, lui = [], [], []
    for m in phieu:
        r, a = theo_tt.get(m["tt"], {}), ax.get(m["tt"], {})
        ket, bc, gn = chuan_kq(r.get("KET_QUA", "")), r.get("BANG_CHUNG", "").strip(), r.get("GHI_NHAN", "").strip()
        if LUI_NGAY.search(" ".join((bc, gn, r.get("VIEC_PHAI_LAM", "")))):
            lui.append(m["tt"])
        ly_do = ""
        if ket in ("ĐẠT", "Đạt một phần"):
            if not bc:
                ly_do = "không có bằng chứng"
            elif CHUA_HIEU_LUC.search(bc + " " + gn):
                ly_do = "bằng chứng chưa có hiệu lực (dự thảo, chưa ký, chưa đăng ký)"
            elif LOI_NOI.search(bc):
                ly_do = "bằng chứng mới là lời nói"
            if ly_do:
                ha_muc.append({"tt": m["tt"], "tu": ket, "ly_do": ly_do})
                ket = "KHÔNG ĐẠT"
        elif ket == "Không áp dụng" and not gn:
            ket, ly_do = "Chưa kiểm", "ghi Không áp dụng nhưng chưa có lý do"
        han = doc_ngay(r.get("HAN", ""))
        dong.append({"tt": m["tt"], "nhom": m["nhom"], "noi_dung": m["noi_dung"], "ket_qua": ket, "bang_chung_can": m["bang_chung_can"],
                     "bang_chung": bc, "ghi_nhan": "; ".join(x for x in (gn, ly_do) if x), "viec": r.get("VIEC_PHAI_LAM", "").strip(),
                     "nguoi": r.get("NGUOI", "").strip(), "han": f"{han:%d/%m/%Y}" if han else "", "qua_han": bool(han and han < hn),
                     "rui_ro": rui_ro(a.get("MUC_DL29", ""), ma_tran), "muc_dl29": a.get("MUC_DL29", ""), "skill": a.get("SKILL_LO", ""),
                     "nhom_ho_so": a.get("NHOM_HO_SO", "")})
    dem = {k: sum(d["ket_qua"] == k for d in dong) for k in ("ĐẠT", "Đạt một phần", "KHÔNG ĐẠT", "Không áp dụng", "Chưa kiểm")}
    da_cham = len(dong) - dem["Không áp dụng"] - dem["Chưa kiểm"]
    thieu = sorted((d for d in dong if d["ket_qua"] in ("KHÔNG ĐẠT", "Đạt một phần")), key=lambda d: (THU_RR[d["rui_ro"]], d["tt"]))
    return {"tong": len(dong), "dem": dem, "ty_le_dat": round(dem["ĐẠT"] / da_cham, 3) if da_cham else None, "so_muc_da_cham": da_cham,
            "diem_tam": dem["Chưa kiểm"] > 0, "ha_muc": ha_muc, "lui_ngay": lui, "tt_trung": sorted(set(trung_tt)),
            "thieu_nguoi_han": [d["tt"] for d in thieu if not (d["nguoi"] and d["han"] and d["viec"])],
            "con_thieu": thieu, "dong": dong}


def bang_ke(kq: dict, nhom_ten: dict[str, str]) -> list[list]:
    """Mỗi nhóm hồ sơ một dòng. Mục chưa kiểm đứng riêng, không tính là thiếu; mục đạt một phần vẫn nêu bằng chứng đã có."""
    ra = []
    for so, ten in sorted(nhom_ten.items(), key=lambda x: int(x[0])):
        muc = [d for d in kq["dong"] if so in re.split(r"[;,+]\s*", d["nhom_ho_so"]) and d["ket_qua"] != "Không áp dụng"]
        loai = {k: [d for d in muc if d["ket_qua"] == k] for k in ("ĐẠT", "Đạt một phần", "KHÔNG ĐẠT", "Chưa kiểm")}
        co_trong_phieu = any(so in re.split(r"[;,+]\s*", d["nhom_ho_so"]) for d in kq["dong"])
        if not co_trong_phieu:
            tt = "Không có mục trong phiếu, rà theo BM01-TT"
        elif not muc:
            tt = "Không áp dụng"
        elif len(loai["ĐẠT"]) == len(muc):
            tt = "Đủ"
        else:
            tt = f"{len(muc)} mục: " + ", ".join(f"{len(loai[k])} {nhan}" for k, nhan in (
                ("ĐẠT", "đủ"), ("Đạt một phần", "một phần"), ("KHÔNG ĐẠT", "thiếu"), ("Chưa kiểm", "chưa kiểm")) if loai[k])
        ra.append([int(so), ten, tt, "; ".join(f"mục {d['tt']}: {d['bang_chung']}" for d in loai["ĐẠT"] + loai["Đạt một phần"] if d["bang_chung"]),
                   "; ".join(f"mục {d['tt']}: {d['bang_chung_can']}" for d in loai["Đạt một phần"] + loai["KHÔNG ĐẠT"]),
                   "; ".join(f"mục {d['tt']}: {d['bang_chung_can']}" for d in loai["Chưa kiểm"])])
    return ra


def cap_nhat_dl29(kq: dict, phap_nhan: str, ngay: str) -> list[list]:
    """Một dòng cho mỗi mục DL29. Nhiều mục phiếu cùng trỏ về một mục DL29 thì lấy kết quả xấu nhất, hạn sớm nhất."""
    xau = {"KHÔNG ĐẠT": 0, "Đạt một phần": 1, "ĐẠT": 2}
    gom: dict[int, list[dict]] = {}
    for d in kq["dong"]:
        if d["ket_qua"] in xau:
            for stt in (x.strip() for x in re.split(r"[;,+]", d["muc_dl29"]) if x.strip()):
                gom.setdefault(int(stt), []).append(d)
    ra = []
    for stt, ds in sorted(gom.items()):
        han = sorted((doc_ngay(d["han"]) for d in ds if d["han"]))
        ra.append([stt, ", ".join(str(d["tt"]) for d in ds), min((d["ket_qua"] for d in ds), key=xau.get),
                   ", ".join(dict.fromkeys(d["nguoi"] for d in ds if d["nguoi"])), f"{han[0]:%d/%m/%Y}" if han else "",
                   f"{phap_nhan}: " + "; ".join(f"mục {d['tt']} {d['ket_qua']}" + (f", {d['viec']}" if d["viec"] else "") for d in ds), f"{phap_nhan} {ngay}"])
    return ra


def ghi_excel(kq: dict, ra: Path, phap_nhan: str, ngay: str, nhom_ten: dict[str, str]) -> None:
    import openpyxl
    from openpyxl.styles import Alignment, Font, PatternFill
    wb = openpyxl.Workbook()
    dam, boc = Font(bold=True), Alignment(wrap_text=True, vertical="top")
    ws = wb.active
    ws.title = "PHIEU"
    ws.append([f"Phiếu tự kiểm tra tuân thủ – {phap_nhan} – ngày {ngay} – NHÁP, chờ Giám đốc duyệt"])
    ws.append(["TT", "Nhóm", "Nội dung kiểm tra", "Kết quả", "Bằng chứng phải có", "Bằng chứng đã có", "Ghi nhận", "Việc phải làm", "Người", "Hạn",
               "Rủi ro (DL29)", "Mục DL29", "Skill lo"])
    mau = {"ĐẠT": "C6EFCE", "KHÔNG ĐẠT": "FFC7CE", "Đạt một phần": "FFEB9C", "Chưa kiểm": "D9D9D9"}
    for d in kq["dong"]:
        ws.append([d["tt"], d["nhom"], d["noi_dung"], d["ket_qua"], d["bang_chung_can"], d["bang_chung"], d["ghi_nhan"], d["viec"], d["nguoi"],
                   d["han"], d["rui_ro"], d["muc_dl29"], d["skill"]])
        if d["ket_qua"] in mau:
            ws.cell(ws.max_row, 4).fill = PatternFill("solid", start_color=mau[d["ket_qua"]])
    cuoi = ws.max_row
    ws.append([])
    vung = f"$D$3:$D${cuoi}"
    ws.append(["", "Tổng số mục", "", f"=COUNTA($A$3:$A${cuoi})"])
    for ten in ("ĐẠT", "Đạt một phần", "KHÔNG ĐẠT", "Không áp dụng", "Chưa kiểm"):
        ws.append(["", ten, "", f'=COUNTIF({vung},"{ten}")'])
    k = ws.max_row
    ws.append(["", "Tỷ lệ đạt (không tính mục không áp dụng, chưa kiểm)", "", f'=IF(D{k-5}-D{k-1}-D{k}=0,"",D{k-4}/(D{k-5}-D{k-1}-D{k}))'])
    ws.cell(ws.max_row, 4).number_format = "0.0%"
    for cot, r in zip("ABCDEFGHIJKLM", (5, 22, 50, 14, 26, 34, 34, 34, 16, 12, 12, 10, 26)):
        ws.column_dimensions[cot].width = r
    w2 = wb.create_sheet("CON_THIEU")
    w2.append(["Thứ tự", "Rủi ro", "Mục", "Nội dung", "Thiếu gì", "Việc phải làm", "Người", "Hạn", "Skill lo"])
    for i, d in enumerate(kq["con_thieu"], 1):
        w2.append([i, d["rui_ro"], d["tt"], d["noi_dung"], d["ghi_nhan"] or d["bang_chung_can"], d["viec"], d["nguoi"], d["han"], d["skill"]])
    for cot, r in zip("ABCDEFGHI", (8, 12, 6, 50, 36, 36, 16, 12, 26)):
        w2.column_dimensions[cot].width = r
    w3 = wb.create_sheet("BANG_KE_14_NHOM")
    w3.append(["Nhóm", "Tên nhóm hồ sơ (BM01-TT)", "Tình trạng", "Bằng chứng đã có", "Còn thiếu", "Chưa kiểm"])
    for r in bang_ke(kq, nhom_ten):
        w3.append(r)
    for cot, r in zip("ABCDEF", (7, 34, 34, 60, 60, 60)):
        w3.column_dimensions[cot].width = r
    w4 = wb.create_sheet("CAP_NHAT_DL29")
    w4.append(["STT (DL29)", "Mục phiếu", "▼ Tiến độ", "▼ Người thực hiện", "▼ Hạn hoàn thành", "▼ Ghi chú", "▼ Buổi cập nhật"])
    for r in cap_nhat_dl29(kq, phap_nhan, ngay):
        w4.append(r)
    for cot, r in zip("ABCDEFG", (11, 10, 16, 18, 16, 50, 18)):
        w4.column_dimensions[cot].width = r
    for w in wb:
        dau = 2 if w.title == "PHIEU" else 1
        for c in w[dau]:
            c.font = dam
        for hang in w.iter_rows(min_row=dau):
            for c in hang:
                c.alignment = boc
        w.freeze_panes = f"A{dau + 1}"
    ws["A1"].font = Font(bold=True, size=13)
    ra.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(ra))


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("lenh", choices=["muc", "cham"])
    ap.add_argument("--phieu", required=True)
    for k in ("ket_qua", "anh_xa", "nhom", "dl29", "ngay", "ra"):
        ap.add_argument("--" + k.replace("_", "-"), default="")
    ap.add_argument("--phap-nhan", default="", choices=["", "MAY", "BAOBI"])
    a = ap.parse_args(argv)
    phieu = doc_phieu(a.phieu)
    if a.lenh == "muc":
        print(json.dumps({"so_muc": len(phieu), "muc": phieu}, ensure_ascii=False, indent=1))
        return 0
    if not a.phap_nhan:
        raise SystemExit("LỖI: phiếu phải tách riêng từng pháp nhân, ghi --phap-nhan MAY hoặc BAOBI")
    hn = doc_ngay(a.ngay) or date.today()
    anh_xa = doc_bang(a.anh_xa) if a.anh_xa else []
    ma_tran = {r.get("STT", ""): r.get("Mức rủi ro", "") for r in doc_bang(a.dl29)} if a.dl29 and Path(a.dl29).exists() else {}
    kq = cham(phieu, doc_bang(a.ket_qua), anh_xa, ma_tran, hn)
    nhom_ten = {r["NHOM_HO_SO"]: r["TEN_NHOM"] for r in doc_bang(a.nhom)} if a.nhom else {}
    if a.ra and not kq["lui_ngay"]:
        ghi_excel(kq, Path(a.ra), a.phap_nhan, f"{hn:%d/%m/%Y}", nhom_ten)
        kq["excel"] = a.ra
    if not ma_tran:
        kq["luu_y"] = "Chưa đọc được DL29: chưa xếp được mức rủi ro"
    gon = {k: v for k, v in kq.items() if k not in ("dong", "con_thieu")}
    gon["con_thieu"] = [{k: d[k] for k in ("tt", "rui_ro", "noi_dung", "ghi_nhan", "viec", "nguoi", "han", "skill")} for d in kq["con_thieu"]]
    gon["chua_kiem"] = [d["tt"] for d in kq["dong"] if d["ket_qua"] == "Chưa kiểm"]
    print(json.dumps(gon, ensure_ascii=False, indent=1))
    if kq["lui_ngay"]:
        return 3
    if any(d["rui_ro"] == "Rất cao" for d in kq["con_thieu"]):
        return 2
    return 1 if kq["con_thieu"] or gon["chua_kiem"] else 0


if __name__ == "__main__":
    sys.exit(main())
