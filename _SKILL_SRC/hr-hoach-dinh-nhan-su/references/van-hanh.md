# Vận hành – hr-hoach-dinh-nhan-su

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Định biên, vị trí | DL02 › VI_TRI, DINH_BIEN_<năm> (chủ) | Bản chưa duyệt chỉ tham khảo |
| Người | DL12 | Số chốt tại ngày nêu |
| Năng lực, JD | DL11 | Để xác định người thay |
| Quỹ lương | DL21 | Chỉ tổng, đã duyệt |
| Kế hoạch kinh doanh | Người dùng đưa | Ghi ngày, người đưa |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL02, DL11, DL12, DL21; ghi DL02 | Connector Google Sheets | Đọc; ghi đúng trang nêu bên | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Tệp Word | `scripts/van_ban.py`, skill docx | Chạy mã | Đưa bản chữ để dán vào mẫu |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK08`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Chưa có kế hoạch doanh thu:** ba kịch bản, nêu số nào sẽ làm đổi kết luận.
- **Quân số chưa chốt:** ghi "tạm tính", nêu dòng treo.
- **Không có số khối lượng:** đề nghị đo một tháng, chưa đề nghị tăng người.
- **Hai sơ đồ khác nhau:** nêu ngày, nguồn, hỏi bản đang dùng.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Có + chênh = cần ở từng dòng; chi phí có nguồn hoặc chữ giả định.
- Mỗi đề nghị tăng có thước đo và phương án không tăng.
- Tối đa ba điều xin duyệt.

## 5. Tự kiểm
1. Cộng cột "Có" bằng quân số pháp nhân.
2. Không có tên, mã người ở phần giảm.
3. Kịch bản và số thật không lẫn nhau.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Chọn người cắt theo tuổi, thai sản, ốm | DỪNG HẲN | Từ chối, đưa tiêu chí khách quan theo vị trí | – |
| Giảm nhiều người | Chỉ lập khung | Đề nghị tư vấn pháp lý, chuyển `hr-xu-ly-nghi-viec` khi đã quyết | Giám đốc, Tổng Giám đốc |
| Kế hoạch kinh doanh đổi | Tính lại | Giữ bản cũ, ghi phiên bản | Giám đốc, Tổng Giám đốc |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
