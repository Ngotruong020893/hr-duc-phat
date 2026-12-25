# Quy tắc và mẫu – hr-tinh-thue-tncn

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra · 3 Tệp vào cho công cụ

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R31-01 | Thu nhập tính thuế = thu nhập chịu thuế − bảo hiểm bắt buộc − giảm trừ bản thân − giảm trừ người phụ thuộc | TS-GTGC; DL06 |
| R31-02 | Biểu thuế luỹ tiến theo bậc của kỳ | TS-BIEUTHUE-BAC1…5 |
| R31-03 | Người ký hợp đồng ngắn, thử việc, vãng lai: khấu trừ theo tỷ lệ khi khoản trả từ ngưỡng | TS-THUE-KHAUTRU-VANGLAI, TS-THUE-VANGLAI-NGUONG |
| R31-04 | Tiền ăn ca chỉ miễn trong mức tham số | TS-THUE-ANCA |
| R31-05 | Tiền làm thêm, làm đêm đúng mức luật không tính thuế, phải có bảng kê; DL06 chưa có dòng căn cứ thì ghi "chờ tra", giao `hr-kiem-phap-ly` | DL06; `hr-tinh-luong` |
| R31-06 | Chưa đăng ký người phụ thuộc thì chưa giảm trừ; báo trước ba tháng khi sắp hết điều kiện | LT-12, LT-13 |
| R31-07 | Người phụ thuộc có thu nhập bình quân quá mức thì không đủ điều kiện; DL05 chưa có mức này thì ghi "chờ tra", không nêu số | DL05 (dòng người phụ thuộc) |
| R31-08 | Hai pháp nhân khai riêng; người có thu nhập hai nơi phải kiểm điều kiện uỷ quyền | LT-12, LT-14; TS-THUE-NOIKHAC |
| R31-09 | Kỳ khai tháng hay quý theo chính sách đã chốt | CS-THUE-KY; DL07 › LICH-THUE-QUY; hạn nộp tờ khai chưa có trong DL05 thì ghi "chờ tra" |
| R31-10 | Gửi bảng quý cho Kế toán ngày 12 của tháng 1, 4, 7, 10 | LT-12; DL07 |
| R31-11 | HCNS tổng hợp số liệu, Kế toán khai | LT-14; phân công giữa hai bộ phận theo văn bản chốt |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

> Thuế tháng 12/2026 của Máy: 3 người phải nộp, tổng trong tệp. Chưa chốt được vì TEST06 có hai số người phụ thuộc (0 và 2).

| Bước (TEST01, ví dụ giả) | Số (triệu đồng) |
|---|---|
| Thu nhập chịu thuế | 30,0 |
| Trừ bảo hiểm bắt buộc | 2,1 |
| Trừ giảm trừ bản thân, 1 người phụ thuộc | Theo TS-GTGC |
| Thu nhập tính thuế | Công thức |
| Thuế theo bậc | Công thức |

**Người phụ thuộc**

| Mã | Số đã đăng ký | Còn hiệu lực | Sắp hết điều kiện | Thiếu giấy |
|---|---|---|---|---|
| TEST01 | 1 | 1 | 0 | 0 |
| TEST06 | Hai nguồn: 0 và 2 | Chờ hồ sơ | – | Chưa thấy hồ sơ đăng ký |

## 3. Tệp vào cho công cụ
Cột: `MA_NS, PHAP_NHAN, LOAI, THU_NHAP, MIEN_THUE, BAO_HIEM, SO_NPT, GIAM_KHAC`. `LOAI`: `HOPDONG` (hợp đồng từ ba tháng), `VANGLAI`, `KHONGCUTRU`. `MIEN_THUE` là tổng khoản miễn có bảng kê. Để trống `SO_NPT` khi chưa rõ; công cụ sẽ cảnh báo thay vì coi là 0.
