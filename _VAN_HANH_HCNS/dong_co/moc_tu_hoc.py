"""Móc tự học của Claude Code, khai báo ở .claude/settings.json. Máy chạy, không phụ thuộc Claude có nhớ hay không.

moc_tu_hoc.py mo-phien    SessionStart      nạp bài học đã có hiệu lực, báo phiên trước còn nợ phiếu
moc_tu_hoc.py nhan-loi    UserPromptSubmit  chị sửa hoặc góp ý thì ghi một tín hiệu (không chép nội dung)
moc_tu_hoc.py skill-vao   PostToolUse Skill đưa bài học của đúng Skill vừa gọi
moc_tu_hoc.py agent-vao   SubagentStart     đưa bài học cho Agent không nhận gói GOI.md
moc_tu_hoc.py dung        Stop              đã tạo kết quả hoặc còn tín hiệu mà chưa có phiếu thì chưa cho dừng
moc_tu_hoc.py het-phien   SessionEnd        phiên đóng khi còn thiếu phiếu thì ghi nợ cho phiên sau

Móc hỏng thì cho qua để không khóa việc của chị, nhưng ghi lại ở tu_hoc/loi_moc.jsonl và báo ra màn hình.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True

LENH = "_CONG_CU/.venv/Scripts/python.exe _VAN_HANH_HCNS/dong_co/hcns.py tu-hoc"
GIOI_HAN = 9000  # Claude Code cắt phần chữ móc đưa vào ở 10.000 ký tự


def _nap(d: dict):
    import tu_hoc as th
    from nen import Vung
    from so import So
    v = Vung()
    phien = (d.get("session_id") or "")[:8] or v.phien()
    return th, v, phien, th.Kho(v, phien), (lambda: So(v, phien))


def _dong(b: dict) -> str:
    return f"- {b['ma']} ({b['trang_thai'].lower()}): khi {b['khi_gap']} → {b['thuc_hien'].rstrip('. ')}. Kiểm bằng: {b['kiem_bang']}"


def _ngu_canh(su_kien: str, chu: str) -> dict:
    return {"hookSpecificOutput": {"hookEventName": su_kien, "additionalContext": chu[:GIOI_HAN]}} if chu else {}


def mo_phien(d: dict) -> dict:
    th, _, phien, k, so = _nap(d)
    ra = []
    if chung := [b for b in k.bai.values() if b["trang_thai"] in th.HIEU_LUC and th.MOI in b["skill"]]:
        ra += ["Bài học đã có hiệu lực cho mọi việc trong phiên này:", *(_dong(b) for b in chung[:12])]
    if cho := [b for b in k.bai.values() if b["trang_thai"] == th.CHO and th.MOI in b["skill"]]:
        ra += ["Lưu ý chưa kiểm chứng, không coi là quy định:", *(f"- {b['ma']}: khi {th.cat(b['khi_gap'], 110)} → {th.cat(b['thuc_hien'], 170)}" for b in sorted(cho, key=lambda b: -b["tai_dien"])[:6])]
    if no := th.quet_no(k, so(), phien):
        ra.append("Phiên trước kết thúc khi chưa có phiếu rút kinh nghiệm. Viết bù trước khi nhận việc mới:")
        for p, x in list(no.items())[:5]:
            ra.append(f"- Phiên {p}: {x['ly_do']}. Việc: {', '.join(x['viec']) or 'không ghi trong sổ'}." + "".join(f"\n  {t['id']}: {t['mo_ta']}" for t in x["tin_hieu"][:8]))
        ra.append(f"Cách viết bù: {LENH} phieu --cho-phien <mã phiên> --viec … --loi hoặc --tot … --bang-chung … --tin-hieu …")
    if sua := [b["ma"] for b in k.bai.values() if th.can_sua_goc(b)]:
        ra.append(f"Bài học đã có hiệu lực mà lỗi vẫn lặp, cần mở luồng 12G để sửa gốc: {', '.join(sua)}.")
    return _ngu_canh("SessionStart", "\n".join(ra))


def nhan_loi(d: dict) -> dict:
    import tu_hoc as th0
    if not (loai := th0.chi_sua(d.get("prompt") or "")):
        return {}
    th, v, phien, k, _ = _nap(d)
    i = "TH-" + th.bam_chu(f"{phien}|{d.get('prompt_id') or v.bay_gio().isoformat()}")[:8]
    if i not in k.tin_hieu:
        k.ghi("TIN_HIEU", {"id": i, "kieu": "CHI_SUA", "mo_ta": f"Chị nhắn lúc {v.bay_gio():%H:%M} có dấu hiệu sửa hoặc góp ý ({', '.join(loai)})", "phien": phien})
    return _ngu_canh("UserPromptSubmit", f"Tin này có dấu hiệu chị sửa hoặc góp ý (mã {i}). Làm theo yêu cầu trước. Trước khi kết thúc phải xác định: lỗi thật thì tìm nguyên nhân và ghi bài học, "
                                         "không phải lỗi thì nêu lý do trong phiếu rút kinh nghiệm. Bài học về cách làm việc HCNS chỉ ghi bằng lệnh tu-hoc hoc, không chép vào bộ nhớ (memory) của Claude: "
                                         "nơi đó không qua kiểm chứng và không ngừng được khi chị bỏ bài.")


def skill_vao(d: dict) -> dict:
    s = str((d.get("tool_input") or {}).get("skill", "")).split(":")[-1]
    return _cho(d, [s], "PostToolUse") if s else {}


def agent_vao(d: dict) -> dict:
    a = d.get("agent_type") or ""
    return _cho(d, [a, "Mọi Agent"], "SubagentStart") if a else {}


def _cho(d: dict, ten: list, su_kien: str) -> dict:
    th, _, _, k, _ = _nap(d)
    phai, y = th.cho_buoc(k, ten)
    ra = [f"Bài học của {ten[0]}, phải kiểm trước khi giao kết quả:", *(_dong(b) for b in phai)] if phai else []
    if y and su_kien != "SubagentStart":  # Agent chỉ nhận bài đã kiểm chứng
        ra += ["Lưu ý chưa kiểm chứng, không coi là quy định:", *(_dong(b) for b in y)]
    return _ngu_canh(su_kien, "\n".join(ra))


def _huong_dan(th, x: dict, lan: int, toi_da: int) -> str:
    ra = [f"CHƯA KẾT THÚC ĐƯỢC (nhắc {lan}/{toi_da}): {'; '.join(x['ly_do'])}. Tự rút kinh nghiệm bây giờ, không hỏi chị, rồi mới trả lời lại."]
    if x["tin_hieu"]:
        ra += ["Tín hiệu phải trả lời từng dòng:", *(f"- {t['id']}: {t['mo_ta']}" for t in x["tin_hieu"][:15])]
        ra.append(f"Lỗi thật thì thêm bài học trước: {LENH} hoc --khi-gap … --thuc-hien … --kiem-bang … --ngoai-le … --skill <Skill hoặc Agent> --nguon CHI|MAY|KIEM_THU|TU_PHAT_HIEN --su-viec …")
    ra.append(f"Rồi ghi phiếu: {LENH} phieu --viec \"đã làm gì\" --tot \"…\" --loi \"…\" --nguyen-nhan \"Đã xác minh: … hoặc Giả thuyết: …\" --bang-chung \"mã việc, tệp, kết quả kiểm\" --dang-do \"…\""
              + (" --tin-hieu \"TH-…=QT-…; TH-…=không phải lỗi: lý do; TH-…=đã sửa: sửa gì, kiểm thế nào\"" if x["tin_hieu"] else ""))
    ra.append("Kiểm lại kết quả thật trước khi viết. Không có lỗi thì ghi điều đã kiểm và điều làm tốt, không bịa lỗi. Không ghi tên người, tiền lương, số điện thoại. Ghi xong thì gửi lại chị câu trả lời đầy đủ, câu đầu là kết luận, vì chị chỉ đọc tin cuối; không kể lại việc ghi phiếu.")
    return "\n".join(ra)


def dung(d: dict) -> dict:
    th, _, phien, k, so = _nap(d)
    c = th.cau_hinh()
    x = th.tinh_hinh(k, so(), phien, d.get("transcript_path") or "")
    if x["dang_doi"]:
        return {}  # đang đợi Agent chạy nền; phiên sẽ tự chạy tiếp, lúc đó mới đủ kết quả để rút kinh nghiệm
    t = th._tinh(k, phien)
    if not x["ly_do"]:
        # phiếu đã đủ thì soát tin cuối; mỗi lượt trả lời chỉ nhắc một lần để không giữ phiên mãi
        if (x["skill"] or x["viec"]) and (loi := th.soat_tin_cuoi(d.get("last_assistant_message") or "")) and not (d.get("stop_hook_active") and t.get("soat_tin")):
            th._luu_tinh(k, phien, t | {"soat_tin": True})
            return {"decision": "block", "reason": f"{loi}. Gửi lại nguyên câu trả lời đầy đủ, câu đầu tiên là kết luận, không nhắc tới lời nhắc này."}
        if t.get("soat_tin") and not d.get("stop_hook_active"):
            th._luu_tinh(k, phien, t | {"soat_tin": False})
        return {}
    if t["nhac_o"] != x["moc_lam"] and not d.get("stop_hook_active"):
        t["nhac"] = 0  # có việc mới sau lần nhắc trước thì nhắc lại từ đầu
    if t["nhac"] >= c["so_lan_nhac"]:
        th.ghi_no(k, x)
        return {"systemMessage": f"Phiên này chưa có phiếu rút kinh nghiệm ({'; '.join(x['ly_do'])}). Đã ghi nợ, phiên sau phải viết bù."}
    t |= {"nhac": t["nhac"] + 1, "nhac_o": x["moc_lam"]}
    th._luu_tinh(k, phien, t)
    return {"decision": "block", "reason": _huong_dan(th, x, t["nhac"], c["so_lan_nhac"])}


def het_phien(d: dict) -> dict:
    th, _, phien, k, so = _nap(d)
    x = th.tinh_hinh(k, so(), phien, d.get("transcript_path") or "")
    if x["ly_do"]:
        th.ghi_no(k, x)
    elif x["co_lam"] and not x["co_phieu"]:
        th.phieu_may(k, x)
    return {}


VIEC = {"mo-phien": mo_phien, "nhan-loi": nhan_loi, "skill-vao": skill_vao, "agent-vao": agent_vao, "dung": dung, "het-phien": het_phien}


def chay(viec: str, tho: bytes) -> dict:
    """Chạy một móc. Lỗi của móc không được khóa phiên, nhưng phải để lại dấu."""
    try:
        import tu_hoc as th
        return VIEC[viec](json.loads(tho.decode("utf-8") or "{}")) if th.cau_hinh()["bat"] else {}
    except Exception as e:  # noqa: BLE001
        cau = f"{type(e).__name__}: {e}"[:300]
        try:
            from nen import Vung
            v = Vung()
            p = v.goc / "tu_hoc" / "loi_moc.jsonl"
            p.parent.mkdir(parents=True, exist_ok=True)
            with open(p, "a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps({"luc": v.bay_gio().isoformat(), "moc": viec, "loi": cau}, ensure_ascii=False) + "\n")
        except Exception:  # noqa: BLE001
            pass
        return {"systemMessage": f"Cơ chế tự học gặp lỗi ở bước {viec}, phiên vẫn chạy bình thường nhưng chưa ghi được kinh nghiệm. {cau}"}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if ra := chay(sys.argv[1] if len(sys.argv) > 1 else "", sys.stdin.buffer.read()):
        print(json.dumps(ra, ensure_ascii=False))
