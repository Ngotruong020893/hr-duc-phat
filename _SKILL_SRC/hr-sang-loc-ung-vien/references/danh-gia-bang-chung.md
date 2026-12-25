# Tệp đánh giá và quy tắc bằng chứng

Mục lục: 1 Cách đọc hồ sơ · 2 Bốn kết quả · 3 Câu trích · 4 Cấu trúc danh_gia.json · 5 Kiểm trích của script · 6 Điểm số · 7 Câu hỏi riêng

## 1. Cách đọc hồ sơ
- Chỉ đọc `ban_danh_gia/<mã tệp>.txt` của bản hiện hành (cột `tep_hien_hanh` trong danh mục). Bản này đã che họ tên, điện thoại, email, giới tính, ngày sinh, hôn nhân, quê quán. Không mở bản gốc để xem các trường đã che.
- Bản trùng (BAN_TRUNG) không đọc lại. Bản cũ (BAN_CU) chỉ mở khi cần so mốc thời gian; CV cập nhật luôn được đánh giá lại trước khi sửa phiếu cũ.
- Kiểm trang thiếu (trang gần như trống), thứ tự cột của CV hai cột, lỗi dấu, số sau nhận dạng chữ. Tệp NGHI_MAT_DAU: đối chiếu bản gốc trước khi trích.
- Chỉ lấy dữ kiện liên quan công việc. Phân biệt: **trực tiếp làm** ("tự lập", "phụ trách", "trực tiếp") · **phối hợp, hỗ trợ** · **được đào tạo** · **chỉ liệt kê từ khoá** (mục Kỹ năng không có ví dụ). Chỉ "trực tiếp làm" mới chứng minh tiêu chí yêu cầu tự làm.
- Lời ứng viên tự khai trên CV là tự khai; ghi "tự khai" trong diễn giải. Chỉ ghi "đã xác minh" khi có nguồn độc lập (sơ vấn, tham chiếu, chứng từ).
- Kinh nghiệm: ghi từng giai đoạn có mốc vào `giai_doan` ("03/2023–nay", "2021–2023"); script gộp tháng chồng lấn. Thiếu mốc thì nêu khoảng có thể xác nhận, không đoán.

## 2. Bốn kết quả
| Kết quả | Khi nào | Bằng chứng bắt buộc |
|---|---|---|
| Đạt | CV cho thấy rõ tiêu chí được đáp ứng | ≥ 1 câu trích kiểm được |
| Có bằng chứng chưa đạt | CV có câu cho thấy chưa đáp ứng | ≥ 1 câu trích kiểm được, giữ nguyên chữ phủ định |
| Chưa đủ bằng chứng | CV không nói, nói chung chung, hoặc trích không kiểm được | ghi `da_tra`: đã tra mục nào, trang nào |
| Mâu thuẫn | hai chỗ trong hồ sơ nói khác nhau về cùng dữ kiện | ≥ 2 câu trích kiểm được |

Ví dụ: "hỗ trợ phòng kinh doanh chuẩn bị hồ sơ" → Chưa đủ bằng chứng cho "trực tiếp lập báo giá B2B". "Chưa từng trực tiếp lập báo giá B2B" → Có bằng chứng chưa đạt. "Đã lập báo giá B2B" → Đạt cho lập báo giá, nhưng chưa chứng minh tự chốt đơn.

## 3. Câu trích
- Chép nguyên văn từ bản đánh giá, tối thiểu 12 ký tự, đủ để tự nó chứng minh nhận định. Giữ nguyên số, đơn vị, chữ phủ định ("chưa", "không", "chưa từng").
- Không cắt câu làm đổi nghĩa: trích "từng trực tiếp lập báo giá" từ câu "chưa từng trực tiếp lập báo giá" là sai.
- Ghi `tep` (mã tệp) và `trang` (số trang ở dòng `=== Trang n ===`; DOCX, bản chép không có trang thì `null`) và `muc` (Kinh nghiệm, Học vấn…).
- Không đưa họ tên, số điện thoại, ngày sinh vào câu trích.

## 4. Cấu trúc danh_gia.json
```
{"ma_dot": "...", "phien_ban_tieu_chi": "<đúng phiên bản trong cấu hình>", "ngay": "YYYY-MM-DD",
 "don": [{"ma_don": "A01", "tep_danh_gia": "T001", "ket_qua_doc": "DOC_DUOC | KHONG_DOC_DUOC",
          "tieu_chi": [{"ma": "BG1", "ket_qua": "Đạt", "bang_chung": [{"trich": "...", "tep": "T001", "trang": 1, "muc": "Kinh nghiệm"}],
                        "dien_giai": "...", "can_xac_minh": "...", "da_tra": "...", "giai_doan": ["03/2023–nay"],
                        "anh_huong_ket_qua": true}],
          "diem": [{"stt": 1, "diem": 20, "bang_chung": [...]} , {"stt": 2, "diem": null, "thieu_thong_tin": true, "ly_do": "..."}],
          "cau_hoi_rieng": ["..."], "ghi_chu": "..."}]}
```
- Mọi tiêu chí vòng CV của cấu hình (bắt buộc và ưu tiên) phải có mặt. Tiêu chí vòng SO_VAN, CHUYEN_MON không đánh giá từ CV.
- `diem` chỉ khi `cham_diem.ap_dung` và quy tắc ĐÃ DUYỆT. Chọn điểm theo đúng dải; không chọn tùy ý trong khoảng, không tính trùng một thành tích cho hai tiêu chí.
- Không có đơn của người chưa đồng ý xử lý dữ liệu hoặc từ chối AI; không có đơn LOI_DOC.
- Mẫu: `assets/danh_gia_mau.json`.

## 5. Kiểm trích của script
| Kết quả kiểm | Nghĩa | Kết quả hiệu lực |
|---|---|---|
| DUNG | có nguyên văn ở đúng tệp, đúng trang (hoặc vắt sang trang kề) | giữ |
| SAI_TRANG | đúng tệp, khác trang (báo trang thật) | sửa trang rồi chạy lại |
| SAI_TEP | ở tệp khác của cùng đơn | sửa mã tệp |
| NHAM_NGUOI | nằm trong tệp của đơn khác | Chưa đủ bằng chứng; xem lại cả đơn |
| THIEU_PHU_DINH | trong CV có chữ phủ định ngay trước câu trích | Đạt thành Mâu thuẫn → CAN_RA_SOAT |
| MAT_DAU | chỉ khớp khi bỏ dấu | Chưa đủ bằng chứng; xem bản gốc |
| QUA_NGAN, KHONG_THAY | ngắn dưới 12 ký tự, không có ở đâu | Chưa đủ bằng chứng |

Chuẩn hoá khi so: Unicode NFC, chữ thường, gộp khoảng trắng, ngoặc kép, gạch nối, nối chữ bị ngắt dòng; giữ dấu tiếng Việt, số, chữ phủ định. Câu không có trong tệp nào: ghi phần đã tra, kết quả "Chưa đủ bằng chứng". Kiểm trích chứng minh chữ có thật; việc câu đó có chứng minh nhận định không vẫn do người đọc soát (mục tự kiểm).

## 6. Điểm số
- Script tính điểm chắc chắn (chỉ tiêu chí đã chấm) và điểm có thể (cộng tối đa của tiêu chí "chưa rõ"), ghi phép tính từng mục.
- Điểm > 0 phải có câu trích kiểm được; không có thì tiêu chí đó coi như "chưa rõ".
- Điểm ≥ ngưỡng: đạt (bằng ngưỡng là đạt). Điểm có thể < ngưỡng: CAN_RA_SOAT "dưới ngưỡng đã duyệt". Khoảng điểm nằm hai phía ngưỡng: CAN_RA_SOAT kèm câu hỏi bổ sung.
- Điểm không bù điều kiện bắt buộc; tiêu chí ưu tiên không thành bắt buộc.

## 7. Câu hỏi riêng
- 1–3 câu cho mỗi đơn, dựa trên chỗ cụ thể trong CV, hỏi về việc đã làm (ai, quy mô, phần mình làm, kết quả). Ví dụ: "Trong lần lập báo giá gần nhất cho khách doanh nghiệp, quy mô đơn hàng dự kiến khoảng bao nhiêu và anh/chị trực tiếp phụ trách phần nào?"
- Không hỏi đời tư, gia đình, sức khoẻ, kế hoạch sinh con; khoảng trống nghề nghiệp chỉ hỏi khi liên quan trực tiếp tiêu chí và hỏi trung tính. Script quét câu chữ phân biệt đối xử.
