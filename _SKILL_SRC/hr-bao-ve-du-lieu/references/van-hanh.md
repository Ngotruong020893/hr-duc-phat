# Vận hành – hr-bao-ve-du-lieu

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Điều kiện áp dụng |
|---|---|---|
| Tham số luật dữ liệu cá nhân (Skill 04 tra 18/12/2026, có mã con) | DL05 › TS-DLCN-LUAT*, -SUCO-*, -YEUCAU-HAN-*, -DONGY*, -TUYENDUNG-*, -DANHGIA-*, -NUOCNGOAI-*, -NHAYCAM* | Chỉ dòng ĐÃ TRA còn hiệu lực; đọc cột TEN (điều kiện), GIA_TRI, DON_VI; đọc lại TRANG_THAI mỗi lần |
| Điều khoản đã tra | DL06 › DK-DLCN-* | Như trên |
| Người phụ trách dữ liệu; hạn xoá CV; ghi việc dùng AI; kênh gửi dữ liệu | DL08 › CS-DLCN-PHUTRACH, CS-DLCN-XOA-CV, CS-DLCN-AI, CS-DLCN-KENH | ĐÃ DUYỆT thì áp; CHỜ DUYỆT chỉ khi HCNS yêu cầu, ghi "theo dự thảo" |
| Người quyết; lưu dữ liệu mật trên Drive | DL01 › PN-NGUOIDUYET, PN-DULIEU-Q21 | Bao bì: nêu rủi ro quy định nội bộ về dữ liệu của Bao bì |
| Hạn xoá CV từng ứng viên | DL16 › XOA_CV | Skill 15 ghi; Skill này đọc |
| Quyền truy cập theo người | DL30 (sheet quyền), DL12 | DL30 do Skill 48 lập; chưa có thì hỏi HCNS người đã nghỉ |
| Sổ xử lý, yêu cầu, xoá, rà quyền, sự cố | DL27 (`_MAT`) | Skill này là chủ |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc, ghi DL27; đọc DL05, DL06, DL08, DL16, DL30 | Connector Google Sheets | Đọc; ghi DL27 | Không có connector: dùng bản sao CSV HCNS chỉ; không có thì báo thiếu |
| Danh sách quyền | Connector Google Drive (search_files, get_file_permissions) | Chỉ đọc quyền | HCNS chép tay từ mục Chia sẻ |
| Rà quyền, hạn xoá, mốc giờ sự cố | `scripts/bao_ve_du_lieu.py` | Chạy mã | Làm tay theo quy tắc ở `ra-quyen.md`, `so-xu-ly.md`; ghi "chưa kiểm bằng script" |
| Tên tệp lộ tên người; thay tên bằng mã | `scripts/che_danh.py` | Chạy mã | Đọc lại bằng mắt |
| Word | `scripts/van_ban.py`, skill `docx` | Chạy mã | Đưa bản Markdown |

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Không rõ ai đã mở tệp:** coi như đã lộ; chặn và khoanh vùng trước, ghi "chưa xác định người xem"; hướng dẫn xem nhật ký Hoạt động.
- **Không rõ giờ phát hiện:** hỏi; không đoán, không lùi giờ. Ghi giờ HCNS báo cho Skill nếu chỉ có giờ đó, ghi rõ.
- **Thiếu danh sách quyền:** hướng dẫn lấy (`ra-quyen.md` mục 2); không kết luận "không có liên kết công khai".
- **Chưa có mẫu đồng ý:** nêu một dòng rủi ro, đề xuất khung theo `so-xu-ly.md` mục 3.
- **Tham số luật chưa tra:** không nêu hạn, nghĩa vụ theo trí nhớ; ghi "chưa tra", đề nghị `hr-kiem-phap-ly`.
- **Người đòi xoá dữ liệu còn phải giữ theo luật:** giải thích căn cứ (DL06), chỉ giữ phần bắt buộc.
- **Doanh nghiệp nhỏ có thể được miễn, hoãn nghĩa vụ:** chỉ kết luận theo DL05 › TS-DLCN-DANHGIA đã tra.

## 4. Tiêu chí hoàn thành
- Dữ liệu nào trong sổ cũng có mục đích và hạn xoá (hoặc "chưa rõ" kèm câu hỏi).
- Rà quyền: số liên kết công khai nêu rõ (mục tiêu 0); phát hiện mức CAO có việc, người, hạn.
- Sự cố: có giờ phát hiện, giờ chặn, hạn báo (hoặc "chưa tra"), người quyết và giờ phải quyết.
- Có dòng kết luận, mục "Không kiểm tra được", khối BÀN GIAO; tệp ở `_MAT`.

## 5. Tự kiểm
1. Đọc lại phiếu: không có họ tên, số tiền, CCCD, nội dung dữ liệu bị lộ (chạy `scripts/che_danh.py quet` trên bản Markdown).
2. Hạn, giờ khớp kết quả script.
3. Không có câu "đã xoá", "đã gỡ", "đã báo" khi chưa có bằng chứng.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Tra mạng xã hội, đời tư, theo dõi cá nhân | DỪNG HẲN | Từ chối, gợi cách hợp lệ | – |
| Xoá vĩnh viễn, gỡ quyền | – | Chỉ lập danh sách, hướng dẫn | HCNS (người phụ trách) |
| Báo cơ quan, báo người bị ảnh hưởng | – | Soạn sẵn, tính hạn | Người quyết theo DL01 › PN-NGUOIDUYET |
| Đưa dữ liệu người vào công cụ, phần mềm mới | NÊU MỘT DÒNG RỦI RO | Lập dòng sổ xử lý, soát đồng ý | Người quyết chấp nhận rủi ro |
| Ghi giờ lùi, ghi "đã báo" không bằng chứng | DỪNG HẲN | Từ chối | – |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
- Ghi kiểu chia sẻ sai hay gặp (liên kết công khai, gửi nhầm nhóm Zalo, tên tệp có tên người) để rà quý sau.
