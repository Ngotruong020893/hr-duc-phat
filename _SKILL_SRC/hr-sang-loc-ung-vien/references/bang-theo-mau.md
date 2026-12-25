# Bảng lọc CV theo mẫu của HCNS và chấm lần hai

Mẫu `assets/bang_loc_cv_mau.xlsx` do HCNS giao ngày 24/12/2026. Dùng khi HCNS muốn xem kết quả lọc của một đợt hoặc cả kho trong một bảng. Bảng có họ tên, điện thoại nên chỉ lưu ở thư mục mật.

## 1. Vị trí ứng tuyển
- Tên thư mục HCNS xếp CV là vị trí ứng tuyển (HCNS quyết ngày 24/12/2026). TN là trưởng nhóm, HCNS là hành chính nhân sự.
- Thư mục chỉ rõ một vị trí có tiêu chí ĐÃ DUYỆT: ghi “Đã xác định”, chấm theo vị trí đó. CV ghi vị trí khác thì vẫn theo thư mục, nêu chỗ lệch ở lý do chính.
- Thư mục ứng với nhiều vị trí, hoặc CV nằm ở hai thư mục khác vị trí: “Cần xác nhận vị trí”, hỏi HCNS.
- Vị trí chưa có bộ tiêu chí (ví dụ trưởng nhóm kế toán): không chấm nhờ tiêu chí của vị trí gần giống; ghi “Ngoài danh mục” hoặc “Cần xác nhận vị trí” và “Chưa có quy tắc”.

## 2. Chấm lần hai
AI chấm lại cùng một CV có thể lệch quanh 5 điểm, nên một lần chấm chưa đủ để kết luận hồ sơ gần ngưỡng.
1. `scripts/bang_theo_mau.py can-cham-lai bang.json` in các lượt phải chấm lại: từ ngưỡng gọi trở lên, hoặc cách một ngưỡng không quá `bien` điểm (mặc định 5; HCNS đổi được).
2. Chấm lần hai độc lập: người hoặc tác nhân chấm không được thấy điểm, nhận xét của lần một.
3. Hai lần cùng nhóm: giữ điểm lần một, ghi điểm lần hai vào `diem_lan_hai`. Ba nhóm là dưới ngưỡng loại, giữa hai ngưỡng, từ ngưỡng gọi. Hai lần đều từ ngưỡng gọi nhưng lệch quanh ngưỡng mời: xử lý theo mức thấp hơn, gọi sơ vấn. Khác nhóm, hoặc khác nhau về một điều kiện bắt buộc: `theo_quy_tac` là “Mâu thuẫn”, lý do nêu cả hai kết quả. Không lấy trung bình, không chọn lần cao hơn.
4. Hồ sơ “Không đạt bắt buộc” chỉ mới chấm một lần: ghi rõ ở phần trả lời, HR rà lại trước khi khép.

## 3. Tệp bang.json
- `nguong`: `loai`, `goi`, `moi` đọc từ DL08 › CS-TUYEN-NGUONG-CV. `vi_tri`: mỗi mã tin một dòng (vị trí, đơn vị, số tiêu chí, phiên bản, liên kết DL11).
- `luot`: mỗi lượt ứng tuyển một dòng. `ho_ten`, `ma_uv`, `duong_dan_cv`, `can_cu_nhan_dien`, `ly_do`, `cau_hoi` thiếu thì bảng tự báo “Cần xem xét”.
- `doi_chieu`: đủ mọi tiêu chí và điều kiện của vị trí. Điều kiện tối thiểu là “Bắt buộc”, tiêu chí chấm điểm là “Ưu tiên”. Đạt, Không đạt phải có câu trích nguyên văn và trang. CV không nêu thì “Chưa đủ thông tin” kèm câu hỏi, không ghi “Không đạt”.
- Giá trị được chọn và tên khóa: đầu tệp `scripts/bang_theo_mau.py`.

## 4. Lập và kiểm
1. `scripts/bang_theo_mau.py dien bang.json <ra>.xlsx`. Còn lỗi thì lệnh không tạo tệp: sửa ở `bang.json`, không sửa tay tệp Excel.
2. Nhóm Phù hợp, Cần xem xét, Không phù hợp do công thức của mẫu tính khi mở tệp. Có công cụ tính lại thì đối chiếu số lượt từng nhóm; không có thì nói rõ là chưa kiểm số sau khi mở.
3. Cột HR kiểm tra, Kết luận HR, Lý do của HR, Người duyệt, Ngày duyệt, Sơ vấn, Hẹn tiếp, Ghi chú HR để trống. AI không điền.
