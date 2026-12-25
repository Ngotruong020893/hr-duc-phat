import sys
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC / "dong_co"))
sys.dont_write_bytecode = True
from nen import Vung, bam_tep  # noqa: E402
from so import So  # noqa: E402
import quy_trinh as qt  # noqa: E402


class BanThu:
    """Bàn thử: vùng dữ liệu giả riêng cho từng ca, tự chỉnh ngày giờ, đổi phiên."""

    def __init__(self, goc: Path):
        self.v = Vung(duong=str(goc))
        self.v.tao()
        self.gio("2027-01-04T08:00")

    def gio(self, s: str):
        (self.v.goc / "dong_ho.txt").write_text(s, encoding="utf-8")

    def so(self, phien: str = "P1") -> So:
        return So(self.v, phien)

    def tep(self, ten: str, chu: str, so: So | None = None) -> str:
        p = self.v.goc / ten
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(chu, encoding="utf-8")
        if so:
            so.ghi("BIEN_TAP", "TEP", {"bam": bam_tep(p), "tep": p.name, "loai": "thử", "da_ra": "ca thử", "canh_bao": 0})
        return str(p)

    def di(self, ma: str, dung_o: str = "", phien: str = "P1") -> So:
        """Đi các bước còn lại đúng quy trình; dừng trước bước `dung_o`. Cổng soát chạy ở phiên khác."""
        so = self.so(phien)
        w = so.lay(ma)
        for _ in range(60):
            san = [b for b in so.buoc_san_sang(w) if b["ma"] != dung_o]
            if not san:
                return so
            b = san[0]
            if b["loai"] == "CONG":
                so = self.so("CONG-" + b["ma"])
                w = so.lay(ma)
                so.xong_buoc(ma, b["ma"], "Kết luận đạt")
                so = self.so(phien)
                w = so.lay(ma)
            elif b["loai"] == "DUYET":
                so.trinh(ma, b["ma"], f"Duyệt {b['ten'].lower()}")
                so.duyet(ma, qt.nguoi_duyet(b["quyen"], w["don_vi"])[0], "Tin nhắn thử lúc 09:00")
            else:
                t = self.tep(f"{'_M3/' + ma if w.get('mat') == 'M3' else 'nhap'}/{ma}_{b['ma']}_{w['lan']}.md", f"Kết quả thử {ma} {b['ma']} lần {w['lan']}", so) if b["tep"] else ""
                so.xong_buoc(ma, b["ma"], "Đã làm xong", tep=t, bang_chung="Phiếu thử" if b["loai"] == "NGUOI" else "")
        raise AssertionError("Luồng không kết thúc")


@pytest.fixture
def ban(tmp_path, monkeypatch):
    monkeypatch.delenv("HCNS_BAY_GIO", raising=False)
    monkeypatch.delenv("CLAUDE_CODE_SESSION_ID", raising=False)
    return BanThu(tmp_path)
