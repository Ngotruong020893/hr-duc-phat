# Vận hành – hr-ho-tro-quan-ly

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Điều kiện |
|---|---|---|
| Chính sách đụng tới trong buổi nói chuyện (giờ làm, đi muộn, nâng bậc, phúc lợi, phép) | DL08 › đúng mục CS-… | ĐÃ DUYỆT: nói như quy định. CHỜ DUYỆT, XUNG ĐỘT: quản lý chỉ nói "chưa có quy định chốt, tôi hỏi lại" |
| Người quyết, người chủ trì thay | DL01 › PN-NGUOIDUYET, PN-THULYTHAY | Mục THIẾU thì hỏi HCNS |
| Sự việc | Lời quản lý, HCNS | Là lời một phía, không phải sự thật đã xác minh |

Skill này không ghi sổ nào. Không đọc bảng lương, hồ sơ định danh.

Công ty chưa có quy định quản lý được hứa những gì. Vì vậy mặc định quản lý không hứa gì về tiền, vị trí, thời hạn hợp đồng.

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Khi lỗi |
|---|---|---|
| Đọc DL08, DL01 | Connector Google Sheets (chỉ đọc) | Không đọc được: soạn kịch bản không nhắc chính sách, ghi "chưa kiểm chính sách …" |
| Khối bàn giao | `scripts/ban_giao.py` | Viết tay đúng khuôn |

Ví dụ: `python scripts/ban_giao.py khoi --skill SK37 --stt 1 --viec "Kịch bản góp ý giao hàng chậm" --phap-nhan MAY --ky 2026-12 --file "không lưu tệp" --muc M2 --trang-thai NHÁP --nguon "Lời quản lý; DL08 (ngày đọc)" --cho "Quản lý ghi nhận sau buổi"`.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Chỉ có cảm nhận:** hỏi hai việc cụ thể gần nhất, ngày nào, ảnh hưởng gì. Chưa có thì chưa soạn.
- **Chỉ nghe một phía:** nhắc "chưa nghe phía nhân viên", đổi câu khẳng định thành câu hỏi.
- **Hai người kể trái nhau:** ghi cả hai, không phân xử trong kịch bản; chuẩn bị câu hỏi để kiểm.
- **Lý do thật có thể là vi phạm nội quy:** nêu ranh giới, hỏi HCNS muốn góp ý hay lập hồ sơ. Không dùng buổi góp ý để lấy lời nhận lỗi.
- **Nhân viên đang mang thai, ốm, nuôi con nhỏ, khiếu nại công ty:** nêu một dòng rủi ro, đề nghị HCNS cùng dự, đọc lại kịch bản trước khi gặp.

## 4. Tiêu chí hoàn thành
- Đủ 6 phần của đầu ra, đọc trong 10 phút.
- Ý nào cũng có sự việc, ngày; không có từ phán xét con người.
- Có ngày gặp lại và việc của hai bên. Không có lời hứa ngoài thẩm quyền.

## 5. Tự kiểm
1. Đọc to câu mở đầu: người nghe có hiểu ngay chuyện gì không, có thấy bị kết tội không.
2. Tìm các từ: lười, thái độ, vô trách nhiệm, luôn luôn, lúc nào cũng, cho nghỉ, tự viết đơn, trừ lương, hứa, chắc chắn sẽ tăng. Có thì sửa.
3. Không có họ tên, mức lương, thông tin sức khoẻ.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Soạn lời để nhân viên tự xin nghỉ; gây sức ép; tung tin | DỪNG HẲN | Từ chối, nêu rủi ro bị coi là ép nghỉ việc, gợi đường đúng | – |
| Dấu hiệu quấy rối, bạo lực, trả thù | DỪNG HẲN kịch bản | Giữ an toàn, giữ kín, chuyển `hr-giai-quyet-khieu-nai` trong ngày | Người thụ lý |
| Nhân viên khủng hoảng, nói muốn tự làm hại mình | DỪNG chuyện công việc | Không để một mình, báo người thân và HCNS, gọi cấp cứu khi nguy cấp | HCNS |
| Ghi âm, theo dõi lén | DỪNG HẲN | Từ chối; ghi nhận công khai sau buổi | – |
| Tăng lương, đổi vị trí, cho nghỉ | – | Không hứa; trình người quyết | Giám đốc, Tổng Giám đốc |
| Chưa nghe phía nhân viên | NHẮC | Thêm câu hỏi mở | Quản lý |

## 7. Phản hồi và bài học
- Sau buổi, hỏi quản lý một câu: "Nhân viên phản ứng thế nào, câu nào dùng được, câu nào không?"
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
