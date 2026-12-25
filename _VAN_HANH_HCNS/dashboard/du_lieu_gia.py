"""Dựng dữ liệu giả cho Dashboard. Mọi tên người, mã, ngày đều bịa. Giờ trong vùng thử là 10:30 ngày 05/01/2027.

Bài toán đối soát: đầu ngày 5 việc, mở mới 3, mở lại 1, hoàn tất 2, hủy 1, cuối ngày còn 6.
"""
from __future__ import annotations

import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(GOC / "dong_co"), str(GOC / "kiem_thu")]
import bang  # noqa: E402
import bao_cao  # noqa: E402
import dieu_phoi as dp  # noqa: E402
import mau_tac_nhan as mau  # noqa: E402
import quy_trinh as qt  # noqa: E402
import tu_dong  # noqa: E402
from hop_dong import LoiHopDong  # noqa: E402
from nen import Vung, bam_tep, ghi_chan  # noqa: E402
from so import So  # noqa: E402


class Dung:
    def __init__(self, v: Vung):
        self.v = v
        v.tao()

    def gio(self, s: str) -> So:
        (self.v.goc / "dong_ho.txt").write_text(s, encoding="utf-8")
        return So(self.v, "GIA-1")

    def tep(self, so: So, ma: str, ten: str, chu: str) -> str:
        p = (self.v.han_che / ma if so.viec[ma].get("mat") == "M3" else self.v.goc / "nhap") / ten
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(chu, encoding="utf-8")
        so.ghi("BIEN_TAP", "TEP", {"bam": bam_tep(p), "tep": p.name, "loai": "dữ liệu giả", "da_ra": "dữ liệu giả", "canh_bao": 0})
        return str(p)

    def di(self, ma: str, dung_o: str = "", chu: str = "") -> So:
        """Đi các bước còn lại đúng quy trình, dừng trước bước dung_o."""
        while True:
            so = So(self.v, "GIA-1")
            w = so.lay(ma)
            san = so.buoc_san_sang(w)
            if not san or san[0]["ma"] == dung_o:
                return so
            b = san[0]
            if b["loai"] == "CONG":
                So(self.v, f"GIA-{b['ma']}").xong_buoc(ma, b["ma"], "Kết luận đạt")
            elif b["loai"] == "DUYET":
                so.trinh(ma, b["ma"], f"{b['ten']}")
                so.duyet(ma, qt.nguoi_duyet(b["quyen"], w["don_vi"])[0], "Tin nhắn giả lập 09:00")
            else:
                t = self.tep(so, ma, f"{ma}_{b['ma']}_{w['lan']}.md", chu or f"Kết quả giả của {ma}, bước {b['ma']}, lần {w['lan']}") if b["tep"] else ""
                so.xong_buoc(ma, b["ma"], "Đã làm xong", tep=t, bang_chung="Phiếu giả lập" if b["loai"] == "NGUOI" else "")


def tao(v: Vung) -> Vung:
    d = Dung(v)
    so = d.gio("2027-01-02T08:30")
    nhan = lambda *a, **k: so.nhan(*a, **k)[0]["ma"]
    bang_a = nhan("Kiểm tra công tháng 12 trước khi tính lương", "05A", "MAY-HN", "", "2026-12", han="2027-01-05", nguon_han="Lịch chốt công, dữ liệu giả")
    cv = nhan("Xử lý hồ sơ ứng tuyển đợt thử", "02B", "MAY-HN", "DOT-GIA-01", "2027-01", han="2027-01-06", nguon_han="Hẹn sơ vấn, dữ liệu giả")
    nghi = nhan("Kiểm tra bàn giao của NS-THU-09", "09A", "MAY-HN", "NS-THU-09", han="2027-01-04", nguon_han="Đơn nghỉ việc giả", bang_chung="Đơn giả 01")
    cv_den = nhan("Trả lời công văn về an toàn kho", "10B", "BAOBI-HN", "CV-GIA-07", han="2027-01-03", nguon_han="Hạn ghi trong công văn giả")
    hop = nhan("Lập biên bản họp tuần khối sản xuất", "10C", "BAOBI-HN", "", "2027-W01", han="2027-01-05", nguon_han="Chị giao, dữ liệu giả")
    ho_so = nhan("Đối chiếu hồ sơ nhân sự kho", "04C", "MAY-HCM", "Kho", "2026-12")

    # việc công: bản 1 bị trả lại, bản 2 đang trình
    so.xong_buoc(bang_a, "B1", "Đủ bảng gốc và xác nhận của ba tổ")
    dp.nap(so, bang_a, str(mau.phieu_cong(v.goc / "nguon_gia" / "cong", "2027-01-02")))
    r, _ = dp.chay_ham(so, bang_a, "doi-soat-cong")
    dp.xac_nhan(so, f"BG-{r['run_id']}", "Quản lý trực tiếp", True, "Tin nhắn giả lập 10:00")
    so.xong_buoc(bang_a, "B2", "2 dòng lệch, 3 dòng khớp")
    so.nhan("Lấy phiếu làm bù của tổ hai", "05B", "MAY-HN", "Tổ hai", "2026-12", viec_cha=bang_a)
    so.xong_buoc(bang_a, "B3", "Tổ trưởng đã xác nhận hai dòng lệch", bang_chung="Phiếu giả lập 02")
    so.xong_buoc(bang_a, "B4", "Bảng công tháng 12", tep=d.tep(so, bang_a, "bang_cong_v1.md", "Bảng công tháng 12, Máy Hà Nội\n\nTổng số người: 3\n\nNS-02 ngày 02/12: 0,5 công\n\nNS-03 ngày 01/12: chưa có dữ liệu\n"))
    so.trinh(bang_a, "B5", "Chốt bảng công tháng 12", phuong_an="Chốt theo xác nhận của tổ trưởng", anh_huong="Lương tháng 12 của ba người")
    so.tra_lai(bang_a, "HCNS", "Còn một dòng chưa có dữ liệu", ve_buoc="B4")

    # hồ sơ ứng tuyển: chạy tới lúc chờ nhân sự xác nhận vị trí
    so.xong_buoc(cv, "B1", "Đã quét năm hồ sơ", tep=d.tep(so, cv, "quet.md", "Đã quét năm hồ sơ giả"))
    dp.nap(so, cv, str(mau.phieu_cv(v.goc / "nguon_gia" / "cv", "2027-01-02")))
    for x in dp.chay_tiep(so, cv, 9):
        if x["goi"] and x["doi_tuong"] != "UT05":
            dp.nhan(so, x["run_id"], mau.agent_gia(so, x["run_id"]))

    so.xong_buoc(nghi, "B1", "Đã soạn phương án", tep=d.tep(so, nghi, "phuong_an.md", "Phương án nghỉ việc giả"))
    so.trinh(nghi, "B2", "Chấp thuận ngày nghỉ của NS-THU-09", phuong_an="Nghỉ sau 45 ngày", anh_huong="Tổ lắp đặt thiếu một người")
    so.chan(cv_den, "Chưa có báo cáo kiểm tra kho", "Phòng kho gửi báo cáo kiểm tra", "Quản lý trực tiếp")
    d.di(ho_so)
    so = So(v, "GIA-1")
    so.hoan_tat(ho_so, "HCNS, bảng đối chiếu trong hồ sơ việc")
    bao_cao.chot_ngay(so)

    so = d.gio("2027-01-04T17:20")
    try:  # một gói quá giờ, một kết quả hỏng: để thấy lỗi và nút thử lại
        x = next(k for k in dp.chay_tiep(so, cv, 9) if k["doi_tuong"] == "UT05" and k["goi"])
        dp.nhan(so, x["run_id"], "Em đã đọc xong hồ sơ này.")
    except LoiHopDong:
        pass
    bao_cao.chot_ngay(so)

    so = d.gio("2027-01-05T08:05")
    bao_cao.ghi_nguon(so, "DL38", True, "Chế độ CHAY, lượt cuối 04/01 (dữ liệu giả)")
    bao_cao.ghi_nguon(so, "DL33", False, "Bảng đang mở ở máy khác (dữ liệu giả)")
    tu_dong.chay(so, "MO_NGAY")
    tu_dong.chay(so, "SAP_HAN")
    so = So(v, "GIA-1")
    so.xong_buoc(bang_a, "B4", "Bảng công tháng 12, đã bổ sung dòng thiếu", tep=d.tep(so, bang_a, "bang_cong_v2.md", "Bảng công tháng 12, Máy Hà Nội\n\nTổng số người: 3\n\nNS-02 ngày 02/12: 1 công, tổ trưởng xác nhận\n\nNS-03 ngày 01/12: 0 công, nghỉ không phép\n"))
    so.trinh(bang_a, "B5", "Chốt bảng công tháng 12, bản sửa", phuong_an="Chốt theo xác nhận của tổ trưởng", anh_huong="Lương tháng 12 của ba người")
    nhan = lambda *a, **k: so.nhan(*a, **k)[0]["ma"]
    ra_han = nhan("Rà hạn giấy phép quý 1", "12A", "BAOBI-HN", "", "2027-Q1", han="2027-01-07", nguon_han="Chị giao, dữ liệu giả")
    phep = nhan("Duyệt phép tổ lắp đặt", "05B", "MAY-HCM", "Tổ lắp đặt", "2027-01")
    su_kien = nhan("Chuẩn bị họp mặt đầu năm", "10E", "BAOBI-HN", "", "2027-01")
    so.cho_bo_sung(ra_han, "Bản chụp giấy phép còn hạn", "HCNS")
    so.huy(su_kien, "HCNS", "Gộp vào chương trình chung")
    so = d.di(hop)
    so.hoan_tat(hop, "Các quản đốc, biên bản trong hồ sơ việc")
    so = d.di(phep)
    so.hoan_tat(phep, "Tổ trưởng, phiếu phép trong hồ sơ việc")
    so.mo_lai(ho_so, "Thiếu hai hồ sơ ở kho mới")
    so = d.gio("2027-01-05T10:30")
    for luong_sai in ("ENTITY_MISMATCH", "VUOT_QUYEN"):
        ghi_chan(v, "giao" if luong_sai[0] == "E" else "duyet", cv if luong_sai[0] == "E" else bang_a, luong_sai, "dữ liệu giả")
    bang.ghi_html(so)
    return v


def dung(ten: str = "dashboard-thu", moi: bool = False) -> Vung:
    """Dựng một vùng mới. Không xóa vùng cũ: đã có thì thêm số vào tên."""
    n, t = 1, ten
    while Vung(t).goc.exists():
        n += 1
        t = f"{ten}-{n}"
    return tao(Vung(t))


if __name__ == "__main__":
    print(dung().goc)
