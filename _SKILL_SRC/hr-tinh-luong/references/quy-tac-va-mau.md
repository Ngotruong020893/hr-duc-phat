# Quy tắc và mẫu – hr-tinh-luong

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra · 3 Tệp vào cho công cụ

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R27-01 | Lương theo công = lương theo hợp đồng ÷ công chuẩn × công hưởng lương; vào, nghỉ giữa tháng tính theo công thật | LT-01; VB-070, VB-007 |
| R27-02 | Công chuẩn, giờ chuẩn theo chính sách đã chốt; DL08 chưa có dòng công chuẩn, giờ chuẩn hoặc hai cách tính khác nhau thì hỏi | CS-GIOLAM; DL41 |
| R27-03 | Làm thêm ngày thường, ngày nghỉ tuần, ngày lễ; làm đêm; làm thêm ban đêm theo hệ số tham số | TS-LAMTHEM-HESO-*, TS-LAMTHEM-DEM, TS-LAMTHEM-DEM-THEM; BLLĐ Điều 98 |
| R27-04 | KPI dưới ngưỡng thì phần KPI bằng 0; từ ngưỡng trở lên chi theo điểm; trần theo chính sách. Kỹ thuật Máy có cách chi theo bậc riêng (CS-LUONG3P-KT); hai cách cùng chờ duyệt thì nêu cả hai kết quả, không tự chọn | CS-KPI-SAN, CS-KPI-VUOT, CS-LUONG3P-KT; VB-072, VB-009 |
| R27-05 | Lương theo công việc đủ giờ không thấp hơn tối thiểu vùng tại ngày hiệu lực | TS-LTT |
| R27-06 | Không phạt tiền, không cắt lương thay kỷ luật | BLLĐ Điều 127 |
| R27-07 | Khấu trừ để bồi thường không quá tỷ lệ theo tham số, có văn bản, báo trước cho người lao động | TS-LUONG-KHAUTRU; BLLĐ Điều 102 |
| R27-08 | Trả lương đúng ngày; trùng ngày nghỉ thì trả ngày làm việc liền trước | DL07 › LICH-TRA-LUONG; VB-070, VB-007; LT-01 |
| R27-09 | Trả chậm quá số ngày theo tham số thì phải trả thêm tiền lãi | TS-LUONG-CHAM, TS-LUONG-CHAM-LAI |
| R27-10 | Bảo hiểm và thuế dùng công cụ chung, không tự viết công thức | SKILL-ARCHITECTURE mục 6 |
| R27-11 | Lịch: ngày 07 khoá công, KPI; 08 lập; 09 duyệt; 10 trả | DL07; VB-070, VB-007 |
| R27-12 | Mỗi khoản phụ cấp có căn cứ trong hợp đồng hoặc quy chế | LT-07 |
| R27-13 | Mỗi khoản khấu trừ, tạm ứng có một văn bản; giới hạn tạm ứng chờ công ty ban hành | LT-04 |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

> Chưa đủ để đối soát bảng lương tháng 12/2026 của Máy. 14 người đã tính phần theo công; cột KPI ghi CHƯA CHỐT vì thiếu phiếu của TEST04, TEST06. Có 3 điểm cần duyệt.

| Khoản | Số người | Tổng (đồng) | Nguồn |
|---|---|---|---|
| Lương theo công | 14 | Trong tệp | DL18, DL14, DL15 |
| Phụ cấp có văn bản | 9 | Trong tệp | DL14 |
| Làm thêm | 3 | Trong tệp | DL18 |
| KPI | 12/14 | CHƯA CHỐT | DL19 |

**Điểm cần duyệt**

| Mã | Khoản | Vấn đề | Ai quyết |
|---|---|---|---|
| TEST02 | Phụ cấp điện thoại | Chưa thấy trong hợp đồng, quy chế | Giám đốc |
| TEST07 | Tạm ứng | Chưa có văn bản đồng ý trừ | HCNS |
| TEST09 | Vào làm 16/12/2026 | Tính theo 12 công thật | HCNS xác nhận |

## 3. Tệp vào cho công cụ
Cột của tệp danh sách (một dòng một người, một mức lương):

`MA_NS, PHAP_NHAN, LUONG_HD, CONG_HUONG_LUONG, GIO_NT, GIO_NN, GIO_LE, GIO_DEM, GIO_THEM_DEM_NT, GIO_THEM_DEM_NN, GIO_THEM_DEM_LE, PHU_CAP, HO_TRO_KHONG_THUE, TIEN_KPI, THUONG, LUONG_DONG, QUY, NGHI_KHONG_LUONG, LOAI, SO_NPT, KHAU_TRU, VAN_BAN_KHAU_TRU`

- `TIEN_KPI` để trống khi chưa khoá: công cụ ghi CHƯA CHỐT và không cộng vào thực lĩnh.
- `HO_TRO_KHONG_THUE`: chỉ khoản được loại khỏi thu nhập chịu thuế theo quy định tại kỳ (tra tham số thuế); phần vượt mức đưa vào `PHU_CAP`.
- `QUY`: quỹ bảo hiểm người đó tham gia. `LOAI`: HOPDONG, VANGLAI, KHONGCUTRU.
- Đổi lương giữa tháng: mỗi người vẫn một dòng (công cụ báo lỗi khi một mã có hai dòng). `LUONG_HD` ghi mức bình quân theo công, nêu rõ ở trang nguồn; mức này chỉ dùng cho lương theo công.
  Người đó có giờ làm thêm hoặc làm đêm: công cụ nhân giờ với mức bình quân nên ra sai tiền. Tính tay phần này theo mức lương của đúng ngày làm thêm (mức tháng ÷ giờ chuẩn × giờ × hệ số), ghi phép tính, số công cụ ra và số chênh vào mục cần duyệt. Thực lĩnh, thuế của người đó ghi “CHƯA CHỐT” cho tới khi HCNS duyệt số tính tay; không chuyển đối soát tự động.
- Công cụ tính riêng tiền làm thêm đúng mức luật để loại khỏi thu nhập chịu thuế; cần bảng kê giờ kèm theo.
