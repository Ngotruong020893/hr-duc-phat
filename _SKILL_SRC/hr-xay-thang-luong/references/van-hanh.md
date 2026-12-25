# Vận hành – hr-xay-thang-luong

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Thang | DL09a (chủ) | Đọc trạng thái; thang chưa ký chưa áp dụng |
| Bậc từng người | DL09b (chủ, M3) | Chỉ HCNS, người duyệt |
| Tối thiểu, địa bàn | DL05 › TS-LTT, TS-LTT-DIABAN | Tại ngày áp dụng |
| Nơi làm | DL02 › VI_TRI | Kho, chi nhánh |
| Nâng bậc | DL08 › CS-NANGBAC, CS-THANGLUONG-2027 | Có thể XUNG ĐỘT |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL02, DL05, DL08, DL12; ghi DL09a, DL09b | Connector Google Sheets | Đọc; ghi đúng trang nêu bên | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Kiểm, so sánh, xếp bậc | `scripts/thang_luong.py` (cần `scripts/so_tien.py`, `scripts/tham_so.py`, `scripts/ngay_lam_viec.py`) | Chạy mã | So từng bậc trên bảng tính, ghi "chưa kiểm bằng script" |
| Tệp Word | `scripts/van_ban.py`, skill docx | Chạy mã | Đưa bản chữ để dán vào mẫu |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK32`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Chưa rõ vùng của một nơi làm:** tra địa bàn; không có thì dừng phần nơi đó, giao `hr-kiem-phap-ly`.
- **Điều kiện nâng bậc hai nguồn khác nhau:** đưa danh sách theo cả hai cách, nêu ai bị ảnh hưởng.
- **Không có thang đã ký:** ghi "chưa có thang hiệu lực", dùng bản dự thảo làm nền so sánh.
- **Người không thuộc nhóm nào:** nêu, hỏi chức danh.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Không bậc nào dưới tối thiểu, không ai giảm lương, khoảng cách bậc hợp lý.
- Mọi người có bậc; người ngoài thang được nêu.
- Có đủ hồ sơ tham khảo ý kiến và công khai.

## 5. Tự kiểm
1. Chạy lại công cụ trên bản cuối.
2. Đếm người trong bảng xếp bậc bằng số người pháp nhân đó.
3. Mức tối thiểu lấy đúng ngày áp dụng, đúng vùng.
4. Chat không có mức lương gắn với mã.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Chuyển lương thành hỗ trợ, hạ lương | DỪNG HẲN | Từ chối, đưa phương án hợp lệ | – |
| Chưa rõ vùng | Dừng phần đó | Tra địa bàn | HCNS, `hr-kiem-phap-ly` |
| Điều kiện nâng bậc mâu thuẫn | Dừng phần chốt danh sách | Hai danh sách, hỏi | Giám đốc, Tổng Giám đốc |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
