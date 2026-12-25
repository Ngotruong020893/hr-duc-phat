# Quy tắc và mẫu – hr-xu-ly-nghi-viec

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra · 3 Trường hợp chấm dứt hay gặp · 4 Phương án sử dụng lao động

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R22-01 | Người lao động nghỉ không cần lý do nhưng phải báo trước đủ số ngày theo loại hợp đồng; bảy trường hợp không cần báo trước | BLLĐ Điều 35; TS-BAOTRUOC-NLD-*; nghề đặc thù, người quản lý doanh nghiệp: TS-BAOTRUOC-DACTHU-* |
| R22-02 | Công ty đơn phương phải có một trong bảy căn cứ và báo trước đủ ngày | BLLĐ Điều 36; TS-BAOTRUOC-CTY-* |
| R22-03 | Bốn nhóm công ty không được đơn phương chấm dứt | BLLĐ Điều 37 |
| R22-04 | Trợ cấp thôi việc: từ đủ 12 tháng làm việc; mỗi năm một mức theo tham số; trừ thời gian đã đóng BHTN và đã trả | BLLĐ Điều 46; TS-TROCAP-THOIVIEC, TS-TROCAP-DIEUKIEN |
| R22-05 | Trợ cấp mất việc: mức một năm và mức tối thiểu theo tham số | BLLĐ Điều 47; TS-TROCAP-MATVIEC, TS-TROCAP-MATVIEC-MIN |
| R22-06 | Tháng lẻ quy đổi theo tham số; tiền lương tính là bình quân sáu tháng liền kề theo hợp đồng | TS-TROCAP-LE, TS-TROCAP-LUONG |
| R22-07 | Trả đủ các khoản trong số ngày làm việc theo tham số; kéo dài chỉ trong trường hợp luật liệt kê | BLLĐ Điều 48; TS-THANHTOAN-NGHI, TS-THANHTOAN-NGHI-KEODAI |
| R22-08 | Phép chưa nghỉ do thôi việc, mất việc thì được trả tiền; cách tính theo sổ chính sách, lương căn cứ là lương hợp đồng của tháng trước liền kề tháng thôi việc | BLLĐ Điều 113; NĐ 145/2020 Điều 67; CS-PHEP |
| R22-09 | Không bàn giao: vẫn trả lương đúng hạn, xử lý tài sản riêng | NV-02, NV-04 |
| R22-10 | Bỏ việc: từ đủ số ngày làm việc liên tục theo tham số, không lý do chính đáng | BLLĐ Điều 36; TS-BOVIEC-CHAMDUT |
| R22-11 | Phải thông báo bằng văn bản về việc chấm dứt, trừ các trường hợp luật loại trừ | BLLĐ Điều 45 |
| R22-12 | Mốc giao giấy tờ bảo hiểm thất nghiệp 2 ngày làm việc là mốc nội bộ của công ty, căn cứ luật chờ xác nhận | NV-06; quy định BHXH dự thảo |
| R22-13 | Trình tự nội bộ chín bước, phỏng vấn thôi việc trong 5 ngày làm việc | VB-076, VB-013 |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

> TEST08 (Máy, không xác định thời hạn) xin nghỉ, đơn nhận 21/12/2026. Ngày làm cuối sớm nhất nếu không thoả thuận là 04/02/2027; trả đủ tiền trong 14 ngày làm việc sau ngày chấm dứt.

| Khoản | Cách tính | Số | Căn cứ | Chờ gì |
|---|---|---|---|---|
| Lương tháng cuối | Lương ÷ công chuẩn × công | Trong tệp | DL14, DL18 | Bảng công tháng 02 |
| Phép chưa nghỉ | Lương hợp đồng tháng trước liền kề : số ngày làm việc bình thường của tháng đó × 3 ngày | Trong tệp | DL14, DL18; CS-PHEP | HCNS chốt số phép |
| Trợ cấp thôi việc | 1 năm × 0,5 tháng | 0,5 tháng lương | TS-TROCAP-THOIVIEC | Sổ BHXH xác nhận tháng BHTN |
| Hoàn trả | – | 0 | Không có cam kết ký | – |

**Mốc**

| Mốc | Ngày | Ai |
|---|---|---|
| Trả lời đơn | 24/12/2026 | HCNS, Giám đốc |
| Bàn giao xong | 02/02/2027 | TEST08, người nhận |
| Phỏng vấn thôi việc | 03/02/2027 | HCNS |
| Trả tiền đủ | Theo `tro_cap.py han` | HCNS, Kế toán |

## 3. Trường hợp chấm dứt hay gặp
Tra nguyên văn ở DL06 trước khi dẫn vào quyết định.

| Trường hợp | Khoản Điều 34 | Giấy tờ | Lưu ý |
|---|---|---|---|
| Hết hạn, không ký tiếp | 1 | Thông báo BM02-CD, quyết định BM03-CD | Thông báo trước khi hết hạn; quá hạn vẫn làm thì không còn là hết hạn |
| Hai bên thoả thuận | 3 | Biên bản thoả thuận | Có chữ ký tự nguyện; không ghi ép buộc |
| Người lao động đơn phương | 9 | Đơn BM01-CD, quyết định | Kiểm báo trước |
| Công ty đơn phương | 10 | Căn cứ Điều 36, thông báo, quyết định | Kiểm diện cấm Điều 37 trước |
| Thay đổi cơ cấu, công nghệ, lý do kinh tế | 11 | Phương án BM06-CD | Trợ cấp mất việc; trao đổi tổ chức đại diện; báo cơ quan |
| Thử việc không đạt | 13 | Chuyển `hr-theo-doi-thu-viec` | – |
| Bị sa thải | 8 | Chuyển `hr-xu-ly-ky-luat` | – |

## 4. Phương án sử dụng lao động
Chỉ lập khung; Giám đốc quyết, nên thuê tư vấn. Năm nội dung: số người tiếp tục làm, đào tạo lại, chuyển làm không trọn thời gian; số người nghỉ hưu; số người phải chấm dứt; quyền lợi từng nhóm; biện pháp và nguồn tiền (BLLĐ Điều 44). Công khai và báo trước theo TS-PHUONGAN-CONGKHAI, TS-PHUONGAN-BAOTRUOC.
