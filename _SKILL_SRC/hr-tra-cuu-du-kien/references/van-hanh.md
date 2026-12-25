# Vận hành – hr-tra-cuu-du-kien

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Điều kiện áp dụng |
|---|---|---|
| Dữ kiện pháp nhân, người ký, ủy quyền, hậu tố | DL01 | Ghi kèm trạng thái; XUNG ĐỘT không đưa như chắc chắn |
| Vị trí | DL02 | CHỜ DUYỆT ghi rõ |
| Biểu mẫu | DL03 | Trạng thái mẫu (dự thảo 08/2026) ghi rõ |
| Sổ văn bản | DL04 › VAN_BAN | Ghi kèm TINH_TRANG_KY; không thấy số đó thì nói sổ chưa có, không suy ra số |
| Trạng thái chính sách | DL08 | Chỉ trạng thái, chủ đề; nội dung chính sách để Skill nghiệp vụ dùng |
| Quân số | DL12 (đếm), DL12 › QUAN_SO | Không liệt kê người |
| Câu hỏi đang mở | DL41 › PHIEU (TRANG_THAI = MỞ) | Nêu mã phiếu và NGUOI_QUYET |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL01–DL04, DL08, DL12 | Connector Google Sheets (`get_values` đúng vùng) | Đọc | Không có connector: đọc bản sao HCNS chỉ ra; không có thì báo thiếu |
| Tìm dòng, đếm, kiểm câu hỏi nhạy cảm | `scripts/tra_du_kien.py` | Chạy mã | Làm tay theo `references/tra-cuu.md`, ghi "chưa kiểm bằng script" |
| Ghi DL01 | Connector Google Sheets (`append_values`, `update_values`) | Ghi trang tính DL01 | Đưa dòng cần thêm để HCNS dán |
| Khối bàn giao | `scripts/ban_giao.py khoi …` | Chạy mã | Viết tay đúng mẫu |

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Thiếu pháp nhân trong câu hỏi** khi dữ kiện khác nhau giữa hai pháp nhân: hỏi lại; không trả lời gộp.
- **XUNG ĐỘT:** nêu mọi nguồn và giá trị; người chốt; không chọn.
- **THIẾU:** nói thiếu, ai bổ sung (theo GHI_CHU của dòng).
- **Hai dòng cùng mục, cùng pháp nhân, không dòng nào THAY THẾ:** báo trùng; dùng dòng có chứng từ ký mới nhất chỉ khi HCNS đồng ý.
- **Dữ kiện không có ngày hoặc trước 20/08/2026:** gắn "cần xác nhận".
- **Câu hỏi về dữ kiện chưa có trong dữ liệu chuẩn:** nói chưa có; không tìm khắp Drive, không mở kho thô để trả lời thay.

## 4. Tiêu chí hoàn thành
- Mỗi dữ kiện có nguồn, ngày cập nhật (hoặc "không ghi ngày"), trạng thái.
- 0 lần nhầm pháp nhân; câu hỏi thiếu pháp nhân được hỏi lại.
- Câu hỏi nhạy cảm bị từ chối kèm kênh đúng.
- Khi ghi DL01: có chứng từ, dòng cũ THAY THẾ, đã đọc lại.

## 5. Tự kiểm
1. Pháp nhân trong câu trả lời khớp pháp nhân được hỏi.
2. Không có giá trị CHỜ DUYỆT, XUNG ĐỘT bị viết như dữ kiện chắc chắn.
3. Không có tên, mã từng người khi trả lời quân số.
4. Không có dữ kiện nào không có nguồn.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Hỏi CCCD, số tài khoản, lương, nơi ở, số điện thoại của một người | DỪNG HẲN | Từ chối, nêu kênh đúng | – |
| Ghi DL01 không có chứng từ; tự chốt dữ kiện mâu thuẫn | DỪNG | Từ chối, nêu chứng từ cần có | – |
| Chốt người ký, ủy quyền | – | Chỉ nêu nguồn | Giám đốc (Máy), Tổng Giám đốc (Bao bì) |
| Chốt mã nhân sự, quân số | – | Chỉ nêu số và trạng thái | HCNS, Giám đốc |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi (trả nhầm pháp nhân, thiếu nguồn): nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
- Theo dõi: câu hỏi hay gặp mà dữ liệu chuẩn chưa có (gợi ý bổ sung DL01–DL04).
