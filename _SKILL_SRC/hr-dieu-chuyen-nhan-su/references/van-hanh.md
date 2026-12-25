# Vận hành – hr-dieu-chuyen-nhan-su

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Biến động | DL15 › BIEN_DONG (chủ, M3) | Mỗi thay đổi một dòng, giữ dòng cũ |
| Hợp đồng đang hiệu lực | DL14 | Lấy ngày hết hạn, nơi làm |
| Bậc, mức lương | DL09b (M3) | Chỉ dòng người đang làm |
| Chính sách nâng bậc, người làm chung | DL08 › CS-NANGBAC, CS-6NGUOI | Dòng xung đột thì nêu, không áp |
| Tham số chuyển việc | DL05 › TS-CHUYENVIEC-*, TS-LTT | Tại ngày hiệu lực |
| Người ký quyết định | DL01 › PN-KY-QĐ | Chưa thống nhất thì hỏi, không tự chọn |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL03, DL05, DL08, DL09b, DL12, DL14, DL15; ghi DL15 | Connector Google Sheets | Đọc; ghi đúng trang nêu bên | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Ngày báo trước, số ngày chuyển tạm | `scripts/ngay_lam_viec.py` | Chạy mã | Đếm tay trên lịch, ghi "chưa kiểm bằng script" |
| Tham số tại ngày hiệu lực | `scripts/tham_so.py` | Chạy mã | Đọc tay dòng ĐÃ TRA |
| Tệp Word | `scripts/van_ban.py`, skill docx | Chạy mã | Đưa bản chữ để dán vào mẫu |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK21`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Chưa có ngày hiệu lực:** hỏi; nêu ngày sớm nhất hợp lệ theo báo trước và hạn chốt lương.
- **Chưa hỏi người lao động:** soạn được bản nháp, ghi bước lấy đồng ý là điều kiện trước khi ký.
- **Mức lương hiện tại hai nguồn khác nhau:** nêu cả hai, dừng dòng tiền.
- **Hai số quyết định cho một chức vụ:** nêu, giao văn thư xác định bản còn hiệu lực.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Hai văn bản cùng ngày, cùng số tiền; phụ lục không đụng thời hạn.
- Đủ chữ ký hai bên trước khi báo lương; mỗi người một văn bản.
- Việc kéo theo có người, hạn, Skill nhận.

## 5. Tự kiểm
1. So từng con số giữa quyết định và phụ lục.
2. Cộng lại số ngày chuyển tạm trong năm.
3. Tên biểu mẫu đúng loại quyết định.
4. Không có mức lương của người khác trong tệp.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Hạ lương chưa có đồng ý, điều chuyển ép nghỉ | DỪNG HẲN | Từ chối, đưa cách thoả thuận hợp lệ | – |
| Quá số ngày chuyển tạm | Dừng | Xin đồng ý bằng văn bản | Người lao động, Giám đốc |
| Chuyển sang pháp nhân kia | Dừng | Chuyển `hr-kiem-phap-ly` | Hai người đại diện pháp nhân |
| Chưa có bản duyệt | Làm nháp | Đóng dấu chữ CHỜ DUYỆT ở đầu | Giám đốc, Tổng Giám đốc |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
