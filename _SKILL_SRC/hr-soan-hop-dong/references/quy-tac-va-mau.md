# Quy tắc và mẫu – hr-soan-hop-dong

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra · 3 Phiếu soát mười nội dung

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R20-01 | Hợp đồng xác định thời hạn không quá số tháng theo tham số | TS-HD-XDTH-TOIDA |
| R20-02 | Hợp đồng xác định thời hạn chỉ ký thêm số lần theo tham số, sau đó phải ký không xác định thời hạn; thiếu lịch sử ký thì chưa chọn được loại | TS-HD-XDTH-SOLAN; HS-07 |
| R20-03 | Hết hạn vẫn làm việc: phải ký mới trong số ngày theo tham số; quá mà chưa ký thì hợp đồng cũ thành không xác định thời hạn | TS-HD-KYLAI; HS-08 |
| R20-04 | Loại văn bản theo cách làm việc thật: làm có trả công, chịu quản lý điều hành, giám sát là hợp đồng lao động dù đặt tên khác | BLLĐ Điều 13; HS-09 |
| R20-05 | Đủ mười nội dung chủ yếu; làm nhiều nơi thì ghi đủ các nơi | BLLĐ Điều 21; VB-093, VB-030 |
| R20-06 | Phụ lục không được sửa thời hạn hợp đồng | BLLĐ Điều 22 |
| R20-07 | Mức lương không thấp hơn lương tối thiểu vùng tại ngày hiệu lực | TS-LTT |
| R20-08 | Mốc nhắc: 45 ngày hỏi trưởng bộ phận, 30 ngày trình phương án, 15 ngày lập hợp đồng hoặc thông báo chấm dứt | HS-08; VB-093, VB-030 |
| R20-09 | Giao một bản gốc cho người lao động, có chữ ký nhận | VB-093, VB-030 |
| R20-10 | Người ký theo pháp nhân; người ký thay phải có uỷ quyền còn hạn | DL01 › PN-KY-*, PN-UQ |
| R20-11 | Một người chỉ một hợp đồng lao động còn hiệu lực với một pháp nhân | HS-08 |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

> TEST05 (Bao bì) ký tiếp phải là hợp đồng không xác định thời hạn: đã ký hai lần có thời hạn, lần cuối hết ngày 30/12/2026.

| Lần | Loại | Từ | Đến | Bản ký |
|---|---|---|---|---|
| 1 | Xác định thời hạn 12 tháng | 31/12/2024 | 30/12/2025 | Có |
| 2 | Xác định thời hạn 12 tháng | 31/12/2025 | 30/12/2026 | Có |
| 3 | Không xác định thời hạn | 31/12/2026 | – | NHÁP |

**Danh sách hạn**

| Mã | Pháp nhân | Hết hạn | Còn | Việc tới hạn | Ai |
|---|---|---|---|---|---|
| TEST05 | Bao bì | 30/12/2026 | 7 ngày | Trình ký bản 3 trước 29/12/2026 | HCNS |
| TEST06 | Máy | 30/11/2026 | Quá 23 ngày | Ký mới trước mốc TS-HD-KYLAI, nếu không thành không xác định thời hạn | HCNS |

**Dòng sổ DL14:** `TEST05-03 | BAOBI | TEST05 | Không xác định thời hạn | 3 | (chưa ký) | 31/12/2026 | – | C3-I | NHÁP`

## 3. Phiếu soát mười nội dung
Nguồn: BLLĐ Điều 21; dự thảo VB-093, VB-030.

| # | Nội dung | Kiểm |
|---|---|---|
| a | Tên, địa chỉ công ty; họ tên, chức danh người ký | Khớp DL01 |
| b | Họ tên, ngày sinh, giới tính, nơi cư trú, số giấy tờ người lao động | Lấy từ DL13; không in ra chat |
| c | Công việc và địa điểm làm việc | Khớp JD; đủ các nơi làm |
| d | Thời hạn: từ ngày, đến ngày | Loại khớp số tháng; không thiếu ngày kết thúc |
| đ | Mức lương, hình thức, kỳ trả, phụ cấp, khoản bổ sung | Ngày trả một nơi một cách ghi; không dưới tối thiểu |
| e | Chế độ nâng bậc, nâng lương | Dẫn quy chế đang có hiệu lực, chưa có thì ghi thoả thuận |
| g | Giờ làm, giờ nghỉ | Theo ngày hoặc theo tuần; giờ nghỉ trưa không mâu thuẫn |
| h | Trang bị bảo hộ | Theo chức danh |
| i | Bảo hiểm | Ghi căn cứ đóng |
| k | Đào tạo, bồi dưỡng | Hay bị bỏ sót |

Chỗ hay sai trong bản cũ: ngày trả lương ghi hai số khác nhau; thiếu ngày kết thúc; câu nghỉ trưa mâu thuẫn giờ làm; đuôi số của pháp nhân kia.
