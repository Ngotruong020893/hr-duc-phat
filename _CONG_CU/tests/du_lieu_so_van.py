"""Dữ liệu GIẢ cho bộ thử bàn giao sơ vấn (FROMDT mục 9): 7 tệp, 6 đơn, 6 ứng viên. Không có người thật.

Tiêu chí thử (chỉ cho ca thử, KHÔNG áp cho đợt tuyển thật): một tiêu chí bắt buộc vòng CV là đã trực tiếp lập báo giá
cho khách hàng doanh nghiệp; quy mô đơn hàng để hỏi khi sơ vấn; không dùng điểm số.

Dùng: python du_lieu_so_van.py <thư mục ra>   (ghi cv/, tiep_nhan.csv, cau_hinh.json, danh_gia.json)
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

CAU_HINH = {
    "ma_dot": "DOT-THU-A", "phap_nhan": "MAY", "don_vi": "MAY-HN", "ma_vt": "VT-THU", "ten_vi_tri": "Nhân viên kinh doanh (ca thử)",
    "trang_thai_dot": "MO", "hr_phu_trach": "HR-THU-01", "nguoi_xu_ly_ngoai_le": "HCNS", "han_goi_ngay_lam_viec": 2,
    "tuan_lam_viec": "T2-T7",
    "tieu_chi": {
        "phien_ban": "THU-A-v1", "trang_thai": "ĐÃ DUYỆT", "nguoi_duyet": "người duyệt giả lập", "ngay_duyet": "18/12/2026",
        "danh_sach": [
            {"ma": "BG1", "ten_ngan": "Trực tiếp lập báo giá B2B", "mo_ta": "Đã trực tiếp lập báo giá cho khách hàng doanh nghiệp",
             "vong": "CV", "muc": "BAT_BUOC", "khi_thieu": "CHO_BO_SUNG",
             "bang_chung_chap_nhan": "CV ghi rõ người nộp tự lập báo giá cho khách doanh nghiệp; 'hỗ trợ', 'phối hợp' chưa đủ",
             "tuong_duong": "Tự soạn và gửi báo giá, chào giá cho khách là công ty, nhà máy",
             "cau_hoi_bo_sung": "Anh/chị trực tiếp làm phần nào khi lập báo giá cho khách doanh nghiệp: tự soạn, tính giá, gửi khách hay hỗ trợ người khác?",
             "nguon": "FROMDT mục 9 (ca thử, không dùng cho đợt thật)"},
            {"ma": "QM1", "ten_ngan": "Quy mô đơn hàng", "mo_ta": "Quy mô đơn hàng đã báo giá", "vong": "SO_VAN", "muc": "XAC_MINH",
             "cau_hoi": "Trong lần lập báo giá gần nhất cho khách doanh nghiệp, quy mô đơn hàng dự kiến khoảng bao nhiêu và anh/chị trực tiếp phụ trách phần nào?",
             "nguon": "FROMDT mục 9 (ca thử)"},
        ]},
    "cham_diem": {"ap_dung": False},
    "cau_hoi_chung": [
        {"ma": "SV1", "cau": "Anh/chị kể ngắn công việc bán hàng gần nhất: khách là ai, anh/chị phụ trách phần nào?",
         "dau_hieu_tot": "Nói rõ việc mình tự làm, có ví dụ", "can_luu_y": "Chỉ nói chung chung", "nguon": "ca thử"},
        {"ma": "SV2", "cau": "Nếu trúng tuyển, sớm nhất anh/chị nhận việc được từ ngày nào?", "nguon": "ca thử"},
    ],
}

DAT = "Trực tiếp lập báo giá cho khách hàng doanh nghiệp (nhà máy thực phẩm), gửi khách và theo dõi phản hồi."
CV = {
    "A01_cv.txt": f"Họ tên: Lê Văn Một\nĐiện thoại: 0901 234 561\nGiới tính: Nam\n\nKinh nghiệm\n2023 – nay: Nhân viên kinh doanh, Công ty Thiết bị Ánh Dương.\n- {DAT}\n- Chăm sóc khách hàng cũ, nhắc lịch bảo trì.\n\nKỹ năng: Excel, soạn hợp đồng theo mẫu. Giao tiếp tốt với khách.\n",
    "A02_cv.txt": "Họ tên: Phạm Thị Hai\nĐiện thoại: 0912 000 002\n\nKinh nghiệm\n2022 – nay: Trợ lý văn phòng, Công ty Thương mại Bình Minh.\n- Hỗ trợ bộ phận kinh doanh chuẩn bị hồ sơ, in tài liệu, nhập đơn hàng vào phần mềm.\n- Tiếp khách, nghe điện thoại.\n\nKỹ năng: tin học văn phòng, cẩn thận, chăm chỉ học hỏi.\n",
    "A04_cv.txt": f"Họ tên: Đỗ Văn Bốn\nEmail: ungvien.bon@example.com\n\nKinh nghiệm\n2021 – nay: Nhân viên bán hàng dự án, Công ty Vật tư Hòa Phong.\n- {DAT}\n- Phối hợp kỹ thuật khảo sát nhà xưởng.\n\nKỹ năng: Excel, đàm phán.\n",
    "A05_cv.txt": f"Họ tên: Vũ Thị Năm\nĐiện thoại: 0987 000 005\n\nKinh nghiệm\n2020 – nay: Chuyên viên kinh doanh, Công ty Bao bì Sao Mai.\n- {DAT}\n- Quản lý 30 khách hàng doanh nghiệp.\n\nKỹ năng: CRM, Excel.\n",
}
A03 = ["Họ tên: Hoàng Văn Ba", "Điện thoại: 0977 000 003", "Kinh nghiệm",
       "2021 – nay: Nhân viên bán hàng, Cửa hàng điện máy Phố Mới.",
       "Tôi chưa từng trực tiếp lập báo giá cho khách hàng doanh nghiệp; công việc chủ yếu là tư vấn và bán lẻ cho khách cá nhân tại cửa hàng.",
       "Kỹ năng: giao tiếp, thu ngân, sắp xếp trưng bày."]

TIEP_NHAN = [  # một dòng một lần nộp tệp
    ("A01_cv.txt", "2026-12-18 08:00", "A01", "UV-THU-01", "Lê Văn Một", "0901 234 561"),
    ("A02_cv.txt", "2026-12-18 08:10", "A02", "UV-THU-02", "Phạm Thị Hai", "0912 000 002"),
    ("A03_cv.docx", "2026-12-18 08:20", "A03", "UV-THU-03", "Hoàng Văn Ba", "0977 000 003"),
    ("A04_cv.txt", "2026-12-18 08:30", "A04", "UV-THU-04", "Đỗ Văn Bốn", ""),
    ("A05_cv.txt", "2026-12-18 08:40", "A05", "UV-THU-05", "Vũ Thị Năm", "0987 000 005"),
    ("A06_cv_scan.pdf", "2026-12-18 08:50", "A06", "UV-THU-06", "Ngô Văn Sáu", "0938 000 006"),
    ("A01_cv_gui_lai.txt", "2026-12-18 09:30", "A01", "UV-THU-01", "Lê Văn Một", "0901 234 561"),
]
COT = ["tep", "thoi_diem_nhan", "nguon", "ma_don", "ma_uv", "ho_ten", "dien_thoai", "email", "ma_vt", "don_vi", "phap_nhan",
       "dong_y_xu_ly", "dong_y_ai", "rut_don", "ngung_lien_he"]


def danh_gia(ma_tep: dict) -> dict:
    """Tệp đánh giá như AI lập sau khi đọc bản đánh giá (đã che liên hệ). ma_tep: tên tệp → mã tệp."""
    def bc(ten, trich, trang=1):
        return [{"trich": trich, "tep": ma_tep[ten], "trang": trang, "muc": "Kinh nghiệm"}]
    hoi_qm = CAU_HINH["tieu_chi"]["danh_sach"][1]["cau_hoi"]
    return {"ma_dot": "DOT-THU-A", "phien_ban_tieu_chi": "THU-A-v1", "ngay": "2026-12-18", "don": [
        {"ma_don": "A01", "tep_danh_gia": ma_tep["A01_cv.txt"], "ket_qua_doc": "DOC_DUOC",
         "tieu_chi": [{"ma": "BG1", "ket_qua": "Đạt", "bang_chung": bc("A01_cv.txt", "Trực tiếp lập báo giá cho khách hàng doanh nghiệp"),
                       "dien_giai": "CV ghi người nộp trực tiếp lập và gửi báo giá cho khách doanh nghiệp", "can_xac_minh": "quy mô đơn hàng"}],
         "cau_hoi_rieng": [hoi_qm]},
        {"ma_don": "A02", "tep_danh_gia": ma_tep["A02_cv.txt"], "ket_qua_doc": "DOC_DUOC",
         "tieu_chi": [{"ma": "BG1", "ket_qua": "Chưa đủ bằng chứng",
                       "bang_chung": bc("A02_cv.txt", "Hỗ trợ bộ phận kinh doanh chuẩn bị hồ sơ"),
                       "dien_giai": "'Hỗ trợ' chưa cho thấy tự lập báo giá", "da_tra": "toàn bộ mục Kinh nghiệm, Kỹ năng (1 trang)",
                       "can_xac_minh": "vai trò thực tế khi lập báo giá"}],
         "cau_hoi_rieng": ["Khi hỗ trợ bộ phận kinh doanh, anh/chị có tự lập báo giá gửi khách doanh nghiệp không, hay chỉ chuẩn bị hồ sơ?"]},
        {"ma_don": "A03", "tep_danh_gia": ma_tep["A03_cv.docx"], "ket_qua_doc": "DOC_DUOC",
         "tieu_chi": [{"ma": "BG1", "ket_qua": "Có bằng chứng chưa đạt",
                       "bang_chung": [{"trich": "chưa từng trực tiếp lập báo giá cho khách hàng doanh nghiệp", "tep": ma_tep["A03_cv.docx"],
                                       "trang": None, "muc": "Kinh nghiệm"}],
                       "dien_giai": "CV tự nêu chưa từng trực tiếp lập báo giá cho khách doanh nghiệp"}],
         "cau_hoi_rieng": []},
        {"ma_don": "A04", "tep_danh_gia": ma_tep["A04_cv.txt"], "ket_qua_doc": "DOC_DUOC",
         "tieu_chi": [{"ma": "BG1", "ket_qua": "Đạt", "bang_chung": bc("A04_cv.txt", "Trực tiếp lập báo giá cho khách hàng doanh nghiệp"),
                       "dien_giai": "như A01"}], "cau_hoi_rieng": [hoi_qm]},
        {"ma_don": "A05", "tep_danh_gia": ma_tep["A05_cv.txt"], "ket_qua_doc": "DOC_DUOC",
         "tieu_chi": [{"ma": "BG1", "ket_qua": "Đạt", "bang_chung": bc("A05_cv.txt", "Trực tiếp lập báo giá cho khách hàng doanh nghiệp"),
                       "dien_giai": "như A01"}], "cau_hoi_rieng": [hoi_qm]},
    ]}


def tao(ra: Path) -> dict:
    import docx
    from pypdf import PdfWriter
    cv = ra / "cv"
    cv.mkdir(parents=True, exist_ok=True)
    for ten, t in CV.items():
        (cv / ten).write_text(t, encoding="utf-8")
    (cv / "A01_cv_gui_lai.txt").write_bytes((cv / "A01_cv.txt").read_bytes())
    d = docx.Document()
    for x in A03:
        d.add_paragraph(x)
    d.save(str(cv / "A03_cv.docx"))
    w = PdfWriter()
    w.add_blank_page(width=595, height=842)  # bản quét không có lớp chữ
    with (cv / "A06_cv_scan.pdf").open("wb") as f:
        w.write(f)
    with (ra / "tiep_nhan.csv").open("w", encoding="utf-8-sig", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=COT)
        wr.writeheader()
        for tep, tg, ma_don, ma_uv, ten, dt in TIEP_NHAN:
            wr.writerow({"tep": tep, "thoi_diem_nhan": tg, "nguon": "biểu mẫu ứng tuyển", "ma_don": ma_don, "ma_uv": ma_uv,
                         "ho_ten": ten, "dien_thoai": dt, "ma_vt": "VT-THU", "don_vi": "MAY-HN", "phap_nhan": "MAY",
                         "dong_y_xu_ly": "có", "dong_y_ai": "có", "rut_don": "không", "ngung_lien_he": "không"})
    (ra / "cau_hinh.json").write_text(json.dumps(CAU_HINH, ensure_ascii=False, indent=1), encoding="utf-8")
    ma_tep = {t[0]: f"T{i + 1:03d}" for i, t in enumerate(sorted(TIEP_NHAN, key=lambda x: (x[1], x[0])))}
    (ra / "danh_gia.json").write_text(json.dumps(danh_gia(ma_tep), ensure_ascii=False, indent=1), encoding="utf-8")
    return {"cv": cv, "tiep_nhan": ra / "tiep_nhan.csv", "cau_hinh": ra / "cau_hinh.json", "danh_gia": ra / "danh_gia.json", "ma_tep": ma_tep}


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    print(tao(Path(sys.argv[1])))
