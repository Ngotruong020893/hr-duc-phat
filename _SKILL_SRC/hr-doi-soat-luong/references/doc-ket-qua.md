# Đọc kết quả đối soát – hr-doi-soat-luong

Mục lục: 1 Bốn trang tính · 2 Mức vấn đề · 3 Tách chênh tổng ("sao tổng lương tăng") · 4 Khiếu nại lương một người · 5 Ví dụ tóm tắt

## 1. Bốn trang tính
| Trang | Nội dung | Cột chính |
|---|---|---|
| TONG_QUAN | Kết luận, số người, tổng hiện tại, tổng đề nghị chi, chênh lệch, đếm vấn đề theo mức (công thức COUNTIF); cơ sở tính lại; bảng theo pháp nhân nếu có khai; bảng "Vì sao tổng khác kỳ trước" nếu có kỳ trước | – |
| VAN_DE | Mỗi vấn đề một dòng, xếp CAO → TRUNG BÌNH → THẤP; "(cả bảng)" là vấn đề không của riêng ai, "chưa tính" là chưa có số tiền (không phải 0) | Mức · Vấn đề · Mã NV · Ảnh hưởng (đ) · Phát hiện · Khuyến nghị · Trạng thái xử lý |
| DOI_CHIEU | Từng khoản từng người: trong bảng lương và tính lại hoặc theo nguồn | Khoản · Mã NV · Trong bảng · Tính lại/nguồn · Chênh (công thức) · Trạng thái KHỚP/CHÊNH/THIẾU NGUỒN · Nguồn |
| KIEM_TRA_CONG_THUC | Ô lỗi, tham chiếu hỏng, công thức khác các dòng còn lại, số gõ tay giữa cột công thức, tổng không phủ hết dòng | Ô · Cột · Loại · Công thức/giá trị · Công thức phổ biến |

Trạng thái xử lý ở VAN_DE do HCNS cập nhật sau khi người có thẩm quyền quyết (ĐÃ SỬA / CHẤP NHẬN / BỎ KHOẢN).

## 2. Mức vấn đề
| Mức | Gồm | Kết luận |
|---|---|---|
| CAO | Chênh quá 1 đồng khi tính lại hoặc so nguồn; khoản không có chứng từ; thiếu tệp nguồn; trùng mã (trong bảng hoặc trong tệp nguồn); dòng có tiền mà không có mã; dòng tổng khác tổng các dòng; không đọc được số thực nhận; chưa khai nguồn hoặc chưa tính lại thực nhận; đầu vào chưa khoá; người thuộc pháp nhân khác; khoản phạt tiền trong lương; ô lỗi, tham chiếu hỏng; tổng không phủ hết dòng | CHƯA TRÌNH DUYỆT CHI |
| TRUNG BÌNH | Không tính lại được (thiếu dữ liệu); biến động lớn chưa giải thích; số gõ tay giữa cột công thức; công thức khác dòng còn lại; có trong nguồn mà không có trong bảng | TRÌNH DUYỆT ĐƯỢC SAU KHI GIẢI THÍCH |
| THẤP | Người mới, người nghỉ so với kỳ trước; thiếu bảng kỳ trước; dòng của pháp nhân khác bị tách | Ghi chú |

Script xếp mức theo quy tắc; Skill đọc lại và có thể hạ mức khi có chứng từ giải thích (ghi rõ chứng từ), không hạ mức chỉ vì người dùng yêu cầu.

## 3. Tách chênh tổng ("sao tổng lương tăng")
1. Khai `ky_truoc` và `thanh_phan_chenh` (`cau-hinh.md` mục 5), chạy công cụ.
2. Đọc `chenh_ky` công cụ in ra, cũng là bảng "Vì sao tổng khác kỳ trước" ở TONG_QUAN: người mới, người không còn, từng thành phần của người ở lại, chỗ sai trên bảng kỳ này. Các dòng cộng lại bằng đúng chênh tổng.
3. Số người tăng, giảm, không đổi lấy ở cột Chi tiết; cột nào của bảng lương đổi, đổi ở bao nhiêu người lấy ở `cot_dau_vao_doi`. Không tự đếm, không tự cộng.
4. Có dòng "Chưa giải thích được": bổ sung thành phần rồi chạy lại; vẫn còn thì nói rõ số tiền chưa giải thích được.
5. Bảng trả lời: nhóm · số người · số tiền · lý do · chứng từ.

## 4. Khiếu nại lương một người
- Chỉ đọc dòng của người đó và các tệp nguồn của người đó.
- Trả lời theo từng khoản: trong bảng · tính lại · nguồn · chênh · nguyên nhân. Kết luận đúng hay sai; sai thì đề xuất điều chỉnh kỳ này hoặc kỳ sau, người có thẩm quyền quyết.
- Không gửi bảng lương của người khác.

## 5. Ví dụ tóm tắt
```
1. CHƯA TRÌNH DUYỆT CHI – 3 vấn đề CAO.
2. Tổng thực nhận hiện tại: <số> đồng (<n> người, MAY, T12/2026).
3. Tổng đề nghị chi: <số> đồng; khác ô "Tổng tính lại" trong tệp thì nói rõ chênh vì khoản nào.
4. Chênh lệch: <số> đồng, do 1 dòng tính sai và 1 khoản doanh số lệch nguồn.
5. Trước khi duyệt: người lập bảng sửa dòng <mã>; Kế toán xác nhận lại doanh số <mã>; Giám đốc quyết khoản phạt đi muộn.
```
