# Vận hành – hr-xu-ly-nghi-viec

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Vụ nghỉ việc | DL25 › NGHI_VIEC (ghi) | Mỗi vụ một dòng |
| Hợp đồng, ngày vào | DL14, DL12 | Ngày vào hai nguồn khác nhau thì nêu cả hai kết quả |
| Lương 6 tháng | DL21, DL15 (M3) | Chỉ đọc dòng người đang làm |
| Quá trình BHTN | DL22 | Theo sổ BHXH, không ước |
| Phép | DL18 › PHEP_NAM | Chưa có thì hỏi `hr-chot-cong-phep` |
| Tham số | DL05 › TS-BAOTRUOC-*, TS-TROCAP-*, TS-THANHTOAN-NGHI | Lấy tại ngày chấm dứt |
| Mẫu | DL03 cụm CD 01–06 | Mẫu cũ ghi thời hạn khác thì không dùng |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL05, DL12, DL14, DL18, DL21, DL22; ghi DL25 › NGHI_VIEC | Connector Google Sheets | Đọc; ghi đúng trang nêu bên | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Báo trước, trợ cấp, phép, hạn trả | `scripts/tro_cap.py` (cần `scripts/so_tien.py`, `scripts/ngay_lam_viec.py`, `scripts/tham_so.py`) | Chạy mã | Tính tay từng bước, ghi "chưa kiểm bằng script" |
| Tệp Word | `scripts/van_ban.py`, skill docx | Chạy mã | Đưa bản chữ để dán vào mẫu |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK22`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Không có quá trình BHTN:** đưa hai kịch bản (đã đóng đủ, chưa đóng) hoặc khung số tháng, ghi rõ chưa chốt; nêu lấy ở sổ BHXH.
- **Đơn ghi số ngày báo trước khác luật:** dùng tham số DL05, nêu khác biệt.
- **Chưa rõ người đã nghỉ hay chưa:** không tính ngày, hỏi.
- **Chưa bàn giao xong:** không giữ lương; tách biên bản tài sản.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Nêu đúng khoản Điều 34; kiểm diện cấm có ghi kết quả.
- Công thức mở được, tổng khớp; mỗi khoản có căn cứ.
- Mốc có ngày; có dòng sổ chờ ghi.

## 5. Tự kiểm
1. Ngày làm cuối tính lại bằng script, phân biệt ngày thường và ngày làm việc.
2. Số tháng trợ cấp + tháng BHTN + đã trả = số tháng làm việc.
3. Không có từ "tự nguyện" khi công ty là bên đề nghị.
4. Số tiền, lý do cá nhân không nằm trong chat nhóm.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Người thuộc diện bảo vệ | DỪNG HẲN | Từ chối phần đơn phương, nêu lựa chọn hợp lệ | – |
| Ép viết đơn, giữ lương, giữ sổ | DỪNG HẲN | Từ chối, nêu rủi ro | – |
| Không rõ bên đề nghị | Dừng | Hỏi một câu | HCNS |
| Kết quả kém, vi phạm | Dừng | Chuyển Skill cải thiện hoặc kỷ luật trước | Giám đốc, Tổng Giám đốc |
| Cắt giảm nhiều người | Chỉ lập khung | Đề xuất thuê tư vấn pháp lý | Giám đốc, Tổng Giám đốc |
| Ký, gửi thông báo, quyết định, thoả thuận chấm dứt | Dừng khi chưa qua đủ hai bước | Chỉ soạn; nêu bước còn thiếu: `hr-soat-truoc-ky`, `hr-kiem-phap-ly` | Quyết định theo DL01 › PN-KY-QĐ |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
