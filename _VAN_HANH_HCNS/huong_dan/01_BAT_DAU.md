# Bắt đầu dùng hệ HCNS

## Mở và giao việc
1. Mở ứng dụng Claude, chọn thẻ **Code**, chọn thư mục `<thư mục dự án>`, mở phiên mới.
2. Gõ việc cần làm bằng tiếng Việt như nhắn cho trợ lý. Nên có đủ ba ý: **việc gì, đơn vị nào, cần trước ngày nào**.
3. Lần đầu, ứng dụng có thể hỏi quyền chạy lệnh của sổ việc (`hcns.py`). Chị đọc rồi bấm cho phép.

Ví dụ: “Soạn tờ trình mua bảo hộ cho 3 thợ kỹ thuật Máy Hà Nội, cần trước 10/01/2027.”

Chị không cần nhớ tên Skill, đường dẫn hay thứ tự bước. Thiếu thông tin thì em hỏi, đủ rồi thì em làm tới chỗ cần chị quyết.

## Một ngày làm việc
| Lúc | Chị nói | Chị nhận được |
|---|---|---|
| Đầu ngày | “Mở ngày HCNS” | Tối đa ba việc nên làm trước, việc quá hạn, việc chờ chị, nguồn chưa kiểm tra được |
| Trong ngày | Giao việc bằng câu thường | Mã việc dạng V-261224-01, kết quả hoặc câu hỏi còn thiếu |
| Khi cần quyết | “Việc nào đang chờ tôi duyệt?” | Từng việc: cần quyết gì, em đề xuất gì, chưa quyết thì ảnh hưởng gì, tệp để xem |
| Trả lời | “Duyệt V-261224-01, bản 2” hoặc “Trả lại V-261224-01 vì …” | Quyết định ghi vào sổ, việc chạy tiếp hoặc quay lại sửa |
| Hôm sau, phiên khác | “Tiếp tục việc V-261224-01” | Làm tiếp từ bước đang dở, bước đã xong không làm lại |
| Cuối ngày | “Chốt ngày HCNS” | Đối soát đầu ngày và cuối ngày, việc còn mở, ưu tiên ngày mai |
| Cuối tuần, cuối tháng | “Báo cáo tuần”, “Chốt tháng” | Số việc và chỉ số; chỉ số chưa đo thì ghi rõ là chưa đo |

## Ba điều cần nhớ
- **Em không tự gửi, đăng, ký, chi tiền, gọi ứng viên hay sửa hồ sơ thật.** Em soạn sẵn, chị hoặc người có quyền làm. Làm xong, chị báo em lúc nào và xem ở đâu để em ghi sổ.
- **Duyệt nội dung khác với cho phép đăng hoặc gửi.** Đây là hai lần quyết riêng.
- **Người soạn không tự soát bài mình.** Hợp đồng, quyết định, bảng lương do Agent soát riêng kiểm, khi các Agent đó đã bật. Chưa bật thì phải soát ở một phiên khác: em nhắc, chị mở phiên mới và nói “Tiếp tục việc …”.

## Xem ở đâu
- **Hệ Agent và Dashboard, một trang:** [03_HE_AGENT_MOT_TRANG.md](03_HE_AGENT_MOT_TRANG.md). Trang này ghi rõ phần nào đang bật, phần nào đang tắt.
- **Bảng điều hành:** `_VAN_HANH_HCNS/van_hanh/BANG_DIEU_HANH.html`, mở bằng trình duyệt, lọc theo công ty, chi nhánh, hạn, trạng thái. Bảng có sau khi chị giao việc đầu tiên.
- **Bản xem thử với dữ liệu giả:** `_VAN_HANH_HCNS/vung_thu/mau/BANG_DIEU_HANH.html`.
- **Các câu nói đầy đủ:** [02_BO_CAU_LENH.md](02_BO_CAU_LENH.md).
- **Cách dùng từng Workflow:** [danh mục 54 Workflow](../quy_trinh/00_DANH_MUC.md), mỗi nhóm có một trang hướng dẫn riêng.
- **Ai quyết việc gì:** [ma trận thẩm quyền](../quy_trinh/MA_TRAN_THAM_QUYEN.md).

## Khi thấy chưa ổn
| Tình huống | Chị nói |
|---|---|
| Em hiểu sai đơn vị hoặc hạn | “Sửa việc V-…: đơn vị là Máy TP.HCM, hạn là 28/12” |
| Kết quả chưa đúng | “Trả lại V-… vì …” |
| Muốn làm lại một đoạn | “Làm lại V-… từ bước …, vì …” |
| Chị lỡ giao nhầm | “Hủy V-…, lý do …” |
| Bảng điều hành có vẻ sai | “Kiểm tra sổ việc và lập lại bảng điều hành” |
