# Quy tắc và mẫu – hr-to-chuc-khoa-hoc

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra · 3 Phiếu soát hợp đồng đào tạo

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R35-01 | Ký hợp đồng đào tạo trước ngày học, không lùi ngày, hai bản | HP-07; BLLĐ Điều 62 |
| R35-02 | Hợp đồng đủ sáu nội dung: nghề đào tạo; địa điểm, thời gian, tiền lương thời gian học; thời hạn cam kết làm việc; chi phí và trách nhiệm hoàn trả; trách nhiệm công ty; trách nhiệm người lao động | BLLĐ Điều 62 |
| R35-03 | Chi phí đào tạo chỉ gồm khoản có chứng từ hợp lệ | BLLĐ Điều 62 |
| R35-04 | Mức cam kết theo số tiền hỗ trợ | VB-080, VB-017 |
| R35-05 | Nghỉ trước cam kết: hoàn trả theo tỷ lệ thời gian còn lại | VB-080, VB-017 |
| R35-06 | Một buổi không quá 90 phút; thực hành từ một nửa thời gian | HP-07; SKILL-REGISTRY thẻ 35 |
| R35-07 | Đánh giá sau 30 ngày và 3 tháng, quản lý trực tiếp xác nhận | HP-08; BM03-DA |
| R35-08 | Chưa có hợp đồng mà sắp học: dừng ngày học | HP-07 |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

> Khoá "Nhập kho trên phần mềm" đủ điều kiện mở. Còn thiếu: số lỗi nhập phiếu tháng 12 để so sau khoá.

| Phút | Nội dung | Cách làm | Sản phẩm |
|---|---|---|---|
| 0–10 | Kiểm tra trước: nhập 3 phiếu mẫu | Làm một mình, bấm giờ | Số lỗi trước khoá |
| 10–25 | 5 bước nhập phiếu, 3 lỗi hay gặp | Người dạy làm mẫu | Giấy nhớ 5 bước |
| 25–70 | Nhập 10 phiếu thật | Cặp đôi, đổi vai | 10 phiếu đúng |
| 70–85 | Kiểm tra sau: nhập 3 phiếu mới | Làm một mình | Số lỗi sau khoá |
| 85–90 | Hẹn đo lại | Ghi ngày 30 ngày sau | Lịch đo |

**Sổ khoá học**

| Khoá | Người học | Có mặt | Trước → sau | 30 ngày | 3 tháng |
|---|---|---|---|---|---|
| KH-02 | TEST01, TEST02 | 2/2 | 5 lỗi → 1 lỗi | 25/02/2027 | 26/04/2027 |

## 3. Phiếu soát hợp đồng đào tạo
| # | Nội dung | Kiểm |
|---|---|---|
| 1 | Nghề, khoá đào tạo | Tên khoá, trình độ, chứng chỉ |
| 2 | Địa điểm, thời gian, tiền lương trong thời gian học | Ngày bắt đầu sau ngày ký |
| 3 | Thời hạn cam kết làm việc sau khoá | Theo bảng mức của quy chế |
| 4 | Chi phí và trách nhiệm hoàn trả | Từng khoản có chứng từ; công thức hoàn trả |
| 5 | Trách nhiệm của công ty | Trả tiền gì, khi nào |
| 6 | Trách nhiệm của người lao động | Học đủ, nộp chứng chỉ |

Công thức hoàn trả theo quy chế: chi phí có chứng từ × số tháng cam kết còn lại ÷ tổng số tháng cam kết.
