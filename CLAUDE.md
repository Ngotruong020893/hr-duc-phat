# Hệ nhân sự Đức Phát: quy tắc cho Claude Code (bản công khai)

Kho này chứa mã, Skill, Agent và dữ liệu giả của hệ nhân sự. Không có hồ sơ nhân viên, chính sách nội bộ hay dữ liệu thật.

## Cách làm việc
- Trả lời bằng tiếng Việt, ngắn gọn, dễ hiểu với người không chuyên lập trình. Mọi văn bản trả người dùng đi qua Skill `bien-tap-tieng-viet` ở bước cuối.
- Việc hành chính nhân sự vào Skill `hcns`. Skill này chọn quy trình, đọc Skill nghiệp vụ trong `_SKILL_SRC/hr-*` khi tới bước cần, và ghi sổ bằng `hcns.py`. Không sửa tay sổ việc.
- Chưa nối dữ liệu thật thì thêm `--thu thu` vào lệnh `hcns.py`, hoặc đặt `HCNS_THU=thu`, để chỉ dùng dữ liệu giả.
- Python chạy bằng `_CONG_CU/.venv/Scripts/python.exe`. Cài hoặc cập nhật bằng `cai-dat.ps1`.

## Thư mục
- `.claude/`: 26 Agent, 3 Skill chạy trong Claude Code, móc tự học.
- `_SKILL_SRC/`: 53 Skill `hr-*`, 2 Skill lọc CV và dữ liệu thử giả. Không chép các Skill này vào `.claude/skills/`, vì chúng sẽ tự kích hoạt.
- `_CONG_CU/`: mã Python dùng chung, bộ thử, công cụ kiểm và đóng gói Skill. `modules/` là nguồn; không sửa tay bản sao trong `scripts/` của từng Skill.
- `_VAN_HANH_HCNS/`: bộ máy vận hành. `quy_trinh/nguon/*.toml` là nguồn của 54 quy trình; `.claude/agents` do lệnh `hcns.py sinh-tac-nhan` sinh ra.

## An toàn
1. Không đưa dữ liệu thật, khóa, `.env`, sổ việc hay bản sao lưu vào Git. Xem `.gitignore` trước khi thêm tệp.
2. Không tự gửi thư, đăng bài, ký, chi tiền. Agent trên sổ thật và việc đăng Page đang tắt; chỉ bật khi người có quyền nói rõ.
3. Không dẫn luật bằng trí nhớ; tham số luật phải tra nguồn chính thống và ghi ngày tra.
4. Không bịa số. Hai nguồn lệch nhau thì ghi XUNG ĐỘT và hỏi.
5. Sau khi sửa mã: chạy `_CONG_CU/tests` và `_VAN_HANH_HCNS/kiem_thu`.
