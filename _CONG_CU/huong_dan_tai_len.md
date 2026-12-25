# Hướng dẫn tải Skill lên claude.ai

Thư mục này chứa toàn bộ Skill đã xây trong dự án Nhân sự Đức Phát, mỗi Skill một tệp `.zip`, đánh số theo thứ tự nên tải. Bảng kê phiên bản, mã băm, kết quả kiểm định dạng ở `DANH_SACH_GOI.md`.

## 0. Lần này (24/12/2026): thay toàn bộ 55 gói
Mọi gói đều đã sửa sau đợt kiểm thử toàn hệ ngày 23–24/12/2026, nên gói đã tải trước đó đều phải thay. Phiên bản và mã băm từng gói: `DANH_SACH_GOI.md`. Bản cũ: `_SAO_LUU_SKILL_GOC_2026-12-23/TRUOC_THAY_GOI_CUOI`.

Làm theo thứ tự này:

1. **Gỡ bản cũ và bản trùng trước.** Tài khoản đang có 16 Skill, mỗi Skill cài hai bản cùng tên. Không gỡ thì Claude có thể gọi nhầm bản cũ.
2. **Dán lại hướng dẫn Project** bản 0.2.3 trong `HUONG-DAN-PROJECT-CLAUDE-AI.md` (phần dưới đường kẻ). Bản đang dán là 0.2.1.
3. **Tải gói theo số thứ tự**, từ `01_…` đến `55_…`. Không cần tải hết trong một lần: tải nhóm định thí điểm trước (mục "Thí điểm trước" trong `_KIEM_THU_TOAN_HE_2026-12-23/00_DOC_TRUOC.md`).
4. **Chạy câu thử ở mục 3** cho từng Skill vừa tải.

- **Gói 04:** đừng tải bản 1.1 ở máy khác đè lên. Phần của bản 1.1 đã được viết lại trong gói này.
- Gói nào gặp lỗi: tắt gói mới, tải lại gói cùng tên trong thư mục bản cũ nêu trên.

## 1. Tải lên (chị làm, vì trợ lý không được mở trang Cài đặt)
1. Mở claude.ai, vào **Cài đặt (Settings)**, tìm mục **Skills** (thường nằm trong Tính năng / Capabilities).
2. Bấm tải lên (Upload skill), chọn **một tệp .zip**, không giải nén. Làm lần lượt từ `01_…` đến hết.
3. Skill nào đã có bản cũ trong tài khoản mà claude.ai báo trùng tên: tắt hoặc xoá bản cũ trước rồi tải lại.
4. Bật các Skill vừa tải. Nếu claude.ai giới hạn số Skill bật cùng lúc, ưu tiên theo thứ tự đánh số.
5. Không tải thư mục `_SKILL_SRC` hay tệp nào ngoài thư mục này: gói đã bỏ ca thử và dữ liệu giả.

## 2. Việc cần có trên Drive trước khi dùng Skill 15 (lọc CV, bàn giao sơ vấn) cho đợt thật
- Bảng tính DL16 (sổ tuyển dụng) có trang tính **SO_VAN** với cột: KHOA, MA_DON, MA_UV, MA_VT, MA_DOT, HR, HAN_GOI, TRANG_THAI, CAP_NHAT_LUC. Chưa có thì Skill báo thiếu và giữ việc ở trạng thái "chờ bàn giao".
- Thư mục `03_KET_QUA/_MAT/SO_VAN/` cho sổ bàn giao; quyền thư mục `GOI/` chỉ cấp cho HR gọi.
- Biểu mẫu ứng tuyển có câu đồng ý xử lý dữ liệu và đồng ý dùng AI hỗ trợ lọc (DL08 › CS-DLCN-AI đang CHỜ DUYỆT).
- Tra Luật Trí tuệ nhân tạo và văn bản mới về dùng AI trong tuyển dụng bằng `hr-kiem-phap-ly` (chưa có ở DL06).

## 3. Chạy thử sau khi tải (mỗi Skill một ca, trong Project "Quản Lý Nhân Sự")
Gõ đúng câu dưới, kiểm kết quả, ghi Đạt / Chưa đạt vào biên bản nghiệm thu N9.

| Skill | Câu thử |
|---|---|
| hr-tra-cuu-du-kien | Ai là người ký hợp đồng lao động của Công ty Máy? |
| hr-kiem-phap-ly | Thử việc tối đa bao nhiêu ngày cho vị trí cần trình độ cao đẳng? Tra lại nguồn giúp chị. |
| hr-quet-han | Tháng 1/2027 có hạn nhân sự nào sắp đến? |
| hr-rut-kinh-nghiem | /hr-rut-kinh-nghiem |
| hr-bao-ve-du-lieu | Rà quyền truy cập dữ liệu nhân sự quý này. |
| hr-xay-jd | Viết JD Thủ kho cho Bao bì. |
| hr-lap-tieu-chi-tuyen | Mở tuyển Thủ kho VT32 cho Bao bì, 1 người, cần trước 15/01/2027. |
| hr-tim-ung-vien | Viết tin tuyển Kế toán nội bộ Máy Hà Nội. |
| hr-sang-loc-ung-vien | Ba câu ở mục 4. |
| loc-cv-sale-may-ha-noi | Lọc CV sale máy Hà Nội trong thư mục chị gửi. |
| loc-cv-ke-toan-may-ha-noi | Lọc CV kế toán nội bộ máy trong thư mục chị gửi. |
| hr-to-chuc-phong-van | Soạn bộ câu hỏi phỏng vấn trực tiếp Thủ kho. |
| hr-moi-nhan-viec | Làm thư mời nhận việc kế toán, lương đã duyệt. |
| hr-don-nhan-vien-moi | Thứ Hai có kế toán mới ở Hà Nội, lập kế hoạch hội nhập. |
| hr-theo-doi-thu-viec | Ai sắp hết thử việc tháng này? |
| hr-doi-soat-luong | Đối soát bảng lương tháng 12. |
| hr-dieu-phoi-viec | Hôm nay còn việc gì phải làm, việc nào gấp? |
| hr-ho-tro-quan-ly | Trưởng kho cần góp ý một bạn soạn hàng chậm ngày … và ngày …, soạn lời nói giúp. |
| hr-quan-ly-tai-san | Cấp máy tính và email cho nhân viên kinh doanh mới bên Máy, mã …, vào ngày …. |
| hr-to-chuc-su-kien | Đây là ghi chép họp giao ban, làm biên bản giúp chị. (dán ghi chép) |
| hr-chuan-bi-thanh-tra | Đến kỳ tự kiểm tra tháng 12, chấm phiếu tuân thủ bên Máy. |
| hr-xu-ly-tai-nan | Giả sử một bạn kho trượt ngã gãy tay lúc xếp hàng sáng nay, phải làm gì, hạn nào? (ca giả định) |
| hr-quan-ly-lao-dong-dac-thu | Một bạn kho báo có thai 3 tháng, đang bê hàng và hay tăng ca, cần điều chỉnh gì? |
| hr-doi-thoai-lao-dong | Dự kiến đối thoại định kỳ bên Máy ngày 15/01/2027, lập lịch các bước giúp chị. |
| hr-khao-sat-gan-ket | /hr-khao-sat-gan-ket Soạn phiếu khảo sát ẩn danh sau Tết. |
| hr-ban-hanh-quy-che | quy chế lương mới giờ phải làm những bước gì để có hiệu lực |
| hr-bao-cao-bgd | báo cáo nhân sự tháng cho Ban Giám đốc |
| hr-cai-thien-hieu-suat | một bạn ba tháng liền dưới 60 điểm KPI, làm kế hoạch cải thiện |
| hr-chot-cong-phep | chốt bảng công tháng 12 cho kho |
| hr-danh-gia-nam | làm phiếu đánh giá cuối năm cho nhân viên |
| hr-dieu-chuyen-nhan-su | làm quyết định bổ nhiệm trưởng kho mới |
| hr-giai-dap-nhan-vien | bạn kho hỏi năm nay còn mấy ngày phép, trả lời giúp chị |
| hr-giai-quyet-khieu-nai | có bạn tố quản lý chửi mắng mình |
| hr-hoach-dinh-nhan-su | năm sau cần tuyển bao nhiêu người |
| hr-lap-ke-hoach-dao-tao | kế hoạch đào tạo năm 2027 gồm những khoá gì |
| hr-mo-phong-quy-luong | tăng 7% lương cả công ty thì tốn thêm bao nhiêu |
| hr-nop-bao-cao | làm báo cáo tình hình thay đổi lao động gửi Sở |
| hr-quan-ly-an-toan | ai trong kho chưa có thẻ an toàn |
| hr-quan-ly-hanh-chinh | so ba báo giá đồng phục giúp chị |
| hr-quan-ly-ho-so | bên Máy đang có bao nhiêu người |
| hr-quan-ly-van-thu | cấp số cho quyết định vừa ký xong |
| hr-ra-soat-kpi | phòng nào chưa nộp phiếu KPI tháng này |
| hr-soan-hop-dong | bạn kho hết hạn hợp đồng cuối tháng, làm hợp đồng ký tiếp |
| hr-soan-van-ban | làm tờ trình xin mua máy in cho phòng |
| hr-soat-truoc-ky | soát lỗi giúp chị quyết định này trước khi trình Giám đốc |
| hr-tinh-bao-hiem | báo tăng bảo hiểm cho người mới tháng này |
| hr-tinh-luong | tính lương tháng 12 cho kho |
| hr-tinh-thue-tncn | đăng ký người phụ thuộc cho nhân viên thế nào |
| hr-tinh-thuong-phuc-loi | tính hoa hồng tháng này cho đội kinh doanh |
| hr-to-chuc-khoa-hoc | tuần sau mở lớp nhập kho đã duyệt, chuẩn bị giáo án |
| hr-truyen-thong-noi-bo | viết tin báo lịch nghỉ Tết lên nhóm Zalo công ty |
| hr-xay-kpi | làm bộ chỉ tiêu KPI cho nhân viên thu mua |
| hr-xay-thang-luong | sửa thang bảng lương theo lương tối thiểu mới |
| hr-xu-ly-ky-luat | có bạn lấy hàng trong kho, xử lý kỷ luật thế nào |
| hr-xu-ly-nghi-viec | bạn kinh doanh nộp đơn xin nghỉ, phải báo trước bao lâu |

## 4. Ba câu lệnh dùng ngay cho tuyển dụng
1. **Mở đợt tuyển:** `/hr-lap-tieu-chi-tuyen Mở đợt tuyển Thủ kho VT32 cho Bao bì Hà Nội (BAOBI-HN), 1 người, cần trước 15/01/2027, HR gọi sơ vấn là <mã HR>.`
2. **Lọc một thư mục CV:** `/hr-sang-loc-ung-vien Lọc thư mục CV <đường dẫn Drive> cho đợt <mã yêu cầu tuyển> (VT32, BAOBI-HN), HR gọi <mã HR>. Ứng viên nộp qua biểu mẫu có câu đồng ý xử lý dữ liệu và dùng AI.`
3. **Cập nhật kết quả sơ vấn:** `/hr-sang-loc-ung-vien Ghi kết quả sơ vấn đợt <mã đợt>: đơn <mã đơn> đã trao đổi, <điều ứng viên nói cụ thể>, chị đánh giá qua sơ vấn. Người gọi <mã HR>.`

Nơi xem: danh sách gọi và phiếu gọi ở `03_KET_QUA/_MAT/YYYY-MM/SO_VAN_<mã đợt>/GOI/`; ngoại lệ ở sổ kiểm soát `…/KIEM_SOAT/` (sheet NGOAI_LE). Chạy lại an toàn: luôn dùng sổ bàn giao mới nhất; chạy lại cùng lô không tạo việc gọi trùng.
