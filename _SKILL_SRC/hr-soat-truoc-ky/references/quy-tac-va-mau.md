# Quy tắc và mẫu – hr-soat-truoc-ky

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra · 3 Danh sách soát theo sáu nhóm

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R05-01 | Soát đủ sáu nhóm: pháp nhân và người ký; số hiệu, ngày; tên, mã; số tiền; căn cứ; phụ lục | VT-06 |
| R05-02 | CHẶN: gây hậu quả tiền hoặc pháp lý. CẦN SỬA: sai dữ kiện không gây hậu quả ngay. GỢI Ý: câu chữ, trình bày | VT-06; SKILL-REGISTRY thẻ 05 |
| R05-03 | Chức danh ký phải khớp dòng của đúng loại văn bản, đúng pháp nhân; dòng XUNG ĐỘT thì dừng phần ký và hỏi; người khác ký phải có uỷ quyền còn hạn | DL01 › PN-KY-*, PN-UQ |
| R05-04 | Người soạn không tự soát trong cùng phiên | VT-06 |
| R05-05 | Số văn bản trùng: CHẶN, chuyển văn thư | VT-06; DL04 |
| R05-06 | Không ghi đè tệp gốc | VT-06 |
| R05-07 | Hợp đồng phải đủ mười nội dung chủ yếu; thiếu mục nào nêu mục đó, phần đúng luật giao Skill pháp lý | VB-093, VB-030; BLLĐ Điều 21 |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

> **Chưa trình.** 1 CHẶN, 2 CẦN SỬA, 1 GỢI Ý.

| Mức | Vị trí (trích nguyên văn) | Vấn đề | Câu sửa |
|---|---|---|---|
| CHẶN | Trang 1, Bên A: "Công ty TNHH … (Máy)" | Hợp đồng của Bao bì nhưng còn tên pháp nhân Máy | Thay bằng tên, mã số thuế, địa chỉ Bao bì theo DL01 |
| CẦN SỬA | Điều 2: "từ 01/01/2026 đến 31/12/2027" | Thời hạn 24 tháng nhưng câu trên ghi 12 tháng | Chọn một, hỏi người đề nghị |
| CẦN SỬA | Phụ lục 1 được nhắc, tệp không có | Thiếu phụ lục | Đính kèm hoặc bỏ câu dẫn |
| GỢI Ý | Điều 5 | Câu dài 4 dòng | Tách thành hai câu |

**Không kiểm tra được:** mức lương ở Điều 3 vì chưa có quyết định lương của TEST05. Cần HCNS đưa quyết định.

## 3. Danh sách soát theo sáu nhóm
- **Pháp nhân, người ký:** tên đủ, mã số thuế, địa chỉ, tài khoản, chức danh, uỷ quyền còn hạn, không sót chữ của pháp nhân kia ở đầu trang, chân trang, tên tệp.
- **Số hiệu, ngày:** số đúng khuôn, không trùng, ngày ký không trước ngày của văn bản được dẫn, ngày hiệu lực hợp lý, thứ trong tuần khớp ngày.
- **Tên, mã:** mã nhân sự khớp DL12, một người viết một kiểu trong cả bài.
- **Số tiền:** số và chữ khớp, tổng bằng cộng dòng, đơn vị, kỳ áp dụng.
- **Căn cứ:** văn bản được dẫn có trong DL04, số và ngày đúng; hiệu lực pháp luật giao `hr-kiem-phap-ly`.
- **Phụ lục, tham chiếu:** phụ lục có đủ, số điều được dẫn tồn tại, chỗ trống `……` đã điền, không còn ghi chú nháp.
