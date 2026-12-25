# Quy tắc và mẫu – hr-xu-ly-ky-luat

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra · 3 Thứ tự hỏi trước khi kết luận

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R41-01 | Chỉ xử lý hành vi có trong nội quy đang hiệu lực, hợp đồng hoặc luật | BLLĐ Điều 127; QH-11 |
| R41-02 | Bốn hình thức: khiển trách; kéo dài thời hạn nâng lương; cách chức; sa thải | BLLĐ Điều 124; TS-KYLUAT-NANGLUONG |
| R41-03 | Một hành vi một hình thức; nhiều hành vi thì hình thức cao nhất ứng với hành vi nặng nhất | BLLĐ Điều 122 |
| R41-04 | Thời hiệu theo tham số; vụ tài chính, tài sản, bí mật có thời hiệu dài hơn; hết thời gian tạm dừng được kéo dài theo tham số | TS-KYLUAT-THOIHIEU, TS-KYLUAT-THOIHIEU-TS, TS-KYLUAT-KEODAI |
| R41-05 | Thông báo họp trước ít nhất số ngày làm việc theo tham số; có tổ chức đại diện, người lao động, luật sư nếu có | TS-KYLUAT-HOP; NĐ 145/2020 Điều 70 |
| R41-06 | Sa thải chỉ trong các trường hợp luật liệt kê; tự ý bỏ việc tính theo số ngày cộng dồn | BLLĐ Điều 125; TS-KYLUAT-SATHAI-30, TS-KYLUAT-SATHAI-365 |
| R41-07 | Tạm đình chỉ có thời hạn, có tạm ứng lương | TS-KYLUAT-DINHCHI, TS-KYLUAT-DINHCHI-DB, TS-KYLUAT-DINHCHI-LUONG |
| R41-08 | Xoá kỷ luật theo thời gian tham số; nhắc trước 15 ngày | TS-KYLUAT-XOA-*; VB-078, VB-015 |
| R41-09 | Không phạt tiền, không cắt lương | BLLĐ Điều 127 |
| R41-10 | Bồi thường: thiệt hại không nghiêm trọng do sơ suất, giá trị dưới ngưỡng, thì tối đa theo tham số và khấu trừ dần; trường hợp khác theo hợp đồng trách nhiệm hoặc thời giá | BLLĐ Điều 129; TS-BOITHUONG-NGUONG, TS-BOITHUONG-TRAN, TS-BOITHUONG-THOIHIEU |
| R41-11 | Bốn chứng từ khi ra quyết định: biên bản hoặc chứng cứ, tường trình, thông báo họp, biên bản họp | SKILL-REGISTRY thẻ 41; VB-078, VB-015 |
| R41-12 | Quy trình bảy bước, lưu trong 3 ngày làm việc | VB-078, VB-015 |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

> Chưa được xử lý kỷ luật TEST04: nội quy của Máy chưa có hiệu lực. Vẫn làm được: lập biên bản hỏng máy, tường trình, xác định thiệt hại. Hết thời hiệu bồi thường: 14/06/2027.

| Bước | Ai | Văn bản | Hạn | Trạng thái |
|---|---|---|---|---|
| Lập biên bản sự việc | Trưởng kho, HCNS | BM01-KL | 23/12/2026 | Đã có |
| Tường trình | TEST04 | BM06-KL | 25/12/2026 | Chưa |
| Xác định giá trị thiệt hại | HCNS, Kế toán | Bảng giá trị, hoá đơn sửa | 06/01/2027 | Chưa |
| Thông báo họp | HCNS | BM02-KL | Trước họp đủ ngày theo TS-BOITHUONG-HOP | Chờ |

| Chứng cứ | Có hay thiếu | Lấy ở đâu |
|---|---|---|
| Biên bản hỏng máy có chữ ký | Có | HCNS giữ |
| Ảnh, giờ camera | Thiếu | Người quản lý camera, trước khi bị ghi đè |
| Giá trị còn lại | Thiếu | DL30, Kế toán |

## 3. Thứ tự hỏi trước khi kết luận
1. Nội quy có hiệu lực ngày đó chưa? 2. Hành vi có trong nội quy không, điều mấy? 3. Còn thời hiệu không? 4. Người đó có thuộc diện tạm dừng không? 5. Đã nghe người đó nói chưa? 6. Chứng cứ độc lập với lời kể là gì? 7. Trường hợp tương tự trước đây xử lý thế nào?

**Câu nhắc nhở khi chưa kỷ luật được:** "Ngày …, em … (việc cụ thể). Việc này ảnh hưởng … Công ty đề nghị từ nay … Em có vướng gì cần công ty hỗ trợ?" Ghi vào sổ trao đổi, không gọi là khiển trách.
