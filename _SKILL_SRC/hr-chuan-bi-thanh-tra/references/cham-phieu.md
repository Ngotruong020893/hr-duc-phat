# Cách chấm phiếu tự kiểm tra – hr-chuan-bi-thanh-tra

Mục lục: 1 Năm mức kết quả · 2 Bằng chứng thế nào là đủ · 3 Thứ tự hỏi · 4 Câu hỏi theo nhóm · 5 Xếp rủi ro và hạn · 6 Ví dụ đạt, không đạt

## 1. Năm mức kết quả (theo ô chọn của BM02-TT)
| Mức | Khi nào |
|---|---|
| ĐẠT | Đúng nội dung mục, có bằng chứng mở được, còn hiệu lực, đủ cho mọi người lao động của pháp nhân đó |
| Đạt một phần | Có bằng chứng thật nhưng thiếu người, thiếu kỳ hoặc thiếu một bước. Ghi rõ thiếu gì |
| KHÔNG ĐẠT | Chưa làm, hoặc không có bằng chứng, hoặc bằng chứng chưa có hiệu lực |
| Không áp dụng | Pháp nhân không có trường hợp đó. Phải ghi lý do (ví dụ "kỳ này không có vụ kỷ luật nào, sổ kỷ luật trống") |
| Chưa kiểm | Để trống khi chưa xem được. Không tính vào tỷ lệ |

Mục có nhiều vế (nối bằng dấu chấm phẩy, dấu phẩy, "và"): tách từng vế, vế nào cũng có bằng chứng mới ĐẠT. Vế chưa có ghi chép thì chấm "Đạt một phần" và hỏi đúng vế đó; không tự suy từ vế đã có.

## 2. Bằng chứng thế nào là đủ
- Văn bản phải ban hành: bản đã ký, có số, ngày, đóng dấu. Việc phải đăng ký, nộp: biên nhận hoặc văn bản xác nhận của cơ quan.
- Việc làm định kỳ: hồ sơ của đúng kỳ gần nhất. Danh sách người: đủ số người đang làm tại ngày kiểm (DL12 › QUAN_SO; chưa chốt thì ghi "theo số HCNS đưa").
- Ghi bằng chứng đủ để người khác tìm được: tên tệp hoặc số văn bản, ngày ký, nơi để bản cứng (tủ, kẹp số).
- Không phải bằng chứng: dự thảo, bản mềm chưa ký, mẫu trống, "chị nhớ là có", ảnh chụp một phần không thấy chữ ký.
- Phần lớn hồ sơ trong `00_KHO_GOC` tên có `DUTHAO` là bản dự thảo 08/2026: hỏi HCNS có bản đã ký không trước khi chấm.

## 3. Thứ tự hỏi
1. Nhóm có rủi ro Rất cao trong DL29 trước, sau đó theo thứ tự nhóm A → N của phiếu.
2. Mỗi lượt một nhóm, tối đa 5 mục. HCNS trả lời bằng tên tệp hoặc "chưa có".
3. HCNS đưa thư mục hồ sơ: tự đối chiếu tên tệp với cột "Bằng chứng phải có" trước, chỉ hỏi phần không thấy.
4. Không kịp cả phiếu trong một cuộc: lưu `kq.csv`, ghi dừng ở mục nào, cuộc sau chấm tiếp.

## 4. Câu hỏi theo nhóm
| Nhóm phiếu | Hỏi |
|---|---|
| A. Nền tảng chung | Sổ quản lý lao động cập nhật ngày nào? Biên nhận báo cáo kỳ gần nhất để đâu? Nội quy đã có văn bản xác nhận đăng ký chưa? |
| B. Tuyển dụng, thử việc | Còn tin nào đang đăng? Có giữ bằng gốc hay thu tiền của ai không? |
| C. Hợp đồng | Bao nhiêu người đang làm, bao nhiêu hợp đồng đã ký còn hạn? Có ai làm quá hạn mà chưa ký tiếp? |
| F. Tiền lương | Thang lương đã công bố bằng văn bản nào? Nhân viên có nhận bảng kê lương mỗi kỳ không, có ký nhận không? Có khoản trừ lương nào không? |
| G. Thời giờ | Bảng công kỳ gần nhất có chữ ký không? Làm thêm có đơn đồng ý không? |
| H. Bảo hiểm | Thông báo kết quả đóng gần nhất? Có nợ không? |
| J. Quan hệ tập thể | Chứng từ chuyển kinh phí công đoàn gần nhất? |
| L. An toàn | Quyết định bổ nhiệm, biên bản bầu, thẻ an toàn, kết quả quan trắc, hồ sơ khám, tem kiểm định: cái nào có, hạn đến ngày nào? |
| I. Kỷ luật | Kỳ này có vụ nào không? Mỗi vụ đủ các chứng từ phiếu yêu cầu không? |
| M. Chấm dứt | Người nghỉ trong kỳ: ngày trả đủ tiền, ngày trả hồ sơ? |
| N. Dữ liệu cá nhân | Quyết định chỉ định người phụ trách, hồ sơ đánh giá, thông báo niêm yết: đã ký chưa? |

## 5. Xếp rủi ro và hạn
- Mức rủi ro lấy từ DL29 theo `assets/anh-xa-46-muc.csv`; mục không có ánh xạ ghi "chưa xếp", hỏi HCNS.
- Đề xuất hạn: Rất cao trong 7 ngày làm việc; Cao trong 30 ngày; Trung bình trong 60 ngày; Thấp trước kỳ kiểm sau. Đây là đề xuất của Skill, không phải hạn luật; mục có hạn theo DL07 hoặc DL05 thì theo hạn sớm hơn.
- Một việc gỡ được nhiều mục (ví dụ ký và đăng ký nội quy) thì gộp, ghi các số mục.

## 6. Ví dụ
- Đạt: mục 2, "Biên nhận Cổng DVCQG ngày 04/12/2026, tệp BienNhan_BCLD_K2-2026_MAY.pdf, kẹp 2 tủ A".
- Không đạt: mục 3, "Nội quy v1.0 bản Word" → chưa ký, chưa đăng ký.
- Đạt một phần: mục 10, "đã ký 18 trên 20 hợp đồng; thiếu TEST07, TEST15".
- Đạt một phần vì thiếu vế: mục 21, có thông báo đóng bảo hiểm không nợ nhưng chưa có gì chứng minh báo tăng, báo giảm đúng hạn.
- Không áp dụng: mục 34, "không có vụ kỷ luật nào từ 01/07 đến 31/12/2026, sổ kỷ luật trống, HCNS xác nhận".
