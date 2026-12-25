# Quy tắc và mẫu – hr-chot-cong-phep

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra · 3 Cách ghi bảng công cho công cụ

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R23-01 | Mười một ký hiệu: X, P, L, Ô, TS, R, KL, KP, CT, NN, 1/2 | Mẫu bảng chấm công của công ty; SKILL-REGISTRY thẻ 23 |
| R23-02 | Lịch chốt: ngày 01–03 HCNS chốt, ngày 05 trưởng bộ phận xác nhận, ngày 07 khoá | Mẫu bảng chấm công; DL07 |
| R23-03 | Làm thêm phải có đồng ý của người lao động trước khi làm, có người duyệt | BLLĐ Điều 107; VB-091, VB-028; BM01-TG |
| R23-04 | Trần làm thêm theo ngày, tháng, năm | TS-LAMTHEM-* |
| R23-05 | Phép năm theo số tháng làm việc; tăng theo thâm niên; tháng làm từ đủ tỷ lệ ngày thì tính một tháng | TS-PHEP-* |
| R23-06 | Việc riêng có lương: kết hôn, con kết hôn, tang | TS-VIECRIENG-* |
| R23-07 | Nghỉ phép báo trước, người duyệt theo số ngày | VB-091, VB-028; CS-PHEP |
| R23-08 | Đối chiếu số phép với từng người trước 15/12; lịch phép năm lập trước 31/01 | VB-091, VB-028 |
| R23-09 | Đi muộn đưa vào tiêu chí KPI, không trừ tiền | CS-DIMUON |
| R23-10 | Công chuẩn và công thứ Bảy theo chính sách đã chốt; chưa chốt thì hỏi | CS-GIOLAM; DL41 |
| R23-11 | Số ngày nghỉ lễ, Tết theo tham số; lịch nghỉ Tết báo trước theo quy định thời giờ | TS-LE; CS-TET-2027; VB-091, VB-028 |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

> Chưa khoá được công tháng 12/2026 của Máy: còn 3 ô phải hỏi, 1 phiếu làm thêm chưa hợp lệ.

| Mã | X | CT | P | L | R | KL | Công hưởng lương | Giờ làm thêm hợp lệ | Còn được làm thêm trong năm |
|---|---|---|---|---|---|---|---|---|---|
| TEST01 | 24 | 1 | 2 | 0 | 0 | 0 | 27 | 6 | 58 |

**Phải hỏi**

| Mã | Ngày | Vấn đề | Ai trả lời | Hạn |
|---|---|---|---|---|
| TEST04 | 15/12/2026 | Ô trống | Trưởng kho | 05/01/2027 |
| TEST02 | 12/12/2026 | Phiếu làm thêm lập sau ngày làm | HCNS | 05/01/2027 |

**Phép**

| Mã | Được hưởng | Đã nghỉ | Còn lại | Ghi chú |
|---|---|---|---|---|
| TEST01 | 13 | 9 | 4 | Có 1 ngày thâm niên |

## 3. Cách ghi bảng công cho công cụ
- Tệp có cột `MA_NS` và các cột `1` đến `31`. Ngày nghỉ tuần để trống. Ngày lễ ghi `L`.
- Nửa ngày: `1/2P` (nửa công, nửa phép), `1/2KL`, `1/2R`, `1/2Ô`. Chỉ ghi `1/2` thì công cụ sẽ hỏi nửa còn lại.
- Phiếu làm thêm: `MA_NS, NGAY, GIO, LOAI (NGAYTHUONG, NGHITUAN, LE), GIO_DEM, NGAY_LAP, NLD_DONG_Y, NGUOI_DUYET`.
- Người làm chế độ theo tuần (kỹ thuật, kho, lái xe theo hợp đồng): vẫn ghi ký hiệu ngày, kèm bảng giờ để soát giờ trong ngày và trong tuần theo VB-091, VB-028.
