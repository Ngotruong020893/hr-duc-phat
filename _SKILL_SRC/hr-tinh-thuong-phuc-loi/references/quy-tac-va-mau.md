# Quy tắc và mẫu – hr-tinh-thuong-phuc-loi

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra · 3 So phương án thưởng Tết

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R29-01 | Hoa hồng Máy theo văn bản đã chốt; hai văn bản hai tỷ lệ thì dừng phần chi | CS-HOAHONG-MAY; LT-05 |
| R29-02 | Hoa hồng Bao bì: chỉ tính đơn đã tất toán, thu trong số ngày quy định, không quá trần | DL08 chưa có dòng hoa hồng Bao bì: chưa có quy định thì hỏi, không lấy CS-HOAHONG-MAY; LT-05 |
| R29-03 | Thưởng Sale Admin, thưởng linh kiện theo mức và trần của chính sách | CS-THUONG-SALEADMIN, CS-THUONG-LINHKIEN-KT |
| R29-04 | Một thành tích chỉ thưởng một lần, trừ khi quy chế cho phép | LT-05; QH-10; VB-071, VB-008 |
| R29-05 | KPI dưới ngưỡng thì không xét thưởng | CS-KPI-SAN; VB-071, VB-008 |
| R29-06 | Tháng 13: cách tính theo chính sách của năm; người chưa đủ năm theo tỷ lệ thời gian | CS-THUONG13; LT-06 |
| R29-07 | Thưởng Tết không bắt buộc theo luật, trừ khi đã cam kết trong hợp đồng, quy chế | BLLĐ Điều 104; LT-06 |
| R29-08 | Hiếu hỉ, sinh nhật, quà lễ theo quy chế phúc lợi; mức để trống thì hỏi | CS-PHUCLOI, CS-PHUCLOI-2024; LT-08 |
| R29-09 | Khách trả hàng sau khi chi: bù trừ kỳ sau, có văn bản đồng ý | LT-05 |
| R29-10 | Dòng nào cũng có số hợp đồng hoặc văn bản căn cứ | LT-05 |
| R29-11 | Tiền thưởng là thu nhập chịu thuế, trừ khoản luật miễn | Tham số thuế ở DL05; `hr-tinh-thue-tncn` |
| R29-12 | Đủ bốn chữ ký trước khi chuyển lương | VB-071, VB-008 |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

> Hoa hồng tháng 12/2026 của Bao bì: 5 đơn đủ điều kiện, 2 đơn treo. Chưa trình được vì chưa có xác nhận tiền thu của Kế toán.

| Mã | Đơn, hợp đồng | Doanh số | Đã thu | Ngày thu đủ | Tỷ lệ | Tiền | Đủ điều kiện |
|---|---|---|---|---|---|---|---|
| TEST21 | HĐ-101 | 80 triệu | 100% | 05/12/2026 | Theo CS | Công thức | Có |
| TEST21 | HĐ-107 | 40 triệu | 60% | – | Theo CS | Treo | Chưa thu đủ |

**Kiểm trùng**

| Mã | Thành tích | Đã tính ở | Xử lý |
|---|---|---|---|
| TEST26 | Vượt doanh số tháng 12 | KPI tiêu chí 1 | Hỏi: quy chế có cho thưởng thêm không |

**Ô ký:** Trưởng bộ phận ……… · HCNS ……… · Kế toán ……… · Giám đốc ………

## 3. So phương án thưởng Tết
Khi cần ba mức để trình (việc so tổng quỹ sâu hơn giao `hr-mo-phong-quy-luong`):

| Phương án | Cách chia | Ai được | Tổng | So ngân sách |
|---|---|---|---|---|
| 1. Đều | Một mức mỗi người × tháng làm ÷ 12 | Còn làm ngày chi | Công thức | – |
| 2. Theo lương | Tỷ lệ lương tháng × tháng làm ÷ 12 | Như trên | Công thức | – |
| 3. Theo xếp loại | Mức theo loại × tháng làm ÷ 12 | Có xếp loại năm | Công thức | – |

Giả định nào chưa có văn bản thì ghi chữ "giả định" ngay cạnh con số.
