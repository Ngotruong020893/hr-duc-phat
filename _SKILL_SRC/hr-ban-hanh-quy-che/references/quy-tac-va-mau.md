# Quy tắc và mẫu – hr-ban-hanh-quy-che

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra · 3 Mã dự thảo hiện có trong DL04

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R38-01 | Bước chuẩn: kiểm tiền đề → kiểm pháp lý dự thảo → gửi dự thảo → đối thoại, lấy ý kiến → chỉnh → soát trước ký, rồi kiểm pháp lý bản cuối → ký → đăng ký (nội quy) → công bố, lấy chữ ký đã đọc | QH-01, QH-02; SKILL-ARCHITECTURE R02 |
| R38-02 | Gửi dự thảo trước đối thoại ít nhất số ngày làm việc theo tham số đối thoại | TS-DOITHOAI-* |
| R38-03 | Từ đủ số người theo tham số phải có nội quy bằng văn bản | TS-NOIQUY-SONGUOI |
| R38-04 | Nộp hồ sơ đăng ký nội quy trong hạn kể từ ngày ban hành | TS-NOIQUY-NOP |
| R38-05 | Nội quy có hiệu lực sau số ngày kể từ khi cơ quan nhận đủ hồ sơ | TS-NOIQUY-HIEULUC |
| R38-06 | Cơ quan yêu cầu sửa thì sửa và làm lại từ bước lấy ý kiến | QH-01 |
| R38-07 | Hồ sơ đăng ký nội quy gồm 4 thành phần: văn bản đề nghị, nội quy, văn bản góp ý của tổ chức đại diện nếu có, các văn bản liên quan kỷ luật | BLLĐ Điều 120 |
| R38-08 | Quy chế thưởng, thang lương phải tham khảo tổ chức đại diện nếu có và công bố công khai tại nơi làm việc | BLLĐ Điều 93, 104 |
| R38-09 | Hai pháp nhân ban hành riêng | QH-01 |
| R38-10 | Thứ tự HCNS đã nêu: nội quy → quy chế trả lương → quy chế đánh giá → quy chế thưởng | QH-02 |
| R38-11 | Đổi một con số thì soát mọi văn bản liên quan; mỗi mục sổ tay có số văn bản căn cứ | QH-02, QH-15 |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

> Quy chế trả lương của Máy đang ở bước 1. Chưa có nhóm đại diện nên phải bầu trước; ngày sớm nhất có hiệu lực là 15/02/2027.

| Bước | Ai làm | Văn bản dùng | Hạn | Chứng cứ | Trạng thái |
|---|---|---|---|---|---|
| 1. Bầu nhóm đại diện | HCNS | Biên bản bầu BM01-DT | 08/01/2027 | Biên bản có chữ ký | Chưa làm |
| 2. Kiểm pháp lý | HCNS | Phiếu kiểm | 12/01/2027 | Phiếu có ngày tra | Chưa làm |
| 3. Gửi dự thảo | HCNS | Bản v1.1 | 15/01/2027 | Sổ ký nhận | Chưa làm |
| 4. Đối thoại | Giám đốc, nhóm đại diện | Biên bản BM01-DC | 25/01/2027 | Biên bản hai bên ký | Chưa làm |
| 5. Soát trước ký, rồi kiểm pháp lý bản cuối | HCNS | Bản đã chỉnh theo góp ý | 28/01/2027 | Hai phiếu kiểm đạt | Chưa làm |

**Ảnh hưởng**

| Văn bản | Chỗ phải đổi | Lý do |
|---|---|---|
| Quy chế thưởng (dự thảo) | Điều về mức KPI tối thiểu | Hai bản ghi hai ngưỡng |
| Phiếu lương | Thêm dòng phụ cấp | Tên khoản mới |

## 3. Mã dự thảo hiện có trong DL04
Tra tình trạng ký từng mã trước khi dùng.

| Văn bản | Máy | Bao bì |
|---|---|---|
| Nội quy lao động; phụ lục phòng chống quấy rối | VB-065; VB-067 | VB-004; VB-005 |
| Quy chế dân chủ | VB-069 | VB-006 |
| Quy chế trả lương; thưởng; đánh giá | VB-070; VB-071; VB-072 | VB-007; VB-008; VB-009 |
| Phụ cấp, trợ cấp, phúc lợi | VB-073 | VB-010 |
| Quy trình chấm dứt; tuyển dụng; kỷ luật; khiếu nại; đào tạo; cải thiện hiệu suất | VB-076 đến VB-081 | VB-013 đến VB-018 |
| Quy định thời giờ; hợp đồng; trợ cấp | VB-091; VB-093; VB-086 | VB-028; VB-030; VB-023 |

Hai văn bản dự thảo cùng số `05/2026/QC-…` ở mỗi pháp nhân (phúc lợi và mạng lưới an toàn): phải đổi số một bản trước khi ký, giao `hr-quan-ly-van-thu`.
