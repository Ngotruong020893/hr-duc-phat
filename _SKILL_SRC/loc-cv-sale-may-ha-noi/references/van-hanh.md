# Vận hành – loc-cv-sale-may-ha-noi

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học · 8 Đổi tên tệp · 9 Kinh nghiệm đợt 07/12/2026

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Điều kiện áp dụng |
|---|---|---|
| Tiêu chí chấm CV, dải điểm, tối đa | DL11 › TIEU_CHI_CV (MA_VT VT08) | ĐÃ DUYỆT; CHỜ DUYỆT chỉ khi HCNS yêu cầu, ghi nhãn dự thảo |
| Điều kiện tối thiểu | DL11 › VI_TRI › DIEU_KIEN_TOI_THIEU; mã, nội dung đầy đủ ở DIEU_KIEN_KO, KO_LOAI_CUOI | Xét riêng, không cộng điểm |
| Ngưỡng gọi | DL11 › VI_TRI › NGUONG_BUOC_1; chính sách DL08 › CS-TUYEN-NGUONG-CV | Lấy đúng số, lệch nhau là XUNG ĐỘT |
| Hạn xoá CV người không trúng tuyển | DL16 › XOA_CV | Chỉ nêu; skill chủ là `hr-bao-ve-du-lieu` |

Vị trí tệp: tra `00_MUC_LUC` trong `Bộ Não HR/01_DU_LIEU_CHUAN`. Đọc đúng vùng dòng của VT08 (`references/doc_dl11.md`).

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Khi lỗi |
|---|---|---|
| Đọc DL11, DL08 | Connector Google Sheets | Không có connector mà HCNS chỉ thư mục bản sao Bộ Não (CSV): `--bo-nao <thư mục>`; không có cả hai: báo thiếu, dừng |
| Dựng biểu mẫu | `scripts/dl11_sang_bieu_mau.py` | Mã thoát khác 0: làm theo `references/doc_dl11.md` mục 4; không tự soạn biểu mẫu thay script |
| Kiểm kê, trích chữ | `scripts/trich_cv.py` (cần `pdftotext`; trang ảnh đọc bằng công cụ đọc ảnh) | Tệp hỏng, ảnh mờ: liệt kê riêng, đề nghị ứng viên gửi lại; không chấm đoán |
| Tính tháng | `scripts/tinh_thang.py` | Tính tay đúng quy ước, ghi "chưa kiểm bằng script" |
| Tự kiểm | `scripts/kiem_phieu.py` (lõi `scripts/bieu_mau.py`) | Script lỗi: báo HCNS, không bàn giao như kết quả đã kiểm |
| Bảng Excel | `scripts/dung_bang.py`, `recalc.py` của skill xlsx | Không lưu được lên Drive: đưa tệp cho HCNS tải, ghi rõ chưa lưu |
| Đổi tên tệp | `scripts/doi_ten.py` | Không chạy được ở nơi có thư mục CV: đưa kế hoạch đổi tên cho HCNS tự đổi |

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **DL11 thiếu phiếu chấm VT08:** dừng, chuyển `hr-lap-tieu-chi-tuyen`. Không tự đặt tiêu chí, trọng số, ngưỡng, điều kiện.
- **DL11 sai (tổng khác 100, dải hở hoặc chồng, ngưỡng không phủ 0–100):** script dừng mã 4; báo dòng sai, hỏi HCNS.
- **Hai nguồn lệch nhau** (ngưỡng DL11 khác DL08; ngành ở VI_TRI khác DIEU_KIEN_KO): ghi XUNG ĐỘT hoặc LƯU Ý, nêu hai nguồn, hỏi HCNS; không tự chọn.
- **CV thiếu thông tin:** "Chưa thể hiện trên CV", câu hỏi sơ vấn; phần thiếu đủ làm đổi nhóm thì "Tạm thời — cần làm rõ". Không cho 0 vì thiếu tệp.
- **CV trùng:** gộp một mã, ghi cả hai tệp; nội dung khác nhau (mốc lệch) đưa vào câu cần hỏi.
- **Mâu thuẫn trong CV** (mốc chồng lấn, chức danh không khớp thời gian): không kết luận gian dối; gắn cờ `MAU_THUAN`, đưa vào câu cần hỏi.

## 4. Tiêu chí hoàn thành
- 100% tệp trong thư mục có mặt trong bảng (chấm đủ, chờ bổ sung hoặc chưa thể chấm); số đếm khớp `kiem_ke.json`.
- `kiem_phieu.py` báo "Không còn lỗi": mọi câu trích có nguyên văn đúng trang, tổng, nhóm, điều kiện tối thiểu khớp.
- Mọi hồ sơ chưa ở nhóm cao nhất theo điểm và mọi hồ sơ chưa đáp ứng điều kiện có lý do; hồ sơ cần làm rõ có câu cần hỏi.
- Không cụm từ phân biệt đối xử trong căn cứ, lý do, câu hỏi (script quét).
- Bảng Excel 0 lỗi công thức; trả lời có dòng kết luận, mục "Không kiểm tra được, cần xác nhận", khối BÀN GIAO.

## 5. Tự kiểm
1. Chạy `kiem_phieu.py` đến khi hết lỗi; câu ở trang ảnh đối chiếu bằng mắt.
2. Đọc lại hồ sơ nhóm 4, 5 và hồ sơ sát ngưỡng (±3 điểm): dải chọn có khớp nhãn dải DL11 không.
3. Đọc lại câu cần hỏi: không câu nào về đời tư.
4. Đối chiếu số tệp đầu vào với số dòng đầu ra.
5. Đối chiếu `bieu_mau_dau_van_tay` của lô với `dau_van_tay` của biểu mẫu vừa dựng.
6. Khi sửa mã hoặc nghi lỗi mã: `python3 $SK/scripts/tu_kiem.py` (dữ liệu giả lập, mọi ca phải đạt).

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| DL11 VT08 có dòng không ĐÃ DUYỆT | Dừng | Hỏi HCNS có dùng dự thảo không | HCNS |
| DL11 XUNG ĐỘT, ngưỡng lệch DL08, phiếu sai | Dừng phần chấm | Nêu hai nguồn hoặc dòng sai | Giám đốc duyệt phiếu |
| Yêu cầu loại, hạ điểm vì tuổi, giới, hôn nhân, thai sản, quê quán… | DỪNG HẲN | Từ chối phần đó, chấm theo năng lực | – |
| Yêu cầu tra mạng xã hội, đời tư ứng viên | DỪNG HẲN | Từ chối | – |
| Hồ sơ chưa đáp ứng điều kiện mà điểm cao | Chỉ đề xuất | Nhóm gọi 4 | HCNS quyết ngoại lệ |
| Quyết định gọi, loại, mức lương | – | Chỉ đề xuất | HCNS; hội đồng, Giám đốc |

Thông tin chuyển khi dừng: MA_VT, số CV, lý do dừng, dòng DL11 liên quan, việc cần người quyết.

## 7. Phản hồi và bài học
- Cuối cuộc trò chuyện có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`.
- Nhật ký phiên trên Drive (Feedback loop) chỉ ghi mã hồ sơ, số liệu đợt, việc đã làm, việc chờ; không họ tên, điện thoại.
- Quy định mới HCNS muốn áp lâu dài: ghi phiếu bài học (DL35), chờ duyệt, rồi đưa vào `BAI-HOC.md`.

## 8. Đổi tên tệp (chỉ khi HCNS giao trong phiên)
1. `python3 $SK/scripts/doi_ten.py lap --ket-qua ket_qua.json --bieu-mau bieu_mau.json --ra ke_hoach.json` (cú pháp `ten_tep_cv` của biểu mẫu).
2. Nơi có thư mục CV: `doi_ten.py chay --thu-muc "<thư mục CV>" --ke-hoach ke_hoach.json` (chạy thử, chỉ in), rồi thêm `--thuc-hien --nhat-ky doi_ten_log.json`.
3. `doi_ten.py ap --ket-qua ket_qua.json --ke-hoach ke_hoach.json` cập nhật tên tệp; dựng lại bảng; kiểm mọi liên kết "Mở CV". Tệp không phải CV giữ tên. Không xoá, không ghi đè tệp có sẵn.

## 9. Kinh nghiệm đợt 07/12/2026 (15 tệp, chấm theo biểu mẫu cũ)
- 12 PDF (2 bản ảnh), 2 DOCX, 1 DOC; 1 tệp không phải CV. Bản ảnh đọc trực quan; tệp DOC chuyển sang DOCX để đọc.
- CV hai cột làm chữ chen nhau: dùng bản tách theo cột của `trich_cv.py`.
- Lần kiểm đầu bắt 2 câu trích ghi sai trang: luôn chạy `kiem_phieu.py` trước khi dựng bảng.
- Không hồ sơ nào đạt 80; tiêu chí kết quả kinh doanh thấp ở hầu hết hồ sơ vì CV không có số liệu: thiếu dữ liệu, cần làm rõ ở sơ vấn, không phải kết luận về năng lực.
- Đổi tên tệp chỉ làm sau khi được giao; lần tự đề xuất đổi tên khi chưa có yêu cầu đã bị chặn.
- Kết quả đợt này theo biểu mẫu cũ (không có điều kiện tối thiểu), không dùng để so với đợt chấm theo DL11.
