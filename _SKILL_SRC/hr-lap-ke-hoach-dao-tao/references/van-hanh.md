# Vận hành – hr-lap-ke-hoach-dao-tao

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Kế hoạch | DL32 › KE_HOACH (ghi) | Trang khoá học do Skill tổ chức khoá ghi |
| Năng lực theo vị trí | DL11 › NANG_LUC | Mức cần; mức có do trưởng bộ phận chấm |
| Kết quả công việc | DL19; DL25 › PIP | Chỉ dòng liên quan |
| Quy chế đào tạo | VB-080, VB-017 trong DL04 | Tra trạng thái |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL11, DL12, DL19, DL25, DL32; ghi DL32 › KE_HOACH | Connector Google Sheets | Đọc; ghi đúng trang nêu bên | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK34`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Chưa có ngân sách:** ba mức, không chọn thay.
- **Chưa có báo giá:** để nhãn, nêu cần mấy báo giá.
- **Chưa chấm mức hiện có:** gửi bảng chấm cho trưởng bộ phận, tạm xếp theo KPI.
- **Đề xuất đi học không nói để làm gì:** hỏi một câu trước khi xét.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Mỗi khoá có người, cách học, chỉ số trước và sau, chi phí hoặc nhãn thiếu.
- Từ một nửa trở lên là kèm cặp nội bộ; khoá luật định không thiếu.

## 5. Tự kiểm
1. Đếm khoá có chỉ số so với tổng khoá.
2. Nhu cầu do công cụ, quy trình đã tách ra.
3. Tổng từng mức bằng cộng dòng.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Khoá cho đủ chỉ tiêu, tiêu hết ngân sách | DỪNG HẲN phần đó | Từ chối, đề xuất cách dùng tiền đo được | – |
| Ngân sách chưa duyệt | Làm nháp | Ba mức để chọn | Giám đốc, Tổng Giám đốc |
| Người đi học thuộc diện cam kết | Nêu | Giao `hr-to-chuc-khoa-hoc` lập hợp đồng trước ngày học | Giám đốc, Tổng Giám đốc |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
