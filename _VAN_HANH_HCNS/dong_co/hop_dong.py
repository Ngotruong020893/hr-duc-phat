"""Kiểm hợp đồng giao việc và trả kết quả theo JSON Schema (phần dùng tới). Gặp từ khóa lạ thì báo lỗi, không bỏ qua."""
from __future__ import annotations

import json
import re
from datetime import date
from functools import lru_cache

from nen import GOC, LoiHCNS

THU_MUC = GOC / "hop_dong"
_KIEU = {"object": dict, "array": list, "string": str, "null": type(None)}
_BIET = {"title", "type", "properties", "required", "additionalProperties", "items", "minItems", "maxItems", "uniqueItems", "enum", "const", "pattern", "format",
         "minimum", "maximum", "minLength", "maxLength"}


class LoiHopDong(LoiHCNS):
    """Vi phạm hợp đồng, có mã để máy phân loại."""

    def __init__(self, ma: str, cau: str):
        super().__init__(f"[{ma}] {cau}")
        self.ma, self.cau = ma, cau


def _dung_kieu(x, k: str) -> bool:
    if k in _KIEU:
        return isinstance(x, _KIEU[k])
    if k == "boolean":
        return isinstance(x, bool)
    if k == "integer":
        return isinstance(x, int) and not isinstance(x, bool)
    if k == "number":
        return isinstance(x, (int, float)) and not isinstance(x, bool) and x == x and abs(x) != float("inf")
    raise ValueError(f"Schema có kiểu lạ: {k}")


def kiem(x, s: dict, o: str = "") -> list[str]:
    """Trả danh sách lỗi; rỗng là đạt."""
    if la := set(s) - _BIET:
        raise ValueError(f"Schema dùng từ khóa chưa hỗ trợ: {', '.join(sorted(la))}")
    o = o or "gốc"
    ks = s.get("type")
    if ks:
        ks = ks if isinstance(ks, list) else [ks]
        if not any(_dung_kieu(x, k) for k in ks):
            return [f"{o}: cần kiểu {' hoặc '.join(ks)}, nhận {'null' if x is None else type(x).__name__}"]
    if x is None:
        return []
    loi = []
    if "enum" in s and x not in s["enum"]:
        loi.append(f"{o}: “{str(x)[:40]}” không thuộc {', '.join(s['enum'])}")
    if "const" in s and x != s["const"]:
        loi.append(f"{o}: phải là {s['const']}")
    if isinstance(x, str):
        if len(x) < s.get("minLength", 0):
            loi.append(f"{o}: để trống")
        if len(x) > s.get("maxLength", 1 << 30):
            loi.append(f"{o}: dài quá {s['maxLength']} ký tự")
        if "pattern" in s and not re.search(s["pattern"], x):
            loi.append(f"{o}: “{x[:40]}” sai định dạng")
        if s.get("format") == "date":
            try:
                if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", x):
                    raise ValueError
                date.fromisoformat(x)
            except ValueError:
                loi.append(f"{o}: “{x[:20]}” không phải ngày dạng năm-tháng-ngày")
    elif isinstance(x, (int, float)) and not isinstance(x, bool):
        if x < s.get("minimum", x) or x > s.get("maximum", x):
            loi.append(f"{o}: {x} ngoài khoảng cho phép")
    elif isinstance(x, list):
        if len(x) < s.get("minItems", 0):
            loi.append(f"{o}: cần ít nhất {s['minItems']} mục")
        if len(x) > s.get("maxItems", 1 << 30):
            loi.append(f"{o}: quá {s['maxItems']} mục")
        if s.get("uniqueItems") and len({json.dumps(i, sort_keys=True) for i in x}) != len(x):
            loi.append(f"{o}: có mục lặp")
        for i, v in enumerate(x):
            loi += kiem(v, s.get("items", {}), f"{o}[{i}]")
    elif isinstance(x, dict):
        p = s.get("properties", {})
        loi += [f"{o}: thiếu trường {k}" for k in s.get("required", []) if k not in x]
        them = s.get("additionalProperties", True)
        for k, v in x.items():
            if k in p:
                loi += kiem(v, p[k], f"{o}.{k}")
            elif them is False:
                loi.append(f"{o}: trường “{k}” không được phép")
            elif isinstance(them, dict):
                loi += kiem(v, them, f"{o}.{k}")
    return loi


@lru_cache(maxsize=None)
def _doc(ten: str) -> dict:
    p = THU_MUC / ten
    if not p.exists():
        raise LoiHopDong("SCHEMA_MISSING", f"Không có hợp đồng {ten}")
    return json.loads(p.read_text(encoding="utf-8"))


def cua(ma_tn: str) -> dict:
    """Hợp đồng của tác nhân. Agent theo bước dùng chung hợp đồng: soan-viec hoặc soat-van-ban."""
    import danh_muc as dm
    return _doc(f"tac_nhan/{dm.tac_nhan().get(ma_tn, {}).get('hop_dong') or ma_tn}.v1.json")


def bat_buoc(x, s: dict, ma: str, o: str) -> None:
    if loi := kiem(x, s, o):
        raise LoiHopDong(ma, "; ".join(loi[:6]) + (f"; và {len(loi) - 6} lỗi nữa" if len(loi) > 6 else ""))


def kiem_yeu_cau(yc: dict) -> None:
    bat_buoc(yc, _doc("yeu_cau.v1.json"), "BAD_REQUEST", "yêu cầu")
    bat_buoc(yc["payload"], cua(yc["agent"])["payload"], "BAD_PAYLOAD", "payload")


def kiem_ket_qua(kq: dict, yc: dict) -> None:
    """Đúng cấu trúc, đúng yêu cầu đã phát, căn cứ nằm trong nguồn đã giao."""
    bat_buoc(kq, _doc("ket_qua.v1.json"), "BAD_RESULT", "kết quả")
    lech = [k for k in ("schema_version", "task_id", "run_id", "step_id", "agent", "scope") if kq[k] != yc[k]]
    if lech:
        raise LoiHopDong("REQUEST_MISMATCH", f"Kết quả không khớp yêu cầu đã phát ở: {', '.join(lech)}")
    if kq["expected_revision"] != yc["expected_revision"]:
        raise LoiHopDong("STALE_RESULT", f"Kết quả thuộc phiên bản {kq['expected_revision']}, yêu cầu ở phiên bản {yc['expected_revision']}")
    if kq["status"] == "ok":
        if kq["result"] is None or kq["issue"] is not None:
            raise LoiHopDong("BAD_RESULT", "Báo đạt thì phải có kết quả và không có vướng mắc")
        if not kq["evidence_refs"]:
            raise LoiHopDong("NO_EVIDENCE", "Báo đạt nhưng không nêu căn cứ")
    elif kq["issue"] is None:
        raise LoiHopDong("BAD_RESULT", "Chưa đạt thì phải nêu mã nguyên nhân và điều cần làm tiếp")
    if kq["result"] is not None:
        bat_buoc(kq["result"], cua(yc["agent"])["result"], "BAD_RESULT", "result")
    if la := [r for r in kq["evidence_refs"] if r.split("#")[0] not in yc["source_refs"]]:
        raise LoiHopDong("UNKNOWN_EVIDENCE", f"Căn cứ ngoài gói đã giao: {', '.join(la[:3])}")
    if set(kq["rule_refs"]) != set(yc["rule_refs"]):
        raise LoiHopDong("RULE_MISMATCH", "Quy tắc áp dụng khác với yêu cầu")
