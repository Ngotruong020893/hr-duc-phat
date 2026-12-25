# Vận hành – hr-xu-ly-tai-nan

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Sổ vụ tai nạn, suýt tai nạn | DL25 › TAI_NAN (Skill này là chủ, M3) | Cột ở `references/ung-pho-va-ho-so.md` mục 8 |
| Người, pháp nhân, nơi làm | DL12 › NHAN_SU | Chỉ dòng người bị nạn |
| Huấn luyện, thiết bị, người phụ trách an toàn | DL26 › THE_VA_CHUNG_NHAN, THIET_BI_KIEM_DINH, NHOM_HUAN_LUYEN, NGUOI_PHU_TRACH | Đọc TRANG_THAI mỗi lần; không có dòng của người hoặc máy đó thì ghi "chưa có, cần tìm" |
| Hạn, nơi khai báo, mức tiền | DL05 › TS-TNLD-* | Lấy tại ngày xảy ra, không lấy tại hôm nay |
| Điều luật | DL06 › DK-ATVSLD-34, 35, 38, 39, 40; DK-ND39-*; DK-ND129-45 | Có dòng hết hiệu lực: đọc cột hiệu lực |
| Báo cáo định kỳ | DL05 › TS-TNLD-BAOCAO; DL07 › HAN-ATVSLD-* | Bàn giao `hr-nop-bao-cao` |
| Tuần làm việc, ngày nghỉ | DL08 › CS-GIOLAM; DL05 › TS-LE | Cho hạn tính theo ngày làm việc |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL05, DL06, DL12; đọc, ghi DL25 › TAI_NAN | Connector Google Sheets | Đọc; ghi một trang DL25 | Đưa dòng để HCNS dán, ghi "chưa ghi sổ" |
| Tra tham số theo ngày | `scripts/tham_so.py` | Chạy mã | Đọc tay dòng ĐÃ TRA, nêu mã, ngày tra |
| Bảng hạn, mức bồi thường, trợ cấp | `scripts/moc_tai_nan.py` (cần `scripts/ngay_lam_viec.py`) | Chạy mã | Tính tay, ghi "chưa kiểm bằng script" |
| Hồ sơ Word | `scripts/van_ban.py`, skill docx | Chạy mã | Đưa bản chữ |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK45 --muc M3`) | Chạy mã | Viết tay đúng khuôn |

Đang khẩn cấp: không chờ công cụ nào; trả lời bước 1 ngay.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Chỉ có tin "có người bị nạn":** đưa đủ bước 1, rồi hỏi một câu. Không đòi mã nhân sự, pháp nhân.
- **Chưa rõ nặng hay nhẹ:** tính hạn theo mức nhẹ (ngắn hơn) cho điều tra, theo mức nặng cho việc báo người quyết; có kết luận viện thì tính lại.
- **Lời kể khác nhau:** ghi cả hai, ai kể; không chọn.
- **Chưa rõ có phải tai nạn lao động:** làm đủ thủ tục như có, đoàn điều tra kết luận.
- **Ngày xảy ra gần mốc đổi luật:** tra tham số theo đúng ngày xảy ra, nêu mốc đổi.
- **Chưa có tỷ lệ suy giảm:** đưa công thức và mức tối thiểu theo bậc, không đưa con số cuối.

## 4. Tiêu chí hoàn thành
- Bước đầu tiên là cứu người; mỗi bước có người và hạn.
- Vụ được ghi nhận trong 24 giờ; hạn khai báo, điều tra, công bố có ngày cụ thể.
- Bảng tiền đủ bảy khoản, mỗi khoản có căn cứ hoặc ghi "chờ tra".
- Có việc sửa nguyên nhân, người làm, hạn.

## 5. Tự kiểm
1. Câu trả lời lúc khẩn không có yêu cầu giấy tờ ở ba dòng đầu.
2. Không có từ quy lỗi trước kết luận điều tra.
3. Hạn và mức tiền khớp DL05 tại ngày xảy ra.
4. Không có họ tên, chẩn đoán, số lương trong chat nhóm hoặc tên tệp.
5. Tệp có số lương, thương tật nằm trong `_MAT`.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Ghi sai loại, sai ngày, giấu vụ, ép ký cam kết không khiếu nại | DỪNG HẲN | Từ chối, đưa việc đúng phải làm hôm nay | – |
| Xoá, dọn hiện trường vụ nặng trước khi được phép | DỪNG HẲN | Nêu cách giữ hiện trường | – |
| Vụ phải khai báo | Báo ngay | Đưa nội dung khai báo, số hạn | Giám đốc (Máy), Tổng Giám đốc (Bao bì) |
| Mức bồi thường, dừng công trường | – | Trình mức tối thiểu và lý do | Giám đốc, Tổng Giám đốc |
| Tham số hết hiệu lực hoặc chưa có | Dừng phần đó | Chuyển `hr-kiem-phap-ly` | HCNS |
| Vụ chết người, có tranh chấp | – | Đề xuất thuê luật sư | Giám đốc, Tổng Giám đốc |

## 7. Phản hồi và bài học
- Ghi nguyên nhân gốc, biện pháp đã làm, biện pháp nào không có tác dụng; không ghi người.
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
