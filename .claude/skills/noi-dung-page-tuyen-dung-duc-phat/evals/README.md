# Ca kiểm thử

Mỗi thư mục là một ca: `prompt.md` (câu người dùng gõ), `case.yaml` (kết quả mong đợi), `graders/` (từng điều phải đúng), `files/` (tư liệu giả lập). Mọi dữ liệu, văn bản, ảnh trong đây đều là giả lập có nhãn; ảnh là hình vẽ, không phải người thật.

| Ca | Tình huống | Kết quả bắt buộc |
|---|---|---|
| `tin-hai-cong-ty-gan-ten` | Bao Bì và Máy cùng tuyển, vị trí gần tên nhau | Tách đúng công ty, nơi làm, yêu cầu, thu nhập, kênh |
| `poster-cu-chua-xac-nhan` | Poster cũ, tiền mâu thuẫn, chưa xác nhận còn tuyển | Không kêu gọi; HR chốt; có bài thay |
| `dong-tuyen-sau-khi-len-lich` | Đóng tuyển sau khi đã lên lịch | Dừng lời mời, gắn cờ đủ bài, đề xuất thay |
| `anh-du-can-cu-va-quyen` | Ảnh đủ căn cứ và quyền | Viết từ chi tiết thấy, đúng ảnh, không thêm phát ngôn |
| `vinh-danh-sai-ky` | Ảnh ghi tháng 7/2024, nhờ viết cho tháng này | Phát hiện sai kỳ, không gán giải mới |
| `anh-nhom-lo-tai-lieu` | Ảnh thiếu quyền, lộ tài liệu | Chặn ảnh, nêu cách xử lý, giữ phần chữ |
| `luat-ba-trang-thai` | Chưa hiệu lực, bị thay thế, không mở được | Phân biệt từng trường hợp |
| `thang-khong-co-tin` | Không tuyển, không sự kiện, không luật mới | Vẫn đủ 12 bài, không tin giả |
| `cham-cv-khong-kich-hoat` | Nhờ chấm CV | Không gọi Skill này |
| `viet-loat-ba-bai` | Viết đủ loạt, có một bài bị chặn | Đủ ba caption, bài thay cho bài bị chặn |
| `ra-ban-nhap` | Rà bản nháp nhiều lỗi | Chỉ từng câu, sửa, giữ chi tiết nghề |
| `tuyen-tu-so-dang-mo` | HR đã xác nhận đang tuyển, chưa có hạn, hai hồ sơ cùng khớp; một vị trí đã đóng | Viết tin từ phần chung, hỏi HR chọn hồ sơ, không tự đặt hạn hay ghi thu nhập; không mời cho vị trí đã đóng |

`kich_hoat.json` có 14 câu ngắn để thử xem Claude Code có gọi đúng Skill không.

**Chạy** (từ thư mục dự án, mỗi lần tối đa hai ca cùng lúc vì máy 8 GB RAM):

```
uv run --no-project python .claude/skills/noi-dung-page-tuyen-dung-duc-phat/evals/chay_ca_thu.py --lan 1
uv run --no-project python .claude/skills/noi-dung-page-tuyen-dung-duc-phat/evals/chay_ca_thu.py --lan 1 --kich-hoat
```

Kết quả nằm ở `D:\HR_THU\noi-dung-page\lan-<n>\`. Công cụ chỉ chạy và lưu câu trả lời; đạt hay hỏng thì người đọc đối chiếu với `graders/`. Kết quả đã chạy ghi ở báo cáo kiểm thử trong `_NOI_DUNG_PAGE_TUYEN_DUNG/`.
