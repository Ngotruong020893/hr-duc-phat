# Rà quyền chia sẻ theo quý – hr-bao-ve-du-lieu

Mục lục: 1 Phạm vi · 2 Lấy danh sách quyền · 3 Chạy script · 4 Phiếu rà quyền · 5 Sau khi gỡ

## 1. Phạm vi
Mỗi quý (và khi có người nghỉ, đổi việc): thư mục `Quản Lý Nhân Sự` trên Drive, nhất là `Bộ Não HR/01_DU_LIEU_CHUAN/_MAT`, `03_KET_QUA/_MAT`, thư mục CV ứng viên. Rà theo sự kiện (một người vào, nghỉ) là việc của `hr-quan-ly-tai-san`; Skill này rà định kỳ toàn bộ (SKILL-ARCHITECTURE R12).

## 2. Lấy danh sách quyền
- **Trên claude.ai có connector Google Drive:** tìm tệp trong thư mục (search_files với `'<id thư mục>' in ancestors`), đọc quyền từng tệp (get_file_permissions); chỉ đọc tên tệp, thư mục và quyền, không mở nội dung. Ghi thành CSV theo cột ở mục 3.
- **Không có connector:** HCNS mở từng thư mục › Chia sẻ, chụp màn hình hoặc chép danh sách người; Skill nhập thành CSV. Thư mục lớn thì rà `_MAT` trước.
- Danh sách người được xem thư mục mật: HCNS đưa (mặc định chỉ chủ thư mục; DATA-REGISTRY mục 2.2). Người đã nghỉ, đổi việc: DL30 (sheet quyền), DL12.

## 3. Chạy script
CSV một dòng một quyền: `tep, thu_muc, muc_bao_mat, loai_quyen, nguoi, vai_tro`. `loai_quyen`: user, group, domain, anyone (anyone = liên kết công khai). `muc_bao_mat` để trống thì thư mục có `_MAT` được tính là M3.
```
python scripts/bao_ve_du_lieu.py ra-quyen quyen.csv --chu <email HCNS> --duoc-phep <email,...> --da-nghi <email,...> --mien <tên miền công ty> --ra <phiếu.xlsx>
```
Script xếp mức: CAO (liên kết công khai; người ngoài danh sách được xem tệp M3; người đã nghỉ còn quyền; chia sẻ cả tên miền với M3), TRUNG BÌNH (người ngoài tên miền với M2, M3; tên tệp có họ tên), THẤP (quyền sửa thừa, tệp chưa xếp mức). Công ty chưa có tên miền riêng (dùng Gmail cá nhân) thì bỏ `--mien` và đối chiếu từng email với HCNS.

## 4. Phiếu rà quyền (Excel từ script + tóm tắt Word)
Tóm tắt: kỳ, phạm vi đã rà (số thư mục, tệp, quyền), số phát hiện theo mức, số liên kết công khai (mục tiêu 0), việc phải làm theo thứ tự, người làm (HCNS), hạn (mức CAO: trong ngày). Ghi DL27 › RA_QUYEN.

## 5. Sau khi gỡ
HCNS gỡ quyền, chụp mục Chia sẻ sau khi gỡ; Skill ghi NGAY_GO, BANG_CHUNG. Không ghi "đã gỡ" khi chưa có bằng chứng. Người đã nghỉ còn quyền → báo `hr-quan-ly-tai-san` để rà lại quy trình thu hồi.
