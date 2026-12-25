# Vận hành – hr-bao-cao-bgd

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Quân số, vào, ra | DL12; DL25 chỉ đếm dòng | Số chốt theo cột CHỐT; cột trống thì ghi "chưa chốt" và nêu các nguồn lệch |
| Tuyển dụng | DL16 | Đếm theo trạng thái |
| KPI | DL19 › KY | Chỉ bình quân, số người theo mức |
| Quỹ lương | DL21 | Chỉ dòng tổng, đã duyệt |
| Tuân thủ | DL29; DL33 › VIEC_TON | Mức rủi ro, hạn |
| Sự kiện | DL31 › SU_KIEN | – |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL12, DL16, DL19, DL21, DL25, DL29, DL31, DL33 | Connector Google Sheets | Đọc | Ghi tên bảng chưa đọc được, dừng phần cần bảng đó |
| Trang PDF | Xuất từ Word bằng skill docx, pdf | Chạy mã | Gửi bản Word, nêu chưa xuất được PDF |
| Tệp Word | `scripts/van_ban.py`, skill docx | Chạy mã | Đưa bản chữ để dán vào mẫu |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK07`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Bảng lương chưa duyệt:** để mục quỹ lương trống có lý do và ngày bổ sung.
- **Không có doanh thu:** bỏ tỷ lệ, không thay bằng số đoán.
- **Kỳ trước tính cách khác:** không so, ghi chú.
- **Không đủ ba việc cần quyết:** ghi đúng số việc có, không thêm cho đủ.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Mỗi số khớp nguồn; đọc hết trong hai phút; một trang.
- Mỗi việc cần quyết có phương án, chi phí hoặc nhãn thiếu, hạn.
- Không có dữ liệu cá nhân.

## 5. Tự kiểm
1. Cộng lại quân số: kỳ trước + vào − ra = kỳ này.
2. Tìm tên người, mức lương cá nhân trong bản cuối.
3. Đếm mục thiếu số và nêu ở chat.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Yêu cầu giấu sai sót | DỪNG HẲN | Từ chối, đề xuất cách nêu kèm phương án | – |
| Hai nguồn số lệch | Dừng mục đó | Nêu hai số, giao Skill chủ dữ liệu | HCNS |
| Người nhận không được xem quỹ lương | Dừng phần đó | Bản không có mục quỹ lương | Giám đốc, Tổng Giám đốc |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
