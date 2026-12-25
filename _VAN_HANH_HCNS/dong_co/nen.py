"""Phần nền: đường dẫn, giờ Việt Nam, mã phiên, đọc ghi tệp an toàn, chặn dữ liệu riêng tư."""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
import unicodedata
import uuid
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
XUONG = GOC.parent
SKILL_SRC = XUONG / "_SKILL_SRC"
GIO_VN = timezone(timedelta(hours=7), "Asia/Ho_Chi_Minh")  # Việt Nam không đổi giờ mùa hè

DON_VI = {
    "BAOBI-HN": "Bao bì Đức Phát – Hà Nội",
    "MAY-HN": "Máy Đức Phát – Hà Nội",
    "MAY-HCM": "Máy Đức Phát – TP.HCM",
}
CONG_TY = {"BAOBI-HN": "BAOBI", "MAY-HN": "MAY", "MAY-HCM": "MAY"}
CXN_DON_VI = "CAN-XAC-NHAN"
CHUNG = "CHUNG"  # việc dùng chung cả ba đơn vị, chỉ với luồng có dung_chung = true


class LoiHCNS(Exception):
    """Lỗi nghiệp vụ: câu báo đọc được ngay, có cách xử lý."""


def ten_don_vi(ma: str) -> str:
    return {CXN_DON_VI: "Cần xác nhận đơn vị", CHUNG: "Chung cả ba đơn vị"}.get(ma) or DON_VI.get(ma, ma)


class Vung:
    """Vùng dữ liệu. Vùng thật nằm ở van_hanh/; vùng thử nằm ở vung_thu/<tên>/ hoặc thư mục chỉ định."""

    def __init__(self, thu: str | None = None, duong: str | None = None):
        self.ten = thu or ""  # tên vùng thử gõ ở tham số --thu, để lệnh gợi ý cho phiên sau ghi đúng vùng
        thu = thu or os.environ.get("HCNS_THU", "")  # phiên thử đặt biến này để nói đúng câu thật mà không ghi vào sổ thật
        if duong:
            self.goc = Path(duong)
            that, day = (GOC / "van_hanh").resolve(), self.goc.resolve()
            self.thu = day != that  # trỏ thẳng vào sổ thật thì vẫn là sổ thật: không nhận mã phiên hay giờ giả
            if self.thu and day.is_relative_to(that):
                raise LoiHCNS("Vùng thử không được nằm trong sổ thật.")
        elif thu:
            if not re.fullmatch(r"[\w-]+", thu):
                raise LoiHCNS("Tên vùng thử chỉ gồm chữ, số, gạch nối.")
            self.goc, self.thu = GOC / "vung_thu" / thu, True
        else:
            self.goc, self.thu = GOC / "van_hanh", False
        self.su_kien = self.goc / "so_viec" / "su_kien.jsonl"
        self.ho_so = self.goc / "ho_so"
        self.bao_cao = self.goc / "bao_cao"
        self.nguon = self.goc / "nguon"
        self.tuyen_dung = self.goc / "tuyen_dung"
        self.han_che = self.goc / "_M3"  # tệp mật: chỉ ở máy này, không đưa vào bảng chung

    def tao(self) -> None:
        for p in (self.su_kien.parent, self.ho_so, self.bao_cao, self.nguon, self.tuyen_dung):
            p.mkdir(parents=True, exist_ok=True)

    def bay_gio(self) -> datetime:
        gia = os.environ.get("HCNS_BAY_GIO")
        dong_ho = self.goc / "dong_ho.txt"
        if self.thu and not gia and dong_ho.exists():
            gia = dong_ho.read_text(encoding="utf-8").strip()
        if gia:
            if not self.thu:
                raise LoiHCNS("Chỉ vùng thử mới được giả lập ngày giờ.")
            d = datetime.fromisoformat(gia)
            return d if d.tzinfo else d.replace(tzinfo=GIO_VN)
        return datetime.now(GIO_VN).replace(microsecond=0)

    def ngay(self) -> date:
        return self.bay_gio().date()

    def phien(self, chi_dinh: str | None = None) -> str:
        that = os.environ.get("CLAUDE_CODE_SESSION_ID", "")
        if chi_dinh and (self.thu or not that):
            return chi_dinh
        return (that[:8] or "TAY-" + self.ngay().strftime("%Y%m%d"))


# ---------- chữ ----------
def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s or "")


def khong_dau(s: str) -> str:
    s = unicodedata.normalize("NFD", (s or "").lower().replace("đ", "d"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def chuan(s: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", khong_dau(s)).split())


THUA = set("cho cua va la o tai ve voi nhung cac mot nay kia chi em nhe a giup can phai viec moi nhan theo trong den tu".split())


def giong(a: str, b: str) -> float:
    ta, tb = set(chuan(a).split()) - THUA, set(chuan(b).split()) - THUA
    return len(ta & tb) / len(ta | tb) if ta and tb else 0.0


def ngay_vn(iso: str | None) -> str:
    if not iso:
        return "Chưa xác định"
    try:
        d = date.fromisoformat(iso[:10])
        return d.strftime("%d/%m/%Y")
    except ValueError:
        return iso


def doc_ngay(s: str | None) -> str | None:
    """Nhận dd/mm/yyyy hoặc yyyy-mm-dd, trả ISO. Rỗng hoặc 'chưa rõ' trả None. Sai thì báo lỗi, không đoán."""
    if not s or chuan(s) in {"", "chua xac dinh", "chua ro", "khong ro", "chua co"}:
        return None
    s = s.strip()
    m = re.fullmatch(r"(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})", s)
    try:
        return (date(int(m[3]), int(m[2]), int(m[1])) if m else date.fromisoformat(s)).isoformat()
    except ValueError:
        raise LoiHCNS(f"Hạn “{s}” chưa đúng dạng ngày/tháng/năm. Chưa biết hạn thì để trống.") from None


# ---------- chặn dữ liệu riêng tư trong sổ chung ----------
_RIENG = [
    (re.compile(r"(?<!\d)(?:\+84|0)(?:[\s.]?\d){9}(?!\d)"), "số điện thoại"),
    (re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), "địa chỉ email"),
    (re.compile(r"(?<![\d-])\d{12}(?![\d-])"), "số định danh cá nhân"),
    (re.compile(r"(?i)(?:stk|số tài khoản|tài khoản ngân hàng)\D{0,12}\d{6,}"), "số tài khoản"),
    (re.compile(r"(?i)(?:mật khẩu|password|mã otp)\s*(?:là|:|=)\s*\S+"), "mật khẩu"),
    (re.compile(r"(?i)(?:lương|thu nhập|thưởng|thực lĩnh|phụ cấp)[^.;\n]{0,40}?\d[\d.,]*\s*(?:đ\b|đồng|triệu|tr\b|nghìn|k\b)"), "tiền lương, thưởng cá nhân"),
    (re.compile(r"(?i)\b(?:mang thai|có thai|HIV|ung thư|trầm cảm|ly hôn)\b"), "thông tin sức khỏe, đời tư"),
]


def tim_rieng(s: str) -> list[str]:
    return [ten for re_, ten in _RIENG if re_.search(s or "")]


def chan_rieng(*chuoi: str) -> None:
    lo = sorted({t for s in chuoi for t in tim_rieng(s)})
    if lo:
        raise LoiHCNS(f"Nội dung có {', '.join(lo)}. Sổ việc chung không lưu loại này: dùng mã hồ sơ hoặc mã nhân sự, để chi tiết trong hồ sơ hạn chế.")


# ---------- tệp ----------
def bam_tep(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for khoi in iter(lambda: f.read(1 << 20), b""):
            h.update(khoi)
    return h.hexdigest()


def bam_chu(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def ghi_nguyen_tu(p: Path, noi_dung: str | bytes) -> None:
    """Ghi ra tệp tạm rồi đổi tên, tránh tệp dở khi mất điện. Trên Windows tệp đang mở bằng Excel thì báo rõ."""
    p.parent.mkdir(parents=True, exist_ok=True)
    tam = p.with_name(p.name + f".{os.getpid()}.tam")
    if isinstance(noi_dung, bytes):
        tam.write_bytes(noi_dung)
    else:
        tam.write_text(noi_dung, encoding="utf-8", newline="\n")
    for lan in range(5):
        try:
            os.replace(tam, p)
            return
        except PermissionError:
            time.sleep(0.15 * (lan + 1))
    tam.unlink(missing_ok=True)
    raise LoiHCNS(f"Không ghi được “{p.name}” vì tệp đang mở ở chương trình khác. Đóng tệp rồi chạy lại.")


class Khoa:
    """Khóa ghi: mỗi lúc chỉ một phiên được ghi sổ."""

    def __init__(self, p: Path, cho: float = 10.0, cu: float = 120.0):
        self.p, self.cho, self.cu = p.with_name(p.name + ".khoa"), cho, cu

    def __enter__(self):
        self.p.parent.mkdir(parents=True, exist_ok=True)
        het = time.time() + self.cho
        while True:
            try:
                fd = os.open(self.p, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                self.dau = f"{os.getpid()}-{uuid.uuid4().hex}"
                os.write(fd, self.dau.encode())
                os.close(fd)
                return self
            except (FileExistsError, PermissionError):
                try:
                    if time.time() - self.p.stat().st_mtime > self.cu and self._don_khoa_cu():
                        continue
                except (FileNotFoundError, PermissionError):
                    pass  # khóa vừa được nhả hoặc đang bị giữ: thử lại, vẫn tính vào thời gian chờ
                if time.time() > het:
                    raise LoiHCNS("Sổ việc đang được phiên khác ghi. Chờ vài giây rồi chạy lại; chưa có gì bị thay đổi.") from None
                time.sleep(0.05)

    def _don_khoa_cu(self) -> bool:
        """Mỗi lúc một phiên được dọn khóa bỏ quên, và phải xem lại tuổi khóa ngay trước khi xóa."""
        don = self.p.with_name(self.p.name + ".don")
        try:
            os.close(os.open(don, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
        except (FileExistsError, PermissionError):
            if time.time() - don.stat().st_mtime > self.cu:
                don.unlink(missing_ok=True)
            return False
        try:
            if time.time() - self.p.stat().st_mtime <= self.cu:
                return False
            self.p.unlink(missing_ok=True)
            return True
        finally:
            don.unlink(missing_ok=True)

    def __exit__(self, *_):
        """Chỉ gỡ khóa của chính mình. Khóa đã bị phiên khác thay thì để nguyên."""
        for _lan in range(20):
            try:
                if self.p.read_text(encoding="utf-8") == self.dau:
                    self.p.unlink(missing_ok=True)
                return
            except FileNotFoundError:
                return
            except PermissionError:
                time.sleep(0.05)


def ghi_chan(v: Vung, hanh: str, ma: str, ma_loi: str, vai: str = "") -> None:
    """Dấu vết tối thiểu của một lần bị chặn: lúc nào, ai, lệnh gì, mã lỗi gì. Không ghi nội dung. Sổ chưa có thì không tạo."""
    if v.su_kien.parent.is_dir():
        d = {"luc": v.bay_gio().isoformat(), "phien": v.phien(), "vai": vai, "hanh": hanh, "ma": ma if re.fullmatch(r"[\w.\-]{0,40}", ma or "") else "", "ma_loi": ma_loi}
        with open(v.su_kien.parent / "bi_chan.jsonl", "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")


def doc_chan(v: Vung) -> list[dict]:
    p = v.su_kien.parent / "bi_chan.jsonl"
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def doc_json(p: Path):
    return json.loads(Path(p).read_text(encoding="utf-8-sig"))


def in_ngang(ws, dong_tieu_de: str = "1:1") -> None:
    """Trang tính in khổ A4 ngang, vừa một trang theo chiều rộng, lặp dòng tiêu đề."""
    from openpyxl.worksheet.properties import PageSetupProperties
    ws.page_setup.paperSize, ws.page_setup.orientation, ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 9, "landscape", 1, 0
    ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
    ws.print_title_rows = dong_tieu_de
    ws.page_margins.left = ws.page_margins.right = 0.4
    ws.page_margins.top = ws.page_margins.bottom = 0.5
