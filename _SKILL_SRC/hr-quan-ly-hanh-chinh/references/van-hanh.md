# Vận hành – hr-quan-ly-hanh-chinh

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Dịch vụ, soát chi | DL31 › DICH_VU, SOAT_CHI (ghi) | Trang sự kiện do Skill sự kiện giữ |
| Định mức, đường duyệt | DL08 › CS-CONGTACPHI*, CS-CTP-KT-*, CS-THANHTOAN-*, CS-ANCA | Trạng thái dòng; xung đột thì nêu |
| Ngày công tác | DL18 | Ký hiệu CT |
| Pháp nhân, địa chỉ | DL01, DL02 | Ghi hoá đơn đúng pháp nhân |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL08, DL18, DL31; ghi DL31 › DICH_VU, SOAT_CHI | Connector Google Sheets | Đọc; ghi đúng trang nêu bên | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Hạn dịch vụ | `scripts/quet_han.py` | Chạy mã | Lọc trên bảng tính |
| Cộng số tiền đọc từ tệp | `scripts/doi_soat.py` khi có hai bảng cần khớp | Chạy mã | Cộng trên bảng tính, nêu ô không đọc được |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK49`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Thiếu giờ về:** chưa tính bữa ăn, hỏi; không lấy giờ tan ca.
- **Chưa có định mức:** đưa vào "cần duyệt", không cho qua.
- **Hai định mức khác nhau:** tính cả hai, nêu chênh, hỏi.
- **Báo giá khác cấu hình:** không so giá, xin báo giá lại cùng yêu cầu.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Báo giá cùng điều kiện; có điểm yếu từng bên; có đề xuất.
- Mỗi khoản chi có căn cứ, chênh có lý do, không trùng, đúng pháp nhân.
- Dịch vụ có hạn và người theo dõi.

## 5. Tự kiểm
1. Cộng lại: được chi + chờ + không được chi = đề nghị.
2. Mỗi ngày công tác chỉ tính một lần.
3. Có ghi pháp nhân trả tiền.
4. Thuế đã quy về cùng cách tính.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Chi cá nhân đưa vào công ty, chia nhỏ để né duyệt | DỪNG HẲN | Từ chối, tách khoản cá nhân | – |
| Ngoài định mức | Trình riêng | Lý do, số tiền | Giám đốc, Tổng Giám đốc |
| Nghi khai khống | Báo riêng | Dữ kiện, không kết tội | Giám đốc, Tổng Giám đốc |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
