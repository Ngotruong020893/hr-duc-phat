"""Móc kết thúc của mọi Agent làm việc qua gói: kiểm kết quả ngay khi Agent trả lời, sai thì trả lại để Agent tự sửa, tối đa hai lần.

Đạt thì lưu nguyên văn vào ket_qua.json và để lại chung_nhan.json trong gói: dấu cho biết đúng Agent được giao đã tự trả đúng kết quả này.
Cổng soát chỉ được đóng trong cùng phiên khi có dấu đó. Móc không ghi sổ; phiên chính vẫn phải chạy nhan-ket-qua.
"""
import json
import re
import sys
import tempfile
from pathlib import Path

TAM = Path(tempfile.gettempdir()) / "hcns_goi"  # Agent nào đang đọc gói nào; chỉ dùng trong lúc Agent chạy
TOI_DA = 2
DO_HE = {"STALE_RESULT", "REQUEST_CHANGED", "SOURCE_CHANGED", "LATE_RESULT", "UNKNOWN_RUN", "SCHEMA_MISSING"}  # Agent sửa câu trả lời cũng không hết


def _tep(d: dict) -> Path | None:
    k = str(d.get("agent_id") or d.get("session_id") or "")
    return TAM / f"{k}.json" if re.fullmatch(r"[\w-]{4,80}", k) else None


def ghi_doc(d: dict) -> None:
    """Gọi từ móc đọc gói: nhớ Agent này đang làm gói nào."""
    p = _tep(d)
    g = Path((d.get("tool_input") or {}).get("file_path") or "")
    if not p or not g.name:
        return
    g = (g if g.is_absolute() else Path(d.get("cwd") or ".") / g).resolve().parent
    if p.exists() and json.loads(p.read_text(encoding="utf-8")).get("goi") == str(g):
        return
    TAM.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps({"goi": str(g), "lan": 0}, ensure_ascii=False), encoding="utf-8")


def _so(g: Path):
    from nen import GOC, Vung
    from so import So
    v = g.relative_to(GOC).parts
    return So(Vung(v[1]) if v[0] == "vung_thu" else Vung(duong=str(GOC / "van_hanh")), "MOC")


def xet(d: dict, so=None) -> str:
    """Trả lý do để Agent sửa lại; rỗng là cho dừng."""
    p = _tep(d)
    chu = d.get("last_assistant_message") or ""
    if not p or not p.exists() or not chu.strip():
        return ""
    s = json.loads(p.read_text(encoding="utf-8"))
    g = Path(s["goi"])
    if not (g / "GOI.md").is_file():
        return ""
    import dieu_phoi as dp
    from hop_dong import LoiHopDong
    from nen import ghi_nguyen_tu
    so = so or _so(g)
    r = so.chay.get(g.name)
    if not r or r["kieu"] != "AGENT" or r["kq"] != "DANG_CHAY":
        return ""
    try:
        _, goc = dp.kiem_nhan(so, r, chu)
    except LoiHopDong as e:
        ghi_nguyen_tu(g / "ket_qua.json", chu)
        (g / "chung_nhan.json").unlink(missing_ok=True)
        if e.ma in DO_HE or s["lan"] >= TOI_DA:
            return ""
        p.write_text(json.dumps(s | {"lan": s["lan"] + 1}, ensure_ascii=False), encoding="utf-8")
        return f"Máy kiểm chưa nhận kết quả. {e}. Đọc lại đúng chỗ đó trong GOI.md, sửa, rồi trả lại toàn bộ đối tượng JSON, không thêm chữ nào khác. Không xóa phần đúng, không đổi kết luận chỉ để qua bước kiểm"
    ghi_nguyen_tu(g / "ket_qua.json", chu)
    ghi_nguyen_tu(g / "chung_nhan.json", json.dumps({"run_id": r["run_id"], "agent": d.get("agent_type") or "", "agent_id": d.get("agent_id") or d.get("session_id"), "phien": str(d.get("session_id") or "")[:8],
                                                     "bam": goc, "luc": so.v.bay_gio().isoformat()}, ensure_ascii=False))
    p.unlink(missing_ok=True)
    return ""


if __name__ == "__main__":
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        ly_do = xet(json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}"))
    except Exception as e:  # noqa: BLE001 - móc hỏng thì không giữ Agent lại; không có dấu nên cổng vẫn theo quy định phiên khác
        print(f"Móc kiểm kết quả không chạy được ({type(e).__name__}: {e})", file=sys.stderr)
        raise SystemExit(0) from None
    if ly_do:
        print(ly_do, file=sys.stderr)
        raise SystemExit(2)
