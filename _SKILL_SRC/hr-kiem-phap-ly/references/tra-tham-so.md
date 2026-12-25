# Tra tham số và căn cứ – hr-kiem-phap-ly

Mục lục: 1 Khi nào tra · 2 Nguồn và cách đọc · 3 Ghi DL05 · 4 Ghi DL06 · 5 Kiểm trước khi báo xong · 6 Trả lời "luật nào vừa đổi"

## 1. Khi nào tra
- Skill khác cần một tham số còn CẦN TRA LẠI, hoặc không có dòng ĐÃ TRA còn hiệu lực tại ngày cần dùng (`scripts/tham_so.py tra` trả mã thoát 2).
- Dòng ĐÃ TRA đã tra lâu (`tham_so.py kiem` cảnh báo) mà sắp dùng cho tiền hoặc hạn.
- Có luật, nghị định mới; trước ngày hiệu lực của văn bản đang ở VAN_BAN với tình trạng CHƯA CÓ HIỆU LỰC.
- Kiểm văn bản gặp căn cứ chưa có trong DL06 › DIEU_KHOAN.
- Đầu mỗi năm: lương tối thiểu vùng, ngày lễ, lịch nghỉ Tết, trần đóng BHXH, giảm trừ gia cảnh.

## 2. Nguồn và cách đọc
1. Chỉ dùng địa chỉ trong DL06 › NGUON_CHINH_THONG. Hai nguồn phải khác nhau (khác tệp hoặc khác cơ quan đăng). Trang tư vấn, báo không phải cơ quan nhà nước chỉ dùng để tìm số hiệu, không làm nguồn.
2. Ưu tiên: Công báo (bản gốc, văn bản hợp nhất) → văn bản hợp nhất trên cổng Chính phủ → vbpl.vn → cổng của bộ, cơ quan ban hành.
3. Trang toàn văn của vbpl.vn tải bằng JavaScript, công cụ đọc web thường chỉ lấy được khung trang. Khi đó tải tệp PDF (Công báo, văn bản hợp nhất) và trích chữ bằng công cụ chạy mã (`pypdf`).
4. Văn bản hợp nhất chỉ gồm các văn bản sửa đổi trước ngày hợp nhất. Đọc phần mở đầu của văn bản sửa đổi mới nhất để biết còn văn bản nào sửa sau đó; đọc Điều sửa đổi để biết điều nào bị sửa.
5. Ghi điều, khoản, điểm; trích ngắn đúng câu có giá trị. Ghi ngày hiệu lực và điều khoản chuyển tiếp nếu có.
6. Hai nguồn lệch nhau: không ghi ĐÃ TRA; ghi lệch vào NGUON_GHI_NHAN của dòng cũ, hỏi HCNS.
7. Ghi mọi lần tra vào DL06 › TRA_CUU, kể cả nguồn không đọc được và lý do.
8. Không tra được (không có tìm kiếm web hoặc không đọc được nguồn): không điền số từ trí nhớ, giữ CẦN TRA LẠI, nêu nguồn cần mở và việc HCNS có thể tự tra.

## 3. Ghi DL05 › THAM_SO
- Cột: MA_TS · TEN · GIA_TRI · DON_VI · PHAM_VI · HIEU_LUC_TU · HIEU_LUC_DEN · NGUON_GHI_NHAN · VAN_BAN · NGUON_1 · NGUON_2 · NGAY_TRA · TRANG_THAI.
- **Thêm dòng mới** trạng thái ĐÃ TRA; NGUON_1, NGUON_2 ghi "mô tả – địa chỉ"; NGAY_TRA dạng dd/mm/yyyy.
- Dòng cũ bị thay: đổi TRANG_THAI sang THAY THẾ, ghi thêm lý do vào cuối NGUON_GHI_NHAN. Không xoá, không sửa giá trị dòng cũ.
- Tham số đổi theo thời gian: dòng cũ điền HIEU_LUC_DEN (nếu còn trống), dòng mới có HIEU_LUC_TU; hai dòng không chồng hiệu lực.
- Một tham số có nhiều nhóm thì tách mã con (ví dụ TS-THUVIEC-CAODANG, TS-THUVIEC-LUONG); Skill khác tra theo tiền tố.
- Ghi bằng connector Google Sheets (`update_values` đúng dòng, `append_values` cho dòng mới); ngày và số viết có dấu nháy đơn ở đầu để giữ dạng chữ.
- Cập nhật trang tính `_THONG_TIN`: tăng phiên bản, ghi một dòng nhật ký (ngày, số dòng thêm, số dòng THAY THẾ).

## 4. Ghi DL06
| Trang tính | Ghi gì |
|---|---|
| VAN_BAN | Số hiệu, tên, ngày ban hành, hiệu lực từ, đến, tình trạng (CÒN HIỆU LỰC / HẾT HIỆU LỰC / CHƯA CÓ HIỆU LỰC), văn bản sửa đổi hoặc thay thế, mã nguồn 1, 2, ngày tra |
| DIEU_KHOAN | Mã DK, văn bản, điều khoản, tóm tắt một câu (số liệu để ở DL05), hiệu lực, mã nguồn 1, 2, ngày tra, trạng thái, dùng cho |
| TRA_CUU | Ngày tra, mã nguồn, mô tả, địa chỉ, đọc được hay không, ghi chú |
| NGUON_CHINH_THONG | Chỉ thêm nguồn khi HCNS đồng ý |

## 5. Kiểm trước khi báo xong
```
python scripts/tham_so.py kiem --dl05 dl05_moi.json --nguon dl06_nguon.json
python scripts/tham_so.py so-sanh --cu dl05_cu.json --moi dl05_moi.json
python scripts/tham_so.py tra --dl05 dl05_moi.json --ma <mã> --ngay <ngày cần dùng>
```
- `kiem` không lỗi; `so-sanh` không báo ghi đè; `tra` trả đúng dòng tại ngày cần dùng.
- Đọc lại vùng vừa ghi trên Google Sheets để chắc dữ liệu đã lên đúng chỗ.

## 6. Trả lời "luật nào vừa đổi"
1. Đọc DL06 › VAN_BAN: văn bản CHƯA CÓ HIỆU LỰC và văn bản có ngày tra gần nhất.
2. Tìm văn bản mới trên nguồn chính thống trong khoảng từ ngày tra gần nhất tới hôm nay (lĩnh vực lao động, tiền lương, BHXH, thuế thu nhập cá nhân, an toàn lao động).
3. Bảng trả lời: văn bản · hiệu lực · điều thay đổi ảnh hưởng nhân sự · tham số DL05 phải đổi · Skill bị ảnh hưởng · việc cần làm, hạn.
4. Mỗi thay đổi đã đọc nguồn gốc thì ghi DL05, DL06 theo mục 3, 4; chưa đọc được thì ghi CẦN TRA.
