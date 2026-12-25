# Quy tắc và mẫu – hr-giai-dap-nhan-vien

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra · 3 Giải thích phiếu lương cho nhân viên

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R51-01 | Chỉ dùng dòng ĐÃ DUYỆT và văn bản đang hiệu lực của đúng pháp nhân | QH-06; SKILL-REGISTRY thẻ 51 |
| R51-02 | Dưới 120 chữ, lời thường, không trích luật dài | SKILL-REGISTRY thẻ 51 |
| R51-03 | Lương, hồ sơ chỉ trả đúng chủ nhân, qua kênh riêng | LT-03; QH-06 |
| R51-04 | Chưa có quy định thì nói chưa có, nêu người và ngày trả lời | QH-06 |
| R51-05 | Phiếu lương sai: báo trong 3 ngày làm việc theo quy định phiếu lương | VB-137 (Máy), VB-136 (Bao bì), thay VB-092, VB-029; CS-PHIEULUONG. Các dòng này còn CHỜ DUYỆT thì áp dụng R51-09 |
| R51-06 | Phép năm theo tham số luật khi chính sách công ty chưa duyệt | TS-PHEP-*; CS-PHEP |
| R51-07 | Ngày lễ, Tết theo tham số; lịch công ty chỉ báo khi đã duyệt | TS-LE; CS-TET-2027 |
| R51-08 | Không hứa thay người quyết | QH-06 |
| R51-09 | Không khoá khi nội quy, quy chế còn dự thảo: trả lời phần có căn cứ khác (chính sách đã duyệt, luật đã tra, số liệu của chính người hỏi); phần chỉ có trong dự thảo thì nói chưa có quy định chính thức | xác nhận nội bộ 23/12/2026 |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

**Tin gửi nhân viên (58 chữ)**

> Chào em, năm nay em được 12 ngày phép, đã nghỉ 8 ngày, còn 4 ngày. Muốn nghỉ, em gửi đơn cho trưởng kho trước 3 ngày làm việc nhé. Nghỉ từ 3 ngày liền thì báo sớm hơn. Có gì chưa rõ em nhắn chị ở phòng HCNS.

**Dòng riêng cho HCNS:** số phép lấy từ DL18 ngày 20/12/2026; thời hạn báo trước theo dự thảo thời giờ, chưa ký: bỏ câu này nếu chị chưa áp dụng. Gửi riêng, không gửi nhóm.

**Khi chưa có quy định**

> Chào em, mức hỗ trợ cưới hỏi công ty đang rà lại, chưa có mức chính thức. Theo luật, em được nghỉ 3 ngày có lương khi kết hôn. Chị hỏi Giám đốc và trả lời em trước thứ Sáu này nhé.

## 3. Giải thích phiếu lương cho nhân viên
| Dòng | Nói đơn giản |
|---|---|
| Lương theo công | Lương tháng chia công chuẩn, nhân ngày em làm |
| Làm thêm | Giờ làm thêm nhân tiền một giờ nhân hệ số ngày thường, ngày nghỉ, ngày lễ |
| KPI | Phần thưởng theo điểm đã ký; chưa tới mức tối thiểu thì tháng đó không có |
| Bảo hiểm trừ | Phần em đóng để hưởng lương hưu, ốm, thai sản, thất nghiệp, khám bệnh |
| Thuế | Chỉ trừ khi thu nhập còn lại sau giảm trừ lớn hơn 0 |
| Thực lĩnh | Số tiền về tài khoản |

Số cụ thể luôn lấy từ phiếu của chính người hỏi.
