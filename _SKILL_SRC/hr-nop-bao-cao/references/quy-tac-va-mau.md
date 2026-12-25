# Quy tắc và mẫu – hr-nop-bao-cao

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra · 3 Hướng dẫn nộp trên cổng

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R10-01 | Báo cáo thay đổi lao động 6 tháng và năm: trước 05/6 và trước 05/12 | NĐ 145/2020 Điều 4; DL26 › LICH_NGHIA_VU |
| R10-02 | Báo cáo công tác an toàn năm: trước 10/01 năm sau | TT 07/2016 Điều 10; DL26 › LICH_NGHIA_VU |
| R10-03 | Báo cáo tai nạn lao động: trước 05/7 và trước 10/01 năm sau; không có tai nạn vẫn nộp | NĐ 39/2016 Điều 24; TS-TNLD-* |
| R10-04 | Hạn nội bộ: xong trước hạn luật 5 ngày; bắt đầu trước 15 ngày | QT-04 |
| R10-05 | Mỗi pháp nhân một bộ; chi nhánh ở tỉnh khác báo tại tỉnh đó | QT-04 |
| R10-06 | Mẫu báo cáo lao động nộp qua Cổng dịch vụ công | NĐ 145/2020 Điều 4 và phụ lục |
| R10-07 | Chỉ ghi đã nộp khi có biên nhận | QT-04 |
| R10-08 | Cổng lỗi sát hạn: chụp màn hình có giờ, nộp bản giấy, ghi nhận | QT-04 |
| R10-09 | Quá hạn vẫn lập và nộp bù, nêu lý do thật | QT-04 |
| R10-10 | Số khớp sổ quản lý lao động tại ngày báo cáo | QT-04; TS-SOQLLD |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

> Máy cần nộp 2 báo cáo trước 10/01/2027, hạn nội bộ 05/01/2027. Báo cáo lao động cuối năm chưa thấy biên nhận: coi là chưa nộp.

| Báo cáo | Kỳ | Nơi nộp | Hạn luật | Hạn nội bộ | Thiếu gì | Trạng thái |
|---|---|---|---|---|---|---|
| Thay đổi lao động | Năm 2026 | Hà Nội | 04/12/2026 | Đã qua | Biên nhận | Kiểm lại, nộp bù nếu chưa |
| Công tác an toàn | Năm 2026 | Hà Nội | 09/01/2027 | 05/01/2027 | Số huấn luyện, chi phí | Đang lập |
| Tai nạn lao động | Năm 2026 | Hà Nội | 09/01/2027 | 05/01/2027 | Xác nhận số vụ | Đang lập |

**Dòng sổ biên nhận:** `BN-012 | MAY | Báo cáo an toàn | (số) | 2026 | Sở … | 04/01/2027 | 05/01/2027 | (mã) | Đã nhận`

## 3. Hướng dẫn nộp trên cổng
1. Người giữ tài khoản đăng nhập bằng tài khoản doanh nghiệp. HCNS không nhập mật khẩu thay.
2. Tìm đúng thủ tục theo tên báo cáo và tỉnh, thành phố nơi làm việc.
3. Tải tệp đã ký; kiểm tên doanh nghiệp, mã số thuế, kỳ báo cáo trên màn hình.
4. Dừng trước nút gửi; người ký hoặc HCNS xác nhận rồi mới gửi.
5. Lưu ngay: mã hồ sơ, ngày giờ, ảnh màn hình, tệp đã gửi.
6. Gửi lại cho HCNS để ghi sổ biên nhận.

Tên thủ tục, đường dẫn thay đổi theo thời gian: tra lại trước mỗi kỳ.
