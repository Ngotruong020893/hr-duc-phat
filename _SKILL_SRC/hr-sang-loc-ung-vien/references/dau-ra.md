# Đầu ra

Mục lục: 1 Nơi lưu và quyền · 2 Danh sách gọi · 3 Phiếu gọi · 4 Sổ kiểm soát · 5 Báo cáo quản lý · 6 Mẫu rà soát · 7 Câu trả lời chat

## 1. Nơi lưu và quyền
| Đầu ra | Tệp | Thư mục trên Drive | Ai xem |
|---|---|---|---|
| Danh sách gọi | `YYYY-MM-DD_<PN>_DanhSachGoiSoVan_<MA_VT>_<mã đợt>.xlsx` | `03_KET_QUA/_MAT/YYYY-MM/SO_VAN_<mã đợt>/GOI/` | HR gọi |
| Phiếu gọi | `PhieuGoi_<mã đơn>.docx` | như trên | HR gọi |
| Sổ kiểm soát | `YYYY-MM-DD_<PN>_SoKiemSoatLoc_<MA_VT>_<mã đợt>.xlsx` | `…/SO_VAN_<mã đợt>/KIEM_SOAT/` | HCNS, người xử lý ngoại lệ |
| Phiếu bàn giao chuyên môn | `BanGiaoChuyenMon_<mã đơn>.docx` | `…/SO_VAN_<mã đợt>/CHUYEN_MON/` | HCNS, hội đồng phỏng vấn |
| Báo cáo quản lý | `YYYY-MM-DD_<PN>_BaoCaoLoc_<MA_VT>_<mã đợt>.xlsx` | `03_KET_QUA/YYYY-MM/` | Quản lý (chỉ số tổng hợp) |
| Sổ bàn giao | `SoBanGiao_<PN>_<YYYY-MM-DD-HHMM>.json` | `03_KET_QUA/_MAT/SO_VAN/` | HCNS |

Script ghi vào thư mục làm việc `--ra` bốn thư mục con: `GOI/`, `KIEM_SOAT/`, `CHUYEN_MON/` → tải lên đúng thư mục `_MAT` như bảng; `BAO_CAO/` → tải lên `03_KET_QUA/YYYY-MM/` (không để trong `_MAT`). Tên công ty ở lời mở đầu phiếu gọi lấy từ `ten_cong_ty` của cấu hình (điền theo DL01), không có thì ghi "Công ty Máy" / "Công ty Bao bì".

Tạo tệp mới bằng connector; không bật chia sẻ theo liên kết; quyền thư mục do HCNS cấp. Tệp CV, `danh_muc.json`, bản đánh giá chỉ ở thư mục làm việc trong phiên, không đưa lên kết quả. Dữ liệu Bao bì: nêu một dòng rủi ro theo hướng dẫn Project.

## 2. Danh sách gọi (một trang tính DANH_SACH_GOI)
Cột: STT · MA_DON · VI_TRI · DON_VI · HO_TEN · DIEN_THOAI (dạng chữ, giữ số 0 đầu) · HR_PHU_TRACH · HAN_GOI · LY_DO_QUA_VONG_CV (tối đa 3, có trích dẫn) · DIEM_CAN_HOI · PHIEU_GOI · LUU_Y (đủ điều kiện nhiều vị trí, phiếu cập nhật) · BAN_GIAO · KHOA.
- Chỉ việc gọi mới hoặc phiếu cập nhật của lần chạy này. Không có ngoại lệ, không có trang tính ẩn.
- Cột BAN_GIAO ghi trạng thái lúc xuất ("chờ nơi nhận xác nhận"); trạng thái sau đó xem ở DL16 › SO_VAN hoặc sổ bàn giao.
- Không ai đủ điều kiện: tệp có tiêu đề và một dòng "Không có hồ sơ mới đủ điều kiện gọi trong lần lọc này"; lý do chi tiết nằm ở sổ kiểm soát.
- Mọi ô ghi dạng chữ; chữ bắt đầu bằng "=" không thành công thức (script chặn).

## 3. Phiếu gọi (đọc trong một phút)
1. Mở đầu xin phép trao đổi, hỏi có tiện không, hẹn lại nếu chưa tiện.
2. Vì sao hồ sơ qua vòng CV: tối đa 3 lý do, mỗi lý do một câu trích kèm mã tệp, trang.
3. Câu hỏi chung của vị trí, nguyên văn DL11 › SO_VAN, hỏi như nhau với mọi ứng viên, kèm dấu hiệu cần lắng nghe.
4. Câu hỏi riêng theo CV (1–3) và điểm phải xác minh (điều kiện "Chưa đủ bằng chứng" được xác minh khi sơ vấn, điểm vòng SO_VAN).
5. Ô ghi chép để trống: kết quả liên lạc, bằng chứng mới, kỳ vọng thu nhập (chỉ ghi nhận), ngày có thể nhận việc, đánh giá sơ vấn, bước tiếp theo. Không điền sẵn kết quả.
Mẫu đạt: `references/vi-du.md`.

## 4. Sổ kiểm soát (mã đơn, không họ tên, không điện thoại)
| Trang tính | Nội dung |
|---|---|
| TOM_TAT | đợt, phiên bản tiêu chí, người duyệt; đối soát số tệp, số đơn, số người; số đơn mỗi trạng thái; việc mới, thu hồi; số lỗi |
| PHIEN_BAN_TIEU_CHI | toàn bộ tiêu chí đã dùng, vòng, mức, nguồn |
| TRANG_THAI | mỗi đơn: trạng thái chính, lý do, vướng mắc khác, phép tính điểm, cờ (trùng, cập nhật, nhiều vị trí), câu lệnh lạ trong CV |
| DOI_CHIEU | `mã đơn · mã tiêu chí · kết quả · trích dẫn · mã tệp và trang/mục · diễn giải · cần xác minh` kèm kết quả kiểm trích và phần đã tra |
| NGOAI_LE | đơn không đủ điều kiện gọi: bước tiếp theo, người xử lý, hạn (chưa có quy định thì ghi để HCNS đặt), câu hỏi bổ sung; "quá hạn không tự loại" |
| THU_HOI | việc bị thu hồi, có cần báo HR không |
| BAN_GIAO | mọi việc trong sổ, trạng thái bàn giao, lịch sử |
| THAY_DOI | trạng thái đơn đổi từ gì sang gì, lý do, lúc nào |
| MAU_RA_SOAT | mẫu ngẫu nhiên để rà soát độc lập (mục 6) |
| KIEM_TRA | lỗi phải sửa; "Không có lỗi" khi đạt |

## 5. Báo cáo quản lý
Theo vị trí, đợt (nguồn và kỳ tuyển lấy từ cột nguồn, ngày nhận). Mỗi tỷ lệ ghi tử số và mẫu số:
- Số tệp, số đơn, số người; số đơn mỗi trạng thái.
- Thời gian từ nhận đơn đến sẵn sàng gọi (trung vị, giờ).
- Tỷ lệ qua sơ vấn = số QUA / số đã hoàn tất sơ vấn (QUA + CHUA_QUA).
- Số lượt bàn giao trùng (sổ và nơi nhận).
- Tỷ lệ hồ sơ được người duyệt xác nhận đủ điều kiện trong mẫu rà soát nhóm chưa chuyển.
Không suy ra tỷ lệ bỏ sót toàn bộ từ nhóm đã gọi.

## 6. Mẫu rà soát
Mỗi nhóm CAN_RA_SOAT, CHO_BO_SUNG, CHO_DIEU_KIEN, LOI_DOC lấy ngẫu nhiên `so_mau_moi_nhom` đơn (mặc định 1), ghi hạt giống. Người phụ trách rà soát độc lập, điền XAC_NHAN_DU_DIEU_KIEN_GOI và ghi chú. Đơn người rà soát thấy lẽ ra đủ điều kiện: ghi phiếu bài học (lỗi đọc, lỗi quy tắc hay thiếu dữ liệu) và thêm ca thử.

## 7. Câu trả lời chat
1. Một dòng kết luận: số việc gọi mới, giao cho ai, nơi xem.
2. Đối soát: tệp, đơn, người; tệp trùng, tệp không đọc được.
3. Bảng mã đơn | trạng thái | lý do ngắn.
4. Ngoại lệ: ai xử lý, bước tiếp theo.
5. Không kiểm tra được, cần xác nhận (đồng ý xử lý dữ liệu, chưa ghi được nơi nhận, chữ chép từ ảnh…).
6. Khối BÀN GIAO. Không dán họ tên, số điện thoại vào chat.
