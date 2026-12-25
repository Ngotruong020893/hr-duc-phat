# Trạng thái, sổ bàn giao và nơi nhận

Mục lục: 1 Sáu trạng thái · 2 Ba loại trạng thái tách nhau · 3 Sổ bàn giao · 4 Nơi nhận DL16 › SO_VAN · 5 Mất kết nối · 6 Chạy lại an toàn · 7 Việc B: kết quả gọi · 8 Việc C: nhận kết quả loc-cv

## 1. Sáu trạng thái (một trạng thái chính, thứ tự ưu tiên từ trên xuống)
| Trạng thái | Điều kiện | Hành động |
|---|---|---|
| DUNG_LIEN_HE | Rút hồ sơ, yêu cầu ngừng liên hệ, đợt đã đóng | Gỡ khỏi danh sách chờ gọi; việc đã giao thì thu hồi và báo HR phụ trách |
| CHO_DIEU_KIEN | Chưa có đồng ý xử lý dữ liệu, từ chối AI, sai đơn vị hoặc vị trí, chưa có cấu hình đã duyệt, đợt tạm dừng, nghi trùng, chưa phân công HR, đánh giá theo phiên bản cũ hoặc theo CV cũ, chưa đánh giá | Chặn bước liên quan; người xử lý bổ sung điều kiện |
| LOI_DOC | Không đọc tin cậy phần cần đánh giá (bản quét không có chữ, ảnh mờ, tệp hỏng) | Thử đọc trực quan và chép lại; không được thì đề nghị cấp lại tệp |
| CAN_RA_SOAT | Có bằng chứng chưa đạt điều kiện bắt buộc; dưới ngưỡng đã duyệt; khoảng điểm hai phía ngưỡng; mâu thuẫn ảnh hưởng kết quả; quy tắc chấm chưa rõ; tình huống ngoài bảng | Người có thẩm quyền xem căn cứ; không tự loại |
| CHO_BO_SUNG | Thiếu bằng chứng cho điều kiện bắt buộc có `khi_thieu = CHO_BO_SUNG`; chưa có số điện thoại hợp lệ; CV không có liên hệ nào | Xem lại các tệp đã nộp; còn thiếu thì soạn câu hỏi; chạy lại khi có bổ sung |
| DU_DIEU_KIEN_GOI | Đợt mở; có bằng chứng đáp ứng mọi điều kiện bắt buộc vòng CV (hoặc thiếu ở điều kiện được xác minh khi sơ vấn); đạt ngưỡng nếu chấm điểm; không còn mâu thuẫn ảnh hưởng kết quả; được phép liên hệ; số điện thoại đúng định dạng; có HR phụ trách | Tạo việc gọi nếu chưa có ở vòng này |

Vướng mắc khác được lưu kèm (cột VUONG_MAC_KHAC). Ví dụ A04: đủ bằng chứng năng lực nhưng thiếu số điện thoại → CHO_BO_SUNG; kết quả Đạt vẫn giữ ở DOI_CHIEU.

Số điện thoại hợp lệ: di động 10 số bắt đầu 03, 05, 07, 08, 09 hoặc cố định 11 số bắt đầu 02; "+84" đổi thành "0". Luôn lưu dạng chữ để giữ số 0 đầu.

## 2. Ba loại trạng thái tách nhau
- **Trạng thái lọc** của đơn (sáu trạng thái trên) – tính lại mỗi lần chạy.
- **Trạng thái bàn giao** của việc (khoá `MA_DON|SO_VAN`): CHO_BAN_GIAO → DA_BAN_GIAO; hoặc THU_HOI.
- **Trạng thái cuộc gọi và sơ vấn**: lần liên lạc (DA_TRAO_DOI, KHONG_NGHE_MAY, HEN_GOI_LAI, SAI_SO, UNG_VIEN_DUNG) và kết quả sơ vấn (QUA, CHUA_QUA, CAN_NGUOI_QUYET).

## 3. Sổ bàn giao
- Tệp JSON, một sổ cho mỗi pháp nhân (để thấy một người đủ điều kiện ở nhiều vị trí). Lưu ở `03_KET_QUA/_MAT/SO_VAN/`, mỗi lần chạy lưu thành tệp mới `SoBanGiao_<MAY|BAOBI>_<YYYY-MM-DD-HHMM>.json`; lần sau tải tệp mới nhất.
- Khoá duy nhất: `MA_DON|SO_VAN`. Một khoá chỉ có một việc; tạo lại sau thu hồi là "kích hoạt lại", không phải việc thứ hai.
- Mỗi việc giữ: HR, hạn gọi, dấu vân tay (mã băm tệp CV hiện hành + phiên bản tiêu chí), lịch sử sự kiện có lý do.
- Thu hồi: đơn từng đủ điều kiện nay không còn (rút đơn, CV cập nhật không đạt, sai đơn vị…) và chưa có kết quả sơ vấn → THU_HOI; việc đã giao thì phải gỡ ở nơi nhận và báo HR (sheet THU_HOI của sổ kiểm soát).
- CV cập nhật: lọc lại trước khi sửa phiếu cũ. Vẫn đủ điều kiện → phiếu gọi lập lại, ghi "phiếu cập nhật theo CV mới"; không còn đủ → thu hồi.

## 4. Nơi nhận DL16 › SO_VAN
Nơi nhận là trang tính SO_VAN của DL16 (chủ: Skill 15). Cột: KHOA, MA_DON, MA_UV, MA_VT, MA_DOT, HR, HAN_GOI, TRANG_THAI (CHO_GOI, DANG_GOI = đã gọi chưa trao đổi được, XONG_SO_VAN, THU_HOI), CAP_NHAT_LUC. Không có họ tên, số điện thoại, không có kết quả sơ vấn.
1. Đọc các dòng hiện có của SO_VAN, ghi ra `noi_nhan.json` dạng `{"dong": [{"KHOA": ..., "TRANG_THAI": ...}, ...]}`.
2. `python scripts/ban_giao_so_van.py doi-soat --so <sổ> --noi-nhan noi_nhan.json` → xác nhận việc nơi nhận đã có; in `con_phai_ghi`.
3. Ghi các dòng `con_phai_ghi` bằng connector Google Sheets với chế độ nhập RAW (không để Sheets hiểu chữ thành công thức). Dòng có `_cap_nhat` thì sửa ô TRANG_THAI của khoá đó theo giá trị trong dòng, không thêm dòng.
4. Đọc lại SO_VAN, ghi lại `noi_nhan.json`, chạy `doi-soat` lần nữa. Chỉ khoá có trên nơi nhận mới thành DA_BAN_GIAO.
5. Không có connector hoặc ghi lỗi: giữ CHO_BAN_GIAO, ghi "chờ bàn giao" ở câu trả lời; tệp nội bộ vẫn xuất bình thường.

## 5. Mất kết nối
Ghi xong mà không nhận được phản hồi: không ghi lại ngay. Đọc lại nơi nhận, chạy `doi-soat` (bước 1–2) trước khi thử lại; khoá đã có thì chỉ xác nhận. `doi-soat` báo `khoa_trung_o_noi_nhan` nếu một khoá có nhiều dòng: xoá dòng thừa phải do HCNS duyệt.

Lệnh `day` chỉ dùng để thử trên máy: mô phỏng nơi nhận bằng tệp JSON, `--loi-sau-khi-luu` mô phỏng mất kết nối sau khi nơi nhận đã lưu.

## 6. Chạy lại an toàn
- Chạy lại cùng lô, cùng sổ: 0 việc gọi mới; danh sách gọi rỗng kèm lý do.
- Có bổ sung (số điện thoại, tệp mới, câu trả lời): cập nhật bảng tiếp nhận, chạy lại `tiep_nhan.py lap --cu <danh mục cũ>` để giữ mã tệp, đánh giá đơn bị ảnh hưởng, chạy `loc`: chỉ đơn mới đủ điều kiện có việc mới.
- Luôn truyền `--tiep-nhan` để đọc lại rút đơn, ngừng liên hệ, số điện thoại ngay trước khi xuất.

## 7. Việc B: kết quả gọi
HR báo kết quả bằng lời hoặc bảng; AI ghi thành CSV theo `assets/ket_qua_goi_mau.csv`: ma_don, lien_lac, hen_luc, ket_qua_so_van, bang_chung_moi, ky_vong_thu_nhap, ngay_nhan_viec, nguoi_ghi, thoi_diem, ly_do_sua.
```
python scripts/ban_giao_so_van.py ket-qua --so <sổ> --ket-qua ket_qua_goi.csv --cau-hinh cau_hinh.json \
  --danh-gia danh_gia.json --danh-muc danh_muc.json --ra <thư mục đợt>
```
- Chỉ việc DA_BAN_GIAO nhận kết quả; người ghi phải là HR phụ trách việc đó.
- Chưa trao đổi được (KHONG_NGHE_MAY, HEN_GOI_LAI, SAI_SO): chỉ ghi lần liên lạc, việc vẫn mở, không ghi đánh giá.
- UNG_VIEN_DUNG: ghi `ngung_lien_he` vào bảng tiếp nhận, chạy lại `loc`.
- Sau khi ghi kết quả: chạy lại mục 4 để nơi nhận đổi sang DANG_GOI hoặc XONG_SO_VAN. Lịch sử trong sổ ghi giờ ghi sổ; giờ gọi nằm ở cột thoi_diem.
- QUA: phiếu `CHUYEN_MON/BanGiaoChuyenMon_<mã đơn>.docx` nêu điều đã xác minh và điều cần đánh giá → `hr-to-chuc-phong-van`. CHUA_QUA, CAN_NGUOI_QUYET: danh sách chờ người có thẩm quyền; AI không tự loại.
- Đổi kết quả đã ghi phải có `ly_do_sua`; lý do được lưu trong lịch sử. Lý do sửa ghi vào Feedback loop phải ẩn danh, phân loại: lỗi đọc, lỗi quy tắc hay thiếu dữ liệu.

## 8. Việc C: nhận kết quả loc-cv
```
python scripts/ban_giao_so_van.py tu-loc-cv --ket-qua ket_qua.json --danh-muc danh_muc.json --cau-hinh cau_hinh.json --ra danh_gia.json
```
Đổi "Đáp ứng / Chưa đáp ứng / Chưa xác định" thành "Đạt / Có bằng chứng chưa đạt / Chưa đủ bằng chứng"; tách câu trích từ chuỗi bằng chứng; không chấm lại. Cấu hình dựng từ DL11 của VT08 hoặc VT21. Sau đó chạy `loc` như việc A; câu trích vẫn được kiểm lại.
