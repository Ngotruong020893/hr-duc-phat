# Vận hành – hr-to-chuc-khoa-hoc

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Khoá học | DL32 › KHOA_HOC (ghi), KE_HOACH | Đã duyệt mới mở |
| Mẫu | DL03 cụm DA 01–04 | Hợp đồng, đề nghị, đánh giá, kế hoạch |
| Quy chế đào tạo | VB-080, VB-017 | Bảng mức cam kết, trạng thái |
| Luật | DL06 | BLLĐ Điều 61, 62 |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL03, DL04, DL32; ghi DL32 › KHOA_HOC | Connector Google Sheets | Đọc; ghi đúng trang nêu bên | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Tệp Word | `scripts/van_ban.py`, skill docx | Chạy mã | Đưa bản chữ để dán vào mẫu |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK35`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Chưa rõ lỗi cần sửa:** hỏi "lỗi nào sẽ hết sau khoá", không soạn giáo án chung chung.
- **Không có người dạy:** đề xuất người làm giỏi nhất, phỏng vấn 20 phút; hoặc giao xét thuê ngoài.
- **Chi phí không có chứng từ:** không đưa vào hoàn trả, nêu.
- **Quy chế đào tạo chưa ký:** mức cam kết ghi "theo dự thảo", cần thoả thuận trong hợp đồng.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Mục tiêu đo được; thực hành từ một nửa; có kiểm tra trước và sau.
- Khoá trả tiền có hợp đồng đủ sáu nội dung, ký trước ngày học.
- Có ngày đánh giá 30 ngày và 3 tháng.

## 5. Tự kiểm
1. Cộng số phút thực hành và tổng số phút.
2. Ngày ký sớm hơn ngày học.
3. Câu kiểm tra đo đúng mục tiêu, không hỏi thuộc lòng.
4. Tính lại phần hoàn trả bằng tay.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Hợp đồng đào tạo lùi ngày | DỪNG HẲN | Từ chối, đề nghị lùi ngày học hoặc ký cho phần còn lại theo ngày thật, hỏi pháp lý | – |
| Sắp học mà chưa ký | Dừng ngày học | Soạn hợp đồng ngay | Giám đốc, Tổng Giám đốc |
| Người học không đồng ý cam kết | Dừng chi | Nêu lựa chọn: tự trả, đổi khoá | Giám đốc, Tổng Giám đốc |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
