"""Rà lỗi chữ trong bản đăng Facebook trước khi giao HR.

Dùng:  python kiem_ban_dang.py <tệp.md> [--khong-tuyen] [--luat]
       (thay <tệp.md> bằng - để đọc từ bàn phím)

- Tệp có tiêu đề "## Bản đăng Facebook" thì chỉ rà các phần đó; không có thì rà cả tệp.
  Tiêu đề nhỏ hơn nằm trong phần đó (### Bao Bì, ### Máy) được tính là từng bài riêng.
- --khong-tuyen: bài không được mời nộp hồ sơ.   - --luat: bài luật, phải có số hiệu và nguồn công khai.
- Mã thoát: 0 không có mục CHẶN, 1 có mục CHẶN, 2 không đọc được bản đăng.
Chỉ bắt lỗi chữ. Không biết dữ kiện đúng hay sai, không thay việc đối chiếu nguồn.
tu_cam.py là bản chép của _CONG_CU/modules/tu_cam.py; muốn sửa mẫu câu phân biệt đối xử thì sửa ở _CONG_CU rồi chép lại.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tu_cam import quet  # noqa: E402

I = re.I
CHAN = [
    ("Mã dữ liệu nội bộ", r"\b(DL\d{2}[A-Z]?|VT\d{2}|CS-[A-Z]{2,}[\w-]*|XM-\d+|JD-\d+[\w-]*|YC-?\d+|NS\d{3,})\b", 0),
    ("Đường dẫn hoặc tên kho nội bộ", r"(drive|docs)\.google\.com|\b[A-Z]:\\|\b_MAT\b|Bộ Não HR|bo_nao\w*|\.gsheet|\.xlsx", I),
    ("Chỗ trống chưa điền", r"\[[^\]\n]{0,60}\](?!\()|<[^>\n]{1,60}>|_{3,}|\bTODO\b|\bx{2,}[/.]x{2,}\b|\.{4,}|…{2,}", I),
    ("Ghi chú nội bộ lẫn vào bài", r"chờ duyệt|chờ dữ liệu|chờ quyền ảnh|sẵn sàng trình duyệt|phiếu cho hr|giả lập|"
                                    r"nội bộ, không đăng", I),
    ("Mời để lại số điện thoại hoặc CV công khai", r"(để lại|bình luận|comment|cmt|thả)[^.\n]{0,30}\b(sđt|sdt|số điện thoại|số đt|cv|email|zalo)\b", I),
    ("Dấu Markdown, Facebook sẽ hiện nguyên dấu này", r"\*\*[^*\n]{0,40}|(?<!\w)__\w[^_\n]{0,40}|`[^`\n]{0,40}|\]\(https?:|^>.{0,40}|^\|.{0,40}", re.M),
    ("Chữ kiểu lạ, máy đọc màn hình không đọc được", r"[\U0001D400-\U0001D7FF]+", 0),
]
XEM = [
    ("Số điện thoại: đúng kênh HR xác nhận chưa?", r"(?<!\d)(?:\+?84|0)(?:[ .]?\d){8,10}(?!\d)", 0),
    ("Email: đúng kênh HR xác nhận chưa?", r"[\w.+-]+@[\w-]+\.[\w.-]+", 0),
    ("Hứa hẹn thu nhập hoặc thăng tiến", r"không giới hạn|cam kết (thu nhập|lương)|lương khủng|lên (tới|đến) \d+\s*(tr|triệu)|"
                                         r"thu nhập (tới|đến) \d+|chắc chắn (được )?thăng", I),
    ("Có phải ghi chú nội bộ sót lại?", r"cần xác nhận|cần xác minh|xung đột|bản nháp", I),
    ("Sáo ngữ, hô hào", r"môi trường (làm việc )?(năng động|chuyên nghiệp|trẻ trung)|đại gia đình|bứt phá|top đầu|nhanh tay|"
                        r"cơ hội vàng|chần chừ gì|còn chờ gì|không chỉ [^.\n]{2,60} mà còn|hãy cùng chúng tôi|lan tỏa|!{2,}", I),
]
MOI_NOP = r"(ứng tuyển|nộp (hồ sơ|cv)|gửi (hồ sơ|cv)|hồ sơ nhận đến|đang tuyển|tuyển gấp|apply)"
PHU_DINH = re.compile(r"(không|chưa|đừng|trước khi|khi|dừng|cách)\s+(\w+\s+){0,3}$", I)
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2705]")


def tach_ban_dang(t: str) -> list[tuple[str, str]]:
    """Trả về [(tên bài, nội dung bản đăng)]."""
    ra, ten, dang, buf, bac = [], "", False, [], 0
    for l in t.splitlines():
        if re.match(r"^#{1,6} ", l):
            if dang:
                ra.append((ten, "\n".join(buf).strip()))
            cap = len(l) - len(l.lstrip("#"))
            con, dang, buf = dang and cap > bac, False, []
            tieu_de = l.lstrip("# ").strip()
            if re.search(r"bản đăng facebook", tieu_de, I):
                dang, bac = True, cap
            elif con:
                dang, ten = True, tieu_de
            elif l.startswith("# "):
                ten = tieu_de
        elif dang:
            buf.append(l)
    if dang:
        ra.append((ten, "\n".join(buf).strip()))
    return ra


def ra_mot(vb: str, khong_tuyen: bool, luat: bool) -> tuple[list[str], list[str]]:
    chan, xem = [], []
    for ds, ra in ((CHAN, chan), (XEM, xem)):
        for ten, mau, co in ds:
            ra += [f"{ten}: “{m.group(0).strip()}”" for m in re.finditer(mau, vb, co)]
    xem += [f"Có thể là tiêu chí phân biệt đối xử ({k['nhom']}): “{k['cum_tu']}”" for k in quet(vb)]
    if khong_tuyen:
        for m in re.finditer(MOI_NOP, vb, I):
            (xem if PHU_DINH.search(vb[max(0, m.start() - 30): m.start()]) else chan).append(
                f"Bài không được mời nộp hồ sơ nhưng có: “{m.group(0)}”")
    if luat:
        if not re.search(r"\d+/\d{4}/[A-ZĐ]{2}", vb):
            chan.append("Bài luật thiếu số hiệu văn bản")
        if not re.search(r"https?://[\w.-]*(vbpl\.vn|chinhphu\.vn)", vb):
            chan.append("Bài luật thiếu đường dẫn nguồn chính thống (vbpl.vn hoặc chinhphu.vn)")
        if not re.search(r"\d{1,2}/\d{1,2}/\d{4}|ngày \d{1,2} tháng \d{1,2}", vb):
            chan.append("Bài luật thiếu ngày áp dụng")
    for l in vb.splitlines():
        chu = [c for c in l if c.isalpha()]
        if len(chu) >= 25 and sum(c.isupper() for c in chu) / len(chu) > 0.8:
            xem.append(f"Viết hoa cả dòng: “{l.strip()[:60]}”")
    n = len(EMOJI.findall(vb))
    if n > 2:
        xem.append(f"Có {n} emoji, nên tối đa 2")
    n = len(re.findall(r"(?<!\S)#\w+", vb))
    if n > 3:
        xem.append(f"Có {n} hashtag, nên tối đa 3")
    return chan, xem


def main(argv: list[str]) -> int:
    for luong in (sys.stdout, sys.stdin):
        luong.reconfigure(encoding="utf-8")
    co = {a for a in argv if a.startswith("--")}
    tep = [a for a in argv if not a.startswith("--")]
    if len(tep) != 1 or co - {"--khong-tuyen", "--luat"}:
        print(__doc__)
        return 2
    t = sys.stdin.read() if tep[0] == "-" else Path(tep[0]).read_text(encoding="utf-8-sig")
    co_tieu_de = re.search(r"^#{1,6} .*(bản đăng facebook|phiếu cho hr)", t, I | re.M)
    bai = tach_ban_dang(t) if co_tieu_de else [("", t.strip())]
    bai = [(ten, vb) for ten, vb in bai if vb]
    if not bai:
        print("Không thấy bản đăng nào để rà (tệp chỉ có phiếu, hoặc trống).")
        return 2
    tong = 0
    for i, (ten, vb) in enumerate(bai, 1):
        chan, xem = ra_mot(vb, "--khong-tuyen" in co, "--luat" in co)
        tong += len(chan)
        print(f"Bài {i}{' | ' + ten if ten else ''}: {len(vb.split())} chữ, {len(chan)} CHẶN, {len(xem)} XEM LẠI")
        for x in chan:
            print("  CHẶN     ", x)
        for x in xem:
            print("  XEM LẠI  ", x)
    return 1 if tong else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
