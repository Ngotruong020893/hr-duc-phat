# Quy tắc và mẫu – hr-danh-gia-nam

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra · 3 Bộ tiêu chí đề xuất khi chưa có bản duyệt

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R26-01 | Xếp loại nào cũng có ít nhất hai việc cụ thể làm căn cứ | HP-03 |
| R26-02 | Cùng tiêu chí cho mọi bộ phận; không ép tỷ lệ vì số người ít | HP-03 |
| R26-03 | Không trừ điểm vì nghỉ thai sản, ốm đau | HP-03; BLLĐ Điều 137 |
| R26-04 | Người vào dưới 6 tháng đánh giá riêng; đổi bộ phận thì hai quản lý cùng chấm | HP-03 |
| R26-05 | Thiếu tháng KPI: ghi số tháng có dữ liệu, không tự điền | HP-03 |
| R26-06 | Nhân viên không đồng ý: ghi ý kiến, xem lại trong 5 ngày | HP-03 |
| R26-07 | Kết quả dùng cho nâng bậc, mức thưởng Tết, bổ nhiệm theo chính sách đã duyệt | HS-11; CS-NANGBAC, CS-THUONG13 |
| R26-08 | Đang trong thời hạn kỷ luật: xét nâng bậc theo quy chế, ghi rõ hạn | VB-070, VB-007 |
| R26-09 | Không công bố xếp loại từng người | HP-03 |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

> Khối kho Máy: 4/5 người có đủ phiếu. Chưa chốt xếp loại vì tiêu chí năm 2026 chưa duyệt; dưới đây là xếp loại thử.

| Mã | Tháng có KPI | Bình quân | Xu hướng | Hai việc nổi bật | Cần sửa | Xếp loại thử |
|---|---|---|---|---|---|---|
| TEST01 | 12/12 | 93 | Tăng | Kiểm kê tháng 6 lệch 0 mã; kèm 1 người mới đạt thử việc | Nhập sổ trễ 3 lần quý III | Tốt |
| TEST05 | 7/12 (vào 06/2026) | 81 | Đều | – | – | Đánh giá riêng |

**Phiếu cá nhân (rút gọn)**

> TEST01 · Nhân viên kho · Năm 2026
> Làm được: … (số, ngày). Cần sửa: … (số, ngày). Mục tiêu 2027: 2 điều đo được. Công ty hỗ trợ: …
> Ý kiến của tôi: ……… Ngày …… Ký ………

## 3. Bộ tiêu chí đề xuất khi chưa có bản duyệt
Chỉ để trình; mốc điểm cụ thể do người quyết đặt, không dùng khi chưa duyệt.

| Loại | Kết quả công việc | Cách làm việc | Điều kiện kèm |
|---|---|---|---|
| Xuất sắc | KPI bình quân từ mốc `[…]` | Có cải tiến đo được | Không vi phạm |
| Tốt | Từ mốc `[…]` | Phối hợp tốt, đúng hạn | Không vi phạm |
| Đạt | Từ mốc `[…]` | Hoàn thành việc được giao | – |
| Cần cải thiện | Dưới mốc `[…]` | Có ví dụ cụ thể | Có kế hoạch hỗ trợ |
