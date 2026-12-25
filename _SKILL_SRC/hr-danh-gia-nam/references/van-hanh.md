# Vận hành – hr-danh-gia-nam

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| KPI tháng, đánh giá năm | DL19 › KỲ, NĂM | Trang NĂM do Skill này ghi |
| Người, thời gian làm | DL12, DL15 | Đổi bộ phận, nghỉ dài |
| Kỷ luật còn hiệu lực | DL25 › KY_LUAT | Chỉ có hay không, hạn |
| Khoá học | DL32 | Kết quả sau khoá |
| Nâng bậc, thưởng | DL08 › CS-NANGBAC, CS-THUONG13 | Dòng xung đột thì nêu |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL08, DL12, DL15, DL19, DL25, DL32; ghi DL19 › NĂM | Connector Google Sheets | Đọc; ghi đúng trang nêu bên | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Tệp Word | `scripts/van_ban.py`, skill docx | Chạy mã | Đưa bản chữ để dán vào mẫu |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK26`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Chỉ có KPI vài tháng:** ghi "7/12 tháng", không quy đổi, nêu ai giữ các tháng còn lại.
- **Chưa có tiêu chí xếp loại:** đề xuất bộ ở mục 3, xin duyệt; kết quả là "xếp loại thử".
- **Nhận xét không có ví dụ:** trả lại, hỏi "việc nào, ngày nào".
- **Hai quản lý chấm chênh nhau:** ghi cả hai, đề nghị trao đổi.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Mỗi người có số tháng, hai việc cụ thể, ý kiến người lao động.
- Cùng tiêu chí; chênh lệch có giải thích.
- Danh sách nâng bậc, khen thưởng ghi điều kiện từng người.

## 5. Tự kiểm
1. Bình quân chỉ chia cho số tháng có số.
2. Không có lý do thai sản, ốm đau trong phần trừ điểm.
3. Số phiếu bằng số người trong danh sách.
4. Lời nhận xét nói việc, không nói tính cách.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Hạ loại vì thai sản, ốm, khiếu nại | DỪNG HẲN | Từ chối, loại tháng nghỉ khỏi mẫu số | – |
| Tiêu chí chưa duyệt mà muốn công bố | Dừng | Chỉ lưu bản thử | Giám đốc, Tổng Giám đốc |
| Người lao động không đồng ý | Ghi nhận | Xem lại trong 5 ngày | Quản lý, Giám đốc |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
