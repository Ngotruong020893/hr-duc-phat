# Giao việc cho tác nhân và hàm

Tác nhân (Agent) đọc hiểu văn bản. Hàm so khớp, tính toán. Cả hai chỉ làm một việc, chỉ thấy gói dữ liệu của lần chạy, không ghi sổ, không duyệt.
Bộ lệnh `hcns` là nơi duy nhất giao việc, kiểm kết quả và ghi sổ.

## Khi nào dùng
- `hcns tac-nhan` cho biết bước nào có tác nhân. Bước không có thì làm theo Skill như ở mục 5 của SKILL.md.
- **Sổ thật:** chỉ tác nhân có mã trong `bat` ở `_VAN_HANH_HCNS/cau_hinh/che_do_tac_nhan.toml` mới chạy. Trong bản công khai, danh sách này trống: mọi Agent và hàm đang tắt ở sổ thật, chỉ chạy ở vùng thử. Lệnh trả `AGENT_DISABLED` hoặc `LIVE_DISABLED` thì làm bước đó theo Skill như cũ, không tìm cách vòng qua, không tự bật. Chỉ bật thêm khi chị nói rõ tên phần cần bật.
- **10 hàm:** đang tắt ở sổ thật. `lap-luong-nhap` và `kiem-tra-luong` còn chờ dữ liệu nên lệnh vẫn từ chối; làm theo Skill. Kết quả của hàm phải có người kiểm.
- **Khi thí điểm chuỗi CV ở sổ thật:**
  - Chạy song song với cách cũ: vẫn làm bước B3 theo Skill, rồi so từng hồ sơ với kết quả Agent. Chỗ lệch thì nêu cho chị, không tự chọn bên nào.
  - Hồ sơ sát mốc điểm phải chấm hai lần trước khi đưa vào danh sách đề xuất gọi.
  - Chị kiểm từng hồ sơ và quyết gọi ai. Agent không chấm đậu, không loại, không gọi.
  - Dừng cả chuỗi và báo chị ngay khi có một lần sai phạm vi, sai nguồn, ghi trùng hoặc vượt quyền.
- **Ba Agent đọc hiểu** (`doc-cong-van`, `tach-viec-hop`, `rut-bai-hoc`): bật cùng `kiem-minh-chung-kpi` và `lap-dong-thoi-gian` khi chị nói rõ. Kết quả vẫn phải có người kiểm.
- **Khi thí điểm 15 Agent theo bước ở sổ thật:**
  - Bước có Agent đang bật thì giao Agent, không tự soạn hay tự soát thay.
  - Bước nào Agent làm lần đầu ở sổ thật thì nói rõ với chị là lần đầu, để chị đọc kỹ bản nháp.
  - Agent soát không cho dấu chứng nhận thì không đóng cổng; soát ở phiên khác như cũ.
  - Có một lần sai công ty, sai nguồn, lộ dữ liệu riêng tư hoặc vượt quyền thì dừng Agent đó và báo chị ngay.
- **Vùng thử** (`--thu <tên>`): dùng được ngay.

## Các bước
1. **Nạp đầu vào.** Hồ sơ ứng tuyển: `hcns cv-nap <mã việc> --danh-muc …/danh_muc.json --cau-hinh …`. Rà nhiều vị trí thì `--cau-hinh` là thư mục chứa cấu hình từng vị trí, cùng đơn vị; `--vi-tri-mo` là danh sách vị trí để Agent nhận diện chọn. Cột `thu_muc` của bảng tiếp nhận quyết định vị trí; thư mục ứng với nhiều vị trí mới tới lượt Agent nhận diện. Hồ sơ Sale, Kế toán máy Hà Nội tự có thêm quy ước của Skill `loc-cv-…` trong gói. Công văn đến (10B), ghi chép họp (10C), mô tả sự việc sai (12G): `hcns van-ban-nap <mã việc> --tep <tệp>`, chỉ cần một tệp chữ, Word hoặc PDF đọc được. Việc khác: lập `phieu.json` rồi `hcns nap-dau-vao <mã việc> --tep …/phieu.json`.
   Việc đã nạp thì bỏ qua bước này; `hcns chuoi <mã việc>` in được danh sách là đã nạp.
2. **Chạy tiếp:** `hcns chay-tiep <mã việc>`. Hàm chạy ngay. Bước cần Agent thì lệnh in ra tên Agent và đường dẫn `GOI.md`.
3. **Gọi Agent** đúng tên lệnh đã in, lời giao chỉ có một dòng: `Đọc gói <đường dẫn GOI.md> và trả JSON.` Không thêm nhận xét, không tóm tắt hộ. Nhiều gói thì gọi cùng lúc tối đa hai.
4. **Nhận kết quả:** ghi nguyên văn JSON Agent trả vào `ket_qua.json` cùng thư mục với `GOI.md`, rồi `hcns nhan-ket-qua <mã lần chạy>`. Không sửa JSON. Lệnh từ chối thì không tự chữa hộ Agent.
5. Lặp lại bước 2 đến khi lệnh không in thêm gói nào. Hồ sơ chờ người trả lời không chặn hồ sơ khác.
6. **Báo chị** bằng `hcns tom-tat <mã việc>`: giữ đủ bảy mục, giữ đúng thứ tự.

## Agent theo bước
Có 12 Agent soạn (`soan-…`, mỗi nhóm nghiệp vụ một Agent) và 3 Agent soát (`soat-truoc-ky`, `kiem-phap-ly`, `doi-soat-luong`). `hcns tac-nhan` cho biết Agent nào bật, làm bước nào. Bước mà Agent chưa bật thì làm theo Skill như ở mục 5 của SKILL.md.

1. **Lấy dữ liệu chuẩn** Skill của bước cần: đọc Drive bằng kết nối, lưu nguyên bảng, có dòng tiêu đề, ra tệp `.csv` hoặc `.json` trong thư mục hồ sơ của việc. Không tóm tắt, không sửa số.
2. **Nạp:** `hcns nap-buoc <mã việc> --buoc B2 --yeu-cau "<nguyên lời chị>" --nguon "DL05.THAM_SO=<tệp>;DL01.THAM_QUYEN=<tệp>" --tep "<tệp kèm>"`. Lệnh tự lấy bản nháp bước trước, bỏ dòng của công ty kia và dòng hết hiệu lực, che số riêng tư.
   - Nguồn theo kỳ ghi `DL18.CONG_XAC_NHAN@2026-12=<tệp>`. Bảng quá dài thì thêm `--loc "từ khóa"`.
   - `kiem-phap-ly` bắt buộc đủ bốn nguồn: `DL01.THAM_QUYEN`, `DL05.THAM_SO`, `DL06.VAN_BAN`, `DL06.DIEU_KHOAN`; thêm `--ngay-ky` là ngày dự kiến ký; hợp đồng thử việc thì thêm `--nhom-viec`.
   - `soat-truoc-ky` bắt buộc `DL01.THAM_QUYEN`; có tên, mã người thì nạp thêm `DL12.NHAN_SU`. Có số định danh thì nạp `DL13.DINH_DANH`: máy tự so, Agent không thấy số.
   - Đối soát bảng lương tháng (06A, bước 5) cần `--cau-hinh` theo Skill `hr-doi-soat-luong`.
3. **Giao:** `hcns giao <mã việc> --tac-nhan <tên> --buoc B2`, rồi gọi đúng Agent với một dòng: `Đọc gói <đường dẫn GOI.md> và trả JSON.`
4. **Nhận:** `hcns nhan-ket-qua <mã lần chạy>`. Máy đã lưu câu trả lời của Agent vào `ket_qua.json` thì không chép đè. Chưa có tệp đó mới ghi nguyên văn JSON vào.
5. **Agent soạn trả xong:** đọc hết bản nháp và phiếu kèm. Mục “cần người có quyền quyết”, “số do Agent đề xuất” phải nêu cho chị. Biên tập theo mục 7 của SKILL.md, tạo tệp cuối, rồi `hcns buoc-xong`. Agent báo còn thiếu thì hỏi chị đúng câu trong phiếu, nạp lại kèm câu trả lời.
   - Ô trống về nội dung (ngày hiệu lực, căn cứ, mức tiền, thời hạn) phải hỏi chị trước khi ghi xong bước soạn. Họ tên, số văn bản, chỗ ký thì để trống được, nêu rõ ai điền.
   - `--yeu-cau` chỉ ghi lời chị. Không chèn ý của mình, không bảo Agent bỏ ô trống để có “bản sạch” đem soát.
6. **Agent soát trả xong:** đạt thì `hcns buoc-xong <mã việc> <bước> --ket-qua "…"`. Chưa đạt thì sửa bản, `hcns lam-lai` bước soạn, soát lại từ đầu cả hai cổng.

Agent soát chỉ cho đạt đúng bản đã đọc. Đổi một chữ sau khi soát thì phải soát lại. Lời Agent không thay chữ ký hay lời duyệt của người có quyền.

## Khi vướng
| Lệnh báo | Làm gì |
|---|---|
| Hồ sơ chờ người trả lời | Hỏi chị đúng câu lệnh in ra. Chị trả lời rồi: `hcns tra-loi <mã lần chạy> --nguoi HCNS --bang-chung "…" --gia-tri <mã vị trí>` |
| Lỗi lần đầu do kỹ thuật (câu trích không khớp, sai định dạng, quá giờ) | Không sửa hộ, không hỏi chị: chạy `hcns chay-tiep <mã việc>` rồi giao lại cho Agent một lần |
| Lỗi lần hai, hoặc lỗi khác | Nêu lỗi cho chị. Chị đồng ý thì `hcns thu-lai <mã lần chạy> --nguoi HCNS --ly-do "…"`, rồi chạy tiếp. Tối đa hai lần thử, hết lượt thì người làm |
| `ENTITY_MISMATCH`, `SITE_MISMATCH`, `PERIOD_MISMATCH` | Nguồn khác công ty, chi nhánh hoặc kỳ. Dừng, xin đúng nguồn. Không đổi nhãn nguồn cho qua |
| `SOURCE_NOT_APPROVED`, `SOURCE_EXPIRED`, `SOURCE_STALE` | Nguồn chưa duyệt, hết hiệu lực hoặc quá cũ. Báo chị cần bản nào |
| `ALREADY_REVIEWED` | Đúng bản này đã soát và chưa đạt. Sửa bản rồi ghi lại bước soạn. Agent soát kết luận DỪNG thì chỉ Giám đốc, Tổng Giám đốc trả lời được bằng `tra-loi` |
| `SOURCE_TOO_BIG`, `PACKAGE_TOO_BIG` | Thêm `--loc`, hoặc chỉ nạp phần cần dùng |
| Nguồn đổi sau khi nạp | Nạp lại phiếu, chạy tiếp. Kết quả của bản cũ không dùng nữa |

## Bài Page
Agent `viet-dang-tin-tuyen-dung` không dùng gói `GOI.md`. Lời giao chỉ gồm: VIẾT hoặc ĐĂNG, mã việc, yêu cầu của chị.
1. **Viết:** nhận việc trước (02F, hoặc 02A với tin mời nộp hồ sơ), rồi giao Agent VIẾT. Nhận tệp về, đọc lại, `hcns buoc-xong` bước soạn kèm tệp.
2. **Duyệt nội dung**, rồi **cho phép đăng**: hai lần `trinh`, cùng một `--tep`. Người quyết theo sổ in ra. Khi ghi cho phép đăng, `--quyet-dinh` phải có giờ từng bài: `Cho đăng T1C lúc 19:30 ngày 02/01/2027`. Chị chưa nói giờ thì hỏi, không tự điền.
3. **Đăng:** giao Agent ĐĂNG. Facebook giữ lịch, máy không cần bật. Sau giờ đăng chạy `hcns dang-bai <mã> --doi-chieu`; thấy đúng bài thì sổ tự ghi xong bước đăng kèm liên kết.
4. **Đóng tuyển:** sửa `DOT_TUYEN_DANG_MO.md`, rồi `hcns dang-bai <mã> --huy <mã bài>` cho từng bài đã hẹn mà chưa lên.

Lệnh báo đăng Page thật đang tắt hoặc chưa có khóa: đưa chị phần chữ để tự đăng như cũ. Không tự bật `cau_hinh/dang_bai.toml`, không nhận khóa Page trong khung chat. Bài có ảnh: người đăng tự đăng.

## Bàn giao
Kết quả chuyển cho người khác thì sinh mã `BG-<mã lần chạy>`. "Đã chuyển" chưa phải "đã nhận". Bên nhận nói rõ đã nhận thì
`hcns nhan-ban-giao <mã> --nguoi "<chức danh>" --bang-chung "…"`; trả lại thì `hcns tra-ban-giao`. Bàn giao bắt buộc chưa được nhận thì việc chưa hoàn tất được.

## Phiếu đầu vào
Khuôn ở `_VAN_HANH_HCNS/hop_dong/dau_vao.v1.json`; ví dụ phần `payload` của từng tác nhân ở `_VAN_HANH_HCNS/hop_dong/vi_du/<mã>.json`.

```json
{"nguon": [{"ref": "CONG-GOC-2026-12-v1", "loai": "DL17.CONG_GOC", "tep": "goc.json", "phap_nhan": "MAY", "don_vi": "MAY-HN",
            "ky": "2026-12", "trang_thai": "KHONG_AP_DUNG", "cap_nhat": "2027-01-04"}],
 "payload": {"doi-soat-cong": {"ky": "2026-12", "goc": [], "xac_nhan": []}}}
```

- `loai` là mã trong `_VAN_HANH_HCNS/nguon_chuan/sources.csv`. Tệp nguồn đặt cạnh phiếu, trong thư mục hạn chế của việc.
- Chép số từ bảng gốc, giữ ô trống là `null`, không điền 0. Không có dữ liệu thì không lập phiếu.

## Tự động hóa
`hcns tu-dong xem` cho biết từng tác vụ đã cấu hình, đã thử, đã bật, đã quan sát chạy hay chưa. Nói đúng bốn mức này, không gộp thành "đang chạy".
Bật, tắt, tạo lịch Windows: chỉ khi chị nói rõ. Không tự đặt lịch.

## Dashboard
Chị nói "Mở Dashboard": chạy nền `_CONG_CU/.venv/Scripts/python.exe _VAN_HANH_HCNS/dashboard/may_chu.py`, đưa chị địa chỉ in ra, nói rõ đây là dữ liệu giả.
Sổ thật: chị bấm `_VAN_HANH_HCNS/MO_DASHBOARD_SO_THAT.cmd`, tự gõ khóa. Không hỏi, không nhận, không ghi khóa của chị.
