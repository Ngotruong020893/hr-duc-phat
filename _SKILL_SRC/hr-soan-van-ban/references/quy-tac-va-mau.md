# Quy tắc và mẫu – hr-soan-van-ban

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R46-01 | Một trang, trừ phụ lục; kết luận trước, lý do sau | VT-01 |
| R46-02 | Tờ trình có ít nhất hai phương án, mỗi phương án có chi phí | VT-01 |
| R46-03 | Số tiền có bằng chữ; tên, chức danh, số hiệu đúng nguồn | VT-01 |
| R46-04 | Xác nhận thu nhập phải khớp bảng lương; không xác nhận điều không có trong hồ sơ | VT-01 |
| R46-05 | Người ký theo pháp nhân; Phó Giám đốc Máy chỉ ký trong phạm vi giấy uỷ quyền còn hạn | DL01 › PN-KY-*, PN-UQ |
| R46-06 | Văn bản gửi cơ quan nhà nước theo mẫu của cơ quan | VT-01 |
| R46-07 | Lấy số khi đã ký | VT-02 |
| R46-08 | Thể thức: tên công ty, số, nơi và ngày, tên loại, trích yếu, nội dung, chức vụ người ký, nơi nhận | NĐ 30/2020 Điều 8 (chuẩn tham khảo với doanh nghiệp tư nhân) |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

**Tờ trình (khung một trang)**

> CÔNG TY … · Số: …/2026/TTr-… · Hà Nội, ngày … tháng … năm 2026
> **TỜ TRÌNH** – V/v khám sức khoẻ định kỳ năm 2026
> Kính gửi: Giám đốc
> **Xin quyết:** chọn đơn vị khám và mức chi cho 14 người, khám trước 31/01/2027.
> **1. Hiện trạng:** 14 người; lần khám gần nhất `[CẦN BỔ SUNG: ngày khám gần nhất]`.
> **2. Phương án**

| Tiêu chí | Phương án 1 | Phương án 2 |
|---|---|---|
| Đơn vị | Bệnh viện A | Phòng khám B, khám tại kho |
| Chi phí | `[CẦN BỔ SUNG: báo giá]` | `[CẦN BỔ SUNG: báo giá]` |
| Ưu | Đủ chuyên khoa | Không mất nửa ngày đi lại |
| Nhược | Nghỉ việc nửa ngày | Cần kiểm giấy phép khám lưu động |

> **3. Đề xuất:** phương án …, vì …
> **4. Ý kiến Giám đốc:** ☐ Phương án 1 ☐ Phương án 2 ☐ Khác: ………… · Ngày …… Ký ……

**Giấy xác nhận công tác**

> Công ty … xác nhận: ông/bà ……, mã TEST05, làm việc từ 01/03/2025 đến nay, chức danh Nhân viên kho, hợp đồng xác định thời hạn đến 28/02/2027. Giấy có giá trị 30 ngày, dùng để ……
