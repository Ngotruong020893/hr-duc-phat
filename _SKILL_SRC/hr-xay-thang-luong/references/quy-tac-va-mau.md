# Quy tắc và mẫu – hr-xay-thang-luong

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra · 3 Tệp vào cho công cụ

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R32-01 | Bậc thấp nhất không thấp hơn lương tối thiểu vùng tại ngày áp dụng, theo địa bàn nơi làm | TS-LTT, TS-LTT-DIABAN; BLLĐ Điều 90, 91 |
| R32-02 | Doanh nghiệp tự xây thang; phải tham khảo tổ chức đại diện nếu có và công bố công khai tại nơi làm trước khi thực hiện; không phải đăng ký | BLLĐ Điều 93; LT-15 |
| R32-03 | Không giảm lương hiện hưởng của ai | LT-15; VB-070, VB-007 |
| R32-04 | Khoảng cách bậc phải có ý nghĩa; tỷ lệ ghi phải khớp số tiền | LT-15 |
| R32-05 | Hai pháp nhân hai thang | LT-15 |
| R32-06 | Nâng bậc xét theo kỳ và điều kiện của chính sách; nguồn đang lệch thì nêu | CS-NANGBAC; VB-070, VB-007 |
| R32-07 | Người mới xếp bậc I, tối đa theo quy chế | VB-070, VB-007 |
| R32-08 | Người dưới mức mới mà thang chưa kịp sửa: nâng riêng trước ngày hiệu lực | LT-15 |
| R32-09 | Mức cũ hết hiệu lực vẫn giữ dòng để tính truy lĩnh | DATA-REGISTRY mục DL09 |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

> Thang 2027 của Máy (nháp): 40 bậc, chưa đạt. 2 bậc dưới tối thiểu tại 01/01/2027, 1 bậc có tỷ lệ ghi khác số tiền. 3 người phải nâng trước ngày đó.

| Nhóm | Bậc | Mức cũ | Mức mới | Chênh | Khoảng cách với bậc dưới | Kiểm |
|---|---|---|---|---|---|---|
| C1 | I | Trong tệp | Trong tệp | +7,3% | – | Đạt |
| C1 | II | Trong tệp | Trong tệp | +5,0% | 5% | Đạt |
| C4 | III | Trong tệp | Trong tệp | – | 3,5% (ghi 9%) | Sửa: tỷ lệ khác số tiền |

**Xếp bậc**

| Mã | Nhóm, bậc cũ | Bậc mới | Lý do | Cần quyết |
|---|---|---|---|---|
| TEST01 | C1-I | C1-I | Mức cũ dưới tối thiểu mới | Không |
| TEST04 | C1 giữa II và III | C1-III | Không giảm lương | Giám đốc |

## 3. Tệp vào cho công cụ
- Thang: `NHOM, BAC, MUC` và cột tuỳ chọn `TY_LE_GHI`. Người: `MA_NS, NHOM, BAC, LUONG_HIEN_TAI`.
- `scripts/thang_luong.py kiem --thang <tệp> --dl05 <DL05> --ngay 2027-01-01 --vung "Vùng I"`.
- `scripts/thang_luong.py so-sanh --cu <tệp> --moi <tệp>`.
- `scripts/thang_luong.py xep-bac --nguoi <tệp> --thang <tệp> --dl05 <DL05> --ngay 2027-01-01 --vung "Vùng I"`.

Hai nơi làm khác vùng thì chạy hai lần với hai vùng.
