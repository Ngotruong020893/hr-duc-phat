# Vận hành – hr-don-nhan-vien-moi

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Điều kiện áp dụng |
|---|---|---|
| Mục tiêu thử việc theo mốc của vị trí | DL11 › MUC_TIEU_THU_VIEC | Ghi trạng thái (CHỜ DUYỆT: theo dự thảo) |
| Mẫu 14 đầu việc | DL03 › BM06-TD | Mẫu dự thảo 08/2026 |
| Thư mời đã nhận lời | DL16 › THU_MOI | ĐÃ DUYỆT |
| Nguồn chấm công | DL08 › CS-CHAMCONG | Đọc trạng thái lúc chạy; chưa ĐÃ DUYỆT thì nói đang chờ chốt |
| Sổ hội nhập | DL16 › HOI_NHAP | Skill này là chủ sheet |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL03, DL08, DL11, DL16; ghi DL16 › HOI_NHAP | Connector Google Sheets | Đọc; thêm dòng | Không có connector mà HCNS chỉ bản sao Bộ Não (CSV) thì đọc ở đó; không có cả hai thì báo thiếu |
| Word kế hoạch | `scripts/van_ban.py`, skill `docx` | Chạy mã | Đưa bản Markdown |
| Khối bàn giao | `scripts/ban_giao.py khoi …` | Chạy mã | Viết tay đúng mẫu |

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Chưa có người kèm:** để "chờ trưởng bộ phận chỉ định trước ngày đầu", đưa vào việc chờ quyết; không tự chọn người.
- **Chưa có JD, mục tiêu:** dùng 3 kết quả chính từ thư mời; ghi cần trưởng bộ phận xác nhận.
- **Thiếu thiết bị:** nêu phương án mượn, người chịu trách nhiệm, hạn.
- **Nguồn chấm công chưa chốt:** ghi rõ đang chờ chốt (mã phiếu ở DL41 › PHIEU nếu có), đề xuất ghi công tạm bằng tay có xác nhận quản lý.
- **Ngày bắt đầu trước ngày ký hợp đồng:** XUNG ĐỘT với quy tắc ký trước, báo HCNS.

## 4. Tiêu chí hoàn thành
- Đủ 14/14 đầu việc, mỗi việc có ai làm, hạn, trạng thái.
- Mục tiêu 30-60-90 đo được, có người xác nhận.
- Có lịch gặp tuần 1, ngày 30, ngày 60; có người kèm (hoặc ghi chờ chỉ định).
- Ký hợp đồng và huấn luyện an toàn có hạn trước ngày bố trí làm việc.
- Có dòng kết luận, mục "Không kiểm tra được", khối BÀN GIAO.

## 5. Tự kiểm
1. Đếm 14 đầu việc; kiểm thứ tự ngày: ký hợp đồng ≤ ngày bắt đầu; an toàn ≤ ngày vào vị trí.
2. Đọc từng mục tiêu: có số hoặc sản phẩm kiểm được không.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Cho làm trước, ký hợp đồng sau | DỪNG phần đó | Giữ ký trước; nêu rủi ro | – |
| Bố trí vào kho, máy trước khi huấn luyện an toàn | DỪNG phần đó | Đặt huấn luyện trước | – |
| Giữ bản chính giấy tờ | DỪNG HẲN | Từ chối | – |
| Người kèm, mục tiêu, thiết bị | – | Đề xuất | Trưởng bộ phận; bộ phận cấp thiết bị |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học vào `DL35 › PHIEU_BAI_HOC`.
- Theo dõi: việc nào hay trễ ở ngày đầu; người mới nghỉ trong 30 ngày và lý do.
