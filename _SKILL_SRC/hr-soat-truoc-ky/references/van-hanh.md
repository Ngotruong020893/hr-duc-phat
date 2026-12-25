# Vận hành – hr-soat-truoc-ky

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Pháp nhân, người ký, uỷ quyền | DL01 | Dòng XUNG ĐỘT thì không chọn, ghi vào mục không kiểm tra được |
| Mẫu gốc | DL03 | So khung, không so nội dung riêng |
| Số hiệu đã dùng | DL04 › VAN_BAN | Bắt trùng số |
| Tên, mã, pháp nhân, trạng thái | DL12 | – |
| Mức lương, quyết định | Tệp nguồn người dùng đưa | Mức M3; không chép ra chat ngoài dòng cần sửa |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL01, DL03, DL04, DL12 | Connector Google Sheets | Đọc | Ghi tên bảng chưa đọc được, dừng phần cần bảng đó |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK05`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Không có nguồn để đối chiếu một con số:** ghi vào "Không kiểm tra được", kết luận "Chưa trình" nếu con số đó là tiền hoặc ngày hiệu lực.
- **Bản chụp mờ:** nêu trang, dòng không đọc được; không đoán chữ.
- **Người đại diện đang mâu thuẫn nguồn:** nêu hai nguồn, hỏi; mức CHẶN.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Đọc hết tệp và phụ lục; mỗi lỗi có vị trí, câu sửa.
- Mức CHẶN chỉ dùng cho lỗi gây hậu quả tiền hoặc pháp lý.
- Dòng đầu là kết luận kèm số lỗi.

## 5. Tự kiểm
1. Số lỗi ở dòng đầu bằng số dòng bảng.
2. Mỗi vị trí trích đúng nguyên văn trong tệp.
3. Không có câu khẳng định đúng luật.
4. Mục không kiểm tra được đã nêu ai cần đưa gì.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Yêu cầu sửa ngày ký lùi | DỪNG HẲN | Từ chối, nêu cách đúng | – |
| Văn bản do chính phiên này soạn | Nêu một dòng rủi ro | Đề nghị phiên khác hoặc người khác soát; vẫn làm nếu người dùng yêu cầu và ghi rõ | HCNS |
| Còn lỗi CHẶN nhưng muốn trình ngay | Nêu rủi ro | Trình kèm bảng lỗi | Người ký |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
