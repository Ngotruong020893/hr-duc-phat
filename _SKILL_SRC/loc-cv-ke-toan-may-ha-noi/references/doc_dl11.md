# Đọc DL11 và dựng biểu mẫu

Một dữ kiện, một nơi: tiêu chí chấm CV của VT21 chỉ nằm ở Bộ Não HR › DL11. Skill không giữ bản tiêu chí. Mỗi phiên lọc CV đọc lại DL11, dựng `bieu_mau.json` (tệp làm việc, không lưu lâu) bằng `scripts/dl11_sang_bieu_mau.py`, rồi mọi script khác đọc tệp này.

## 1. Đọc trên claude.ai (connector Google Sheets)

1. Tra bảng tính `00_MUC_LUC` trong `Bộ Não HR/01_DU_LIEU_CHUAN` lấy mã bảng tính của DL11 (hồ sơ vị trí) và DL08 (sổ chính sách).
2. Với mỗi trang tính DL11 › `VI_TRI`, `TIEU_CHI_CV`, `DIEU_KIEN_KO`, `KO_LOAI_CUOI`:
   - đọc cột A (ví dụ `TIEU_CHI_CV!A:A`) để tìm số dòng có MA_VT = VT21;
   - đọc dòng tiêu đề (dòng 1) và đúng các dòng đó (ví dụ `TIEU_CHI_CV!A1:H1` và `TIEU_CHI_CV!A15:H20`). Không đọc cả bảng tính.
3. DL08 › `CHINH_SACH`: đọc dòng tiêu đề và dòng MA_CS = CS-TUYEN-NGUONG-CV.
4. Lưu nguyên kết quả connector (JSON có khoá `values`) vào thư mục làm việc `dl/`, tên tệp theo trang tính:
   `DL11_VI_TRI.json`, `DL11_TIEU_CHI_CV.json`, `DL11_DIEU_KIEN_KO.json`, `DL11_KO_LOAI_CUOI.json`, `DL08_CHINH_SACH.json`.
   Đọc tiêu đề và dòng dữ liệu bằng hai lần gọi thì lưu danh sách hai kết quả: `[{"values": [[tiêu đề]]}, {"values": [[dòng], ...]}]`.
5. Chạy script (mục 3 của SKILL.md, bước 2).

Thiếu connector mà HCNS chỉ thư mục bản sao Bộ Não (CSV, mỗi tệp một trang tính) thì dùng `--bo-nao <thư mục>`. Không có cả hai thì báo thiếu, dừng.

## 2. Thử trên máy xưởng

`python3 scripts/dl11_sang_bieu_mau.py --ma-vt VT21 --skill loc-cv-ke-toan-may-ha-noi --bo-nao bo_nao_thu --ten-tep "CV-{ho_ten}-Kế toán tổng hợp nội bộ" --ra bieu_mau.json`

## 3. Script đổi từng trường thế nào

| DL11 | Biểu mẫu (`bieu_mau.json`) |
|---|---|
| TIEU_CHI_CV › STT | `ma` = TC1, TC2... |
| NHOM_TIEU_CHI | `ten`; dòng "(tín hiệu cho K1, K2)" thành `tin_hieu` |
| DAU_HIEU_TREN_CV | `dau_hieu` |
| TOI_DA | `toi_da` |
| DAI_DIEM "20–25: …", "12–19: …" (một dòng có thể có nhiều mốc: "2: …. 0: …") | `dai`: `{tu, den, nhan}`; dòng không mở đầu bằng mốc điểm thành `ghi_chu_dai`; điểm DL11 không có mức nào thành dải `khong_dung` (chấm vào là lỗi) |
| VI_TRI › NGUONG_BUOC_1 | `nguong`: `{tu, den, nhom, ghi_chu, goi_so_van}`; mức ghi "(gọi sơ vấn)" phải ở nhóm gọi 1 hoặc 2 |
| DL08 › CS-TUYEN-NGUONG-CV | Đối chiếu số ngưỡng; lệch là XUNG ĐỘT, dừng |
| VI_TRI › DIEU_KIEN_TOI_THIEU, tách theo ";" | `dieu_kien_toi_thieu`: "từ 1 năm kế toán" → `THANG_KINH_NGHIEM`, `nguong_thang` 12; "Cao đẳng trở lên ngành kế toán" → `TRINH_DO`, `muc_toi_thieu` Cao đẳng, `nganh` kế toán; "không yêu cầu …" bỏ qua |
| DIEU_KIEN_KO, KO_LOAI_CUOI | Mã điều kiện lấy theo dòng KO cùng loại, cùng mức (ví dụ KO3); nội dung KO, câu loại cuối ghi vào `can_cu`. Dòng KO còn lại thành `de_danh_so_van` |
| TRANG_THAI các dòng dùng tới | Đều ĐÃ DUYỆT thì `trang_thai` DA_DUYET; không thì dừng (mã 3) |

Script tự kiểm biểu mẫu (tổng 100, dải phủ kín, không thuộc tính được bảo vệ, điều kiện tối thiểu đủ trường, ngưỡng) trước khi ghi. `dau_van_tay` là dấu của phần tiêu chí, ngưỡng, điều kiện; ghi vào `ket_qua.json` (`bieu_mau_dau_van_tay`) để lần kiểm sau biết DL11 có đổi không.

## 4. Mã thoát và việc phải làm

| Mã | Nghĩa | Làm gì |
|---|---|---|
| 0 | Đạt | Đọc dòng tóm tắt (số tiêu chí, tổng, ngưỡng, điều kiện). Có dòng "LƯU Ý" thì nêu với HCNS |
| 2 | Thiếu dữ liệu, không đọc được, chưa có phiếu chấm | Báo thiếu gì; chưa có phiếu chấm → `hr-lap-tieu-chi-tuyen` |
| 3 | Có dòng chưa ĐÃ DUYỆT | Dừng, hỏi HCNS. Chỉ khi HCNS yêu cầu mới thêm `--dung-du-thao`; mọi đầu ra ghi "theo dự thảo, chưa duyệt" |
| 4 | XUNG ĐỘT (dòng ghi XUNG ĐỘT, ngưỡng DL11 lệch DL08) hoặc phiếu sai | Dừng, nêu hai nguồn hoặc dòng sai, hỏi HCNS; không tự chọn |

## 5. Khi script báo "ngành ghi khác nhau"

VI_TRI › DIEU_KIEN_TOI_THIEU và dòng DIEU_KIEN_KO tương ứng có thể ghi ngành rộng hẹp khác nhau (trường `nganh` và `nganh_ko` của điều kiện). CV có ngành nằm trong cả hai cách ghi: Đáp ứng. CV có ngành chỉ nằm trong cách ghi rộng hơn: Chưa xác định, `nganh_khop: null`, nêu ở mục "Không kiểm tra được, cần xác nhận" để HCNS quyết. Không tự chọn một trong hai cách ghi; đề nghị HCNS thống nhất DL11.
