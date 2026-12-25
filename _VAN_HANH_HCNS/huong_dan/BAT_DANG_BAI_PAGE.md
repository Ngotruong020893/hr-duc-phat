# Bật đăng bài lên Page Đức Phát Tuyển Dụng

Làm một lần, do người có toàn quyền trên Page tự làm. Không gửi khóa vào khung chat, email hay tệp nào.

1. Mở https://developers.facebook.com, đăng nhập bằng tài khoản đang quản trị Page, tạo một ứng dụng của Đức Phát.
2. Xin quyền cho ứng dụng: `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`.
3. Chuyển ứng dụng sang chế độ **Live**. Ở chế độ Development, bài đăng chỉ người trong ứng dụng thấy, ứng viên không thấy.
4. Lấy khóa người dùng dài hạn, rồi từ đó lấy khóa của Page (Page access token). Hướng dẫn của Facebook: https://developers.facebook.com/docs/facebook-login/guides/access-tokens/get-long-lived
5. Bấm đúp `_VAN_HANH_HCNS/DAT_KHOA_PAGE.cmd`, dán khóa Page, bấm Enter. Máy kiểm đúng tên Page rồi mới lưu, có mã hóa theo tài khoản Windows này.
6. Nói với Claude: “Bật đăng bài lên Page tuyển dụng”.

**Chưa chắc:** Facebook có thể đòi xét duyệt ứng dụng trước khi cho dùng quyền đăng bài ở chế độ Live. Tài liệu đọc ngày 24/12/2026 chưa nói rõ trường hợp người lập ứng dụng cũng là người quản trị Page.

**Tắt:** nói “Tắt đăng bài lên Page”. Bài đã hẹn giờ vẫn nằm trên Facebook; muốn bỏ thì nói rõ bài nào.
