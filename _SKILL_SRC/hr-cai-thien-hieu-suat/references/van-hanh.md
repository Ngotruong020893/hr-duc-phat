# Vận hành – hr-cai-thien-hieu-suat

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Kế hoạch cải thiện | DL25 › PIP (ghi, M3) | Một vụ một dòng |
| KPI | DL19 › KỲ | Chỉ kỳ đã khoá |
| JD, mục tiêu | DL11 | Kế hoạch không vượt JD |
| Hiệu lực quy chế, nội quy | DL04 cột HIEU_LUC; DL24 › LO_TRINH | Quyết định mở khoá |
| Quy trình, mẫu | VB-081, VB-018; DL03 cụm DG | Trạng thái |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL04, DL05, DL08, DL11, DL19, DL24; ghi DL25 › PIP | Connector Google Sheets | Đọc; ghi đúng trang nêu bên | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Mốc 30, 60 ngày, lịch kèm | `scripts/ngay_lam_viec.py` | Chạy mã | Đếm tay trên lịch |
| Tệp Word | `scripts/van_ban.py`, skill docx | Chạy mã | Đưa bản chữ để dán vào mẫu |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK36`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Chưa đủ ba kỳ:** chỉ buổi góp ý, hẹn xem lại.
- **Chưa có JD:** dừng kế hoạch, giao `hr-xay-jd`.
- **Quản lý chỉ nhận xét chung:** hỏi ba ví dụ có ngày.
- **Hai lời kể khác nhau về nguyên nhân:** ghi cả hai, kiểm bằng số.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Đã kiểm ba điều kiện mở và diện không lập, ghi kết quả.
- Mục tiêu bằng số, có hỗ trợ, người kèm, mốc.
- Có ý kiến nguyên văn của người lao động.

## 5. Tự kiểm
1. Mục tiêu có nằm trong JD và trong tầm tay người đó.
2. Mỗi mục tiêu có một hỗ trợ của công ty.
3. Không có từ đe doạ, kết tội.
4. Mốc 30, 60 đúng ngày.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Mục đích ép nghỉ; người mới sinh, vừa khiếu nại | DỪNG HẲN | Từ chối, đưa cách hỗ trợ | – |
| Quy chế, nội quy chưa hiệu lực | Khoá phần kế hoạch chính thức | Buổi góp ý, giao `hr-ban-hanh-quy-che` | HCNS |
| Dấu hiệu sức khoẻ | Dừng áp mục tiêu | Giảm tải, gợi ý hỗ trợ chuyên môn | Quản lý, HCNS |
| Ký, giao kế hoạch hoặc văn bản kết luận | Dừng khi chưa qua đủ hai bước | Chỉ soạn; nêu bước còn thiếu: `hr-soat-truoc-ky`, `hr-kiem-phap-ly` | Giám đốc, Tổng Giám đốc |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
