# Vận hành – hr-xu-ly-ky-luat

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Vụ kỷ luật | DL25 › KY_LUAT (ghi, M3) | Không tên trong sổ chung |
| Hiệu lực nội quy | DL04 cột HIEU_LUC; DL24 › LO_TRINH | Quyết định mở khoá |
| Tham số | DL05 › TS-KYLUAT-*, TS-BOITHUONG-*, TS-LUONG-KHAUTRU | Tại ngày xảy ra |
| Tài sản | DL30 › TAI_SAN | Giá trị, người giữ |
| Quy trình, mẫu | VB-078, VB-015; DL03 cụm KL 01–08 | Trạng thái |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL04, DL05, DL12, DL24, DL25, DL30; ghi DL25 › KY_LUAT | Connector Google Sheets | Đọc; ghi đúng trang nêu bên | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Thời hiệu, lịch họp | `scripts/ngay_lam_viec.py`, `scripts/tham_so.py` | Chạy mã | Đếm tay trên lịch, ghi "chưa kiểm bằng script" |
| Tệp Word | `scripts/van_ban.py`, skill docx | Chạy mã | Đưa bản chữ để dán vào mẫu |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK41`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Không rõ ngày xảy ra, ngày phát hiện:** hỏi; chưa có thì không tính thời hiệu, không lập lịch họp.
- **Chỉ có lời một người:** ghi "chưa xác minh", nêu chứng cứ độc lập cần tìm.
- **Không rõ nội quy có hiệu lực:** coi là chưa, chỉ nhắc nhở và thu chứng cứ.
- **Giá trị thiệt hại hai con số:** nêu cả hai, xin hoá đơn, giá trị còn lại.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Kết luận được hay chưa có lý do từng điều kiện.
- Lịch đúng ngày làm việc, nằm trong thời hiệu; chứng cứ tách có, thiếu.
- Quyết định đủ bốn chứng từ; lời văn trung tính.

## 5. Tự kiểm
1. Tính lại ngày hết thời hiệu.
2. Hạn họp cách ngày gửi đủ ngày làm việc.
3. Tìm chữ "phạt", "trừ lương", "thủ phạm", "ăn cắp" trong bản nháp.
4. Diện tạm dừng đã được hỏi.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Phạt tiền, cắt lương | DỪNG HẲN | Từ chối, đưa cách hợp lệ | – |
| Người thuộc diện bảo vệ | DỪNG HẲN | Ghi ngày được xử lý lại | – |
| Nội quy chưa hiệu lực | Khoá phần kỷ luật | Nhắc nhở, thu chứng cứ, giao `hr-ban-hanh-quy-che` | HCNS |
| Bạo lực, trộm cắp giá trị lớn | Báo ngay | An toàn người, giữ hiện trường, báo công an | Giám đốc, Tổng Giám đốc |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
