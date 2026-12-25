# Tệp cấu hình đối soát – hr-doi-soat-luong

Mục lục: 1 Mẫu · 2 Ghép tên cột · 3 Viết công thức · 4 Khai nguồn · 5 Kỳ trước · 6 Lưu và dùng lại · 7 Pháp nhân, vấn đề thêm, đầu vào chưa khoá

## 1. Mẫu
```json
{
 "phap_nhan": "MAY",
 "ky": "2026-12",
 "bang_luong": {
  "tep": "BL_T12.xlsx", "trang": "TỔNG HỢP",
  "cot": {"ma_nv": "Mã NV", "luong_hd": "<tiêu đề cột lương thỏa thuận>", "cong_chuan": "<…>", "cong_tt": "<…>",
          "pc": "<…>", "ds_may": "<…>", "bhxh": "<…>", "thue": "<…>", "thuc_nhan": "<…>"},
  "cot_phap_nhan": "", "gia_tri_phap_nhan": {}
 },
 "cong_thuc": {
  "luong_cong": "luong_hd * cong_tt / cong_chuan",
  "thuc_nhan_tinh": "round(luong_cong + pc + ds_may - bhxh - thue)"
 },
 "so_sanh": {"thuc_nhan_tinh": "thuc_nhan"},
 "nguon": [
  {"khoan": "Doanh số máy", "truong": "ds_may", "tep": "DS_may_T12.xlsx", "trang": "", "cot_ma": "Mã NV", "cot_gia_tri": "<…>"}
 ],
 "ky_truoc": {"tep": "BL_T11.xlsx", "trang": "TỔNG HỢP"},
 "thanh_phan_chenh": {"Lương theo công": "luong_cong", "Phụ cấp": "pc", "Hoa hồng máy": "ds_may", "Bảo hiểm": "-bhxh", "Thuế": "-thue"},
 "nguong_bien_dong": 0.2,
 "truong_thuc_nhan": "thuc_nhan",
 "tu_khoa_phat": ["phạt"],
 "tinh_theo_nguon": true,
 "kiem_phap_nhan": {"tep": "PhapNhan_T12.csv", "trang": "", "cot_ma": "Mã", "cot_gia_tri": "Pháp nhân", "gia_tri": {"MAY": "Máy", "BAOBI": "Bao bì"}},
 "dau_vao_chua_khoa": [],
 "van_de_them": [],
 "ghi_chu": []
}
```
Đường dẫn tệp tính từ thư mục chứa tệp cấu hình. Công thức trong mẫu chỉ là ví dụ cách viết, không phải quy chế của công ty.

## 2. Ghép tên cột
- `cot`: tên trường (tự đặt, chữ không dấu) → tiêu đề cột đúng như trong bảng lương. Bắt buộc có `ma_nv`.
- Script tự tìm dòng tiêu đề có đủ các cột đã khai. Dòng "Tổng", "Cộng" không tính là người; script so dòng này với tổng các dòng và báo khi lệch.
- Khoản trừ nghi là phạt tiền: script soi sẵn mọi cột có chữ phạt, đi muộn, về sớm, vi phạm, kể cả cột chưa khai; `tu_khoa_phat` chỉ để thêm từ khác.
- Bảng có cả hai pháp nhân: khai `cot_phap_nhan` và giá trị tương ứng, ví dụ `{"MAY": "Máy"}`. Dòng của pháp nhân kia bị tách ra và báo.
- Bảng không có mã nhân sự: dừng, đề nghị người lập bảng thêm cột mã (DL12). Không ghép theo họ tên.

## 3. Viết công thức
- Mỗi dòng `cong_thuc` là một bước, dùng tên trường đã khai hoặc bước trước. Hàm được phép: `min`, `max`, `abs`, `round`, `neu(điều_kiện, a, b)`.
- Công thức lấy từ quy chế lương, quyết định lương đã ký, chính sách DL08 ĐÃ DUYỆT. Mục DL08 CHỜ DUYỆT hoặc XUNG ĐỘT (ví dụ ngưỡng KPI, hoa hồng) thì ghi rõ trong chat và hỏi HCNS dùng phương án nào; không tự chọn.
- Ngưỡng, tỷ lệ, mức trần là tham số: khai thành trường trong `cot` nếu bảng lương có cột đó, hoặc hỏi HCNS rồi ghi giá trị vào công thức kèm nguồn trong chat (mã DL08, DL05).
- `so_sanh`: cặp "trường tính lại" → "trường trong bảng". Ít nhất so thực nhận; nên so thêm từng khoản lớn.

## 4. Khai nguồn
- Mỗi khoản có chứng từ riêng (doanh số, hoa hồng, KPI, công, thưởng) khai một mục `nguon`: tệp, trang tính, cột mã, cột giá trị.
- Tệp nguồn phải là bản đã xác nhận (Kế toán xác nhận doanh số; quản lý ký KPI; bảng công ĐÃ KHOÁ).
- Khoản có tiền mà không có nguồn: để trống mục `nguon`; script không đối chiếu được, ghi vào "Không kiểm tra được" và VAN_DE.
- `tinh_theo_nguon: true`: khi tính lại, công, KPI, số người phụ thuộc và mọi khoản có khai nguồn lấy theo tệp nguồn. Mỗi người chênh thực nhận còn một dòng VAN_DE, số tiền tính bằng đồng, cột Phát hiện ghi đủ nguyên nhân (công 24 so với 22, KPI, ô gõ tay). Tổng đề nghị chi vì vậy là tổng theo nguồn đã khoá.

## 5. Kỳ trước
- Dùng bảng lương kỳ trước đã duyệt. Ngưỡng biến động `nguong_bien_dong` (tỷ lệ) do HCNS chọn; mặc định 0,2.
- Người mới, người nghỉ được liệt kê để đối chiếu quyết định tiếp nhận, nghỉ việc.
- Bỏ trống `cot` thì công cụ dùng đúng các cột của kỳ này. Bảng kỳ trước đặt tên cột khác thì khai lại đủ các trường, không chỉ mã và thực nhận.
- `thanh_phan_chenh`: tên thành phần → biểu thức, ưu tiên theo tên bước tính trong `cong_thuc` (khai theo cột kết quả trên bảng thì công cụ tự đổi sang bước tính lại, để chỗ gõ sai không bị đếm hai lần). Khoản trừ ghi dấu âm. Cộng mọi thành phần phải bằng thực nhận; thiếu thành phần nào thì công cụ ghi phần đó vào dòng "Chưa giải thích được".

## 6. Lưu và dùng lại
- Lưu tệp cấu hình cạnh tệp Excel kết quả trong `03_KET_QUA/_MAT/YYYY-MM/`, tên `…_CauHinhDoiSoat_T<MM-YYYY>.json`.
- Kỳ sau: dùng lại nếu cấu trúc bảng lương và quy chế không đổi; đổi gì ghi một dòng trong chat.

## 7. Pháp nhân, vấn đề thêm, đầu vào chưa khoá
- `kiem_phap_nhan`: dùng khi bảng lương không có cột pháp nhân. Lập tệp CSV chỉ hai cột mã và pháp nhân **tại kỳ lương đang soát**, lấy từ DL12. Dòng DL12 có ngày hiệu lực thì chọn theo kỳ; dòng XUNG ĐỘT thì ghi "chưa rõ". Công cụ tách tổng theo pháp nhân ở TONG_QUAN và báo người không thuộc bảng này; không tự bỏ ai khỏi bảng.
- `dau_vao_chua_khoa`: mỗi đầu vào chưa đủ trạng thái một câu, ví dụ "KPI T12 chưa đủ ba chữ ký". Có mục nào thì kết luận là CHƯA TRÌNH DUYỆT CHI.
- `van_de_them`: vấn đề Skill đọc ra từ hồ sơ mà công cụ không tính được. Mỗi mục có `muc` (CAO, TRUNG BÌNH, THẤP), `van_de`, `ma_nv`, `anh_huong` (đồng, bỏ trống nếu chưa tính), `phat_hien` kèm nguồn, `khuyen_nghi`.
- `ghi_chu`: câu cần nằm trong TONG_QUAN, ví dụ cách tính thuế HCNS đã xác nhận.
