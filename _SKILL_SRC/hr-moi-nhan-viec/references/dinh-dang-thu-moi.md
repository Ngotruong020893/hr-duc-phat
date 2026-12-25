# Cấu trúc thư mời cho scripts/kiem_thu_moi.py

Chạy: `python scripts/kiem_thu_moi.py thu_moi.json`. Mã thoát 2 là còn lỗi.

```json
{
  "ma_uv": "<mã đơn của bước phỏng vấn, như VT32-… hoặc UV-…>",
  "vi_tri": "<tên vị trí>", "phap_nhan": "MAY | BAOBI", "noi_lam": "<địa điểm>",
  "quan_ly_truc_tiep": "<chức danh>", "ngay_bat_dau": "YYYY-MM-DD", "so_ngay_thu_viec": 30,
  "luong_cong_viec": 0, "luong_thu_viec": 0, "phu_cap": "<theo duyệt>",
  "thoi_gio_lam_viec": "<theo DL08 hoặc HĐLĐ mẫu>", "loai_hd_du_kien": "<loại>", "han_tra_loi": "YYYY-MM-DD",
  "ty_le_luong_thu_viec_toi_thieu": null, "tran_thu_viec_ngay": null, "don_vi_tran": "ngày", "don_vi_thu_viec": "ngày",
  "thu_viec_toi_da_vi_tri": null, "thoi_han_hd_du_kien_thang": null, "hd_toi_thieu_de_thu_viec_thang": null,
  "lan_thu_viec_truoc_cung_viec": false,
  "khung_luong": [0, 0], "bang_chung_duyet_luong": "<đường dẫn tệp hoặc tin duyệt đã lưu>",
  "kpi_ghi_la_cam_ket": false
}
```

- `ma_uv`: chép đúng mã đơn trong danh sách gọi hoặc phiếu tổng hợp phỏng vấn. Tên người, tên tệp CV (như `cv_1`) không phải mã; script cảnh báo CHƯA NỐI MÃ.
- `ty_le_luong_thu_viec_toi_thieu`: DL05 › TS-THUVIEC-LUONG (ghi 85 hay 0,85 đều được). `tran_thu_viec_ngay`, `don_vi_tran`: DL05 › TS-THUVIEC-<trình độ>, cột GIA_TRI và DON_VI. Để `null` thì script báo không kết luận.
- `thu_viec_toi_da_vi_tri`: DL11 › VI_TRI › THU_VIEC_TOI_DA (số, cùng đơn vị). `hd_toi_thieu_de_thu_viec_thang`: DL05 › TS-THUVIEC-KHONGAPDUNG. `thoi_han_hd_du_kien_thang`: để `null` nếu HĐ không xác định thời hạn.
- `lan_thu_viec_truoc_cung_viec`: `true` khi DL16 › THU_VIEC đã có lần thử việc của người này cho cùng công việc.
- `khung_luong`: từ DL11 › VI_TRI › THU_NHAP_THANG_KHUNG (đổi "10–13 tr" thành [10000000, 13000000]).
- Số tiền ghi bằng số nguyên đồng. Tệp JSON chứa lương từng người: chỉ để trong phiên, không lưu vào thư mục chung.
