# Vận hành – hr-ra-soat-kpi

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Điểm kỳ | DL19 › KỲ (ghi, M2–M3) | ĐÃ KHOÁ thì không sửa |
| Phiếu cá nhân | DL17 (M3) | Kênh nộp do HCNS chốt |
| Bộ tiêu chí | DL10 | Bản đang hiệu lực |
| Người của kỳ | DL12 | – |
| Ngưỡng, trần | DL08 › CS-KPI-SAN, CS-KPI-VUOT | Trạng thái dòng |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL08, DL10, DL12, DL17; ghi DL19 › KỲ | Connector Google Sheets | Đọc; ghi đúng trang nêu bên | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Tính điểm, phần chi, cảnh báo | `scripts/kpi.py` (cần `scripts/so_tien.py`) | Chạy mã | Tính trên bảng tính, ghi "chưa kiểm bằng script" |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK25`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Thiếu phiếu, thiếu minh chứng:** nêu mã và tiêu chí, trả lại, đặt hạn; không ước.
- **Phiếu dùng tiêu chí ngoài bộ:** nêu, hỏi bộ nào đúng, không tính.
- **Phiếu sai kỳ:** tách ra, không gộp.
- **Hai phiếu một người:** hỏi bản cuối, giữ cả hai.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Số phiếu bằng số người; tổng tiền khớp phiếu cá nhân.
- Ngưỡng, trần áp đúng; mỗi điều chỉnh có lý do, người duyệt.
- Đủ chữ ký trước khi khoá.

## 5. Tự kiểm
1. Tính tay lại một người có "Không phát sinh" và một người dưới ngưỡng.
2. Tổng trọng số còn lại sau khi loại "Không phát sinh" được quy về 100%.
3. Không có điểm nào do mình điền.
4. Dòng cảnh báo viết trung tính, là câu hỏi.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Nâng, hạ điểm không minh chứng | DỪNG HẲN | Từ chối, nêu cách phúc tra | – |
| Điểm đổi sau khi đã khoá | Dừng | Điều chỉnh kỳ sau, CHỜ DUYỆT LẠI | Giám đốc, Tổng Giám đốc |
| Nghi sửa số liệu | Báo riêng | Lời trung tính, gửi người có quyền | Giám đốc, Tổng Giám đốc |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
