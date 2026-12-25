# Vận hành – hr-chot-cong-phep

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Bảng công, phép | DL18 › BANG_CONG, PHEP_NAM (chủ) | Đã khoá thì không sửa; sửa bằng dòng điều chỉnh |
| Dữ liệu chấm công gốc | DL17 (M3) | Chỉ lấy ngày, ký hiệu, giờ |
| Danh sách người | DL12 | Người vào, nghỉ giữa tháng: đếm từ ngày hiệu lực |
| Trần làm thêm, phép, lễ | DL05 › TS-LAMTHEM-*, TS-PHEP-*, TS-LE, TS-VIECRIENG-* | Tại kỳ tính |
| Chính sách | DL08 › CS-GIOLAM, CS-PHEP, CS-CHAMCONG, CS-DIMUON, CS-TET-2027 | Theo trạng thái dòng |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL05, DL08, DL12, DL17; ghi DL18 | Connector Google Sheets | Đọc; ghi đúng trang nêu bên | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Cộng công, soát làm thêm, phép | `scripts/cong.py` (cần `scripts/so_tien.py`, `scripts/ngay_lam_viec.py`, `scripts/tham_so.py`) | Chạy mã | Cộng trên bảng tính, ghi "chưa kiểm bằng script" |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK23`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Một nơi thiếu vài ngày dữ liệu:** chốt phần đủ, liệt kê đúng mã và ngày thiếu, hỏi trưởng nơi đó; không lấy trung bình.
- **Hai bảng công khác nhau:** nêu từng ô lệch, hỏi trưởng bộ phận.
- **Chưa có số giờ làm thêm từ đầu năm:** chỉ soát trần tháng, ghi "chưa soát được trần năm".
- **Ngày vào làm hai nguồn khác nhau:** tính phép theo cả hai, nêu chênh.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Mọi ô có ký hiệu hoặc nằm trong danh sách phải hỏi; tổng ký hiệu bằng số công theo lịch.
- Không ai vượt trần mà không được nêu; phiếu chưa hợp lệ để riêng.
- Phép ba cột khớp nhau; có chữ ký trưởng bộ phận trước khi khoá.

## 5. Tự kiểm
1. Số dòng công bằng số người trong DL12 của kỳ.
2. Tổng ký hiệu từng người + ô chưa rõ = số công theo lịch.
3. Không có ô nào do mình điền.
4. Lịch nghỉ đề xuất đủ số ngày theo TS-LE.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Phiếu làm thêm lùi ngày, ký thay | DỪNG HẲN | Từ chối; giờ đã làm thật thì ghi biên bản xác nhận đúng ngày hôm nay, hỏi cách trả | – |
| Vượt trần tháng hoặc năm | Báo ngay | Nêu mã, số giờ, dừng xếp thêm | Giám đốc, Tổng Giám đốc |
| Sửa công đã khoá | Dừng | Dòng điều chỉnh kỳ sau, CHỜ DUYỆT LẠI | Trưởng bộ phận, HCNS |
| Chưa chốt công chuẩn | Dừng phần khoá | Đưa hai cách tính và chênh lệch | Giám đốc, Tổng Giám đốc |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
