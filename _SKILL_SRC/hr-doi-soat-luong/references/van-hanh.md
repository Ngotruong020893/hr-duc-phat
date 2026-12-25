# Vận hành – hr-doi-soat-luong

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Điều kiện áp dụng |
|---|---|---|
| Bảng lương kỳ này, kỳ trước; biên bản đối soát | DL21 (`_MAT`) | Kỳ này NHÁP trở lên; kỳ trước ĐÃ DUYỆT |
| Dữ liệu đầu vào kỳ (chấm công, KPI cá nhân, doanh số Kế toán xác nhận) | DL17 (`_MAT`) | Có người xác nhận |
| Bảng công | DL18 | ĐÃ KHOÁ |
| KPI kỳ | DL19 | ĐÃ KHOÁ, đủ ba chữ ký |
| Thưởng, hoa hồng | DL20 | ĐÃ DUYỆT |
| Quy chế, chính sách lương | DL08 (CS-KPI-SAN, CS-HOAHONG-MAY, CS-ANCA…) | ĐÃ DUYỆT áp; CHỜ DUYỆT, XUNG ĐỘT hỏi HCNS |
| Lịch lương tháng | DL07 | Ngày 08 lập, 09 đối soát và duyệt, 10 trả |
| Căn cứ khoản phạt trong lương | DL06 › DIEU_KHOAN › DK-BLLD-127 | ĐÃ TRA |
| Danh sách nhân sự, mã | DL12 | Đếm, đối chiếu mã |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc bảng lương, tệp nguồn | Connector Google Drive (tải tệp); skill `xlsx` | Đọc `_MAT` | HCNS tải tệp vào cuộc trò chuyện |
| Đối soát, ghi Excel | `scripts/doi_soat.py` | Chạy mã | Không chạy được: đối soát tay tổng và 5 dòng lớn nhất, ghi "chưa đối soát đủ, không trình duyệt" |
| Kiểm trạng thái đầu vào; khối bàn giao | `scripts/ban_giao.py kiem`, `khoi` | Chạy mã | Kiểm tay theo SKILL-ARCHITECTURE 4.3 |
| Lưu kết quả, ghi DL21, BAN_GIAO | Connector Drive, Sheets | Tạo tệp trong `03_KET_QUA/_MAT`; ghi phần của Skill 28 | Đưa tệp, dòng cần ghi để HCNS tải lên |

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Thiếu bảng công khoá, KPI khoá:** dừng ở bước kiểm; nêu thiếu gì, ai làm. HCNS yêu cầu thì làm bản "NHÁP – đầu vào chưa khoá".
- **Bảng lương không có mã nhân sự:** dừng; đề nghị thêm cột mã theo DL12.
- **Khoản có tiền mà không có nguồn:** CAO "không có chứng từ"; không tự chấp nhận.
- **Nguồn và bảng lương lệch nhau:** ghi cả hai số, không tự chọn số nào đúng; người lập bảng và người xác nhận nguồn giải trình.
- **Quy chế có hai cách tính (XUNG ĐỘT):** chạy theo từng phương án nếu HCNS yêu cầu, ghi chênh giữa các phương án; không tự chọn.
- **Trùng mã:** CAO; HCNS kiểm DL12.
- **Tệp .csv, không có công thức:** ghi "không soi được công thức".
- **Bao bì, dữ liệu M3:** một dòng rủi ro về quy định nội bộ về dữ liệu của Bao bì.

## 4. Tiêu chí hoàn thành
- Excel đủ 4 trang tính, lưu `_MAT`; tệp cấu hình lưu cạnh.
- Mỗi dòng có tiền: KHỚP, hoặc CHÊNH / THIẾU NGUỒN có dòng VAN_DE và khuyến nghị.
- Tóm tắt 5 dòng; mục "Không kiểm tra được"; khối BÀN GIAO; dòng DL21 và BAN_GIAO.
- Hai pháp nhân tách riêng; chạy ở cuộc trò chuyện khác cuộc lập bảng lương.

## 5. Tự kiểm
1. Tổng hiện tại trong TONG_QUAN bằng tổng cột thực nhận của bảng lương (cộng lại bằng tay hoặc công thức).
2. Tổng đề nghị chi trừ tổng hiện tại bằng tổng các khoản chênh của thực nhận.
3. Mở VAN_DE: mọi dòng CAO có khuyến nghị và người quyết.
4. Không có tên người trong chat; chỉ mã nhân sự.
5. Đọc lại công thức cấu hình so với quy chế (đúng mục DL08, đúng trạng thái).

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Nhờ bỏ qua khoản chênh, sửa số cho khớp, ghi "đã duyệt" | DỪNG HẲN | Từ chối; giữ dòng ở VAN_DE | – |
| Đối soát cùng cuộc với lập bảng lương | NÊU MỘT DÒNG RỦI RO | Đề nghị cuộc mới | HCNS |
| Đầu vào chưa khoá | Dừng ở bước kiểm | Nêu thiếu, ai làm | HCNS |
| Duyệt chi; xử lý khoản thiếu chứng từ; trả lại tiền phạt đã trừ | – | Chỉ đề xuất | Giám đốc (Máy), Tổng Giám đốc (Bao bì) |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi (công thức cấu hình sai, đọc nhầm cột): nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
- Theo dõi: loại vấn đề CAO lặp lại hằng tháng (gửi người lập bảng lương sửa gốc); số kỳ trình duyệt đúng ngày 09.
- Nghiệm thu N11: so kết quả với một kỳ đã đối soát tay đúng (ví dụ T5/2026), chênh không quá 1 đồng.
