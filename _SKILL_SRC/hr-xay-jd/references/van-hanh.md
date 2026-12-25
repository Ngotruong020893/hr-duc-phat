# Vận hành – hr-xay-jd

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Điều kiện áp dụng |
|---|---|---|
| Danh mục vị trí, cấp báo cáo, nơi làm | DL02, DL11 › VI_TRI | Chưa có sơ đồ tổ chức (V25): ghi cần xác nhận |
| Bộ KPI vị trí | DL10 | Dự thảo 08/2026; chỉ đối chiếu |
| JD tuyển dụng (khác loại, chỉ tham khảo) | DL11 › QUY_TAC_CHUNG và Bộ tuyển dụng 2026 | Không chép nguyên vào JD ký kèm hợp đồng |
| Giờ làm, chế độ | DL08 › CS-GIOLAM | Đọc TRANG_THAI; XUNG ĐỘT hoặc thiếu thì hỏi |
| JD đã duyệt | DL11 (phần JD, Skill này là chủ) | Chỉ ghi khi có bằng chứng duyệt |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL02, DL08, DL10, DL11 | Connector Google Sheets | Đọc | Không có connector mà HCNS chỉ bản sao Bộ Não (CSV) thì đọc ở đó; không có cả hai thì báo thiếu |
| Kiểm JD | `scripts/kiem_jd.py` | Chạy mã | Tự cộng tỷ trọng, soát kết quả đo được, từ cấm; ghi "chưa kiểm bằng script" |
| Word | `scripts/van_ban.py`, skill `docx` | Chạy mã | Đưa bản Markdown |
| Khối bàn giao | `scripts/ban_giao.py khoi …` | Chạy mã | Viết tay đúng mẫu |

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Trưởng bộ phận trả lời dưới 7/10 câu:** chỉ làm phần A; liệt kê câu thiếu; không bịa nhiệm vụ.
- **Thiếu tỷ trọng:** đề xuất, đánh dấu cần xác nhận.
- **Việc trùng vị trí khác:** nêu cả hai vị trí, đề xuất ranh giới, hỏi trưởng bộ phận.
- **JD lệch hợp đồng đang ký:** báo `hr-soan-hop-dong` làm phụ lục; không sửa hợp đồng.

## 4. Tiêu chí hoàn thành
- `kiem_jd.py` đạt: 4–6 nhóm, tỷ trọng 100%, kết quả kiểm chứng được, không từ cấm, không trùng việc (khi có danh sách).
- Đủ phần A–D và ô ký nhận hai bên.
- Có dòng kết luận, mục "Không kiểm tra được", khối BÀN GIAO.

## 5. Tự kiểm
1. Chạy script; đọc từng kết quả: người khác có kiểm được không.
2. So JD với câu trả lời: việc nào AI tự thêm thì đánh dấu cần xác nhận.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Yêu cầu tuổi, giới, hôn nhân trong JD | DỪNG HẲN | Từ chối phần đó | – |
| Thiếu câu trả lời trưởng bộ phận | Dừng phần B | Hỏi bổ sung | Trưởng bộ phận |
| Phạm vi, quyền hạn, tỷ trọng | – | Đề xuất | Trưởng bộ phận; Giám đốc / Tổng Giám đốc duyệt |
| Ký, giao JD | Dừng khi chưa qua đủ hai bước | Chỉ soạn; nêu bước còn thiếu: `hr-soat-truoc-ky`, `hr-kiem-phap-ly` | Giám đốc / Tổng Giám đốc |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học vào `DL35 › PHIEU_BAI_HOC`.
- Theo dõi: nhiệm vụ nào bị người lao động hiểu khác khi ký nhận.
