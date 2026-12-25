# Quy tắc và mẫu – hr-bao-cao-bgd

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R07-01 | Gửi ngày 05 hằng tháng, sau khi HCNS duyệt | QT-03; DL07 |
| R07-02 | Sáu mục và ba việc cần quyết theo yêu cầu Ban Giám đốc | QT-03 |
| R07-03 | Kết luận trước, số sau; mỗi số có nguồn | QT-03 |
| R07-04 | Không suy nguyên nhân khi dưới 30 người | QT-03 |
| R07-05 | KPI bình quân từ mức cảnh báo ba tháng liền thì phải nêu | QT-03; VB-072, VB-009 |
| R07-06 | Chỉ HCNS và Giám đốc xem quỹ lương | TC-07; QT-03 |
| R07-07 | Thiếu doanh thu thì bỏ chỉ số trên doanh thu; thiếu kỳ trước thì không so | QT-03 |
| R07-08 | Hai số nguồn lệch thì dừng mục đó, đối soát | QT-03 |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

> **Báo cáo nhân sự tháng 12/2026 – Máy**
> Quân số ổn định, 14 người. Việc gấp nhất là 1 hợp đồng hết hạn trong tháng và báo cáo an toàn phải nộp trước 10/01/2027.

| Mục | Kỳ này | Kỳ trước | Nhận xét |
|---|---|---|---|
| Tuyển dụng | 2 vị trí mở, 5 hồ sơ đạt vòng 1 | 2 vị trí | Chưa có người nhận việc |
| Biến động | Vào 1, ra 0 | Vào 0, ra 1 | – |
| Quỹ lương | Chưa có: bảng lương chờ duyệt | Trong tệp | Bổ sung sau ngày 09 |
| KPI | 12/14 phiếu đã khoá | 14/14 | Thiếu 2 phiếu kho |
| Sự kiện | Tổng kết năm 28/01/2027, đang dự toán | – | Chờ duyệt kinh phí |
| Tham mưu, rủi ro | Nội quy chưa có hiệu lực | Như trước | Chưa xử lý kỷ luật được |

**Cần Giám đốc quyết**

| Việc | Phương án 1 | Phương án 2 | Chi phí | Hạn |
|---|---|---|---|---|
| Huấn luyện an toàn nhóm 3 | Thuê đơn vị A tại kho | Gửi học tập trung | `[CẦN BỔ SUNG: báo giá]` | 15/01/2027 |
