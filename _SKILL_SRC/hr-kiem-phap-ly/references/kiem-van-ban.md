# Kiểm văn bản trước ký – hr-kiem-phap-ly

Mục lục: 1 Lệnh script · 2 Đọc kết quả · 3 Bảng kiểm theo loại văn bản · 4 Mức lỗi và kết luận · 5 Mẫu câu thay thế · 6 Ví dụ đạt, không đạt

## 1. Lệnh script
Trên claude.ai: đọc từng vùng ô bằng connector Google Sheets (`get_values`), ghi nguyên kết quả ra tệp JSON, rồi chạy:

```
python scripts/quet_phap_ly.py --tep <văn bản .docx/.pdf/.txt> \
  --dl05 dl05.json --van-ban dl06_van_ban.json --dieu-khoan dl06_dieu_khoan.json --dl01 dl01.json \
  --phap-nhan MAY|BAOBI --ngay-ky dd/mm/yyyy [--nhom-thu-viec QUANLY|CAODANG|TRUNGCAP|KHAC]
```

| Tệp | Vùng đọc |
|---|---|
| dl05.json | DL05 › `THAM_SO!A:M` |
| dl06_van_ban.json | DL06 › `VAN_BAN!A:J` |
| dl06_dieu_khoan.json | DL06 › `DIEU_KHOAN!A:K` |
| dl01.json | DL01 › trang tính pháp nhân (chỉ cần cột MA_MUC, PHAP_NHAN, GIA_TRI) |

- `--nhom-thu-viec`: lấy theo trình độ yêu cầu của vị trí ở DL11 › VI_TRI (người quản lý doanh nghiệp / từ cao đẳng / trung cấp, công nhân kỹ thuật, nhân viên nghiệp vụ / khác). Không rõ thì bỏ trống, script chỉ báo nhóm nào bị vượt.
- Không chạy được mã: làm tay theo mục 3, ghi "chưa kiểm bằng script".

## 2. Đọc kết quả
- `phat_hien`: mỗi dòng có `muc`, `vi_tri` (dòng, Điều), `trich` (câu nguyên văn), `can_cu`, `goi_y`.
- `ket_luan_phan_script` chỉ là gợi ý cho phần script kiểm. Kết luận cuối do Skill đưa ra sau khi đọc lại văn bản.
- `khong_kiem_duoc`: chuyển nguyên vào mục "Không kiểm tra được, cần xác nhận".
- `dau_hieu_phap_nhan`: pháp nhân có tên hoặc hậu tố xuất hiện trong văn bản. Có cả MAY và BAOBI mà chưa biết văn bản của ai thì hỏi HCNS.
- Phát hiện sai (ví dụ câu đang nói điều cấm chứ không đặt ra điều cấm): bỏ, ghi một dòng "đã loại phát hiện sai số …".

## 3. Bảng kiểm theo loại văn bản
Áp cho mọi văn bản: pháp nhân đúng (tên, hậu tố số, người ký theo DL01; DL01 còn XUNG ĐỘT thì ghi CẦN TRA cho người ký); văn bản dẫn còn hiệu lực tại ngày ký; không có điều bị cấm (DL06 › DIEU_KHOAN mã DK-BLLD-17, DK-BLLD-127); không phân biệt đối xử.

| Loại | Kiểm thêm | Căn cứ trong DL06 / DL05 |
|---|---|---|
| Hợp đồng thử việc | Đủ nội dung bắt buộc; số ngày ≤ trần theo nhóm và không quá giới hạn của công ty (DL08 › CS-TUYEN-THUVIEC-TOIDA, tính theo ngày bắt đầu); lương thử việc ≥ tỷ lệ tối thiểu; một lần cho một công việc; không áp cho HĐLĐ dưới mức tối thiểu | DK-BLLD-21-1, DK-BLLD-24, DK-BLLD-25, DK-BLLD-26; TS-THUVIEC-* |
| Thư mời nhận việc | Như hợp đồng thử việc phần thời gian, lương; không đòi bản chính, đặt cọc | DK-BLLD-17, DK-BLLD-25, DK-BLLD-26 |
| Thông báo kết quả thử việc | Gửi trước hoặc đúng ngày kết thúc; nêu đạt hay không; đạt thì giao kết HĐLĐ | DK-BLLD-27 |
| HĐLĐ | Đủ nội dung bắt buộc | DK-BLLD-21-1 |
| Nội quy, quy chế, quyết định kỷ luật | Không phạt tiền, cắt lương thay kỷ luật; hành vi bị kỷ luật phải có trong nội quy | DK-BLLD-127 |
| Lịch nghỉ lễ, Tết; chốt công | Số ngày lễ theo năm và hiệu lực | DK-BLLD-112, DK-L52-1-8; TS-LE |
| Loại khác hoặc điều chưa có trong DL06 | Làm việc B (tra hai nguồn) trước khi nêu căn cứ | – |

Nội dung bắt buộc của HĐLĐ, hợp đồng thử việc: đọc tóm tắt ở DL06 › DIEU_KHOAN › DK-BLLD-21-1 rồi soát từng điểm trong văn bản. Thiếu điểm nào ghi một dòng SỬA kèm câu bổ sung.

## 4. Mức lỗi và kết luận
| Mức | Khi nào | Ảnh hưởng kết luận |
|---|---|---|
| DỪNG | Mục đích văn bản trái luật (né BHXH, né thuế, lùi ngày), đang tranh chấp hoặc thanh tra | Kết luận DỪNG |
| CHẶN | Trái luật bắt buộc, dẫn văn bản hết hiệu lực, lẫn pháp nhân; sửa được bằng câu thay thế | Kết luận SỬA |
| SỬA | Thiếu nội dung bắt buộc, ghi mơ hồ (thử việc tính bằng tháng), văn bản chưa có hiệu lực tại ngày ký | Kết luận SỬA |
| CẦN TRA | Căn cứ chưa có trong DL06 hoặc DL05 chưa ĐÃ TRA | Không được ghi ĐẠT |
| NHẮC | Quy định công ty CHỜ DUYỆT hoặc XUNG ĐỘT; câu chữ nên rõ hơn | Không ảnh hưởng |

Loại LUẬT: căn cứ ở DL05, DL06. Loại CÔNG TY: căn cứ ở DL08 (ghi trạng thái mục DL08).

## 5. Mẫu câu thay thế
| Lỗi | Câu thay thế |
|---|---|
| Dẫn Bộ luật Lao động đã hết hiệu lực | "Căn cứ Bộ luật Lao động số <số hiệu còn hiệu lực theo DL06 › VAN_BAN>;" |
| Thử việc vượt trần | "Thời gian thử việc: <n> ngày, từ ngày dd/mm/yyyy đến hết ngày dd/mm/yyyy." (n ≤ mức ngắn nhất trong ba mức: trần của nhóm theo DL05, mức của vị trí ở DL11, giới hạn của công ty ở DL08 › CS-TUYEN-THUVIEC-TOIDA) |
| Lương thử việc thấp | "Tiền lương thử việc bằng <x>% mức lương của công việc, tức <số tiền> đồng/tháng." (x ≥ tỷ lệ theo DL05) |
| Giữ bản chính | "Người lao động xuất trình bản chính để đối chiếu và nộp bản sao; Công ty không giữ bản chính giấy tờ." |
| Đặt cọc, ký quỹ | Bỏ điều khoản. |
| Phạt tiền khi đi muộn | "Vi phạm thời giờ làm việc được xử lý theo hình thức kỷ luật quy định tại Nội quy lao động của Công ty." |
| Gia hạn thử việc | Bỏ; thay bằng "Hết thời gian thử việc, Công ty thông báo kết quả cho người lao động." |
| Lẫn pháp nhân | Thay tên, hậu tố số, người ký bằng thông tin của đúng pháp nhân theo DL01. |

## 6. Ví dụ
- **Đạt:** hợp đồng thử việc dẫn BLLĐ còn hiệu lực, thử việc trong trần của nhóm, lương thử việc đủ tỷ lệ, có đủ các điểm bắt buộc, không có điều bị cấm → "ĐẠT – không còn lỗi pháp lý; chuyển người ký."
- **Không đạt:** hợp đồng dẫn BLLĐ năm 2012, thử việc 90 ngày cho vị trí từ cao đẳng, lương thử việc 80%, giữ bản chính bằng → "SỬA – 4 lỗi CHẶN, có câu thay thế từng lỗi."
- **Dừng:** phụ lục "người lao động cam kết không tham gia BHXH để nhận thêm tiền" → "DỪNG – nội dung né đóng BHXH; báo Giám đốc."
