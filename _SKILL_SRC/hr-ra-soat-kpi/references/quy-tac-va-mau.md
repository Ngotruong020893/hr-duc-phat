# Quy tắc và mẫu – hr-ra-soat-kpi

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra · 3 Bốn chỉ báo cảnh báo

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R25-01 | Lịch: 01–02 tự chấm, 03–04 HCNS rà, 05–06 quản lý xác nhận, 07 đủ chữ ký | VB-072, VB-009; DL07 |
| R25-02 | Số phiếu bằng số người của kỳ; thiếu của ai nêu mã, không cho điểm | HP-02 |
| R25-03 | Dưới ngưỡng không chi phần KPI; từ ngưỡng chi theo điểm; trần 100%. Kỹ thuật Máy có cách chi theo bậc riêng (CS-LUONG3P-KT); hai cách cùng chờ duyệt thì nêu cả hai kết quả, không tự chọn | CS-KPI-SAN; CS-LUONG3P-KT; VB-072, VB-009 |
| R25-04 | Vượt 100% chỉ với tiêu chí trong danh mục đã duyệt | CS-KPI-VUOT |
| R25-05 | "Không phát sinh" phải có người duyệt; được loại khỏi mẫu số | HP-02 |
| R25-06 | Không ước tính, không mặc định 100%, không hồi tố | VB-072, VB-009 |
| R25-07 | Phúc tra: gửi trong 3 ngày làm việc, trả lời trong 2 ngày làm việc | VB-072, VB-009; HP-02 |
| R25-08 | Cảnh báo: bình quân cao kéo dài, một người 100% nhiều tháng, tự chấm luôn bằng điểm chốt, dưới ngưỡng ba tháng liền | VB-072, VB-009 |
| R25-09 | Giám đốc rà KPI của HCNS; kiểm ngẫu nhiên hồ sơ mỗi quý | HP-02; VB-072, VB-009 |
| R25-10 | 5S: mỗi điểm trừ có ảnh, ngày, khu vực | VH-03 |
| R25-11 | Bảng KPI đủ chữ ký lưu hồ sơ cá nhân theo hạn lưu công ty | HS-05 |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

> KPI tháng 12/2026 của Máy chưa khoá: nhận 12/14 phiếu, 4 dòng cần sửa.
> Thiếu phiếu: TEST04, TEST06, hạn 05/01/2027.
> Cần quyết: TEST03 xin "Không phát sinh" 1 tiêu chí, chờ Giám đốc duyệt.
> Cảnh báo: TEST08 dưới ngưỡng 3 tháng liền.
> Việc tiếp: quản lý xác nhận trước 06/01/2027.

| Mã | Tiêu chí | Vấn đề | Đề xuất | Lý do |
|---|---|---|---|---|
| TEST01 | Giao đúng giờ | Tự chấm 100%, phiếu xuất cho thấy 3 đơn trễ | Tính lại còn 91% | Phiếu xuất ngày 09, 14, 20 |
| TEST02 | Khớp tồn kho | Chưa có biên bản | Chưa đủ căn cứ, trả lại | Thiếu minh chứng |
| TEST05 | Doanh số | 135%, tiêu chí chưa nằm trong danh mục vượt | Tính 100% | CS-KPI-VUOT |

## 3. Bốn chỉ báo cảnh báo
| Chỉ báo | Tham số công cụ | Hỏi ai |
|---|---|---|
| Bình quân cả nhóm rất cao nhiều kỳ | `--binh-quan`, `--so-ky-bq` | Trưởng bộ phận: mức có quá dễ |
| Một người 100% nhiều tháng liền | `--nguoi-100` | Quản lý: tiêu chí còn phân biệt được không |
| Điểm tự chấm luôn bằng điểm chốt | Tự tính từ cột DIEM_TU_CHAM | Quản lý: có thật sự kiểm không |
| Dưới ngưỡng nhiều tháng liền | `--duoi-san`, `--san` | Chuyển Skill cải thiện hiệu suất |

Số cụ thể cho từng tham số lấy từ quy chế đánh giá (VB-072, VB-009). Tệp phiếu: `MA_NS, MA_KPI, TRONG_SO, DIEM, MINH_CHUNG, KHONG_PHAT_SINH, NGUOI_DUYET_KPS`; lịch sử: `KY, MA_NS, DIEM, DIEM_TU_CHAM`; quỹ: `MA_NS, QUY_KPI`.
