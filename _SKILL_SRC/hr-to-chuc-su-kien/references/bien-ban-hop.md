# Họp và biên bản họp – hr-to-chuc-su-kien

Mục lục: 1 Chương trình họp · 2 Tách ghi chép · 3 Tệp kl.json · 4 Mẫu biên bản · 5 Đạt và không đạt

## 1. Chương trình họp (một trang)
Mục đích một câu: họp xong phải có quyết định gì. Bảng: giờ | nội dung | người trình bày | cần quyết gì. Người dự chỉ gồm người quyết, người làm, người có thông tin. Gửi trước một ngày làm việc. Mặc định 30 phút; trên 60 phút ghi lý do.

## 2. Tách ghi chép
| Loại | Dấu hiệu trong ghi chép | Đưa vào |
|---|---|---|
| Đã kết luận | "chốt", "đồng ý", "thống nhất", "giao … làm" | Kết luận |
| Việc phải làm | "giao", "làm", "gửi", "trước ngày" | Bảng việc |
| Còn tranh luận | "chưa thống nhất", "tuần sau bàn", "đề nghị", "nên" | Còn tranh luận |
| Chỉ là thông tin | Số liệu, báo cáo tình hình | Nội dung trao đổi, một dòng |

- "Đề nghị", "nên", "xem xét" chưa phải kết luận.
- Ghi chép năm dòng thì biên bản ngắn; không viết cho đủ trang.
- Hạn nói bằng chữ ("thứ Sáu", "trước Tết"): quy ra ngày theo ngày họp, ghi cả chữ gốc; "trước Tết" không tự quy ra ngày, ghi [CẦN CHỐT].
- Lời nói về lương, sức khoẻ, đời tư của một người: không đưa vào biên bản chung.

## 3. Tệp kl.json cho script
```
[{"ket_luan": "Mua một xe nâng tay", "viec": "Lấy ba báo giá", "ai": "Kế toán", "han": "28/12/2026",
  "trich": "Giám đốc đồng ý mua 1 xe trước Tết"}]
```
`trich` chép đúng từng chữ từ ghi chép. `ai`, `han` thiếu thì để trống, biên bản ghi [CẦN CHỐT].

## 4. Mẫu biên bản
```
# BIÊN BẢN HỌP <chủ đề>
<Tên công ty theo DL01> · Ngày, giờ, nơi · Chủ trì: <chức danh> · Ghi biên bản: <chức danh> · Dự: <chức danh>
## 1. Kết luận
1. …
## 2. Việc phải làm
| STT | Việc | Ai | Hạn | Đầu ra |
## 3. Còn tranh luận, chưa kết luận
- … (ai cần làm gì để quyết, bàn lại khi nào)
## 4. Nội dung trao đổi chính
- …
Chủ trì xác nhận: ……… Người ghi: ………
```
Phát trong ngày họp. Người dự có một ngày làm việc để góp ý phần ghi sai.

## 5. Đạt và không đạt
| Ghi chép | Không đạt | Đạt |
|---|---|---|
| "Sale đề nghị giao hàng sớm, chưa thống nhất" | "Kết luận: giao hàng từ 7h30" | Còn tranh luận: giờ giao hàng |
| "Kho kiểm lại xe nâng" | "Kho kiểm xe nâng trước 25/12" | Việc: kiểm xe nâng; ai: [CẦN CHỐT] trong bộ phận Kho; hạn: [CẦN CHỐT] |
