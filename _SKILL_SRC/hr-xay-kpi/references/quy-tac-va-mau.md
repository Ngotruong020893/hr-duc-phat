# Quy tắc và mẫu – hr-xay-kpi

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra · 3 Ba câu hỏi trưởng bộ phận

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R24-01 | Từ 3 đến 6 chỉ tiêu mỗi vị trí, tổng trọng số 100% | HP-01; SKILL-REGISTRY thẻ 24 |
| R24-02 | Mỗi chỉ tiêu nằm trong tầm tay người làm và có nguồn số độc lập | HP-01 |
| R24-03 | Ngưỡng không chi và cách chi từ ngưỡng theo chính sách | CS-KPI-SAN; VB-072, VB-009 |
| R24-04 | Trần 100%, trừ danh mục được duyệt vượt trần; danh mục đang mâu thuẫn thì hỏi | CS-KPI-VUOT; HP-01 |
| R24-05 | Không trừ tiền dưới tên KPI; giờ giấc, 5S là tiêu chí có điểm | CS-DIMUON; BLLĐ Điều 127 |
| R24-06 | Không đổi chỉ tiêu giữa kỳ; áp dụng từ đầu kỳ sau ngày duyệt | HP-01 |
| R24-07 | Chưa có số liệu: đo thử hai tháng, chưa gắn tiền; dưới ba tháng dữ liệu là tạm tính | HP-01 |
| R24-08 | Hai người cùng một kết quả: chia rõ tỷ lệ | HP-01 |
| R24-09 | Vị trí hỗ trợ khó đo: dùng thời hạn và số sai sót | HP-01 |
| R24-10 | Mã chỉ tiêu là khoá duy nhất theo vị trí, pháp nhân, kỳ | DL10 (cột KHOA) |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

> KPI Thủ kho Máy: 5 chỉ tiêu, tổng 100%. Thử số tháng 9–11/2026 (giả): 92, 88, 95 điểm. Cần quyết: định mức lệch kho.

| Chỉ tiêu | Vì sao đo | Công thức | Nguồn số | Trọng số | Ngưỡng | 100% | Trần |
|---|---|---|---|---|---|---|---|
| Khớp tồn kho | Lệch kho là mất tiền | 1 − số mã lệch ÷ số mã kiểm | Biên bản kiểm kê, Kế toán ký | 35% | 95% | 99% | 100% |
| Giao hàng đúng giờ | Khách phàn nàn nhiều nhất | Đơn xuất đúng giờ ÷ tổng đơn | Phiếu xuất có giờ | 30% | 85% | 97% | 100% |
| Nhập sổ trong ngày | Có số để mua hàng | Phiếu nhập sổ trước 17 giờ ÷ tổng phiếu | Sổ kho | 15% | 80% | 98% | 100% |
| 5S khu vực | An toàn, dễ tìm | Điểm chấm tuần có ảnh | Phiếu chấm | 10% | 70% | 90% | 100% |
| Giờ giấc | Ca giao nhận đúng giờ | Ngày đúng giờ ÷ ngày làm | Bảng công | 10% | 85% | 98% | 100% |

**Chỗ dễ lách**

| Chỉ tiêu | Cách lách | Cách chặn |
|---|---|---|
| Khớp tồn kho | Chỉ kiểm mã dễ | Kế toán chọn mã ngẫu nhiên |
| Giao đúng giờ | Ghi giờ hẹn muộn hơn | Giờ hẹn lấy từ đơn của kinh doanh |

## 3. Ba câu hỏi trưởng bộ phận
1. Cuối quý, nhìn vào đâu để biết người này làm tốt?
2. Việc nào làm sai thì công ty mất tiền hoặc mất khách?
3. Con số đó đang ghi ở đâu, ai ghi, lấy được trong bao lâu?

Tệp cho công cụ: `KHOA, MA_KPI, TIEU_CHI, TRONG_SO, CHUAN_DAT, NGUON_KIEM_CHUNG`. Khi thử điểm: `MA_NS, MA_KPI, TRONG_SO, DIEM, MINH_CHUNG, KHONG_PHAT_SINH, NGUOI_DUYET_KPS`. Ngưỡng và trần đưa bằng `--san`, `--tran` lấy từ DL08.
