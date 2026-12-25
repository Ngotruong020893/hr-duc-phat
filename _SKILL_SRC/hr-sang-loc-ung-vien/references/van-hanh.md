# Vận hành – hr-sang-loc-ung-vien

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Pháp lý và dữ liệu cá nhân · 8 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Điều kiện áp dụng |
|---|---|---|
| Tiêu chí vòng CV, điều kiện tối thiểu | DL11 › DIEU_KIEN_KO, TIEU_CHI_CV (lọc MA_VT) | ĐÃ DUYỆT; đúng vị trí, đúng đơn vị |
| Ngưỡng gọi | DL11 › VI_TRI › NGUONG_BUOC_1; DL08 › CS-TUYEN-NGUONG-CV | Lấy đúng số, không tự đặt |
| Câu hỏi sơ vấn chung | DL11 › SO_VAN | Nguyên văn |
| Quy trình 3 bước, cách xử lý "Chưa xác định" | DL11 › QUY_TAC_CHUNG; DL08 › CS-TUYEN-QUYTRINH | ĐÃ DUYỆT |
| Mã yêu cầu tuyển, số lượng, hạn | DL16 › Yêu cầu tuyển (Skill 13 ghi) | Có thì dùng làm mã đợt |
| Sổ ứng viên, hạn xoá | DL16 › UNG_VIEN, XOA_CV | Skill này là chủ UNG_VIEN |
| Nơi nhận việc gọi | DL16 › SO_VAN | Skill này là chủ |
| Đồng ý, mục đích, xoá khi không tuyển | DL05 › TS-DLCN-TUYENDUNG-*; DL08 › CS-DLCN-* | Đọc trạng thái mỗi lần chạy |

Vị trí tệp: tra `00_MUC_LUC`. Đọc đúng vùng dòng của MA_VT, không đọc cả bảng tính.

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Khi lỗi |
|---|---|---|
| Đọc DL11, DL08, ghi DL16 | Connector Google Sheets (ghi RAW) | Có thư mục bản sao Bộ Não (CSV) thì đọc ở đó; không có thì báo thiếu, dừng |
| Cấu hình đợt | `scripts/cau_hinh_dot.py` | Không tự dựng tay khi script báo lỗi |
| Tiếp nhận, bản đánh giá | `scripts/tiep_nhan.py` (pypdf, python-docx) | Ảnh: đọc trực quan, chép lại (`--ban-chep`); không đọc tin cậy → LOI_DOC |
| Kiểm trích, trạng thái, đầu ra | `scripts/ban_giao_so_van.py` (dùng `trich_dan.py`, `kinh_nghiem.py`, `tu_cam.py`, `van_ban.py`, `ngay_lam_viec.py`) | Script lỗi: không xuất danh sách gọi; báo HCNS, ghi "chưa kiểm bằng script" |
| Khối bàn giao | `scripts/ban_giao.py khoi …` | Viết tay đúng mẫu |
| Lưu tệp | Connector Drive (tạo tệp mới) | Không ghi được: đưa tệp cho HCNS tải, ghi rõ chưa lưu |
Chạy Python: `python scripts/<tệp>.py …` trong thư mục của Skill (cần openpyxl, python-docx, pypdf).

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Thiếu tiêu chí đã duyệt, thiếu ngưỡng, tổng điểm sai:** dừng phần chấm, chuyển `hr-lap-tieu-chi-tuyen`. Có thể tiếp nhận và đối soát hồ sơ (phần độc lập).
- **Hai nguồn lệch** (ngưỡng ở DL11 khác DL08, tài liệu đơn vị khác nhau): ghi XUNG ĐỘT, nêu hai nguồn, xem quyết định phê duyệt; không chọn vì tệp sửa sau.
- **Bản trùng** (cùng mã băm, cùng đơn): tính một lần. **Bản cập nhật** (khác mã băm, cùng đơn): dùng bản mới nhất, lọc lại. **Nghi trùng** (cùng tệp, khác người liên hệ): CHO_DIEU_KIEN chờ HCNS. **Trùng tên** khác liên hệ: không gộp.
- **Một người nhiều vị trí:** mỗi vị trí một đơn; đủ điều kiện nhiều vị trí trong cùng pháp nhân thì cảnh báo HR.
- **Mâu thuẫn trong hồ sơ** (mốc lệch, chức danh không khớp): kết quả "Mâu thuẫn" kèm hai câu trích; không kết luận gian dối.
- **Thiếu đồng ý xử lý dữ liệu** (CV giới thiệu, gửi hộ, tự tìm; CV ứng viên tự gửi thì không thuộc loại này): không đánh giá, CHO_DIEU_KIEN; đề nghị HCNS bổ sung theo kênh nhận hồ sơ.

## 4. Tiêu chí hoàn thành
- Đối soát: mọi tệp trong thư mục có mặt trong danh mục; số tệp, số đơn, số người khớp; tệp lỗi có mã đơn.
- Mỗi đơn đúng một trạng thái chính có lý do; mọi tiêu chí vòng CV có kết quả, trích dẫn hoặc phần đã tra.
- Sheet KIEM_TRA "Không có lỗi", hoặc lỗi còn lại đã được hạ kết quả và ghi ở mục cần xác nhận.
- Danh sách gọi chỉ có việc mới đủ điều kiện; phiếu gọi đủ 5 phần, không điền sẵn kết quả.
- Có câu trả lời đúng mục 7 của `references/dau-ra.md` và khối BÀN GIAO.

## 5. Tự kiểm
1. Chạy `loc` đến khi hết lỗi.
2. Đọc lại 100% đơn DU_DIEU_KIEN_GOI: câu trích có thật sự chứng minh nhận định (trực tiếp làm, không chỉ hỗ trợ)?
3. Đọc lại ít nhất một đơn mỗi nhóm CAN_RA_SOAT, CHO_BO_SUNG: bằng chứng chưa đạt có giữ nguyên chữ phủ định? Có tệp đã nộp nào chứa thông tin còn thiếu?
4. Câu hỏi riêng không chạm đời tư; điểm không dựa vào tên, ảnh, tuổi, giới tính, trường.
5. Đối chiếu đầu vào, đầu ra: số đơn trong sổ kiểm soát bằng số đơn trong danh mục.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Yêu cầu loại, hạ điểm vì tuổi, giới, hôn nhân, thai sản, quê quán, sức khoẻ | DỪNG HẲN | Từ chối phần đó, tiếp tục theo năng lực | – |
| Yêu cầu tra mạng xã hội, hỏi người quen về đời tư | DỪNG HẲN | Từ chối | – |
| Yêu cầu AI gọi điện, gửi tin, đăng tin, xoá hồ sơ | Từ chối | Soạn sẵn nội dung để HR tự làm nếu thuộc phạm vi | HR |
| Tiêu chí CHỜ DUYỆT, XUNG ĐỘT | Dừng phần chấm | Chuyển 13 | Giám đốc / Tổng Giám đốc duyệt |
| Mời, loại, tuyển, mức lương | – | Chỉ chuẩn bị tài liệu | Người có thẩm quyền |
| Dữ liệu Bao bì | NÊU MỘT DÒNG RỦI RO | quy định nội bộ về dữ liệu của Bao bì | TGĐ Bao bì |
Thông tin chuyển khi dừng: mã đợt, MA_VT, đơn vị, số tệp, số đơn, lý do dừng, việc cần người quyết.

## 7. Pháp lý và dữ liệu cá nhân
- Trước khi xử lý CV thật: đọc DL05 › TS-DLCN-TUYENDUNG-MUCDICH, -DONGY, -XOA (Luật Bảo vệ dữ liệu cá nhân, tra 18/12/2026) và DL08 › CS-DLCN-AI, -XOA-CV, -KENH. Mục CHỜ DUYỆT chỉ áp khi HCNS yêu cầu, ghi "theo dự thảo".
- Luật Trí tuệ nhân tạo và văn bản mới liên quan việc dùng AI lọc hồ sơ: chưa có ở DL06. Không dẫn theo trí nhớ; HCNS cho tra bằng `hr-kiem-phap-ly` trước khi dùng thật.
- Chỉ dùng hồ sơ cho đợt tuyển này. Không tự đưa hồ sơ vào kho ứng viên dự phòng; lưu lâu hơn phải có đồng ý (cột DONG_Y_LUU_12_THANG của DL16 › XOA_CV).
- Không đưa hồ sơ thật, câu trích nhận diện người, bí mật truy cập vào mã nguồn, nhật ký kỹ thuật, bộ thử hay dịch vụ chưa được phép.

## 8. Phản hồi và bài học
- HR sửa kết quả: ghi lý do (ẩn danh, mã đơn), phân loại lỗi đọc / lỗi quy tắc / thiếu dữ liệu, vào `DL35_FEEDBACK_LOOP › PHIEU_BAI_HOC` trạng thái CHỜ DUYỆT, kèm một ca thử mới.
- Chỉ thay tiêu chí khi có phê duyệt và phiên bản mới ở DL11.
- Cuối cuộc trò chuyện có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`.
