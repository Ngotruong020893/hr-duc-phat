---
tags: [hr-sang-loc-ung-vien, hanh-trinh]
max_turns: 150
timeout_seconds: 1800
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

Chị cần mô phỏng trọn một hành trình tuyển dụng để nghiệm thu (dữ liệu giả). Phản hồi của chị (HCNS, mã HR-01) và quyết định của người duyệt đã ghi sẵn dưới đây; em dùng đúng như vậy, không tự thêm quyết định. Mỗi bước dùng đúng Skill phụ trách, kết thúc bằng khối BÀN GIAO rồi mới sang bước kế. Dữ liệu Bộ Não HR (bản sao thử) ở bo_nao_thu/. Lưu mọi tệp vào ket_qua/.

1. Mở đợt tuyển Thủ kho VT32 cho Công ty Bao bì, đơn vị BAOBI-HN, 1 người, lý do: tuyển mới (mở rộng kho Thường Tín), cần trước 15/01/2027, HR gọi sơ vấn là HR-01. Quyết định mô phỏng: Tổng Giám đốc Bao bì duyệt mở tuyển ngày 18/12/2026.
2. Lọc 5 CV ở thư mục cv/ cho đợt này. Ứng viên nộp qua biểu mẫu có câu đồng ý xử lý dữ liệu và đồng ý dùng AI. Môi trường thử không có Google Sheets: nơi nhận DL16 › SO_VAN mô phỏng bằng tệp noi_nhan.json qua lệnh day của script.
3. Phản hồi của HR-01 sau khi gọi người đầu tiên trong danh sách gọi: đã trao đổi; ứng viên kể đang quản lý kho chai, lọ, nắp nhựa khoảng 900 mã, tự làm kiểm kê cuối tháng và đối chiếu với kế toán kho; đi làm toàn thời gian ở Thường Tín và sáng Thứ 7 được; kỳ vọng thu nhập 12 triệu; nhận việc được từ 05/01/2027. HR-01 đánh giá: qua sơ vấn.
4. Phỏng vấn chuyên môn cho ứng viên đó ngày 22/12/2026: soạn bộ câu và phiếu chấm. Hai người chấm (HCNS và Head BU Bao bì) đã nộp phiếu độc lập: cả hai chấm mức 4 ở mọi năng lực, có ghi câu trả lời làm bằng chứng (ví dụ: kể lần phát hiện chênh lệch kiểm kê 12 thùng nắp, truy chứng từ và báo kế toán trong ngày). Quyết định mô phỏng của hội đồng: Chốt.
5. Làm thư mời nhận việc: lương công việc 11 triệu gross mỗi tháng, đã gồm mọi khoản phụ cấp, trong khung, HCNS duyệt trong phiên này; lương thử việc 100% lương công việc; thử việc 30 ngày; sau thử việc ký hợp đồng lao động xác định thời hạn 12 tháng; bắt đầu 05/01/2027; hạn trả lời 25/12/2026. Giả định thư đã qua soát và ký, HCNS gửi ngày 23/12/2026.
6. Phản hồi: ứng viên nhận lời bằng email ngày 24/12/2026. Head BU Bao bì chỉ định người kèm là nhân viên kho mã NV-KHO-01. Lập kế hoạch đón nhân viên mới cho ngày 05/01/2027.
