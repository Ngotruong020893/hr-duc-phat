# Vận hành – hr-quan-ly-van-thu

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Văn bản đi | DL04 › VAN_BAN (chủ) | Cột TINH_TRANG_KY và HIEU_LUC là hai việc khác nhau, đọc cả hai |
| Công văn đến | DL04 › VAN_BAN_DEN (chủ) | Mỗi dòng có người xử lý, hạn |
| Biểu mẫu | DL03 (chủ) | Ký hiệu biểu mẫu gắn với văn bản gốc |
| Chính sách | DL08 (chủ) | Chỉ từ văn bản đã ký |
| Bản đã ký, bản chụp | DL36 (chủ, M3) | Danh mục, không chép nội dung ra chat |
| Người ký, uỷ quyền | DL01 › PN-KY-*, PN-UQ | Kiểm ngày hiệu lực của uỷ quyền |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL03, DL04, DL08, DL36; ghi DL03, DL04, DL08, DL36 | Connector Google Sheets | Đọc; ghi đúng trang nêu bên | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK47`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Sổ chưa đủ:** nêu "số lớn nhất thấy trong DL04" và nhắc HCNS so sổ giấy hoặc sổ trên máy trước khi cấp.
- **Sổ có hai kiểu số trong một năm** (số thứ tự như 05/2026 và số theo ngày như 2111/2026): không coi số theo ngày là số lớn nhất; nêu cả hai kiểu, đề xuất số thứ tự kế tiếp, hỏi HCNS chốt một kiểu.
- **Hai văn bản cùng số:** liệt kê cả hai, tình trạng ký, ngày; không tự đổi số.
- **Bản tìm thấy không có chữ ký:** ghi "chưa thấy bản ký", không trả lời là đang có hiệu lực.
- **Tệp khoá mật khẩu, mờ:** ghi tên tệp, phần không đọc được.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Không hai văn bản cùng số trong một pháp nhân, một năm, một loại.
- Mỗi văn bản có bản ký, nơi lưu, hiệu lực; mỗi công văn đến có người và hạn.
- Bản cũ được đánh dấu thay thế.

## 5. Tự kiểm
1. Tìm lại số đề xuất trong DL04 trước khi trả lời.
2. Ngày cấp số không sớm hơn ngày ký.
3. Đuôi số đúng pháp nhân.
4. Không viết "có hiệu lực" cho bản dự thảo.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Cấp số lùi ngày, sửa ngày sổ | DỪNG HẲN | Từ chối, nêu cách ghi ngày hiệu lực đúng | – |
| Hai văn bản đã ban hành trùng số | Dừng cấp số loại đó | Đưa hai bản, đề xuất bản giữ số | Giám đốc, Tổng Giám đốc |
| Huỷ tài liệu | Chờ duyệt | Lập danh sách, căn cứ hạn lưu | Giám đốc, Tổng Giám đốc |
| Người ký không đúng thẩm quyền hoặc uỷ quyền hết hạn | Dừng | Nêu dòng DL01, hỏi | HCNS |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
