"""Skill 15 hr-sang-loc-ung-vien: kiểm bảng chấm CV do AI lập, xếp 5 nhóm gọi, xuất Excel.

Không chấm thay người đọc CV. Việc của script:
1. Kiểm mỗi điểm > 0 có câu trích, và câu trích CÓ THẬT trong CV (so khớp sau khi chuẩn hoá khoảng trắng, hoa thường).
2. Kiểm điểm không vượt tối đa; tổng tối đa của phiếu = 100.
3. Kiểm lý do, ghi chú, câu cần hỏi không chứa tiêu chí phân biệt đối xử (tu_cam.py).
4. Xếp nhóm theo ngưỡng của phiếu chấm (lấy từ DL11, truyền vào, không đặt sẵn trong script).
5. Ghi Excel: DANH_SACH, CHI_TIET, TOM_TAT, KIEM_TRA.

Dùng: python xep_nhom_cv.py <bang_cham.json> <thu_muc_cv> <ra.xlsx>
Mã thoát: 0 đạt; 2 có lỗi phải sửa (xem sheet KIEM_TRA hoặc stdout).
Cấu trúc JSON: xem references/dinh-dang-bang-cham.md của Skill 15.
"""
from __future__ import annotations

import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tu_cam import quet  # noqa: E402

NHOM = ["Gọi sơ vấn", "Xác minh trước", "Đề nghị bổ sung", "HR xem xét", "Chưa phù hợp"]
KO_HOP_LE = {"Đáp ứng", "Chưa đáp ứng", "Chưa xác định"}


def chuan(s: str) -> str:
    s = unicodedata.normalize("NFC", s or "").lower()
    s = re.sub(r"[“”\"'‘’`]", "", s)
    return re.sub(r"\s+", " ", s).strip()


def doc_cv(thu_muc: Path, ten: str) -> str:
    p = thu_muc / ten
    if not p.exists():
        return ""
    if p.suffix.lower() == ".docx":
        import docx
        d = docx.Document(str(p))
        return "\n".join(x.text for x in d.paragraphs) + "\n" + "\n".join(
            c.text for t in d.tables for r in t.rows for c in r.cells)
    if p.suffix.lower() == ".pdf":
        from pypdf import PdfReader
        return "\n".join((pg.extract_text() or "") for pg in PdfReader(str(p)).pages)
    return p.read_text(encoding="utf-8", errors="replace")


def xep(uv: dict, lo: float, hi: float, nguong: dict) -> tuple[str, str]:
    """lo = tổng điểm đã chấm được; hi = lo + điểm tối đa của các tiêu chí 'chưa rõ' (CV thiếu thông tin).
    Nhóm theo đặc tả Skill 15 mục 3.2: 1 Gọi sơ vấn, 2 Xác minh trước, 3 Đề nghị bổ sung,
    4 HR xem xét (thiếu điều kiện tối thiểu), 5 Chưa phù hợp. Ngưỡng lấy từ phiếu chấm (DL11)."""
    ko = {k.get("ma"): k.get("ket_qua") for k in uv.get("ko", [])}
    tam = " (tạm thời, cần làm rõ: phần CV chưa rõ đủ làm đổi nhóm)" if hi > lo else ""
    if any(v == "Chưa đáp ứng" for v in ko.values()):
        ds = ", ".join(k for k, v in ko.items() if v == "Chưa đáp ứng")
        return "HR xem xét", f"Chưa đáp ứng điều kiện tối thiểu {ds} (có bằng chứng trong CV); HCNS quyết, AI không tự loại"
    chua_xd = [k for k, v in ko.items() if v == "Chưa xác định"]
    if lo >= nguong["can_nhac"]:
        muc = "ưu tiên" if lo >= nguong["goi"] else "cân nhắc tích cực"
        if chua_xd:
            return "Xác minh trước", f"Điểm {lo:g} ({muc}) nhưng CV chưa cho thấy {', '.join(chua_xd)}"
        return "Gọi sơ vấn", f"Điểm {lo:g} ({muc}), đáp ứng điều kiện tối thiểu"
    if hi >= nguong["can_nhac"]:
        return "Đề nghị bổ sung", f"Điểm đã chấm {lo:g}, có thể tới {hi:g} nếu CV bổ sung phần chưa rõ; không loại vì CV sơ sài"
    if hi >= nguong["du_phong"]:
        return "Chưa phù hợp", f"Điểm {lo:g}–{hi:g}: khoảng dự phòng {nguong['du_phong']}–{nguong['can_nhac'] - 1}, lưu dự phòng{tam}"
    return "Chưa phù hợp", f"Điểm {lo:g} < {nguong['du_phong']} theo phiếu chấm{tam}"


def chay(bang: dict, thu_muc: Path) -> tuple[list, list, list]:
    loi, ds, chi_tiet = [], [], []
    tc = {int(t["stt"]): t for t in bang["tieu_chi"]}
    tong_toi_da = sum(float(t["toi_da"]) for t in tc.values())
    if abs(tong_toi_da - 100) > 0.01:
        loi.append(f"Phiếu chấm: tổng tối đa {tong_toi_da:g}, phải bằng 100")
    nguong = bang["nguong"]
    if not (nguong["goi"] > nguong["can_nhac"] > nguong["du_phong"] > 0):
        loi.append("Ngưỡng phải giảm dần: goi > can_nhac > du_phong")
    for uv in bang["ung_vien"]:
        ma = uv["ma_uv"]
        cv = chuan(doc_cv(thu_muc, uv["tep_cv"]))
        if not cv:
            loi.append(f"{ma}: không đọc được CV '{uv['tep_cv']}'")
        tong = 0.0
        chua_ro = 0.0
        da_cham = set()
        for d in uv.get("diem", []):
            stt = int(d["stt"])
            da_cham.add(stt)
            if stt not in tc:
                loi.append(f"{ma}: tiêu chí {stt} không có trong phiếu")
                continue
            toi_da = float(tc[stt]["toi_da"])
            if d.get("diem") is None:
                # CV thiếu thông tin: ghi 'chưa rõ', đưa vào câu hỏi, không cho 0 điểm (đặc tả 2.3)
                if not d.get("thieu_thong_tin"):
                    loi.append(f"{ma} tiêu chí {stt}: để trống điểm thì phải đánh dấu thieu_thong_tin")
                chua_ro += toi_da
                chi_tiet.append({"MA_UV": ma, "STT": stt, "TIEU_CHI": tc[stt]["ten"], "TOI_DA": toi_da, "DIEM": "chưa rõ",
                                 "TRICH_CV": "", "TRICH_CO_TRONG_CV": "–", "THIEU_THONG_TIN": "CÓ", "NHAN_XET": d.get("ly_do", "")})
                continue
            diem = float(d["diem"])
            if diem < 0 or diem > toi_da:
                loi.append(f"{ma} tiêu chí {stt}: điểm {diem:g} ngoài 0–{toi_da:g}")
            trich = d.get("trich", "") or ""
            co_that = bool(trich) and chuan(trich) in cv
            if diem > 0 and not trich:
                loi.append(f"{ma} tiêu chí {stt}: có điểm nhưng không có câu trích từ CV")
            elif trich and not co_that:
                loi.append(f"{ma} tiêu chí {stt}: câu trích không có trong CV: '{trich[:60]}'")
            tong += diem
            chi_tiet.append({"MA_UV": ma, "STT": stt, "TIEU_CHI": tc[stt]["ten"], "TOI_DA": toi_da, "DIEM": diem,
                             "TRICH_CV": trich, "TRICH_CO_TRONG_CV": "CÓ" if co_that else ("–" if not trich else "KHÔNG"),
                             "THIEU_THONG_TIN": "CÓ" if d.get("thieu_thong_tin") else "", "NHAN_XET": d.get("ly_do", "")})
        thieu_tc = sorted(set(tc) - da_cham)
        if thieu_tc:
            loi.append(f"{ma}: chưa chấm tiêu chí {thieu_tc}")
        for k in uv.get("ko", []):
            if k.get("ket_qua") not in KO_HOP_LE:
                loi.append(f"{ma} {k.get('ma')}: kết quả phải là Đáp ứng / Chưa đáp ứng / Chưa xác định")
            if k.get("ket_qua") == "Chưa đáp ứng" and not k.get("trich"):
                loi.append(f"{ma} {k.get('ma')}: 'Chưa đáp ứng' phải có câu trích làm bằng chứng; không có bằng chứng thì ghi 'Chưa xác định'")
            if k.get("trich") and chuan(k["trich"]) not in cv:
                loi.append(f"{ma} {k.get('ma')}: câu trích không có trong CV: '{k['trich'][:60]}'")
        if chua_ro and not uv.get("cau_can_hoi"):
            loi.append(f"{ma}: có tiêu chí 'chưa rõ' nhưng chưa có câu cần hỏi ở sơ vấn")
        nhom, ly_do_quy_tac = xep(uv, tong, tong + chua_ro, nguong)
        van_ban_ng = " ".join([uv.get("ghi_chu", "")] + uv.get("cau_can_hoi", []) + [d.get("ly_do", "") for d in uv.get("diem", [])])
        for p in quet(van_ban_ng):
            loi.append(f"{ma}: có cụm từ dấu hiệu phân biệt đối xử ({p['nhom']}): '{p['cum_tu']}' — bỏ khỏi lý do, câu hỏi")
        ds.append({"MA_UV": ma, "TEP_CV": uv["tep_cv"], "TONG_DIEM": round(tong, 1), "NHOM": nhom,
                   "LY_DO": ly_do_quy_tac + (f". {uv['ghi_chu']}" if uv.get("ghi_chu") else ""),
                   "DIEU_KIEN_TOI_THIEU": "; ".join(f"{k['ma']}: {k['ket_qua']}" for k in uv.get("ko", [])),
                   "CAU_CAN_HOI_SO_VAN": " | ".join(uv.get("cau_can_hoi", [])[:3])})
    ds.sort(key=lambda x: (NHOM.index(x["NHOM"]), -x["TONG_DIEM"]))
    return ds, chi_tiet, loi


def ghi(ra: Path, bang: dict, ds, chi_tiet, loi):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    wb = Workbook()
    ws = wb.active
    ws.title = "TOM_TAT"
    nhan = bang.get("nhan_trang_thai", "")
    dem = {n: sum(1 for x in ds if x["NHOM"] == n) for n in NHOM}
    for r in [["Vị trí", bang.get("ma_vt", "")], ["Pháp nhân", bang.get("phap_nhan", "")],
              ["Phiếu chấm", f"DL11 › TIEU_CHI_CV · trạng thái: {bang.get('trang_thai_phieu', '')} {nhan}"],
              ["Ngưỡng (từ phiếu)", json.dumps(bang["nguong"], ensure_ascii=False)],
              ["Số CV", len(ds)]] + [[f"Nhóm: {n}", dem[n]] for n in NHOM] + [
              ["Lỗi cần sửa", len(loi)], ["Người quyết", "HCNS chọn người gọi; AI chỉ đề xuất"],
              ["Cách hiểu điểm", "Điểm là cách sắp xếp bằng chứng có trong CV, không phải dự đoán người làm tốt"]]:
        ws.append(r)
    for ten, dl in (("DANH_SACH", ds), ("CHI_TIET", chi_tiet), ("KIEM_TRA", [{"STT": i + 1, "LOI": x} for i, x in enumerate(loi)] or [{"STT": "", "LOI": "Không có lỗi"}])):
        w = wb.create_sheet(ten)
        cot = list(dl[0].keys()) if dl else ["TRONG"]
        w.append(cot)
        for c in w[1]:
            c.font = Font(bold=True)
            c.fill = PatternFill("solid", fgColor="DDEBF7")
        for x in dl:
            w.append([x.get(k, "") for k in cot])
        for row in w.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
        for i in range(1, len(cot) + 1):
            w.column_dimensions[w.cell(1, i).column_letter].width = 22 if i > 1 else 14
    wb.save(str(ra))


def main(argv) -> int:
    if len(argv) != 3:
        raise SystemExit(__doc__)
    bang = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    ds, chi_tiet, loi = chay(bang, Path(argv[1]))
    ghi(Path(argv[2]), bang, ds, chi_tiet, loi)
    print(json.dumps({"danh_sach": ds, "loi": loi}, ensure_ascii=False, indent=1))
    return 2 if loi else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
