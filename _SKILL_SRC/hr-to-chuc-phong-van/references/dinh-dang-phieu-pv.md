# Cấu trúc phiếu phỏng vấn cho scripts/tong_hop_pv.py

Chạy: `python scripts/tong_hop_pv.py phieu.json <ra.xlsx>`. Mã thoát 2 là còn lỗi (thiếu bằng chứng, lệch 2 bậc, thiếu năng lực).

```json
{
  "ma_uv": "UV-202612-01", "ma_vt": "VT32", "phap_nhan": "BAOBI",
  "trang_thai_quy_tac": "CHỜ DUYỆT – theo dự thảo, chưa duyệt",
  "diem_san": 59, "nguong_chot": 70,
  "nang_luc": [{"ma": "K1", "trong_so": 10, "muc_can": 3, "tinh_chat": "Lõi"}],
  "ko_ket_qua": {"KO1": "Không vi phạm", "KO2": "Không vi phạm", "KO3": "Không vi phạm"},
  "nguoi_cham": [
    {"vai": "HCNS", "muc": {"K1": 4}, "bang_chung": {"K1": "Kể 6 bước nhập hàng, có lập biên bản khi lệch"}}
  ],
  "muc_chot": {"K1": 4}
}
```

Lấy tham số từ DL11 (không tự đặt):
- `nang_luc`: DL11 › NANG_LUC (MA, TRONG_SO, MUC_CAN, TINH_CHAT) của MA_VT.
- `diem_san`: số đầu của khoảng điểm trong điều kiện "Cân nhắc" ở DL11 › KET_LUAN (ví dụ "điểm 59–69" → 59). Không thấy thì hỏi HCNS.
- `nguong_chot`: điểm tối thiểu trong điều kiện "Chốt" ở DL11 › KET_LUAN (ví dụ "điểm từ 70" → 70).
- `ko_ket_qua`: theo DL11 › KO_LOAI_CUOI; giá trị "Vi phạm" hoặc "Không vi phạm".
- `muc_chot`: chỉ điền khi hội đồng đã thống nhất bản chốt.

Script đề xuất kết luận:
| Điều kiện (trên bản chốt) | Đề xuất |
|---|---|
| Vi phạm KO; hoặc năng lực Ngưỡng loại dưới mức cần; hoặc từ 2 Lõi dưới mức cần; hoặc điểm dưới sàn | Loại |
| Không vi phạm, mọi Lõi đạt mức cần, điểm ≥ ngưỡng Chốt | Chốt |
| Điểm từ sàn đến dưới ngưỡng Chốt; hoặc ≥ ngưỡng Chốt nhưng 1 Lõi thấp hơn mức cần 1 bậc | Cân nhắc |
| Trường hợp quy tắc không nêu | Hội đồng quyết |
Năng lực "Đào tạo được" dưới mức cần không loại, ghi vào mục tiêu thử việc.
