# Cấu trúc JD cho scripts/kiem_jd.py

Chạy: `python scripts/kiem_jd.py jd.json`. Mã thoát 2 là còn lỗi.

```json
{
  "vi_tri": "<tên>", "ma_vt": "<nếu có>", "phap_nhan": "MAY | BAOBI", "noi_lam": "<địa điểm>",
  "quan_ly_truc_tiep": "<chức danh>",
  "nhiem_vu": [
    {"ten": "<nhóm nhiệm vụ>", "mo_ta": "<các việc>", "ket_qua": "<kết quả đo được>", "ty_trong": 25,
     "ty_trong_can_xac_nhan": true}
  ],
  "quyen_han": ["<được tự quyết>"], "quan_he": ["<làm việc với>"],
  "nang_luc": ["<kiến thức, kỹ năng, thái độ>"],
  "vi_tri_khac": [{"vi_tri": "<tên>", "nhiem_vu": ["<việc>"]}]
}
```

Năng lực (mục D) – bổ sung 18/12/2026, tham khảo bộ skill công khai trên GitHub:
- Chỉ ghi bằng cấp khi công việc thật sự cần hoặc văn bản pháp luật bắt buộc (nêu căn cứ để `hr-kiem-phap-ly` kiểm); còn lại ghi "hoặc kinh nghiệm tương đương".
- Năng lực bắt buộc nên gọn (khoảng bốn đến năm mục); phần còn lại ghi "là lợi thế".
- Mỗi nhiệm vụ viết dạng "động từ + việc + kết quả đo được".

| Kết quả đạt | Kết quả không đạt |
|---|---|
| "Kiểm kê hằng tháng, chênh lệch tồn trong mức cho phép, có biên bản kiểm kê" | "Chịu trách nhiệm về kho" |
| "100% phiếu nhập ghi sổ trong ngày" | "Hoàn thành tốt việc được giao" |
| "Báo cáo công nợ quá hạn gửi Giám đốc trước ngày 05 hằng tháng" | "Theo dõi công nợ" |
