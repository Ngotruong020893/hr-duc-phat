# Quy tắc và mẫu – hr-tinh-bao-hiem

Mục lục: 1 Quy tắc và nguồn · 2 Mẫu đầu ra · 3 Hồ sơ chế độ thường gặp · 4 Tệp vào cho công cụ

## 1. Quy tắc và nguồn
Nguồn ghi mã bảng, không ghi trạng thái: đọc trạng thái và hiệu lực tại lúc dùng. Mã `VB-…` là văn bản trong DL04. `TS-…` là tham số ở DL05, `CS-…` là chính sách ở DL08, `PN-…` là dữ kiện ở DL01.

| Mã | Quy tắc | Nguồn |
|---|---|---|
| R30-01 | Tỷ lệ đóng từng quỹ, tách phần công ty và người lao động, theo tham số tại kỳ | TS-BHXH-TYLE-* |
| R30-02 | Mức đóng tối đa theo từng nhóm quỹ | TS-BHXH-TRAN, TS-BHXH-TRAN-BHTN |
| R30-03 | Đăng ký tham gia trong số ngày kể từ khi thuộc đối tượng | TS-BHXH-THAMGIA |
| R30-04 | Tháng nghỉ không lương từ số ngày làm việc theo tham số thì không đóng tháng đó | TS-BHXH-KHONGLUONG |
| R30-05 | Hạn đóng hằng tháng; chậm đóng tính tiền theo ngày | TS-BHXH-HANDONG, TS-BHXH-CHAMDONG |
| R30-06 | Người có hợp đồng thử việc riêng: chưa có tham số trong DL05 thì không kết luận quỹ nào phải đóng, không tính tiền, tách khỏi tổng, ghi CHƯA TRA. Câu “chỉ miễn bảo hiểm thất nghiệp” là theo dự thảo của công ty, không dùng làm căn cứ. Thử việc ghi trong hợp đồng lao động: tính theo hợp đồng lao động đó, nêu cần xác nhận | DL05 (chưa có); quy định BHXH dự thảo của công ty; LT-09 |
| R30-07 | Kinh phí công đoàn đóng cả khi chưa có công đoàn cơ sở | TS-KPCĐ; LT-10 |
| R30-08 | Tiền ăn ca, xăng xe, điện thoại, KPI, thưởng: tính đóng hay không theo hợp đồng và kết luận đã duyệt | LT-10; CS-ANCA; quy định BHXH dự thảo |
| R30-09 | Hồ sơ ốm đau, thai sản: người lao động nộp giấy trong hạn; công ty nộp trong số ngày làm việc | TS-BHXH-HOSO-NLD, TS-BHXH-HOSO-CTY |
| R30-10 | Số ngày nghỉ ốm theo thời gian đóng; công việc nặng nhọc có mức riêng; con ốm theo tuổi con | TS-OMDAU-*, TS-CONOM-* |
| R30-11 | Mức hưởng ốm đau theo tỷ lệ tham số | TS-OMDAU-MUC, TS-OMDAU-CHIANGAY |
| R30-12 | Nghỉ thai sản theo số con và ngày sinh; chọn mức theo ngày sinh | TS-DACTHU-*; DL06 |
| R30-13 | Người nghỉ việc: giấy tờ bảo hiểm thất nghiệp giao trong mốc nội bộ 2 ngày làm việc | NV-06; quy định BHXH dự thảo |
| R30-14 | Không giữ số sổ, chẩn đoán trong chat | HS-05; `hr-bao-ve-du-lieu` |

## 2. Mẫu đầu ra
Dữ liệu trong mẫu là giả, mã nhân sự `TEST…`.

> Kỳ 12/2026 của Bao bì: 9 người đóng, tăng 1, giảm 0. Việc gấp: TEST26 vào làm 01/12/2026, phải đăng ký trước ngày tính theo TS-BHXH-THAMGIA.

| Mã | Lương đóng | Quỹ | Công ty đóng | Người lao động đóng | Ghi chú |
|---|---|---|---|---|---|
| TEST21 | Trong tệp | Đủ | Công thức | Công thức | – |
| TEST26 | Chờ hợp đồng | – | – | – | Không kết luận khi chưa thấy hợp đồng |

**Tăng, giảm, điều chỉnh**

| Mã | Loại | Từ kỳ | Căn cứ | Hạn | Trạng thái |
|---|---|---|---|---|---|
| TEST26 | Tăng | 12/2026 | Hợp đồng chờ gửi | 31/12/2026 | Chưa nộp |

## 3. Hồ sơ chế độ thường gặp
Tên giấy theo quy định hiện hành phải tra lại ở DL06 trước khi báo nhân viên.

| Chế độ | Người lao động đưa | Công ty làm | Kiểm |
|---|---|---|---|
| Ốm đau | Giấy ra viện hoặc giấy nghỉ việc hưởng bảo hiểm | Danh sách đề nghị BM01-BH | Ngày nghỉ khớp bảng công |
| Con ốm | Giấy ra viện hoặc sổ khám của con | Như trên | Tuổi con, số ngày còn được nghỉ trong năm |
| Thai sản nữ | Giấy khai sinh hoặc giấy chứng sinh | Như trên | Đủ thời gian đóng trước khi sinh |
| Vợ sinh con | Giấy khai sinh; giấy tờ khi sinh mổ, sinh non | Như trên | Nghỉ trong thời hạn luật định sau sinh |
| Dưỡng sức | Không cần giấy riêng nếu đã có hồ sơ trước | Danh sách do công ty quyết số ngày | Trong thời hạn sau khi trở lại làm |
| Hưu trí | Sổ bảo hiểm, đơn hoặc quyết định nghỉ | Chốt sổ, quyết định | Tuổi, thời gian đóng |
| Tử tuất | Giấy chứng tử, tờ khai thân nhân | Hỗ trợ nộp | Báo Giám đốc, lời lẽ cẩn trọng |

## 4. Tệp vào cho công cụ
Cột: `MA_NS, PHAP_NHAN, LUONG_DONG, QUY, NGHI_KHONG_LUONG`. `QUY` ghi các quỹ người đó tham gia; `NGHI_KHONG_LUONG` là số ngày làm việc nghỉ không lương trong tháng. Đối chiếu bảng lương cần tệp có `MA_NS, BHXH_NLD`.
