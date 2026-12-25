# Hệ nhân sự Đức Phát (HR Đức Phát)

## Cài nhanh trên máy mới

Dành cho Windows 10 hoặc 11, 64 bit. Cần khoảng 2 GB ổ đĩa trống và có mạng.

**1. Cài phần mềm** (bỏ qua phần đã có). Mở PowerShell, chạy từng dòng, rồi **đóng PowerShell và mở cửa sổ mới**:

```powershell
winget install --id Git.Git -e
winget install --id astral-sh.uv -e
```

| Phần mềm | Phiên bản đã thử | Dùng để |
|---|---|---|
| Git for Windows | 2.56 | Tải kho; có kèm `gpg` để mở gói dữ liệu riêng, và Git Bash cho Claude Code |
| uv | 0.13.7 | Tự tải Python 3.14 và thư viện theo `uv.lock` |
| Claude Code hoặc ứng dụng Claude (thẻ Code) | bản mới nhất | Chạy Skill, Agent. Tải tại <https://claude.com/download> |

**2. Tải, cài, chạy thử:**

```powershell
cd $env:USERPROFILE
git clone -c core.longpaths=true https://github.com/Ngotruong020893/hr-duc-phat.git
cd hr-duc-phat
powershell -ExecutionPolicy Bypass -File .\cai-dat.ps1
powershell -ExecutionPolicy Bypass -File .\khoi-chay.ps1
```

Kho này công khai, tải về không cần tài khoản GitHub.

**3. Dấu hiệu chạy đúng**
- `cai-dat.ps1` kết thúc bằng dòng `CÀI XONG`.
- `khoi-chay.ps1` in **“Chờ chị quyết: 1 việc”** kèm việc “Xử lý CV mới”. Đây là dữ liệu giả.

**4. Dùng với Claude Code**
- Cài xong ở bước 2 rồi mới mở Claude Code, vì móc tự học cần thư mục `.venv`.
- Mở thư mục `hr-duc-phat` trong ứng dụng Claude, thẻ **Code**; hoặc chạy `powershell -ExecutionPolicy Bypass -File .\khoi-chay.ps1 -Claude`. Lần đầu Claude yêu cầu đăng nhập và hỏi có tin thư mục này không.
- Gõ `/hcns` hoặc “Mở ngày HCNS, dùng vùng thử thu”.

**5. Lấy lại dữ liệu thật** (chỉ dành cho người giữ gói riêng và khóa): xem mục [Khôi phục dữ liệu riêng](#khôi-phục-dữ-liệu-riêng).

## Kho này có gì

| Thành phần | Số lượng | Vị trí |
|---|---|---|
| Skill nghiệp vụ nhân sự | 53, thêm 2 Skill lọc CV | `_SKILL_SRC/` |
| Skill chạy trong Claude Code | 3: `hcns`, `bien-tap-tieng-viet`, `noi-dung-page-tuyen-dung-duc-phat` | `.claude/skills/` |
| Agent | 26: 1 điều phối, 25 chuyên môn | `.claude/agents/` |
| Quy trình (Workflow) | 54 | `_VAN_HANH_HCNS/quy_trinh/` |
| Móc tự học | 6 | `.claude/settings.json` |
| Dashboard chạy tại máy | 1 | `_VAN_HANH_HCNS/dashboard/` |
| Công cụ Python, bộ thử | | `_CONG_CU/`, `_VAN_HANH_HCNS/kiem_thu/` |
| Hướng dẫn dán vào Project trên claude.ai | 1 | `HUONG-DAN-PROJECT-CLAUDE-AI.md` |

**53 Skill nghiệp vụ**

| Nhóm | Skill |
|---|---|
| Tổ chức, tuyển dụng | `hr-hoach-dinh-nhan-su`, `hr-xay-jd`, `hr-lap-tieu-chi-tuyen`, `hr-tim-ung-vien`, `hr-sang-loc-ung-vien`, `hr-to-chuc-phong-van`, `hr-moi-nhan-viec` |
| Hội nhập, hợp đồng, hồ sơ | `hr-don-nhan-vien-moi`, `hr-theo-doi-thu-viec`, `hr-soan-hop-dong`, `hr-dieu-chuyen-nhan-su`, `hr-quan-ly-ho-so`, `hr-quan-ly-lao-dong-dac-thu`, `hr-bao-ve-du-lieu` |
| Công, lương, phúc lợi | `hr-chot-cong-phep`, `hr-tinh-luong`, `hr-tinh-thuong-phuc-loi`, `hr-tinh-bao-hiem`, `hr-tinh-thue-tncn`, `hr-doi-soat-luong`, `hr-xay-thang-luong`, `hr-mo-phong-quy-luong` |
| KPI, đào tạo, đánh giá | `hr-xay-kpi`, `hr-ra-soat-kpi`, `hr-danh-gia-nam`, `hr-cai-thien-hieu-suat`, `hr-lap-ke-hoach-dao-tao`, `hr-to-chuc-khoa-hoc`, `hr-ho-tro-quan-ly` |
| Quan hệ lao động, nghỉ việc | `hr-ban-hanh-quy-che`, `hr-doi-thoai-lao-dong`, `hr-giai-quyet-khieu-nai`, `hr-xu-ly-ky-luat`, `hr-xu-ly-nghi-viec`, `hr-khao-sat-gan-ket`, `hr-giai-dap-nhan-vien`, `hr-truyen-thong-noi-bo` |
| Hành chính, tài sản, an toàn | `hr-soan-van-ban`, `hr-quan-ly-van-thu`, `hr-quan-ly-hanh-chinh`, `hr-quan-ly-tai-san`, `hr-to-chuc-su-kien`, `hr-quan-ly-an-toan`, `hr-xu-ly-tai-nan` |
| Kiểm soát, báo cáo, dùng chung | `hr-dieu-phoi-viec`, `hr-tra-cuu-du-kien`, `hr-soat-truoc-ky`, `hr-kiem-phap-ly`, `hr-quet-han`, `hr-nop-bao-cao`, `hr-chuan-bi-thanh-tra`, `hr-bao-cao-bgd`, `hr-rut-kinh-nghiem` |

Hai Skill lọc CV: `loc-cv-sale-may-ha-noi`, `loc-cv-ke-toan-may-ha-noi`. Hai Skill này cần tiêu chí tuyển (DL11) từ dữ liệu riêng; kho chỉ có bản giả lập.

Trong Claude Code, Skill `hcns` tự đọc Skill nghiệp vụ khi tới bước cần. Muốn dùng trên claude.ai: đóng gói bằng `_CONG_CU/dong_goi.py` rồi tải lên theo `_CONG_CU/huong_dan_tai_len.md`.

## Lệnh thường dùng

```powershell
powershell -ExecutionPolicy Bypass -File .\khoi-chay.ps1 -Dashboard
```

Mở Dashboard dữ liệu giả tại <http://127.0.0.1:8765>. Dừng bằng Ctrl+C.

```powershell
powershell -ExecutionPolicy Bypass -File .\cai-dat.ps1 -KiemThuDayDu
```

Chạy toàn bộ kiểm thử, khoảng 5 phút, gồm 1.432 ca. Có 10 ca được bỏ qua vì cần tài liệu kiến trúc giữ riêng.

**Kiểm Agent đã nối vào quy trình hay chưa:**

```powershell
_CONG_CU\.venv\Scripts\python.exe -X utf8 _VAN_HANH_HCNS\dong_co\hcns.py kiem-ket-noi
```

Lệnh báo số chỗ nối, chỗ đứt theo mức P0, P1, P2. Có tệp Agent chưa phải là Agent đã nối; cách nối một Agent mới ở `_VAN_HANH_HCNS/huong_dan/04_NOI_AGENT_MOI.md`.

**Cập nhật bản mới:** chạy `git pull` rồi chạy lại `cai-dat.ps1`. Script giữ nguyên `.env`, sổ việc và bài Page đã có.

## Cấu hình

`cai-dat.ps1` tạo `.env` từ `.env.example`. Mọi dòng đều có thể để trống. Tệp này không chứa mật khẩu hay khóa.

| Biến | Ý nghĩa |
|---|---|
| `HR_DRIVE` | Thư mục “Quản Lý Nhân Sự” trên Google Drive cho máy tính |
| `HR_THU_WS` | Nơi chạy thử Skill |
| `HR_CLAUDE_EXE` | Đường dẫn `claude.exe`, chỉ khi máy không tự tìm thấy |
| `HCNS_THU` | Tên vùng thử. Mặc định `thu`: lệnh chỉ dùng dữ liệu giả |

`khoi-chay.ps1` nạp `.env`. Nếu mở thẳng ứng dụng Claude thì `.env` không được nạp; khi đó hãy nói rõ “dùng vùng thử”.

## Đăng nhập và kết nối lại
Các mục này không nằm trong kho và phải làm lại trên máy mới, qua màn hình đăng nhập chính thức:

| Kết nối | Cách làm |
|---|---|
| Claude | Đăng nhập trong ứng dụng Claude hoặc Claude Code |
| Google Drive, Sheets, Docs (Agent dùng để đọc) | Trên claude.ai: Cài đặt → Trình kết nối, đăng nhập đúng tài khoản Google. Tên kỹ thuật của connector trong `.claude/agents/hcns-dieu-phoi.md` và `viet-dang-tin-tuyen-dung.md` gắn với tài khoản Claude gốc; dùng tài khoản Claude khác thì sửa trong `_VAN_HANH_HCNS/dong_co/sinh_tac_nhan.py` rồi chạy `hcns.py sinh-tac-nhan` |
| Google Drive cho máy tính | Cài ứng dụng, đăng nhập, rồi điền `HR_DRIVE` nếu công cụ không tự thấy |
| Page Facebook | Chạy `_VAN_HANH_HCNS/DAT_KHOA_PAGE.cmd`; khóa được mã hóa theo tài khoản Windows, không chép sang máy khác được |
| Khóa xem Dashboard sổ thật | Mở `_VAN_HANH_HCNS/MO_DASHBOARD_SO_THAT.cmd` và đặt khóa mới |

## An toàn
- Trong kho này, mọi Agent trên sổ thật, mọi lịch tự động và việc đăng Page đều **đang tắt**. Cài đặt và chạy thử không gửi tin, không đăng bài, không ghi lên Drive.
- Sáu móc trong `.claude/settings.json` chỉ đọc, ghi phiếu rút kinh nghiệm vào `_VAN_HANH_HCNS/van_hanh/` trên máy; có thể tắt ở `_VAN_HANH_HCNS/cau_hinh/tu_hoc.toml`.
- Kho không có GitHub Actions hay bước triển khai nào.
- Dữ liệu trong `_SKILL_SRC/_DU_LIEU_THU`, `evals/`, `kiem_thu/` là dữ liệu giả. Tham số và điều khoản luật được tra tháng 12/2026; phải tra lại trước khi dùng cho việc thật.

## Phần giữ riêng
Không có trong kho: hồ sơ nhân viên và ứng viên, sổ việc, chính sách, bảng lương, tiêu chí tuyển thật, bộ dữ liệu đã làm sạch, tài liệu kiến trúc nội bộ, bài Page, bộ nhớ và nhật ký phiên Claude. Người dùng khác vẫn cài và chạy được bằng dữ liệu giả.

## Khôi phục dữ liệu riêng
Cần hai thứ, nhận qua **hai đường khác nhau**: thư mục gói đã mã hóa và khóa giải mã. Không chép hai thứ này vào thư mục `hr-duc-phat`.

```powershell
powershell -ExecutionPolicy Bypass -File .\khoi-phuc.ps1 -Goi "D:\DUONG_DAN_THU_MUC_GOI"
```

Script hỏi khóa mà không hiện lên màn hình, sau đó:
1. Kiểm phiên bản, dung lượng, SHA-256 của gói và chỗ trống trên đĩa. Có lỗi thì dừng trước khi ghi.
2. Khôi phục dự án đầy đủ vào `D:\HR Đức Phát` (hoặc thư mục người dùng nếu máy không có ổ D), nằm ngoài thư mục Git. Đổi nơi đặt bằng `-DuAn "đường dẫn"`.
3. Khôi phục bộ nhớ và nhật ký phiên Claude vào đúng vị trí của dự án đó. Thêm `-KemDuLieuThu` nếu cần cả dữ liệu chạy thử.
4. Đối chiếu SHA-256 từng tệp, số tệp, số bản ghi; cài thư viện; kiểm toàn vẹn sổ việc.

Tệp đã có trên máy mới không bị ghi đè; tệp khác nội dung được giữ nguyên và báo lại. Chạy lại không sinh bản trùng. Chỉ đối chiếu, không ghi: thêm `-ChiDoiChieu`.

Khôi phục xong, **làm việc hằng ngày ở thư mục dự án đầy đủ**. Các công tắc Agent ở đó giữ nguyên như máy cũ. Thư mục `hr-duc-phat` chỉ dùng để nhận bản mã mới và chạy thử.

## Gặp lỗi

| Hiện tượng | Cách xử lý |
|---|---|
| `uv` hoặc `git` “is not recognized” | Đóng PowerShell, mở cửa sổ mới |
| `Filename too long` khi clone | Dùng đúng lệnh clone có `core.longpaths=true` |
| Claude Code báo lỗi hook lúc mở phiên | Chưa chạy `cai-dat.ps1`; chạy xong thì mở phiên mới |
| Cổng 8765 đang bận | `_CONG_CU\.venv\Scripts\python.exe _VAN_HANH_HCNS\dashboard\may_chu.py --mo --cong 8766` |

## Bản quyền
Chưa kèm giấy phép mã nguồn mở. Mọi quyền thuộc chủ kho.
