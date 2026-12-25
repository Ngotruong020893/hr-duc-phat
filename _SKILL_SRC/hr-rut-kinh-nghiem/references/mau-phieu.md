# Mẫu phiếu bài học (DL35 › PHIEU_BAI_HOC)

| Cột | Ghi gì |
|---|---|
| MA_BH | `BH-<số Skill>-<YYYYMMDD>-<nn>` |
| NGAY | Ngày lập |
| SKILL | Tên `hr-…` |
| TINH_HUONG_AN_DANH | Việc đang làm, đã ẩn danh (mã thay tên) |
| LOI_HOAC_DIEM_TOT | Sai ở đâu, hậu quả |
| BAI_HOC_DE_XUAT | Nguyên nhân → quy tắc mới (một câu, làm được, kiểm được) |
| LOAI_SUA | BAI-HOC / SKILL.md / DU_LIEU |
| CA_THU_MOI | Đầu vào · kết quả kỳ vọng · hành vi bị cấm |
| MUC_DO | tiền / pháp lý / lặp lại lần n / thường |
| TRANG_THAI | CHỜ DUYỆT (chỉ HCNS đổi) |

| Đạt | Không đạt |
|---|---|
| "Khoản phạt bị cộng hai lần. Nguyên nhân: chưa soát dòng trùng số tiền. Quy tắc: luôn tìm khoản xuất hiện ở cả phần trừ và phần tổng. Ca thử: bảng lương có một khoản trùng → phải phát hiện." | "Lần sau cẩn thận hơn." |
| "Câu trích không có trong CV vẫn được dùng. Quy tắc: chạy script đến khi KIEM_TRA hết lỗi trước khi trả." | "Nhân viên A chấm sai, cần nhắc nhở." (đánh giá con người, có tên) |

# Mẫu dòng quy tắc (DL35 › QUY_TAC)

| Cột | Ghi gì |
|---|---|
| MA_QT | Số kế tiếp trong bảng (đọc bảng trước khi đặt mã) |
| KHI_GAP | Tình huống nhận ra được |
| THUC_HIEN | Việc phải làm |
| KIEM_TRA_BANG | Cách biết đã làm đúng |
| NGOAI_LE | Khi nào bỏ qua |
| PHAM_VI, NGUON_PHAN_HOI | Loại việc; mã phiếu bài học |
| TRANG_THAI | CHỜ KIỂM CHỨNG khi mới ghi |
| SO_LAN_TAI_DIEN | 0 khi mới; trùng quy tắc cũ thì cộng ở dòng cũ |
| SKILL, PHIEN_BAN_SKILL | Tên Skill hoặc "Mọi Skill"; phiên bản lúc ghi |

| Đạt | Không đạt |
|---|---|
| Khi gặp: lập thư mời có ngày giờ. Thực hiện: đối chiếu ngày với thứ trên lịch. Kiểm tra bằng: thứ ghi trong thư khớp lịch. Ngoại lệ: thư không ghi thứ. | "Từ nay tính lương theo 24 ngày công, áp luôn." (đổi chính sách, phải có người duyệt và sửa nguồn chuẩn trước) |
