# Cấu hình đợt lọc

Mục lục: 1 Khi nào dựng · 2 Lệnh · 3 Ánh xạ từ DL11 · 4 Trường của cấu hình · 5 Đơn vị và chi nhánh · 6 Phiên bản và đổi tiêu chí

## 1. Khi nào dựng
Mỗi đợt tuyển (một vị trí, một đơn vị) có một cấu hình. Dựng lại mỗi lần chạy từ DL11 để luôn dùng bản mới nhất; so phiên bản với lần trước (mục 6). Không đặt tiêu chí, trọng số, ngưỡng bằng tay. Thiếu tiêu chí đã duyệt thì chuyển `hr-lap-tieu-chi-tuyen` lập dự thảo từ JD; Skill này không chấm CV thật theo dự thảo.

## 2. Lệnh
1. Tra `00_MUC_LUC`, mở DL11 và DL08 bằng connector Google Sheets, chỉ đọc các dòng của MA_VT (DL11 › VI_TRI, DIEU_KIEN_KO, TIEU_CHI_CV, SO_VAN) và dòng CS-TUYEN-NGUONG-CV của DL08 › CHINH_SACH.
2. Ghi mỗi trang tính ra một CSV UTF-8, giữ nguyên tên cột: `DL11_VI_TRI.csv`, `DL11_DIEU_KIEN_KO.csv`, `DL11_TIEU_CHI_CV.csv`, `DL11_SO_VAN.csv`, `DL08_CHINH_SACH.csv`.
3. Chạy:
```
python scripts/cau_hinh_dot.py --dl11 <thư mục CSV> --ma-vt VT32 --phap-nhan BAOBI --don-vi BAOBI-HN \
  --ma-dot <mã đợt> --hr <mã HR gọi> [--han-goi <số ngày làm việc>] [--tuan T2-T7] [--nguoi-xu-ly <mã>] --ra cau_hinh.json
```
Mã đợt: dùng mã yêu cầu tuyển ở DL16 › Yêu cầu tuyển (Skill 13 ghi) nếu có, ví dụ `YC-202701-VT32-BAOBI`; chưa có thì đặt `DOT-YYYYMM-<MA_VT>-<đơn vị>` và ghi vào mục cần xác nhận.
Mã thoát 2 kèm danh sách lỗi: không chấm khi còn lỗi.

## 3. Ánh xạ từ DL11
| Nguồn | Thành | Vòng | Mức | Khi thiếu bằng chứng |
|---|---|---|---|---|
| DIEU_KIEN_KO, mã KOx | tiêu chí `KOx`, câu hỏi = CAU_HOI_GOI_Y | CV | BAT_BUOC | XAC_MINH_SO_VAN (DL11 › QUY_TAC_CHUNG: "Chưa xác định" được gọi sơ vấn để làm rõ) |
| DIEU_KIEN_KO, mã "–" | điểm xác minh `XM-n` | SO_VAN | XAC_MINH | – |
| TIEU_CHI_CV | quy tắc chấm (stt, tối đa, dải điểm) | CV | điểm | tiêu chí để trống "chưa rõ", không cho 0 |
| VI_TRI › NGUONG_BUOC_1 | ngưỡng gọi = cận dưới thấp nhất của dải có chữ "sơ vấn" | – | – | không đọc được thì hỏi HCNS |
| SO_VAN | câu hỏi chung, nguyên văn, kèm dấu hiệu tốt, cần lưu ý | SO_VAN | – | – |
| KO_LOAI_CUOI | không dùng ở vòng CV (điều kiện loại sau phỏng vấn) | – | – | – |

Điều kiện có số năm, số tháng kinh nghiệm ("Từ 1 năm làm kho") được ghi `nguong_thang` để script tính lại số tháng đã gộp chồng lấn.

Bộ tiêu chí ĐÃ DUYỆT chỉ khi mọi dòng dùng tới và CS-TUYEN-NGUONG-CV đều ĐÃ DUYỆT. Một dòng CHỜ DUYỆT, XUNG ĐỘT: cả bộ là CHỜ DUYỆT, mọi đơn ở CHO_DIEU_KIEN.

## 4. Trường của cấu hình
| Trường | Kiểu | Bắt buộc | Ghi chú |
|---|---|---|---|
| ma_dot, phap_nhan, don_vi, ma_vt, ten_vi_tri | chữ | Có | phap_nhan MAY/BAOBI; don_vi mục 5 |
| ten_cong_ty | chữ | Không | tên pháp nhân theo DL01, dùng ở lời mở đầu phiếu gọi |
| trang_thai_dot | MO / TAM_DUNG / DONG | Có | TAM_DUNG → CHO_DIEU_KIEN; DONG → DUNG_LIEN_HE |
| hr_phu_trach | mã người | Có | trống → mọi đơn CHO_DIEU_KIEN |
| nguoi_xu_ly_ngoai_le, han_xu_ly_ngoai_le | chữ | Không | chưa có quy định hạn thì để trống, HCNS đặt |
| han_goi_ngay_lam_viec, tuan_lam_viec | số, "T2-T7" | Không | hạn gọi tính theo ngày làm việc (CS-GIOLAM) |
| tieu_chi.phien_ban, trang_thai, nguoi_duyet, ngay_duyet | chữ | Có | trạng thái phải ĐÃ DUYỆT mới chấm |
| tieu_chi.danh_sach[] | ma, mo_ta, vong (CV/SO_VAN/CHUYEN_MON), muc (BAT_BUOC/UU_TIEN/XAC_MINH), khi_thieu, bang_chung_chap_nhan, tuong_duong, cau_hoi, cau_hoi_bo_sung, nguong_thang, nguon | Có | nguon = vị trí trong tài liệu nguồn |
| cham_diem | ap_dung, trang_thai, nguong_goi, tieu_chi[] (stt, ten, toi_da, dai_diem) | Khi có điểm | tổng tối đa 100 |
| cau_hoi_chung[] | ma, cau, dau_hieu_tot, can_luu_y, nguon | Nên có | lấy nguyên văn DL11 › SO_VAN |
| so_mau_moi_nhom, hat_giong_mau | số | Không | mẫu rà soát ngẫu nhiên (mặc định 1 mỗi nhóm) |

Mẫu đủ trường: `assets/cau_hinh_mau.json` (tiêu chí thử, không dùng cho đợt thật).

Script kiểm: thiếu trường, mã trùng, vòng và mức sai, tiêu chí bắt buộc vòng CV không ghi `khi_thieu`, thiếu nguồn, tổng điểm khác 100, thiếu ngưỡng, câu chữ phân biệt đối xử trong tiêu chí. Biểu mẫu cũ có tiêu chí không phù hợp: nêu rõ dòng nào để HCNS rà soát trước khi dùng; không tự sửa, không tự chia lại trọng số.

## 5. Đơn vị và chi nhánh
| Đơn vị | Pháp nhân | Nơi làm khớp |
|---|---|---|
| MAY-HN | MAY | Hà Nội (trụ sở) |
| MAY-HCM | MAY | chi nhánh TP.HCM |
| BAOBI-HN | BAOBI | Hà Nội, kho Thường Tín |

Vị trí có MANG = CHUNG (kho, xe) dùng được cho cả hai pháp nhân; pháp nhân ký hợp đồng xác định riêng khi tuyển. Không áp tiêu chí của đơn vị này cho đơn vị khác: đơn nộp nhầm đơn vị, nhầm vị trí → CHO_DIEU_KIEN "sai đơn vị". Bảng đánh giá Sales Máy Hà Nội (VT08) và Kế toán nội bộ Máy (VT21) chỉ dùng phần lọc CV của chính vị trí đó.

## 6. Phiên bản và đổi tiêu chí
- Phiên bản = `DL11-<MA_VT>-<NGAY_CAP_NHAT>-<dấu vân tay 8 ký tự của các dòng đã dùng>`. Dòng DL11 đổi thì phiên bản đổi.
- Tệp đánh giá ghi `phien_ban_tieu_chi`. Khác phiên bản của đợt: đơn chuyển CHO_DIEU_KIEN "phải đánh giá lại". Đánh giá lại mọi đơn chịu ảnh hưởng theo cùng phiên bản mới, không trộn hai phiên bản trong một danh sách.
- Chỉ thay tiêu chí khi có phê duyệt và phiên bản mới ở DL11 (Skill 13 làm). Lưu cấu hình cũ cùng sổ kiểm soát của đợt.
