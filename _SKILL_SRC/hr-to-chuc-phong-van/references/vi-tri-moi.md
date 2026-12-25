# Vị trí mới chưa có câu hỏi, năng lực trong DL11

Quản lý nhân sự chốt 23/12/2026: Skill này tự soạn; bản soạn là NHÁP, duyệt xong mới dùng. Số năng lực, nhóm, thang chấm, tính chất và quy tắc kết luận đọc ở DL11 › QUY_TAC_CHUNG mỗi lần, không lấy số từ trí nhớ.

## 1. Cần có trước khi soạn
| Đầu vào | Kiểm |
|---|---|
| JD, hoặc nhiệm vụ chính và kết quả cần đạt do HCNS, trưởng bộ phận nêu | Không có cả hai thì dừng, hỏi một lần, đề nghị `hr-xay-jd` |
| Pháp nhân, nơi làm, người quản lý trực tiếp | Thiếu thì hỏi |
| DL11 › VI_TRI | Có vị trí trùng hoặc rất gần thì nêu mã, hỏi dùng lại hay soạn mới |

## 2. Cách soạn
1. Rút năng lực từ nhiệm vụ trong JD, xếp nhóm Kiến thức, Kỹ năng, Thái độ, đủ số lượng theo QUY_TAC_CHUNG. Mỗi năng lực ghi nhiệm vụ làm căn cứ. Năng lực lấy của vị trí khác thì ghi “theo <MA_VT>”.
2. Đề xuất trọng số (cộng đúng 100), mức cần, tính chất (Lõi, Ngưỡng loại, Đào tạo được, Thường). Mọi con số ghi ĐỀ XUẤT.
3. Soạn câu sơ vấn, câu bắt buộc, câu chọn hỏi. Mỗi năng lực có ít nhất hai câu, hỏi việc đã làm hoặc tình huống thường gặp của vị trí; câu bắt buộc kèm dấu hiệu tốt, dấu hiệu kém, câu đào sâu (`references/hop-thong-nhat.md` mục 3).
4. Điều kiện loại cuối: chỉ đề xuất điều có trong yêu cầu bắt buộc của JD. Điểm sàn của vị trí để trống, ghi “chờ người duyệt”.
5. Làm tiếp bước 3–6 của SKILL.md (câu đào sâu theo ứng viên, kiểm phủ, `scripts/tu_cam.py`, phân vai, xuất Word). Chưa có ứng viên thì bỏ phần câu theo ứng viên.

## 3. Trình duyệt
- Dòng đầu tệp Word và dòng đầu câu trả lời: “BẢN NHÁP cho vị trí mới, chưa duyệt, chưa dùng để phỏng vấn”.
- Nêu riêng những điều cần duyệt: danh sách năng lực và tính chất; trọng số, mức cần; điều kiện loại, điểm sàn. Trưởng bộ phận nên đọc trước.
- Người duyệt: DL01 › PN-NGUOIDUYET của đúng pháp nhân.
- Duyệt xong: soạn sẵn dòng cho DL11 › NANG_LUC, SO_VAN, PHONG_VAN, KO_LOAI_CUOI, KET_LUAN để HCNS ghi; Skill này không tự ghi DL11.
- Đã phỏng vấn khi chưa duyệt: nêu một dòng rủi ro, giữ ghi chép, chưa tổng hợp điểm và chưa đề xuất Chốt, Loại cho tới khi có bản duyệt.
