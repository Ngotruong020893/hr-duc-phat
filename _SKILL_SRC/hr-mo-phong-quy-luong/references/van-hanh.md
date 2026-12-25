# Vận hành – hr-mo-phong-quy-luong

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Bảng lương gần nhất | DL21 | Đã duyệt; ghi kỳ |
| Mức từng người | DL09b (M3) | Chỉ trong tệp |
| Thang | DL09a | Trạng thái dòng |
| Tham số | DL05 › TS-LTT, TS-BHXH-*, TS-KPCĐ | Tại ngày áp dụng |
| Chính sách | DL08 | Thưởng, ăn ca, trần |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL05, DL08, DL09a, DL09b, DL21 | Connector Google Sheets | Đọc | Ghi tên bảng chưa đọc được, dừng phần cần bảng đó |
| Mô phỏng | `scripts/quy_luong.py` (gọi `scripts/bhxh.py`, `scripts/thang_luong.py`, `scripts/so_tien.py`, `scripts/tham_so.py`, `scripts/ngay_lam_viec.py`) | Chạy mã | Dựng công thức trên bảng tính, ghi "chưa kiểm bằng script" |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK33`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Không có doanh thu:** bỏ tỷ lệ chi phí trên doanh thu, nêu cần ai đưa số.
- **Bảng lương cũ vài tháng:** dùng làm nền, ghi rõ kỳ và người vào, ra từ đó tới nay.
- **Thiếu mức đóng của một người:** để riêng, không lấy trung bình.
- **Hai mức tối thiểu trong kỳ:** tách hai giai đoạn theo ngày hiệu lực.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Hiện trạng khớp hoặc nêu chênh; đổi giả định thì bảng tự tính lại.
- Không ai dưới tối thiểu; ba phương án so được với nhau.
- Có đề xuất kèm lý do và điều kiện đổi ý.

## 5. Tự kiểm
1. Mở tệp, đổi một giả định, xem kết quả có đổi.
2. Cộng tay một người vượt trần.
3. Số người mỗi phương án bằng nhau.
4. Chat không có lương từng người.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Phương án né đóng bảo hiểm | DỪNG HẲN | Từ chối tính, nêu rủi ro bằng một dòng, đưa phương án hợp lệ | – |
| Chưa khớp bảng lương | Làm nháp | Nêu chênh, chưa đưa trình | HCNS |
| Người hỏi không được xem quỹ lương | Dừng | Nêu vai trò được xem | Giám đốc, Tổng Giám đốc |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
