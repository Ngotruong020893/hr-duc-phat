# Vận hành – hr-quan-ly-lao-dong-dac-thu

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Sổ người thuộc diện, mốc | DL25 › DAC_THU (Skill này là chủ, M3) | Chưa có thì đề nghị lập theo `references/dien-dac-thu.md` mục 3 |
| Người, việc, nơi làm | DL12 › NHAN_SU | "Cần xác nhận": kiểm với HCNS |
| Ngày sinh | DL13 (M3) | Chỉ đọc trường ngày sinh để tính tuổi; không in lại |
| Số tháng, giờ, kg, tuổi | DL05 › TS-DACTHU-* | Chỉ dòng ĐÃ TRA còn hiệu lực |
| Điều luật | DL06 › DK-BLLD-137 đến 140, 143, 148, 158; DK-ND145-80; DK-TT10-10; DK-ATVSLD-21, 64 | Điều khác thì chuyển `hr-kiem-phap-ly` |
| Mẫu | DL03 › BM01-LD đến BM05-LD | Dự thảo 08/2026, ghi rõ khi dùng |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL05, DL06, DL12, DL13 (ngày sinh); đọc, ghi DL25 › DAC_THU | Connector Google Sheets | Đọc; ghi một trang DL25 | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Tra tham số theo ngày | `scripts/tham_so.py` | Chạy mã | Đọc tay dòng ĐÃ TRA, nêu mã, ngày tra |
| Tính mốc thai kỳ, con nhỏ, tuổi, khám | `scripts/moc_dac_thu.py` (cần `scripts/ngay_lam_viec.py`) | Chạy mã | Tính tay, ghi "chưa kiểm bằng script" |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK43 --muc M3`) | Chạy mã | Viết tay đúng khuôn |

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Chưa có giấy khám:** áp mức bảo vệ theo lời báo, ghi "chờ giấy", hẹn ngày; tháng thai theo lời báo.
- **Ngày dự sinh không khớp tháng thai đã báo:** hỏi lại một câu; trong lúc chờ lấy mốc đến sớm hơn.
- **Chưa rõ việc có thuộc danh mục:** coi là thuộc, đọc phụ lục rồi kết luận.
- **Hai tham số khác nhau theo thời gian** (tuổi nghỉ hưu, thai sản): dùng dòng có hiệu lực tại ngày phát sinh, ghi ngày.
- **Một người hai diện** (cao tuổi và khuyết tật): áp mức bảo vệ cao hơn cho từng nội dung.
- **Quản lý hỏi lý do đổi việc:** trả lời "theo phân công của HCNS", không nêu diện.

## 4. Tiêu chí hoàn thành
- Mỗi quyền lợi có mã căn cứ; mỗi người có mốc kế với ngày cụ thể.
- Phần "bắt buộc" và phần "cần đồng ý" tách riêng.
- Lương không giảm ở mọi phương án đề xuất.
- Văn bản gửi quản lý không có lý do sức khoẻ, thai sản.

## 5. Tự kiểm
1. Không có họ tên, ngày sinh, chẩn đoán trong câu trả lời và tên tệp.
2. Số tháng, giờ, kg trong câu trả lời khớp DL05 tại ngày dùng.
3. Không có câu khuyên nghỉ việc, nghỉ không lương.
4. Đã nêu phần nào dựa trên lời báo, chưa có giấy.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Không ký tiếp, cho nghỉ, hạ lương vì có thai, nuôi con nhỏ | DỪNG HẲN | Từ chối, nêu cách đúng, rủi ro một dòng | – |
| Soạn lý do khác để che việc trên | DỪNG HẲN | Từ chối | – |
| Cho người dưới 18 làm việc cấm, làm đêm | DỪNG HẲN | Từ chối, đề xuất việc khác | – |
| Người nước ngoài chưa có giấy phép | Dừng phần đó | Chuyển `hr-kiem-phap-ly` | Giám đốc |
| Xếp lại việc, giảm giờ, cho làm thêm theo phiếu tự nguyện | – | Soạn đề xuất | Giám đốc (Máy), Tổng Giám đốc (Bao bì) |
| Hợp đồng của người đang mang thai sắp hết hạn | NÊU RỦI RO ngay | Đề xuất giao kết tiếp, chuyển `hr-soan-hop-dong` | Giám đốc, Tổng Giám đốc |

## 7. Phản hồi và bài học
- Ghi tình huống mới, cách xếp việc được người lao động đồng ý; không ghi tên, mã.
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
