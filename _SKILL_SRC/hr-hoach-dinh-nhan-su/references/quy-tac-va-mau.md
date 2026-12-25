# Quy tắc và mẫu – hr-hoach-dinh-nhan-su

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R08-01 | Chênh = cần − đang có, tính theo vị trí và nơi làm | TC-05 |
| R08-02 | Đề nghị tăng người có thước đo khối lượng và phương án không tăng | TC-05, TC-06 |
| R08-03 | Chưa có kế hoạch kinh doanh: ba kịch bản, giả định ghi rõ | TC-05 |
| R08-04 | Mỗi vị trí một cấp báo cáo trực tiếp; mỗi nhiệm vụ một đầu mối | TC-01, TC-02 |
| R08-05 | Người kiêm nhiệm hai công ty theo chính sách đã chốt | CS-6NGUOI; TC-01 |
| R08-06 | Chi phí nào cũng có nguồn; hai pháp nhân tách riêng | TC-05, TC-07 |
| R08-07 | Có phương án giữ nguyên để so khi đổi cơ cấu | TC-08 |
| R08-08 | Giảm người: chỉ lập hồ sơ, Giám đốc quyết, đề nghị tư vấn pháp lý | TC-05, TC-08; BLLĐ Điều 42, 44 |
| R08-09 | Vị trí chỉ một người làm phải có người dự phòng hoặc phương án thuê ngoài | HP-10 |
| R08-10 | Lộ trình nghề: điều kiện kiểm được bằng số hoặc việc thật | HP-09 |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

> Bao bì đang có 9 người, cần 11 nếu doanh thu tăng theo kịch bản B. Thiếu 2 nhân viên kinh doanh. Kịch bản là giả định vì chưa có kế hoạch doanh thu.

| Vị trí | Nơi | Có | Cần (A/B/C) | Chênh B | Thước đo | Phương án không tăng | Tháng cần |
|---|---|---|---|---|---|---|---|
| Nhân viên kinh doanh | Hà Nội | 2 | 2/4/2 | +2 | 45 khách mỗi người, đang 80 | Chia lại khách, dùng tổng đài | 02/2027 |
| Nhân viên kho | Hà Nội | 2 | 2/2/2 | 0 | 35 đơn mỗi ngày | – | – |

**Xin duyệt**

| Điều | Phương án 1 | Phương án 2 | Chi phí năm |
|---|---|---|---|
| Tuyển 2 kinh doanh | Tuyển cả hai tháng 2 | Tuyển 1, xem lại sau 3 tháng | `[Giả định, chờ mô phỏng]` |

**Vị trí một người làm:** Hành chính nhân sự, chưa có người thay; đề xuất viết hướng dẫn 5 việc phải làm hằng tháng.
