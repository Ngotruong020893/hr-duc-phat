# Bản đồ nguồn

Tệp này chỉ nói **tìm ở đâu** và **khi nào được dùng**. Không chép mức lương, chính sách hay tham số luật vào đây, vì chúng thay đổi. Điều đã thấy trong lần khảo sát 23/12/2026 nằm ở [nhat-ky-khao-sat.md](nhat-ky-khao-sat.md).

## 1. Thứ tự mở

1. `00_DIEM_VAO` (Google Doc, ID `<ID_DRIVE>`): xem ngày cập nhật, bảng "nhiệm vụ → tệp cần đọc", giới hạn.
2. `00_MUC_LUC` (Google Sheets, ID `<ID_DRIVE>`): lấy ID hiện hành của bảng cần đọc. ID ở mục 2 dưới đây chỉ để mở nhanh; lệch với mục lục thì theo mục lục.
3. Chỉ đọc trang tính liên quan tới bài đang viết. Xem cột trạng thái, hiệu lực và nguồn của **từng dòng**.
4. Ghi vào phiếu: bảng, trang tính, mã dòng, trạng thái, ngày đọc.

**Cách mở.** Dùng connector Google Sheets, Google Docs, Google Drive để đọc. Không có connector thì đọc bản đồng bộ trên máy tại `G:\My Drive\Quản Lý Nhân Sự\Bộ Não HR` (nếu là lối tắt, tìm trong `G:\.shortcut-targets-by-id\`). Tệp `.gsheet`, `.gdoc` trên ổ G chỉ là lối tắt, không có nội dung. Vẫn không đọc được thì ghi "chưa đọc: …" trong phiếu, và viết bài không cần dữ liệu đó.

## 2. Cần gì thì mở đâu

| Cần biết | Mở | Điều kiện dùng công khai |
|---|---|---|
| Tên công ty, trụ sở, chi nhánh | DL01 `<ID_DRIVE>` | Dòng ĐÃ DUYỆT. Địa chỉ đang XUNG ĐỘT thì chỉ viết phần không tranh chấp (đường, thành phố) |
| Vị trí, phòng ban, nơi làm | DL11 › `VI_TRI` `<ID_DRIVE>`; DL02 `<ID_DRIVE>` | Đúng mã vị trí, đúng mảng (Bao bì hay Máy), đúng nơi làm. Cột pháp nhân ký hợp đồng ghi "xác định khi tuyển" thì HR phải nói rõ công ty nào tuyển |
| Đợt tuyển đang mở, hạn, kênh | DL16 › `YEU_CAU_TUYEN` và `KENH` `<ID_DRIVE>` | Có dòng đang mở kèm bằng chứng duyệt, hoặc HR xác nhận trong phiên, hoặc dòng `ĐANG TUYỂN` trong `_NOI_DUNG_PAGE_TUYEN_DUNG/DOT_TUYEN_DANG_MO.md`. Bảng trống nghĩa là chưa xác nhận được, không phải "không tuyển" |
| Mô tả việc để kể nghề | DL40B › `JD_NOI_DUNG` `<ID_DRIVE>`; DL40 › `PHONG_BAN` `<ID_DRIVE>` | Tài liệu tham khảo. Đối chiếu DL11 rồi mới dùng |
| Poster, tin tuyển cũ | DL40B › `TIN_TUYEN_ANH` | Chỉ tham khảo. Không chứng minh đang tuyển; mức tiền trên poster không dùng làm nguồn |
| Lương, phụ cấp, thưởng | DL11 › `VI_TRI` (cột thu nhập), DL08 `<ID_DRIVE>` | ĐÃ DUYỆT, còn hiệu lực, HR cho phép công bố |
| Giờ làm, quy trình tuyển, thử việc | DL08 | ĐÃ DUYỆT, còn hiệu lực |
| Đào tạo | DL40 › `DAO_TAO`; DL32 (kế hoạch, khóa học) | Kế hoạch chưa chứng minh đã học. Cần HR hoặc người hướng dẫn xác nhận |
| Sự kiện | DL40 › `SU_KIEN`; DL31 › `SU_KIEN` `<ID_DRIVE>` | Cần chứng cứ gốc đã diễn ra. Dòng LỊCH SỬ chỉ dùng cho đúng kỳ đó |
| Ảnh hoạt động | Thư mục SU KIEN `<ID_DRIVE>` trong `06_BAN_SAO_NGUYEN_GOC/TUYỂN DỤNG NHẬT` | Qua cổng ảnh. Quyền dùng do HR trả lời, không suy từ việc tệp nằm trong kho. **HR đã quyết ngày 23/12/2026: không dùng ảnh bốn người cầm bánh** (`z4785764963403_…jpg`), kể cả cắt, che mặt hay viết bài hồi tưởng từ ảnh đó |
| Mâu thuẫn, ai quyết | DL41 `<ID_DRIVE>` | Phiếu còn MỞ thì không đưa chi tiết đó ra công khai; nêu người quyết |
| Văn bản luật | DL06 `<ID_DRIVE>` để tìm nguồn; DL05 `<ID_DRIVE>` để đối chiếu | Theo [phap-luat.md](phap-luat.md), luôn mở bản gốc |

**Không mở để tìm chất liệu:** thư mục `_MAT`, DL12 (danh sách nhân sự), DL16 › `UNG_VIEN`, DL11 › `PHONG_VAN` và `SO_VAN` (câu hỏi, đáp án), mọi bảng lương, hợp đồng, CV. Cần tên hay đóng góp của một người thì hỏi HR.

## 3. Đọc trạng thái dòng dữ liệu

| Trạng thái ở nguồn | Làm gì |
|---|---|
| ĐÃ DUYỆT, còn hiệu lực | Dùng được nếu đúng phạm vi và được phép công khai |
| CHỜ DUYỆT, nháp, CẦN XÁC NHẬN | Giữ ở phiếu, nêu ai cần chốt |
| XUNG ĐỘT hoặc có phiếu DL41 còn MỞ | Ghi từng giá trị và nguồn ở phiếu, không tự chọn |
| THAM KHẢO | Lấy ý về công việc, không lấy số tiền hay lời hứa |
| LỊCH SỬ | Chỉ dùng đúng kỳ, ghi rõ thời gian |
| Hết hiệu lực | Không dùng |

**Người duyệt.** Tin tuyển và mức lương công khai: Giám đốc (Máy), Tổng Giám đốc (Bao Bì). Bài khác: người phụ trách HR. Bài luật: thêm người phụ trách pháp lý nếu có. DL01 ghi khác thì theo DL01.

## 4. Website công ty

Dùng cho chuyện nghề, học nghề. Mở lại trang trước khi viết vì nội dung có thể đổi. Số kỹ thuật trên trang là số công ty tự đăng, chưa có nguồn độc lập.

| Trang | Chất liệu lấy được |
|---|---|
| https://baobiducphat.com/tieu-chuan-chon-hu-thuy-tinh-dung-yen-chung/ | Đường kính miệng hũ, bước ren, sai số ảnh hưởng máy đóng nắp; gửi mẫu cho nhà máy chạy thử trước hợp đồng lớn |
| https://baobiducphat.com/cach-test-chat-luong-chai-ruou-thuy-tinh/ | Đo lòng trong cổ chai, thử độ kín, vì sao chai nghiêng gây lỗi nhãn |
| https://baobiducphat.com/nap/ | Các nhóm nắp đang có |
| https://ducphatvn.vn/van-hanh-chay-thu-may-dong-goi-que-huong-tai-showroom-duc-phat/ | Ca khách mang nguyên liệu tới chạy thử; các bước máy làm; chỉnh theo loại màng |
| https://ducphatvn.vn/cach-xu-ly-loi-dong-nap-kenh-truot-ren-hoac-qua-chat-cua-may-dong-nap-chai/ | Thứ tự tìm lỗi nắp kênh; lưu ý an toàn trước khi chỉnh |
| https://ducphatvn.vn/chon-dung-co-cau-dinh-luong-cho-tung-dang-nguyen-lieu-bot-min-dich-nhot-den-hat-de-vo/ | Mỗi dạng nguyên liệu hợp một cách định lượng; cần hỏi khách những gì khi nhận mẫu |

Hai website **không** có kênh tuyển dụng; kênh nhận hồ sơ ở mục 6. Mọi số điện thoại và email ở đó là kênh bán hàng.

## 5. Page mẫu

Chỉ học cách làm, không sao chép lời văn, khẩu hiệu, ảnh hay phúc lợi. Điều rút ra nằm ở [bien-tap.md](bien-tap.md) mục 6.

- Tuyển dụng Vinhomes: https://web.facebook.com/Vinhomestalentpool
- Tuyển dụng VPBank: https://web.facebook.com/vpbankjobs

Facebook che bớt nội dung khi chưa đăng nhập. Chỉ xem được bài gần nhất thì ghi đúng như vậy. Không tự đăng nhập, không bấm thích hay bình luận.

## 6. Page đích và kênh nhận hồ sơ

HR xác nhận ngày 23/12/2026, dùng cho cả Bao Bì và Máy. HR báo đổi thì sửa tại đây. DL16 › `KENH` ghi kênh riêng cho một đợt tuyển và đã được HR xác nhận thì theo DL16.

| Mục | Giá trị |
|---|---|
| Page đích | "Đức Phát Tuyển Dụng": https://web.facebook.com/profile.php?id=<ID_PAGE> |
| Nhận hồ sơ | tuyendung@example.com (khớp với bộ JD 2026) |
| Tiêu đề email | "Ứng tuyển", tên vị trí, nơi làm, họ tên. Ví dụ: `Ứng tuyển Kinh doanh Máy TP.HCM - Họ tên` |

Chưa có số điện thoại tuyển dụng được xác nhận, nên bài đăng chỉ ghi email. Email này chỉ đưa vào bài mời nộp hồ sơ đã qua cổng đợt tuyển. Ca thử vẫn dùng email giả `example.test`.
