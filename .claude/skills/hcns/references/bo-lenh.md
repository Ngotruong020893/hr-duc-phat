# Bảng tham số bộ lệnh

Máy sinh từ `hcns.py`, không sửa tay. Tham số in đậm là bắt buộc. Mọi lệnh nhận thêm `--thu <tên>` để chạy trên dữ liệu giả.

| Lệnh | Dùng để | Tham số |
|---|---|---|
| `danh-muc` | các luồng | Không có |
| `kiem-quy-trinh` | kiểm đặc tả | Không có |
| `chon-luong` | gợi ý luồng theo câu | **`<cau>`** |
| `xem-luong` | xem một luồng | **`<ma>`** |
| `sinh-tai-lieu` | sinh tài liệu đọc từ đặc tả | Không có |
| `phuc-hoi` | cắt dòng ghi dở sau sự cố, hoặc dựng lại sổ từ bản sao lưu | `--tu-sao-luu` |
| `kiem-so` | kiểm toàn vẹn sổ việc | Không có |
| `bien-tap` | kiểm và xác nhận biên tập một tệp | **`<tep>`**, `--loai-tai-lieu`, `--da-ra`, `--sua` |
| `yeu-cau` | tạo mã yêu cầu khi một câu có nhiều việc | **`<noi_dung>`** |
| `nhan` | nhận việc | **`--viec`**, **`--luong`**, `--don-vi`, `--doi-tuong`, `--ky`, `--han`, `--nguon-han`, `--phu-trach`, `--nguon`, `--yeu-cau`, `--bang-chung`, `--phu-thuoc`, `--khac-viec`, `--dl33`, `--tu-viec`, `--viec-cha` |
| `viec` | xem một việc | **`<ma>`** |
| `bang` | bảng điều hành | `--don-vi`, `--cong-ty`, `--phu-trach`, `--trang-thai`, `--nhom`, `--tat-ca`, `--excel` |
| `cho-duyet` | phiếu chờ duyệt | Không có |
| `qua-han` | việc quá hạn | Không có |
| `mo-ngay` | mở ngày | Không có |
| `chot-ngay` | chốt ngày | Không có |
| `bao-cao` | báo cáo kỳ | `--moc`, **`<ky> tuan/thang`** |
| `ghi-nguon` | ghi tình trạng đọc nguồn | **`<nguon>`**, **`--ghi-chu`**, `--khong-doc-duoc` |
| `phan-hoi` | ghi lỗi hoặc góp ý | **`--ma-loi`**, **`--noi-dung`**, `--viec` |
| `buoc-xong` | ghi bước đã xong | **`<ma>`**, **`<buoc>`**, `--ket-qua`, `--tep`, `--bang-chung`, `--lan`, `--chua-xac-minh`, `--bai-hoc`, `--khong-qua-agent` |
| `bo-qua` | bước không áp dụng | **`<ma>`**, **`<buoc>`**, **`--ly-do`** |
| `trinh` | trình duyệt | **`<ma>`**, **`<buoc>`**, **`--can-quyet`**, `--tep`, `--phuong-an`, `--anh-huong`, `--lan` |
| `duyet` | ghi quyết định đồng ý | **`<ma>`**, **`--nguoi`**, **`--bang-chung`**, `--quyet-dinh`, `--ban`, `--lan`, `--thay-cho`, `--giay-uy-quyen`, `--uy-quyen-den` |
| `tra-lai` | ghi trả lại để sửa | **`<ma>`**, **`--nguoi`**, **`--ly-do`**, `--ve-buoc` |
| `tu-choi` | ghi người có quyền không chấp thuận | **`<ma>`**, **`--nguoi`**, **`--ly-do`**, **`--bang-chung`**, `--ban`, `--lan` |
| `lam-lai` | mở lại từ một bước | **`<ma>`**, **`--ve-buoc`**, **`--ly-do`** |
| `cho-bo-sung` | chờ thông tin | **`<ma>`**, **`--thieu`**, **`--ai`**, `--dieu-kien` |
| `bo-sung` | đã nhận bổ sung | **`<ma>`**, **`--noi-dung`** |
| `chan` | việc bị chặn | **`<ma>`**, **`--nguyen-nhan`**, **`--cach-go`**, `--ai` |
| `go-chan` | gỡ chặn | **`<ma>`**, **`--bang-chung`** |
| `xac-minh` | xác minh bước chưa rõ kết quả | **`<ma>`**, **`<buoc>`**, **`--bang-chung`**, `--da-xong` |
| `huy` | hủy việc | **`<ma>`**, **`--nguoi`**, **`--ly-do`** |
| `mo-lai` | mở lại việc đã đóng | **`<ma>`**, **`--ly-do`**, `--ve-buoc` |
| `hoan-tat` | hoàn tất việc | **`<ma>`**, **`--ban-giao`**, `--lan` |
| `sua` | sửa thông tin việc | **`<ma>`**, **`--ly-do`**, `--han`, `--nguon-han`, `--phu-trach`, `--don-vi`, `--viec`, `--doi-tuong`, `--ky`, `--phu-thuoc`, `--ne-tranh` |
| `phut` | ghi thời gian đo thật | **`<ma>`**, **`--tay`**, **`--chuan-bi`**, **`--thao-tac`**, **`--kiem-sua`** |
| `cv-quet` | quét CV mới theo mốc | **`--dot`**, **`--thu-muc`**, `--toan-kho` |
| `cv-bang` | dựng bốn bảng tuyển dụng | **`--dot`**, **`--danh-muc`**, **`--ket-qua`**, `--toan-kho` |
| `cv-vong` | ghi kết quả một vòng của lượt | **`<ma>`**, **`--luot`**, **`--vong`**, **`--ket-qua`**, **`--nguoi`**, **`--bang-chung`** |
| `cv-tiep-nhan` | mở tiếp nhận khi ứng viên nhận lời | **`<ma>`**, **`--luot`**, **`--ngay`** |
| `tac-nhan` | danh mục tác nhân, hoặc phiếu của một tác nhân | `--ma` |
| `kiem-tac-nhan` | kiểm chéo danh mục tác nhân, quy tắc, nguồn, hợp đồng | Không có |
| `kiem-ket-noi` | kiểm mọi chỗ nối: đường gọi, Skill, quyền, nguồn, hợp đồng, bên nhận, vòng lặp, ca thử, phiên bản; xuất bản đồ kèm bằng chứng | `--ra`, `--so-viec`, `--chot`, `--du` |
| `tao-word` | tạo tệp Word để trình ký từ đúng bản đã soát, đọc lại và so chữ | **`<ma>`** |
| `sinh-tac-nhan` | sinh .claude/agents, phiếu đặc tả, ma trận từ danh mục | Không có |
| `nap-dau-vao` | nạp dữ liệu cho hàm (--ham <tên hàm>, chưa có --tep thì in khuôn), hoặc nạp cả phiếu đầu vào của một việc | **`<ma>`**, `--tep`, `--ham`, `--nguon`, `--yeu-cau`, `--duyet` |
| `cv-nap` | nạp hồ sơ ứng tuyển đã tiếp nhận vào việc 02B | **`<ma>`**, **`--danh-muc`**, **`--cau-hinh`**, `--vi-tri-mo` |
| `chuoi` | tình trạng từng hồ sơ trong chuỗi tác nhân | **`<ma>`** |
| `chay-tiep` | chạy hàm sẵn sàng, đóng gói việc cho Agent | **`<ma>`**, `--toi-da` |
| `van-ban-nap` | nạp công văn đến (10B), ghi chép họp (10C) hoặc mô tả sự việc sai (12G) cho Agent đọc | **`<ma>`**, **`--tep`** |
| `nap-buoc` | nạp dữ liệu cho Agent soạn hoặc Agent soát của một bước | **`<ma>`**, **`--buoc`**, `--yeu-cau`, `--tep`, `--nguon`, `--loc`, `--duyet`, `--ngay-ky`, `--nhom-viec`, `--cau-hinh` |
| `giao` | giao một tác nhân | **`<ma>`**, **`--tac-nhan`**, `--doi-tuong`, `--buoc` |
| `nhan-ket-qua` | nhận kết quả của một lần chạy | **`<ma>`**, `--tep` |
| `tra-loi` | người có quyền trả lời câu hỏi của tác nhân | **`<ma>`**, **`--nguoi`**, **`--bang-chung`**, `--gia-tri` |
| `thu-lai` | cho phép thử lại lần chạy lỗi | **`<ma>`**, **`--nguoi`**, **`--ly-do`** |
| `nhan-ban-giao` | bên nhận xác nhận đã nhận | **`<ma>`**, **`--nguoi`**, **`--bang-chung`** |
| `tra-ban-giao` | bên nhận trả lại | **`<ma>`**, **`--nguoi`**, **`--ly-do`** |
| `cv-danh-gia` | xuất kết quả đối chiếu cho bước lập bốn bảng | **`<ma>`**, **`--cau-hinh`** |
| `tom-tat` | bảy mục trả lời chị | **`<ma>`** |
| `loi-tac-nhan` | lần chạy lỗi, câu hỏi đang chờ người | Không có |
| `dang-bai` | xem trước, đăng hoặc hẹn giờ bài đã duyệt lên Page; đối chiếu; hủy lịch | **`<ma>`**, `--gui`, `--doi-chieu`, `--huy` |
| `tu-dong` | tự động hóa: xem, chạy thử, chạy, bật, tắt | `--tac-vu`, `--ky`, `--nguoi`, `--bang-chung`, `--dot`, `--thu-muc`, `--don-vi`, **`<viec> xem/chay/den-han/bat/tat/theo-doi/da-xem/lenh-windows/lam`** |
| `tu-hoc` | tự học: phiếu rút kinh nghiệm, bài học, ca thử, duyệt, đo | `--viec-lam`, `--tot`, `--loi`, `--bang-chung`, `--nguyen-nhan`, `--xu-ly`, `--ket-qua`, `--dang-do`, `--tin-hieu`, `--cho-phien`, `--khi-gap`, `--thuc-hien`, `--kiem-bang`, `--ngoai-le`, `--skill`, `--nguon`, `--su-viec`, `--loai`, `--loai-ca`, `--truot`, `--doi-chung`, `--nguoi`, `--ly-do`, `--khoi-phuc`, `--tep`, `--trang-thai`, `--viec`, **`<viec> tinh-hinh/phieu/hoc/ca-thu/tai-dien/duyet/ngung/bai-hoc/no/chi-so/gop/nap-dl35/xuat-dl35/da-day/kiem/phuc-hoi`**, `<ma>` |
