# Quét hạn – hr-quet-han

Mục lục: 1 Lệnh script · 2 Mốc DL07 đọc được · 3 Vai trò gợi ý người làm · 4 Mức và thứ tự · 5 Mẫu câu trả lời · 6 Module ngày làm việc

## 1. Lệnh script
```
python scripts/quet_han.py --hom-nay dd/mm/yyyy --cua-so 30 [--phap-nhan MAY|BAOBI] \
  --dl07 dl07.json --dl33 dl33.json --thu-viec dl16_thu_viec.json --thu-moi dl16_thu_moi.json \
  --xoa-cv dl16_xoa_cv.json --dl14 dl14.json --nghi-viec dl25_nghi_viec.json \
  --so-khac dl24_nhom_dai_dien.json,dl26_the_va_chung_nhan.json,dl31_dich_vu.json [--day-du] \
  [--tuan-lam T2-T6|T2-T7] [--ngay-nghi "dd/mm/yyyy; dd/mm/yyyy"] [--ky-moi-ngay <số ngày>] [--excel ket_qua.xlsx]
```
- Tệp: kết quả `get_values` ghi nguyên ra JSON, hoặc CSV, XLSX. Sổ không có thì bỏ tham số; script ghi "không có sổ". Sổ có mà chưa có dòng nào: script ghi "sổ trống", tức là chưa quét được.
- `--so-khac`: các trang có cột hạn, cách nhau dấu phẩy: DL24 › NHOM_DAI_DIEN, DOI_THOAI; DL25 › TAI_NAN, KHIEU_NAI, KY_LUAT, DAC_THU; DL26 › THE_VA_CHUNG_NHAN, KHAM_SUC_KHOE, THIET_BI_KIEM_DINH; DL27 › YEU_CAU, SU_CO, XOA; DL31 › DICH_VU. Ngày trong sổ DL31 có thể đã cũ: ghi "xác nhận đã gia hạn chưa", không ghi "đã mất dịch vụ".
- `--tuan-lam`: chỉ truyền khi DL08 › CS-GIOLAM đã duyệt hoặc HCNS trả lời; không thì bỏ trống.
- `--ngay-nghi`: lấy từ DL05 › TS-LE-NGAY-<năm> (ĐÃ TRA) và DL08 › CS-TET-<năm> (ĐÃ DUYỆT). Không có thì bỏ trống.
- `--ky-moi-ngay`: số ngày ở DL05 › TS-HD-KYLAI, chỉ dùng dòng ĐÃ TRA. Script tính hạn ký mới cho hợp đồng xác định thời hạn đã hết hạn mà chưa thấy hợp đồng sau. Chưa có dòng này thì bỏ trống, không tự nhập số.
- Kết quả JSON: `dong_dau`, `dong` (mỗi hạn), `nhom` (số hạn mỗi nhóm, hoặc "không có sổ", "sổ trống", "không có hạn trong cửa sổ"), `can_xac_nhan` (tối đa 5; `--day-du` in hết), `chua_co_nguoi`, `canh_bao`, và năm nhóm hợp đồng `hop_dong_can_ky_moi`, `hop_dong_chua_ro_han`, `khong_xac_dinh_thoi_han_cho_xac_nhan`, `hop_dong_nguoi_da_nghi`, `hop_dong_trung_thoi_gian`.

## 2. Mốc DL07 đọc được
| Cách ghi trong cột MOC | Hiểu là |
|---|---|
| "Ngày 07" | Ngày 07 mỗi tháng |
| "Ngày 01–02" | Hạn là ngày cuối của khoảng (ngày 02) |
| "Ngày 20–25 tháng sau" | Ngày 25 mỗi tháng (cho kỳ của tháng trước) |
| "Ngày 12 tháng 1, 4, 7, 10" | Ngày 12 của các tháng đã liệt kê |
| "Trước dd/mm/yyyy" | Hạn một lần |
| "... trùng ngày nghỉ thì ... liền trước" | Lùi về ngày làm việc liền trước (cần tuần làm việc) |
Mốc ghi khác các cách trên: script bỏ qua, Skill đọc tay và ghi vào câu cần xác nhận.

## 3. Vai trò gợi ý người làm
| Loại việc | Gợi ý (HCNS quyết) |
|---|---|
| Lịch lương, KPI, BHXH, thuế, báo cáo Giám đốc | HCNS; số liệu kinh doanh: Kế toán xác nhận |
| Thử việc | Quản lý trực tiếp đánh giá; HCNS thông báo |
| Thư mời, xoá CV | HCNS |
| Hợp đồng hết hạn | HCNS soạn; người ký theo DL01 |
| Báo cáo nhà nước, an toàn | HCNS lập; người ký theo DL01; Kế toán nộp trên Cổng Dịch vụ công khi được giao |

## 4. Mức và thứ tự
| Mức | Còn (ngày lịch) |
|---|---|
| QUÁ HẠN | < 0 |
| KHẨN | 0–3 |
| SẮP | 4–14 |
| THEO DÕI | 15 đến hết cửa sổ |
"Làm trước" là hợp đồng còn kịp hạn ký mới; không có thì là dòng đầu sau khi xếp mức rồi số ngày còn. Hai dòng cùng mức: ưu tiên việc có tiền hoặc hạn luật định.

## 5. Mẫu câu trả lời
```
1 việc quá hạn, 2 việc khẩn; làm trước: <việc> (quét 18/12/2026, 30 ngày tới, cả hai pháp nhân).

| Mức | Việc | Pháp nhân | Hạn | Còn | Người làm | Trễ thì sao | Bước kế |
...
Nhóm đã quét: Lịch định kỳ DL07 (n) · Việc tồn DL33 (n) · Thử việc DL16 (sổ trống, chưa quét được) · Hợp đồng DL14 (n; <x> chưa rõ hạn, <y> của người đã nghỉ, <z> trùng thời gian) · Dịch vụ DL31 (n)
Cần xác nhận (tối đa 5): ...
Không kiểm tra được: tuần làm việc chưa chốt (CS-GIOLAM chưa ĐÃ DUYỆT); ngày lễ chưa tra; hạn luật định theo DL07 chưa tra.
```

## 6. Module ngày làm việc
`scripts/ngay_lam_viec.py` (Skill này là chủ; Skill 19, 22, 23, 38–41, 45 dùng):
```
python scripts/ngay_lam_viec.py lien-truoc --ngay 10/01/2027 --tuan-lam T2-T6 --ngay-nghi "<ngày nghỉ>"
python scripts/ngay_lam_viec.py cong --ngay 31/12/2026 --n 5 --tuan-lam T2-T6 --ngay-nghi "<ngày nghỉ>"
python scripts/ngay_lam_viec.py dem --ngay 31/12/2026 --den 08/01/2027 --tuan-lam T2-T6
```
Thiếu ngày nghỉ thì kết quả có cảnh báo "chưa trừ ngày lễ".
