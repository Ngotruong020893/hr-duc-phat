# Vận hành – hr-tinh-thuong-phuc-loi

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Bảng thưởng | DL20 (chủ, M3) | Mỗi khoản một dòng, một căn cứ |
| Chính sách | DL08 › CS-HOAHONG-*, CS-THUONG-*, CS-THUONG13, CS-PHUCLOI* | Đọc trạng thái trước con số |
| Doanh số, tiền thu | Tệp Kế toán xác nhận | Không lấy số trong nhóm chat |
| Người, tháng làm | DL12 | Người nghỉ trong năm nêu riêng |
| KPI, xếp loại | DL19 | Đã khoá |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL08, DL12, DL19; ghi DL20 | Connector Google Sheets | Đọc; ghi đúng trang nêu bên | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Bảng tính công thức sống | `scripts/quy_luong.py` cho phương án nhiều người (cần `scripts/bhxh.py`, `scripts/so_tien.py`, `scripts/tham_so.py`, `scripts/ngay_lam_viec.py`); skill xlsx | Chạy mã | Đưa bảng chữ kèm công thức |
| Tệp Word | `scripts/van_ban.py`, skill docx | Chạy mã | Đưa bản chữ để dán vào mẫu |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK29`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Chưa có chính sách:** không tính thành số chi; lập phương án chờ duyệt.
- **Chưa có xác nhận tiền thu:** bảng ghi "tạm", không trình.
- **Ngày sinh nhật:** chỉ dùng ngày, tháng; không in năm sinh.
- **Một người thuộc hai pháp nhân:** tính ở pháp nhân có căn cứ, không chi hai lần.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Dòng nào cũng có căn cứ; tổng doanh số bằng số Kế toán xác nhận.
- Không vượt trần, ngân sách; không trùng khoản.
- Có trang trình duyệt đủ bốn ô ký.

## 5. Tự kiểm
1. Tính lại một dòng bằng tay.
2. Tổng từng người bằng tổng phương án.
3. Đếm dòng treo, mỗi dòng có lý do.
4. Tháng làm của người mới, người nghỉ đúng ngày vào, ngày nghỉ.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Chia khoản để né thuế, bảo hiểm | DỪNG HẲN | Từ chối, nêu cách tính đúng và phần thực nhận | – |
| Tỷ lệ mâu thuẫn hai văn bản | Dừng phần chi | Hai kết quả song song, hỏi | Giám đốc, Tổng Giám đốc |
| Vượt ngân sách | Nêu | Phương án giảm có số | Giám đốc, Tổng Giám đốc |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
