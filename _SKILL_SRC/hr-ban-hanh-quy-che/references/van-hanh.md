# Vận hành – hr-ban-hanh-quy-che

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Dự thảo, văn bản đang hiệu lực | DL04 › VAN_BAN | Hai cột riêng: tình trạng ký, hiệu lực |
| Tham số ngày, số người | DL05 › TS-NOIQUY-*, TS-DOITHOAI-* | Chưa có dòng ĐÃ TRA thì để trống mốc |
| Điều luật | DL06 | Dẫn theo mã, không theo trí nhớ |
| Chính sách đang áp dụng | DL08 | So từng con số |
| Lộ trình, nhóm đại diện | DL24 | Trang lộ trình do Skill này ghi |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL04, DL05, DL06, DL08, DL24; ghi DL24 › LO_TRINH | Connector Google Sheets | Đọc; ghi đúng trang nêu bên | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Tính ngày làm việc | `scripts/ngay_lam_viec.py` | Chạy mã | Đếm tay trên lịch, ghi "chưa kiểm bằng script" |
| Tham số số ngày | `scripts/tham_so.py tra --dl05 … --ma TS-NOIQUY --ngay …` | Chạy mã | Đọc tay dòng ĐÃ TRA, nêu mã, ngày tra |
| Tệp Word | `scripts/van_ban.py`, skill docx | Chạy mã | Đưa bản chữ để dán vào mẫu |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK38`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Chưa rõ đã bầu nhóm đại diện chưa:** hỏi một câu; trong lúc chờ lập lộ trình có bước bầu, ghi rõ giả định.
- **Nhiều phiên bản dự thảo:** nêu tên, ngày từng bản, hỏi bản chốt.
- **Dự thảo mâu thuẫn chính sách đã ký:** văn bản đã ký thắng tới khi có bản mới; nêu chỗ lệch.
- **Ngày muốn áp dụng đã qua:** không lùi ngày; đề xuất ngày sau mốc sớm nhất.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Lộ trình không thiếu bước; mốc tính đúng ngày làm việc; mỗi bước có chứng cứ.
- Danh mục ảnh hưởng đủ; mọi con số đã so với DL05, DL08.
- Bản cũ có dòng thay thế giao văn thư.

## 5. Tự kiểm
1. Đếm lại ngày làm việc bằng script.
2. Không bước nào ghi "xong" mà thiếu chứng cứ.
3. Không dẫn dự thảo như quy định đang áp dụng.
4. Hai pháp nhân không dùng chung một quyết định ban hành.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Bỏ đối thoại, lập biên bản khống | DỪNG HẲN | Từ chối, đưa lộ trình ngắn nhất hợp lệ | – |
| Cần áp dụng gấp | Nêu một dòng rủi ro | Không rút bước luật định; đề xuất việc làm được trong lúc chờ | Giám đốc, Tổng Giám đốc |
| Trình ký bản cuối, quyết định ban hành | Dừng khi chưa qua đủ hai bước | Chỉ soạn; nêu bước còn thiếu: `hr-soat-truoc-ky`, `hr-kiem-phap-ly` | Theo DL01 › PN-KY-QĐ |
| Nguồn người ký chưa thống nhất | Dừng phần ký | Nêu dòng DL01, hỏi | Giám đốc, Tổng Giám đốc |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
