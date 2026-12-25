# Vận hành – hr-doi-thoai-lao-dong

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Nhóm đại diện, các cuộc đối thoại, cam kết | DL24 (Skill này là chủ NHOM_DAI_DIEN, DOI_THOAI) | Chưa có thì đề nghị lập theo `references/ho-so-doi-thoai.md` mục 6 |
| Số lao động, bộ phận, nơi làm | DL12 › QUAN_SO, NHAN_SU | Chỉ dùng số đã chốt |
| Số người, tỷ lệ, hạn | DL05 › TS-DOITHOAI-* | Chỉ dòng ĐÃ TRA còn hiệu lực tại ngày họp |
| Điều luật | DL06 › DK-BLLD-63, DK-BLLD-64, DK-ND145-37 đến DK-ND145-47 | Điều khác thì chuyển `hr-kiem-phap-ly` |
| Người đại diện theo pháp luật, uỷ quyền, người ký | DL01 › PN-DAIDIEN, PN-UQ, PN-KY-QĐ | XUNG ĐỘT thì để trống, hỏi |
| Tuần làm việc, ngày nghỉ | DL08 › CS-GIOLAM, CS-TET-<năm>; DL05 › TS-LE | |
| Mẫu | DL03 › BM01-DT, BM01-DC | Dự thảo 08/2026 |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL01, DL05, DL06, DL08, DL12; đọc, ghi DL24 | Connector Google Sheets | Đọc; ghi DL24 | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Tra tham số theo ngày | `scripts/tham_so.py` | Chạy mã | Đọc tay đúng dòng ĐÃ TRA, nêu mã và ngày tra |
| Lịch, điều kiện họp, kiểm phiếu | `scripts/lich_doi_thoai.py` (cần `scripts/ngay_lam_viec.py`) | Chạy mã | Tính tay, ghi "chưa kiểm bằng script" |
| Hồ sơ Word | `scripts/van_ban.py`, skill docx | Chạy mã | Đưa bản chữ để HCNS in |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK39 --muc M2`) | Chạy mã | Viết tay đúng khuôn |

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Danh sách lao động chưa chốt, hai nguồn lệch:** nêu từng số và nguồn; vẫn soạn thông báo với số người để trống; không phát hành khi chưa chốt. Nếu mọi con số lệch đều rơi vào cùng một mức quy mô thì nói rõ số đại diện tối thiểu không đổi.
- **Chưa có nhóm đại diện mà cần lấy ý kiến nội quy:** bầu trước, đối thoại sau; đưa lịch gộp hai việc, ngày sớm nhất.
- **Thiếu ngày nghỉ lễ, Tết:** vẫn tính, ghi "chưa trừ ngày lễ".
- **Người chủ trì là người được uỷ quyền:** cần giấy uỷ quyền còn hạn, đúng phạm vi; DL01 đang XUNG ĐỘT thì đề nghị người đại diện theo pháp luật chủ trì.
- **Người kiêm nhiệm hai công ty:** bầu ở pháp nhân ký hợp đồng lao động.

## 4. Tiêu chí hoàn thành
- Đủ số đại diện theo quy mô, do người lao động bầu, có biên bản kiểm phiếu khớp số.
- Biên bản đối thoại có ý kiến hai phía, số có mặt đủ điều kiện, chữ ký hai bên.
- Nội dung chính được công bố đúng hạn, có ảnh và ngày.
- Mỗi cam kết có việc, người, hạn.

## 5. Tự kiểm
1. Mỗi con số người, tỷ lệ, hạn có mã DL05; mỗi điều luật có mã DL06.
2. Không có ngày bầu, ngày họp, số phiếu, lời phát biểu nào tự nghĩ ra.
3. Hồ sơ chỉ nhắc một pháp nhân.
4. Không có câu nào gợi ý chọn ai, loại ai.
5. Lịch không có bước nào rơi vào ngày đã qua.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Lập biên bản họp, bầu không có thật; ký lùi ngày; ký thay | DỪNG HẲN | Từ chối, đưa lịch tổ chức thật | – |
| Chỉ định đại diện, lọc người ứng cử, tìm người nêu ý kiến | DỪNG HẲN | Từ chối, nêu cách bầu đúng | – |
| Không có tham số còn hiệu lực | Dừng phần đó | Chuyển `hr-kiem-phap-ly` | HCNS |
| Cam kết về lương, giờ làm, phúc lợi; ký thoả ước | – | Để trống, trình | Giám đốc (Máy), Tổng Giám đốc (Bao bì) |
| Ký, phát thông báo bầu, giấy mời, bản niêm yết, thoả ước | Dừng khi chưa qua đủ hai bước | Chỉ soạn; nêu bước còn thiếu: `hr-soat-truoc-ky`, `hr-kiem-phap-ly` | Người đại diện phía công ty |
| Dấu hiệu ngừng việc tập thể | Báo ngay | `references/ho-so-doi-thoai.md` mục 7 | Giám đốc, Tổng Giám đốc |

## 7. Phản hồi và bài học
- Sau mỗi kỳ: ghi ý kiến lặp lại, việc đã hứa mà chưa làm.
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
