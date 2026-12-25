# Quy tắc và mẫu – hr-quan-ly-van-thu

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R47-01 | Cấp số sau khi có chữ ký; số liên tiếp theo năm, theo loại, theo pháp nhân | CS-SO-VB; VT-02; NĐ 30/2020 Điều 15 (chuẩn tham khảo với doanh nghiệp tư nhân) |
| R47-02 | Đuôi số theo pháp nhân: Máy `-ĐP`, Bao bì `-BBĐP` | VT-02; DL01 (tra trạng thái dòng hậu tố) |
| R47-03 | Phát hiện trùng số: giữ văn bản ban hành trước, cấp lại số cho dự thảo; hai văn bản đều đã ban hành thì hỏi Giám đốc | VT-02 |
| R47-04 | HCNS cấp số cho cả hai pháp nhân | VT-02 |
| R47-05 | Công văn của cơ quan nhà nước: báo trong ngày | VT-03 |
| R47-06 | Công văn không ghi hạn: đề xuất 5 ngày làm việc, HCNS chốt | VT-03 |
| R47-07 | Chỉ đóng dấu văn bản đã ký; mang dấu ra ngoài phải ghi sổ | VT-04 |
| R47-08 | Văn bản sai nội dung thì ban hành bản thay thế; sai thể thức thì đính chính | NĐ 30/2020 Điều 18 (tham khảo) |
| R47-09 | Đặt tên tệp: ngày_phápnhân_số_loại_tên_phiên bản_trạng thái | VT-05 |
| R47-10 | Mất bản gốc: lập biên bản, sao có xác nhận. Hết hạn lưu: lập danh sách, duyệt rồi mới huỷ | VT-05 |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

**Cấp số**

> Số quyết định kế tiếp của Máy: 15/2026/QĐ-ĐP, ngày ký 22/12/2026. Chờ chị đồng ý mới ghi sổ.

| Số | Ngày ký | Loại | Trích yếu | Người ký | Nơi nhận | Hiệu lực | Thay thế | Nơi lưu |
|---|---|---|---|---|---|---|---|---|
| 15/2026/QĐ-ĐP | 22/12/2026 | Quyết định | Bổ nhiệm tổ trưởng kho (TEST03) | Giám đốc | TEST03, HCNS, Kế toán | Từ 01/01/2027 | Không | DL36; tủ 2 ngăn 1 |

**Công văn đến**

| Số đến | Ngày nhận | Cơ quan | Số, ngày văn bản | Tóm tắt | Người xử lý | Hạn trả lời |
|---|---|---|---|---|---|---|
| Đ-012 | 21/12/2026 | Cơ quan BHXH | 456/BHXH, 18/12/2026 | Đề nghị bổ sung hồ sơ 1 người | HCNS | 28/12/2026 (đề xuất) |
