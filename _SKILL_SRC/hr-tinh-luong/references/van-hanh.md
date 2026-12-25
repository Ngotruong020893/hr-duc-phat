# Vận hành – hr-tinh-luong

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Bảng lương | DL21 (ghi phần bảng lương, M3) | Đã khoá thì sửa bằng dòng truy lĩnh, truy thu kỳ sau |
| Công | DL18 › BANG_CONG | Chỉ nhận ĐÃ KHOÁ |
| KPI | DL19 | Đủ ba chữ ký |
| Lương, phụ cấp | DL14, DL15, DL09b (M3) | Mức tại kỳ; hai nguồn lệch thì hỏi |
| Thưởng | DL20 | Đã duyệt |
| Bảo hiểm, thuế | DL22, DL23 | Mức đóng, số người phụ thuộc |
| Tham số | DL05 | Lấy tại ngày trả |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL05, DL08, DL09b, DL14, DL15, DL18, DL19, DL20, DL22, DL23; ghi DL21 | Connector Google Sheets | Đọc; ghi đúng trang nêu bên | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Tính bảng lương | `scripts/luong.py` (gọi `scripts/bhxh.py`, `scripts/thue_tncn.py`, `scripts/so_tien.py`, `scripts/tham_so.py`, `scripts/ngay_lam_viec.py`) | Chạy mã | Không tính tay cả bảng; dừng, nêu lỗi, chỉ tính mẫu một dòng để kiểm |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK27`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **KPI chưa khoá:** tính các phần khác, cột KPI "CHƯA CHỐT", bảng không trình duyệt được.
- **Thiếu công của một người:** tính người còn lại, nêu mã thiếu.
- **Hai mức lương khác nhau giữa hợp đồng và biến động:** để dòng đó chờ, nêu cả hai nguồn.
- **Tham số kỳ chưa có dòng ĐÃ TRA:** dừng phần dùng tham số đó, giao `hr-kiem-phap-ly`.
- **Tệp nguồn lỗi, sai đơn vị (nghìn đồng, đồng):** nêu, hỏi, không tự nhân.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Tổng dòng khớp tổng cột; tính lại độc lập chênh không quá 1 đồng.
- Không ô nào gõ tay đè công thức; mỗi cột có nguồn.
- Không có khoản phạt tiền; mỗi khoản trừ có văn bản.
- Số người bằng danh sách nhân sự của kỳ.

## 5. Tự kiểm
1. Tính tay lại một dòng bất kỳ và một dòng có làm thêm.
2. So số người với DL12 và với bảng tháng trước.
3. Tìm cột, ghi chú có chữ "phạt", "trừ đi muộn".
4. Mọi cảnh báo của công cụ đã nằm trong danh sách cần duyệt.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Trừ tiền phạt đi muộn, lỗi | DỪNG HẲN | Từ chối, đưa cách xử lý hợp lệ | – |
| Công hoặc KPI chưa khoá | Làm nháp phần còn lại | Ghi rõ chưa trình được | HCNS |
| Phụ cấp chưa có văn bản | Tách riêng | Hỏi duyệt | Giám đốc, Tổng Giám đốc |
| Lương dưới tối thiểu vùng | Dừng dòng đó | Nêu chênh lệch | Giám đốc, Tổng Giám đốc |
| Người lập cũng là người soát | Nêu một dòng rủi ro | Đề nghị người khác soát | Giám đốc |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
