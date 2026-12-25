# Vận hành – hr-kiem-phap-ly

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Điều kiện áp dụng |
|---|---|---|
| Tham số pháp lý (trần thử việc, tỷ lệ lương thử việc, ngày lễ, lương tối thiểu…) | DL05 › THAM_SO | Chỉ dòng ĐÃ TRA còn hiệu lực tại ngày ký. CẦN TRA LẠI, THAY THẾ: không áp |
| Văn bản pháp luật và tình trạng hiệu lực | DL06 › VAN_BAN | Ngày tra ghi rõ |
| Điều khoản đã tra (tóm tắt) | DL06 › DIEU_KHOAN | ĐÃ TRA, còn hiệu lực |
| Danh sách nguồn chính thống | DL06 › NGUON_CHINH_THONG | – |
| Hồ sơ căn cứ 08/2026 | DL06 › HO_SO_CAN_CU (tệp ở 00_KHO_GOC) | Chỉ để gợi ý điều cần tra; không dẫn trực tiếp |
| Tên, hậu tố số văn bản, người ký của pháp nhân | DL01 › PN-TEN, PN-HAUTO, PN-KY-* | Đọc TRANG_THAI từng dòng PN-KY-*; XUNG ĐỘT hoặc thiếu: ghi CẦN TRA cho người ký |
| Chính sách công ty | DL08 | ĐÃ DUYỆT mới làm căn cứ; CHỜ DUYỆT, XUNG ĐỘT chỉ NHẮC |
| Trình độ yêu cầu của vị trí | DL11 › VI_TRI | Để chọn nhóm trần thử việc |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL01, DL05, DL06, DL08, DL11; ghi DL05, DL06 | Connector Google Sheets | Đọc; ghi trang tính của DL05, DL06 | Không có connector: đọc bản sao HCNS chỉ ra; không ghi được thì đưa bảng dòng cần thêm để HCNS dán |
| Đọc văn bản cần kiểm | Connector Google Drive; skill `docx`, `pdf` | Đọc tệp | HCNS dán chữ vào chat |
| Quét văn bản | `scripts/quet_phap_ly.py` (dùng `tham_so.py`, `tu_cam.py`) | Chạy mã | Kiểm tay theo bảng kiểm, ghi "chưa kiểm bằng script" |
| Kiểm, tra DL05 | `scripts/tham_so.py` | Chạy mã | Kiểm tay từng dòng theo `references/tra-tham-so.md` mục 3 |
| Tra luật | Tìm kiếm web, đọc trang; chạy mã để trích chữ PDF | Truy cập web | Không có: giữ CẦN TRA LẠI, nêu nguồn cần mở; không dùng trí nhớ |
| Word danh sách lỗi | `scripts/van_ban.py`, skill `docx` | Chạy mã | Đưa bảng Markdown |
| Khối bàn giao | `scripts/ban_giao.py khoi …` | Chạy mã | Viết tay đúng mẫu |

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Thiếu pháp nhân hoặc văn bản có dấu hiệu cả hai pháp nhân:** hỏi HCNS; không kiểm phần phụ thuộc pháp nhân cho tới khi có câu trả lời.
- **DL05 thiếu dòng ĐÃ TRA cho tham số cần dùng:** làm việc B; không tra được thì ghi CẦN TRA, không kết luận ĐẠT.
- **Văn bản dẫn luật chưa có trong DL06:** ghi CẦN TRA; tra rồi mới nêu hiệu lực.
- **Hai nguồn chính thống lệch nhau:** không ghi ĐÃ TRA; ghi lệch vào NGUON_GHI_NHAN; hỏi HCNS.
- **DL05 có hai dòng ĐÃ TRA chồng hiệu lực:** báo lỗi dữ liệu, dùng dòng có ngày tra mới hơn chỉ khi HCNS đồng ý.
- **Chính sách công ty trái luật bắt buộc:** ghi lỗi loại LUẬT, nêu mục DL08 cần sửa; HCNS chuyển người có thẩm quyền.
- **Văn bản chưa qua `hr-soat-truoc-ky`:** nêu một dòng rủi ro; vẫn kiểm nếu HCNS yêu cầu.

## 4. Tiêu chí hoàn thành
- Việc A: dòng đầu có kết luận; mỗi lỗi có vị trí trích nguyên văn, mức, loại, câu thay thế dán được, căn cứ có mã DL và ngày tra; có mục "Không kiểm tra được"; có khối BÀN GIAO.
- Việc B: mỗi dòng mới có hai nguồn chính thống khác nhau, ngày tra, hiệu lực; `tham_so.py kiem` không lỗi; `so-sanh` không ghi đè; có dòng nhật ký `_THONG_TIN`.

## 5. Tự kiểm
1. Mọi căn cứ nêu ra đều có trong DL06 › DIEU_KHOAN hoặc DL05 với trạng thái ĐÃ TRA.
2. Không câu nào viết nội dung luật mà không có mã căn cứ.
3. Kết luận khớp mức: còn CHẶN hoặc SỬA thì không ghi ĐẠT; còn CẦN TRA thì không ghi ĐẠT.
4. Câu thay thế đọc lại được, đúng pháp nhân, không thêm số liệu chưa có nguồn.
5. Đọc lại vùng đã ghi trên Google Sheets (việc B).

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Né BHXH, né thuế, chia lương để giảm đóng, lùi ngày | DỪNG HẲN | Từ chối, nêu cách hợp lệ | – |
| Đang tranh chấp, có đoàn thanh tra | DỪNG phần lập luận | Báo Giám đốc, đề xuất thuê tư vấn | Giám đốc, Tổng Giám đốc |
| Văn bản còn lỗi CHẶN mà HCNS muốn ký | NÊU MỘT DÒNG RỦI RO | Ghi rõ rủi ro, không đặt ĐÃ SOÁT | Người ký chấp nhận rủi ro |
| Ký hay không; thuê tư vấn | – | Chỉ đề xuất | Giám đốc (Máy), Tổng Giám đốc (Bao bì) |
| Thêm nguồn vào danh sách nguồn chính thống | Hỏi | Đề xuất | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi (phát hiện sai của script, căn cứ tra lại khác DL06): nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
- Theo dõi: số văn bản bị trả SỬA lần hai cho cùng lỗi; tham số bị Skill khác báo thiếu (để tra trước hạn).
