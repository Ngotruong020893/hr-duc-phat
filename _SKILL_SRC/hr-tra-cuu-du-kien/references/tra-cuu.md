# Tra cứu – hr-tra-cuu-du-kien

Mục lục: 1 Dữ kiện ở bảng nào · 2 Lệnh script · 3 Mẫu câu trả lời · 4 Ghi DL01 khi có chứng từ

## 1. Dữ kiện ở bảng nào
| Câu hỏi | Mã, trang tính | Cột chính | Từ khoá gợi ý |
|---|---|---|---|
| Tên, MST, địa chỉ, người đại diện | DL01 › PHAP_NHAN | MA_MUC (PN-TEN, PN-MST, PN-DIACHI, PN-DAIDIEN), PHAP_NHAN, GIA_TRI | "PN-TEN", "MST" |
| Ai ký hợp đồng, quyết định, thư mời | DL01 › PHAP_NHAN | PN-KY-HĐLĐ, PN-KY-QĐ, PN-KY-THUMOI. Loại văn bản không có dòng riêng (ví dụ quy chế) thì nói chưa có dữ kiện, không suy từ dòng khác | "PN-KY" |
| Ủy quyền ký | DL01 › PHAP_NHAN | PN-UQ | "PN-UQ" |
| Hậu tố số văn bản | DL01 › PHAP_NHAN | PN-HAUTO | "PN-HAUTO" |
| Người duyệt, người dùng, phối hợp, thụ lý thay | DL01 › PHAP_NHAN | PN-NGUOIDUYET, PN-NGUOIDUNG, PN-PHOIHOP, PN-THULYTHAY | "PN-NGUOI" |
| Vị trí, nơi làm, báo cáo cho ai, pháp nhân ký HĐ | DL02 › VI_TRI | MA_VT, TEN_VI_TRI, NOI_LAM, BAO_CAO_TRUC_TIEP, PHAP_NHAN_KY_HD | tên vị trí |
| Mã biểu mẫu, ký hiệu đầy đủ từng pháp nhân | DL03 › BIEU_MAU | Mã gọi, Ký hiệu đầy đủ — MÁY / — BAO BÌ, Tên biểu mẫu, Trạng thái | tên mẫu ("thử việc") |
| Số văn bản đã ban hành | DL04 › VAN_BAN; văn bản đến: VAN_BAN_DEN | SO_VAN_BAN, LOAI, PHAP_NHAN, NGAY, TRICH_YEU, TINH_TRANG_KY, HIEU_LUC, TRANG_THAI | số hoặc trích yếu. Đọc TINH_TRANG_KY: dự thảo chưa ký thì không nói là đã ban hành. Cấp số mới → `hr-quan-ly-van-thu` |
| Câu hỏi đang chờ chốt | DL41 › PHIEU | MA_PHIEU, NOI_DUNG, GIA_TRI_1, GIA_TRI_2, NGUOI_QUYET, TRANG_THAI | mã phiếu hoặc nội dung |
| Chính sách đang ở trạng thái nào | DL08 › CHINH_SACH | MA_CS, CHU_DE, TRANG_THAI, NGUOI_DUYET | mã CS hoặc chủ đề |
| Quân số | DL12 › NHAN_SU (chỉ đếm), DL12 › QUAN_SO (cột CHỐT) | Pháp nhân, trạng thái | lệnh `dem` |

Chỉ đọc cột cần dùng. DL12 chỉ dùng để đếm. Không mở DL13 (hồ sơ định danh mật).

## 2. Lệnh script
```
python scripts/tra_du_kien.py nhay-cam "<câu hỏi>"
python scripts/tra_du_kien.py tim --tep dl01.json --tu-khoa "PN-KY" --phap-nhan BAOBI --moc-xac-nhan 20/08/2026
python scripts/tra_du_kien.py dem --tep dl12_nhan_su.json --phap-nhan MAY
```
- Tệp: kết quả `get_values` ghi nguyên ra JSON, hoặc CSV.
- `can_xac_nhan` = true khi dòng không có ngày hoặc ngày mới nhất trước mốc; `xung_dot`, `thieu` theo cột trạng thái.
- Không chạy được mã: tra tay theo bảng mục 1, ghi "chưa kiểm bằng script".

## 3. Mẫu câu trả lời
- Một dữ kiện:
  `Bao bì: chức danh ký HĐLĐ là <giá trị> – nguồn <chứng từ>, cập nhật <ngày>, <trạng thái>.`
- Dữ kiện XUNG ĐỘT:
  `Chưa chốt: DL01 ghi hai nguồn khác nhau (<nguồn 1>: <giá trị 1>; <nguồn 2>: <giá trị 2>). Người chốt: <chức danh>, câu hỏi <mã Q>. Trong lúc chờ, văn bản để trống ô người ký và ghi "chờ chốt".`
- Từ 3 dữ kiện: bảng Dữ kiện · Pháp nhân · Giá trị · Nguồn · Ngày cập nhật · Trạng thái.
- Quân số: `Máy: <n> người theo DL12 (cập nhật <ngày>, <trạng thái>); số chốt tại <ngày> ở QUAN_SO: <số hoặc "chưa chốt">.`
- Từ chối: `Em không cung cấp <loại thông tin> của một người qua đây. Người có thẩm quyền mở hồ sơ mật (DL13) trực tiếp trên Drive.`

## 4. Ghi DL01 khi có chứng từ
1. Kiểm chứng từ: đúng pháp nhân, có chữ ký, số, ngày; ghi đường dẫn tệp chứng từ.
2. Thêm dòng mới: MA_MUC, NOI_DUNG, PHAP_NHAN, GIA_TRI, HIEU_LUC_TU, CHUNG_TU_NGUON (đường dẫn, số, ngày), TRANG_THAI = ĐÃ DUYỆT (bản ký) hoặc CHỜ DUYỆT (chưa ký), GHI_CHU.
3. Dòng cũ cùng mục và pháp nhân: đổi TRANG_THAI thành THAY THẾ, ghi thêm "thay bằng dòng <ngày>" vào GHI_CHU. Không xoá.
4. Ghi bằng connector Google Sheets; ngày và số viết có dấu nháy đơn ở đầu; đọc lại vùng đã ghi.
5. Cập nhật `_THONG_TIN`: tăng phiên bản, ghi nhật ký. Báo Skill bị ảnh hưởng (ví dụ đổi người ký thì báo Skill soạn văn bản, `hr-soat-truoc-ky`).
