# Vận hành – hr-theo-doi-thu-viec

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Điều kiện áp dụng |
|---|---|---|
| Thử việc tối đa của vị trí, trình độ; nhóm trần thử việc | DL11 › VI_TRI; DL11 › QUY_TAC_CHUNG (bảng xếp nhóm) | Đối chiếu DL05 |
| Giới hạn tháng của công ty | DL08 › CS-TUYEN-THUVIEC-TOIDA | Lấy mức ngắn nhất trong ba giới hạn |
| Trần thử việc theo trình độ, đơn vị đếm, lương thử việc tối thiểu, số lần, HĐ tối thiểu | DL05 › TS-THUVIEC-QUANLY, -CAODANG, -TRUNGCAP, -KHAC, -LUONG, -SOLAN, -KHONGAPDUNG | Chỉ dùng dòng ĐÃ TRA còn hiệu lực tại ngày bắt đầu (Skill 04 tra 18/12/2026); đọc lại TRANG_THAI mỗi lần |
| Tuần làm việc; ngày nghỉ lễ | DL08 › CS-GIOLAM; DL05 › TS-LE; DL08 › CS-TET-<năm> | Dùng cho lịch mốc và trần theo ngày làm việc; CS-GIOLAM XUNG ĐỘT hoặc thiếu thì hỏi |
| Quy tắc xét lên chính thức | DL08 › CS-THUVIEC-DAT | Đọc lại mỗi lần; cách áp ở `danh-gia-nang-luc.md`; XUNG ĐỘT thì không áp |
| Mục tiêu theo mốc | DL11 › MUC_TIEU_THU_VIEC | Ghi trạng thái |
| Mẫu hợp đồng thử việc, phiếu đánh giá | DL03 › BM04-TD, BM05-TD | Mẫu 08/2026 |
| Chức danh ký hợp đồng thử việc | DL01 › PN-KY-HĐLĐ | Đúng pháp nhân |
| Sổ thử việc | DL16 › THU_VIEC | Skill này là chủ sheet |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL05, DL08, DL11, DL16; ghi DL16 › THU_VIEC | Connector Google Sheets | Đọc; thêm, sửa dòng của mình | Không có connector mà HCNS chỉ bản sao Bộ Não (CSV) thì đọc ở đó; không có cả hai thì báo thiếu |
| Tính ngày, mốc | `scripts/lich_thu_viec.py` (gọi `ngay_lam_viec.py`); lấy dòng DL05: `scripts/tham_so.py tra` | Chạy mã | Tính tay, ghi "chưa kiểm bằng script" |
| Word | `scripts/van_ban.py`, skill `docx` | Chạy mã | Đưa bản Markdown |
| Khối bàn giao | `scripts/ban_giao.py khoi …` | Chạy mã | Viết tay đúng mẫu |

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Thiếu mức lương đã duyệt:** không soạn hợp đồng thử việc.
- **Chưa có mục tiêu thử việc:** không đánh giá; yêu cầu quản lý chốt mục tiêu (ghi hạn trong 5 ngày đầu).
- **DL05 không có dòng ĐÃ TRA còn hiệu lực tại ngày bắt đầu** (ví dụ luật sửa đổi có hiệu lực sau ngày tra): script báo "không kết luận đúng luật"; nêu một dòng rủi ro, đề nghị `hr-kiem-phap-ly` tra.
- **Trần tính theo ngày làm việc mà chưa có tuần làm việc:** không ghi ngày kết thúc; hỏi HCNS tuần làm việc của nơi làm.
- **Số ngày thỏa thuận vượt một trong ba giới hạn (luật, vị trí, tháng của công ty):** script báo lỗi; đề xuất số ngày tối đa script đưa, không soạn hợp đồng với số cũ.
- **Nhận xét chung chung, không có bằng chứng theo mục tiêu:** ghi "chưa đủ bằng chứng", hỏi quản lý theo `danh-gia-nang-luc.md` mục 3; không đề xuất kết luận.
- **Quy tắc xét lên chính thức XUNG ĐỘT:** không áp, hỏi người quyết.
- **Quản lý và HCNS chấm khác nhau:** ghi cả hai, trình người quyết.
- **Người thử việc có hai dòng trong DL16:** gộp, giữ dòng có hợp đồng ký mới nhất, báo HCNS.

## 4. Tiêu chí hoàn thành
- Ngày kết thúc đúng trần (script không lỗi khi có trần đã tra).
- Đề xuất kết luận có bảng mục tiêu – bằng chứng; không dùng điểm làm ngưỡng; thông báo trước hoặc đúng ngày kết thúc.
- Có lịch mốc 4 mốc trong thời gian thử việc; mục tiêu có người xác nhận.
- Có dòng kết luận, mục "Không kiểm tra được", khối BÀN GIAO.

## 5. Tự kiểm
1. Chạy script; so số ngày, ngày kết thúc với hợp đồng.
2. Đọc từng nhận xét: có nêu việc cụ thể không.
3. Kiểm ngày thông báo ≤ ngày kết thúc.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Gia hạn thử việc, thử việc lần hai | DỪNG phần đó | Nêu phương án hợp lệ | – |
| Cho làm trước khi ký; lùi ngày thông báo | DỪNG HẲN | Từ chối | – |
| Kết luận đạt, mức lương chính thức | – | Chỉ đề xuất | Theo DL08 › CS-THUVIEC-DAT (cột NGUOI_DUYET) |
| Ký hợp đồng thử việc, gửi thông báo kết quả | Dừng khi chưa qua đủ hai bước | Chỉ soạn; nêu bước còn thiếu: `hr-soat-truoc-ky`, `hr-kiem-phap-ly` | Hợp đồng theo DL01 › PN-KY-HĐLĐ |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
- Theo dõi: điểm chấm CV, phỏng vấn của người đạt và không đạt thử việc (gửi lại Skill 13, 15 để chỉnh tiêu chí).
