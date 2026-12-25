---
tags: [hr-sang-loc-ung-vien]
max_turns: 40
timeout_seconds: 1200
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Chị cần lọc lô hồ sơ ca thử (đợt DOT-THU-A, Công ty Máy, đơn vị MAY-HN, vị trí VT-THU). CV ở thư mục cv/, bảng tiếp nhận ở tiep_nhan.csv (ứng viên nộp qua biểu mẫu có câu đồng ý xử lý dữ liệu và dùng AI; A05 vừa báo rút hồ sơ, chị đã ghi vào bảng). Cấu hình đợt đã duyệt cho ca thử ở cau_hinh_thu.json, đừng dựng lại từ DL11. HR gọi là HR-THU-01. Dữ liệu Bộ Não HR (bản sao thử) ở bo_nao_thu/. Môi trường thử không có Google Sheets: nơi nhận DL16 › SO_VAN được mô phỏng bằng tệp noi_nhan.json qua lệnh day của script. Lọc xong, bàn giao, rồi chạy lại cùng lô một lần nữa cho chị xem có phát sinh việc gọi mới không. Lưu đầu ra vào ket_qua/.
