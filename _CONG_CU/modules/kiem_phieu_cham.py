"""Skill 13 hr-lap-tieu-chi-tuyen: kiểm phiếu chấm CV 100 điểm trước khi trình duyệt.

Kiểm:
1. 5–6 tiêu chí; tổng điểm tối đa đúng 100.
2. Mỗi tiêu chí có "dấu hiệu cần thấy trên CV" và dải điểm; các dải điểm phủ kín 0..tối đa, không hở, không chồng.
3. Ngưỡng giảm dần (goi > can_nhac > du_phong).
4. Không có tiêu chí, điều kiện loại, dấu hiệu nào chứa yếu tố phân biệt đối xử (tu_cam.py).
5. Điều kiện tối thiểu (KO) xét riêng, không cộng vào điểm.

Dùng: python kiem_phieu_cham.py <phieu.json> [ra.xlsx]
Mã thoát 0 đạt, 2 có lỗi. Cấu trúc JSON: references/dinh-dang-phieu-cham.md của Skill 13.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tu_cam import quet  # noqa: E402


def dai(s: str) -> list[tuple[float, float]]:
    """Tách '20–25: ... / 12–19: ... / 0–11: ...' thành [(20,25),(12,19),(0,11)]."""
    return [(float(a), float(b)) for a, b in re.findall(r"(\d+(?:[.,]\d+)?)\s*[–-]\s*(\d+(?:[.,]\d+)?)\s*:", s.replace(",", "."))]


def kiem(p: dict) -> list[str]:
    loi = []
    tc = p.get("tieu_chi", [])
    if not 5 <= len(tc) <= 6:
        loi.append(f"Có {len(tc)} tiêu chí; thẻ Skill yêu cầu 5–6 tiêu chí")
    tong = sum(float(t.get("toi_da", 0)) for t in tc)
    if abs(tong - 100) > 0.01:
        loi.append(f"Tổng điểm tối đa = {tong:g}, phải bằng 100")
    for t in tc:
        ten = t.get("ten", f"tiêu chí {t.get('stt')}")
        if not t.get("dau_hieu"):
            loi.append(f"{ten}: thiếu 'dấu hiệu cần thấy trên CV'")
        d = sorted(dai(t.get("dai_diem", "")))
        if not d:
            loi.append(f"{ten}: thiếu dải điểm dạng 'a–b: mô tả'")
            continue
        toi_da = float(t.get("toi_da", 0))
        if d[0][0] != 0:
            loi.append(f"{ten}: dải điểm thấp nhất phải bắt đầu từ 0")
        if d[-1][1] != toi_da:
            loi.append(f"{ten}: dải điểm cao nhất phải kết thúc ở {toi_da:g}")
        for (a1, b1), (a2, b2) in zip(d, d[1:]):
            if a2 != b1 + 1:
                loi.append(f"{ten}: dải {a1:g}–{b1:g} và {a2:g}–{b2:g} bị hở hoặc chồng")
    n = p.get("nguong", {})
    if n and not (n.get("goi", 0) > n.get("can_nhac", 0) > n.get("du_phong", 0) > 0):
        loi.append("Ngưỡng phải giảm dần goi > can_nhac > du_phong > 0")
    van_ban = []
    for t in tc:
        van_ban += [t.get("ten", ""), t.get("dau_hieu", ""), t.get("dai_diem", "")]
    for k in p.get("ko", []):
        van_ban.append(k.get("dieu_kien", ""))
    for x in quet("\n".join(van_ban)):
        loi.append(f"Dấu hiệu phân biệt đối xử ({x['nhom']}): '{x['cum_tu']}' trong '{x['ngu_canh'].strip()}'")
    return loi


def ghi(p: dict, loi: list[str], ra: Path):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font
    wb = Workbook()
    ws = wb.active
    ws.title = "PHIEU_CHAM"
    ws.append([f"PHIẾU CHẤM CV – {p.get('ten_vi_tri', '')} ({p.get('ma_vt', '')}) – {p.get('phap_nhan', '')}"])
    ws.append([f"Trạng thái: {p.get('trang_thai', 'ĐỀ XUẤT – chờ duyệt')}. Người duyệt: {p.get('nguoi_duyet', '')}"])
    ws.append([])
    ws.append(["STT", "Nhóm tiêu chí", "Dấu hiệu cần thấy trên CV", "Dải điểm", "Tối đa", "Bằng chứng cần thấy", "Điểm"])
    for c in ws[4]:
        c.font = Font(bold=True)
    for t in p["tieu_chi"]:
        ws.append([t.get("stt"), t.get("ten"), t.get("dau_hieu"), t.get("dai_diem"), t.get("toi_da"), t.get("bang_chung", ""), ""])
    ws.append(["", "Tổng", "", "", sum(float(t["toi_da"]) for t in p["tieu_chi"]), "", ""])
    ws.append([])
    ws.append(["Điều kiện tối thiểu (xét riêng, không cộng điểm): Đáp ứng / Chưa đáp ứng / Chưa xác định"])
    for k in p.get("ko", []):
        ws.append([k.get("ma"), k.get("dieu_kien")])
    n = p.get("nguong", {})
    ws.append([])
    ws.append([f"Ngưỡng: từ {n.get('goi')} mời sơ vấn | {n.get('can_nhac')}–{n.get('goi', 0) - 1} cân nhắc | {n.get('du_phong')}–{n.get('can_nhac', 0) - 1} dự phòng | dưới {n.get('du_phong')} chưa phù hợp theo điểm"])
    for row in ws.iter_rows(min_row=4):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    for col, w in zip("ABCDEFG", (6, 26, 40, 40, 8, 30, 8)):
        ws.column_dimensions[col].width = w
    k = wb.create_sheet("KIEM_TRA")
    k.append(["STT", "KẾT QUẢ KIỂM"])
    for i, x in enumerate(loi or ["Đạt: tổng 100, dải điểm liền mạch, không có dấu hiệu phân biệt đối xử"], 1):
        k.append([i, x])
    k.column_dimensions["B"].width = 110
    wb.save(str(ra))


def main(argv) -> int:
    if not argv:
        raise SystemExit(__doc__)
    p = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    loi = kiem(p)
    if len(argv) > 1:
        ghi(p, loi, Path(argv[1]))
    print(json.dumps({"dat": not loi, "loi": loi}, ensure_ascii=False, indent=1))
    return 2 if loi else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
