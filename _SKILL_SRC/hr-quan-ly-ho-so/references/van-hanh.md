# Vận hành – hr-quan-ly-ho-so

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Danh sách, trạng thái, quân số | DL12 › NHAN_SU, QUAN_SO (chủ) | Cột CHỐT là số dùng được; Nguồn A, B chỉ để đối chiếu |
| Hồ sơ định danh | DL13 (chủ, M3) | Chỉ đọc cột cần; không in giá trị |
| Hợp đồng, biến động | DL14 › SO_HDLD; DL15 › BIEN_DONG | Lấy ngày hiệu lực, không lấy ngày nhập |
| Bảng lương | DL21 | Chỉ đếm số người và mã, không lấy mức lương |
| Đóng bảo hiểm | DL22 | So người đang đóng với người đang làm |
| Pháp nhân, nơi làm | DL01; DL02 › VI_TRI | – |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL12, DL14, DL15, DL22, tổng ở DL21; ghi DL12, DL13 | Connector Google Sheets | Đọc; ghi đúng trang nêu bên | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK09`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Không có bảng lương kỳ cần đối chiếu:** đưa bảng lệch giữa các nguồn còn lại, ghi "chưa chốt quân số".
- **Một mã hai người hoặc một người hai mã:** giữ nguyên, nêu cả hai kèm nguồn, hỏi HCNS.
- **Người chưa rõ còn làm hay đã nghỉ:** để riêng dòng "chưa rõ", không cộng vào con số chốt.
- **Ngày sai định dạng hoặc thiếu năm:** ghi nguyên văn, hỏi lại, không tự sửa.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Không trùng mã; số người khớp bảng lương hoặc từng chênh lệch có lý do.
- Mỗi thay đổi có chứng từ, ngày hiệu lực, người chốt.
- Mỗi giấy thiếu có hạn và người lo.

## 5. Tự kiểm
1. Đếm lại số dòng và số mã duy nhất trong bảng trả ra.
2. Không có số căn cước, tài khoản, số sổ, ngày sinh trong chat hay tên tệp.
3. Người làm chung không bị đếm hai lần.
4. Dòng treo được nêu rõ, không gộp im lặng.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Gửi giấy tờ, số định danh qua chat | DỪNG HẲN | Từ chối, đưa cách thay thế an toàn | – |
| Đổi, gộp mã khi chưa chốt | Dừng dòng đó | Đưa hai nguồn, câu hỏi | HCNS |
| Báo quân số cho cơ quan nhà nước khi còn dòng treo | Dừng | Chốt dòng treo trước, rồi giao `hr-nop-bao-cao` | HCNS |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
