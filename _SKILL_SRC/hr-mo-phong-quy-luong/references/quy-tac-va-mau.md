# Quy tắc và mẫu – hr-mo-phong-quy-luong

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra · 3 Tệp vào cho công cụ

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R33-01 | Tổng hiện trạng phải khớp bảng lương đã duyệt | LT-15, TC-07 |
| R33-02 | Ba phương án trên cùng giả định; phương án nào cũng đúng luật | LT-15 |
| R33-03 | Người dưới tối thiểu tại ngày áp dụng được nâng lên mức tối thiểu | TS-LTT |
| R33-04 | Chi phí gồm lương, bảo hiểm phần công ty có trần, kinh phí công đoàn | TS-BHXH-TYLE-*, TS-BHXH-TRAN*, TS-KPCĐ |
| R33-05 | Khoản không tính đóng bảo hiểm để riêng theo kết luận đã duyệt | LT-10; CS-ANCA |
| R33-06 | Cảnh báo dồn bậc khi nhiều người về một mức | LT-15 |
| R33-07 | Chi phí thưởng Tết để riêng, không cộng vào lương tháng | LT-06; CS-THUONG13 |
| R33-08 | Vượt ngân sách thì nêu phương án giảm khác, không giảm lương | LT-06 |
| R33-09 | Hai pháp nhân tách riêng | TC-07 |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

> Nâng lương tối thiểu từ 01/01/2027: phương án A tăng 2,1% chi phí năm so hiện trạng, ảnh hưởng 3 người. Số tiền ở tệp.

| Tiêu chí | Hiện trạng | A. Chỉ nâng người dưới mức | B. Giữ khoảng cách bậc | C. Tăng 5% cả công ty |
|---|---|---|---|---|
| Chi phí năm (đồng) | Trong tệp | Trong tệp | Trong tệp | Trong tệp |
| Chênh so hiện trạng | – | +2,1% | +3,8% | +5,4% |
| Số người ảnh hưởng | – | 3 | 11 | 14 |
| Ưu | – | Rẻ nhất, đủ luật | Người cũ không thấy thiệt | Giữ người tốt hơn |
| Nhược | – | Dồn bậc I và II | Tốn hơn A | Cần nguồn tiền chắc |
| Hợp khi | – | Ngân sách chặt | Có nhiều người thâm niên | Doanh thu tăng |

**Giả định:** 12 tháng; số người không đổi; bảo hiểm theo tỷ lệ tại 01/01/2027.

## 3. Tệp vào cho công cụ
- Người: `MA_NS, PHAP_NHAN, LUONG_DONG, KHOAN_KHAC, QUY` và cột tuỳ chọn `SO_THANG_LAM`.
- Phương án (JSON): `[{"ten": "A", "kieu": "SAN", "gia_tri": 0, "ap_dung": "TATCA"}, {"ten": "C", "kieu": "PHAN_TRAM", "gia_tri": 5, "ap_dung": "TATCA"}]`. Kiểu: `SAN` nâng người dưới mức `gia_tri` (ghi 0 là nâng đúng bằng lương tối thiểu vùng), `PHAN_TRAM`, `SO_TIEN`, `THUONG`. `ap_dung` là `TATCA` hoặc danh sách mã.
- Lệnh: `scripts/quy_luong.py mo-phong --nguoi <tệp> --pa <tệp.json> --dl05 <DL05> --ngay 2027-01-01 --vung "Vùng I" --so-thang 12 --ra <tệp.xlsx>`.
