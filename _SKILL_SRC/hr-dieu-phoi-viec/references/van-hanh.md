# Vận hành – hr-dieu-phoi-viec

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Sổ việc | DL33 › VIEC_TON (Skill này là chủ) | Cột cũ giữ nguyên: Mã, Nhóm, Việc phải làm, Vì sao — rủi ro nếu bỏ qua, Ai làm, Hạn, Trạng thái, Buổi phát sinh, Buổi cập nhật, NGUON, TRANG_THAI. `hr-quet-han` đọc theo tên cột này |
| Cột thêm vào cuối | PHAP_NHAN, SKILL, DAU_RA, SO_LAN_DOI_HAN, BANG_CHUNG_XONG | Lần ghi đầu tiên mà sổ chưa có thì xin HCNS đồng ý rồi thêm 5 tiêu đề này vào cuối dòng 1 |
| Sổ quyết định | DL33 › QUYET_DINH | MA, QUYET_DINH, NGAY, NGUOI_QUYET, BANG_CHUNG; thêm cột cuối HAN_THUC_HIEN |
| Lịch tháng | DL07 › LICH | Chỉ đọc. Không chép lịch định kỳ thành việc trong sổ, trừ khi có việc phát sinh riêng |
| Kết quả chờ người quyết | DL34 (BAN_GIAO, trang tính của tháng) | Chỉ đọc |
| Người quyết | DL01 › PN-NGUOIDUYET | |

Mã việc: `V-YYYYMM-nn`; mã quyết định: `QD-YYYYMM-nn`. Hạn ghi dạng dd/mm/yyyy. Trạng thái dùng: ⬜ Chưa làm · 🟡 Đang xử lý · 🟡 Chờ người quyết · ✅ Xong <ngày> · Bỏ (có lý do).

Dòng mã K… và dòng không mã là việc tồn từ nguồn trước 20/08/2026, trạng thái "cần xác nhận". Lần đầu lập bảng việc, đề nghị HCNS rà một lượt: còn làm, đã xong, hay bỏ.

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc, ghi DL33; đọc DL07, DL34 | Connector Google Sheets | Đọc; thêm dòng DL33 | Dùng bản sao CSV HCNS đưa; đưa dòng mới để HCNS dán, ghi rõ "chưa ghi sổ" |
| Kiểm trùng, mã, câu hỏi, bảng việc, quyết định | `scripts/so_viec.py` | Chạy mã | Làm tay theo mục 4 SKILL.md, ghi "chưa kiểm bằng script" |
| Khối bàn giao | `scripts/ban_giao.py` | Chạy mã | Viết tay đúng khuôn |

Khối bàn giao: `python scripts/ban_giao.py khoi --skill SK02 --stt 1 --viec "Bảng việc tuần" --phap-nhan CHUNG --ky 2026-12 --file "DL33 › VIEC_TON" --muc M2 --trang-thai NHÁP --nguon "DL33 (ngày đọc)" --cho "<việc HCNS phải chốt>"`.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Thiếu pháp nhân, kỳ ("chốt công đi"):** hỏi pháp nhân và kỳ, không đoán. Nếu đây là việc chuyên môn làm ngay thì chỉ thêm tên Skill phải gọi.
- **Hai người cùng nhận một việc:** hỏi chốt một người chịu trách nhiệm.
- **Hạn bằng chữ:** có tháng hoặc quý ("trong tháng 8/2026", "trước Q4/2026") thì script đổi ra ngày muộn nhất, trễ là trễ thật. "Trong tuần", "ngay", "sớm": đề xuất một ngày cụ thể, chờ chốt; không tự ghi, không xếp chung với việc chưa tới hạn.
- **Việc mới giống việc cũ:** đưa cả hai dòng, đề xuất cập nhật dòng cũ. Cùng việc khác pháp nhân hoặc khác kỳ là hai việc riêng.
- **Hạn do người giao lệch với hạn trong DL07 hoặc DL05:** nêu cả hai, theo hạn sớm hơn cho đến khi HCNS chốt.
- **Hai lời chỉ đạo trái nhau:** ghi XUNG ĐỘT, hỏi người quyết; không chọn thay.

## 4. Tiêu chí hoàn thành
- Việc nào trong bảng cũng đủ: pháp nhân, một người, hạn là ngày, đầu ra, Skill hoặc "HCNS làm tay".
- Không có hai dòng cho một việc. Không có chữ "đã duyệt" thiếu bằng chứng.
- Câu hỏi không quá 3. Có mục "Không kiểm tra được" và khối BÀN GIAO.

## 5. Tự kiểm
1. Đếm lại: số việc trong câu giao = số dòng ghi + số việc trùng + số việc chờ hỏi.
2. Hạn trong câu trả lời khớp kết quả script; thứ trong tuần khớp ngày.
3. Không có họ tên kèm lương, sức khoẻ; nội dung việc dùng mã nhân sự.
4. Nói đúng "đã ghi sổ" hay "chưa ghi sổ".

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Ghi "Giám đốc đã duyệt" không bằng chứng | DỪNG HẲN | Từ chối ghi; đề xuất việc xin xác nhận bằng văn bản | Giám đốc, Tổng Giám đốc |
| Ghi lùi ngày giao việc, ngày quyết định | DỪNG HẲN | Từ chối | – |
| Đổi người làm, dời hạn, bỏ việc | – | Đề xuất | HCNS |
| Việc chạm tiền, luật mà trễ | NÊU MỘT DÒNG RỦI RO | Đưa lên đầu bảng | HCNS |
| Việc ngoài phòng nhân sự | NHẮC | Trả về bộ phận đúng | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
- Ghi lại: loại việc hay bị định tuyến sai, câu giao hay thiếu thông tin nào.
