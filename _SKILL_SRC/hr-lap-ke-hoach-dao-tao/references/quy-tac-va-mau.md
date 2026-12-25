# Quy tắc và mẫu – hr-lap-ke-hoach-dao-tao

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra · 3 Hỏi trước khi nói tới khoá học

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R34-01 | Mỗi nhu cầu có số liệu hoặc ví dụ việc thật | HP-05 |
| R34-02 | Lỗi do công cụ, quy trình thì không lập khoá | HP-05 |
| R34-03 | Chỉ một người thiếu thì kèm cặp, không mở lớp | HP-05 |
| R34-04 | Ít nhất một nửa kế hoạch là kèm cặp nội bộ | HP-06; SKILL-REGISTRY thẻ 34 |
| R34-05 | Khoá nào cũng có chỉ số đo; tổng không vượt ngân sách | HP-06 |
| R34-06 | Chưa có ngân sách: ba mức thấp, vừa, đủ | HP-06 |
| R34-07 | Ngân sách bị cắt: giữ khoá bắt buộc theo luật và khoá chạm doanh thu | HP-06 |
| R34-08 | Đề xuất tháng 11, kế hoạch trước 05/12, duyệt trước 15/12, rà mỗi quý | VB-080, VB-017; HP-06 |
| R34-09 | Mức cam kết theo số tiền hỗ trợ | VB-080, VB-017 |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

> Máy 2027: 6 nhu cầu, 4 nhu cầu thật sự cần học, 2 do thiếu công cụ. Cần quyết mức ngân sách.

| Ưu tiên | Năng lực thiếu | Ai | Cách học | Chỉ số trước → sau 3 tháng | Tháng | Chi phí |
|---|---|---|---|---|---|---|
| 1 (luật) | An toàn nhóm 3 | 5 kỹ thuật | Thuê đơn vị | 0/5 → 5/5 có thẻ | 01/2027 | `[Báo giá]` |
| 2 | Nhập kho trên phần mềm | 2 kho | Kèm cặp 4 tuần | Sai 8 phiếu/tháng → 2 | 02/2027 | 0 |
| – | Giao trễ | 3 giao nhận | Không học: thiếu xe | – | – | Chuyển hành chính |

| Mức | Gồm | Tổng |
|---|---|---|
| Thấp | Bắt buộc theo luật + kèm cặp | `[Báo giá]` |
| Vừa | Thêm khoá chạm doanh thu | `[Báo giá]` |
| Đủ | Toàn bộ | `[Báo giá]` |

## 3. Hỏi trước khi nói tới khoá học
1. Việc nào đang sai, sai bao nhiêu lần một tháng?
2. Người giỏi nhất làm việc đó thế nào? Khác ở đâu?
3. Có đủ công cụ, đủ thời gian, đủ hướng dẫn chưa?
4. Sau khoá, nhìn vào số nào để biết đã khác?
