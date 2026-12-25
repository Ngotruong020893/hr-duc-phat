# Bài về pháp luật lao động

Người đọc có thể làm theo bài này khi ký hợp đồng hay nhận lương, nên sai một ngày hiệu lực là gây hại thật. Mỗi lần soạn hoặc duyệt lại đều mở văn bản gốc, kể cả khi DL05, DL06 đã có sẵn dòng tương ứng.

## 1. Tìm và mở văn bản gốc

1. Ghi **ngày kiểm** (giờ Việt Nam) và **ngày dự kiến đăng**.
2. Tra DL06 để lấy số hiệu và đường dẫn. DL05 dùng để đối chiếu con số, không thay văn bản gốc.
3. Mở văn bản tại nguồn chính thống:
   - https://vbpl.vn/ (Cơ sở dữ liệu quốc gia về văn bản pháp luật)
   - https://vanban.chinhphu.vn/ (Cổng văn bản Chính phủ), kể cả tệp ký số ở `datafiles.chinhphu.vn`
   - https://congbao.chinhphu.vn/ (Công báo) khi hai nơi trên không mở được
4. Báo, trang tư vấn, diễn đàn chỉ giúp tìm số hiệu. Không dùng làm căn cứ.
5. Tệp PDF ký số mà công cụ đọc web báo "không đọc được" thì tải về thư mục tạm và trích chữ (`uv run --no-project --with pypdf python -I -X utf8 …`). Là ảnh quét thì mở xem từng trang.

## 2. Các điểm phải xác minh

Số hiệu và tên văn bản · cơ quan ban hành · ngày ban hành · ngày có hiệu lực (điều khoản nào ghi) · văn bản nào bị sửa hoặc thay · điều, khoản đang dẫn · ai thuộc phạm vi · ngoại lệ · quy định chuyển tiếp · địa bàn áp dụng nếu có.

Nói "thay đổi", "tăng", "giảm" thì phải mở cả quy định **trước** và **sau** để so.

## 3. Trạng thái tại ngày đăng

| Trạng thái | Dấu hiệu | Được viết |
|---|---|---|
| Dự thảo | Chưa có số hiệu, chưa ký | Không viết như quy định. Nếu cần nhắc: "đang lấy ý kiến, có thể thay đổi" |
| Đã ban hành, chưa có hiệu lực | Đã ký, ngày hiệu lực sau ngày đăng | "Từ ngày …, … sẽ áp dụng". Nêu rõ hiện giờ vẫn theo quy định cũ |
| Đang áp dụng | Ngày đăng từ ngày hiệu lực trở đi, chưa bị thay | Viết ở thì hiện tại, nêu ngày bắt đầu |
| Hết hiệu lực (toàn bộ hoặc một phần) | Có văn bản thay thế, bãi bỏ | Không dẫn làm quy định hiện hành. Chuyển sang văn bản thay thế và mở bản đó |
| Chưa xác minh được | Không mở được nguồn, hoặc các nguồn lệch nhau | Không viết bài. Trả phiếu chờ, nêu đã thử mở ở đâu, và bài thay |

Trạng thái tính theo **ngày đăng**, không theo ngày soạn. Bài dời ngày qua mốc hiệu lực thì câu chữ phải đổi theo.

## 4. Cách viết

Mạch bài: **ai bị ảnh hưởng → thay đổi gì → từ ngày nào → cần làm gì → nguồn gốc công khai**.

- Một bài một thay đổi hoặc một câu hỏi.
- Tách **quyền theo luật** với **chính sách riêng của công ty**. Không kể chính sách nội bộ như thể luật bắt buộc, và không hứa công ty sẽ làm gì khi HR chưa xác nhận.
- Có ngoại lệ thì nêu ngay cạnh quy tắc. Không kết luận cho trường hợp riêng của người hỏi; mời họ hỏi HR nơi mình làm.
- Con số nào phụ thuộc vùng, loại hợp đồng, nhóm lao động thì nói rõ của nhóm nào.
- Dòng nguồn ghi: tên văn bản, số hiệu, điều khoản, ngày ban hành, đường dẫn công khai mở được.

## 5. Phiếu kiểm văn bản

Kèm trong Phiếu cho HR:

| Mục | Nội dung |
|---|---|
| Văn bản, điều khoản | |
| Ngày ban hành, ngày hiệu lực | |
| Thay hoặc sửa văn bản nào | |
| Phạm vi, ngoại lệ, chuyển tiếp | |
| So trước và sau | |
| Trạng thái tại ngày đăng | |
| Nơi đã mở bản gốc, ngày giờ kiểm | |
| Đối chiếu DL05, DL06 | khớp / lệch ở đâu |
| Chưa kiểm được | |
| Ngày kiểm lại trước khi đăng | trong vòng hai ngày trước ngày đăng |

Ghi thêm một dòng vào `_NOI_DUNG_PAGE_TUYEN_DUNG/MOC_KIEM_LUAT.md`: ngày kiểm, văn bản, trạng thái, bài liên quan. Chưa có tệp thì tạo và coi đây là mốc kiểm đầu tiên.

Khi lập lịch, rà văn bản mới từ mốc gần nhất tới hôm nay. Chỉ nói "đã kiểm đến ngày …"; không nhận là đang theo dõi liên tục.

## 6. Bài cũ sai hoặc lỗi thời

Chỉ rõ: mã bài và ngày đăng → nguyên văn câu cần sửa → sai ở đâu, theo văn bản nào → câu thay thế. Soạn thêm lời đính chính ngắn để HR duyệt (mẫu ở [mau-dau-ra.md](mau-dau-ra.md) mục 6). Không tự sửa bài trên Page.
