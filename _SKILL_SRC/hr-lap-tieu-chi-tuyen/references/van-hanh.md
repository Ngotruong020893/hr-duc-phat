# Vận hành – hr-lap-tieu-chi-tuyen

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Điều kiện áp dụng |
|---|---|---|
| Danh mục vị trí, nơi làm, báo cáo trực tiếp | DL02, DL11 › VI_TRI | Đúng MA_VT |
| JD tuyển dụng, phiếu chấm hiện có | DL11 › TIEU_CHI_CV, DIEU_KIEN_KO, QUY_TAC_CHUNG | Trạng thái ghi trong từng dòng |
| Ngưỡng gọi | DL08 › CS-TUYEN-NGUONG-CV; DL11 › VI_TRI › NGUONG_BUOC_1 | Hai nguồn phải khớp; lệch thì XUNG ĐỘT |
| Khung lương | DL11 › VI_TRI › THU_NHAP_THANG_KHUNG; DL08 › CS-TUYEN-KHUNG-LUONG; DL09a | CHỜ DUYỆT thì ghi "theo dự thảo" |
| Sổ yêu cầu tuyển | DL16 › YEU_CAU_TUYEN | Skill này là chủ sheet |

Vị trí tệp: tra `00_MUC_LUC`. Đọc đúng dòng của MA_VT.

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL11, DL08; ghi DL16 | Connector Google Sheets | Đọc; thêm dòng DL16 | Không có connector mà HCNS chỉ thư mục bản sao Bộ Não (CSV) thì đọc ở đó; không có cả hai thì báo thiếu, dừng |
| Kiểm phiếu | `scripts/kiem_phieu_cham.py` | Chạy mã | Script lỗi: tự cộng tổng, soát dải điểm, soát từ cấm theo danh sách ở mục 4 SKILL.md; ghi "chưa kiểm bằng script" |
| Word phiếu đề nghị | `scripts/van_ban.py` hoặc skill `docx` | Chạy mã | Đưa bản Markdown, ghi chưa xuất Word |
| Khối bàn giao | `scripts/ban_giao.py khoi …` | Chạy mã | Viết tay đúng mẫu |
| Lưu tệp | Connector Drive, thư mục 03_KET_QUA | Thêm tệp | Đưa tệp cho HCNS tải, ghi chưa lưu |

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Thiếu JD:** dừng, chuyển `hr-xay-jd`. Không tự viết JD.
- **Thiếu lý do, số lượng, ngày cần người:** hỏi một lần, gom một câu; vẫn soạn phiếu chấm nếu đã có JD, để trống ô phiếu đề nghị.
- **Thiếu khung lương:** đề xuất theo thang lương DL09a, ghi "chờ duyệt"; không tự quyết.
- **Vị trí đã có hai phiếu (trùng):** không chọn; nêu hai bản, hỏi HCNS bản nào dùng.
- **Ngưỡng ở DL08 khác DL11:** XUNG ĐỘT, nêu hai nguồn, hỏi.
- **Phiếu cũ có tiêu chí phân biệt đối xử:** báo, đề xuất sửa; không dùng phần đó.

## 4. Tiêu chí hoàn thành
- Script kiểm: tổng 100, 5–6 tiêu chí, dải điểm liền mạch, không từ cấm (sheet KIEM_TRA "Đạt").
- Mỗi dải điểm mô tả điều nhìn thấy được trong CV ("có ghi phần mềm kho cụ thể"), không mô tả cảm tính ("năng động").
- Điều kiện tối thiểu tách riêng khỏi điểm.
- Phiếu ghi trạng thái ĐỀ XUẤT và người duyệt đúng pháp nhân.
- Có dòng kết luận, mục "Không kiểm tra được", khối BÀN GIAO; tên tệp đúng quy ước.

## 5. Tự kiểm
1. Chạy script tới khi đạt.
2. Đọc từng dải điểm: một người khác đọc CV có chọn được đúng một dải không? Dải chồng nghĩa thì viết lại.
3. Chấm thử (nếu có CV cũ) hai lượt độc lập; lệch > 10 điểm thì sửa dải gây lệch.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Yêu cầu tiêu chí tuổi, giới, hôn nhân, quê quán… | DỪNG HẲN | Từ chối phần đó, đề xuất tiêu chí năng lực | – |
| Không có JD | Dừng | Chuyển `hr-xay-jd` | Trưởng bộ phận, HCNS |
| Mở tuyển, khung lương, ngưỡng | – | Chỉ đề xuất | Giám đốc (Máy), Tổng Giám đốc (Bao bì) |
| Thẩm quyền duyệt lương khi tuyển (DL08 › CS-DUYET-LUONG-TUYEN) chưa ĐÃ DUYỆT | NÊU MỘT DÒNG RỦI RO | Ghi người duyệt dự kiến, chờ chốt | Giám đốc |

Thông tin chuyển khi dừng: pháp nhân, vị trí, phần đã có, phần thiếu, ai cần làm.

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`, kèm ca thử mới.
- Theo dõi: tiêu chí nào làm hai người chấm lệch nhiều; tiêu chí nào không dự báo được kết quả thử việc.
