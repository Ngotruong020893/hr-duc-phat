# Vận hành – hr-giai-quyet-khieu-nai

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Sổ vụ | DL25 › KHIEU_NAI (ghi, M3) | Không tên trong sổ chung |
| Người thụ lý thay | DL01 › PN-THULYTHAY | Trống thì theo R40-04; trường hợp R40-04 không nêu thì hỏi, không tự chỉ định |
| Hạn | DL05 › TS-KHIEUNAI-* | Tại ngày nhận |
| Quy trình, mẫu | VB-079, VB-016; DL03 cụm KN 01–07 | Tra trạng thái |
| Luật | DL06 › DK-ND451-* | Dẫn theo mã; dòng “CHỜ XÁC NHẬN” thì đối chiếu bản ký trước khi phát hành |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL01, DL05, DL08, DL12; ghi DL25 › KHIEU_NAI | Connector Google Sheets | Đọc; ghi đúng trang nêu bên | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Hạn từng bước | `scripts/ngay_lam_viec.py`, `scripts/tham_so.py` | Chạy mã | Đếm tay trên lịch, ghi "chưa kiểm bằng script" |
| Tệp Word | `scripts/van_ban.py`, skill docx | Chạy mã | Đưa bản chữ để dán vào mẫu |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK40`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Tin ẩn danh một dòng:** ghi vụ, xác minh phần kiểm được (bảng công, camera theo quy định), không truy người gửi.
- **Thiếu ngày, việc cụ thể:** hỏi tối đa ba câu, qua kênh người đó chọn.
- **Hai lời kể khác nhau:** ghi cả hai cột, nêu chứng cứ nào giải được.
- **Bao bì chưa có người thụ lý thay:** báo Tổng Giám đốc chọn trong ngày. Tổng Giám đốc bị phản ánh thì không báo Tổng Giám đốc; dừng, hỏi HCNS.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Có mã vụ, hạn từng bước; người thụ lý và người quyết không phải người bị phản ánh.
- Chứng cứ tách có, thiếu; lời văn trung tính.
- Không có danh tính trong chat, sổ chung, tên tệp.

## 5. Tự kiểm
1. Tìm tên người, chi tiết nhận ra người phản ánh trong bản gửi.
2. Đếm lại hạn theo ngày làm việc.
3. Không có câu kết luận đúng sai trước khi nghe đủ.
4. Vụ an toàn có biện pháp trong ngày.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Dò danh tính, trả đũa | DỪNG HẲN | Từ chối, nêu một dòng rủi ro | – |
| Đe doạ, bạo lực, dấu hiệu tội phạm | Báo ngay | Bảo vệ người, giữ chứng cứ, báo công an | Giám đốc, Tổng Giám đốc |
| Giấy mời toà, đơn kiện | Dừng soạn trả lời | Gom hồ sơ, mốc hạn, đề nghị luật sư | Giám đốc, Tổng Giám đốc |
| Giám đốc bị phản ánh | Không trình Giám đốc | Đổi người thụ lý theo R40-04, trình Tổng Giám đốc kết luận | Tổng Giám đốc |
| Tổng Giám đốc bị phản ánh | Dừng trước bước xác minh | Ghi nhận, bảo vệ người phản ánh; hỏi HCNS ai thụ lý, ai quyết | Chưa chốt |
| Ký, gửi thông báo thụ lý, văn bản trả lời, quyết định giải quyết | Dừng khi chưa qua đủ hai bước | Chỉ soạn; nêu bước còn thiếu: `hr-soat-truoc-ky`, `hr-kiem-phap-ly` | Quyết định theo R40-13 |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

Cột “Ai quyết” không gồm người đang bị phản ánh.

## 7. Phản hồi và bài học
- Vụ đã đóng: ghi bài học ẩn danh, không nêu bộ phận nếu chỉ có một người.
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
