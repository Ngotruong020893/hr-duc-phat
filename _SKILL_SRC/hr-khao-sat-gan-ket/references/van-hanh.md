# Vận hành – hr-khao-sat-gan-ket

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Câu trả lời kỳ này | Tệp HCNS tải lên | Đã bỏ cột nhận dạng; không lưu vào Bộ Não HR |
| Phiếu thôi việc đã ẩn danh | DL25 › NGHI_VIEC | Chỉ đọc phần phiếu; không đọc phần hồ sơ người nghỉ |
| Số người được mời | DL12 › QUAN_SO | Chỉ số lượng; lệch thì hỏi số đã mời thật |
| Mẫu phiếu thôi việc | DL03 › BM05-CD | Dự thảo 08/2026 |
| Kết quả kỳ trước | Báo cáo trong `03_KET_QUA` | Chỉ bản đã ẩn danh |

Skill này không ghi sổ dữ liệu nào.

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Tính tỷ lệ trả lời, điểm chủ đề, gộp nhóm nhỏ, đếm lý do nghỉ | `scripts/khao_sat.py` (cần `scripts/che_danh.py`, `scripts/an_danh.py`) | Chạy mã | Chỉ báo tỷ lệ trả lời và chủ đề câu mở; không tự tính điểm theo nhóm |
| Đọc DL03, DL12, DL25 (phiếu ẩn danh) | Connector Google Sheets | Đọc | Nhờ HCNS dán phần cần |
| Báo cáo Word | `scripts/van_ban.py`, skill docx | Chạy mã | Đưa bản chữ |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK53 --muc M2`) | Chạy mã | Viết tay đúng khuôn |

Skill không tự tạo Google Form: đưa nội dung và cách cài để HCNS tạo.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Có cột tên, mã, email, dấu thời gian:** dừng, hướng dẫn xoá cột, trộn dòng rồi gửi lại; không nhắc lại giá trị trong cột đó.
- **Dưới ngưỡng người trả lời:** không điểm, không trích câu; hỏi vì sao ít người trả lời, đề xuất kéo dài hạn một lần hoặc phiếu giấy thùng kín.
- **Số người trả lời nhiều hơn số mời:** có người trả lời hai lần; nêu ra, không tự loại dòng.
- **Câu trả lời lộ danh tính:** bỏ chi tiết, viết lại ý chung; không chắc thì không trích.
- **Hai pháp nhân trả lời chung:** được nếu HCNS muốn; tách riêng chỉ khi mỗi bên đủ ngưỡng và phiếu có hỏi.
- **Không có kỳ trước:** ghi "kỳ gốc", không so với con số ngoài công ty.

## 4. Tiêu chí hoàn thành
- Phiếu đúng 10–12 câu, một câu mở, dưới 5 phút.
- Báo cáo một trang: tỷ lệ trả lời, điểm chủ đề, ba vấn đề, tối đa ba hành động có người, hạn.
- Có ngày báo lại trong 30 ngày, ngày xoá dữ liệu gốc.
- Không ai đoán được người trả lời từ báo cáo.

## 5. Tự kiểm
1. Đọc lại từng câu trích: người cùng phòng có đoán ra ai không? Có thì bỏ.
2. Không có điểm của nhóm dưới ngưỡng; không thể lấy tổng trừ ra điểm nhóm đó.
3. Không có từ "đa số", "hầu hết" khi không kèm số.
4. Mỗi hành động làm được trong ba tháng, không quá ba việc.
5. Không nêu tên, chức danh của quản lý bị điểm thấp.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Tìm người chấm thấp, người viết câu nào | DỪNG HẲN | Từ chối, đưa cách xử lý nội dung được nêu | – |
| Cài phiếu thu ngầm email, gắn mã từng người mà nói là ẩn danh | DỪNG HẲN | Từ chối, đưa cách cài đúng | – |
| Tố cáo nghiêm trọng trong câu mở | Tách riêng | Báo HCNS, chuyển `hr-giai-quyet-khieu-nai`, không truy người viết | Giám đốc, Tổng Giám đốc |
| Hạ ngưỡng ẩn danh | DỪNG HẲN | Giữ ngưỡng của script | – |
| Chọn hành động, công bố kết quả | – | Trình ba đề xuất | Giám đốc (Máy), Tổng Giám đốc (Bao bì) |

## 7. Phản hồi và bài học
- Ghi câu hỏi nào vô ích, hành động nào có tác dụng, kỳ này đã báo lại chưa.
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
