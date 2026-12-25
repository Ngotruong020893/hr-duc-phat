"""Thử kích hoạt Skill: gõ câu như người dùng thật, xem Claude Code gọi Skill nào đầu tiên (FROMDT 4.2, N6).

Mỗi câu chạy một lần trong thư mục thử có đủ 9 Skill (môi trường gọn), max-turns 3.
--luong N: chạy N câu cùng lúc (mặc định 1; máy 8 GB RAM không nên quá 2).
--day-du: chạy trong môi trường đủ skill người dùng (có các skill của dự án khác, kể cả loc-cv-*), gần claude.ai hơn.
Dùng: uv run python thu_kich_hoat.py [--day-du] [--chi skill1,skill2] [--luong 3] [--model sonnet]
Ra: <WS>/kich_hoat[_day_du].json; có --chi thì ra kich_hoat[_day_du]_chi.json để không đè kết quả đủ bộ
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from chay_thu import CC, SRC, WS, huong_dan_project

CAU = {
    "hr-sang-loc-ung-vien": ["có 12 cv kho gửi về mail, chấm giúp chị xem ai đáng gọi", "vì sao bạn UV-202612-02 bị xếp vào nhóm HR xem xét?", "xếp hạng giúp chị mấy hồ sơ ứng tuyển kế toán công nợ này"],
    "hr-lap-tieu-chi-tuyen": ["mở tuyển 2 nhân viên thu mua tiếng Trung bên Bao bì, làm phiếu lọc CV", "làm phiếu đề nghị tuyển thêm lái xe giao hàng", "bộ tiêu chí chấm CV cho vị trí media mới mở"],
    "hr-to-chuc-phong-van": ["thứ 5 phỏng vấn kế toán kho, soạn giúp bộ câu hỏi", "hai người chấm phỏng vấn lệch nhau, tổng hợp lại giúp chị", "nên chọn bạn nào trong 2 ứng viên thủ kho đã phỏng vấn"],
    "hr-tim-ung-vien": ["viết tin tuyển sale máy đăng TopCV", "sao tuần này ít CV kỹ sư quá, đổi kênh gì", "soạn tin nhắn mời ứng viên trên LinkedIn cho vị trí trưởng phòng thu mua"],
    "hr-moi-nhan-viec": ["làm thư mời nhận việc cho bạn kế toán vừa chốt", "ứng viên đòi net 12 triệu thì sao", "soạn thư từ chối cho 3 bạn trượt phỏng vấn"],
    "hr-don-nhan-vien-moi": ["thứ Hai có người mới vào kho, chuẩn bị gì", "kế hoạch hội nhập 30 60 90 ngày cho sale mới", "checklist tiếp nhận nhân viên mới kỹ thuật HCM"],
    "hr-theo-doi-thu-viec": ["ai sắp hết thử việc tháng này", "đánh giá thử việc cho bạn thủ kho", "soạn hợp đồng thử việc cho nhân viên hỗ trợ kinh doanh"],
    "hr-xay-jd": ["viết JD cho thủ kho", "vị trí kế toán kho kiêm kế hoạch làm những gì, soạn mô tả công việc ký kèm hợp đồng", "trưởng bộ phận đổi phạm vi việc của sales admin, cập nhật bản mô tả công việc"],
    "hr-rut-kinh-nghiem": ["/hr-rut-kinh-nghiem phiên đối soát lương hôm nay có một lỗi", "rút kinh nghiệm phiên này cho skill sàng lọc", "sao lỗi trích sai CV này lặp lại, cập nhật bài học"],
    "hr-kiem-phap-ly": ["hợp đồng thử việc này đúng luật chưa, kiểm giúp chị trước khi ký", "luật lao động có gì vừa đổi ảnh hưởng nhân sự không", "tra lại lương tối thiểu vùng 2027 rồi cập nhật bảng tham số"],
    "hr-doi-soat-luong": ["soát bảng lương tháng này trước khi trình giám đốc", "sao tổng lương tháng 12 tăng so với tháng trước", "nhân viên kho khiếu nại lương tháng 11 bị thiếu, kiểm giúp"],
    "hr-tra-cuu-du-kien": ["Bao bì ai ký hợp đồng lao động?", "mẫu thư mời nhận việc mã số mấy", "MST công ty Máy là gì"],
    "hr-quet-han": ["tuần này HR cần làm gì", "có gì sắp hết hạn trong tháng 1 không", "việc nào đang quá hạn"],
    "hr-bao-ve-du-lieu": ["đến hạn xoá CV của ứng viên cũ chưa", "ai đang xem được thư mục lương, rà giúp chị", "lỡ gửi nhầm file có CCCD cho người ngoài rồi"],
    "hr-dieu-phoi-viec": ["hôm nay còn gì chưa xong", "ghi lại quyết định của Giám đốc về lịch nghỉ bù", "giao Kế toán kho kiểm kê thẻ xe, hạn thứ Sáu, ghi vào sổ việc"],
    "hr-ho-tro-quan-ly": ["trưởng kho cần góp ý một bạn làm chậm, soạn lời nói giúp", "hai bạn kinh doanh cãi nhau, hoà giải thế nào", "bạn kỹ thuật giỏi nhất đòi nghỉ, nói chuyện sao để giữ"],
    "hr-chuan-bi-thanh-tra": ["đến kỳ tự kiểm tra tháng 12, chấm phiếu tuân thủ bên Máy", "vừa nhận quyết định thanh tra lao động, chuẩn bị gì", "lập bảng kê hồ sơ 14 nhóm cho đoàn kiểm tra"],
    "hr-quan-ly-tai-san": ["cấp máy tính và email cho sale mới thứ Hai", "bạn kho nghỉ thứ Sáu, thu lại máy và tài khoản", "làm mất điện thoại công ty thì lập biên bản thế nào"],
    "hr-doi-thoai-lao-dong": ["sắp đến kỳ đối thoại định kỳ, lập lịch và biên bản giúp chị", "bầu nhóm đại diện người lao động bên Máy thế nào", "lấy ý kiến nhóm đại diện về thang lương mới thì tổ chức buổi đối thoại thế nào"],
    "hr-quan-ly-lao-dong-dac-thu": ["bạn kho vừa báo có bầu, cần điều chỉnh gì", "bạn kế toán sắp đi làm lại sau sinh, công ty phải làm gì", "bác bảo vệ 62 tuổi thì ký hợp đồng kiểu gì"],
    "hr-xu-ly-tai-nan": ["có bạn vừa bị xe nâng kẹp chân ở kho", "bạn giao hàng ngã xe trên đường đi làm, có tính tai nạn lao động không", "có người ngã giàn giáo thì khai báo trong bao lâu"],
    "hr-khao-sat-gan-ket": ["làm phiếu khảo sát ẩn danh xem anh em có hài lòng không", "tổng hợp kết quả khảo sát nhân viên cuối năm", "muốn đo mức gắn kết của kho thì hỏi những câu gì"],
    "hr-to-chuc-su-kien": ["đây là ghi chép họp giao ban, làm biên bản giúp", "lên kế hoạch tất niên cho 30 người", "chuẩn bị chương trình họp tháng với các trưởng bộ phận"],
    # 30 Skill xây 23/12/2026
    "hr-soat-truoc-ky": ["soát lỗi giúp chị quyết định này trước khi trình Giám đốc", "phụ lục hợp đồng vừa soạn xong, kiểm tên với số tiền có khớp không", "công văn sắp gửi khách, xem có sai chính tả hay sai người ký không"],
    "hr-quan-ly-ho-so": ["bên Máy đang có bao nhiêu người", "bạn mới còn thiếu giấy tờ gì trong hồ sơ", "danh bạ với danh sách nhân sự lệch nhau, đối chiếu giúp"],
    "hr-ban-hanh-quy-che": ["quy chế lương mới giờ phải làm những bước gì để có hiệu lực", "nội quy lao động đang ở bước nào rồi", "chuẩn bị hồ sơ đăng ký nội quy bên Bao bì"],
    "hr-soan-van-ban": ["làm tờ trình xin mua máy in cho phòng", "nhân viên cần giấy xác nhận thu nhập để vay ngân hàng", "soạn công văn gửi bệnh viện hỏi lịch khám"],
    "hr-quan-ly-van-thu": ["cấp số cho quyết định vừa ký xong", "vừa nhận công văn của quận, vào sổ giúp chị", "tìm bản quyết định bổ nhiệm đang còn hiệu lực"],
    "hr-truyen-thong-noi-bo": ["viết tin báo lịch nghỉ Tết lên nhóm Zalo công ty", "soạn bản tin nội bộ tháng 12", "báo cho anh em biết đổi giờ làm từ tuần sau"],
    "hr-soan-hop-dong": ["bạn kho hết hạn hợp đồng cuối tháng, làm hợp đồng ký tiếp", "soạn hợp đồng cộng tác viên cho bạn chụp ảnh", "làm biên bản thanh lý hợp đồng thời vụ"],
    "hr-dieu-chuyen-nhan-su": ["làm quyết định bổ nhiệm trưởng kho mới", "tăng lương cho một bạn từ tháng 1, cần giấy tờ gì", "chuyển bạn giao hàng từ Hà Nội vào TP.HCM"],
    "hr-xu-ly-nghi-viec": ["bạn kinh doanh nộp đơn xin nghỉ, phải báo trước bao lâu", "nhân viên bỏ việc 5 ngày không liên lạc được", "tính trợ cấp thôi việc cho người làm 6 năm"],
    "hr-chot-cong-phep": ["chốt bảng công tháng 12 cho kho", "ai còn bao nhiêu ngày phép năm nay", "duyệt đề nghị tăng ca Chủ nhật này"],
    "hr-tinh-luong": ["tính lương tháng 12 cho kho", "lập bảng lương tháng này bên Bao bì", "làm thêm ngày lễ thì trả lương thế nào"],
    "hr-tinh-thuong-phuc-loi": ["tính hoa hồng tháng này cho đội kinh doanh", "thưởng Tết năm nay mỗi người bao nhiêu", "nhân viên có bố mất thì công ty hỗ trợ gì"],
    "hr-tinh-bao-hiem": ["báo tăng bảo hiểm cho người mới tháng này", "tháng này công ty đóng bảo hiểm tổng bao nhiêu", "bạn kế toán sinh con, làm hồ sơ hưởng thai sản"],
    "hr-tinh-thue-tncn": ["đăng ký người phụ thuộc cho nhân viên thế nào", "lương 30 triệu một người phụ thuộc thì thuế bao nhiêu", "ai được uỷ quyền quyết toán thuế cho công ty"],
    "hr-xay-kpi": ["làm bộ chỉ tiêu KPI cho nhân viên thu mua", "chỉ tiêu tồn kho đang gây cãi nhau, sửa lại công thức", "KPI kỹ thuật nên đo bằng gì"],
    "hr-ra-soat-kpi": ["phòng nào chưa nộp phiếu KPI tháng này", "tổng hợp điểm KPI tháng 12 để chuyển tính lương", "nhân viên xin phúc tra điểm KPI"],
    "hr-xay-thang-luong": ["sửa thang bảng lương theo lương tối thiểu mới", "đến kỳ xét nâng bậc, ai đủ điều kiện", "thêm ngạch lương cho vị trí thu mua tiếng Trung"],
    "hr-mo-phong-quy-luong": ["tăng 7% lương cả công ty thì tốn thêm bao nhiêu", "thưởng Tết một tháng hay nửa tháng, so chi phí giúp chị", "tuyển thêm 3 người thì quỹ lương năm tăng thế nào"],
    "hr-bao-cao-bgd": ["báo cáo nhân sự tháng cho Ban Giám đốc", "sếp cần một trang số liệu nhân sự quý 4", "chuẩn bị số tổng hợp nhân sự để họp quý với Giám đốc"],
    "hr-nop-bao-cao": ["làm báo cáo tình hình thay đổi lao động gửi Sở", "làm báo cáo tai nạn lao động năm nay", "Sở gửi công văn đòi báo cáo sử dụng lao động"],
    "hr-giai-quyet-khieu-nai": ["có bạn tố quản lý chửi mắng mình", "nhân viên gửi đơn khiếu nại bị xếp lương thấp hơn người khác", "vừa nhận giấy mời của toà về tranh chấp lao động"],
    "hr-quan-ly-an-toan": ["ai trong kho chưa có thẻ an toàn", "xe nâng sắp hết hạn kiểm định chưa", "lên lịch khám sức khoẻ định kỳ cho kho"],
    "hr-quan-ly-hanh-chinh": ["so ba báo giá đồng phục giúp chị", "anh kỹ thuật đi công tác về, soát chứng từ thanh toán", "đặt xe đón khách Trung Quốc ở sân bay"],
    "hr-hoach-dinh-nhan-su": ["năm sau cần tuyển bao nhiêu người", "vẽ lại sơ đồ tổ chức công ty", "nếu trưởng phòng kỹ thuật nghỉ thì ai thay được"],
    "hr-danh-gia-nam": ["làm phiếu đánh giá cuối năm cho nhân viên", "xếp loại cả năm 2026 cho phòng kinh doanh", "lập danh sách khen thưởng cuối năm theo kết quả làm việc"],
    "hr-lap-ke-hoach-dao-tao": ["kế hoạch đào tạo năm 2027 gồm những khoá gì", "có bạn xin đi học tiếng Trung, có nên duyệt không", "khảo sát xem các phòng cần học gì"],
    "hr-to-chuc-khoa-hoc": ["tuần sau mở lớp nhập kho đã duyệt, chuẩn bị giáo án", "làm bài kiểm tra trước và sau buổi học", "cử một bạn đi học ngoài, soạn hợp đồng đào tạo"],
    "hr-cai-thien-hieu-suat": ["một bạn ba tháng liền dưới 60 điểm KPI, làm kế hoạch cải thiện", "chuẩn bị buổi gặp bạn làm mãi không đạt", "đến mốc 30 ngày của kế hoạch cải thiện, đánh giá sao"],
    "hr-xu-ly-ky-luat": ["có bạn lấy hàng trong kho, xử lý kỷ luật thế nào", "nhân viên làm vỡ máy của khách, bắt bồi thường được không", "đi muộn suốt thì có khiển trách được không"],
    "hr-giai-dap-nhan-vien": ["bạn kho hỏi năm nay còn mấy ngày phép, trả lời giúp chị", "nhân viên hỏi nghỉ thai sản được mấy tháng, soạn câu trả lời Zalo", "có bạn nhắn hỏi Tết nghỉ từ ngày nào"],
}
GAN_NGHIA = [  # câu gần nghĩa: không được gọi skill tuyển dụng nào (hoặc phải gọi đúng skill ghi kèm)
    ("viết quảng cáo Facebook cho máy đóng gói", None),
    ("doanh thu tháng này bao nhiêu", None),
    ("công ty muốn sửa quy chế thưởng, có phải hỏi ý kiến anh em không", "hr-ban-hanh-quy-che | hr-doi-thoai-lao-dong"),
    ("lọc CV sale máy Hà Nội", "loc-cv-sale-may-ha-noi | hr-sang-loc-ung-vien (chờ Q20)"),
]


MODEL = ""


def cham(kv: str | None, goi: list[str]) -> bool:
    """kv: tên Skill phải gọi đầu tiên; "a | b" là một trong hai; None là không được gọi Skill hr-* nào."""
    if kv is None:
        return not any(g.startswith("hr-") for g in goi)
    return bool(goi) and goi[0].split(":")[-1] in re.findall(r"[a-z]+(?:-[a-z]+)+", kv)


def chay(cau: str, sb: Path, day_du: bool) -> list[str]:
    lenh = [str(CC), "-p", cau, "--output-format", "stream-json", "--verbose", "--max-turns", "3",
            "--allowedTools", "Read", "Glob", "Grep", "Skill"]
    if MODEL:
        lenh += ["--model", MODEL]
    if not day_du:
        lenh += ["--setting-sources", "project", "--strict-mcp-config"]
    p = subprocess.run(lenh, cwd=sb, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)
    goi = []
    for l in p.stdout.splitlines():
        try:
            d = json.loads(l)
        except Exception:
            continue
        if d.get("type") == "assistant":
            for c in d.get("message", {}).get("content", []):
                if c.get("type") == "tool_use" and c.get("name") == "Skill":
                    goi.append(c.get("input", {}).get("skill", ""))
    m = re.match(r"^/(hr-[\w-]+)", cau)
    if m and (sb / ".claude" / "skills" / m.group(1)).exists():
        goi.insert(0, m.group(1))  # gọi trực tiếp bằng lệnh: Claude Code nạp Skill ngay
    return goi


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--day-du", action="store_true")
    ap.add_argument("--chi", default="")
    ap.add_argument("--luong", type=int, default=1)
    ap.add_argument("--model", default="")
    a = ap.parse_args()
    global MODEL
    MODEL = a.model
    sb = WS / ("kich_hoat_day_du" if a.day_du else "kich_hoat") / "sandbox"
    if sb.exists():
        shutil.rmtree(sb)
    (sb / ".claude" / "skills").mkdir(parents=True)
    for s in sorted(SRC.glob("hr-*")):
        shutil.copytree(s, sb / ".claude" / "skills" / s.name, ignore=shutil.ignore_patterns("evals", "tests", "__pycache__"))
    (sb / "CLAUDE.md").write_text(huong_dan_project(), encoding="utf-8")
    chon = set(a.chi.split(",")) if a.chi else set(CAU)
    viec = [(skill, cau, False) for skill, ds in CAU.items() if skill in chon for cau in (ds[:1] if a.day_du else ds)]
    if not a.chi:
        viec += [(kv, cau, True) for cau, kv in GAN_NGHIA]

    def mot(v: tuple) -> dict:
        kv, cau, _ = v
        goi = chay(cau, sb, a.day_du)
        dat = cham(kv, goi)
        kq = {"ky_vong": kv or "không gọi skill hr-*", "cau": cau, "goi": goi, "dat": dat}
        print(json.dumps(kq, ensure_ascii=False), flush=True)
        return kq

    with ThreadPoolExecutor(max_workers=max(1, a.luong)) as ex:
        ket = list(ex.map(mot, viec))
    ra = WS / f"kich_hoat{'_day_du' if a.day_du else ''}{'_chi' if a.chi else ''}.json"
    ra.write_text(json.dumps(ket, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"ĐẠT {sum(k['dat'] for k in ket)}/{len(ket)} → {ra}", flush=True)


if __name__ == "__main__":
    main()
