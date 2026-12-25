# Bản đồ hệ Agent HCNS

Lập ngày 23/12/2026, cập nhật khuya 24/12/2026: thêm 15 Agent theo bước. Hệ này mở rộng hệ 54 quy trình đang có, không lập hệ thứ hai.

Sơ đồ vận hành toàn hệ, hiện trạng bật tắt khuya 24/12/2026: [SO_DO_VAN_HANH_TOAN_HE.svg](SO_DO_VAN_HANH_TOAN_HE.svg), bản ảnh [SO_DO_VAN_HANH_TOAN_HE.png](SO_DO_VAN_HANH_TOAN_HE.png).

![Sơ đồ điều phối](SO_DO_DIEU_PHOI.svg)

## 1. Đọc sơ đồ
- Mỗi việc chỉ có một mã và nằm ở một sổ việc. Agent, Dashboard, tự động hóa đều đọc sổ này.
- Ô xanh là chốt kiểm bằng mã, chạy cả khi có người gọi thẳng Agent hoặc gọi thẳng đường dẫn Dashboard.
- Ô đỏ là nhánh ngoại lệ. Một hồ sơ vướng thì dừng riêng hồ sơ đó.
- Agent trả kết quả xong chưa phải là việc xong. Việc chỉ xong khi đủ bước, đủ quyết định, đủ xác nhận bàn giao.

## 2. Phần nào nằm ở đâu
| Phần | Nơi đặt | Sửa thế nào |
|---|---|---|
| Ma trận nghiệp vụ 54 quy trình, 291 bước | [MA_TRAN.md](MA_TRAN.md) | Máy sinh, không sửa tay |
| Danh mục và phiếu đặc tả 34 tác nhân (24 Agent, 10 hàm) | [tac_nhan.toml](tac_nhan.toml), [PHIEU_DAC_TA.md](PHIEU_DAC_TA.md) | Sửa tệp `.toml`, chạy `hcns sinh-tac-nhan`, `hcns kiem-tac-nhan` |
| Tệp Agent của Claude Code | `.claude/agents/` (1 điều phối, 9 đọc hiểu, 12 soạn, 3 soát, 1 viết và đăng bài Page) | Máy sinh, không sửa tay |
| Hợp đồng đầu vào, đầu ra và ví dụ | `hop_dong/` | Đổi thì tăng phiên bản |
| Danh mục 51 nguồn chuẩn | `nguon_chuan/sources.csv` | Sửa bằng Excel hoặc trình soạn thảo, rồi `hcns kiem-tac-nhan` |
| Vấn đề dữ liệu đã biết | `nguon_chuan/van_de.csv` | Thêm dòng khi phát hiện |
| 39 quy tắc có mã | `quy_tac/quy_tac.toml` | Đổi nội dung thì tăng phiên bản; có người duyệt |
| Ai quyết việc gì | [MA_TRAN_THAM_QUYEN.md](../quy_trinh/MA_TRAN_THAM_QUYEN.md) | `cau_hinh/tham_quyen.csv`, chị duyệt |
| Bộ thực thi, kiểm kết quả, hàm | `dong_co/` | Việc của xưởng, chạy lại toàn bộ kiểm thử |
| 7 tác vụ tự động | `tu_dong/lich.toml` | Mặc định tắt |
| Dashboard | `dashboard/` | Vai và quyền ở `quyen.toml`, định nghĩa chỉ số ở `chi_so.json` |
| Sổ việc thật | `van_hanh/`, tạo ra khi chị giao việc đầu tiên | Chỉ ghi bằng lệnh |
| Dữ liệu giả | `vung_thu/` | Không trộn với sổ thật |

## 3. Tác nhân
Việc phải đọc hiểu văn bản mới dùng Agent. Việc so khớp, đếm, tính thì dùng hàm.

| Nhóm nghiệp vụ | Tác nhân | Kiểu | Đầu ra | Chuyển cho |
|---|---|---|---|---|
| Tổ chức, định biên | doi-chieu-dinh-bien | Hàm | Bảng chênh lệch theo vị trí | HCNS |
| Tuyển dụng | nhan-dien-vi-tri | Agent | Phiếu xác định vị trí hoặc câu hỏi | trich-xuat-cv |
| Tuyển dụng | trich-xuat-cv | Agent | Bằng chứng theo trang CV | doi-chieu-tieu-chi |
| Tuyển dụng | doi-chieu-tieu-chi | Agent | Đối chiếu từng tiêu chí, có căn cứ | soan-phieu-so-van |
| Tuyển dụng | soan-phieu-so-van | Agent | Phiếu sơ vấn | HCNS |
| Tiếp nhận, hội nhập | kiem-ho-so-tiep-nhan | Hàm | Giấy tờ thiếu hoặc mờ | HCNS |
| Hợp đồng, hồ sơ | ra-han-hop-dong | Hàm | Mốc hợp đồng cần xử lý | HCNS |
| Chấm công | doi-soat-cong | Hàm | Phiếu sai lệch công | Quản lý trực tiếp |
| Lương | lap-luong-nhap | Hàm | Bảng lương dự thảo, có dấu vết tính | kiem-tra-luong |
| Lương | kiem-tra-luong | Hàm | Biên bản đối soát | HCNS |
| KPI | kiem-minh-chung-kpi | Agent | Minh chứng còn thiếu | Quản lý trực tiếp |
| Quan hệ lao động | lap-dong-thoi-gian | Agent | Dòng thời gian có nguồn, điểm chưa rõ | HCNS |
| Nghỉ việc | kiem-ban-giao-nghi-viec | Hàm | Hạng mục chưa có xác nhận | HCNS |
| Văn phòng | kiem-de-nghi-dich-vu | Hàm | Phiếu thiếu thông tin | HCNS |
| Tài sản | doi-soat-tai-san | Hàm | Sai lệch tài sản | HCNS |
| Báo cáo | doi-soat-bao-cao | Hàm | Chênh lệch từng chỉ tiêu | HCNS |

### 15 Agent theo bước
Chị giao xây ngày 24/12/2026. Mỗi Agent chỉ đọc một gói dữ liệu của đúng bước đang làm, làm theo Skill của bước đó. Danh sách bước ở [MA_TRAN.md](MA_TRAN.md).

| Agent | Nhóm | Số bước | Đầu ra |
|---|---|---|---|
| soan-to-chuc | 01 Tổ chức, định biên | 5 | Mô tả công việc, tờ trình định biên |
| soan-tuyen-dung | 02 Tuyển dụng | 9 | Bộ câu hỏi, phiếu chấm, thư mời (nháp) |
| soan-hoi-nhap | 03 Tiếp nhận, thử việc | 10 | Kế hoạch hội nhập, hồ sơ thử việc |
| soan-hop-dong | 04 Hồ sơ, hợp đồng | 10 | Hợp đồng, phụ lục (nháp) |
| soan-cong-phep | 05 Chấm công, phép | 6 | Bảng công, phép, phương án nghỉ bù |
| soan-luong-phuc-loi | 06 Lương, bảo hiểm, thuế | 12 | Bảng tính nháp, trang trình duyệt |
| soan-kpi-dao-tao | 07 KPI, đào tạo, đánh giá | 7 | KPI, kế hoạch đào tạo, phiếu đánh giá |
| soan-quan-he-lao-dong | 08 Quan hệ lao động | 16 | Quy chế, thông báo, hồ sơ vụ việc (nháp) |
| soan-nghi-viec | 09 Nghỉ việc | 4 | Phiếu phương án, văn bản nghỉ việc (nháp) |
| soan-hanh-chinh | 10 Văn thư, họp, công tác | 6 | Công văn, thông báo, quyết định (nháp) |
| soan-tai-san | 11 Mua sắm, tài sản | 5 | Phiếu đề nghị, bảng so báo giá |
| soan-tuan-thu | 12 Hạn, an toàn, báo cáo | 8 | Bảng an toàn, báo cáo định kỳ (nháp) |
| soat-truoc-ky | Cổng soát trước ký | 18 | Phiếu soát, kết luận theo đúng bản |
| kiem-phap-ly | Cổng kiểm pháp lý | 19 | Phiếu kiểm, căn cứ đã tra ở DL05, DL06 |
| doi-soat-luong | Cổng đối soát lương | 3 | Phiếu đối soát, máy tính lại từng người |

- **Máy kiểm từng câu trả lời:** mọi số tiền, ngày, tỷ lệ, điều luật phải truy được về nguồn hoặc phép tính; câu trích phải đúng nguyên văn; không được tự ghi đã duyệt, đã ký, đã gửi. Sai thì trả lại cho Agent sửa, tối đa hai lần.
- **Người soạn không tự soát:** Agent soát chỉ thấy bản nháp và dữ liệu chuẩn, không thấy lời giải thích của bên soạn. Đạt thì đóng được cổng ngay trong phiên. Đổi một chữ sau khi soát thì phải soát lại.
- **Số riêng tư:** máy che số căn cước, tài khoản, mật khẩu trước khi giao. Bảng lương từng người không giao cho Agent đối soát.
- Thiếu dữ liệu thì để ô trống và hỏi, không điền theo trí nhớ. Không Agent nào duyệt, ký, gửi, chi tiền hay ghi lên Drive.

Bài Page, tin tuyển trên Page: Agent `viet-dang-tin-tuyen-dung` viết theo Skill `noi-dung-page-tuyen-dung-duc-phat`, đăng bằng lệnh `dang-bai` (`dong_co/dang_bai.py`) sau khi sổ có đủ duyệt nội dung và cho phép đăng (02F, 02A). Công tắc: `cau_hinh/dang_bai.toml`, đang tắt. Kỷ luật, khiếu nại: Agent chỉ xếp dòng thời gian và soạn nháp hồ sơ, không kết luận lỗi, không chọn hình thức xử lý.

### Đường nối giữa Agent và quy trình
- **Ai được gọi ở bước nào:** `hcns viec <mã việc>` in tên Agent, phiên bản, đang bật hay tắt, lệnh gọi. `buoc-xong` không nhận bước có Agent đang bật mà thiếu kết quả của Agent đó, trừ khi ghi rõ lý do.
- **Kết quả đi đâu:** sổ ghi bốn mốc đã tạo, đã chuyển, đã nhận, trả sửa cho từng bên nhận. Bước bị bỏ qua thì kết quả chuyển thẳng cho bên đứng sau.
- **Soát trả sửa:** lỗi có mã quay về đúng Agent soạn. Tự sửa tối đa hai lượt, sau đó chuyển người.
- **Kiểm toàn bộ chỗ nối:** `hcns kiem-ket-noi`, chạy trước mỗi lần phát hành. Mốc đã chốt ở [moc_ket_noi.json](moc_ket_noi.json).
- **Thêm, đổi, gỡ Agent:** theo [04_NOI_AGENT_MOI.md](../huong_dan/04_NOI_AGENT_MOI.md).

## 4. Ba lớp chặn
1. **Khai báo của Agent:** Agent chuyên môn chỉ có quyền đọc tệp.
2. **Móc chặn trước mỗi lần dùng công cụ:** Agent chỉ mở được gói của lần chạy; điều phối không chạm được sổ, mã, Drive. Đã thử ngay trong thư mục `<thư mục dự án>`: móc chặn đúng. Ở phiên thường, móc của điều phối không áp cho phiên chính; lớp 3 vẫn chặn. 
3. **Bộ thực thi:** kiểm nguồn, công ty, chi nhánh, kỳ, quy tắc, phiên bản, khuôn kết quả, câu trích; kiểm quyền người duyệt. Lớp này không phụ thuộc vào Agent.

## 5. Cài đặt, mở, kiểm thử, dừng
Không cần cài thêm gì; hệ dùng Python có sẵn trong `_CONG_CU/.venv`. Mất thư mục này thì chạy `uv sync` trong `_CONG_CU`.

| Việc | Cách làm |
|---|---|
| Mở hệ hằng ngày | Ứng dụng Claude, thẻ Code, thư mục `<thư mục dự án>`, phiên mới |
| Mở với vai điều phối chặt nhất | `claude --agent hcns-dieu-phoi` tại `<thư mục dự án>`. Máy này chưa có lệnh `claude` ở cửa sổ lệnh, chỉ có bản đi kèm ứng dụng, nên hằng ngày chị dùng ứng dụng |
| Dashboard dữ liệu giả | Bấm đúp `MO_DASHBOARD_THU.cmd` |
| Dashboard sổ thật | Bấm đúp `MO_DASHBOARD_SO_THAT.cmd` sau khi có việc đầu tiên; lần đầu chị tự đặt khóa |
| Dừng Dashboard | Đóng cửa sổ đen |
| Kiểm thử | Lệnh ở [biên bản nghiệm thu](../nghiem_thu/NGHIEM_THU_HE_AGENT.md), mục 8 |
| Phục hồi | [CACH_KHOI_PHUC.md](../nghiem_thu/CACH_KHOI_PHUC.md) |

## 6. Hoàn tác
- Tắt Agent trên sổ thật: “Tắt 4 Agent CV”, hoặc ghi `chay_that = false` ở `cau_hinh/che_do_tac_nhan.toml`. Danh sách `bat` trong tệp này là những tác nhân được chạy ở sổ thật; từ tối 24/12/2026 có đủ 9 Agent chuyên môn; từ 22:01 cùng ngày bật thêm đủ 10 hàm (lập lương nháp, kiểm tra lương còn chờ dữ liệu). 23:38 cùng ngày bật thêm 15 Agent theo bước, thí điểm đến 06/01/2027.
- Tắt riêng 15 Agent theo bước: “Tắt 15 Agent soạn và soát”; bỏ mã của các Agent đó khỏi danh sách `bat`. Sau đó các bước làm theo Skill, soát ở phiên khác.
- Bỏ 15 Agent theo bước: chép lại các tệp trong `_sao_luu/truoc_15_agent_2026-12-24/`. Việc trong sổ thật không bị ảnh hưởng.
- Tắt tự động hóa: “Tắt tự động hóa HCNS”, hoặc ghi `TAM_DUNG` vào bảng trạng thái hệ thống DL38.
- Về đúng bản trước ngày 23/12/2026: chép lại các tệp trong `_sao_luu/truoc_he_agent_2026-12-23/`, bỏ thư mục `.claude/agents/`. Sổ việc thật không bị ảnh hưởng.
