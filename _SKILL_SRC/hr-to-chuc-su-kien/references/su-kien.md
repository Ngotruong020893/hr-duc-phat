# Kế hoạch và dự toán sự kiện – hr-to-chuc-su-kien

Mục lục: 1 Các dịp · 2 Mốc 30, 14, 7, 1 ngày · 3 Hạng mục dự toán · 4 Ba mức khi chưa có ngân sách · 5 Phân công, kịch bản · 6 Mưa, an toàn, TP.HCM · 7 Tổng kết và DL31

## 1. Các dịp
Dịp cố định HCNS nêu: sinh nhật theo quý, 8/3, 20/10, tất niên; ngoài ra du lịch, trung thu, khai xuân khi Ban Giám đốc yêu cầu. Số người, ngân sách hỏi lại từng lần, không lấy số lần trước.

## 2. Mốc 30, 14, 7, 1 ngày
| Mốc | Phải xong |
|---|---|
| 30 ngày | Người quyết chốt ngân sách, ngày, nơi; ba báo giá; người phụ trách chung |
| 14 ngày | Duyệt dự toán, đặt cọc (người có thẩm quyền ký); chốt danh sách dự, ăn chay, dị ứng (tự nguyện khai); gửi thông báo |
| 7 ngày | Chốt thực đơn, số suất, kịch bản, phân công, xe; kiểm phương án mưa |
| 1 ngày | Kiểm nơi tổ chức, âm thanh, quà, túi sơ cứu, số điện thoại khẩn cấp |
| Sau 3 ngày làm việc | Nộp chứng từ, quyết toán, tổng kết |

Còn dưới 30 ngày: gộp mốc đã qua, nêu thứ gì phải quyết trong 24 giờ tới, đề xuất phương án gọn hơn. Ngày cuối năm nhà hàng kín chỗ: giữ chỗ trước, hỏi điều kiện huỷ.

## 3. Hạng mục dự toán
Cột `hang_muc.csv`: PHUONG_AN, HANG_MUC, DON_VI, SO_LUONG, DON_GIA, NGUON_GIA, UU_TIEN.
- Hạng mục hay gặp: địa điểm, tiệc, đồ uống không cồn, âm thanh, MC, trang trí, quà, giải trò chơi, in ấn, xe đi về, nước, thuốc sơ cứu, ảnh.
- NGUON_GIA: tên nhà cung cấp và ngày báo giá. Không có báo giá thì để trống; script ghi [CẦN BÁO GIÁ] và không cộng.
- UU_TIEN: 1 bắt buộc (ăn, nơi, đi lại, an toàn) · 2 nên có · 3 cắt được.
- Dự phòng 5–10% tính riêng một dòng. Số suất = số người xác nhận, không cộng dư vào số suất.
- Giá có thuế hay chưa, phí phục vụ, phí huỷ: hỏi rõ, ghi vào NGUON_GIA.

## 4. Ba mức khi chưa có ngân sách
Cùng số người, khác hạng mục: **Gọn** (ăn tại công ty hoặc quán gần, quà nhỏ) · **Vừa** (nhà hàng, âm thanh, trò chơi) · **Đầy đủ** (thêm MC, trang trí, giải thưởng, xe). Ghi ở cột PHUONG_AN. Trình bảng: mức | gồm gì | tổng | mỗi người | được gì, mất gì. Em đề xuất một mức, người quyết chọn.

## 5. Phân công, kịch bản
- Phân công: việc | một người chính | người thay | hạn | số điện thoại (chỉ ở bản nội bộ).
- Kịch bản: giờ | nội dung | người dẫn | cần gì. Phát biểu tối đa 10 phút. Vinh danh: danh sách do người quyết duyệt.
- Kết thúc trước 21h30 nếu hôm sau là ngày làm việc (đề xuất).

## 6. Mưa, an toàn, TP.HCM
- Ngoài trời: nơi dự phòng có mái, giờ quyết chuyển (trước ít nhất 3 giờ), người quyết.
- Có rượu: không ép, có đồ uống không cồn, không để người đã uống lái xe, có xe hoặc taxi về.
- Sơ cứu: túi sơ cứu, người biết sơ cứu, cơ sở y tế gần nhất. Du lịch: bảo hiểm chuyến đi, danh sách dị ứng giữ kín.
- Nhân viên TP.HCM: phương án riêng (tổ chức tại chỗ cùng ngày, hoặc ra Hà Nội với chi phí đi lại, ở riêng một dòng dự toán).

## 7. Tổng kết và DL31
Tổng kết nửa trang: số người dự, dự toán, thực chi, chênh và lý do, ba điều giữ, ba điều sửa.

DL31 › SU_KIEN (mức M1, không ghi tên người): MA_SK, PHAP_NHAN, DIP, NGAY, NOI, SO_NGUOI, DU_TOAN, THUC_CHI, TEP_KE_HOACH, TEP_QUYET_TOAN, TRANG_THAI, BAI_HOC. Chưa có bảng thì xin HCNS đồng ý rồi tạo `DL31_SO_HANH_CHINH` trong `01_DU_LIEU_CHUAN/E_VAN_HANH`; các trang tính Dịch vụ, Soát chi thuộc `hr-quan-ly-hanh-chinh`, không đụng tới.
