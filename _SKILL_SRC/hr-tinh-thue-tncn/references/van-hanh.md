# Vận hành – hr-tinh-thue-tncn

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Thuế, người phụ thuộc | DL23 (chủ, M3) | Trạng thái đăng ký, hạn |
| Mã số thuế | DL13 (M3) | Chỉ "đã có", "thiếu" |
| Thu nhập | DL21 | Đã duyệt |
| Tham số thuế | DL05 › TS-GTGC, TS-BIEUTHUE-*, TS-THUE-* | Theo ngày trả thu nhập |
| Kỳ khai | DL08 › CS-THUE-KY | Chưa chốt thì hỏi Kế toán |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL05, DL08, DL13, DL21; ghi DL23 | Connector Google Sheets | Đọc; ghi đúng trang nêu bên | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Tính thuế | `scripts/thue_tncn.py` (cần `scripts/so_tien.py`, `scripts/tham_so.py`) | Chạy mã | Tính từng bậc trên bảng tính, ghi "chưa kiểm bằng script" |
| Hạn gửi, hạn khai | `scripts/ngay_lam_viec.py` | Chạy mã | Đếm tay trên lịch |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK31`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Chưa rõ số người phụ thuộc:** đưa hai kết quả (không giảm trừ, có giảm trừ theo số khai) và nêu tính tạm theo trường hợp chưa đăng ký.
- **Bảng lương chưa duyệt:** ghi "tạm tính", không chuyển Kế toán.
- **Biểu thuế, giảm trừ đổi giữa năm:** lấy theo ngày trả, nêu mã tham số và ngày hiệu lực.
- **Người có thu nhập nơi khác:** hỏi, không tự cho uỷ quyền.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Tổng khớp bảng lương; đúng biểu thuế của kỳ.
- Nêu ai phải tự quyết toán, ai thiếu giấy, hạn.
- Gói chuyển Kế toán có danh mục và tổng kiểm.

## 5. Tự kiểm
1. Tính lại một người theo từng bậc.
2. Tổng quý bằng tổng ba tháng.
3. Số người phụ thuộc trong bảng thuế bằng số trong danh sách đăng ký.
4. Không có mã số thuế trong chat.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Khai khống, tách thu nhập | DỪNG HẲN | Từ chối, nêu cách giảm trừ hợp lệ | – |
| Số người phụ thuộc mâu thuẫn | Dừng dòng đó | Xin hồ sơ đăng ký | HCNS, Kế toán |
| Chưa rõ ai tính chính thức | Nêu | Làm bảng tham khảo để đối chiếu | Giám đốc, Tổng Giám đốc |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
