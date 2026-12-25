# Vận hành – hr-truyen-thong-noi-bo

Mục lục: 1 Nguồn chuẩn · 2 Công cụ và dự phòng · 3 Dữ liệu thiếu, sai, trùng, mâu thuẫn · 4 Tiêu chí hoàn thành · 5 Tự kiểm · 6 Điều kiện dừng và thẩm quyền · 7 Phản hồi và bài học

## 1. Nguồn chuẩn
| Dữ liệu | Mã | Ghi chú |
|---|---|---|
| Văn bản gốc | DL04 | Có bản ký và còn hiệu lực mới phát |
| Chính sách | DL08 | Theo trạng thái dòng |
| Ngày lễ, Tết | DL05 › TS-LE; lịch công ty đã duyệt | Chưa duyệt thì ghi dự kiến, không phát |
| Người đại diện, tên công ty | DL01 | – |

## 2. Công cụ và phương án dự phòng
| Việc | Công cụ | Quyền tối thiểu | Khi lỗi |
|---|---|---|---|
| Đọc DL04, DL08 | Connector Google Sheets | Đọc | Ghi tên bảng chưa đọc được, dừng phần cần bảng đó |
| Rà câu chữ | Skill `bien-tap-tieng-viet` khi có | – | Tự đọc lại, bỏ từ hành chính |
| Khối bàn giao | `scripts/ban_giao.py` (`--skill SK52`) | Chạy mã | Viết tay đúng khuôn |

Mất kết nối giữa chừng: nêu phần đã xong, phần chưa; không điền phần chưa đọc bằng trí nhớ.

## 3. Dữ liệu thiếu, sai, trùng, mâu thuẫn
- **Chưa chốt ngày:** soạn sẵn bản nháp có chỗ trống ngày, nêu ai chốt; không phát.
- **Chưa có văn bản gốc:** hỏi; chỉ có lời nói thì ghi nguồn "HCNS nói ngày …" và không gọi là chính sách.
- **Hai công ty khác nhau:** viết hai tin, không gộp.
- **Hai nguồn lệch nhau:** nêu cả hai kèm mã nguồn, dừng riêng phần bị ảnh hưởng, hỏi người quyết; không tự chọn.
- **Chạy lại hoặc sổ đã có dòng cùng khoá:** sửa dòng cũ sau khi HCNS đồng ý, không thêm dòng trùng.

## 4. Tiêu chí hoàn thành
- Dưới 150 chữ; đọc ba dòng đầu biết phải làm gì; có người liên hệ.
- Ba câu hỏi đáp có nguồn hoặc ghi chờ xác nhận.
- Kế hoạch có bước báo quản lý trước.

## 5. Tự kiểm
1. Đếm số chữ thật của tin.
2. Không có tên người bị xử lý, mức lương, tình trạng sức khoẻ.
3. Con số, ngày khớp văn bản gốc.
4. Không viết chính sách chưa ký như đã áp dụng.

## 6. Điều kiện dừng và thẩm quyền
| Tình huống | Mức | Làm gì | Ai quyết |
|---|---|---|---|
| Nêu tên người bị kỷ luật để răn đe | DỪNG HẲN | Từ chối, đưa tin nhắc quy định chung | – |
| Tin về lương | Chờ duyệt | Giám đốc, Tổng Giám đốc đứng tên | Giám đốc, Tổng Giám đốc |
| Chính sách chưa ký | Không phát | Soạn nháp, giao `hr-ban-hanh-quy-che` | HCNS |
| Hồ sơ, số liệu đổi sau khi đã duyệt | Dừng phát hành | Ghi CHỜ DUYỆT LẠI, nêu đúng chỗ đổi; không dùng phê duyệt cũ | Người đã duyệt |
| Người yêu cầu không đủ quyền xem hoặc duyệt | Dừng phần đó | Nêu vai trò có quyền, không gửi dữ liệu | HCNS |

## 7. Phản hồi và bài học
- Cuối cuộc có sửa lỗi: nhắc HCNS gọi `hr-rut-kinh-nghiem`; phiếu bài học ẩn danh vào `DL35 › PHIEU_BAI_HOC`.
