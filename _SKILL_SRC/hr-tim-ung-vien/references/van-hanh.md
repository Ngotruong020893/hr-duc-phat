# Vận hành – hr-tim-ung-vien

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Điều kiện áp dụng |
|---|---|---|
| Vị trí, nơi làm, điều kiện tối thiểu, thử việc tối đa, khung thu nhập | DL11 › VI_TRI | Đúng MA_VT; ghi trạng thái |
| Quy tắc tuyển dụng chung | DL11 › QUY_TAC_CHUNG; DL08 › CS-TUYEN-* | CHỜ DUYỆT thì ghi "theo dự thảo" |
| Mẫu tin và phiếu soát | DL03 › BM01-TD | Mẫu dự thảo 08/2026 |
| Phúc lợi | DL08 (mục ĐÃ DUYỆT) | Mục CHỜ DUYỆT chỉ ghi khi HCNS yêu cầu |
| Sổ kênh | DL16 › KENH | Skill này là chủ sheet |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL11, DL08; ghi DL16 › KENH | Connector Google Sheets | Đọc; thêm dòng | Không có connector mà HCNS chỉ bản sao Bộ Não (CSV) thì đọc ở đó; không có cả hai thì báo thiếu |
| Soát tin | `scripts/kiem_tin_tuyen.py` | Chạy mã | Soát tay theo 10 điểm, ghi "chưa kiểm bằng script" |
| Khối bàn giao | `scripts/ban_giao.py khoi …` | Chạy mã | Viết tay đúng mẫu |
| Đăng tin, nhắn ứng viên | Không dùng | – | HCNS tự đăng sau khi duyệt |

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Chưa có khung lương:** không bịa số; viết tin với ô lương để trống, ghi "chờ duyệt khung lương", hỏi HCNS. Không đăng khi chưa có lương hoặc khoảng lương (điểm soát 9).
- **Khung lương DL11 khác DL08 hoặc khác bảng đánh giá:** XUNG ĐỘT, nêu hai nguồn, hỏi.
- **Chưa có số liệu kênh:** bắt đầu ghi từ đợt này.
- **Thiếu điểm mạnh công ty:** hỏi HCNS; không tự thêm.
- **Hai tin trùng vị trí trên cùng kênh:** gộp, giữ bản mới nhất, ghi lý do.

## 4. Tiêu chí hoàn thành
- Mỗi bản tin: `kiem_tin_tuyen.py` đạt 10/10, không thiếu mục bắt buộc, không cụm hứa hẹn chưa xác nhận.
- Lương ghi rõ gộp hay thực nhận; KPI không gọi là thu nhập cố định.
- Có phiếu soát 10 điểm và người duyệt đúng pháp nhân.
- Có dòng kết luận, mục "Không kiểm tra được", khối BÀN GIAO.

## 5. Tự kiểm
1. Chạy script cho từng bản; đọc lại phần lương và thử việc so với DL11.
2. Đọc tin như ứng viên: có biết làm gì, ở đâu, lương bao nhiêu, nộp thế nào không.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Yêu cầu tin có giới tính, tuổi, hôn nhân… | DỪNG HẲN | Từ chối, viết lại theo yêu cầu công việc | – |
| Thu phí ứng viên, giữ bản gốc | DỪNG HẲN | Từ chối | – |
| Đăng tin, ngân sách kênh, công khai lương | – | Chỉ đề xuất | Giám đốc (Máy) / Tổng Giám đốc (Bao bì) |
| Phúc lợi chưa duyệt muốn đưa vào tin | NÊU MỘT DÒNG RỦI RO | Ghi "theo dự thảo" | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học vào `DL35 › PHIEU_BAI_HOC`, kèm ca thử mới.
- Theo dõi: kênh, tiêu đề nào ra CV đạt; chi phí mỗi người nhận việc.
