# Quy tắc và mẫu – hr-quan-ly-an-toan

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra · 3 Sáu nhóm huấn luyện · 4 Tự kiểm tra kho

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R44-01 | Chưa có bằng chứng huấn luyện thì coi là chưa huấn luyện | VH-06 |
| R44-02 | Nhóm 3 phải có thẻ an toàn trước khi làm việc nghiêm ngặt; thẻ, giấy chứng nhận có hạn | TS-HUANLUYEN-HANTHE; NĐ 44/2016 Điều 24 |
| R44-03 | Số giờ huấn luyện lần đầu theo nhóm; định kỳ theo tỷ lệ | TS-HUANLUYEN-N1…N6, TS-HUANLUYEN-DINHKY |
| R44-04 | Lập danh sách gia hạn trước khi thẻ hết hạn | TS-HUANLUYEN-CAPLAI; DL26 › LICH_NGHIA_VU |
| R44-05 | Đơn vị huấn luyện phải đúng hạng cho từng nhóm; kiểm giấy chứng nhận, phạm vi, thời hạn | VB-063, VB-002; NĐ 44/2016 |
| R44-06 | Công ty cấp thẻ nhóm 3 sau khi người học đạt | VB-063, VB-002 |
| R44-07 | Thiết bị có yêu cầu nghiêm ngặt: kiểm định trước khi dùng, khai báo trong hạn; hết hạn thì ngừng dùng | TS-KIEMDINH-KHAIBAO; VH-09 |
| R44-08 | Khám sức khoẻ theo chu kỳ tham số; nhóm nặng nhọc, chưa thành niên, cao tuổi khám dày hơn | DL05; VB-084, VB-021 |
| R44-09 | Đồ bảo hộ theo chức danh, có chữ ký nhận, không thay bằng tiền | DL26 › BAO_HO_THEO_CHUC_DANH; VB-085, VB-022 |
| R44-10 | An toàn, vệ sinh viên do tổ bầu, không chỉ định | VB-074, VB-011 |
| R44-11 | Tự kiểm tra cấp công ty và cấp tổ theo lịch | DL26 › LICH_NGHIA_VU |
| R44-12 | Phòng cháy: mỗi nơi một hồ sơ; hướng dẫn chi tiết theo luật đang hiệu lực | VH-10; DL06 |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

> Dừng ngay: TEST10, TEST11 đang lắp máy tại nhà khách nhưng chưa có thẻ nhóm 3. Tổng 14 người, 11 người chưa có bằng chứng huấn luyện.

| Mã | Việc thật | Nhóm | Huấn luyện | Thẻ | Khám sức khoẻ | Bảo hộ | Hạn làm |
|---|---|---|---|---|---|---|---|
| TEST10 | Lắp máy tại xưởng khách | 3 | Chưa có bằng chứng | Chưa có | 03/2026 | Đủ | Trước chuyến kế tiếp |
| TEST02 | Kế toán | 4 | Chưa có bằng chứng | – | Chưa có | – | 31/01/2027 |

**Thiết bị**

| Mã | Tên, nơi | Tải trọng | Kiểm định đến | Trạng thái |
|---|---|---|---|---|
| TB-01 | Xe nâng, kho 1 | Chưa rõ | Chưa có tem | Xin ảnh tem; chưa rõ thì ngừng dùng |

**Kế hoạch**

| Đợt | Nhóm | Người | Đơn vị, hạng | Chi phí | Mốc |
|---|---|---|---|---|---|
| 1 | 3 | 5 | Thuê ngoài, đúng hạng cho nhóm 3 | `[CẦN BỔ SUNG: báo giá]` | 20/01/2027 |

## 3. Sáu nhóm huấn luyện
Xếp theo việc thật. Nguồn: NĐ 44/2016 hợp nhất, DL26 › NHOM_HUAN_LUYEN.

| Nhóm | Ai | Chứng từ |
|---|---|---|
| 1 | Người quản lý phụ trách an toàn: Giám đốc, trưởng chi nhánh, trưởng kho, trưởng kỹ thuật | Giấy chứng nhận |
| 2 | Người làm công tác an toàn | Giấy chứng nhận |
| 3 | Người làm việc có yêu cầu nghiêm ngặt: danh sách việc lấy ở DL26 › NHOM_HUAN_LUYEN theo từng công ty (có lắp đặt, bảo trì máy, xe nâng, việc trên cao, lái xe, bốc xếp nặng) | Thẻ an toàn |
| 4 | Người còn lại sau khi đã xếp nhóm 1, 2, 3 theo DL26 › NHOM_HUAN_LUYEN: văn phòng, kinh doanh; cả thử việc, học việc | Sổ theo dõi |
| 5 | Người làm y tế | Giấy chứng nhận |
| 6 | An toàn, vệ sinh viên | Giấy chứng nhận, thêm giờ ngoài nhóm gốc |

## 4. Tự kiểm tra kho
Lối thoát hiểm trống, đèn thoát hiểm sáng · Bình chữa cháy còn hạn, đủ áp, dễ lấy · Hàng xếp vững, không chắn tủ điện · Dây điện không hở, không nối tạm · Xe nâng có tem kiểm định, người lái có chứng chỉ · Kệ có ghi tải trọng · Đồ bảo hộ đủ, đang được dùng · Tủ thuốc đủ · Số gọi khẩn dán chỗ dễ thấy. Mỗi lỗi: ảnh, nơi, người sửa, hạn, ngày xong.
