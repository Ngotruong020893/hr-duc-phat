# Vận hành – hr-giai-dap-nhan-vien

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Chính sách | DL08 | Chỉ dòng ĐÃ DUYỆT, đúng pháp nhân |
| Văn bản | DL04 | Có bản ký, còn hiệu lực |
| Quyền theo luật | DL05, DL06 | Chỉ dòng ĐÃ TRA |
| Phép của người hỏi | DL18 › PHEP_NAM | Chỉ một dòng của chính người đó |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL04, DL05, DL08, DL18 | Connector Google Sheets | Đọc | Ghi tên bảng chưa đọc được, dừng phần cần bảng đó |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK51`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Chính sách trống hoặc chờ duyệt:** trả lời "chưa có mức chính thức", không nêu con số dự thảo cho nhân viên.
- **Không biết người hỏi thuộc công ty nào:** hỏi HCNS một câu.
- **Sổ phép chưa có dữ liệu:** hướng dẫn cách tính chung, hẹn ngày báo số chính xác.
- **Hai văn bản trả lời khác nhau:** dừng, báo HCNS, không gửi.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Dưới 120 chữ; trả lời ngay câu đầu; có việc phải làm và người liên hệ.
- Đúng pháp nhân, có nguồn đang hiệu lực, hoặc nói rõ chưa có quy định.

## 5. Tự kiểm
1. Đếm số chữ.
2. Người hỏi đọc một lần có hiểu và biết làm gì không.
3. Không có thông tin của người khác.
4. Không có con số từ dự thảo trong tin gửi nhân viên.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Hỏi thông tin người khác | DỪNG HẲN | Từ chối lịch sự, không nêu lý do gây nghi ngờ | – |
| Bức xúc, tố cáo, quấy rối | Dừng | Chuyển `hr-giai-quyet-khieu-nai` ngay | HCNS |
| Chưa có quy định | Trả lời tạm | Ghi việc cần quyết, hẹn ngày | Giám đốc, Tổng Giám đốc |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
