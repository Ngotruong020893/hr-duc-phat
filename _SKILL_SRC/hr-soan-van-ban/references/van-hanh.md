# Vận hành – hr-soan-van-ban

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Pháp nhân, người ký | DL01 | Dòng mâu thuẫn thì hỏi trước khi soạn phần ký |
| Mẫu | DL03 | Mẫu còn dự thảo vẫn dùng làm khung, ghi rõ |
| Văn bản làm căn cứ | DL04 | Chỉ dẫn số khi có trong sổ |
| Người được xác nhận | DL12, DL14; bảng lương người dùng đưa | Mức lương là M3 |
| Chính sách, mức chi | DL08 | Theo trạng thái dòng |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL01, DL03, DL04, DL12 | Connector Google Sheets | Đọc | Ghi tên bảng chưa đọc được, dừng phần cần bảng đó |
| Tệp Word | `scripts/van_ban.py`, skill docx | Chạy mã | Đưa bản chữ để dán vào mẫu |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK46`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Chưa có báo giá:** vẫn dựng tờ trình, để chỗ trống có nhãn, nêu cần mấy báo giá, ai xin; không ghi "Giám đốc duyệt được ngay".
- **Gấp trong ngày:** làm bản ngắn, ghi việc bổ sung sau.
- **Không rõ pháp nhân hoặc người ký:** hỏi, vì sai là phải làm lại toàn bộ.
- **Mức lương hai nguồn khác nhau:** không cấp giấy xác nhận tới khi chốt.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Đọc dòng đầu biết cần quyết gì; một trang; tờ trình có hai phương án trở lên.
- Mọi con số có nguồn hoặc có nhãn cần bổ sung.
- Phần ký đúng chức danh, đúng pháp nhân; số văn bản để trống.

## 5. Tự kiểm
1. Đếm chỗ `[CẦN BỔ SUNG]` và nêu đúng số đó ở dòng đầu.
2. Số tiền có bằng chữ khớp số.
3. Không có tên pháp nhân kia sót lại.
4. Không có điều luật chưa tra.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Xác nhận khống lương, chức vụ, thời gian | DỪNG HẲN | Từ chối, đề nghị xác nhận số thật | – |
| Tờ trình xin chi khi chưa có báo giá | Làm nháp | Giữ chỗ trống, ghi chưa trình được | HCNS |
| Văn bản ràng buộc công ty với bên ngoài | Chờ kiểm | Qua `hr-kiem-phap-ly` trước khi ký | Người ký |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
