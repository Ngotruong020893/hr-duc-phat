# Nối một Agent mới vào quy trình

Có tệp Agent chưa phải là Agent đã nối. Agent chỉ được tính là đã nối khi điều phối gọi nó ở đúng bước, máy nhận kết quả và bước sau dùng kết quả đó.

## Bảy việc, theo thứ tự
1. **Khai báo** trong `tac_nhan/tac_nhan.toml` theo mẫu dưới. Không sửa tay tệp trong `.claude/agents/`.
2. **Chọn bước.** Mỗi bước chỉ có một chủ. Hai Agent cùng một bước thì mỗi bên phải có `dieu_kien` khác nhau.
3. **Hợp đồng dữ liệu.** Agent soạn, Agent soát dùng hợp đồng có sẵn. Việc khác thì thêm hợp đồng và hai ví dụ (đạt, từ chối) trong `hop_dong/`.
4. **Ca thử.** Thêm mã bước vào ca của quy trình đó trong `kiem_thu/ca_luong.toml`: một câu chị hay nói, không nêu tên Agent, kèm dữ kiện giả.
5. **Sinh và kiểm:** `hcns sinh-tac-nhan`, `hcns kiem-tac-nhan`, `hcns kiem-ket-noi`. Còn P0, P1 thì sửa.
6. **Chạy thật ở bản sao:** `kiem_thu/chay_chuoi.py`. Xem Agent có được gọi khi câu giao việc không nêu tên nó hay không.
7. **Chốt mốc:** `hcns kiem-ket-noi --chot`. Chốt mốc không bật Agent. Muốn chạy ở sổ thật, chị nói rõ tên phần cần bật.

## Mẫu khai báo
```toml
[[tac_nhan]]
ma = "soan-<nhóm việc>"          # chữ thường, gạch nối, không trùng
phien_ban = "1.0"                 # bỏ dòng này thì theo phiên bản chung; đổi nội dung là phải tăng
kieu = "AGENT"                    # AGENT đọc hiểu văn bản; HAM so khớp, tính toán
vai = "SOAN"                      # SOAN soạn, SOAT soát; Agent không theo bước thì bỏ dòng này
nhom = "11"
muc_tieu = "Một câu: làm ra cái gì"
goi_khi = "Điều kiện gọi"
loai_tru = "Việc không được làm"
dau_ra = "Sản phẩm bàn giao"
nguon = ["DL08.CHINH_SACH", "YEU_CAU.VIEC", "TEP_KEM.VIEC", "BAN_NHAP.VIEC"]   # chỉ nguồn thật sự cần
skill = "hr-<Skill của bước>"
quy_tac = ["QT-SOAN-01", "QT-SOAN-02", "QT-SOAN-03", "QT-SOAN-04"]
buoc = ["11A.B3"]                 # quy trình.bước, đã có trong quy_trinh/nguon
thu_tu = 1
hop_dong = "soan-viec"
mo_hinh = "sonnet"
so_luot = 24
cam = ["Tự duyệt, ký, gửi, đăng, chi tiền, ghi sổ hay lưu Drive"]
mat = "M2"
noi_nhan = "HCNS"
nguoi_kiem = "HCNS"
nguoi_quyet = "HCNS"
```

## Lệnh kiểm tra báo gì
| Mức | Nghĩa | Ví dụ |
|---|---|---|
| P0 | Có thể gây hại, dừng ngay | Agent được cấp quyền ngoài khai báo |
| P1 | Đứt nối, chưa được phát hành | Bước không ai gọi, thiếu Skill, thiếu nguồn bắt buộc, thiếu ca thử, đổi nội dung mà không tăng phiên bản, Agent vừa thêm, đổi tên hoặc gỡ mà chưa chốt mốc |
| P2 | Cần người xem | Skill nhắc tới nguồn mà Agent chưa được đọc |

Xem bản đồ từng bước kèm bằng chứng đã chạy: `hcns kiem-ket-noi --so-viec "<vùng thử>" --ra ban_do.csv`.

## Sáu mức bằng chứng
0 mới khai báo · 1 nạp được gói · 2 kết quả mẫu qua máy kiểm · 3 Agent thật đã trả kết quả · 4 bước sau đã dùng kết quả · 5 đã chạy ở sổ thật. Đổi phiên bản Agent thì bằng chứng cũ không còn tính.
