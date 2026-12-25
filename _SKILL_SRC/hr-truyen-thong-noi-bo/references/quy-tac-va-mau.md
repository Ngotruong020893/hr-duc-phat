# Quy tắc và mẫu – hr-truyen-thong-noi-bo

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R52-01 | Tin chat dưới 150 chữ; ba dòng đầu nói cái gì, từ khi nào, phải làm gì | QH-13; SKILL-REGISTRY thẻ 52 |
| R52-02 | Không mâu thuẫn văn bản gốc; so từng con số | QH-13 |
| R52-03 | Quản lý biết trước nhân viên | QH-13 |
| R52-04 | Người đứng tên tin về lương là Giám đốc, Tổng Giám đốc | QH-13 |
| R52-05 | Ảnh, tên người phải được đồng ý | QH-13; TS-DLCN-* |
| R52-06 | Tin lộ trước: xác nhận ngắn, hẹn thời điểm nói đủ | QH-13 |
| R52-07 | Kênh nội bộ chính do HCNS chốt; không dùng công cụ công ty đã bỏ | DL41 (phiếu về kênh); DL08 › CS-CHAMCONG |
| R52-08 | Lịch nghỉ Tết báo trước theo quy định thời giờ | VB-091, VB-028; TS-LE |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

**Tin chat (96 chữ)**

> **Đổi giờ chốt công từ tháng 1/2027**
> Từ 01/01/2027, công ty chốt công ngày 02 hằng tháng, sớm hơn trước 1 ngày.
> Anh chị em cần làm: kiểm bảng công của mình trong ngày 01, thấy sai thì báo trưởng bộ phận trước 17 giờ.
> Vì sao: để lương về đúng ngày 10, không phải chờ sửa công.
> Quên báo thì phần sai được chỉnh ở kỳ sau, không mất công.
> Hỏi: phòng HCNS, trong giờ làm việc.

**Hỏi đáp**

| Hỏi | Đáp | Nguồn |
|---|---|---|
| Ngày 01 em nghỉ thì sao? | Nhờ trưởng bộ phận kiểm giúp, hoặc báo trước ngày nghỉ | Chờ HCNS xác nhận |

**Kế hoạch đăng**

| Ngày | Kênh | Nội dung | Người đăng |
|---|---|---|---|
| 24/12/2026 | Gặp trưởng bộ phận | Nói trước, lấy câu hỏi | HCNS |
| 25/12/2026 | Kênh chính | Tin trên | HCNS |
| 31/12/2026 | Kênh chính | Nhắc lại một câu | HCNS |
