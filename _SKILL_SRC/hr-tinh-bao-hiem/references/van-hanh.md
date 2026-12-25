# Vận hành – hr-tinh-bao-hiem

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Danh sách tham gia, mức đóng, hồ sơ | DL22 (chủ, M3) | Có trang thiếu, lệch |
| Người, ngày vào, nghỉ | DL12, DL14, DL15 | Ngày hiệu lực, không phải ngày nhập |
| Ngày nghỉ | DL18 | Ô, TS, KL |
| Bảng lương đã duyệt | DL21 | Chỉ để đối chiếu cột bảo hiểm |
| Tham số | DL05 › TS-BHXH-*, TS-KPCĐ, TS-OMDAU-*, TS-CONOM-* | Tại kỳ đóng |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL05, DL12, DL14, DL15, DL18, DL21; ghi DL22 | Connector Google Sheets | Đọc; ghi đúng trang nêu bên | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Tính, đối chiếu mức đóng | `scripts/bhxh.py` (cần `scripts/so_tien.py`, `scripts/tham_so.py`) | Chạy mã | Tính trên bảng tính từng quỹ, ghi "chưa kiểm bằng script" |
| Hạn ngày làm việc | `scripts/ngay_lam_viec.py` | Chạy mã | Đếm tay trên lịch |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK30`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Không có hợp đồng của một người:** để dòng đó chờ, nêu hạn đăng ký vẫn chạy, xin hợp đồng.
- **Chưa có thông báo của cơ quan bảo hiểm:** ghi "chưa đối chiếu được", không coi là khớp.
- **Lệch với cơ quan bảo hiểm:** ghi hai số, tìm tháng và mã gây lệch, đề xuất hồ sơ điều chỉnh.
- **Đã quá hạn đăng ký:** tính số ngày trễ, nêu hệ quả, báo người quyết ngay.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Tổng khớp bảng lương; hai pháp nhân tách riêng.
- Mỗi hồ sơ, mỗi người tăng giảm có hạn và người làm.
- Tổng từng quỹ bằng tổng từng người.

## 5. Tự kiểm
1. Số người đóng + số người chờ + số người không thuộc diện = số người đang làm.
2. Tính lại một người vượt trần, một người thử việc nếu có.
3. Tham số lấy đúng kỳ.
4. Không có chẩn đoán, số sổ trong chat.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Cam kết không tham gia, khai thấp | DỪNG HẲN | Từ chối, nêu một dòng rủi ro, chi phí đúng | – |
| Khoản chưa rõ có tính đóng | Dừng khoản đó | Nêu hai cách, đề nghị hỏi cơ quan bảo hiểm | Giám đốc, Tổng Giám đốc |
| Quá hạn đăng ký, đóng | Báo ngay | Số ngày trễ, việc phải làm | Giám đốc, Tổng Giám đốc |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
