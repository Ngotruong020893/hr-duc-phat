"""Skill 17 hr-moi-nhan-viec: soát nội dung thư mời nhận việc (mẫu BM03-TD) trước khi trình ký.

Kiểm: đủ mục bắt buộc; lương thử việc ≥ tỷ lệ tối thiểu × lương công việc; số ngày thử việc ≤ trần (cùng đơn vị
"ngày" hoặc "ngày làm việc"); hợp đồng dự kiến đủ dài để được thử việc; thử việc không vượt mức tối đa của vị trí
(DL11, lỗi); lương nằm trong khung của vị trí (ngoài khung → cần người có thẩm quyền duyệt); có bằng chứng
duyệt lương; không đòi bản chính, đặt cọc; không vượt giới hạn tháng của công ty (DL08 › CS-TUYEN-THUVIEC-TOIDA, truyền
vào `thu_viec_toi_da_thang`). Tỷ lệ, trần, đơn vị, thời hạn HĐ tối thiểu lấy từ các dòng ĐÃ TRA
DL05 › TS-THUVIEC-* (truyền vào; dùng `tham_so.py tra --ma TS-THUVIEC`). Khung lương lấy từ DL11/DL08 (truyền vào).
Script không chứa tham số luật hay chính sách.

Dùng: python kiem_thu_moi.py <thu_moi.json>   → JSON; mã thoát 0 đạt, 2 chưa đạt.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ngay_lam_viec import doc_ngay, het_ky_thang  # noqa: E402

MUC = ["vi_tri", "phap_nhan", "noi_lam", "quan_ly_truc_tiep", "ngay_bat_dau", "so_ngay_thu_viec", "luong_cong_viec",
       "luong_thu_viec", "thoi_gio_lam_viec", "loai_hd_du_kien", "han_tra_loi"]


def kiem(t: dict) -> dict:
    loi, canh_bao = [], []
    if not re.fullmatch(r"[A-Z0-9]+(?:-[A-Z0-9]+)+", str(t.get("ma_uv") or "")):
        canh_bao.append(f"CHƯA NỐI MÃ: '{t.get('ma_uv') or 'trống'}' không phải mã đơn của bước phỏng vấn. Mở hết tệp HCNS đưa (cả câu trả lời của bước trước) và DL16 › UNG_VIEN, tìm chỗ có cả tên và mã; vẫn không thấy mới ghi CHUA-NOI-MA ở tên tệp và hỏi HCNS")
    if t.get("phap_nhan") and not re.search(r"(?i)^(MAY|BAOBI)$|bao bì|máy", str(t["phap_nhan"])):
        canh_bao.append(f"Pháp nhân '{t['phap_nhan']}' chưa rõ là Máy hay Bao bì")
    for m in MUC:
        if t.get(m) in (None, ""):
            loi.append(f"Thiếu mục bắt buộc: {m}")
    lcv, ltv = t.get("luong_cong_viec"), t.get("luong_thu_viec")
    ty_le = t.get("ty_le_luong_thu_viec_toi_thieu")  # DL05 › TS-THUVIEC-LUONG; nhận 0,85 hoặc 85 (%)
    if isinstance(ty_le, (int, float)) and ty_le > 1:
        ty_le = ty_le / 100
    if ty_le is None:
        loi.append("Chưa có tỷ lệ lương thử việc tối thiểu (DL05 › TS-THUVIEC-LUONG, dòng ĐÃ TRA) – không kết luận")
    elif isinstance(lcv, (int, float)) and isinstance(ltv, (int, float)) and ltv < ty_le * lcv:
        loi.append(f"Lương thử việc {ltv:,.0f} thấp hơn {ty_le:.0%} lương công việc {lcv:,.0f}")
    so_ngay = t.get("so_ngay_thu_viec")
    dv_tv = (t.get("don_vi_thu_viec") or "ngày").strip().lower()
    dv_tran = (t.get("don_vi_tran") or "ngày").strip().lower()
    tran = t.get("tran_thu_viec_ngay")  # DL05 › TS-THUVIEC-<trình độ>
    if tran is None:
        loi.append("Chưa có trần thử việc theo trình độ vị trí (DL05 › TS-THUVIEC-QUANLY/CAODANG/TRUNGCAP/KHAC) – không kết luận")
    elif dv_tv != dv_tran:
        loi.append(f"Thử việc ghi theo '{dv_tv}' nhưng trần luật tính theo '{dv_tran}': ghi lại cùng đơn vị rồi soát")
    elif isinstance(so_ngay, int) and so_ngay > tran:
        loi.append(f"Thử việc {so_ngay} {dv_tv} vượt trần {tran} {dv_tran}")
    tran_vt = t.get("thu_viec_toi_da_vi_tri")  # DL11 › VI_TRI › THU_VIEC_TOI_DA (chính sách công ty)
    if isinstance(tran_vt, int) and isinstance(so_ngay, int) and so_ngay > tran_vt:
        loi.append(f"Thử việc {so_ngay} {dv_tv} dài hơn mức tối đa của vị trí ({tran_vt}, DL11 › VI_TRI › THU_VIEC_TOI_DA)")
    thang = t.get("thu_viec_toi_da_thang")  # DL08 › CS-TUYEN-THUVIEC-TOIDA (giới hạn của công ty, tháng)
    bd = doc_ngay(t.get("ngay_bat_dau"))
    if isinstance(thang, int) and isinstance(so_ngay, int) and dv_tv == "ngày":
        if bd is None:
            canh_bao.append("Không đọc được ngày bắt đầu: chưa so được với giới hạn tháng của công ty")
        else:
            toi_da = (het_ky_thang(bd, thang) - bd).days + 1
            if so_ngay > toi_da:
                loi.append(f"Thử việc {so_ngay} ngày vượt giới hạn {thang} tháng của công ty (DL08 › CS-TUYEN-THUVIEC-TOIDA): "
                           f"bắt đầu {bd:%d/%m/%Y} thì tối đa {toi_da} ngày")
    hd, hd_min = t.get("thoi_han_hd_du_kien_thang"), t.get("hd_toi_thieu_de_thu_viec_thang")  # DL05 › TS-THUVIEC-KHONGAPDUNG
    if isinstance(hd, (int, float)) and isinstance(hd_min, (int, float)) and hd < hd_min:
        loi.append(f"Hợp đồng dự kiến {hd} tháng, dưới mức {hd_min} tháng: không áp dụng thử việc (DL05 › TS-THUVIEC-KHONGAPDUNG)")
    if t.get("lan_thu_viec_truoc_cung_viec"):
        loi.append("Ứng viên đã thử việc cho cùng công việc này: không thử việc lần hai (DL05 › TS-THUVIEC-SOLAN)")
    khung = t.get("khung_luong")  # [thấp, cao] từ DL11 › VI_TRI
    if khung and isinstance(lcv, (int, float)) and not (khung[0] <= lcv <= khung[1]):
        canh_bao.append(f"Lương công việc {lcv:,.0f} ngoài khung {khung[0]:,.0f}–{khung[1]:,.0f}: cần người có thẩm quyền duyệt riêng")
    if not t.get("bang_chung_duyet_luong"):
        loi.append("Chưa có bằng chứng duyệt mức lương (tin duyệt lưu file hoặc văn bản) – không phát thư")
    van_ban = " ".join(str(v) for v in t.values())
    if re.search(r"(?i)(nộp|giữ)\s+(bản chính|bản gốc)|đặt cọc|ký quỹ", van_ban):
        loi.append("Có yêu cầu nộp bản chính hoặc đặt cọc, ký quỹ")
    if t.get("kpi_ghi_la_cam_ket"):
        loi.append("Khoản KPI phải ghi là quỹ tại mức đạt 100%, không phải cam kết")
    # ngày cuối thử việc = ngày bắt đầu + số ngày − 1; chỉ tính khi ghi theo ngày lịch
    kt = bd + timedelta(days=so_ngay - 1) if bd and isinstance(so_ngay, int) and so_ngay > 0 and dv_tv == "ngày" else None
    return {"dat": not loi, "loi": loi, "canh_bao": canh_bao, "ngay_ket_thuc_thu_viec": f"{kt:%d/%m/%Y}" if kt else None}


def main(argv) -> int:
    if not argv:
        raise SystemExit(__doc__)
    kq = kiem(json.loads(Path(argv[0]).read_text(encoding="utf-8")))
    print(json.dumps(kq, ensure_ascii=False, indent=1))
    return 0 if kq["dat"] else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
