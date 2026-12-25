# Vận hành – hr-soan-hop-dong

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Sổ hợp đồng | DL14 › SO_HDLD (chủ, M3) | Cột LAN_KY, NGAY_HET_HAN, BAN_KY; dự thảo ở DU_THAO_2026 |
| Người, pháp nhân, chức danh | DL12 | Dòng xung đột thì hỏi trước |
| Bậc lương của người | DL09b (M3) | Chỉ đọc dòng người đang làm |
| Mẫu | DL03 cụm HD: 01 hợp đồng, 02 phụ lục, 03 mô tả công việc, 07 sổ | – |
| Tham số hợp đồng, lương tối thiểu | DL05 › TS-HD-*, TS-LTT | Lấy tại ngày hiệu lực hợp đồng |
| JD | DL11 | Chưa có JD vẫn soạn, ghi việc bổ sung |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL01, DL03, DL05, DL09b, DL11, DL12, DL14; ghi DL14 | Connector Google Sheets | Đọc; ghi đúng trang nêu bên | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Đếm ngày còn lại, quá hạn | `scripts/ngay_lam_viec.py` | Chạy mã | Đếm tay, ghi "chưa kiểm bằng script" |
| Tham số tại ngày ký | `scripts/tham_so.py` | Chạy mã | Đọc tay dòng ĐÃ TRA, nêu mã, ngày tra |
| Tệp Word | `scripts/van_ban.py`, skill docx | Chạy mã | Đưa bản chữ để dán vào mẫu |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK20`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Không có lịch sử ký:** dừng phần chọn loại; nêu ba khả năng và cần tờ nào để kết luận; không mặc định "ký mới".
- **Bản ký chưa thấy:** ghi "chưa thấy bản ký", vẫn tính hạn theo ngày trong nguồn, đề nghị tìm bản giấy.
- **Hai hợp đồng chồng thời gian:** không chọn; xin phương án thanh lý một bản.
- **Ngày trả lương, giờ làm hai nguồn khác nhau:** nêu cả hai, hỏi.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Đúng loại, pháp nhân, người ký; đủ 10/10 nội dung hoặc nêu mục thiếu.
- Không còn ô trống chưa đánh dấu; mức lương đã so tối thiểu.
- Không dòng nào trong sổ quá hạn mà thiếu bản mới hoặc quyết định chấm dứt.

## 5. Tự kiểm
1. Tính lại số tháng giữa ngày đầu và ngày cuối.
2. Đếm lại số lần đã ký.
3. Số nhãn `[CẦN BỔ SUNG]` bằng số nêu ở dòng đầu.
4. Mức lương, số giấy tờ không hiện trong chat.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Phụ lục gia hạn, lùi ngày ký, ký chồng | DỪNG HẲN | Từ chối, đưa cách đúng | – |
| Mức lương dưới tối thiểu | Dừng | Nêu chênh lệch, hỏi mức mới | Giám đốc, Tổng Giám đốc |
| Quá hạn gần chạm mốc ký lại | Báo ngay | Nêu số ngày còn, hậu quả | Giám đốc, Tổng Giám đốc |
| Người thuộc diện đặc thù | Dừng | Chuyển Skill lao động đặc thù trước | HCNS |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
