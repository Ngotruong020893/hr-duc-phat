# Vận hành – hr-quet-han

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Điều kiện áp dụng |
|---|---|---|
| Lịch hạn định kỳ | DL07 › LICH | Skill này là chủ; mục CHỜ DUYỆT ghi rõ |
| Việc tồn | DL33 › VIEC_TON | Chỉ đọc; chủ là `hr-dieu-phoi-viec`. Cột PHAP_NHAN (nếu có) dùng để lọc `--phap-nhan`; dòng chưa có thì vẫn nêu, script ghi "chưa ghi" |
| Thử việc, thư mời, xoá CV | DL16 › THU_VIEC, THU_MOI, XOA_CV | Chỉ đọc |
| Hợp đồng lao động | DL14 › SO_HDLD | Chỉ đọc; đối chiếu DL25 › NGHI_VIEC trước khi báo quá hạn |
| Sổ BHXH, quan hệ tập thể, vụ việc, an toàn, biên nhận, ma trận tuân thủ, hành chính | DL22, DL24, DL25, DL26, DL27, DL28, DL29, DL31 | Trang có cột hạn thì truyền qua `--so-khac`; trạng thái sổ đọc lúc chạy, không ghi cứng ở đây |
| Tuần làm việc | DL08 › CS-GIOLAM | Đọc QUY_TAC và TRANG_THAI lúc chạy; chưa ĐÃ DUYỆT thì hỏi |
| Ngày nghỉ lễ, Tết | DL05 › TS-LE, TS-LE-NGAY-<năm>; DL08 › CS-TET-<năm> | Chỉ dòng ĐÃ TRA, ĐÃ DUYỆT |
| Hạn luật định | DL05, dòng của đúng việc (TS-TNLD-BAOCAO, TS-BHXH-HANDONG, TS-BHXH-THAMGIA…) | Chỉ dòng ĐÃ TRA còn hiệu lực; không có thì ghi "chưa tra luật" |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc các sổ | Connector Google Sheets (`get_values` đúng vùng) | Đọc | Bản sao HCNS chỉ ra; không có thì "không có sổ" |
| Quét hạn | `scripts/quet_han.py` | Chạy mã | Quét tay DL07, DL33, DL16; ghi "chưa kiểm bằng script" |
| Ngày làm việc | `scripts/ngay_lam_viec.py` | Chạy mã | Đếm tay trên lịch, ghi rõ |
| Excel khi trên 15 dòng | `quet_han.py --excel`; skill `xlsx` | Chạy mã | Bảng Markdown |
| Cập nhật DL07 | Connector Google Sheets | Ghi DL07 | Đưa dòng cần thêm để HCNS dán |
| Khối bàn giao | `scripts/ban_giao.py khoi …` | Chạy mã | Viết tay đúng mẫu |

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Sổ không có:** nhóm đó ghi "không có sổ"; không đoán hạn; nêu ai lập sổ (Skill chủ theo DATA-REGISTRY).
- **Hạn bằng chữ ("Trong tuần", "Phiên sau"):** đưa vào câu cần xác nhận, hỏi ngày cụ thể.
- **Việc không có người làm:** ghi "CHƯA CÓ NGƯỜI", đề xuất theo vai trò, HCNS quyết.
- **Trùng việc giữa DL33 và DL07:** giữ cả hai, ghi chú "có thể trùng"; `hr-dieu-phoi-viec` gộp.
- **Tuần làm việc XUNG ĐỘT:** hỏi HCNS; trong lúc chờ tính ngày lịch.
- **Ngày lễ chưa tra:** một dòng cảnh báo; không tự liệt kê ngày lễ từ trí nhớ.
- **Trạng thái "đã xong" không có bằng chứng:** vẫn coi là chưa xong khi hạn còn liên quan tiền hoặc pháp lý; hỏi bằng chứng.

## 4. Tiêu chí hoàn thành
- Quét đủ các nhóm hạn có sổ. Nhóm không có dòng nào thì ghi đúng một trong ba: "không có sổ", "sổ trống" (hai loại này là chưa quét được), "không có hạn trong cửa sổ".
- Dòng nào cũng có người làm hoặc "CHƯA CÓ NGƯỜI" kèm đề xuất.
- Số ngày còn đúng với ngày quét; hạn rơi vào ngày nghỉ đã lùi hoặc đã ghi chú.
- Tối đa 5 câu cần xác nhận; có mục "Không kiểm tra được"; khối BÀN GIAO.

## 5. Tự kiểm
1. Đếm lại số QUÁ HẠN, KHẨN trong bảng khớp dòng đầu.
2. Chọn ngẫu nhiên hai dòng, tính lại "Còn (ngày)" bằng tay.
3. Mỗi dòng có bước kế chỉ đúng Skill hoặc người.
4. Không có việc nào bị ghi xong mà không có bằng chứng.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Lùi ngày ký, ngày nộp; sửa hạn trong sổ nguồn | DỪNG HẲN | Từ chối; nêu cách xử lý đúng (ký ngày thật, giải trình) | – |
| Hạn luật định đã quá | NÊU MỘT DÒNG RỦI RO | Ghi QUÁ HẠN, đề nghị làm ngay và `hr-kiem-phap-ly` kiểm hậu quả | Giám đốc (Máy), Tổng Giám đốc (Bao bì) |
| Giao người làm, dời hạn nội bộ, xác nhận đã xong | – | Chỉ đề xuất | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi (đọc sai mốc, tính sai ngày): nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
- Theo dõi: việc quá hạn lặp lại nhiều tuần; mốc DL07 script không đọc được (sửa cách ghi trong DL07).
