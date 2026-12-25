# Sổ DL30 và mẫu phiếu – hr-quan-ly-tai-san

Mục lục: 1 Cấu trúc DL30 · 2 Danh sách cấp khi có người mới · 3 Phiếu cấp · 4 Phiếu thu hồi và trình tự khoá · 5 Biên bản hỏng, mất · 6 Kiểm kê

## 1. Cấu trúc DL30 (mức M2)
Tra vị trí ở `00_MUC_LUC`. Cột thực tế khác bảng dưới thì theo cột đang có, không tự đổi tên cột. Mục lục không có DL30 thì hỏi HCNS trước khi lập.

| Trang tính | Cột |
|---|---|
| `_THONG_TIN` | Mã, tên, Skill chủ, mức bảo mật, phiên bản, ngày, nhật ký thay đổi |
| `TAI_SAN` | MA_TS, PHAP_NHAN, LOAI, MO_TA, SO_MAY, GIA_TRI, NGUOI_GIU (mã nhân sự), NGAY_CAP, NOI_DE, TINH_TRANG, PHIEU_CAP, NGAY_THU, PHIEU_THU, GHI_CHU |
| `QUYEN` | MA_NS, PHAP_NHAN, HE_THONG, MUC, TAI_KHOAN_CHUNG (Có/Không), NGAY_YEU_CAU, NGAY_CAP, NGAY_XAC_MINH, BANG_CHUNG_CAP, NGAY_THU, BANG_CHUNG_THU, GHI_CHU |
| `KIEM_KE` | KY, MA_TS, LOAI_LECH, THEO_SO, THUC_TE, CACH_XU_LY, NGUOI_XU_LY, HAN, NGAY_XONG |

- Mã tài sản: `TS-<MAY|BAOBI>-<viết tắt loại>-<3 số>`, ví dụ máy tính của Máy là `TS-MAY-MT-001`. Đã có mã dán trên máy thì dùng mã đó. Mã mới chỉ cấp khi thêm dòng sổ và HCNS đồng ý. Món chưa có trong sổ (ví dụ chìa khoá) thì cột mã trên phiếu nháp ghi "chưa có trong sổ", không ghi sẵn mã mới.
- Đổi người giữ: ghi NGAY_THU, PHIEU_THU cho người cũ vào GHI_CHU, rồi cập nhật người mới; phiếu cũ giữ nguyên.
- GIA_TRI lấy từ hoá đơn hoặc Kế toán; không có thì ghi "chờ Kế toán", không ước.

## 2. Danh sách cấp khi có người mới
Hỏi quản lý trực tiếp theo bảng, chỉ cấp thứ cần cho việc:

| Nhóm vị trí | Tài sản hay cần | Tài khoản hay cần | Lưu ý |
|---|---|---|---|
| Văn phòng, kế toán | Máy tính, bàn phím, thẻ | Email, Drive thư mục của bộ phận | Phần mềm kế toán: Kế toán trưởng đồng ý |
| Kinh doanh | Máy tính hoặc điện thoại, sim công ty | Email, Drive kinh doanh, kênh chat khách (tài khoản chung) | Danh sách khách chỉ cấp phần phụ trách |
| Kỹ thuật, lắp đặt | Đồ nghề, điện thoại, chìa khoá xe | Email nếu cần | Phương tiện bảo vệ cá nhân → `hr-quan-ly-an-toan` |
| Kho, giao nhận | Thẻ, chìa khoá kho, xe | Drive kho mức xem | Chìa khoá kho, két ghi từng chiếc |

Ngày đầu: máy và email sẵn sàng trước giờ vào làm. Thư mục lương, hồ sơ nhân sự: không cấp mặc định cho ai.

## 3. Phiếu cấp (Markdown → Word)
```
# PHIẾU CẤP TÀI SẢN VÀ TÀI KHOẢN
<Tên công ty theo DL01> · Ngày … · Phiếu số …
Người nhận: <mã nhân sự, chức danh, bộ phận> · Người giao: HCNS
| STT | Mã tài sản | Mô tả, số máy | Tình trạng khi giao | Phụ kiện | Ảnh |
| STT | Hệ thống | Mức quyền | Ngày cấp | Đã đăng nhập được (ngày, ký) |
Người nhận cam kết: dùng cho công việc; báo ngay khi hỏng, mất; trả lại khi đổi việc hoặc nghỉ; không cho người khác dùng tài khoản.
Người nhận ký | Người giao ký | Quản lý trực tiếp ký
```
Họ tên đầy đủ chỉ điền trên bản in để ký. Không ghi mật khẩu trên phiếu.

## 4. Phiếu thu hồi và trình tự khoá
Trình tự ngày cuối, HCNS thao tác, mỗi bước một ảnh hoặc nhật ký:
1. Chốt người nhận bàn giao dữ liệu công việc; chuyển quyền sở hữu tệp Drive trước khi khoá.
2. Khoá đăng nhập email, đăng xuất mọi thiết bị, gỡ số điện thoại khôi phục cá nhân.
3. Gỡ khỏi Drive, nhóm Zalo công việc, phần mềm. 4. Đổi mật khẩu tài khoản chung.
5. Thu máy, thẻ, chìa khoá, xe; kiểm tình trạng so với phiếu cấp. 6. Xoá dữ liệu công ty trên điện thoại cá nhân (người nghỉ tự làm, HCNS chứng kiến).
```
# PHIẾU THU HỒI TÀI SẢN VÀ QUYỀN TRUY CẬP
| STT | Mã tài sản | Tình trạng khi cấp | Tình trạng khi trả | Còn thiếu |
| STT | Hệ thống | Giờ, ngày khoá | Bằng chứng |
Chưa trả: … Hạn trả: … Cách liên hệ: …
Người trả ký | Người nhận ký | Quản lý trực tiếp ký
```
Dùng kèm biên bản bàn giao khi nghỉ việc BM04-CD (DL03). Mẫu BM04-CD còn nhắc 1Office: công ty đã bỏ, gạch dòng đó.

Người nghỉ không trả: gửi phiếu nhắc có hạn 3 ngày làm việc (đề xuất) → biên bản chưa trả → `hr-xu-ly-ky-luat` hoặc người quyết. Lương vẫn trả đúng hạn.

## 5. Biên bản hỏng, mất
```
# BIÊN BẢN GHI NHẬN TÀI SẢN HỎNG / MẤT
Ngày, giờ, nơi phát hiện · Người phát hiện · Người đang giữ (mã nhân sự)
Tài sản: mã, mô tả, tình trạng ghi lần gần nhất
Diễn biến theo lời người giữ: …
Tình trạng hiện tại, ảnh: …
Việc làm ngay: khoá thiết bị, báo công an (nếu mất trộm), báo hr-bao-ve-du-lieu (nếu có dữ liệu nhân sự)
Biên bản chỉ ghi nhận sự việc, chưa kết luận nguyên nhân, trách nhiệm.
```

## 6. Kiểm kê (6 tháng một lần, và khi đổi người phụ trách)
1. In danh sách từ DL30 theo nơi để. 2. Hai người cùng kiểm, một người không phải người giữ. 3. Ghi thực tế: mã, người giữ, nơi để, tình trạng. 4. Chạy `kiem-ke`. 5. Xử lý từng dòng lệch trong 7 ngày làm việc (đề xuất). 6. HCNS ký biên bản, cập nhật sổ.
