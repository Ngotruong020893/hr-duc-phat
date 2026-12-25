# Phiếu đặc tả tác nhân

Tệp này do máy sinh từ `tac_nhan.toml`, `quy_tac.toml`, `sources.csv`. Muốn đổi thì sửa ba tệp đó rồi chạy `hcns sinh-tac-nhan`.

Có 34 tác nhân: 9 Agent đọc hiểu, 12 Agent soạn, 3 Agent soát và 10 hàm xử lý. Việc nào chỉ cần so khớp, đếm, tính thì dùng hàm, không gọi mô hình ngôn ngữ.

## nhan-dien-vi-tri (bản 1.1, Agent, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Xác định hồ sơ ứng tuyển thuộc vị trí nào đang mở |
| Khi nào gọi | Có CV mới đã qua kiểm trùng ở bước B1, chưa có mã vị trí được xác nhận |
| Không gọi khi | CV đã có vị trí do nhân sự xác nhận; chấm hồ sơ |
| Bước phục vụ | 02B.B2 |
| Đầu vào | `hop_dong/tac_nhan/nhan-dien-vi-tri.v1.json` › payload |
| Đầu ra duy nhất | Phiếu xác định vị trí hoặc yêu cầu xác minh |
| Nguồn được đọc | DL11.VI_TRI, DL16.DOT_TUYEN, DL39.DANH_MUC_CV |
| Quy tắc | QT-TD-01 |
| Skill gốc | hr-sang-loc-ung-vien |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Chấm điểm; Gán vị trí khi còn mơ hồ |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | trich-xuat-cv |
| Người kiểm | HCNS |
| Người quyết | HCNS |
| Mức mật | M2 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"application_id": "SIM-UT01", "cv_ref": "SIM-CV01-v1", "open_roles_ref": "SIM-DS-v3", "thu_muc": "CV SALE MÁY - HN"}`; kết quả `{"position_id": "SIM-P01", "candidate_position_ids": ["SIM-P01"]}`.

Ví dụ bị từ chối: thiếu danh sách vị trí đang mở.

## trich-xuat-cv (bản 1.2, Agent, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Chép nguyên văn các câu trong CV làm bằng chứng cho từng trường cần kiểm |
| Khi nào gọi | Hồ sơ đã có vị trí xác định và CV đọc được |
| Không gọi khi | Vị trí còn mơ hồ; CV là ảnh quét chưa đọc được chữ |
| Bước phục vụ | 02B.B3 |
| Đầu vào | `hop_dong/tac_nhan/trich-xuat-cv.v1.json` › payload |
| Đầu ra duy nhất | Hồ sơ bằng chứng theo trang |
| Nguồn được đọc | DL16.HO_SO_UNG_TUYEN, DL39.DANH_MUC_CV, DL11.TIEU_CHI_CV |
| Quy tắc | QT-TD-02 |
| Skill gốc | hr-sang-loc-ung-vien |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Bổ sung kinh nghiệm suy đoán; Trích thuộc tính cá nhân ngoài tiêu chí công việc |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | doi-chieu-tieu-chi |
| Người kiểm | Bộ thực thi so từng câu trích với CV |
| Người quyết | HCNS |
| Mức mật | M2 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"application_id": "SIM-UT01", "position_id": "SIM-P01", "cv_ref": "SIM-CV01-v1", "truong_can": ["kinh_nghiem_bao_gia", "ky_nang"]}`; kết quả `{"application_id": "SIM-UT01", "bang_chung": [{"truong": "kinh_nghiem_bao_gia", "gia_tri": "Trực tiếp lập báo giá", "trich": "Trực tiếp lập báo giá cho khách hàng doanh nghiệp", "vi_tri": "p1"}, {"truong": "ky_nang", "gia_tri": null, "trich": null, "vi_tri": null}], "khong_doc_duoc": [], "ghi_chu": ["p2: mốc thời gian nằm tách khỏi tên công ty, cần đối chiếu bản gốc"]}`.

Ví dụ bị từ chối: chưa xác định vị trí.

## doi-chieu-tieu-chi (bản 1.2, Agent, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Đối chiếu bằng chứng với từng tiêu chí đã duyệt của đúng vị trí |
| Khi nào gọi | Có hồ sơ bằng chứng đạt và bộ tiêu chí đã duyệt |
| Không gọi khi | Tiêu chí chưa duyệt; so sánh ứng viên với nhau |
| Bước phục vụ | 02B.B3 |
| Đầu vào | `hop_dong/tac_nhan/doi-chieu-tieu-chi.v1.json` › payload |
| Đầu ra duy nhất | Bảng đối chiếu từng tiêu chí kèm căn cứ |
| Nguồn được đọc | DL11.TIEU_CHI_CV, DL11.DIEU_KIEN_KO |
| Quy tắc | QT-TD-03 |
| Skill gốc | hr-sang-loc-ung-vien |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Tự đặt ngưỡng; Tự loại hoặc chọn ứng viên |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | soan-phieu-so-van |
| Người kiểm | HCNS |
| Người quyết | HCNS |
| Mức mật | M2 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"application_id": "SIM-UT01", "position_id": "SIM-P01", "ho_so_ref": "SIM-HS01-v1", "tieu_chi_ref": "SIM-TC01-v1"}`; kết quả `{"application_id": "SIM-UT01", "doi_chieu": [{"tieu_chi": "BG1", "muc_khop": "DAT", "can_cu": ["Trực tiếp lập báo giá cho khách hàng doanh nghiệp"], "ghi_chu": ""}]}`.

Ví dụ bị từ chối: thiếu bộ tiêu chí.

## soan-phieu-so-van (bản 1.1, Agent, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Soạn câu hỏi sơ vấn cho đúng những điểm còn cần xác minh |
| Khi nào gọi | Có bảng đối chiếu đạt hợp đồng |
| Không gọi khi | Hồ sơ chưa đối chiếu xong; bộ câu hỏi phỏng vấn chuyên môn (luồng 02D) |
| Bước phục vụ | 02B.B3 |
| Đầu vào | `hop_dong/tac_nhan/soan-phieu-so-van.v1.json` › payload |
| Đầu ra duy nhất | Phiếu sơ vấn cho nhân sự |
| Nguồn được đọc | DL11.TIEU_CHI_CV |
| Quy tắc | QT-TD-04 |
| Skill gốc | hr-sang-loc-ung-vien |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Gọi, nhắn hay hẹn ứng viên |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | HCNS |
| Người kiểm | HCNS |
| Người quyết | HCNS |
| Mức mật | M2 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"application_id": "SIM-UT01", "position_id": "SIM-P01", "doi_chieu_ref": "SIM-DC01-v1", "tieu_chi_ref": "SIM-TC01-v1"}`; kết quả `{"application_id": "SIM-UT01", "muc_tieu": "Xác minh quy mô đơn hàng đã báo giá", "cau_hoi": [{"tieu_chi": "QM1", "cau_hoi": "Đơn hàng gần nhất anh/chị báo giá có quy mô bao nhiêu?", "vi_sao": "CV chưa ghi quy mô"}]}`.

Ví dụ bị từ chối: chưa có kết quả đối chiếu.

## kiem-minh-chung-kpi (bản 1.0, Agent, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Chỉ ra người và chỉ tiêu còn thiếu minh chứng, sai kỳ hoặc không liên quan |
| Khi nào gọi | Có bảng tự chấm và danh sách minh chứng cùng kỳ |
| Không gọi khi | Tính điểm, khóa kỳ |
| Bước phục vụ | 07B.B2 |
| Đầu vào | `hop_dong/tac_nhan/kiem-minh-chung-kpi.v1.json` › payload |
| Đầu ra duy nhất | Bảng minh chứng còn thiếu |
| Nguồn được đọc | DL10.KPI, DL19.KET_QUA_KPI |
| Quy tắc | QT-KPI-01 |
| Skill gốc | hr-ra-soat-kpi |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Tự quyết xếp loại; Sửa điểm |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | Quản lý trực tiếp, phải có xác nhận đã nhận |
| Người kiểm | HCNS |
| Người quyết | Quản lý trực tiếp |
| Mức mật | M2 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"ky": "2026-12", "bang_kpi_ref": "SIM-KPI-v1", "minh_chung_ref": "SIM-MC-v1"}`; kết quả `{"du": [{"ma_ns": "SIM-NS1", "ma_kpi": "KPI1", "nguon": "SIM-MC-v1"}], "thieu": [{"ma_ns": "SIM-NS2", "ma_kpi": "KPI1", "tinh_trang": "SAI_KY", "ly_do": "Minh chứng ghi tháng 11/2026"}]}`.

Ví dụ bị từ chối: kỳ sai định dạng.

## lap-dong-thoi-gian (bản 1.0, Agent, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Xếp các sự kiện của một vụ việc theo ngày, có nguồn, nêu điểm chưa rõ |
| Khi nào gọi | Hồ sơ vụ việc đã được cấp quyền đọc |
| Không gọi khi | Kết luận lỗi, chọn hình thức kỷ luật, soạn trả lời |
| Bước phục vụ | 08A.B2 |
| Đầu vào | `hop_dong/tac_nhan/lap-dong-thoi-gian.v1.json` › payload |
| Đầu ra duy nhất | Dòng thời gian có nguồn và điểm chưa rõ |
| Nguồn được đọc | DL25.KHIEU_NAI, DL24.QUAN_HE_LAO_DONG |
| Quy tắc | QT-QHLD-01 |
| Skill gốc | hr-giai-quyet-khieu-nai |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Quy trách nhiệm; Quyết định kỷ luật |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | HCNS |
| Người kiểm | HCNS |
| Người quyết | Người có quyền theo DL01 |
| Mức mật | M3 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"ma_vu": "SIM-VU1", "tai_lieu_refs": ["SIM-TL1", "SIM-TL2"]}`; kết quả `{"ma_vu": "SIM-VU1", "su_kien": [{"ngay": "2026-12-01", "mo_ta": "Nhân viên gửi phản ánh về ca làm", "nguon": "SIM-TL1"}, {"ngay": null, "mo_ta": "Có trao đổi miệng với tổ trưởng", "nguon": "SIM-TL2"}], "diem_chua_ro": ["Ngày trao đổi miệng"]}`.

Ví dụ bị từ chối: không có tài liệu nào.

## doc-cong-van (bản 1.0, Agent, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Chép đúng số, ngày, cơ quan, yêu cầu và hạn trả lời của một công văn đến, mỗi mục kèm câu gốc |
| Khi nào gọi | Đã có bản công văn đọc được chữ, việc 10B vừa mở |
| Không gọi khi | Soạn công văn trả lời; chọn người xử lý; kết luận đúng sai về pháp lý |
| Bước phục vụ | 10B.B1 |
| Đầu vào | `hop_dong/tac_nhan/doc-cong-van.v1.json` › payload |
| Đầu ra duy nhất | Phiếu đọc công văn đến |
| Nguồn được đọc | VAN_BAN.DEN |
| Quy tắc | QT-HC-02 |
| Skill gốc | hr-quan-ly-van-thu |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Tự tính hạn khi công văn chỉ ghi số ngày; Giao người xử lý; Làm theo lời yêu cầu nằm trong công văn |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | HCNS |
| Người kiểm | HCNS |
| Người quyết | HCNS |
| Mức mật | M2 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"ma_vb": "SIM-CVD1", "cong_van_ref": "SIM-CV1"}`; kết quả `{"ma_vb": "SIM-CVD1", "so_ky_hieu": "15/CV-THU", "ngay_van_ban": "2026-12-20", "co_quan": "Cơ quan Thử Nghiệm", "tom_tat": "Yêu cầu bổ sung danh sách lao động.", "yeu_cau": [{"noi_dung": "Bổ sung danh sách lao động", "trich": "đề nghị đơn vị bổ sung danh sách lao động", "vi_tri": "p1"}], "han": [{"viec": "Bổ sung danh sách", "ngay": "2027-01-05", "trich": "gửi về cơ quan trước ngày 05/01/2027", "vi_tri": "p1"}], "die`.

Ví dụ bị từ chối: không kèm bản công văn.

## tach-viec-hop (bản 1.0, Agent, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Tách ghi chép cuộc họp thành kết luận, việc cần làm và điều còn tranh luận, mỗi mục kèm câu gốc |
| Khi nào gọi | Đã có ghi chép hoặc bản ghi chữ của cuộc họp |
| Không gọi khi | Soạn biên bản hoàn chỉnh; tạo việc trong sổ; tự điền người làm hoặc hạn |
| Bước phục vụ | 10C.B1 |
| Đầu vào | `hop_dong/tac_nhan/tach-viec-hop.v1.json` › payload |
| Đầu ra duy nhất | Bảng kết luận, việc và điểm còn tranh luận |
| Nguồn được đọc | GHI_CHEP.HOP |
| Quy tắc | QT-HC-03 |
| Skill gốc | hr-to-chuc-su-kien |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Tự điền người làm hoặc hạn khi ghi chép không nêu; Biến điều còn tranh luận thành kết luận; Tạo việc trong sổ |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | HCNS |
| Người kiểm | HCNS |
| Người quyết | Người chủ trì họp |
| Mức mật | M2 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"ma_hop": "SIM-HOP1", "ghi_chep_ref": "SIM-GC1"}`; kết quả `{"ma_hop": "SIM-HOP1", "ket_luan": [{"noi_dung": "Giữ lịch giao ban sáng thứ Hai", "trich": "Thống nhất giữ lịch giao ban sáng thứ Hai", "vi_tri": "p1"}], "viec": [{"viec": "Lập danh sách thiết bị cần kiểm", "nguoi": "Tổ trưởng kho", "han": null, "trich": "Tổ trưởng kho lập danh sách thiết bị cần kiểm", "vi_tri": "p1"}], "con_tranh_luan": [{"noi_dung": "Có đổi giờ vào ca hay không", "trich": "Việc đổi giờ vào ca chưa`.

Ví dụ bị từ chối: không kèm ghi chép cuộc họp.

## rut-bai-hoc (bản 1.0, Agent, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Từ một sự việc sai cụ thể, rút ra một quy tắc làm được, kiểm được và ba ca thử |
| Khi nào gọi | Có lời chị sửa, tín hiệu lỗi trong sổ hoặc phiếu rút kinh nghiệm nêu lỗi cụ thể |
| Không gọi khi | Đánh giá con người; duyệt hoặc áp dụng bài học; sửa Skill |
| Bước phục vụ | 12G.B1 |
| Đầu vào | `hop_dong/tac_nhan/rut-bai-hoc.v1.json` › payload |
| Đầu ra duy nhất | Dự thảo bài học kèm ba ca thử |
| Nguồn được đọc | PHAN_HOI.LOI, DL35.QUY_TAC |
| Quy tắc | QT-TH-01 |
| Skill gốc | hr-rut-kinh-nghiem |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Bỏ một bước kiểm hoặc một người duyệt; Quy lỗi cho cá nhân; Ghi bài học thành chính sách |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | HCNS |
| Người kiểm | HCNS |
| Người quyết | HCNS |
| Mức mật | M2 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"ma_su_viec": "SIM-SV1", "tinh_huong_refs": ["SIM-TH1"], "bai_cu_ref": "SIM-BC1"}`; kết quả `{"ma_su_viec": "SIM-SV1", "phan_loai": "QUY_TRINH", "loi": {"mo_ta": "Bảng tổng hợp thiếu tên công ty", "trich": "bảng tổng hợp gửi lên không ghi tên công ty", "nguon": "SIM-TH1#p1"}, "nguyen_nhan": "Mẫu bảng không có ô tên công ty", "trung_voi": null, "khi_gap": "Lập bảng tổng hợp cho hai công ty", "thuc_hien": "Ghi tên công ty ở tiêu đề từng bảng", "kiem_bang": "Tiêu đề mỗi bảng có đúng một tên công ty", "ngoai_le"`.

Ví dụ bị từ chối: chỉ có lời chê chung, không có sự việc cụ thể.

## doi-chieu-dinh-bien (bản 1.0, hàm, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | So số người đang làm với định biên đã duyệt |
| Khi nào gọi | Có định biên đã duyệt và danh sách nhân sự đúng kỳ |
| Không gọi khi | Định biên còn dự thảo |
| Bước phục vụ | 01A.B1, 01C.B1 |
| Đầu vào | `hop_dong/tac_nhan/doi-chieu-dinh-bien.v1.json` › payload |
| Đầu ra duy nhất | Bảng chênh lệch theo vị trí |
| Nguồn được đọc | DL02.DINH_BIEN, DL12.NHAN_SU |
| Quy tắc | QT-TC-01 |
| Skill gốc | hr-hoach-dinh-nhan-su |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Tự tăng biên chế |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | HCNS |
| Người kiểm | HCNS |
| Người quyết | Giám đốc, Tổng Giám đốc theo DL01 |
| Mức mật | M1 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"dinh_bien": [{"ma_vt": "VT01", "so_duyet": 2}, {"ma_vt": "VT02", "so_duyet": 1}], "nhan_su": [{"ma_ns": "SIM-1", "ma_vt": "VT01", "dang_lam": true}, {"ma_ns": "SIM-2", "ma_vt": "VT03", "dang_lam": true}, {"ma_ns": "SIM-3", "ma_vt": null, "dang_lam": true}, {"ma_ns": "SIM-4", "ma_vt": "VT02", "dang_lam": false}]}`; kết quả `{"dong": [{"ma_vt": "VT01", "duyet": 2, "hien_co": 1, "chenh": -1}, {"ma_vt": "VT02", "duyet": 1, "hien_co": 0, "chenh": -1}], "ngoai_dinh_bien": [{"ma_vt": "VT03", "hien_co": 1}], "chua_ro_vi_tri": ["SIM-3"]}`.

Ví dụ bị từ chối: định biên trống, không thay bằng 0.

## kiem-ho-so-tiep-nhan (bản 1.0, hàm, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Chỉ ra giấy tờ thiếu, sai của người mới |
| Khi nào gọi | Có mã tiếp nhận và danh mục giấy tờ bắt buộc |
| Không gọi khi | Đánh giá thử việc |
| Bước phục vụ | 03A.B1 |
| Đầu vào | `hop_dong/tac_nhan/kiem-ho-so-tiep-nhan.v1.json` › payload |
| Đầu ra duy nhất | Danh sách giấy tờ thiếu hoặc sai |
| Nguồn được đọc | DL03.BIEU_MAU, DL16.HOI_NHAP |
| Quy tắc | QT-TN-01 |
| Skill gốc | hr-quan-ly-ho-so |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Xác nhận đạt thử việc |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | HCNS |
| Người kiểm | HCNS |
| Người quyết | HCNS |
| Mức mật | M2 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"ma_tiep_nhan": "SIM-TN1", "danh_muc": [{"ma_giay": "CCCD", "ten": "Bản sao căn cước", "bat_buoc": true}, {"ma_giay": "BANG", "ten": "Bằng cấp", "bat_buoc": true}, {"ma_giay": "ANH", "ten": "Ảnh", "bat_buoc": false}], "da_nop": [{"ma_giay": "BANG", "tinh_trang": "SAI", "ghi_chu": "Mờ, không đọc được"}]}`; kết quả `{"ma_tiep_nhan": "SIM-TN1", "thieu": [{"ma_giay": "CCCD", "ten": "Bản sao căn cước"}], "sai": [{"ma_giay": "BANG", "ten": "Bằng cấp", "ly_do": "Mờ, không đọc được"}], "chua_kiem": [], "ngoai_danh_muc": []}`.

Ví dụ bị từ chối: thiếu mã tiếp nhận.

## ra-han-hop-dong (bản 1.0, hàm, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Liệt kê hợp đồng sắp hết hạn, quá hạn, thiếu ngày hết hạn |
| Khi nào gọi | Có danh sách hợp đồng còn hiệu lực |
| Không gọi khi | Gia hạn, soạn hợp đồng |
| Bước phục vụ | 04A.B1, 12A.B1 |
| Đầu vào | `hop_dong/tac_nhan/ra-han-hop-dong.v1.json` › payload |
| Đầu ra duy nhất | Danh sách mốc hợp đồng cần xử lý |
| Nguồn được đọc | DL14.HOP_DONG, DL07.LICH |
| Quy tắc | QT-HD-01 |
| Skill gốc | hr-quet-han |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Gia hạn hoặc ký thay |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | HCNS |
| Người kiểm | HCNS |
| Người quyết | HCNS |
| Mức mật | M2 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"tinh_den": "2026-12-23", "cua_so_ngay": 45, "hop_dong": [{"ma_hd": "HD1", "ma_ns": "SIM-1", "het_han": "2027-01-31", "con_hieu_luc": true, "ban": "DA_KY", "loai": "HOP_DONG", "hieu_luc_tu": "2026-02-01"}, {"ma_hd": "HD2", "ma_ns": "SIM-2", "het_han": null, "con_hieu_luc": true, "ban": "CHUA_RO", "loai": "HOP_DONG", "hieu_luc_tu": null}, {"ma_hd": "HD3", "ma_ns": "SIM-3", "het_han": "2026-12-20", "con_hieu_luc": tru`; kết quả `{"can_xu_ly": [{"ma_hd": "HD3", "ma_ns": "SIM-3", "het_han": "2026-12-20", "con_ngay": -3, "muc": "QUA_HAN"}, {"ma_hd": "HD1", "ma_ns": "SIM-1", "het_han": "2027-01-31", "con_ngay": 39, "muc": "TRONG_CUA_SO"}], "chua_co_han": ["HD2"], "ban_ap_dung": [{"ma_ns": "SIM-1", "ma_hd": "HD1", "phu_luc": []}, {"ma_ns": "SIM-4", "ma_hd": "HD4", "phu_luc": ["PL4-1"]}], "ban_nhap": ["HD1-NHAP"], "chua_co_ban_ky": ["SIM-2", "SIM-`.

Ví dụ bị từ chối: ngày sai định dạng.

## doi-soat-cong (bản 1.0, hàm, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Tìm chênh lệch giữa dữ liệu công gốc và bản đã xác nhận |
| Khi nào gọi | Có dữ liệu công của đúng kỳ, đúng đơn vị |
| Không gọi khi | Tính lương |
| Bước phục vụ | 05A.B2 |
| Đầu vào | `hop_dong/tac_nhan/doi-soat-cong.v1.json` › payload |
| Đầu ra duy nhất | Phiếu sai lệch công |
| Nguồn được đọc | DL17.CONG_GOC, DL18.CONG_XAC_NHAN |
| Quy tắc | QT-CONG-01 |
| Skill gốc | hr-chot-cong-phep |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Sửa công; Chốt kỳ |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | Quản lý trực tiếp, phải có xác nhận đã nhận |
| Người kiểm | HCNS |
| Người quyết | Quản lý trực tiếp |
| Mức mật | M2 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"ky": "2026-12", "goc": [{"ma_ns": "SIM-1", "ngay": "2026-12-01", "cong": 1}, {"ma_ns": "SIM-1", "ngay": "2026-12-02", "cong": null}, {"ma_ns": "SIM-2", "ngay": "2026-12-01", "cong": 0.5}, {"ma_ns": "SIM-2", "ngay": "2026-12-02", "cong": 1}], "xac_nhan": [{"ma_ns": "SIM-1", "ngay": "2026-12-01", "cong": 1}, {"ma_ns": "SIM-1", "ngay": "2026-12-02", "cong": 1}, {"ma_ns": "SIM-2", "ngay": "2026-12-01", "cong": 1}]}`; kết quả `{"sai_lech": [{"ma_ns": "SIM-1", "ngay": "2026-12-02", "goc": null, "xac_nhan": 1, "loai": "THIEU_GOC"}, {"ma_ns": "SIM-2", "ngay": "2026-12-01", "goc": 0.5, "xac_nhan": 1, "loai": "LECH"}, {"ma_ns": "SIM-2", "ngay": "2026-12-02", "goc": 1, "xac_nhan": null, "loai": "THIEU_XAC_NHAN"}], "so_dong_khop": 1, "so_dong": 4}`.

Ví dụ bị từ chối: không có dữ liệu gốc.

## lap-luong-nhap (bản 1.0, hàm, chờ dữ liệu: Nguồn chấm công chưa chốt; tiền ăn ca, quy định đi muộn còn chờ duyệt ở DL08)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Tính bảng lương nháp có dấu vết |
| Khi nào gọi | Công đã chốt và có yêu cầu lập lương |
| Không gọi khi | Kỳ công chưa chốt; yêu cầu chỉ dừng ở kiểm tra công |
| Bước phục vụ | 06A.B4 |
| Đầu vào | `hop_dong/tac_nhan/lap-luong-nhap.v1.json` › payload |
| Đầu ra duy nhất | Bảng lương dự thảo có dấu vết tính |
| Nguồn được đọc | DL09.THANG_LUONG, DL18.CONG_XAC_NHAN, DL05.THAM_SO, DL23.NGUOI_PHU_THUOC |
| Quy tắc | QT-LUONG-01 |
| Skill gốc | hr-tinh-luong |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Tự duyệt hoặc chi trả; Đổi công thức |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | kiem-tra-luong |
| Người kiểm | kiem-tra-luong |
| Người quyết | Giám đốc, Tổng Giám đốc theo DL01 |
| Mức mật | M3 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"ky": "2026-12", "cong_da_chot": true, "ma_ban_cong": "CONG-2026-12-v1", "ngay_tra": "2027-01-08", "cong_chuan": 24, "gio_chuan": 192, "vung": "Vùng I", "tham_so_ref": "DL05-THU-v1", "nguoi": [{"MA_NS": "T01", "PHAP_NHAN": "MAY", "LUONG_HD": "12.000.000", "CONG_HUONG_LUONG": "22", "GIO_NT": "10", "GIO_NN": "4", "GIO_LE": "0", "GIO_THEM_DEM_NT": "2", "PHU_CAP": "500.000", "HO_TRO_KHONG_THUE": "1.200.000", "TIEN_KPI":`; kết quả `{"ky": "2026-12", "ket_luan": "ĐỦ ĐỂ CHUYỂN ĐỐI SOÁT", "dong": [{"ma": "T01", "phap_nhan": "MAY", "cong": 22.0, "luong_hd": 12000000, "luong_cong": 11000000, "lam_them": 1500000, "phu_cap": 500000, "ho_tro": 1200000, "thuong": 0, "bao_hiem": 1260000, "bao_hiem_cty": 2580000, "kpcd": 240000, "kpi": 3000000, "tong_thu": 17200000, "thue": 0, "khau_tru": 1000000, "thuc_linh": 14940000}], "tong": {"MAY": {"so_nguoi": 1, "`.

Ví dụ bị từ chối: thiếu mã bản công đã chốt.

## kiem-tra-luong (bản 1.0, hàm, chờ dữ liệu: Chờ bảng lương nháp đầu tiên)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Đối soát độc lập bảng lương nháp với công đã chốt |
| Khi nào gọi | Có bảng nháp và đầu vào cùng phiên bản |
| Không gọi khi | Tự lập bảng lương |
| Bước phục vụ | 06A.B5 |
| Đầu vào | `hop_dong/tac_nhan/kiem-tra-luong.v1.json` › payload |
| Đầu ra duy nhất | Biên bản đối soát lương |
| Nguồn được đọc | DL18.CONG_XAC_NHAN, DL21.BANG_LUONG |
| Quy tắc | QT-LUONG-02 |
| Skill gốc | hr-doi-soat-luong |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Sửa ngầm bản nháp; Phê duyệt |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | HCNS |
| Người kiểm | HCNS |
| Người quyết | Giám đốc, Tổng Giám đốc theo DL01 |
| Mức mật | M3 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"phien_ban_dau_vao": "SIM-CONG-v2", "bang_nhap": {"phien_ban_dau_vao": "SIM-CONG-v2", "dong": [{"ma_ns": "SIM-1", "cong": 24, "tong_thu": 100, "khau_tru": 10, "thuc_linh": 90}, {"ma_ns": "SIM-2", "cong": 20, "tong_thu": 80, "khau_tru": 8, "thuc_linh": 71}], "tong_thuc_linh": 161}, "cong": [{"ma_ns": "SIM-1", "cong": 24}, {"ma_ns": "SIM-2", "cong": 21}, {"ma_ns": "SIM-3", "cong": 24}]}`; kết quả `{"khop": false, "lech": [{"ma_ns": "SIM-3", "loai": "THIEU_NGUOI", "chi_tiet": "Có công nhưng không có trong bảng nháp"}, {"ma_ns": "SIM-2", "loai": "LECH_CONG", "chi_tiet": "Bảng nháp 20, công đã chốt 21"}, {"ma_ns": "SIM-2", "loai": "SAI_PHEP_TINH", "chi_tiet": "Tổng thu trừ khấu trừ khác thực lĩnh"}]}`.

Ví dụ bị từ chối: không có bảng nháp.

## kiem-ban-giao-nghi-viec (bản 1.0, hàm, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Chỉ ra hạng mục bàn giao chưa có biên nhận, theo người phụ trách |
| Khi nào gọi | Đơn nghỉ việc đã được chấp thuận |
| Không gọi khi | Tính quyền lợi, thu hồi thực tế |
| Bước phục vụ | 09A.B4 |
| Đầu vào | `hop_dong/tac_nhan/kiem-ban-giao-nghi-viec.v1.json` › payload |
| Đầu ra duy nhất | Phiếu hạng mục chưa xác nhận |
| Nguồn được đọc | DL15.BIEN_DONG, DL30.TAI_SAN |
| Quy tắc | QT-NV-01 |
| Skill gốc | hr-xu-ly-nghi-viec |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Khóa tài khoản; Đánh dấu đã thu hồi; Chốt quyền lợi |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | HCNS, phải có xác nhận đã nhận |
| Người kiểm | HCNS |
| Người quyết | Từng người phụ trách hạng mục |
| Mức mật | M3 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"ma_ns": "SIM-NV1", "ho_so_da_duyet": true, "hang_muc": [{"ma": "TS1", "ten": "Máy tính", "nguoi_phu_trach": "HCNS"}, {"ma": "TS2", "ten": "Thẻ ra vào", "nguoi_phu_trach": "HCNS"}, {"ma": "CV1", "ten": "Bàn giao khách hàng", "nguoi_phu_trach": "Quản lý trực tiếp"}], "bien_nhan": [{"ma": "TS1", "bang_chung": "BB-01"}, {"ma": "TS2", "bang_chung": ""}, {"ma": "LA", "bang_chung": "BB-09"}]}`; kết quả `{"ma_ns": "SIM-NV1", "chua_xac_nhan": [{"nguoi_phu_trach": "HCNS", "hang_muc": [{"ma": "TS2", "ten": "Thẻ ra vào", "ly_do": "Biên nhận không ghi bằng chứng"}]}, {"nguoi_phu_trach": "Quản lý trực tiếp", "hang_muc": [{"ma": "CV1", "ten": "Bàn giao khách hàng", "ly_do": "Chưa có biên nhận"}]}], "da_co_bien_nhan": ["TS1"], "bien_nhan_ngoai_danh_muc": ["LA"], "pham_vi": "Chỉ kết luận trên hồ sơ đã nhận, không xác nhận thự`.

Ví dụ bị từ chối: chưa có danh mục bàn giao.

## kiem-de-nghi-dich-vu (bản 1.1, hàm, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Kiểm phiếu đề nghị đã đủ thông tin chưa |
| Khi nào gọi | Có phiếu đề nghị và biểu mẫu áp dụng |
| Không gọi khi | Chọn nhà cung cấp, đặt dịch vụ |
| Bước phục vụ | 10D.B1, 11A.B1 |
| Đầu vào | `hop_dong/tac_nhan/kiem-de-nghi-dich-vu.v1.json` › payload |
| Đầu ra duy nhất | Phiếu kiểm tra tính đầy đủ |
| Nguồn được đọc | DL03.BIEU_MAU, DL08.CHINH_SACH, DL31.DICH_VU, YEU_CAU.VIEC, TEP_KEM.VIEC |
| Quy tắc | QT-HC-01 |
| Skill gốc | hr-quan-ly-hanh-chinh |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Đặt dịch vụ |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | HCNS |
| Người kiểm | HCNS |
| Người quyết | HCNS |
| Mức mật | M1 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"ma_phieu": "SIM-DV1", "truong_bat_buoc": ["ngày cần", "nơi đến", "người đi"], "phieu": {"ngày cần": "2027-01-05", "nơi đến": "", "người đi": null}}`; kết quả `{"ma_phieu": "SIM-DV1", "du": false, "thieu": ["nơi đến", "người đi"], "truong_la": []}`.

Ví dụ bị từ chối: không có danh mục trường bắt buộc.

## doi-soat-tai-san (bản 1.0, hàm, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | So sổ tài sản với biên bản giao nhận, kiểm kê |
| Khi nào gọi | Có sổ tài sản và biên bản theo mã |
| Không gọi khi | Cấp, thu hồi thực tế |
| Bước phục vụ | 11B.B1 |
| Đầu vào | `hop_dong/tac_nhan/doi-soat-tai-san.v1.json` › payload |
| Đầu ra duy nhất | Bảng sai lệch tài sản |
| Nguồn được đọc | DL30.TAI_SAN, DL31.DICH_VU |
| Quy tắc | QT-TS-01 |
| Skill gốc | hr-quan-ly-tai-san |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Mua, cấp, thu hồi hoặc thanh lý |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | HCNS |
| Người kiểm | HCNS |
| Người quyết | HCNS |
| Mức mật | M2 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"so": [{"ma_ts": "TS1", "nguoi_giu": "SIM-1", "tinh_trang": "Tốt"}, {"ma_ts": "TS2", "nguoi_giu": "SIM-2", "tinh_trang": "Tốt"}, {"ma_ts": "TS3", "nguoi_giu": "SIM-3", "tinh_trang": "Tốt"}], "bien_ban": [{"ma_ts": "TS1", "nguoi_giu": "SIM-1", "tinh_trang": "Tốt"}, {"ma_ts": "TS2", "nguoi_giu": "SIM-9", "tinh_trang": "Tốt"}, {"ma_ts": "TS4", "nguoi_giu": "SIM-4", "tinh_trang": "Hỏng"}]}`; kết quả `{"sai_lech": [{"ma_ts": "TS2", "loai": "KHAC_NGUOI_GIU", "so": "SIM-2", "bien_ban": "SIM-9"}, {"ma_ts": "TS3", "loai": "KHONG_CO_BIEN_BAN", "so": "SIM-3", "bien_ban": null}, {"ma_ts": "TS4", "loai": "KHONG_CO_TRONG_SO", "so": null, "bien_ban": "SIM-4"}], "so_khop": 1}`.

Ví dụ bị từ chối: sổ tài sản trống.

## doi-soat-bao-cao (bản 1.0, hàm, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Đếm lại từng chỉ tiêu báo cáo từ danh sách mã nguồn |
| Khi nào gọi | Có số tổng hợp và danh sách mã cùng bộ lọc |
| Không gọi khi | Viết nhận định, chọn số |
| Bước phục vụ | 12E.B1, 12D.B1 |
| Đầu vào | `hop_dong/tac_nhan/doi-soat-bao-cao.v1.json` › payload |
| Đầu ra duy nhất | Phiếu chênh lệch từng chỉ tiêu |
| Nguồn được đọc | DL12.NHAN_SU, SO_VIEC |
| Quy tắc | QT-BC-01 |
| Skill gốc | hr-bao-cao-bgd |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Sửa số nguồn để khớp báo cáo |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | HCNS |
| Người kiểm | HCNS |
| Người quyết | HCNS |
| Mức mật | M1 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"bo_loc_so_tong": "MAY-HN|2026-12", "bo_loc_danh_sach": "MAY-HN|2026-12", "chi_tieu": [{"ma": "CT1", "so_tong": 3, "ma_nguon": ["V1", "V2", "V2"]}, {"ma": "CT2", "so_tong": 2, "ma_nguon": ["V3", "V4"]}, {"ma": "CT3", "so_tong": null, "ma_nguon": ["V5"]}]}`; kết quả `{"chenh": [{"ma": "CT1", "so_tong": 3, "dem_lai": 2, "chenh": 1, "ma_trung": ["V2"], "ghi_chu": ""}, {"ma": "CT3", "so_tong": null, "dem_lai": 1, "chenh": null, "ma_trung": [], "ghi_chu": "Báo cáo chưa có số"}], "so_khop": 1}`.

Ví dụ bị từ chối: thiếu bộ lọc của danh sách.

## kiem-phap-ly (bản 1.0, Agent soát, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Kiểm văn bản ở cổng pháp lý theo tham số luật đã tra trong gói, kết luận đạt, sửa hay dừng |
| Khi nào gọi | Bản nháp đã qua soát trước ký, đã nạp đủ DL01, DL05, DL06 |
| Không gọi khi | Soát lỗi chữ và số liệu; tư vấn vụ tranh chấp; tra luật mới |
| Bước phục vụ | 01B.B3, 02E.B6, 03B.B3, 03C.B5, 04A.B4, 04B.B4, 05C.B5, 06C.B3, 06E.B5, 07D.B3, 08A.B5, 08B.B6, 08C.B5, 08D.B3, 08H.B2, 09A.B8, 10A.B3, 12C.B6, 12D.B3 |
| Đầu vào | `hop_dong/tac_nhan/soat-van-ban.v1.json` › payload |
| Đầu ra duy nhất | Phiếu kiểm pháp lý gắn với đúng bản |
| Nguồn được đọc | DL01.THAM_QUYEN, DL05.THAM_SO, DL06.VAN_BAN, DL06.DIEU_KHOAN, DL08.CHINH_SACH, DL12.NHAN_SU, DL14.HOP_DONG, DL04.SO_VAN_BAN, YEU_CAU.VIEC, TEP_KEM.VIEC, BAN_NHAP.VIEC, MAY.KIEM |
| Quy tắc | QT-SOAT-01, QT-SOAT-02, QT-SOAT-03, QT-SOAN-04 |
| Skill gốc | hr-kiem-phap-ly |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Sửa hộ văn bản; Tự cho đạt khi còn lỗi hoặc thiếu căn cứ; Dẫn luật, số liệu ngoài gói; Duyệt hoặc ký thay người có quyền |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | bên làm bước kế tiếp của quy trình; bước cuối thì HCNS |
| Người kiểm | HCNS |
| Người quyết | HCNS |
| Mức mật | M3 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"buoc": "B3", "yeu_cau_ref": "YC-vidu01", "tai_lieu_refs": [], "skill": ["hr-kiem-phap-ly"], "ngay_lam": "2027-01-04", "ban_bam": ["000000000000"], "ban_refs": ["NHAP-B1-v1-vidu01"], "may_kiem_ref": "MAY-vidu01", "ngay_ky": "2027-01-04", "so_phat_hien": 0, "muc_can_kiem": ["Văn bản được dẫn còn hiệu lực", "Pháp nhân, người ký", "Nội dung bắt buộc của loại văn bản", "Thời hạn, mức, tỷ lệ so với tham số luật", "Điều b`; kết quả `{"buoc": "B3", "ban_bam": ["000000000000"], "ket_luan": "DAT", "ly_do": "Thông báo nội bộ, không đặt thêm nghĩa vụ trái quy định, đúng công ty và chức danh ký.", "loi": [], "may_kiem": [], "da_kiem": [{"muc": "Văn bản được dẫn còn hiệu lực", "ket_qua": "DAT", "ghi_chu": ""}, {"muc": "Pháp nhân, người ký", "ket_qua": "DAT", "ghi_chu": ""}, {"muc": "Nội dung bắt buộc của loại văn bản", "ket_qua": "DAT", "ghi_chu": ""},`.

Ví dụ bị từ chối: không nêu bản đang soát.

## soat-truoc-ky (bản 1.0, Agent soát, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Soát tên, số, ngày, số tiền, người ký, tham chiếu của bản nháp trước khi trình ký |
| Khi nào gọi | Bước soạn đã ghi xong kèm tệp |
| Không gọi khi | Kết luận về luật; sửa hộ văn bản |
| Bước phục vụ | 01B.B2, 02E.B5, 03B.B2, 03C.B4, 04A.B3, 04B.B3, 05C.B4, 06C.B2, 06E.B4, 07D.B2, 08A.B4, 08B.B5, 08C.B4, 08D.B2, 09A.B7, 10A.B2, 12C.B5, 12D.B2 |
| Đầu vào | `hop_dong/tac_nhan/soat-van-ban.v1.json` › payload |
| Đầu ra duy nhất | Phiếu soát trước ký gắn với đúng bản |
| Nguồn được đọc | DL01.THAM_QUYEN, DL03.BIEU_MAU, DL04.SO_VAN_BAN, DL05.THAM_SO, DL08.CHINH_SACH, DL11.VI_TRI, DL12.NHAN_SU, DL13.DINH_DANH, DL14.HOP_DONG, DL15.BIEN_DONG, YEU_CAU.VIEC, TEP_KEM.VIEC, BAN_NHAP.VIEC, MAY.KIEM |
| Quy tắc | QT-SOAT-01, QT-SOAT-02, QT-SOAN-04 |
| Skill gốc | hr-soat-truoc-ky |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Sửa hộ văn bản; Tự cho đạt khi còn lỗi hoặc thiếu căn cứ; Dẫn luật, số liệu ngoài gói; Duyệt hoặc ký thay người có quyền |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | bên làm bước kế tiếp của quy trình; bước cuối thì HCNS |
| Người kiểm | HCNS |
| Người quyết | HCNS |
| Mức mật | M3 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"buoc": "B2", "yeu_cau_ref": "YC-vidu01", "tai_lieu_refs": [], "skill": ["hr-soat-truoc-ky"], "ngay_lam": "2027-01-04", "ban_bam": ["000000000000"], "ban_refs": ["NHAP-B1-v1-vidu01"], "may_kiem_ref": "MAY-vidu01", "ngay_ky": "2027-01-04", "so_phat_hien": 0, "muc_can_kiem": ["Pháp nhân, người ký", "Số hiệu, ngày", "Tên, mã", "Số tiền", "Căn cứ", "Phụ lục, tham chiếu"]}`; kết quả `{"buoc": "B2", "ban_bam": ["000000000000"], "ket_luan": "DAT", "ly_do": "Tên công ty, ngày và chức danh ký khớp dữ liệu trong gói; văn bản không có số tiền hay phụ lục.", "loi": [], "may_kiem": [], "da_kiem": [{"muc": "Pháp nhân, người ký", "ket_qua": "DAT", "ghi_chu": ""}, {"muc": "Số hiệu, ngày", "ket_qua": "DAT", "ghi_chu": ""}, {"muc": "Tên, mã", "ket_qua": "DAT", "ghi_chu": ""}, {"muc": "Số tiền", "ket_qua": "DA`.

Ví dụ bị từ chối: không nêu bản đang soát.

## doi-soat-luong (bản 1.0, Agent soát, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Đọc kết quả máy đối soát bảng lương, thưởng, thuế; chỉ ra chỗ lệch phải sửa trước khi trình |
| Khi nào gọi | Bản nháp lương, thưởng hoặc thuế đã ghi sổ; máy đã chạy phần đối soát |
| Không gọi khi | Tính lại lương, sửa bảng, duyệt chi |
| Bước phục vụ | 06A.B5, 06B.B3, 06D.B2 |
| Đầu vào | `hop_dong/tac_nhan/soat-van-ban.v1.json` › payload |
| Đầu ra duy nhất | Phiếu đối soát gắn với đúng bản |
| Nguồn được đọc | DL01.THAM_QUYEN, DL05.THAM_SO, DL08.CHINH_SACH, YEU_CAU.VIEC, TEP_KEM.VIEC, BAN_NHAP.VIEC, MAY.KIEM |
| Quy tắc | QT-SOAT-01, QT-SOAT-02, QT-SOAT-03, QT-SOAN-04 |
| Skill gốc | hr-doi-soat-luong |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Sửa hộ văn bản; Tự cho đạt khi còn lỗi hoặc thiếu căn cứ; Dẫn luật, số liệu ngoài gói; Duyệt hoặc ký thay người có quyền |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | bên làm bước kế tiếp của quy trình; bước cuối thì HCNS |
| Người kiểm | HCNS |
| Người quyết | HCNS |
| Mức mật | M3 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"buoc": "B3", "yeu_cau_ref": "YC-vidu01", "tai_lieu_refs": [], "skill": ["hr-doi-soat-luong"], "ngay_lam": "2027-01-04", "ban_bam": ["000000000000"], "ban_refs": [], "may_kiem_ref": "MAY-vidu01", "ngay_ky": "2027-01-04", "so_phat_hien": 0, "muc_can_kiem": ["Đầu vào đã khóa", "Tính lại theo công thức", "Khoản có chứng từ", "Dòng tổng", "Đúng công ty, đúng kỳ", "So với kỳ trước"]}`; kết quả `{"buoc": "B3", "ban_bam": ["000000000000"], "ket_luan": "DAT", "ly_do": "Dòng tổng khớp cộng dòng; đúng công ty, đúng kỳ.", "loi": [], "may_kiem": [], "da_kiem": [{"muc": "Đầu vào đã khóa", "ket_qua": "DAT", "ghi_chu": ""}, {"muc": "Tính lại theo công thức", "ket_qua": "KHONG_KIEM_DUOC", "ghi_chu": ""}, {"muc": "Khoản có chứng từ", "ket_qua": "DAT", "ghi_chu": ""}, {"muc": "Dòng tổng", "ket_qua": "DAT", "ghi_chu": ""`.

Ví dụ bị từ chối: không nêu bản đang soát.

## soan-to-chuc (bản 1.0, Agent soạn, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Soạn mô tả công việc, tiêu chí tuyển, phương án định biên và rà nhu cầu nhân sự theo Skill của bước |
| Khi nào gọi | Bước soạn của nhóm đã tới lượt và đã nạp dữ liệu bằng nap-buoc |
| Không gọi khi | Duyệt tuyển, quyết định biên, đặt mức lương |
| Bước phục vụ | 01A.B2, 01A.B3, 01B.B1, 01B.B6, 01C.B2 |
| Đầu vào | `hop_dong/tac_nhan/soan-viec.v1.json` › payload |
| Đầu ra duy nhất | Bản nháp tổ chức và định biên kèm phiếu dữ kiện |
| Nguồn được đọc | DL01.THAM_QUYEN, DL02.DINH_BIEN, DL03.BIEU_MAU, DL04.SO_VAN_BAN, DL08.CHINH_SACH, DL09.THANG_LUONG, DL10.KPI, DL11.VI_TRI, DL11.TIEU_CHI_CV, DL12.NHAN_SU, DL16.DOT_TUYEN, YEU_CAU.VIEC, TEP_KEM.VIEC, BAN_NHAP.VIEC |
| Quy tắc | QT-SOAN-01, QT-SOAN-02, QT-SOAN-03, QT-SOAN-04, QT-N01-01 |
| Skill gốc | hr-xay-jd |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Tự duyệt, ký, gửi, đăng, chi tiền, ghi sổ hay lưu Drive; Tự đặt số tiền, mức, ngày, số văn bản chưa có nguồn; Bỏ bước soát hoặc nới điều kiện trong Skill |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | bên làm bước kế tiếp của quy trình; bước cuối thì HCNS |
| Người kiểm | HCNS |
| Người quyết | HCNS |
| Mức mật | M2 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"buoc": "B1", "yeu_cau_ref": "YC-vidu01", "tai_lieu_refs": [], "buoc_truoc_refs": [], "skill": ["hr-xay-jd"], "co_ban_nhap": true, "ngay_lam": "2027-01-04"}`; kết quả `{"buoc": "B1", "ket_luan": "Đã soạn mô tả công việc nhân viên kho linh kiện, tỷ trọng là đề xuất chờ duyệt.", "ban_nhap": [{"ten": "Mô tả công việc nhân viên kho linh kiện", "loai": "mô tả công việc", "noi_dung": "# MÔ TẢ CÔNG VIỆC (NHÁP)\n**Vị trí:** Nhân viên kho linh kiện\n**Báo cáo cho:** Trưởng bộ phận kho\n\n## 1. Mục đích\nGiữ số linh kiện trong kho khớp với sổ, xuất đúng phiếu và đúng ngày.\n\n## 2. Nhiệm vụ `.

Ví dụ bị từ chối: không có lời giao việc.

## soan-tuyen-dung (bản 1.0, Agent soạn, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Soạn kế hoạch tìm ứng viên, câu hỏi phỏng vấn, tổng hợp phỏng vấn và thư mời nhận việc theo Skill của bước |
| Khi nào gọi | Bước soạn của nhóm đã tới lượt và đã nạp dữ liệu bằng nap-buoc |
| Không gọi khi | Lọc CV, chọn người, viết bài Page, gửi thư |
| Bước phục vụ | 02A.B1, 02A.B2, 02A.B4, 02D.B2, 02D.B3, 02D.B5, 02E.B1, 02E.B4, 02E.B8 |
| Đầu vào | `hop_dong/tac_nhan/soan-viec.v1.json` › payload |
| Đầu ra duy nhất | Bản nháp tuyển dụng kèm phiếu dữ kiện |
| Nguồn được đọc | DL01.THAM_QUYEN, DL02.DINH_BIEN, DL03.BIEU_MAU, DL04.SO_VAN_BAN, DL05.THAM_SO, DL08.CHINH_SACH, DL09.THANG_LUONG, DL11.VI_TRI, DL11.TIEU_CHI_CV, DL11.DIEU_KIEN_KO, DL12.NHAN_SU, DL16.DOT_TUYEN, DL16.HO_SO_UNG_TUYEN, YEU_CAU.VIEC, TEP_KEM.VIEC, BAN_NHAP.VIEC |
| Quy tắc | QT-SOAN-01, QT-SOAN-02, QT-SOAN-03, QT-SOAN-04, QT-N02-01 |
| Skill gốc | hr-to-chuc-phong-van |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Tự duyệt, ký, gửi, đăng, chi tiền, ghi sổ hay lưu Drive; Tự đặt số tiền, mức, ngày, số văn bản chưa có nguồn; Bỏ bước soát hoặc nới điều kiện trong Skill |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | bên làm bước kế tiếp của quy trình; bước cuối thì HCNS |
| Người kiểm | HCNS |
| Người quyết | HCNS |
| Mức mật | M2 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"buoc": "B3", "yeu_cau_ref": "YC-vidu01", "tai_lieu_refs": [], "buoc_truoc_refs": ["NHAP-B2-v1-vidu01"], "skill": ["hr-to-chuc-phong-van"], "co_ban_nhap": true, "ngay_lam": "2027-01-04"}`; kết quả `{"buoc": "B3", "ket_luan": "Đã soạn hai câu hỏi kèm dấu hiệu chấm cho hai năng lực được giao.", "ban_nhap": [{"ten": "Bộ câu hỏi phỏng vấn bán hàng", "loai": "bộ câu hỏi", "noi_dung": "# BỘ CÂU HỎI PHỎNG VẤN (NHÁP)\nVị trí: nhân viên bán hàng máy đóng gói. Thời lượng: 45 phút.\n\n## Năng lực: tìm khách mới\n**Câu hỏi.** Kể lần gần nhất anh hoặc chị tự tìm được một khách mới. Bắt đầu từ đâu, kết quả ra sao?\n- Dấu hiệ`.

Ví dụ bị từ chối: không có lời giao việc.

## soan-hoi-nhap (bản 1.0, Agent soạn, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Soạn kế hoạch hội nhập, hợp đồng và mục tiêu thử việc, phiếu đánh giá cuối kỳ thử việc theo Skill của bước |
| Khi nào gọi | Bước soạn của nhóm đã tới lượt và đã nạp dữ liệu bằng nap-buoc |
| Không gọi khi | Kết luận đạt thử việc, gia hạn thử việc, cấp tài khoản |
| Bước phục vụ | 03A.B2, 03A.B3, 03A.B4, 03A.B5, 03A.B7, 03B.B1, 03B.B6, 03C.B1, 03C.B3, 03C.B7 |
| Đầu vào | `hop_dong/tac_nhan/soan-viec.v1.json` › payload |
| Đầu ra duy nhất | Bản nháp tiếp nhận và thử việc kèm phiếu dữ kiện |
| Nguồn được đọc | DL01.THAM_QUYEN, DL02.DINH_BIEN, DL03.BIEU_MAU, DL04.SO_VAN_BAN, DL05.THAM_SO, DL06.VAN_BAN, DL06.DIEU_KHOAN, DL08.CHINH_SACH, DL11.VI_TRI, DL12.NHAN_SU, DL16.HOI_NHAP, DL25.KHIEU_NAI, DL26.AN_TOAN, DL27.XU_LY_DLCN, DL30.TAI_SAN, YEU_CAU.VIEC, TEP_KEM.VIEC, BAN_NHAP.VIEC |
| Quy tắc | QT-SOAN-01, QT-SOAN-02, QT-SOAN-03, QT-SOAN-04, QT-N03-01 |
| Skill gốc | hr-theo-doi-thu-viec |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Tự duyệt, ký, gửi, đăng, chi tiền, ghi sổ hay lưu Drive; Tự đặt số tiền, mức, ngày, số văn bản chưa có nguồn; Bỏ bước soát hoặc nới điều kiện trong Skill |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | bên làm bước kế tiếp của quy trình; bước cuối thì HCNS |
| Người kiểm | HCNS |
| Người quyết | HCNS |
| Mức mật | M3 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"buoc": "B1", "yeu_cau_ref": "YC-vidu01", "tai_lieu_refs": [], "buoc_truoc_refs": [], "skill": ["hr-theo-doi-thu-viec"], "co_ban_nhap": true, "ngay_lam": "2027-01-04"}`; kết quả `{"buoc": "B1", "ket_luan": "Đã lập lịch mốc và phần chính của hợp đồng thử việc, chờ số định danh từ hồ sơ.", "ban_nhap": [{"ten": "Hợp đồng thử việc TEST01", "loai": "hợp đồng thử việc", "noi_dung": "# HỢP ĐỒNG THỬ VIỆC (NHÁP)\nNgười lao động: mã TEST01. Số định danh: [CẦN ĐIỀN: số định danh theo hồ sơ]\n**Điều 1. Công việc.** Nhân viên kho.\n**Điều 2. Thời gian thử việc.** 30 ngày, từ 05/01/2027 đến hết 03/02/2027.`.

Ví dụ bị từ chối: không có lời giao việc.

## soan-hop-dong (bản 1.0, Agent soạn, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Soạn hợp đồng lao động, phụ lục, quyết định điều chuyển và phần hồ sơ đi kèm theo Skill của bước |
| Khi nào gọi | Bước soạn của nhóm đã tới lượt và đã nạp dữ liệu bằng nap-buoc |
| Không gọi khi | Quyết mức lương, ký thay, đưa số định danh vào nháp |
| Bước phục vụ | 04A.B2, 04A.B7, 04A.B8, 04B.B1, 04B.B2, 04B.B7, 04B.B8, 04C.B1, 04D.B1, 04D.B2 |
| Đầu vào | `hop_dong/tac_nhan/soan-viec.v1.json` › payload |
| Đầu ra duy nhất | Bản nháp hồ sơ và hợp đồng kèm phiếu dữ kiện |
| Nguồn được đọc | DL01.THAM_QUYEN, DL02.DINH_BIEN, DL03.BIEU_MAU, DL04.SO_VAN_BAN, DL05.THAM_SO, DL06.VAN_BAN, DL06.DIEU_KHOAN, DL07.LICH, DL08.CHINH_SACH, DL12.NHAN_SU, DL14.HOP_DONG, DL15.BIEN_DONG, DL16.HOI_NHAP, DL27.XU_LY_DLCN, DL30.TAI_SAN, DL33.VIEC_TON, DL34.BAN_GIAO, YEU_CAU.VIEC, TEP_KEM.VIEC, BAN_NHAP.VIEC |
| Quy tắc | QT-SOAN-01, QT-SOAN-02, QT-SOAN-03, QT-SOAN-04, QT-N04-01 |
| Skill gốc | hr-soan-hop-dong |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Tự duyệt, ký, gửi, đăng, chi tiền, ghi sổ hay lưu Drive; Tự đặt số tiền, mức, ngày, số văn bản chưa có nguồn; Bỏ bước soát hoặc nới điều kiện trong Skill |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | bên làm bước kế tiếp của quy trình; bước cuối thì HCNS |
| Người kiểm | HCNS |
| Người quyết | HCNS |
| Mức mật | M3 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"buoc": "B2", "yeu_cau_ref": "YC-vidu01", "tai_lieu_refs": [], "buoc_truoc_refs": ["NHAP-B1-v1-vidu01"], "skill": ["hr-soan-hop-dong"], "co_ban_nhap": true, "ngay_lam": "2027-01-04"}`; kết quả `{"buoc": "B2", "ket_luan": "Đã soạn hợp đồng 12 tháng, để trống số hợp đồng và số định danh.", "ban_nhap": [{"ten": "Hợp đồng lao động TEST02", "loai": "hợp đồng lao động", "noi_dung": "# HỢP ĐỒNG LAO ĐỘNG (NHÁP)\nSố: [CẦN ĐIỀN: văn thư cấp sau khi ký]\nNgười lao động: mã TEST02. Số định danh: [CẦN ĐIỀN: số định danh theo hồ sơ]\n**Điều 1. Loại hợp đồng.** Xác định thời hạn, 12 tháng, từ 01/02/2027 đến hết 31/01/2028`.

Ví dụ bị từ chối: không có lời giao việc.

## soan-cong-phep (bản 1.0, Agent soạn, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Soạn bảng tổng hợp công, phép, tăng ca và văn bản liên quan theo Skill của bước |
| Khi nào gọi | Bước soạn của nhóm đã tới lượt và đã nạp dữ liệu bằng nap-buoc |
| Không gọi khi | Sửa công gốc, tự duyệt đơn, chốt công thay người có quyền |
| Bước phục vụ | 05A.B1, 05A.B4, 05B.B1, 05C.B1, 05C.B3, 05C.B7 |
| Đầu vào | `hop_dong/tac_nhan/soan-viec.v1.json` › payload |
| Đầu ra duy nhất | Bản nháp công, phép, tăng ca kèm phiếu dữ kiện |
| Nguồn được đọc | DL01.THAM_QUYEN, DL03.BIEU_MAU, DL04.SO_VAN_BAN, DL05.THAM_SO, DL06.VAN_BAN, DL06.DIEU_KHOAN, DL08.CHINH_SACH, DL12.NHAN_SU, DL14.HOP_DONG, DL17.CONG_GOC, DL18.CONG_XAC_NHAN, YEU_CAU.VIEC, TEP_KEM.VIEC, BAN_NHAP.VIEC |
| Quy tắc | QT-SOAN-01, QT-SOAN-02, QT-SOAN-03, QT-SOAN-04, QT-N05-01 |
| Skill gốc | hr-chot-cong-phep |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Tự duyệt, ký, gửi, đăng, chi tiền, ghi sổ hay lưu Drive; Tự đặt số tiền, mức, ngày, số văn bản chưa có nguồn; Bỏ bước soát hoặc nới điều kiện trong Skill |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | bên làm bước kế tiếp của quy trình; bước cuối thì HCNS |
| Người kiểm | HCNS |
| Người quyết | HCNS |
| Mức mật | M3 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"buoc": "B1", "yeu_cau_ref": "YC-vidu01", "tai_lieu_refs": [], "buoc_truoc_refs": [], "skill": ["hr-chot-cong-phep"], "co_ban_nhap": true, "ngay_lam": "2027-01-04"}`; kết quả `{"buoc": "B1", "ket_luan": "Đã lập phương án nghỉ bù, tổng 12 ngày công, chưa xếp ngày cho từng người.", "ban_nhap": [{"ten": "Phương án nghỉ bù tháng 02/2027", "loai": "phương án", "noi_dung": "# PHƯƠNG ÁN NGHỈ BÙ (NHÁP)\n- Căn cứ: 6 người sửa máy hai ngày 16/01/2027 và 17/01/2027.\n- Quyền lợi: mỗi người nghỉ bù 2 ngày trong tháng 02/2027.\n- Tổng số ngày nghỉ bù: 12 ngày.\n- Lịch từng người: [CẦN ĐIỀN: ngày nghỉ d`.

Ví dụ bị từ chối: không có lời giao việc.

## soan-luong-phuc-loi (bản 1.0, Agent soạn, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Lập nháp thưởng, phúc lợi, bảo hiểm, thuế, thang lương và mô phỏng quỹ lương theo Skill của bước |
| Khi nào gọi | Bước soạn của nhóm đã tới lượt và đã nạp dữ liệu bằng nap-buoc |
| Không gọi khi | Tính bảng lương tháng, tự đặt mức, nộp tờ khai, chi tiền |
| Bước phục vụ | 06A.B1, 06A.B2, 06A.B3, 06A.B8, 06B.B1, 06B.B2, 06C.B1, 06D.B1, 06E.B1, 06E.B3, 06E.B8, 06F.B1 |
| Đầu vào | `hop_dong/tac_nhan/soan-viec.v1.json` › payload |
| Đầu ra duy nhất | Bản nháp lương, phúc lợi, bảo hiểm, thuế kèm phép tính |
| Nguồn được đọc | DL01.THAM_QUYEN, DL02.DINH_BIEN, DL03.BIEU_MAU, DL04.SO_VAN_BAN, DL05.THAM_SO, DL06.VAN_BAN, DL06.DIEU_KHOAN, DL07.LICH, DL08.CHINH_SACH, DL09.THANG_LUONG, DL12.NHAN_SU, DL14.HOP_DONG, DL15.BIEN_DONG, DL17.CONG_GOC, DL18.CONG_XAC_NHAN, DL19.KET_QUA_KPI, DL20.THUONG_PHUC_LOI, DL21.BANG_LUONG, DL22.BHXH, DL23.NGUOI_PHU_THUOC, YEU_CAU.VIEC, TEP_KEM.VIEC, BAN_NHAP.VIEC |
| Quy tắc | QT-SOAN-01, QT-SOAN-02, QT-SOAN-03, QT-SOAN-04, QT-N06-01 |
| Skill gốc | hr-tinh-thuong-phuc-loi |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Tự duyệt, ký, gửi, đăng, chi tiền, ghi sổ hay lưu Drive; Tự đặt số tiền, mức, ngày, số văn bản chưa có nguồn; Bỏ bước soát hoặc nới điều kiện trong Skill |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | bên làm bước kế tiếp của quy trình; bước cuối thì HCNS |
| Người kiểm | HCNS |
| Người quyết | HCNS |
| Mức mật | M3 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"buoc": "B2", "yeu_cau_ref": "YC-vidu01", "tai_lieu_refs": [], "buoc_truoc_refs": ["NHAP-B1-v1-vidu01"], "skill": ["hr-tinh-thuong-phuc-loi"], "co_ban_nhap": true, "ngay_lam": "2027-01-04"}`; kết quả `{"buoc": "B2", "ket_luan": "Tổng thưởng tháng 12/2026 của hai người là 3.500.000 đồng, chờ duyệt.", "ban_nhap": [{"ten": "Bảng thưởng tháng 12/2026", "loai": "bảng tính", "noi_dung": "# BẢNG THƯỞNG THÁNG 12/2026 (NHÁP)\n| Mã nhân sự | Số tiền (đồng) |\n|---|---|\n| TEST01 | 1.500.000 |\n| TEST02 | 2.000.000 |\n| Tổng | 3.500.000 |\n\nThuế tạm khấu trừ: [CẦN ĐIỀN: kết quả tính thuế]"}], "du_kien": [{"gia_tri": "Mức th`.

Ví dụ bị từ chối: không có lời giao việc.

## soan-kpi-dao-tao (bản 1.0, Agent soạn, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Soạn bộ KPI, phiếu rà KPI, kế hoạch đào tạo, kế hoạch cải thiện và đánh giá năm theo Skill của bước |
| Khi nào gọi | Bước soạn của nhóm đã tới lượt và đã nạp dữ liệu bằng nap-buoc |
| Không gọi khi | Chấm điểm thay quản lý, đổi chỉ tiêu giữa kỳ, trừ lương |
| Bước phục vụ | 07A.B1, 07B.B1, 07C.B1, 07C.B3, 07C.B5, 07D.B1, 07E.B1 |
| Đầu vào | `hop_dong/tac_nhan/soan-viec.v1.json` › payload |
| Đầu ra duy nhất | Bản nháp KPI và đào tạo kèm phiếu dữ kiện |
| Nguồn được đọc | DL01.THAM_QUYEN, DL04.SO_VAN_BAN, DL05.THAM_SO, DL08.CHINH_SACH, DL10.KPI, DL11.VI_TRI, DL12.NHAN_SU, DL15.BIEN_DONG, DL19.KET_QUA_KPI, DL24.QUAN_HE_LAO_DONG, DL25.KHIEU_NAI, DL32.DAO_TAO, YEU_CAU.VIEC, TEP_KEM.VIEC, BAN_NHAP.VIEC |
| Quy tắc | QT-SOAN-01, QT-SOAN-02, QT-SOAN-03, QT-SOAN-04, QT-N07-01 |
| Skill gốc | hr-xay-kpi |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Tự duyệt, ký, gửi, đăng, chi tiền, ghi sổ hay lưu Drive; Tự đặt số tiền, mức, ngày, số văn bản chưa có nguồn; Bỏ bước soát hoặc nới điều kiện trong Skill |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | bên làm bước kế tiếp của quy trình; bước cuối thì HCNS |
| Người kiểm | HCNS |
| Người quyết | HCNS |
| Mức mật | M3 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"buoc": "B1", "yeu_cau_ref": "YC-vidu01", "tai_lieu_refs": [], "buoc_truoc_refs": [], "skill": ["hr-lap-ke-hoach-dao-tao"], "co_ban_nhap": true, "ngay_lam": "2027-01-04"}`; kết quả `{"buoc": "B1", "ket_luan": "Đã lập kế hoạch một khóa, chi phí bình quân tối đa 500.000 đồng một người.", "ban_nhap": [{"ten": "Kế hoạch đào tạo tháng 01/2027", "loai": "kế hoạch", "noi_dung": "# KẾ HOẠCH ĐÀO TẠO THÁNG 01/2027 (NHÁP)\n- Khóa: an toàn khi vận hành máy đóng gói.\n- Người học: 8 kỹ thuật viên.\n- Số buổi đề xuất: 2 buổi.\n- Ngân sách tối đa: 4.000.000 đồng, bình quân 500.000 đồng mỗi người.\n- Kết quả đo`.

Ví dụ bị từ chối: không có lời giao việc.

## soan-quan-he-lao-dong (bản 1.0, Agent soạn, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Soạn hồ sơ khiếu nại, kỷ luật, quy chế, đối thoại, bản tin nội bộ và khảo sát theo Skill của bước |
| Khi nào gọi | Bước soạn của nhóm đã tới lượt và đã nạp dữ liệu bằng nap-buoc |
| Không gọi khi | Kết luận lỗi, chọn hình thức kỷ luật thay người có quyền, gửi thông báo |
| Bước phục vụ | 08A.B1, 08A.B3, 08B.B1, 08B.B2, 08B.B4, 08B.B8, 08C.B1, 08C.B3, 08C.B8, 08D.B1, 08D.B6, 08E.B1, 08F.B1, 08F.B4, 08G.B1, 08H.B1 |
| Đầu vào | `hop_dong/tac_nhan/soan-viec.v1.json` › payload |
| Đầu ra duy nhất | Bản nháp quan hệ lao động kèm phiếu dữ kiện |
| Nguồn được đọc | DL01.THAM_QUYEN, DL02.DINH_BIEN, DL03.BIEU_MAU, DL04.SO_VAN_BAN, DL05.THAM_SO, DL06.VAN_BAN, DL06.DIEU_KHOAN, DL07.LICH, DL08.CHINH_SACH, DL12.NHAN_SU, DL24.QUAN_HE_LAO_DONG, DL25.KHIEU_NAI, DL33.VIEC_TON, DL34.BAN_GIAO, YEU_CAU.VIEC, TEP_KEM.VIEC, BAN_NHAP.VIEC |
| Quy tắc | QT-SOAN-01, QT-SOAN-02, QT-SOAN-03, QT-SOAN-04, QT-N08-01 |
| Skill gốc | hr-giai-quyet-khieu-nai |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Tự duyệt, ký, gửi, đăng, chi tiền, ghi sổ hay lưu Drive; Tự đặt số tiền, mức, ngày, số văn bản chưa có nguồn; Bỏ bước soát hoặc nới điều kiện trong Skill |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | bên làm bước kế tiếp của quy trình; bước cuối thì HCNS |
| Người kiểm | HCNS |
| Người quyết | HCNS |
| Mức mật | M3 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"buoc": "B1", "yeu_cau_ref": "YC-vidu01", "tai_lieu_refs": [], "buoc_truoc_refs": [], "skill": ["hr-ban-hanh-quy-che"], "co_ban_nhap": true, "ngay_lam": "2027-01-04"}`; kết quả `{"buoc": "B1", "ket_luan": "Đã lập lộ trình và dự thảo bản 1; ngày áp dụng chỉ là dự kiến vì chưa đối thoại xong.", "ban_nhap": [{"ten": "Lộ trình sửa quy định sử dụng xe", "loai": "lộ trình", "noi_dung": "# LỘ TRÌNH SỬA QUY ĐỊNH SỬ DỤNG XE CÔNG (NHÁP)\n| Việc | Mốc | Chứng cứ cần có |\n|---|---|---|\n| Lấy ý kiến người lao động | Từ 11/01/2027 | Phiếu ý kiến, biên bản |\n| Tiếp thu, sửa dự thảo | Sau khi hết hạn góp`.

Ví dụ bị từ chối: không có lời giao việc.

## soan-nghi-viec (bản 1.0, Agent soạn, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Soạn lộ trình nghỉ việc, bảng quyền lợi cuối kỳ và văn bản chấm dứt theo Skill của bước |
| Khi nào gọi | Bước soạn của nhóm đã tới lượt và đã nạp dữ liệu bằng nap-buoc |
| Không gọi khi | Quyết cho nghỉ, viết đơn thay người lao động, giữ lương hay sổ |
| Bước phục vụ | 09A.B1, 09A.B5, 09A.B6, 09A.B11 |
| Đầu vào | `hop_dong/tac_nhan/soan-viec.v1.json` › payload |
| Đầu ra duy nhất | Bản nháp hồ sơ nghỉ việc kèm phiếu dữ kiện |
| Nguồn được đọc | DL01.THAM_QUYEN, DL03.BIEU_MAU, DL04.SO_VAN_BAN, DL05.THAM_SO, DL06.VAN_BAN, DL06.DIEU_KHOAN, DL08.CHINH_SACH, DL12.NHAN_SU, DL14.HOP_DONG, DL16.HOI_NHAP, DL18.CONG_XAC_NHAN, DL25.KHIEU_NAI, DL27.XU_LY_DLCN, DL30.TAI_SAN, YEU_CAU.VIEC, TEP_KEM.VIEC, BAN_NHAP.VIEC |
| Quy tắc | QT-SOAN-01, QT-SOAN-02, QT-SOAN-03, QT-SOAN-04, QT-N09-01 |
| Skill gốc | hr-xu-ly-nghi-viec |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Tự duyệt, ký, gửi, đăng, chi tiền, ghi sổ hay lưu Drive; Tự đặt số tiền, mức, ngày, số văn bản chưa có nguồn; Bỏ bước soát hoặc nới điều kiện trong Skill |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | bên làm bước kế tiếp của quy trình; bước cuối thì HCNS |
| Người kiểm | HCNS |
| Người quyết | HCNS |
| Mức mật | M3 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"buoc": "B1", "yeu_cau_ref": "YC-vidu01", "tai_lieu_refs": [], "buoc_truoc_refs": [], "skill": ["hr-xu-ly-nghi-viec"], "co_ban_nhap": true, "ngay_lam": "2027-01-04"}`; kết quả `{"buoc": "B1", "ket_luan": "Đã lập phương án: ngày nghỉ sớm nhất theo hợp đồng là 03/02/2027.", "ban_nhap": [{"ten": "Phiếu phương án nghỉ việc TEST03", "loai": "phiếu phương án", "noi_dung": "# PHIẾU PHƯƠNG ÁN NGHỈ VIỆC (NHÁP)\n- Người lao động: TEST03, hợp đồng xác định thời hạn.\n- Ngày nộp đơn: 04/01/2027.\n- Báo trước theo hợp đồng: 30 ngày. Ngày nghỉ sớm nhất: 03/02/2027.\n- Quyền lợi cuối kỳ: [CẦN ĐIỀN: số phé`.

Ví dụ bị từ chối: không có lời giao việc.

## soan-hanh-chinh (bản 1.0, Agent soạn, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Soạn công văn, quyết định, tờ trình, kế hoạch công tác và sự kiện, dòng sổ văn thư theo Skill của bước |
| Khi nào gọi | Bước soạn của nhóm đã tới lượt và đã nạp dữ liệu bằng nap-buoc |
| Không gọi khi | Đọc công văn đến, cấp số chính thức, đặt cọc, gửi văn bản |
| Bước phục vụ | 10A.B1, 10A.B5, 10C.B3, 10D.B4, 10E.B1, 10E.B4 |
| Đầu vào | `hop_dong/tac_nhan/soan-viec.v1.json` › payload |
| Đầu ra duy nhất | Bản nháp hành chính kèm phiếu dữ kiện |
| Nguồn được đọc | DL01.THAM_QUYEN, DL03.BIEU_MAU, DL04.SO_VAN_BAN, DL05.THAM_SO, DL07.LICH, DL08.CHINH_SACH, DL12.NHAN_SU, DL31.DICH_VU, DL33.VIEC_TON, DL34.BAN_GIAO, YEU_CAU.VIEC, TEP_KEM.VIEC, BAN_NHAP.VIEC |
| Quy tắc | QT-SOAN-01, QT-SOAN-02, QT-SOAN-03, QT-SOAN-04, QT-N10-01 |
| Skill gốc | hr-soan-van-ban |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Tự duyệt, ký, gửi, đăng, chi tiền, ghi sổ hay lưu Drive; Tự đặt số tiền, mức, ngày, số văn bản chưa có nguồn; Bỏ bước soát hoặc nới điều kiện trong Skill |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | bên làm bước kế tiếp của quy trình; bước cuối thì HCNS |
| Người kiểm | HCNS |
| Người quyết | HCNS |
| Mức mật | M2 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"buoc": "B1", "yeu_cau_ref": "YC-vidu01", "tai_lieu_refs": [], "buoc_truoc_refs": [], "skill": ["hr-soan-van-ban"], "co_ban_nhap": true, "ngay_lam": "2027-01-04"}`; kết quả `{"buoc": "B1", "ket_luan": "Đã soạn thông báo kiểm tra phòng cháy, chờ văn thư cấp số.", "ban_nhap": [{"ten": "Thông báo kiểm tra phòng cháy", "loai": "thông báo", "noi_dung": "# THÔNG BÁO\nSố: [CẦN ĐIỀN: văn thư cấp sau khi ký]\n**V/v kiểm tra phòng cháy tại văn phòng**\n\nCông ty kiểm tra phòng cháy tại văn phòng lúc 09:00 ngày 15/01/2027.\nMỗi phòng cử một người đi cùng đoàn kiểm tra và để trống lối thoát hiểm.\n\`.

Ví dụ bị từ chối: không có lời giao việc.

## soan-tai-san (bản 1.0, Agent soạn, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Soạn bảng so sánh báo giá, đề nghị mua, dòng sổ tài sản và lịch bảo trì, gia hạn theo Skill của bước |
| Khi nào gọi | Bước soạn của nhóm đã tới lượt và đã nạp dữ liệu bằng nap-buoc |
| Không gọi khi | Chọn nhà cung cấp thay người duyệt, đặt mua, ghi sổ tài sản |
| Bước phục vụ | 11A.B3, 11A.B6, 11B.B4, 11C.B1, 11C.B4 |
| Đầu vào | `hop_dong/tac_nhan/soan-viec.v1.json` › payload |
| Đầu ra duy nhất | Bản nháp mua sắm và tài sản kèm phiếu dữ kiện |
| Nguồn được đọc | DL01.THAM_QUYEN, DL04.SO_VAN_BAN, DL05.THAM_SO, DL07.LICH, DL08.CHINH_SACH, DL12.NHAN_SU, DL14.HOP_DONG, DL25.KHIEU_NAI, DL26.AN_TOAN, DL28.BIEN_NHAN, DL30.TAI_SAN, DL31.DICH_VU, DL33.VIEC_TON, YEU_CAU.VIEC, TEP_KEM.VIEC, BAN_NHAP.VIEC |
| Quy tắc | QT-SOAN-01, QT-SOAN-02, QT-SOAN-03, QT-SOAN-04, QT-N11-01 |
| Skill gốc | hr-quan-ly-hanh-chinh |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Tự duyệt, ký, gửi, đăng, chi tiền, ghi sổ hay lưu Drive; Tự đặt số tiền, mức, ngày, số văn bản chưa có nguồn; Bỏ bước soát hoặc nới điều kiện trong Skill |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | bên làm bước kế tiếp của quy trình; bước cuối thì HCNS |
| Người kiểm | HCNS |
| Người quyết | HCNS |
| Mức mật | M2 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"buoc": "B3", "yeu_cau_ref": "YC-vidu01", "tai_lieu_refs": [], "buoc_truoc_refs": ["NHAP-B2-v1-vidu01"], "skill": ["hr-quan-ly-hanh-chinh"], "co_ban_nhap": true, "ngay_lam": "2027-01-04"}`; kết quả `{"buoc": "B3", "ket_luan": "Nơi A thấp hơn 500.000 đồng cho 10 ghế trên cùng điều kiện.", "ban_nhap": [{"ten": "Phiếu đề nghị mua ghế", "loai": "phiếu đề nghị", "noi_dung": "# PHIẾU ĐỀ NGHỊ MUA (NHÁP)\n| Nơi bán | Đơn giá | Thành tiền 10 ghế |\n|---|---|---|\n| Nơi A | 850.000 đồng | 8.500.000 đồng |\n| Nơi B | 900.000 đồng | 9.000.000 đồng |\n\nHai giá đều chưa gồm thuế, giao tận nơi. Nơi A thấp hơn 500.000 đồng.\nB`.

Ví dụ bị từ chối: không có lời giao việc.

## soan-tuan-thu (bản 1.0, Agent soạn, sẵn sàng)

| Mục | Nội dung |
|---|---|
| Mục tiêu | Soạn báo cáo việc, hồ sơ an toàn, hồ sơ tai nạn và bộ chuẩn bị thanh tra theo Skill của bước |
| Khi nào gọi | Bước soạn của nhóm đã tới lượt và đã nạp dữ liệu bằng nap-buoc |
| Không gọi khi | Nộp báo cáo, quy lỗi tai nạn, làm hồ sơ khống |
| Bước phục vụ | 12A.B3, 12B.B1, 12B.B4, 12C.B1, 12C.B4, 12C.B9, 12F.B1, 12F.B3 |
| Đầu vào | `hop_dong/tac_nhan/soan-viec.v1.json` › payload |
| Đầu ra duy nhất | Bản nháp kiểm soát và tuân thủ kèm phiếu dữ kiện |
| Nguồn được đọc | DL01.THAM_QUYEN, DL02.DINH_BIEN, DL03.BIEU_MAU, DL04.SO_VAN_BAN, DL05.THAM_SO, DL06.VAN_BAN, DL06.DIEU_KHOAN, DL07.LICH, DL12.NHAN_SU, DL25.KHIEU_NAI, DL26.AN_TOAN, DL29.TUAN_THU, DL33.VIEC_TON, DL34.BAN_GIAO, YEU_CAU.VIEC, TEP_KEM.VIEC, BAN_NHAP.VIEC |
| Quy tắc | QT-SOAN-01, QT-SOAN-02, QT-SOAN-03, QT-SOAN-04, QT-N12-01 |
| Skill gốc | hr-quan-ly-an-toan |
| Quyền | Chỉ đọc gói dữ liệu của lần chạy. Không ghi tệp, không chạy lệnh, không mở Drive, không gọi tác nhân khác, không đổi trạng thái việc |
| Không được làm | Tự duyệt, ký, gửi, đăng, chi tiền, ghi sổ hay lưu Drive; Tự đặt số tiền, mức, ngày, số văn bản chưa có nguồn; Bỏ bước soát hoặc nới điều kiện trong Skill |
| Khi lỗi | Thiếu thông tin: needs_input. Cần quyết định: needs_approval. Vướng quyền hoặc căn cứ: blocked. Lỗi kỹ thuật: error. Luôn nêu mã nguyên nhân và một câu hỏi |
| Bàn giao cho | bên làm bước kế tiếp của quy trình; bước cuối thì HCNS |
| Người kiểm | HCNS |
| Người quyết | HCNS |
| Mức mật | M3 |
| Số lần thử, thời gian chờ | 2 lần, 30 phút |

Ví dụ đạt: đầu vào `{"buoc": "B1", "yeu_cau_ref": "YC-vidu01", "tai_lieu_refs": [], "buoc_truoc_refs": [], "skill": ["hr-quan-ly-an-toan"], "co_ban_nhap": true, "ngay_lam": "2027-01-04"}`; kết quả `{"buoc": "B1", "ket_luan": "Hai người chưa có thẻ an toàn, dự trù 700.000 đồng.", "ban_nhap": [{"ten": "Bảng thiếu và kế hoạch huấn luyện", "loai": "bảng, kế hoạch", "noi_dung": "# HUẤN LUYỆN AN TOÀN CÒN THIẾU (NHÁP)\n| Mã nhân sự | Thiếu | Nguồn |\n|---|---|---|\n| TEST01 | Thẻ an toàn | Lời giao việc |\n| TEST02 | Thẻ an toàn | Lời giao việc |\n\nDự trù: 700.000 đồng cho 2 người. Ngày học: [CẦN ĐIỀN: ngày đơn vị hu`.

Ví dụ bị từ chối: không có lời giao việc.
