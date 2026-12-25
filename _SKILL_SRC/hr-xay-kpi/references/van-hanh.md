# Vận hành – hr-xay-kpi

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Bộ KPI | DL10 (chủ) | DL10B chưa có cột trạng thái thì ghi "chưa rõ đã duyệt" và hỏi; nhiều phiên bản thì hỏi bản đang dùng |
| JD, kết quả phải đạt | DL11 | Chưa có thì gọi `hr-xay-jd` |
| Ngưỡng, trần, giờ giấc | DL08 › CS-KPI-SAN, CS-KPI-VUOT, CS-DIMUON | Dòng xung đột thì nêu |
| Điểm các kỳ | DL19 | Dùng để thử |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL08, DL10, DL11, DL19; ghi DL10 | Connector Google Sheets | Đọc; ghi đúng trang nêu bên | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Kiểm bộ, thử điểm | `scripts/kpi.py` (cần `scripts/so_tien.py`) | Chạy mã | Cộng trọng số, tính điểm trên bảng tính |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK24`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Sổ mới có một tuần dữ liệu:** không gắn tiền; đo thử hai tháng, nêu ngày xem lại.
- **Không rõ mục tiêu bộ phận:** hỏi ba câu, không tự nghĩ mục tiêu.
- **Hai bộ KPI cùng vị trí:** nêu ngày, nguồn từng bộ, hỏi.
- **Trọng số cũ không tròn 100%:** nêu chênh, đề xuất, không tự chia lại.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Tổng 100%, 3–6 chỉ tiêu, mỗi chỉ tiêu có nguồn số và người nhập.
- Đã thử trên số thật hoặc ghi "chưa thử, tạm tính".
- Có cách chặn lách; có danh sách việc cần quyết.

## 5. Tự kiểm
1. Cộng lại trọng số.
2. Người làm đọc công thức có tự tính được không.
3. Không có chữ "trừ tiền", "phạt".
4. Ngưỡng, trần lấy từ DL08, có trạng thái.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Đưa phạt tiền vào KPI | DỪNG HẲN | Từ chối, đổi thành tiêu chí điểm | – |
| Muốn đổi chỉ tiêu giữa tháng | Dừng | Áp dụng từ kỳ sau | Giám đốc, Tổng Giám đốc |
| Chưa duyệt mà muốn dùng tính lương | Dừng | Dùng bộ đang có hiệu lực | Giám đốc, Tổng Giám đốc |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
