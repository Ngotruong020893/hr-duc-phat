# Quy tắc và mẫu – hr-giai-quyet-khieu-nai

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra · 3 Nội dung bắt buộc của văn bản

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R40-01 | Ghi nhận trong một ngày làm việc, có mã vụ | SKILL-REGISTRY thẻ 40; QH-07 |
| R40-02 | Thụ lý, giải quyết, gửi quyết định trong số ngày theo tham số; vụ phức tạp có hạn dài hơn | TS-KHIEUNAI-THULY, TS-KHIEUNAI-GIAIQUYET, TS-KHIEUNAI-GIAIQUYET-PT, TS-KHIEUNAI-GUI |
| R40-03 | Thời hiệu khiếu nại theo tham số, tính từ ngày biết việc | TS-KHIEUNAI-THOIHIEU |
| R40-04 | Phản ánh về HCNS hoặc Giám đốc ở Công ty Máy: Phó Giám đốc thụ lý, trình thẳng người quyết. Bao bì chưa có người thụ lý thay: hỏi Tổng Giám đốc. DL01 › PN-THULYTHAY đã có giá trị duyệt thì theo dòng đó | DL01 › PN-THULYTHAY; bảng thiết kế 53 Skill 17/12/2026, mục 7.2; QH-07 |
| R40-05 | Người bị phản ánh không tham gia xác minh | QH-07; VB-079, VB-016 |
| R40-06 | Chỉ người thụ lý xem hồ sơ; không trả đũa | QH-07; VB-079, VB-016 |
| R40-07 | Tổ xác minh từ ba người, có đại diện người lao động; vụ quấy rối có người cùng giới | VB-079, VB-016 |
| R40-08 | Báo cáo xác minh đủ bảy nội dung; quyết định giải quyết đủ chín nội dung | NĐ 24/2018 Điều 21, 23 |
| R40-09 | Trước khi quyết định phải đối thoại khi yêu cầu và kết quả xác minh còn khác nhau | NĐ 24/2018 Điều 22 |
| R40-10 | Ẩn danh: vẫn ghi, xác minh phần kiểm được | QH-07 |
| R40-11 | Rút khiếu nại: có văn bản, ra thông báo đình chỉ | NĐ 24/2018 Điều 8 |
| R40-12 | Người phản ánh không muốn làm lớn: giải thích quyền, ghi lại lựa chọn | QH-08 |
| R40-13 | Người quyết: Giám đốc (Máy), Tổng Giám đốc (Bao bì). Giám đốc bị phản ánh: Tổng Giám đốc quyết. Tổng Giám đốc bị phản ánh: chưa chốt người quyết, dừng và hỏi. Trước khi ghi người quyết, tra DL01 › PN-DAIDIEN và DL12 xem hai chức danh có phải cùng một người; cùng người thì coi là Tổng Giám đốc bị phản ánh | DL01 › PN-NGUOIDUYET; xác nhận nội bộ 23/12/2026 |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

> Hôm nay phải làm: ghi nhận vụ KN-003, gửi thông báo thụ lý chậm nhất 31/12/2026 (thứ Bảy là ngày làm việc theo DL08 › CS-GIOLAM). Người thụ lý: HCNS (không liên quan HCNS, Giám đốc). Người quyết: Giám đốc.

| Mục | Nội dung |
|---|---|
| Mã vụ, ngày nhận | KN-003, 23/12/2026 |
| Loại | Khiếu nại về tiền làm thêm tháng 11 |
| Người phản ánh muốn | "Tính lại 6 giờ tối ngày 14/11" (nguyên văn) |
| Hạn | Thụ lý, giải quyết theo TS-KHIEUNAI-* |

| Ngày | Sự việc | Nguồn | Đã kiểm |
|---|---|---|---|
| 14/11/2026 | Làm thêm 6 giờ theo lời người phản ánh | Lời kể | Chưa |
| 10/12/2026 | Phiếu lương ghi 0 giờ | Phiếu lương | Có |

**Thiếu:** phiếu làm thêm BM01-TG, xác nhận của trưởng kho.
**Hỏi trưởng kho:** Tối 14/11 kho có làm việc gì? Ai có mặt, tới mấy giờ? Phiếu làm thêm lập khi nào?

## 3. Nội dung bắt buộc của văn bản
**Báo cáo xác minh (bảy nội dung):** đối tượng; thời gian xác minh; người tiến hành; nội dung xác minh; kết quả xác minh; kết luận; kiến nghị.

**Quyết định giải quyết (chín nội dung):** ngày ra quyết định; tên, địa chỉ hai bên; nội dung khiếu nại; kết quả xác minh; kết quả đối thoại nếu có; căn cứ; kết luận đúng, đúng một phần hay sai; giữ, sửa, huỷ quyết định hoặc hành vi; quyền khiếu nại tiếp, khởi kiện và nơi nhận.

Đối chiếu nguyên văn ở DL06 trước khi dùng.

**Câu nhận đơn (gửi người phản ánh):** "Công ty đã nhận phản ánh của anh/chị ngày … Người phụ trách là … Thông tin của anh/chị được giữ kín. Anh/chị sẽ nhận trả lời trước ngày …"
