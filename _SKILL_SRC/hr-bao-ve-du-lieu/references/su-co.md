# Xử lý sự cố dữ liệu cá nhân – hr-bao-ve-du-lieu

Mục lục: 1 Năm bước · 2 Chặn ngay theo loại sự cố · 3 Đánh giá mức độ · 4 Phiếu sự cố · 5 Mẫu thông báo · 6 Ví dụ đạt, không đạt

## 1. Năm bước (làm theo thứ tự, ghi giờ từng bước)
1. **Chặn** trong giờ đầu: dừng lan rộng (mục 2). Không chờ đủ thông tin mới chặn.
2. **Ghi nhận:** giờ phát hiện (lúc người đầu tiên biết), ai phát hiện, giờ chặn, việc đã làm. Không rõ giờ xảy ra thì ghi "chưa rõ", không đoán.
3. **Đánh giá** (mục 3): loại dữ liệu, số người bị ảnh hưởng (đếm theo mã), ai đã nhận hoặc mở, khả năng bị dùng sai.
4. **Trình báo:** hạn báo cơ quan theo DL05 › TS-DLCN-SUCO-HAN (dòng ĐÃ TRA; đọc cột TEN: nghĩa vụ báo gắn với điều kiện vi phạm có thể gây tổn hại), cách gửi theo TS-DLCN-SUCO-NOIDUNG; tính hạn bằng `scripts/bao_ve_du_lieu.py su-co`. Có phải báo người bị ảnh hưởng hay không theo TS-DLCN-SUCO-CHUTHE*. Lộ lương, CCCD thường đủ điều kiện tổn hại về tài sản, danh dự: trình người quyết như trường hợp phải báo, ghi rõ đây là đánh giá của Skill. Người quyết quyết báo hay không, Skill soạn sẵn.
5. **Khắc phục:** nguyên nhân, việc để không lặp lại, người làm, hạn; ghi DL27 › SU_CO; nhắc HCNS gọi `hr-rut-kinh-nghiem`.

Không có dòng TS-DLCN-SUCO-HAN ĐÃ TRA: không nêu số giờ theo trí nhớ; ghi "hạn báo theo luật chưa tra", trình người quyết ngay trong ngày, đề nghị `hr-kiem-phap-ly` tra gấp.

## 2. Chặn ngay theo loại sự cố
| Sự cố | Việc chặn (HCNS hoặc người giữ tài khoản làm) |
|---|---|
| Gửi nhầm tệp qua Drive | Gỡ quyền người nhận; tắt liên kết công khai; xem mục Hoạt động của tệp để biết đã mở chưa |
| Gửi nhầm qua email | Thu hồi nếu còn được; đề nghị người nhận xoá và trả lời xác nhận đã xoá (lưu thư trả lời làm bằng chứng) |
| Gửi nhầm qua Zalo, tin nhắn | Thu hồi tin; đề nghị người nhận xoá, xác nhận bằng tin nhắn |
| Mất máy, điện thoại | Đăng xuất tài khoản Google từ xa, đổi mật khẩu, khoá thiết bị nếu được |
| Tài khoản bị chiếm | Đổi mật khẩu, bật xác minh hai bước, gỡ thiết bị lạ; chuyển đơn vị hỗ trợ kỹ thuật |
| Không rõ ai đã mở | Coi như đã lộ; gỡ mọi quyền thừa trước; xem nhật ký Hoạt động của tệp (Drive: chuột phải › Hoạt động; chỉ thấy người trong cùng tổ chức nếu có Workspace) |

## 3. Đánh giá mức độ
| Mức | Dấu hiệu |
|---|---|
| CAO | Dữ liệu mức M3 (lương, CCCD, tài khoản, sức khỏe, kỷ luật) của từ 1 người trở lên đã tới người ngoài, hoặc không xác định được ai đã xem |
| TRUNG BÌNH | Dữ liệu M2 (danh sách theo mã, sổ tuyển dụng) tới người ngoài; hoặc M3 tới người trong công ty không có quyền, đã xác nhận xoá |
| THẤP | Đã chặn trước khi có người mở (có bằng chứng từ nhật ký) |
Mức chỉ để ưu tiên; nghĩa vụ báo theo luật do DL05, DL06 quyết, không theo bảng này.

## 4. Phiếu sự cố (Word, mức M3, không chép nội dung dữ liệu bị lộ)
| Mục | Nội dung |
|---|---|
| Mã sự cố, pháp nhân | SC-YYYYMMDD-nn |
| Giờ phát hiện / người phát hiện | dd/mm/yyyy hh:mm / chức danh |
| Mô tả ngắn | loại sự cố, kênh (Drive, email, Zalo…), không ghi số tiền, tên người |
| Dữ liệu bị ảnh hưởng | loại (lương, CCCD…), số người, danh sách mã để ở tệp riêng trong `_MAT` |
| Đã chặn | việc, giờ, bằng chứng |
| Mức độ | CAO / TRUNG BÌNH / THẤP, lý do |
| Hạn báo cơ quan | theo script (hoặc "chưa tra") |
| Việc chờ người quyết | báo cơ quan; báo người bị ảnh hưởng; trước giờ nào |
| Khắc phục | nguyên nhân, việc, người, hạn |

## 5. Mẫu thông báo cho người bị ảnh hưởng (soạn sẵn, người quyết duyệt mới gửi)
Gồm: chuyện gì đã xảy ra (ngắn, đúng sự thật); dữ liệu nào của anh/chị liên quan; công ty đã làm gì để chặn; anh/chị nên làm gì (ví dụ cảnh giác cuộc gọi giả danh); đầu mối liên hệ (HCNS). Không đổ lỗi cá nhân, không hứa điều chưa làm. Gửi riêng từng người, không gửi chung một thư lộ danh sách.

## 6. Ví dụ
- Đạt: "Gửi nhầm bảng lương T12 lúc 09:05 cho 1 người ngoài công ty. Đã gỡ quyền lúc 09:20. Dữ liệu của 11 người (mã ở tệp riêng). Hạn báo cơ quan: [theo script]. Cần chị quyết báo cơ quan và báo 11 người trước [giờ]."
- Không đạt: "Nhắc mọi người cẩn thận hơn." (không giờ, không chặn, không người quyết)
