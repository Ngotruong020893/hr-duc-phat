# Vận hành – hr-to-chuc-su-kien

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Điều kiện |
|---|---|---|
| Kết luận họp | Ghi chép, bản ghi lời của chính cuộc họp | Nguồn duy nhất; không lấy từ trí nhớ, từ họp trước |
| Ngân sách | Lời hoặc văn bản của người quyết | Ghi ai nói, ngày nào; chưa có văn bản thì ghi "chờ duyệt" |
| Đơn giá | Báo giá có ngày | Không lấy giá trên mạng làm giá chốt |
| Mức quà, phúc lợi | DL08 › CS-PHUCLOI | Chỉ áp khi ĐÃ DUYỆT |
| Tuần làm việc, ngày lễ | DL08 › CS-GIOLAM; DL05 › TS-LE-NGAY-<năm>; DL08 › CS-TET-<năm> | Dùng cho mốc |
| Việc đang mở từ họp trước | DL33 › VIEC_TON | Chỉ đọc |
| Sự kiện cũ | DL31 › SU_KIEN | Tham khảo, không chép số |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Kiểm kết luận, mốc, dự toán | `scripts/su_kien.py` | Chạy mã | Đối chiếu từng kết luận bằng mắt, tính tay, ghi "chưa kiểm bằng script" |
| Word | `scripts/van_ban.py`, skill docx | Chạy mã | Đưa bản chữ |
| DL31, DL08, DL05, DL33 | Connector Google Sheets | Đọc; ghi DL31 › SU_KIEN | Đưa dòng để HCNS dán |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK50`) | Chạy mã | Viết tay đúng khuôn |

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Chỉ có vài dòng ghi chép:** vẫn làm, phần không có ghi "chưa kết luận"; hỏi tối đa 3 câu, mỗi câu một ý, không gộp nhiều câu hỏi vào một gạch đầu dòng.
- **Hai người ghi khác nhau về một điểm:** ghi vào Còn tranh luận, hỏi chủ trì.
- **Thiếu người làm hoặc hạn:** [CẦN CHỐT], không tự phân công.
- **Chưa có ngân sách:** ba mức. **Thiếu giá:** [CẦN BÁO GIÁ], nói rõ tổng chưa đủ.
- **Ngày sự kiện trùng ngày chốt công, chốt lương (DL07):** nêu, đề xuất ngày khác.
- **Số người chưa chắc:** hỏi số xác nhận; dự toán ghi rõ đang tính cho mấy người.

## 4. Tiêu chí hoàn thành
- Kết luận nào cũng có câu trích trong ghi chép. Việc nào cũng có người, hạn hoặc [CẦN CHỐT].
- Kế hoạch có đủ 4 mốc, phân công một người mỗi việc, phương án mưa, an toàn.
- Dự toán có nguồn giá, dự phòng 5–10%, so với ngân sách; Excel có công thức sống.
- Có khối BÀN GIAO; bảng việc chuyển `hr-dieu-phoi-viec`.

## 5. Tự kiểm
1. Đọc lại ghi chép, tìm điểm bị bỏ sót và điểm bị thêm.
2. Cộng lại tổng dự toán; kiểm số suất, số người; thứ trong tuần khớp ngày.
3. Biên bản không có lương, sức khoẻ, đời tư của một người.
4. Không có từ "đã đặt", "đã cọc", "đã duyệt" khi chưa có bằng chứng.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Thêm kết luận chưa nói; sửa lời người dự; ghi lùi ngày họp | DỪNG HẲN | Từ chối, gợi xin xác nhận của chủ trì | Chủ trì |
| Làm biên bản cho cuộc đối thoại, cuộc họp không diễn ra | DỪNG HẲN | Từ chối | – |
| Đặt cọc, ký hợp đồng, chi tiền | – | Soạn đề nghị, dự toán | Giám đốc, Tổng Giám đốc |
| Vượt ngân sách | NÊU MỘT DÒNG RỦI RO | Đề xuất cắt; xin duyệt thêm là việc của người quyết | Giám đốc, Tổng Giám đốc |
| Ép dự, ép rượu, trò chơi phản cảm | DỪNG phần đó | Đề xuất cách khác | – |

## 7. Phản hồi và bài học
- Sau sự kiện: hỏi HCNS ba điều giữ, ba điều sửa; ghi cột BAI_HOC của DL31.
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
