# Vận hành – hr-nop-bao-cao

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Biên nhận | DL28 › BIEN_NHAN (chủ) | Cột BIEN_NHAN trống hoặc ghi "Chưa thấy" là chưa có bằng chứng đã nộp |
| Lịch nghĩa vụ | DL07 › LICH; DL26 › LICH_NGHIA_VU | Nguồn hạn nội bộ, đối chiếu luật |
| Lao động | DL12 | Số chốt tại ngày báo cáo |
| An toàn, tai nạn | DL26; DL25 › TAI_NAN | Chỉ số đếm, không tên |
| Đào tạo | DL32 | Khi mẫu yêu cầu |
| Luật, mẫu | DL05, DL06 | Có ngày tra |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL05, DL06, DL07, DL12, DL25, DL26, DL32; ghi DL28 | Connector Google Sheets | Đọc; ghi đúng trang nêu bên | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Tính hạn | `scripts/ngay_lam_viec.py`, `scripts/quet_han.py` | Chạy mã | Đếm tay trên lịch |
| Tệp Word | `scripts/van_ban.py`, skill docx | Chạy mã | Đưa bản chữ để dán vào mẫu |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK10`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Số người chưa chốt:** lập được phần khung, để trống số, nêu dòng treo; không nộp.
- **Không biết kỳ trước đã nộp chưa:** ghi "chưa thấy biên nhận", nêu nơi cần tìm.
- **Hai hạn khác nhau trong lịch và trong luật:** lấy hạn sớm hơn, nêu cả hai.
- **Mẫu mới, mẫu cũ:** dùng mẫu theo văn bản đang hiệu lực đã tra; chưa tra thì hỏi pháp lý.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Số khớp sổ quản lý lao động; đúng mẫu; tách pháp nhân và địa điểm.
- Mỗi báo cáo có hạn, người ký, người nộp, trạng thái biên nhận.

## 5. Tự kiểm
1. Tổng nam nữ, tổng loại hợp đồng bằng tổng số lao động.
2. Không có báo cáo nào ghi đã nộp mà thiếu biên nhận.
3. Hạn nội bộ sớm hơn hạn luật.
4. Ngày tra mẫu được ghi.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Ghi số không có thật | DỪNG HẲN | Từ chối, nêu cách thu số thật | – |
| Đã quá hạn | Nêu một dòng rủi ro, làm ngay | Bộ nộp bù, lý do thật | Giám đốc, Tổng Giám đốc |
| Số lệch giữa các cơ quan | Dừng nộp | Giải trình trước | HCNS, người ký |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
