# Vận hành – hr-moi-nhan-viec

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Điều kiện áp dụng |
|---|---|---|
| Tên pháp nhân, người ký và gửi thư | DL01 › PN-TEN, PN-KY-THUMOI | XUNG ĐỘT hoặc thiếu: để trống người ký, nêu cần chốt |
| Khung thu nhập, thử việc tối đa của vị trí; nhóm trần thử việc | DL11 › VI_TRI; DL11 › QUY_TAC_CHUNG | Ghi trạng thái |
| Giới hạn tháng của công ty; thời giờ làm việc | DL08 › CS-TUYEN-THUVIEC-TOIDA; CS-GIOLAM | Đọc QUY_TAC, TRANG_THAI |
| Hạn trả lời thư mời; thẩm quyền duyệt lương | DL08 › CS-THUMOI-HAN, CS-DUYET-LUONG-TUYEN | Đọc QUY_TAC mỗi lần. CHỜ DUYỆT: theo dự thảo khi HCNS yêu cầu; XUNG ĐỘT: không áp, hỏi |
| Trần thử việc, đơn vị đếm, lương thử việc tối thiểu, số lần, HĐ tối thiểu | DL05 › TS-THUVIEC-QUANLY, -CAODANG, -TRUNGCAP, -KHAC, -LUONG, -SOLAN, -KHONGAPDUNG | Chỉ dùng dòng ĐÃ TRA còn hiệu lực tại ngày bắt đầu (Skill 04 tra 18/12/2026); đọc lại TRANG_THAI mỗi lần |
| Mẫu thư | DL03 › BM03-TD | Mẫu dự thảo 08/2026 |
| Sổ thư mời | DL16 › THU_MOI | Skill này là chủ sheet |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL01, DL05, DL08, DL11, DL16; ghi DL16 › THU_MOI | Connector Google Sheets | Đọc; thêm dòng | Không có connector mà HCNS chỉ bản sao Bộ Não (CSV) thì đọc ở đó; không có cả hai thì báo thiếu |
| Lấy dòng DL05 | `scripts/tham_so.py tra` | Chạy mã | Đọc tay trang tính THAM_SO, chỉ dòng ĐÃ TRA |
| Soát thư | `scripts/kiem_thu_moi.py` | Chạy mã | Soát tay 11 mục và 4 điều kiện, ghi "chưa kiểm bằng script" |
| Word | `scripts/van_ban.py`, skill `docx` | Chạy mã | Đưa bản Markdown |
| Quy đổi thực nhận, chi phí công ty | Module `bhxh`, `thue_tncn` (Skill 30, 31 – chưa xây) | – | Ghi "chờ dữ liệu"; nhờ Kế toán tính |
| Lưu tệp mật | Connector Drive, `03_KET_QUA/_MAT` | Thêm tệp | Đưa tệp cho HCNS, ghi chưa lưu |

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Chưa duyệt lương:** không phát thư; soạn được bản khung với ô lương trống, ghi rõ chờ duyệt. Trong khung: hỏi HCNS xác nhận con số; vượt khung hoặc vị trí quản lý: chờ tin duyệt của Giám đốc.
- **Chưa có hạn trả lời** (CS-THUMOI-HAN để HCNS ghi từng thư): hỏi HCNS một câu, không tự đặt hạn.
- **Chưa chốt người:** dừng, chuyển `hr-to-chuc-phong-van`.
- **DL05 không có dòng TS-THUVIEC-* ĐÃ TRA còn hiệu lực tại ngày bắt đầu:** nêu một dòng rủi ro; script báo "không kết luận"; đề nghị `hr-kiem-phap-ly` tra trước khi ký.
- **Trần luật tính theo ngày làm việc:** ghi số ngày thử việc trong thư cũng theo ngày làm việc (`don_vi_thu_viec`); ngày kết thúc do `hr-theo-doi-thu-viec` tính.
- **Lương đề xuất ngoài khung DL11:** cảnh báo, cần Giám đốc duyệt (CS-DUYET-LUONG-TUYEN); không tự sửa số.
- **Hai mức lương khác nhau trong hai nguồn (tin duyệt, ghi chép):** XUNG ĐỘT, hỏi.

## 4. Tiêu chí hoàn thành
- `kiem_thu_moi.py` đạt (đủ 11 mục; lương thử việc, trần và đơn vị thử việc đúng DL05 ĐÃ TRA; HĐ đủ dài để thử việc; có bằng chứng duyệt).
- Khoản KPI ghi là quỹ tại mức đạt 100%.
- Có thư từ chối cho người còn lại nếu HCNS đưa danh sách.
- Có dòng kết luận, mục "Không kiểm tra được", khối BÀN GIAO; tệp ở thư mục `_MAT`.

## 5. Tự kiểm
1. Chạy script; đọc lại số ngày thử việc, ngày bắt đầu, hạn trả lời (hạn sau ngày gửi).
2. So mức lương trong thư với bằng chứng duyệt, từng con số.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Thử việc vượt trần (ví dụ 90 ngày cho nhân viên), gia hạn thử việc | DỪNG phần đó | Đề xuất số ngày trong trần theo DL05 | – |
| Ghi lương chưa duyệt, ghi "đã duyệt" không bằng chứng | DỪNG HẲN | Từ chối | – |
| Mức lương | – | Chỉ soạn, đề xuất | Theo DL08 › CS-DUYET-LUONG-TUYEN |
| Ký, gửi thư | Dừng khi chưa qua đủ hai bước | Chỉ soạn; nêu bước còn thiếu: `hr-soat-truoc-ky`, `hr-kiem-phap-ly` | Theo DL01 › PN-KY-THUMOI |
| Rút thư đã nhận lời | Dừng | Chuyển `hr-kiem-phap-ly` | Giám đốc / Tổng Giám đốc |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh (mã UV, không số lương) vào `DL35 › PHIEU_BAI_HOC`.
- Theo dõi: tỷ lệ nhận lời, lý do từ chối.
