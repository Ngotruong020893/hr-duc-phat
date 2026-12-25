# Nguồn mở đã tham khảo (đọc ngày 18/12/2026)

Chỉ lấy cách làm. Không chép tiêu chí, trọng số, quy định của đơn vị khác; không cài hệ thống, không chạy mã tải về. Phiên bản là commit cuối cùng chạm tệp, lấy từ GitHub API.

| Nguồn | Phiên bản | Giấy phép | Đã áp dụng | Bỏ qua, lý do |
|---|---|---|---|---|
| anthropics/knowledge-work-plugins › small-business/skills/hiring-screener/SKILL.md | 8c4d399 (17/12/2026) | Apache-2.0 | Chốt tiêu chí trước khi đọc CV; thiếu dữ kiện tách khỏi không đáp ứng ("cannot assess" → Chưa đủ bằng chứng); danh sách không chấm (tên, tuổi, giới tính, ảnh, địa chỉ, danh tiếng trường, khoảng trống, hình thức CV); không gửi, không hẹn khi chưa duyệt | Bốn dải interview/maybe/no: thay bằng sáu trạng thái bàn giao |
| …/hiring-screener/reference/fair_screening.md | 84d8efd (15/09/2026) | Apache-2.0 | Che định danh trước khi đánh giá (tiep_nhan.py che họ tên, liên hệ, giới tính, ngày sinh, hôn nhân, quê quán); mỗi tiêu chí một câu trích; không suy diễn khi thiếu | Che tên trường, năm tốt nghiệp: không che vì DL11 có điều kiện trình độ; thay bằng quy tắc không chấm danh tiếng trường |
| anthropics/knowledge-work-plugins › human-resources/skills/recruiting-pipeline/SKILL.md | 4fa3cb9 (24/02/2026) | Apache-2.0 | Theo dõi theo vòng; chỉ số thời gian, chuyển đổi theo vòng, nguồn | Tự cập nhật hệ thống tuyển dụng: không có hệ thống, nơi nhận là DL16 › SO_VAN |
| …/human-resources/skills/interview-prep/SKILL.md | 4fa3cb9 (24/02/2026) | Apache-2.0 | Câu hỏi giống nhau cho mọi ứng viên, theo năng lực; phiếu chấm thang nhất quán | Phần phỏng vấn trực tiếp thuộc `hr-to-chuc-phong-van` |
| clawnify/OpenRecruit › src/server/evidence.ts | 4dac04d (23/08/2026) | MIT | Chuẩn hoá (NFKC→NFC cho tiếng Việt, nối gạch ngắt dòng, gộp ngoặc, gạch, khoảng trắng, chữ thường); giữ số và phủ định; so bỏ khoảng trắng khi chữ PDF giãn; dò theo trang và hai trang liền; không ghép hai tệp; báo trang, tệp thật; câu trích tối thiểu 12 ký tự (trich_dan.py) | Chỉ "met" mới cần trích: ở đây "chưa đạt", "mâu thuẫn" cũng cần trích |
| clawnify/OpenRecruit › src/server/evidence.test.ts | 4dac04d | MIT | Ca thử: câu bịa, sai trang, câu ở tệp khác, câu quá ngắn, khoảng trắng PDF, "5 năm" khác "8 năm" (tests/test_so_van.py) | – |
| Bổ sung riêng cho tiếng Việt | – | – | Dò chữ phủ định bị cắt ngay trước câu trích ("chưa", "chưa từng", "không"); dò câu nằm trong tệp của ứng viên khác (nhầm người); báo khi chỉ khớp sau khi bỏ dấu (lỗi nhận dạng chữ) | – |
| frappe/hrms › job_applicant.py | 8c2db8f (11/12/2026) | GPL-3.0 | Chặn đơn vào đợt đã đóng (DONG → DUNG_LIEN_HE); trùng đơn tính theo người + vị trí, cho phép nộp vị trí khác | Không chép mã (GPL); chỉ lấy quy tắc nghiệp vụ |
| frappe/hrms › interview_feedback.py | e839993 (01/12/2026) | GPL-3.0 | Chỉ người được phân công mới ghi kết quả; một kết quả mỗi người, sửa phải có lý do | Điểm trung bình kỹ năng: không dùng ở vòng sơ vấn |
| docling-project/docling (README) | 75bbd03 (16/12/2026) | MIT | Danh sách định dạng, lưu ý bản quét cần nhận dạng chữ | Không cài: nặng, chưa kiểm khả năng đọc tiếng Việt; dùng pypdf, python-docx và đọc trực quan |
| jsonresume › packages/schema/schema.json | 3b8cce8 (22/11/2026) | MIT | Giai đoạn kinh nghiệm theo mốc năm-tháng, năm; vị trí hiện tại không có ngày kết thúc (kinh_nghiem.py: "nay", mốc chỉ có năm lấy khoảng ngắn nhất làm chắc chắn) | Cấu trúc JSON đầy đủ: không cần |

Tài liệu Claude Code về Skill và Skill Creator: khuôn thư mục (SKILL.md ngắn, references/, scripts/, assets/, evals/) theo SKILL-ARCHITECTURE mục 7 của xưởng.
