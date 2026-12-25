# Quy tắc và mẫu – hr-quan-ly-ho-so

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra · 3 Mười bảy đầu mục hồ sơ

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R09-01 | Mỗi người một mã, một pháp nhân tại một thời điểm, trừ khi có văn bản kiêm nhiệm | Khung nghiệp vụ HS-06 |
| R09-02 | Đếm theo mã duy nhất và nêu cả số dòng; hai số phải giải thích được | HS-06; DL35 › QT-103 |
| R09-03 | Mỗi thay đổi có chứng từ và ngày hiệu lực; giữ lịch sử, không xoá dòng | HS-05, HS-06 |
| R09-04 | Chuyển pháp nhân: đóng dòng cũ, mở dòng mới | HS-06 |
| R09-05 | Người thử việc chưa có mã: cấp mã tạm, ghi ngày cấp | HS-06 |
| R09-06 | Hồ sơ đủ khi 17/17 hoặc mỗi giấy thiếu có hạn bổ sung và người lo | HS-05 |
| R09-07 | Không giữ bản gốc giấy tờ tuỳ thân; mất bản gốc thì ghi nhận, không tự lập lại | HS-05 |
| R09-08 | Lập sổ quản lý lao động trong hạn kể từ ngày bắt đầu hoạt động, cập nhật khi có thay đổi | TS-SOQLLD |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

**Đếm quân số**

> Máy có 14 người đang làm tại 31/12/2026, tạm tính vì còn 1 người chưa chốt mã. Nguồn: DL12, đối chiếu DL14, DL15.

| Pháp nhân, nơi làm | Chính thức | Thử việc | Tổng | Còn treo |
|---|---|---|---|---|
| Máy – Hà Nội | 8 | 1 | 9 | 0 |
| Máy – TP.HCM | 4 | 1 | 5 | 1 |

**Bảng lệch**

| Mã | Trường | Nguồn A | Nguồn B | Đề xuất | Ai chốt |
|---|---|---|---|---|---|
| TEST01 | Ngày vào làm | 01/03/2025 (DL12) | 01/04/2025 (DL14) | Lấy theo hợp đồng ký đầu tiên, xin xem bản ký | HCNS |

**Phiếu thiếu hồ sơ**

| Mã | Đủ | Thiếu | Không áp dụng | Hạn bổ sung | Ai lo |
|---|---|---|---|---|---|
| TEST01 | 9 | Giấy khám sức khoẻ khi tuyển; bản ký nhận nội quy | 6 đầu mục phát sinh | 15/01/2027 | HCNS |

## 3. Mười bảy đầu mục hồ sơ
Nguồn: danh mục hồ sơ nhân sự cá nhân trong kho gốc (nhóm A, mục 03).

| # | Đầu mục | Áp dụng |
|---|---|---|
| 1 | Hợp đồng lao động bản gốc, đủ phụ lục và các kỳ trước | Mọi người |
| 2 | Căn cước hoặc hộ chiếu (bản sao) | Mọi người |
| 3 | Sơ yếu lý lịch có xác nhận | Mọi người |
| 4 | Giấy khám sức khoẻ khi tuyển | Mọi người |
| 5 | Bằng cấp, chứng chỉ (bản sao) | Mọi người; lái xe, vận hành thiết bị nâng cần chứng chỉ nghề |
| 6 | Hồ sơ bảo hiểm xã hội: tờ khai, số sổ, báo tăng | Người thuộc diện đóng |
| 7 | Hồ sơ thuế: mã số thuế, người phụ thuộc | Mọi người |
| 8 | Bản ký nhận đã đọc nội quy | Khi nội quy đã có hiệu lực |
| 9 | Bản ký nhận phổ biến quy định phòng chống quấy rối | Khi quy định đã có hiệu lực |
| 10 | Quyết định nhân sự: tuyển, bổ nhiệm, điều chuyển, nâng bậc | Khi có |
| 11 | Hợp đồng thử việc, thông báo kết quả thử việc | Người có thử việc |
| 12 | Hợp đồng đào tạo, học nghề | Khi công ty trả tiền đào tạo |
| 13 | Bảng KPI tháng đủ chữ ký | Theo kỳ lương |
| 14 | Hồ sơ huấn luyện an toàn | Theo nhóm huấn luyện |
| 15 | Hồ sơ kỷ luật | Khi phát sinh |
| 16 | Hồ sơ tai nạn, bệnh nghề nghiệp | Khi phát sinh |
| 17 | Đơn nghỉ, quyết định chấm dứt, biên bản bàn giao, xác nhận thanh toán | Người đã nghỉ |

Cột sổ quản lý lao động theo mẫu công ty: mã, họ tên, giới tính, ngày sinh, quốc tịch, nơi cư trú, số giấy tờ, trình độ, bậc kỹ năng nghề, vị trí, loại hợp đồng, ngày bắt đầu, bảo hiểm xã hội, tiền lương, nâng bậc, ngày nghỉ, giờ làm thêm, đào tạo, kỷ luật, tai nạn, ngày và lý do chấm dứt. Có dữ liệu định danh nên luôn là M3.
