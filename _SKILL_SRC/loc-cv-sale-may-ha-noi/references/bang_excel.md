# Bảng Excel kết quả lọc CV

`dung_bang.py` dựng từ `ket_qua.json` (đã qua `kiem_phieu.py`) và `bieu_mau.json`. Phông Times New Roman, in ngang A4. Sau khi dựng, chạy `recalc.py` của skill xlsx (0 lỗi công thức), xem nhanh trang Danh sách gọi và một phiếu.

Trang theo thứ tự:

- **Danh sách gọi:** STT, nhóm xử lý, mã, họ tên, điện thoại theo CV, tổng, nhóm theo điểm, một cột cho mỗi điều kiện tối thiểu (trạng thái kèm số tháng hoặc trình độ), trạng thái dữ liệu, đề xuất, điều cần hỏi khi gọi, "Mở CV", hai cột nền vàng HCNS ghi (kết quả gọi, quyết định chọn trong danh sách), lý do chưa phù hợp.
- **Tổng hợp (A):** xếp theo nhóm xử lý rồi tổng điểm giảm dần; ba khối: hồ sơ đã chấm, hồ sơ chờ bổ sung, hồ sơ chưa thể chấm; cột hạng theo điểm, kinh nghiệm, điều kiện tối thiểu, điểm từng tiêu chí; ghi chú đồng điểm, điều kiện, dòng dữ liệu ứng viên.
- **Tổng kết lô (C):** số tệp, hồ sơ duy nhất, trùng, chấm đủ, chờ bổ sung, chưa thể chấm; số theo nhóm điểm, nhóm xử lý, trạng thái từng điều kiện; hạn chế dữ liệu; nhật ký ngắn; việc đổi tên.
- **Cách chấm:** tiêu chí và dải điểm theo DL11 (bỏ dải không dùng), ngưỡng, điều kiện tối thiểu, quy ước chung, kết quả kiểm bằng chứng, xác nhận, dòng dữ liệu ứng viên.
- **Đổi tên tệp:** khi có đổi tên.
- **Phiếu SM-xx (B):** thông tin, kinh nghiệm, một dòng cho mỗi điều kiện tối thiểu, tóm tắt, bảng tiêu chí (điểm ở ô nền vàng, có kiểm nhập 0–tối đa), tổng, nhóm, trạng thái, nhóm xử lý, đề xuất, điểm mạnh, khoảng thiếu, lý do chưa phù hợp, câu hỏi sơ vấn, điều kiện xem xét lại, ô HCNS ký xác nhận.

Tổng, nhóm, hạng, số đếm là công thức: HCNS sửa điểm ở phiếu thì mọi trang tự cập nhật (thứ tự dòng không tự sắp lại). Điều kiện tối thiểu là dữ kiện ghi sẵn, không đổi theo điểm. Liên kết "Mở CV" là tên tệp tương đối: đặt bảng cùng thư mục với các CV.
