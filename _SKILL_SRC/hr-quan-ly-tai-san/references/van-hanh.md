# Vận hành – hr-quan-ly-tai-san

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Sổ tài sản, quyền, kiểm kê | DL30 (Skill này là chủ): TAI_SAN, QUYEN, KIEM_KE, SIM_CONG_TY, BAN_GIAO_CONG_VIEC | Đọc trạng thái, cột đang có lúc chạy; cấu trúc ở `references/so-va-phieu.md` mục 1 |
| Người, bộ phận, trạng thái | DL12 › NHAN_SU | Đang "cần xác nhận": kiểm lại với HCNS trước khi cấp |
| Người mới, ngày vào | DL16 › HOI_NHAP | Skill 18 ghi |
| Ngày cuối làm việc | DL25 (sheet Nghỉ việc) | Skill 22 ghi; chưa có thì hỏi HCNS |
| Mẫu bàn giao | DL03 › BM04-CD, BM06-TD | Dự thảo 08/2026 |
| Tên công ty, người quyết | DL01 | |

Công ty không dùng 1Office. Máy, email, tài khoản do HCNS quản trị.

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc, ghi DL30; đọc DL12, DL16, DL25 | Connector Google Sheets | Đọc; ghi DL30 | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Danh sách thu hồi, kiểm sổ, mã mới, kiểm kê | `scripts/so_tai_san.py` | Chạy mã | Làm tay theo bảng, ghi "chưa kiểm bằng script" |
| Phiếu Word | `scripts/van_ban.py`, skill docx | Chạy mã | Đưa bản chữ để HCNS in |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK48 --muc M2`) | Chạy mã | Viết tay đúng khuôn |

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Sổ không có dòng của người đó, hoặc cột MA_NS, NGAY_CAP để trống:** danh sách thu hồi trống không có nghĩa là không có gì phải thu. Hỏi quản lý trực tiếp, xem phiếu cấp cũ, hỏi người nghỉ, rà danh sách thành viên Drive, nhóm Zalo.
- **Không có số máy:** chụp ảnh mặt trước, mặt sau, vết trầy; cấp mã nội bộ, dán tem.
- **Sổ ghi người này, thực tế người khác giữ:** chưa sửa sổ; hỏi cả hai, ký phiếu chuyển.
- **Hai dòng cùng mã hoặc cùng số máy:** báo, chờ HCNS chốt dòng đúng.
- **Quản lý xin quyền rộng hơn cần thiết:** đề xuất mức thấp nhất, nêu một dòng rủi ro, hỏi lý do.
- **Người kiêm nhiệm hai công ty:** ghi pháp nhân sở hữu tài sản, không ghi theo người.

## 4. Tiêu chí hoàn thành
- Mỗi tài sản một dòng, một người; có phiếu cấp ký trước khi giao.
- Cấp và xác minh là hai ngày, hai bằng chứng riêng.
- Người nghỉ: mọi quyền khoá trong ngày cuối, có bằng chứng hệ thống; tài khoản chung đã đổi mật khẩu.
- Kiểm kê: số khớp + số lệch = số trong sổ; dòng lệch có người, hạn.

## 5. Tự kiểm
1. Phiếu, sổ, câu trả lời không có mật khẩu, không có họ tên kèm số định danh.
2. Không có chữ "đã cấp", "đã khoá", "đã thu" thiếu bằng chứng.
3. Số dòng trong câu trả lời khớp kết quả script.
4. Biên bản hỏng, mất không kết luận lỗi, không nêu tiền đền.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Giữ lương, trừ lương chờ trả máy | DỪNG HẲN | Từ chối, nêu cách đúng | – |
| Ghi, gửi mật khẩu; mở email riêng của nhân viên | DỪNG HẲN | Từ chối | – |
| Ghi "đã khoá" khi chưa khoá; ký lùi ngày phiếu cấp | DỪNG HẲN | Từ chối | – |
| Quyền còn mở sau ngày cuối | NÊU RỦI RO ngay | Khoá ngay, báo `hr-bao-ve-du-lieu` | HCNS |
| Cấp quyền cao, thanh lý, cho mượn dài ngày | – | Soạn đề nghị | Giám đốc, Tổng Giám đốc |
| Bồi thường | – | Chuyển hồ sơ | `hr-xu-ly-ky-luat`, người quyết |

## 7. Phản hồi và bài học
- Sau mỗi lần thu hồi: ghi thứ nào bị quên, hệ thống nào khoá chậm, bổ sung vào danh sách cấp.
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
