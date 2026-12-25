# Quy tắc và mẫu – hr-quan-ly-hanh-chinh

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra · 3 Lịch kê khai công tác phí Kỹ thuật

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R49-01 | Công tác phí, tiền ăn theo định mức đang áp dụng; hai văn bản hai mức thì nêu | CS-CONGTACPHI, CS-CONGTACPHI-KT, CS-CTP-KT-* |
| R49-02 | Tiền ăn công tác tính theo giờ đi, giờ về | QT-02; CS-CTP-KT-* |
| R49-03 | Ngày công tác phải khớp bảng công | QT-02; DL18 |
| R49-04 | Đường duyệt chi theo mức tiền, theo pháp nhân | CS-THANHTOAN-* |
| R49-05 | Khoản lớn có từ hai báo giá; mức tiền thế nào là lớn chờ công ty chốt | MS-02 |
| R49-06 | Người đề nghị không tự soát | QT-02 |
| R49-07 | Một khoản chỉ tính một lần; tách theo pháp nhân | QT-02 |
| R49-08 | Thiếu hoá đơn: ghi số tiền thiếu và hạn bổ sung | QT-02 |
| R49-09 | Phát sinh vì khách: ghi lý do, trình riêng | QT-02 |
| R49-10 | Số lượng nhận bằng hoá đơn và hàng thật; lưu phiếu bảo hành | MS-04 |
| R49-11 | Máy có dữ liệu nhân sự: sao lưu, khoá quyền trước khi mang sửa | MS-07; `hr-bao-ve-du-lieu` |
| R49-12 | Hợp đồng dịch vụ do Kế toán phụ trách; HCNS theo dõi hạn | MS-01, MS-03 |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

> Đề xuất nhà cung cấp B, rẻ hơn A 8% trên cùng cấu hình. Cần Giám đốc duyệt vì chưa có mức duyệt riêng cho Hà Nội.

| Tiêu chí | A | B | C |
|---|---|---|---|
| Giá đã thuế, 5 cái | Trong tệp | Trong tệp | Chưa có thuế, đã quy đổi |
| Giao | 3 ngày | 7 ngày | 5 ngày |
| Bảo hành | 24 tháng | 12 tháng | 12 tháng |
| Điểm yếu | Giá cao | Giao chậm | Không có hoá đơn điện tử |

**Soát chi**

| Mã | Nội dung | Đề nghị | Được chi | Lý do chênh | Chứng từ |
|---|---|---|---|---|---|
| TEST10 | Công tác tỉnh 2 ngày | 250.000 | 200.000 | Ngày 15 không có CT trên bảng công | Đủ |
| TEST11 | 3 bữa ăn | 120.000 | Chờ | Thiếu giờ về | Thiếu 1 hoá đơn |

**Dịch vụ sắp hết hạn**

| Dịch vụ | Hết hạn | Còn | Người theo dõi | Việc |
|---|---|---|---|---|
| Đường mạng kho 2 | 15/01/2027 | 23 ngày | Kế toán | Hỏi gia hạn, so giá |

## 3. Lịch kê khai công tác phí Kỹ thuật
Theo dòng CS-CTP-KT-* và quy định của phòng Kỹ thuật: người đi kê khai ngày 03 tháng sau, trưởng nhóm xác nhận ngày 05, HCNS ngày 07, Kế toán ngày 08, duyệt chi ngày 10. Tra trạng thái dòng trước khi áp; bộ phận khác chưa có lịch riêng thì hỏi.
