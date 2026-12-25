"""Kiểm trích dẫn CV: câu trích có thật trong ĐÚNG tệp và ĐÚNG trang/mục không, có bị cắt mất từ phủ định không.

Ý tưởng chuẩn hoá và dò trang lấy từ OpenRecruit (evidence.ts, MIT; xem references/sources.md của Skill 15),
bổ sung cho tiếng Việt: giữ dấu (nghĩa tiếng Việt nằm ở dấu), dò chữ phủ định đứng ngay trước câu trích
("chưa", "không", "chưa từng"...), dò trích dẫn nằm ở tệp của ứng viên khác (nhầm người), báo riêng khi chỉ
khớp sau khi bỏ dấu (lỗi nhận dạng chữ làm mất dấu).

Kết quả kiểm một câu trích (KQ):
  DUNG            có nguyên văn ở đúng tệp, đúng trang (hoặc trang kề, khi câu vắt qua hai trang)
  SAI_TRANG       đúng tệp nhưng ở trang khác (báo trang thật)
  SAI_TEP         ở tệp khác của cùng đơn
  NHAM_NGUOI      ở tệp của đơn khác: trích nhầm người
  THIEU_PHU_DINH  có trong tệp nhưng ngay trước đó có chữ phủ định bị cắt bỏ ("chưa từng" + câu trích)
  MAT_DAU         chỉ khớp khi bỏ dấu: nghi lỗi nhận dạng chữ, cần xem bản gốc
  QUA_NGAN        câu trích ngắn hơn TOI_THIEU ký tự: không đủ làm bằng chứng
  KHONG_THAY      không có trong bất kỳ tệp nào đã nhận

Dùng như thư viện: kiem(trich, tep, trang, kho) với kho = {ma_tep: {"ma_don": ..., "trang": [chữ trang 1, ...]}}.
"""
from __future__ import annotations

import re
import unicodedata

TOI_THIEU = 12
PHU_DINH = ["chưa từng", "chưa bao giờ", "chưa hề", "không hề", "không từng", "không bao giờ", "chưa", "không",
            "chẳng", "chả", "never", "not", "no", "without"]
_NEG = "|".join(re.escape(x) for x in PHU_DINH)


def chuan(s: str) -> str:
    """NFC, chữ thường, nối từ bị ngắt dòng bằng gạch nối, gộp ngoặc kép, gạch, dấu đầu dòng, khoảng trắng."""
    s = unicodedata.normalize("NFC", s or "")
    s = s.replace("­", "")  # gạch nối mềm
    s = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", s)
    s = re.sub(r"[“”„‟\"'‘’`´]", "", s)
    s = re.sub(r"[‐‑‒–—―−]", "-", s)
    s = re.sub(r"[•●▪◦‣∙·]", " ", s)
    s = s.lower()
    return re.sub(r"\s+", " ", s).strip()


def bo_dau(s: str) -> str:
    s = unicodedata.normalize("NFD", s).replace("đ", "d").replace("Đ", "D")
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def _vi_tri(trich: str, van_ban: str) -> int:
    """Vị trí khớp trong văn bản đã chuẩn hoá; -1 nếu không có. Thử thêm bản bỏ khoảng trắng (chữ PDF bị giãn)."""
    i = van_ban.find(trich)
    if i >= 0:
        return i
    a, b = trich.replace(" ", ""), van_ban.replace(" ", "")
    j = b.find(a)
    if j < 0:
        return -1
    # đổi vị trí trong chuỗi bỏ khoảng trắng về vị trí trong chuỗi gốc
    dem = 0
    for k, c in enumerate(van_ban):
        if c != " ":
            if dem == j:
                return k
            dem += 1
    return -1


def phu_dinh_truoc(trich_c: str, van_ban_c: str, vi_tri: int) -> str:
    """Chữ phủ định đứng ngay trước câu trích (cùng mệnh đề), khi câu trích không tự mở đầu bằng phủ định."""
    if re.match(r"^(" + _NEG + r")(\s|$)", trich_c):
        return ""
    truoc = van_ban_c[max(0, vi_tri - 40):vi_tri]
    truoc = re.split(r"[.;:!?\n,(]", truoc)[-1]
    m = re.search(r"(?:^|\s)(" + _NEG + r")\s*$", truoc)
    return m.group(1) if m else ""


def _tim_trong_tep(t: str, trang: list[str]) -> tuple[int, int, str]:
    """(số trang 1-based, vị trí, văn bản đã dò) nơi câu trích xuất hiện; thử ghép hai trang liền nhau."""
    ds = [chuan(x) for x in trang]
    for i, x in enumerate(ds):
        p = _vi_tri(t, x)
        if p >= 0:
            return i + 1, p, x
    for i in range(len(ds) - 1):
        ghep = ds[i] + " " + ds[i + 1]
        p = _vi_tri(t, ghep)
        if p >= 0:
            return i + 1, p, ghep
    return 0, -1, ""


def kiem(trich: str, tep: str, trang: int | None, kho: dict) -> dict:
    """Kiểm một câu trích. tep: mã tệp được ghi; trang: số trang được ghi (None với DOCX, bản chép: tìm cả tệp)."""
    t = chuan(trich)
    if len(t) < TOI_THIEU:
        return {"kq": "QUA_NGAN", "ghi_chu": f"câu trích {len(t)} ký tự, cần ít nhất {TOI_THIEU}"}
    if tep not in kho:
        return {"kq": "KHONG_THAY", "ghi_chu": f"không có tệp {tep} trong danh mục"}
    ma_don = kho[tep].get("ma_don")
    so_trang, p, van = _tim_trong_tep(t, kho[tep]["trang"])
    if so_trang:
        pd = phu_dinh_truoc(t, van, p)
        if pd:
            return {"kq": "THIEU_PHU_DINH", "trang_that": so_trang,
                    "ghi_chu": f"trong CV, ngay trước câu trích có chữ '{pd}'; câu trích làm đổi nghĩa"}
        if trang and so_trang not in (trang, trang - 1):
            return {"kq": "SAI_TRANG", "trang_that": so_trang, "ghi_chu": f"có ở trang {so_trang}, không phải trang {trang}"}
        return {"kq": "DUNG", "trang_that": so_trang, "ghi_chu": ""}
    # không có trong tệp được ghi: tìm ở tệp khác
    for ma, x in kho.items():
        if ma == tep:
            continue
        st, _, _ = _tim_trong_tep(t, x["trang"])
        if st:
            if x.get("ma_don") == ma_don:
                return {"kq": "SAI_TEP", "tep_that": ma, "trang_that": st, "ghi_chu": f"có ở tệp {ma} trang {st} (cùng đơn)"}
            return {"kq": "NHAM_NGUOI", "tep_that": ma, "ghi_chu": f"câu này nằm ở tệp {ma} của đơn {x.get('ma_don')}"}
    # chỉ khớp khi bỏ dấu
    tb = bo_dau(t)
    for i, x in enumerate(kho[tep]["trang"]):
        if tb and tb in bo_dau(chuan(x)):
            return {"kq": "MAT_DAU", "trang_that": i + 1, "ghi_chu": "chỉ khớp khi bỏ dấu: nghi lỗi nhận dạng chữ, xem bản gốc"}
    return {"kq": "KHONG_THAY", "ghi_chu": "không có trong tệp nào đã nhận"}


def co_phu_dinh(s: str) -> bool:
    return bool(re.search(r"(?:^|\s)(" + _NEG + r")(?:\s|$)", chuan(s)))
