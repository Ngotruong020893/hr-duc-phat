# Quy tắc và mẫu – hr-dieu-chuyen-nhan-su

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R21-01 | Đổi lương, phụ cấp, chức danh, nơi làm ngoài hợp đồng: phải có thoả thuận, ký phụ lục hoặc hợp đồng mới | BLLĐ Điều 33; VB-093, VB-030 |
| R21-02 | Quyết định và phụ lục cùng ngày hiệu lực, cùng số tiền | HS-10 |
| R21-03 | Chuyển tạm: báo trước theo tham số. Chuyển hẳn, bổ nhiệm, đổi lương là sửa hợp đồng: thời gian báo trước tra riêng, không mượn số ngày của chuyển tạm | TS-CHUYENVIEC-BAOTRUOC (chỉ chuyển tạm); BLLĐ Điều 33; HS-10, HS-12 |
| R21-04 | Chuyển tạm việc khác: cộng dồn không quá số ngày làm việc một năm; quá phải có đồng ý bằng văn bản | TS-CHUYENVIEC-NGAY |
| R21-05 | Lương khi chuyển tạm: giữ mức cũ trong số ngày đầu, sau đó không dưới tỷ lệ theo tham số và không dưới tối thiểu | TS-CHUYENVIEC-GIULUONG, TS-CHUYENVIEC-LUONG, TS-LTT |
| R21-06 | Chuyển tạm vì lý do sản xuất, kinh doanh: lý do phải có trong nội quy | BLLĐ Điều 29 |
| R21-07 | Phụ lục không sửa thời hạn hợp đồng | BLLĐ Điều 22 |
| R21-08 | Một chức vụ một quyết định còn hiệu lực | HS-11 |
| R21-09 | Mẫu theo loại: 04 chuyển tạm; 05 bổ nhiệm, miễn nhiệm, điều động; 06 điều chỉnh lương; 02 phụ lục | DL03 cụm HD |
| R21-10 | Tạm hoãn có ngày bắt đầu, ngày trở lại, chữ ký hai bên; nghỉ không lương từ số ngày theo tham số thì báo bảo hiểm | HS-13; TS-BHXH-KHONGLUONG |
| R21-11 | Người làm chung hai công ty: cách làm giấy tờ theo chính sách đã chốt | CS-6NGUOI |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

> Bổ nhiệm TEST03 làm Trưởng kho Máy từ 01/01/2027: đủ nháp quyết định và phụ lục. Còn thiếu mức phụ cấp trách nhiệm.

| Nội dung | Trước | Sau | Nguồn |
|---|---|---|---|
| Chức danh | Nhân viên kho | Trưởng kho | Lời Giám đốc ngày 22/12/2026, chờ bản ký |
| Nơi làm | Kho Hà Nội | Không đổi | DL12 |
| Lương, phụ cấp | Theo phụ lục hiện hành | `[CẦN BỔ SUNG: phụ cấp trách nhiệm]` | DL15 |
| Ngày hiệu lực | – | 01/01/2027 | Người yêu cầu |

**Việc kéo theo**

| Việc | Ai | Hạn | Skill nhận |
|---|---|---|---|
| JD Trưởng kho, ký kèm phụ lục | HCNS, quản lý | 31/12/2026 | hr-xay-jd |
| Đổi mức đóng bảo hiểm từ kỳ 01/2027 | HCNS | Kỳ đóng tháng 01 | hr-tinh-bao-hiem |
| Bộ KPI mới | HCNS, quản lý | 15/01/2027 | hr-xay-kpi |
| Quyền hệ thống, chìa khoá kho | HCNS | 01/01/2027 | hr-quan-ly-tai-san |
