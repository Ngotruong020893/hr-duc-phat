# Sổ dữ liệu DL27, đồng ý, yêu cầu, danh sách xoá – hr-bao-ve-du-lieu

Mục lục: 1 Cấu trúc DL27 · 2 Sổ hoạt động xử lý · 3 Soát mẫu đồng ý · 4 Yêu cầu của người có dữ liệu · 5 Danh sách đến hạn xoá · 6 Nghĩa vụ cấp công ty

## 1. Cấu trúc DL27 (Google Sheets trong `01_DU_LIEU_CHUAN/_MAT`, mức M3; Skill này là chủ)
Chưa có thì tạo bằng connector Google Drive (tệp mới, trang `_THONG_TIN` theo mẫu các bảng khác), ghi đường dẫn vào `00_MUC_LUC`. Đọc tên trang tính trước khi ghi.
| Trang | Cột |
|---|---|
| SO_XU_LY | MA_HD · PHAP_NHAN · DU_LIEU · CUA_AI (nhân viên / ứng viên / người phụ thuộc) · MUC_DICH · CAN_CU (hợp đồng, luật, đồng ý; mã DL06) · NOI_LUU · NGUOI_XEM · HAN_XOA (quy tắc hoặc ngày) · CONG_CU_AI (có / không) · TRANG_THAI · NGUON |
| YEU_CAU | MA_YC · PHAP_NHAN · MA_NGUOI · LOAI (xem / sửa / xoá / rút đồng ý / phản đối) · NGAY_NHAN · HAN_TRA_LOI · CACH_XAC_MINH · KET_QUA · PHAN_GIU_LAI_VA_CAN_CU · NGAY_TRA_LOI |
| XOA | MA · LOAI · HAN_XOA · NGUOI_DUYET · NGAY_DUYET · NGAY_DA_XOA · NGUOI_THUC_HIEN · BANG_CHUNG |
| RA_QUYEN | KY (Q1-2027…) · THU_MUC · TEP · NGUOI · VAI_TRO · VAN_DE · MUC · VIEC · NGAY_GO · BANG_CHUNG |
| SU_CO | MA_SC · PHAP_NHAN · GIO_PHAT_HIEN · GIO_CHAN · LOAI · SO_NGUOI · MUC · HAN_BAO · DA_BAO_CO_QUAN (giờ, bằng chứng) · DA_BAO_NGUOI · KHAC_PHUC · NGUOI_QUYET · TRANG_THAI |
Không ghi họ tên, CCCD, số tiền vào DL27; dùng mã nhân sự, mã ứng viên.

## 2. Sổ hoạt động xử lý (việc A)
- Bắt đầu từ các nguồn đã có trong Bộ Não: CV ứng viên (DL16), hồ sơ định danh (DL13), bảng lương (DL21), xếp bậc (DL09b), người phụ thuộc, BHXH, sức khỏe, kỷ luật; và công cụ dùng: Google Drive, claude.ai.
- Mỗi dòng đủ 7 cột chính: dữ liệu, của ai, mục đích, căn cứ, nơi lưu, người xem, hạn xoá. Thiếu cột nào ghi "chưa rõ" và hỏi; không đoán căn cứ pháp lý.
- Dòng có CONG_CU_AI = có: ghi việc dùng AI vào mẫu đồng ý, tin tuyển dụng (DL08 › CS-DLCN-AI).
- Dữ liệu lưu trên dịch vụ đặt ở nước ngoài (Drive, claude.ai): đối chiếu DL05 › TS-DLCN-NUOCNGOAI, TS-DLCN-DANHGIA; chưa tra thì nêu rủi ro, đề nghị `hr-kiem-phap-ly`.

## 3. Soát mẫu đồng ý (ứng viên, nhân viên)
Đạt khi có đủ: (1) dữ liệu nào; (2) để làm gì; (3) ai xem, lưu ở đâu (kể cả dịch vụ ở nước ngoài, AI hỗ trợ); (4) giữ bao lâu, xoá khi nào; (5) quyền xem, sửa, xoá, rút đồng ý và đầu mối liên hệ; (6) cách thể hiện đồng ý kiểm chứng được (ký, tích chọn có lưu). Điều kiện hợp lệ theo DL05 › TS-DLCN-DONGY (đã tra). Ứng viên không đồng ý dùng AI: ghi vào DL16, người đọc CV, không loại vì lý do này.

## 4. Yêu cầu của người có dữ liệu (việc B)
1. Xác minh đúng người (nhận từ email, số điện thoại đã có trong hồ sơ; không gửi dữ liệu cho người hỏi hộ).
2. Ghi DL27 › YEU_CAU; hạn phản hồi (TS-DLCN-YEUCAU-HAN-PHANHOI) và hạn thực hiện theo loại: xem, sửa, cung cấp (-XEM), xoá (-XOA), rút đồng ý, hạn chế, phản đối (-RUT), biện pháp bảo vệ (-BAOVE); gia hạn một lần theo mã -GIAHAN, phải báo lý do. Đọc đúng đơn vị ở cột DON_VI (ngày làm việc hay ngày).
3. Xoá: chỉ xoá phần không còn căn cứ giữ; phần phải giữ theo luật (hợp đồng, BHXH, thuế, hồ sơ kỷ luật đang trong thời hạn…) ghi căn cứ DL06; người quyết duyệt.
4. Soạn thư trả lời, HCNS gửi.

## 5. Danh sách đến hạn xoá (việc C)
- Gom vào CSV: `ma, loai, ngay_moc, han_xoa, ngay_da_xoa, dong_y_luu, giu_theo_luat` (từ DL16 › XOA_CV: MA_UV → ma, NGAY_KET_THUC_DOT → ngay_moc, DONG_Y_LUU_12_THANG → dong_y_luu, HAN_XOA, NGAY_DA_XOA; từ SO_XU_LY cho loại dữ liệu khác).
- Hạn xoá CV người không trúng tuyển theo DL08 › CS-DLCN-XOA-CV (đọc QUY_TAC, TRANG_THAI). Chưa ĐÃ DUYỆT: chỉ tính khi HCNS yêu cầu, ghi "theo dự thảo".
- Kết quả 5 nhóm: QUÁ HẠN, ĐẾN HẠN, SẮP ĐẾN (30 ngày), CHƯA CÓ HẠN, GIỮ THEO LUẬT. Trình duyệt nhóm 1–2; nhóm 4 hỏi bổ sung mốc.
- Xoá gồm cả bản tải về máy, tệp đính kèm email, bản trong thùng rác Drive (sau khi duyệt). Ghi bằng chứng (ảnh chụp, nhật ký) vào DL27 › XOA.

## 6. Nghĩa vụ cấp công ty (kiểm khi lập sổ A; chỉ nêu, người quyết kết luận)
| Nghĩa vụ | Mã tra | Câu hỏi cần trả lời |
|---|---|---|
| Hồ sơ đánh giá tác động xử lý dữ liệu, hạn nộp, miễn trừ theo quy mô | DL05 › TS-DLCN-DANHGIA-*; DL06 › DK-DLCN-21, -38, -ND356-41 | Công ty thuộc quy mô nào (doanh nghiệp nhỏ, siêu nhỏ: căn cứ ở luật khác, chưa tra)? Có trực tiếp xử lý dữ liệu nhạy cảm (ảnh CCCD, sức khỏe) không, vì việc này làm mất miễn trừ? |
| Lưu, xử lý trên dịch vụ đặt ở nước ngoài (Drive, claude.ai) | DL05 › TS-DLCN-NUOCNGOAI-*; DL06 › DK-DLCN-20, -ND356-17, -ND356-12 | Phần nào được miễn (dữ liệu người lao động của chính công ty trên đám mây), phần nào không (ứng viên)? Ngày bắt đầu lưu để tính hạn nộp hồ sơ? |
| Chỉ định người, bộ phận bảo vệ dữ liệu bằng văn bản | DL06 › DK-DLCN-33, -ND356-13; DL08 › CS-DLCN-PHUTRACH | Đã có văn bản chỉ định chưa; người được chỉ định có đủ điều kiện theo điều khoản đã tra không? |
| Dữ liệu nhạy cảm trong hồ sơ nhân sự | DL05 › TS-DLCN-NHAYCAM*; DK-DLCN-26 | Đã phân quyền, báo rõ khi xin đồng ý, có đồng ý riêng cho thông tin sức khỏe chưa? |
Chỗ nào văn bản không nói rõ (ví dụ lương có là dữ liệu nhạy cảm không) thì ghi "văn bản không nói rõ", đề nghị hỏi luật sư; không tự kết luận.
