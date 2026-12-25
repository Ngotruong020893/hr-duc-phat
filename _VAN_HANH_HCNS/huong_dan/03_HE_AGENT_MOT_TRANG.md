# Hệ Agent HCNS: một trang

## Mở hệ
1. Mở ứng dụng Claude, thẻ **Code**, thư mục `<thư mục dự án>`, phiên mới.
2. Nói việc cần làm. Không cần gọi tên Agent; hệ tự chọn.
3. Xem Dashboard dữ liệu giả: bấm đúp `_VAN_HANH_HCNS\MO_DASHBOARD_THU.cmd`. Đóng cửa sổ đen là dừng.

## Tám câu dùng hằng ngày
| Chị nói | Chị nhận được |
|---|---|
| “Mở ngày HCNS. Cho tôi ba việc cần ưu tiên nhất và lý do.” | Ba việc, lý do, nguồn chưa đọc được |
| “Nhận việc mới cho Bao Bì Đức Phát Hà Nội. Kiểm tra hồ sơ tiếp nhận mã …” | Mã việc, giấy tờ thiếu hoặc mờ; chưa có mã thì em hỏi. Chị đưa: mã, bằng chứng nhận lời, danh sách giấy tờ đã nộp |
| “Xử lý CV mới. Tách riêng hồ sơ chưa xác định được vị trí.” | Bảng đối chiếu, hồ sơ cần chị trả lời |
| “Việc nào đang chờ tôi duyệt? Mở căn cứ của từng việc.” | Việc chờ chị, phiên bản, căn cứ, tác động |
| “Tiếp tục việc V-… từ bước đang chờ sau khi kiểm tra dữ liệu bổ sung.” | Làm tiếp, không làm lại bước đã xong |
| “Xử lý việc đang quá hạn. Nhóm theo người phụ trách và soạn nhắc việc.” | Lời nhắc để chị tự gửi |
| “Chốt ngày HCNS.” | Việc xong, việc dở, quyết định cần ngày mai |
| “Báo cáo tuần” hoặc “Chốt tháng” | Số đã đối soát, phần chưa đủ căn cứ |

## Đọc Dashboard
- **Hôm nay:** bấm vào con số để mở đúng danh sách. Một việc có thể nằm ở hai số nên không cộng các số.
- **Chờ duyệt:** xem bản đang trình, khác gì bản trước, ảnh hưởng tới ai.
- **Agent và tự động hóa:** lần chạy lỗi, câu hỏi đang chờ, bốn mức đã cấu hình, đã thử, đã bật, đã quan sát.
- **Dữ liệu và báo cáo:** nguồn thiếu, cũ, mâu thuẫn; cách tính từng chỉ số.

## Thử và thật
| | Dữ liệu giả | Sổ thật |
|---|---|---|
| Dashboard | Xem, duyệt thử, trả lại thử | Chỉ xem, cần khóa do chị tự đặt: `MO_DASHBOARD_SO_THAT.cmd` |
| 4 Agent xử lý CV | Chạy được | Đang bật từ 24/12/2026, thí điểm đến 06/01/2027, chạy song song với cách cũ |
| 5 Agent đọc hiểu khác, 10 hàm | Chạy được | Đang bật từ tối 24/12/2026; hàm lập lương nháp, kiểm tra lương còn chờ dữ liệu |
| 12 Agent soạn, 3 Agent soát | Đã thử với dữ liệu giả | Đang bật từ 23:38 ngày 24/12/2026, thí điểm đến 06/01/2027 |
| Tự động hóa | Đã thử 7/7 tác vụ | Đang tắt |

Muốn bật thêm, chị nói rõ phần nào, ví dụ “Bật tác vụ mở ngày”. Muốn dừng, chị nói “Tắt 4 Agent CV” hoặc “Tắt 15 Agent soạn và soát”. Em ghi lại người quyết và thời điểm.

## 12 Agent soạn, 3 Agent soát
- **Soạn:** mỗi nhóm việc có một Agent, từ mô tả công việc, hợp đồng, bảng thưởng tới báo cáo. Agent chỉ dùng dữ liệu được giao. Chỗ thiếu thì để trống và hỏi chị, không điền thay.
- **Soát:** một Agent soát trước ký, một Agent kiểm pháp lý, một Agent đối soát lương. Các Agent này không tham gia soạn. Chị không phải mở phiên mới để soát.
- **Chị vẫn quyết:** mọi văn bản vẫn dừng ở bước duyệt, ký. Agent không gửi, không ký, không chi.
- **Soát trả lại:** em sửa tối đa hai lượt. Bản thứ ba vẫn bị trả thì em dừng, đưa chị các lỗi còn lại.
- **Đổi bản nháp:** lần soát, lần duyệt của bản cũ không tính cho bản mới; em soát và trình lại.
- **Bàn giao:** việc chỉ khép khi bên nhận đã dùng đúng bản. Muốn xem kết quả đang ở đâu, chị nói “Mở việc V-…”.
- **Bản ký:** văn bản đã duyệt, chị nói “Làm file Word để tôi trình ký”. Em đọc lại tệp Word, so với bản đã soát rồi mới đưa chị.
- **Trong thời gian thí điểm:** bước nào Agent làm lần đầu thì chị đọc kỹ bản nháp của bước đó.

## Khi có sự cố
| Thấy | Làm |
|---|---|
| Hồ sơ báo “chờ người trả lời” | Trả lời đúng câu em hỏi; hồ sơ khác vẫn chạy |
| Lần chạy báo lỗi | “Cho thử lại lần chạy …”. Lỗi hai lần thì người làm |
| Dashboard không mở được | Đóng cửa sổ đen, bấm mở lại. Báo trùng cổng thì làm theo câu hiện ra |
| Quên khóa Dashboard | Xóa tệp `_VAN_HANH_HCNS\van_hanh\khoa_vai.json` rồi đặt khóa mới; việc trong sổ không mất |
| Agent vừa thêm, vừa sửa, nghi chưa nối vào quy trình | “Kiểm tra kết nối Agent”. Em chạy lệnh kiểm, báo chỗ đứt theo ba mức |
| Nghi sổ sai | “Kiểm tra sổ việc và lập lại bảng điều hành” |

Em không gửi tin, đăng bài, ký, chi tiền, sửa hồ sơ thật hay ghi lên Drive khi chị chưa cho phép.
