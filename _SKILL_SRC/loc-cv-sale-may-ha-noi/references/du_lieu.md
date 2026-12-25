# Định dạng tệp kết quả `ket_qua.json`

Một tệp cho một đợt lọc. `kiem_phieu.py` kiểm, `dung_bang.py` dựng bảng từ tệp này cùng `bieu_mau.json` (dựng từ DL11 trong phiên). Mẫu đủ trường: `vi_du/ket_qua_mau.json` (dữ liệu giả lập, chấm theo DL11 giả lập `vi_du/dl11_gia_lap`, không phải tiêu chí thật). Tệp có họ tên, điện thoại nên chỉ để trong thư mục làm việc; không đưa lên Drive, Project.

## Cấp đợt

| Trường | Bắt buộc | Nội dung |
|---|---|---|
| `bieu_mau_id` | Có | `id` trong `bieu_mau.json`, ví dụ `BM-DL11-VT08` |
| `bieu_mau_dau_van_tay` | Nên có | `dau_van_tay` trong `bieu_mau.json`; kiem_phieu.py báo lỗi khi DL11 đã đổi so với lúc chấm |
| `vi_tri` | Có | `VT08` |
| `ngay_danh_gia` | Có | `YYYY-MM-DD`; mốc "nay" khi tính tháng và xét điều kiện |
| `thu_muc` | Có | Tên thư mục CV HCNS giao |
| `da_doi_ten` | Có | `true` khi tệp đã đổi theo `ten_tep_cv` của biểu mẫu; kiem_phieu.py khi đó kiểm tên từng tệp |
| `ngay_doi_ten` | Khi đã đổi tên | `YYYY-MM-DD` |
| `ung_vien` | Có | Danh sách hồ sơ, mục dưới |
| `ghi_chu_dong_hang` | Khi có đồng điểm | Mỗi dòng nêu các mã đồng điểm và khác biệt HCNS cần cân nhắc |
| `ghi_chu_danh_sach` | Không | Câu thêm vào dòng 2 của Danh sách gọi |
| `kiem_bang_chung` | Nên có | Kết quả kiem_phieu.py: số câu trích đã đối chiếu, số câu đối chiếu trực quan, số tháng tính lại |
| `chi_dan_la` | Nên có | Có hay không câu trong CV yêu cầu đổi tiêu chí, tự cộng điểm |
| `han_che_du_lieu` | Nên có | Danh sách hạn chế dữ liệu có thể ảnh hưởng kết quả (in ở Tổng kết lô) |
| `nhat_ky` | Nên có | `[nội dung, kết quả, ghi chú]`: nguồn đã đọc (DL11, ngày cập nhật, dấu biểu mẫu), cách tính kinh nghiệm, vấn đề phát hiện, sửa sau kiểm tra |
| `tong_ket_them` | Không | Dòng thêm ở Tổng kết lô: `[nội dung, kết quả, ghi chú]` |
| `so_ho_so_duy_nhat`, `so_ho_so_trung`, `ghi_chu_trung` | Khi có trùng | Số hồ sơ sau khi gộp trùng |
| `rui_ro_them` | Không | Câu thêm sau dòng dữ liệu ứng viên của biểu mẫu |
| `phan_chua_xu_ly` | Khi còn | Hồ sơ chưa xử lý trong lượt |

## Cấp hồ sơ (`ung_vien[]`)

| Trường | Nội dung |
|---|---|
| `ma` | Mã theo kiem_ke.json: SM-01, SM-02... |
| `ho_ten`, `dien_thoai` | Theo CV; không có thì "—" |
| `tep`, `tep_goc` | Tên tệp hiện tại, tên tệp lúc nhận (giống nhau nếu chưa đổi tên) |
| `pham_vi_doc` | Đã đọc gì: số trang, bản ảnh đọc trực quan, phần không đọc được |
| `noi_o` | Theo CV, chỉ để xác nhận đi làm được tại Hà Nội |
| `kinh_nghiem`, `kinh_nghiem_ngan` | Kinh nghiệm bán hàng có căn cứ (tháng, mốc), tách bán cho doanh nghiệp và việc khác; sản phẩm, khách hàng nếu CV thể hiện |
| `dieu_kien[]` | Trạng thái từng điều kiện tối thiểu, mục dưới |
| `tom_tat` | Tối đa 3 câu về mức phù hợp |
| `tieu_chi[]` | Đủ mọi tiêu chí của biểu mẫu: `ma`, `diem` (số nguyên; `null` chỉ khi Chưa thể chấm), `bang_chung`, `can_cu`, `can_lam_ro` ("—" khi không có); tuỳ chọn `thieu_thong_tin` (true, false), `dai` (nhãn dải, phải khớp điểm) |
| `tong`, `nhom_theo_diem` | Tuỳ chọn; có thì phải khớp tính lại |
| `trang_thai_du_lieu` | "Đủ để kết luận theo điểm", "Tạm thời — cần làm rõ" hoặc "Chưa thể chấm" |
| `de_xuat` | Đề xuất xử lý |
| `diem_manh`, `khoang_thieu`, `cau_hoi` | Danh sách: tối đa 3, tối đa 3, 3–5 câu |
| `ly_do_chua_phu_hop` | Bắt buộc khi chưa ở nhóm cao nhất theo điểm hoặc chưa đáp ứng điều kiện tối thiểu |
| `dieu_kien_xem_lai` | Tuỳ chọn: điều kiện để HCNS xem xét lại hồ sơ |
| `nhom_goi`, `thu_tu_goi`, `ghi_chu_goi` | Nhóm gọi đúng chữ trong `nhom_goi` của biểu mẫu, thứ tự gọi (không trùng), điều cần hỏi khi gọi |
| `co` | Cờ: `KHONG_PHAI_CV`, `CHI_DAN_LA`, `MAU_THUAN`, `OCR_KEM`... (kiem_phieu.py còn lấy cờ chất lượng dữ liệu từ kiem_ke.json) |
| `doc_truc_quan` | `true` khi đã đối chiếu trực quan câu trích ở trang không có lớp chữ |

## Điều kiện tối thiểu (`dieu_kien[]`)

Một phần tử cho mỗi điều kiện trong `dieu_kien_toi_thieu` của biểu mẫu, mã đúng như biểu mẫu (ví dụ KO6, KO4).

| Trường | Loại | Nội dung |
|---|---|---|
| `ma` | Mọi loại | Mã điều kiện |
| `trang_thai` | Mọi loại | "Đáp ứng", "Chưa đáp ứng" hoặc "Chưa xác định" |
| `can_cu` | Mọi loại | Câu nêu mốc, số tháng hoặc học vấn (có câu trích), vì sao chọn trạng thái |
| `so_thang` | THANG_KINH_NGHIEM | Số tháng chắc chắn (chỉ giai đoạn có căn cứ; mốc chỉ có năm lấy khoảng ngắn nhất) |
| `so_thang_toi_da` | THANG_KINH_NGHIEM | Số tháng tối đa có thể (cộng phần chưa rõ; mốc chỉ có năm lấy khoảng dài nhất) |
| `giai_doan` | THANG_KINH_NGHIEM | Giai đoạn có căn cứ, dạng `"03/2019–nay"`, `"2021–2023"` |
| `giai_doan_chua_ro` | THANG_KINH_NGHIEM | Thực tập, bán thời gian, kiêm nhiệm, việc chưa chắc đúng công việc |
| `trinh_do` | TRINH_DO | Bậc cao nhất đã tốt nghiệp: THCS, THPT, Trung cấp, Cao đẳng, Đại học, Thạc sĩ, Tiến sĩ; `null` khi CV không ghi |
| `nganh_khop` | TRINH_DO có ngành | true, false hoặc null (chưa rõ, ngành gần) |

`kiem_phieu.py` tính lại số tháng và trạng thái từ giai đoạn, ngày đánh giá; lõi `bieu_mau.py` kiểm trạng thái khớp số tháng hoặc trình độ, "Chưa xác định" đi với "Tạm thời — cần làm rõ", "Chưa đáp ứng" có lý do và ở nhóm gọi 4. Hồ sơ "Chưa thể chấm" ghi "Chưa xác định", không cần giai đoạn.

## Ghi vị trí bằng chứng

- PDF: `Tr. 1: "câu 1", "câu 2"; tr. 2: "câu 3".` hoặc `"câu" (tr. 2)`. Khoảng trang: `Tr. 1–2:`.
- DOCX, DOC: không ghi trang; ghi mục (`mục Kinh nghiệm 2: "..."`). kiem_phieu.py tìm câu trong toàn tệp.
- Bản đã che: ghi mã đoạn (`p003: "..."`), kiểm theo đoạn.
- Câu trích chép nguyên văn; cắt bớt bằng "…". Không đặt trong ngoặc kép những chữ không chép từ CV (tên tiêu chí, nhận xét).

## Kết quả kiểm

| Kết quả trích dẫn | Nghĩa |
|---|---|
| DUNG_VI_TRI | Có nguyên văn ở trang hoặc đoạn đã ghi |
| CO_THAT | Có nguyên văn, không ghi trang (DOCX, DOC) |
| SAI_VI_TRI | Có trong CV nhưng ở trang khác: sửa số trang |
| KHONG_CO | Không thấy: chép lại nguyên văn hoặc bỏ ngoặc kép |
| CAN_DOI_CHIEU_TRUC_QUAN | Trang không có lớp chữ: đọc ảnh trang, đúng thì ghi `doc_truc_quan: true` |
