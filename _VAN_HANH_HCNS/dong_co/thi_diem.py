"""Lập tệp Excel theo dõi thí điểm từ danh mục luồng và nhãn kiểm thử. Chạy: python dong_co/thi_diem.py"""
import sys
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

sys.path.insert(0, str(Path(__file__).resolve().parent))
import quy_trinh as qt  # noqa: E402
import tai_lieu  # noqa: E402
from nen import GOC, LoiHCNS, in_ngang  # noqa: E402


def trang(wb, ten, cot, dong, rong):
    ws = wb.create_sheet(ten)
    ws.append(cot)
    for d in dong:
        ws.append(d)
    for o in ws[1]:
        o.font, o.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="2F5D50")
    for h in ws.iter_rows():
        for o in h:
            o.alignment = Alignment(wrap_text=True, vertical="top")
    for i, r in enumerate(rong, 1):
        ws.column_dimensions[get_column_letter(i)].width = r
    ws.freeze_panes = "A2"
    in_ngang(ws)
    return ws


def lap(dich: Path):
    if dich.exists():  # chị đã ghi nhật ký hoặc quyết định thì không được đè
        cu = load_workbook(dich)
        if any(o.value not in (None, "") for h in cu["NHẬT KÝ"].iter_rows(min_row=2) for o in h) or any(h[6].value for h in cu["54 LUỒNG"].iter_rows(min_row=2)):
            raise LoiHCNS(f"“{dich.name}” đã có nội dung chị ghi, không lập lại đè lên.")
    wb = Workbook()
    wb.remove(wb.active)
    trang(wb, "CÁCH DÙNG", ["Mục", "Nội dung"], [
        ["Mục đích", "Ghi lại việc thật chạy qua hệ trong thời gian thí điểm, để quyết định luồng nào dùng chính thức, luồng nào phải sửa."],
        ["Đợt thí điểm 1", "Từ 24/12/2026 đến 06/01/2027, chị duyệt ngày 23/12/2026. Sáu luồng: 10A văn bản đi, tờ trình; 10B công văn đến; 10C họp, biên bản; 04C đối chiếu hồ sơ nhân sự; 12A rà hạn; 02B xử lý CV mới."],
        ["Mỗi việc một dòng", "Điền ở trang NHẬT KÝ khi việc xong hoặc bị trả lại. Chỉ ghi mã việc, không ghi họ tên, lương hay số điện thoại."],
        ["Đề xuất để dùng chính thức", "Một luồng có từ ba việc thật hoàn tất, không có lỗi nặng, và chị không phải sửa lại nội dung chính. Đây là đề xuất, chị quyết con số."],
        ["Lỗi nặng", "Sai đơn vị, sai người duyệt, sai số tiền hoặc ngày, lộ thông tin riêng, làm việc chị chưa cho phép."],
        ["Gặp lỗi nặng", "Dừng dùng luồng đó, nói với em: “Ghi lỗi luồng …: …”, rồi làm tay việc đang dở."]], [30, 130])
    ws = trang(wb, "NHẬT KÝ", ["Ngày", "Mã việc", "Luồng", "Đúng quy trình", "Đúng đơn vị, người duyệt", "Số lần trả lại", "Phải sửa gì", "Mức lỗi", "Phút làm tay trước đây", "Phút làm với hệ", "Kết luận của chị"],
               [], [12, 16, 10, 14, 18, 12, 44, 12, 16, 16, 30])
    for cot, ds in (("D", '"Có,Không"'), ("E", '"Có,Không"'), ("H", '"Không lỗi,Nhẹ,Nặng"')):
        dv = DataValidation(type="list", formula1=ds, allow_blank=True)
        ws.add_data_validation(dv)
        dv.add(f"{cot}2:{cot}400")
    nh = tai_lieu.nhan()
    dong = []
    for i, (m, l) in enumerate(sorted(qt.tat_ca().items()), 2):
        k = nh.get(m, {})
        dem = lambda dk="": f"=COUNTIFS('NHẬT KÝ'!$C:$C,$A{i}{dk})"
        dong.append([m, l["ten"], tai_lieu.NHAN.get(k.get("nhan", "CHUA")), k.get("ly_do", ""), dem(), dem(",'NHẬT KÝ'!$H:$H,\"Nặng\""), None])
    trang(wb, "54 LUỒNG", ["Luồng", "Tên", "Kết quả kiểm thử", "Căn cứ", "Số việc thật đã ghi", "Số lỗi nặng", "Chị quyết: dùng chính thức, sửa hay dừng"], dong, [9, 38, 28, 70, 14, 12, 30])
    wb.save(dich)
    return dich


if __name__ == "__main__":
    print(lap(GOC / "nghiem_thu" / "THEO_DOI_THI_DIEM.xlsx"))
