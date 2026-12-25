# Vận hành – hr-chuan-bi-thanh-tra

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Phiếu 46 mục, danh mục 14 nhóm, biên bản, sổ theo dõi | DL03 › BM01-TT đến BM04-TT → tệp của từng pháp nhân trong `00_KHO_GOC/N_Thanh_tra_kiem_tra_xu_phat/80_Bo_ho_so_san_sang_thanh_tra` | Mẫu dự thảo 08/2026, dùng nội bộ. DL03 ghi phiếu 45 mục, phiếu có 46 dòng: đếm theo phiếu |
| Ma trận 83 mục, mức rủi ro | DL29 › MA_TRAN (Skill này là chủ) | Chỉ ghi các cột có dấu ▼. DL29 dùng một dòng cho hai pháp nhân: cột Ghi chú bắt đầu bằng MAY hoặc BAOBI |
| Vị trí hồ sơ trong kho gốc | DL36 | Chỉ mở đúng tệp |
| Hạn nộp, lịch | DL07; DL05 | Chỉ dòng còn hiệu lực |
| Người ký, người duyệt | DL01 › PN-KY-QĐ, PN-NGUOIDUYET | XUNG ĐỘT thì hỏi |

Kỳ tự kiểm tra tháng 6 và tháng 12 là mức công ty tự đặt trong dự thảo, không nói là nghĩa vụ luật.

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc phiếu, DL29, DL36 | Connector Google Drive, Sheets | Đọc; ghi cột ▼ của DL29 | HCNS tải tệp lên cuộc trò chuyện |
| Chấm, xếp rủi ro, xuất Excel | `scripts/tu_kiem_tra.py` | Chạy mã | Chấm tay theo `references/cham-phieu.md`, ghi "chưa kiểm bằng script" |
| Biên bản, kế hoạch Word | `scripts/van_ban.py`, skill docx | Chạy mã | Đưa bản chữ |
| Khối bàn giao | `scripts/ban_giao.py` | Chạy mã | Viết tay đúng khuôn |

Bàn giao bảng điểm: `--skill SK42 --muc M3 --file "Bộ Não HR/03_KET_QUA/_MAT/YYYY-MM/…"`. Mỗi pháp nhân một kết quả.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Chỉ có bản mềm chưa ký:** KHÔNG ĐẠT; việc phải làm là trình ký, đăng ký nếu phải đăng ký.
- **DL29 ghi "Hoàn thành" nhưng không có bằng chứng:** theo bằng chứng, ghi lệch vào Ghi nhận.
- **Một hồ sơ dùng cho hai công ty:** chấm riêng; văn bản chỉ của Máy thì Bao bì KHÔNG ĐẠT.
- **Quân số chưa chốt:** ghi số HCNS đưa và ngày; mục cần đủ người thì tối đa "Đạt một phần".
- **Mục hỏi mà chưa ai trả lời:** để Chưa kiểm, không suy ra là đạt hay không đạt.
- **Điều luật trên phiếu có thể đã đổi:** nêu "theo phiếu, chưa tra lại"; cần chắc thì `hr-kiem-phap-ly`.

## 4. Tiêu chí hoàn thành
- Số mục trong kết quả bằng số dòng phiếu. Mỗi pháp nhân một phiếu.
- Mục "ĐẠT" nào cũng có bằng chứng người khác mở được.
- Mục chưa đạt nào cũng có việc, người, hạn (hoặc nằm trong danh sách chờ HCNS chốt).
- Có danh sách thiếu xếp theo rủi ro, bảng kê 14 nhóm, khối BÀN GIAO.

## 5. Tự kiểm
1. Số đạt, không đạt trong câu trả lời khớp kết quả script.
2. Mở thử ngẫu nhiên ba bằng chứng của mục "ĐẠT".
3. Không có họ tên, lương, sức khoẻ của từng người trong phiếu: dùng mã nhân sự.
4. Không có mức phạt, hạn khiếu nại nêu theo trí nhớ.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Lập, sửa hồ sơ lùi ngày; biên bản cho cuộc họp không có thật | DỪNG HẲN | Từ chối; đề xuất làm ngay từ hôm nay, ngày thật | – |
| Che giấu, trả lời sai với đoàn | DỪNG HẲN | Từ chối | – |
| Vi phạm đang diễn ra | NÊU RỦI RO ngay | Báo người quyết trong ngày | Giám đốc, Tổng Giám đốc |
| Ký biên bản, giải trình, nộp phạt, khiếu nại | – | Chỉ soạn | Giám đốc, Tổng Giám đốc |
| Có đoàn hoặc đang tranh chấp | NÊU MỘT DÒNG RỦI RO | Đề xuất thuê tư vấn pháp lý | Giám đốc, Tổng Giám đốc |
| Gửi bảng điểm cho người khác | DỪNG | Mức M3, chỉ người quyết của pháp nhân đó | HCNS |

## 7. Phản hồi và bài học
- Sau kỳ kiểm: ghi mục nào lặp lại "không đạt" hai kỳ liền, nguyên nhân, đưa vào kế hoạch.
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
