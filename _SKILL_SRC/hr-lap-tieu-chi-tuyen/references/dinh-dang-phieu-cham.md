# Cấu trúc phiếu chấm cho scripts/kiem_phieu_cham.py

Chạy: `python scripts/kiem_phieu_cham.py phieu.json <ra.xlsx>`. Mã thoát 2 là còn lỗi.

```json
{
  "ma_vt": "VT32", "ten_vi_tri": "Thủ kho", "phap_nhan": "BAOBI",
  "trang_thai": "ĐỀ XUẤT – chờ duyệt", "nguoi_duyet": "Tổng Giám đốc (Bao bì)",
  "tieu_chi": [
    {"stt": 1, "ten": "Kinh nghiệm kho", "dau_hieu": "Thủ kho, nhân viên kho; thời gian; quy mô kho",
     "dai_diem": "20–25: thủ kho chính, từ 1 năm / 12–19: nhân viên kho hoặc dưới 1 năm / 0–11: chỉ bốc xếp",
     "toi_da": 25, "bang_chung": "Chức danh, thời gian, số mã hàng"}
  ],
  "ko": [{"ma": "KO2", "dieu_kien": "Từ 1 năm làm kho"}],
  "nguong": {"goi": 80, "can_nhac": 70, "du_phong": 60}
}
```

- `dai_diem`: các dải viết "a–b: mô tả", cách nhau bằng " / ", phủ kín 0..tối đa, không hở (dải sau bắt đầu bằng cuối dải trước + 1).
- `nguong`: lấy từ DL08 › CS-TUYEN-NGUONG-CV, không tự đặt.

## Dải điểm đạt và không đạt
| Đạt | Không đạt |
|---|---|
| "12–15: nêu tên phần mềm kho cụ thể và việc đã làm trên đó" | "12–15: thành thạo tin học" |
| "16–20: đã làm kế toán công nợ, có đối chiếu sao kê" | "Có kinh nghiệm, năng động: 20 điểm" |
| Điều kiện tối thiểu "Từ 1 năm làm kho" (xét riêng) | Tiêu chí "Kinh nghiệm từ 1 năm: 10 điểm" (số năm không cộng điểm) |
