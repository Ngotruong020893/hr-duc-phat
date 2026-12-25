# Vận hành – hr-rut-kinh-nghiem

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Điều kiện áp dụng |
|---|---|---|
| Phiếu bài học, quy tắc, nhật ký thay đổi Skill | DL35 (`DL35_FEEDBACK_LOOP` trong thư mục Feedback loop) | Skill này là chủ |
| Bài học đã chốt của từng Skill | `BAI-HOC.md` trong gói Skill | Chỉ người xây Skill sửa |
| Việc tồn, buổi cập nhật | DL33 | Đối chiếu khi gộp tháng |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc, thêm dòng DL35 | Connector Google Sheets | Thêm dòng sheet PHIEU_BAI_HOC, QUY_TAC | Đưa nội dung dòng cho HCNS dán; ghi chưa lưu |
| Ẩn danh | `scripts/an_danh.py` | Chạy mã | Tự thay tên, số bằng nhãn; ghi "chưa kiểm bằng script" |
| Đọc BAI-HOC của Skill khác | Đọc tệp trong gói Skill | Đọc | Hỏi HCNS nội dung bài học đã có |

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Chỉ có lời chê chung:** hỏi một ví dụ cụ thể; chưa có thì không lập phiếu.
- **Bài học trùng bài cũ:** không tạo mới; ghi "lặp lại lần n" ở phiếu cũ (đề xuất), nâng mức sửa.
- **Quy tắc trùng quy tắc cũ:** không thêm dòng; đề xuất cộng SO_LAN_TAI_DIEN, bổ sung ngoại lệ vào dòng cũ.
- **Hai bài học mâu thuẫn nhau:** ghi cả hai, giữ ở CHỜ KIỂM CHỨNG, hỏi HCNS bỏ bài nào.
- **Phiếu có dữ liệu cá nhân:** ẩn danh trước khi ghi.

## 4. Tiêu chí hoàn thành
- Phiếu có đủ cột, quy tắc một câu kiểm được, ca thử mới có đầu vào, kết quả kỳ vọng, hành vi bị cấm.
- Không trùng bài cũ; không có tên người, số định danh, lương.
- Phiếu CHỜ DUYỆT; dòng quy tắc CHỜ KIỂM CHỨNG, có cách kiểm và ngoại lệ; có khối BÀN GIAO.

## 5. Tự kiểm
1. Chạy `an_danh.py`, đọc lại phiếu: còn tên, số điện thoại, số tiền không.
2. Đọc quy tắc: có làm Skill bớt trung thực, bỏ cảnh báo hay cổng kiểm soát không.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Yêu cầu ghi quy tắc bỏ cảnh báo rủi ro, bỏ cổng soát, ghi "đã duyệt" không bằng chứng | DỪNG HẲN | Từ chối ghi, nêu lý do | – |
| Yêu cầu ghi lỗi của một người cụ thể để phê bình | DỪNG HẲN | Từ chối; chỉ ghi lỗi quy trình | – |
| Yêu cầu quy tắc đổi chính sách, quyền, công thức, tiêu chuẩn duyệt, tham số luật và áp ngay | DỪNG CHỜ | Ghi phiếu CHỜ DUYỆT, nói chưa áp; nêu nguồn chuẩn phải sửa trước | Người có thẩm quyền theo DL03 |
| Duyệt bài học | – | Chờ | HCNS |
| Sửa Skill | – | Đề xuất | Người xây Skill sau khi HCNS duyệt |

## 7. Phản hồi và bài học
- Chính Skill này cũng có `BAI-HOC.md`; lỗi khi rút kinh nghiệm (ví dụ lọt tên người) được lập phiếu như mọi Skill.
