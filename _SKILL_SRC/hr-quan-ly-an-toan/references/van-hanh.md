# Vận hành – hr-quan-ly-an-toan

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Sổ an toàn | DL26 (chủ) | Thẻ, khám, thiết bị, bảo hộ, kế hoạch, lịch nghĩa vụ |
| Người, việc | DL12, DL02 | Việc thật hỏi trưởng bộ phận |
| Tham số | DL05 › TS-HUANLUYEN-*, TS-KIEMDINH-* | DL05 chưa có dòng thì lấy số trong DL26 kèm trạng thái của dòng đó, ghi "chờ tra", giao `hr-kiem-phap-ly`; không nêu số bằng trí nhớ. Dòng một nguồn thì ghi "chờ tra nguồn hai" |
| Quy định công ty | VB-063, VB-002, VB-074, VB-011, VB-084, VB-021, VB-085, VB-022 | Dự thảo thì ghi rõ |
| Mẫu | DL03 cụm AT, HL | – |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL02, DL05, DL12; ghi DL26 | Connector Google Sheets | Đọc; ghi đúng trang nêu bên | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Hạn thẻ, khám, kiểm định | `scripts/quet_han.py`, `scripts/ngay_lam_viec.py` | Chạy mã | Tính tay từng dòng, ghi "chưa kiểm bằng script" |
| Tệp Word | `scripts/van_ban.py`, skill docx | Chạy mã | Đưa bản chữ để dán vào mẫu |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK44`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Không có hồ sơ huấn luyện cũ:** coi mọi người chưa huấn luyện, lập kế hoạch cho tất cả, ưu tiên nhóm 3.
- **Không rõ tải trọng, năm sản xuất:** xin ảnh tem máy; chưa có thì đề nghị ngừng dùng thiết bị nâng.
- **Chưa rõ có yếu tố độc hại:** ghi cần quan trắc, không tự kết luận.
- **Hai danh sách người lệch nhau:** nêu mã, giao `hr-quan-ly-ho-so`.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Mỗi người có một nhóm, trạng thái, hạn; nhóm 3 nào cũng có trạng thái thẻ.
- Thiết bị có hạn hoặc đề nghị ngừng dùng.
- Kế hoạch có người, đơn vị đúng hạng, chi phí hoặc nhãn thiếu.

## 5. Tự kiểm
1. Số người trong bảng bằng số người đang làm.
2. Không dòng nào có ngày huấn luyện mà thiếu bằng chứng.
3. Việc phải dừng ngay đứng dòng đầu.
4. Không có thông tin bệnh.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Ghi lùi ngày thẻ, sổ khống | DỪNG HẲN | Từ chối, đưa cách huấn luyện bù | – |
| Người chưa thẻ đang làm việc nghiêm ngặt | Báo ngay | Đề nghị dừng việc đó | Giám đốc, Tổng Giám đốc |
| Thiết bị nâng hết kiểm định | Báo ngay | Đề nghị ngừng dùng | Giám đốc, Tổng Giám đốc |
| Đang có sự cố | Khẩn cấp | Thoát người, gọi 114 hoặc 115, đếm người | Người có mặt |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
