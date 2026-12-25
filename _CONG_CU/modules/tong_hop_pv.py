"""Skill 16 hr-to-chuc-phong-van: tổng hợp phiếu chấm năng lực sau phỏng vấn, đề xuất kết luận theo quy tắc của vị trí.

Quy tắc lấy từ DL11 (truyền vào JSON, không đặt sẵn): trọng số, mức cần, tính chất (Lõi / Ngưỡng loại / Đào tạo được),
điểm sàn và ngưỡng Chốt của vị trí. Script:
1. Tính điểm mỗi người chấm: tổng trọng số × mức ÷ 5.
2. Mức > 2 mà không có bằng chứng → lỗi ("không có bằng chứng thì không chấm trên 2").
3. Hai người chấm lệch từ 2 bậc trở lên ở một năng lực → phải thống nhất lại bằng bằng chứng.
4. Trên bản chốt (muc_chot): KO, Lõi dưới mức cần, Ngưỡng loại, điểm → Chốt / Cân nhắc / Loại (ĐỀ XUẤT; hội đồng quyết).

Dùng: python tong_hop_pv.py <phieu_pv.json> [ra.xlsx]
Mã thoát 0 đạt, 2 có lỗi phải xử lý. Cấu trúc JSON: references/dinh-dang-phieu-pv.md của Skill 16.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

MA_DON = re.compile(r"[A-Z0-9]+(?:-[A-Z0-9]+)+")  # VT32-2ED6666B, UV-202612-01, KT-01; tên người, tên tệp cv_1 không khớp


def canh_bao_ma(p: dict) -> list[str]:
    """Mã đơn và pháp nhân phải đi xuyên suốt từ danh sách gọi tới thư mời; thiếu thì nêu ra, không tự đặt."""
    cb = []
    if not MA_DON.fullmatch(str(p.get("ma_uv") or "")):
        cb.append(f"CHƯA NỐI MÃ: '{p.get('ma_uv') or 'trống'}' không phải mã đơn của danh sách gọi; nối theo danh sách gọi hoặc DL16 › UNG_VIEN, không nối được thì hỏi HCNS")
    if p.get("phap_nhan") not in ("MAY", "BAOBI"):
        cb.append(f"Pháp nhân '{p.get('phap_nhan') or 'trống'}' chưa rõ: lấy MAY hoặc BAOBI theo danh sách gọi của bước trước")
    return cb


def diem(nl: list[dict], muc: dict) -> float:
    return round(sum(float(n["trong_so"]) * int(muc[n["ma"]]) / 5 for n in nl if n["ma"] in muc), 1)


def ket_luan(p: dict, muc: dict) -> tuple[str, list[str]]:
    nl = p["nang_luc"]
    ly_do = []
    ko_vp = [k for k, v in p.get("ko_ket_qua", {}).items() if v == "Vi phạm"]
    loi_duoi = [n for n in nl if n["tinh_chat"] == "Lõi" and int(muc[n["ma"]]) < int(n["muc_can"])]
    nguong_loai = [n for n in nl if n["tinh_chat"] == "Ngưỡng loại" and int(muc[n["ma"]]) < int(n["muc_can"])]
    dao_tao = [n["ma"] for n in nl if n["tinh_chat"] == "Đào tạo được" and int(muc[n["ma"]]) < int(n["muc_can"])]
    d = diem(nl, muc)
    san, chot = float(p["diem_san"]), float(p["nguong_chot"])
    if ko_vp:
        ly_do.append("Vi phạm điều kiện loại " + ", ".join(ko_vp))
    if nguong_loai:
        ly_do.append("Năng lực ngưỡng loại dưới mức cần: " + ", ".join(n["ma"] for n in nguong_loai))
    if len(loi_duoi) >= 2:
        ly_do.append("Từ 2 năng lực Lõi dưới mức cần: " + ", ".join(n["ma"] for n in loi_duoi))
    if d < san:
        ly_do.append(f"Điểm {d:g} dưới mức sàn {san:g}")
    if ly_do:
        return "Loại", ly_do
    if dao_tao:
        ly_do.append("Ghi vào mục tiêu thử việc (đào tạo được, dưới mức cần): " + ", ".join(dao_tao))
    if not loi_duoi and d >= chot:
        return "Chốt", [f"Điểm {d:g} ≥ {chot:g}, mọi năng lực Lõi đạt mức cần"] + ly_do
    if len(loi_duoi) == 1:
        n = loi_duoi[0]
        thieu = int(n["muc_can"]) - int(muc[n["ma"]])
        if d >= chot and thieu == 1:
            return "Cân nhắc", [f"Điểm {d:g} ≥ {chot:g} nhưng {n['ma']} thấp hơn mức cần 1 bậc"] + ly_do
        if thieu >= 2:
            return "Hội đồng quyết", [f"{n['ma']} thấp hơn mức cần {thieu} bậc: quy tắc không nêu, không tự kết luận"] + ly_do
    if san <= d < chot:
        return "Cân nhắc", [f"Điểm {d:g} trong khoảng {san:g}–{chot - 1:g}"] + ly_do
    return "Hội đồng quyết", ["Không khớp quy tắc nào của vị trí"] + ly_do


def chay(p: dict) -> tuple[list, list, dict]:
    loi, bang = [], []
    nl = p["nang_luc"]
    ma_nl = [n["ma"] for n in nl]
    tong_ts = sum(float(n["trong_so"]) for n in nl)
    if abs(tong_ts - 100) > 0.5:
        loi.append(f"Tổng trọng số năng lực = {tong_ts:g}, phải bằng 100 (kiểm lại DL11)")
    for nc in p["nguoi_cham"]:
        muc, bc = nc["muc"], nc.get("bang_chung", {})
        thieu = [m for m in ma_nl if m not in muc]
        if thieu:
            loi.append(f"{nc['vai']}: chưa chấm {thieu}")
        for m, v in muc.items():
            if not 1 <= int(v) <= 5:
                loi.append(f"{nc['vai']} {m}: mức {v} ngoài 1–5")
            if int(v) > 2 and not (bc.get(m) or "").strip():
                loi.append(f"{nc['vai']} {m}: mức {v} > 2 nhưng không có bằng chứng (lời ứng viên, sản phẩm, hành vi quan sát được)")
        bang.append({"NGUOI_CHAM": nc["vai"], "DIEM": diem(nl, muc) if not thieu else None,
                     **{m: muc.get(m, "") for m in ma_nl}})
    lech = []
    for m in ma_nl:
        gt = [int(nc["muc"][m]) for nc in p["nguoi_cham"] if m in nc["muc"]]
        if gt and max(gt) - min(gt) >= 2:
            lech.append(m)
    if lech and not p.get("muc_chot"):
        loi.append("Lệch từ 2 bậc trở lên ở " + ", ".join(lech) + ": hội đồng phải thống nhất lại bằng bằng chứng trước khi kết luận")
    kq = {"lech_2_bac": lech, "canh_bao": canh_bao_ma(p)}
    if p.get("muc_chot"):
        thieu = [m for m in ma_nl if m not in p["muc_chot"]]
        if thieu:
            loi.append(f"Bản chốt thiếu {thieu}")
        else:
            kl, ly = ket_luan(p, p["muc_chot"])
            kq.update({"diem_chot": diem(nl, p["muc_chot"]), "ket_luan_de_xuat": kl, "ly_do": ly})
    return bang, loi, kq


def ghi(p, bang, loi, kq, ra: Path):
    from openpyxl import Workbook
    from openpyxl.styles import Font
    wb = Workbook()
    ws = wb.active
    ws.title = "TONG_HOP"
    for r in [["Ứng viên", p.get("ma_uv", "")], ["Vị trí", p.get("ma_vt", "")], ["Pháp nhân", p.get("phap_nhan", "")],
              ["Quy tắc (DL11)", f"sàn {p['diem_san']}, Chốt từ {p['nguong_chot']}; trạng thái quy tắc: {p.get('trang_thai_quy_tac', '')}"],
              ["Năng lực lệch ≥ 2 bậc", ", ".join(kq.get("lech_2_bac", [])) or "không"],
              ["Điểm bản chốt", kq.get("diem_chot", "chưa có bản chốt")],
              ["Kết luận ĐỀ XUẤT", kq.get("ket_luan_de_xuat", "chưa có")],
              ["Lý do", " | ".join(kq.get("ly_do", []))],
              ["Người quyết", "Hội đồng phỏng vấn; chưa thống nhất thì người có thẩm quyền quyết (DL11 › VI_TRI › HOI_DONG_VONG_3)"]]:
        ws.append(r)
    ws.column_dimensions["A"].width = 26
    ws.column_dimensions["B"].width = 100
    w = wb.create_sheet("DIEM_NGUOI_CHAM")
    cot = list(bang[0].keys())
    w.append(cot)
    for c in w[1]:
        c.font = Font(bold=True)
    for b in bang:
        w.append([b[k] for k in cot])
    k = wb.create_sheet("KIEM_TRA")
    k.append(["STT", "LỖI"])
    for i, x in enumerate((loi or ["Không có lỗi"]) + ["CẢNH BÁO: " + c for c in kq.get("canh_bao", [])], 1):
        k.append([i, x])
    k.column_dimensions["B"].width = 110
    wb.save(str(ra))


def main(argv) -> int:
    if not argv:
        raise SystemExit(__doc__)
    p = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    bang, loi, kq = chay(p)
    if len(argv) > 1:
        ghi(p, bang, loi, kq, Path(argv[1]))
    print(json.dumps({"diem_nguoi_cham": bang, "ket_qua": kq, "loi": loi}, ensure_ascii=False, indent=1))
    return 2 if loi else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
