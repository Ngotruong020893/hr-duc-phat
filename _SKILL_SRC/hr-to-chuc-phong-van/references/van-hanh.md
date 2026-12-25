# Vận hành – hr-to-chuc-phong-van

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Điều kiện áp dụng |
|---|---|---|
| Câu sơ vấn, điều kiện bắt buộc | DL11 › SO_VAN, DIEU_KIEN_KO | Đúng MA_VT |
| Câu phỏng vấn bắt buộc, chọn hỏi, dấu hiệu tốt, kém | DL11 › PHONG_VAN | Đúng MA_VT |
| 13 năng lực: trọng số, mức cần, tính chất | DL11 › NANG_LUC | Thang 1–5 theo DL11 (đặc tả cũ ghi 1–4; DL11 bản 17/12/2026 là nguồn dùng) |
| Điều kiện loại cuối, quy tắc kết luận, điểm sàn | DL11 › KO_LOAI_CUOI, KET_LUAN | Đúng MA_VT |
| Hội đồng vòng 3, người quyết | DL11 › VI_TRI › HOI_DONG_VONG_3; DL08 › CS-TUYEN-HOIDONG | CHỜ DUYỆT thì ghi nhãn |
| Sổ phỏng vấn | DL16 › PHONG_VAN | Skill này là chủ sheet |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL11; ghi DL16 | Connector Google Sheets | Đọc; thêm dòng DL16 | Không có connector mà HCNS chỉ thư mục bản sao Bộ Não (CSV) thì đọc ở đó; không có cả hai thì báo thiếu, dừng |
| Soát câu hỏi cấm | `scripts/tu_cam.py` | Chạy mã | Tự soát theo mục 4 SKILL.md, ghi "chưa kiểm bằng script" |
| Tổng hợp điểm | `scripts/tong_hop_pv.py` | Chạy mã | Tự tính trọng số × mức ÷ 5, ghi rõ tính tay |
| Word, Excel | `scripts/van_ban.py`, skill `docx`, `xlsx` | Chạy mã | Đưa bản Markdown, ghi chưa xuất |
| Khối bàn giao | `scripts/ban_giao.py khoi …` | Chạy mã | Viết tay đúng mẫu |

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Ghi chép thiếu một năng lực:** "chưa hỏi", không cho điểm; đề xuất hỏi bổ sung hoặc bài thực hành.
- **Ghi chép quá ít (vài dòng, không có lời ứng viên):** không chấm; trả về người chấm bổ sung bằng chứng.
- **Một người chấm chưa nộp phiếu:** chưa tổng hợp.
- **Hai người chấm lệch từ 2 bậc:** chưa kết luận; hội đồng thống nhất lại bằng bằng chứng.
- **Ứng viên trùng hồ sơ (cùng người hai mã UV):** gộp, ghi cả hai mã.
- **Quy tắc ở DL11 lệch DL08 (hội đồng, ngưỡng):** XUNG ĐỘT, nêu hai nguồn, hỏi HCNS.

## 4. Tiêu chí hoàn thành
- Việc A: đủ câu bắt buộc của DL11; mỗi năng lực ít nhất 2 câu; `tu_cam.py` không phát hiện; có phân vai và phiếu chấm năng lực.
- Việc B: sheet KIEM_TRA "Không có lỗi"; điểm nào cũng có bằng chứng; kết luận ghi ĐỀ XUẤT kèm lý do theo quy tắc; có người quyết.
- Có dòng kết luận, mục "Không kiểm tra được", khối BÀN GIAO; tên tệp đúng quy ước.

## 5. Tự kiểm
1. Đếm câu theo năng lực; chạy `tu_cam.py`.
2. Tính lại điểm một người chấm bằng tay, so với script.
3. Đọc lại kết luận: lý do có trỏ tới năng lực, KO, điểm cụ thể không.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Yêu cầu câu hỏi về hôn nhân, sinh con, tôn giáo, tuổi… | DỪNG HẲN | Từ chối, đề xuất câu thay | – |
| Yêu cầu ghi âm không báo ứng viên, gọi tham chiếu không có đồng ý | DỪNG HẲN | Từ chối | – |
| Chọn, loại ứng viên | – | Chỉ đề xuất | Hội đồng; người có thẩm quyền khi chưa thống nhất |
| Lương vượt khung | NÊU MỘT DÒNG RỦI RO | Chuyển `hr-moi-nhan-viec`; ghi cần người duyệt | Giám đốc (Máy) / Tổng Giám đốc (Bao bì) |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh (mã UV) vào `DL35 › PHIEU_BAI_HOC`, kèm ca thử mới.
- Theo dõi: câu hỏi nào phân biệt tốt người đạt thử việc; bài thực hành có đáng tin hơn câu hỏi không.
