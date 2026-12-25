"""Kiểm nghiệp vụ sau khi kết quả đã đúng Schema: câu trích có thật, đủ tiêu chí, không vượt vai. Không tin lời tác nhân tự khai."""
from __future__ import annotations

import csv
import importlib.util
import io
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

from hop_dong import LoiHopDong
from nen import SKILL_SRC, chuan

CAM_KET_LUAN = ("vi phạm", "kỷ luật", "sa thải", "có lỗi", "lỗi của", "lỗi thuộc về", "đổ lỗi", "cố tình")


@lru_cache(maxsize=None)
def ma_skill(skill: str, ten: str):
    """Nạp mã của Skill dưới tên riêng, tránh trùng tên mô-đun giữa các Skill."""
    p = SKILL_SRC / skill / "scripts" / f"{ten}.py"
    s = importlib.util.spec_from_file_location(f"_{skill.replace('-', '_')}_{ten}", p)
    m = importlib.util.module_from_spec(s)
    sys.modules[s.name] = m
    s.loader.exec_module(m)
    return m


def _loi(ma: str, cau: str):
    raise LoiHopDong(ma, cau)


def doc_nguon(p: Path) -> dict:
    """Trả {'trang': [...]} với văn bản, thêm 'dl' với JSON hoặc CSV."""
    if p.suffix.lower() == ".json":
        d = json.loads(p.read_text(encoding="utf-8-sig"))
        if isinstance(d, dict) and set(d) <= {"trang", "ma_don"} and "trang" in d:
            return {"trang": d["trang"]}
        return {"trang": [json.dumps(d, ensure_ascii=False, indent=1)], "dl": d}
    if p.suffix.lower() == ".csv":
        t = p.read_text(encoding="utf-8-sig")
        return {"trang": [t], "dl": list(csv.DictReader(io.StringIO(t)))}
    trang, _ = ma_skill("hr-sang-loc-ung-vien", "tiep_nhan").doc_trang(p)
    if len("".join(trang).strip()) < 20:
        _loi("UNREADABLE_SOURCE", f"Không đọc được chữ trong {p.name}. Cần bản rõ hơn hoặc đọc tay.")
    return {"trang": trang}


def che(trang: list[str], ho_ten: str = "") -> list[str]:
    return [ma_skill("hr-sang-loc-ung-vien", "tiep_nhan").che(x, ho_ten) for x in trang]


def _trich(trich: str, trang: list[str], so: int | None, ref: str) -> None:
    k = ma_skill("hr-sang-loc-ung-vien", "trich_dan").kiem(trich, ref, so, {ref: {"ma_don": ref, "trang": trang}})
    if k["kq"] != "DUNG":
        _loi("QUOTE_NOT_FOUND", f"Câu trích “{trich[:60]}” không kiểm được trong {ref}: {k['ghi_chu'] or k['kq']}")


def _vi_tri_mo(dl) -> dict[str, dict]:
    ds = dl["vi_tri"] if isinstance(dl, dict) else dl
    return {x.get("ma_vt") or x.get("MA_VT"): x for x in ds if (x.get("trang_thai") or x.get("TRANG_THAI") or "MO").upper() in ("MO", "MỞ", "ĐÃ DUYỆT")}


def tieu_chi(dl) -> list[dict]:
    return dl["danh_sach"] if isinstance(dl, dict) else dl


def nhan_dien_vi_tri(yc, kq, ng):
    p, r = yc["payload"], kq["result"] or {}
    mo, v, ds = _vi_tri_mo(ng[p["open_roles_ref"]]["dl"]), r.get("position_id"), r.get("candidate_position_ids", [])
    if la := [x for x in [v, *ds] if x and x not in mo]:
        _loi("UNKNOWN_POSITION", f"Vị trí {', '.join(la)} không có trong danh sách đang mở")
    if (tm := set(p.get("vi_tri_theo_thu_muc", []))) and (la := [x for x in [v, *ds] if x and x not in tm]):
        _loi("OUTSIDE_FOLDER", f"Vị trí {', '.join(la)} không thuộc nhóm vị trí của thư mục CV")
    if kq["status"] == "ok" and (not v or set(ds) - {v}):
        _loi("AMBIGUOUS_AS_OK", "Báo đạt khi chưa có đúng một vị trí. Phải trả needs_input")
    if kq["status"] != "ok" and v:
        _loi("BAD_RESULT", "Chưa đạt thì không được gán vị trí")


def du_ten_truong(kq: dict, yc: dict) -> dict:
    """Agent trích CV ghi mã trần (TC1) thay cho tên đầy đủ (TC1: …) thì đổi về đúng tên đã giao. Chỉ đổi khi mã khớp đúng một trường; không đụng nội dung trích."""
    r = kq.get("result")
    if yc["agent"] != "trich-xuat-cv" or not isinstance(r, dict):
        return kq
    ma = {}
    for t in yc["payload"]["truong_can"]:
        ma.setdefault(t.split(":")[0].strip(), []).append(t)

    def doi(x):
        return ma[x.strip()][0] if isinstance(x, str) and len(ma.get(x.strip(), [])) == 1 else x
    r = dict(r)
    if isinstance(r.get("bang_chung"), list):
        r["bang_chung"] = [x | {"truong": doi(x.get("truong"))} if isinstance(x, dict) else x for x in r["bang_chung"]]
    if isinstance(r.get("khong_doc_duoc"), list):
        r["khong_doc_duoc"] = [doi(x) for x in r["khong_doc_duoc"]]
    return kq | {"result": r}


def trich_xuat_cv(yc, kq, ng):
    if not (r := kq["result"]):
        return
    p = yc["payload"]
    _dung_ma(r, p)
    can, co = set(p["truong_can"]), [x["truong"] for x in r["bang_chung"]]
    if la := (set(co) | set(r["khong_doc_duoc"])) - can:
        _loi("FIELD_NOT_REQUESTED", f"Trả trường không được giao: {', '.join(sorted(la))}")
    cap = [(x["truong"], chuan(x["trich"] or "")) for x in r["bang_chung"]]
    if len(cap) != len(set(cap)) or any(not c and co.count(t) > 1 for t, c in cap):
        _loi("DUPLICATE_FIELD", "Một trường có thể có nhiều câu trích, nhưng không lặp câu và không kèm mục để trống")
    if any(co.count(t) > 4 for t in co):
        _loi("TOO_MANY_QUOTES", "Mỗi trường tối đa bốn câu trích")
    if len(r.get("ghi_chu", [])) > 5:
        _loi("TOO_MANY_NOTES", "Mục ghi chú tối đa năm câu")
    for x in r.get("ghi_chu", []):
        if c := ma_skill("hr-sang-loc-ung-vien", "tu_cam").quet(x):
            _loi("PROTECTED_ATTRIBUTE", f"Ghi chú chứa thông tin không dùng để đánh giá: {c[0]['nhom']}")
    if kq["status"] == "ok" and (thieu := can - set(co) - set(r["khong_doc_duoc"])):
        _loi("INCOMPLETE_RESULT", f"Chưa trả lời các trường: {', '.join(sorted(thieu))}")
    for x in r["bang_chung"]:
        if x["trich"] is None:
            if x["gia_tri"] is not None:
                _loi("VALUE_WITHOUT_QUOTE", f"Trường {x['truong']} có giá trị nhưng không có câu trích")
        elif not x["vi_tri"]:
            _loi("QUOTE_WITHOUT_PLACE", f"Câu trích của trường {x['truong']} không ghi trang")
        else:
            _trich(x["trich"], ng[p["cv_ref"]]["trang"], int(x["vi_tri"][1:]), p["cv_ref"])
            if c := ma_skill("hr-sang-loc-ung-vien", "tu_cam").quet(x["trich"]):
                _loi("PROTECTED_ATTRIBUTE", f"Câu trích chứa thông tin không dùng để đánh giá: {c[0]['nhom']}")


def _dung_ma(r, p):
    if r["application_id"] != p["application_id"]:
        _loi("REQUEST_MISMATCH", f"Kết quả của hồ sơ {r['application_id']}, yêu cầu là {p['application_id']}")


def doi_chieu_tieu_chi(yc, kq, ng):
    if not (r := kq["result"]):
        return
    p = yc["payload"]
    _dung_ma(r, p)
    can = [x["ma"] for x in tieu_chi(ng[p["tieu_chi_ref"]]["dl"]) if x.get("vong", "CV") == "CV"]
    co = [x["tieu_chi"] for x in r["doi_chieu"]]
    if sorted(co) != sorted(can):
        _loi("INCOMPLETE_RESULT", f"Phải xét đúng các tiêu chí vòng CV, mỗi tiêu chí một lần: {', '.join(can)}. Kết quả có: {', '.join(co)}")
    cau = [chuan(b["trich"]) for b in ng[p["ho_so_ref"]]["dl"]["bang_chung"] if b["trich"]]
    for x in r["doi_chieu"]:
        if x["muc_khop"] in ("DAT", "TRAI") and not x["can_cu"]:
            _loi("NO_EVIDENCE", f"Tiêu chí {x['tieu_chi']} ghi {x['muc_khop']} nhưng không có câu trích")
        for c in x["can_cu"]:
            if not any(chuan(c) and chuan(c) in k for k in cau):
                _loi("QUOTE_NOT_FOUND", f"Căn cứ “{c[:60]}” không có trong hồ sơ bằng chứng")


def soan_phieu_so_van(yc, kq, ng):
    if not (r := kq["result"]):
        return
    p = yc["payload"]
    _dung_ma(r, p)
    muc = {x["tieu_chi"]: x["muc_khop"] for x in ng[p["doi_chieu_ref"]]["dl"]["doi_chieu"]}
    hoi = {x["ma"] for x in tieu_chi(ng[p["tieu_chi_ref"]]["dl"]) if x.get("vong") == "SO_VAN"} | {m for m, k in muc.items() if k != "DAT"}
    if len(r["cau_hoi"]) > 3:
        _loi("TOO_MANY_QUESTIONS", "Phiếu sơ vấn tối đa ba câu hỏi riêng")
    for x in r["cau_hoi"]:
        if x["tieu_chi"] not in hoi:
            _loi("QUESTION_NOT_NEEDED", f"Tiêu chí {x['tieu_chi']} đã rõ hoặc không có trong bộ tiêu chí, không cần hỏi")
        if c := ma_skill("hr-sang-loc-ung-vien", "tu_cam").quet(x["cau_hoi"]):
            _loi("PROTECTED_ATTRIBUTE", f"Câu hỏi chạm thông tin không được hỏi: {c[0]['nhom']}")


def kiem_minh_chung_kpi(yc, kq, ng):
    if not (r := kq["result"]):
        return
    p = yc["payload"]
    can = sorted((x["ma_ns"], x["ma_kpi"]) for x in ng[p["bang_kpi_ref"]]["dl"])
    co = sorted((x["ma_ns"], x["ma_kpi"]) for x in r["du"] + r["thieu"])
    if can != co:
        _loi("INCOMPLETE_RESULT", "Mỗi người, mỗi chỉ tiêu phải có đúng một kết luận: " + "; ".join(f"{a} {b}" for a, b in sorted(set(can) ^ set(co)) or co)[:200])
    mc = {x["ma_mc"]: x for x in ng[p["minh_chung_ref"]]["dl"]}
    for x in r["du"]:
        m = mc.get(x["nguon"].split("#")[-1])
        if not m or (m["ma_ns"], m["ma_kpi"]) != (x["ma_ns"], x["ma_kpi"]):
            _loi("UNKNOWN_EVIDENCE", f"Minh chứng {x['nguon']} không thuộc {x['ma_ns']} {x['ma_kpi']}")
        if m["ky"] != p["ky"]:
            _loi("PERIOD_MISMATCH", f"Minh chứng {x['nguon']} thuộc kỳ {m['ky']}, đang xét kỳ {p['ky']}")


def lap_dong_thoi_gian(yc, kq, ng):
    if not (r := kq["result"]):
        return
    p = yc["payload"]
    if r["ma_vu"] != p["ma_vu"]:
        _loi("REQUEST_MISMATCH", "Kết quả của vụ khác")
    ngay = [x["ngay"] or "9999" for x in r["su_kien"]]
    if ngay != sorted(ngay):
        _loi("WRONG_ORDER", "Sự kiện chưa xếp theo ngày")
    for x in r["su_kien"]:
        if (ref := x["nguon"].split("#")[0]) not in p["tai_lieu_refs"]:
            _loi("UNKNOWN_EVIDENCE", f"Nguồn {x['nguon']} không có trong hồ sơ vụ")
        chu = "\n".join(ng[ref]["trang"])
        if x["ngay"]:
            y, m, d = (int(t) for t in x["ngay"].split("-"))
            if not re.search(rf"(?<!\d)0?{d}[/.-]0?{m}(?:[/.-]{y})?(?!\d)|{x['ngay']}", chu):
                _loi("DATE_NOT_FOUND", f"Ngày {d:02d}/{m:02d}/{y} không có trong {ref}")
    for x in [y["mo_ta"] for y in r["su_kien"]] + r["diem_chua_ro"]:
        nguon = chuan(" ".join(t for n in ng.values() for t in n["trang"]))
        if k := [c for c in CAM_KET_LUAN if c in x.lower() and chuan(c) not in nguon]:
            _loi("OUT_OF_ROLE", f"Có lời kết luận ngoài vai: “{k[0]}”")


_NGAY_CHU = r"(?<!\d)0?{d}\s*(?:[/.-]|tháng)\s*0?{m}(?:\s*(?:[/.-]|năm)\s*{y})?(?!\d)|{iso}"
_CAU_HAN = re.compile(r"(?i)(?:trước|chậm nhất|muộn nhất|hạn cuối|thời hạn|trong vòng|trong thời gian|không quá)[^.;\n]{0,40}?\d")


def _co_ngay(ngay: str, chu: str) -> bool:
    y, m, d = (int(t) for t in ngay.split("-"))
    return bool(re.search(_NGAY_CHU.format(d=d, m=m, y=y, iso=ngay), chu))


def _cac_cau(ds: list[dict], ref: str, ng: dict) -> None:
    for x in ds:
        if not re.fullmatch(r"p\d+", x["vi_tri"]):
            _loi("QUOTE_WITHOUT_PLACE", f"Vị trí {x['vi_tri']} phải ghi dạng p1, p2")
        _trich(x["trich"], ng[ref]["trang"], int(x["vi_tri"][1:]), ref)


def doc_cong_van(yc, kq, ng):
    if not (r := kq["result"]):
        return
    p = yc["payload"]
    if r["ma_vb"] != p["ma_vb"]:
        _loi("REQUEST_MISMATCH", "Kết quả của công văn khác")
    chu = "\n".join(ng[p["cong_van_ref"]]["trang"])
    _cac_cau(r["yeu_cau"] + r["han"], p["cong_van_ref"], ng)
    for k, ten in (("so_ky_hieu", "Số ký hiệu"), ("co_quan", "Tên cơ quan")):
        if r[k] and chuan(r[k]) not in chuan(chu):
            _loi("QUOTE_NOT_FOUND", f"{ten} “{r[k][:60]}” không có trong công văn")
    if r["ngay_van_ban"] and not _co_ngay(r["ngay_van_ban"], chu):
        _loi("DATE_NOT_FOUND", f"Ngày văn bản {r['ngay_van_ban']} không có trong công văn")
    for x in r["han"]:
        if x["ngay"] and not _co_ngay(x["ngay"], x["trich"]):
            _loi("DATE_NOT_FOUND", f"Hạn {x['ngay']} không có trong câu trích. Công văn chỉ ghi số ngày thì để trống, không tự tính")
        if not x["ngay"] and not r["diem_chua_ro"]:
            _loi("INCOMPLETE_RESULT", "Có hạn chưa ra ngày thì phải nêu ở điểm chưa rõ")
    if (m := _CAU_HAN.search(chu)) and not r["han"]:
        _loi("MISSED_DEADLINE", f"Công văn có câu về thời hạn “{m[0][:60]}” nhưng kết quả không có hạn nào")


def tach_viec_hop(yc, kq, ng):
    if not (r := kq["result"]):
        return
    p = yc["payload"]
    if r["ma_hop"] != p["ma_hop"]:
        _loi("REQUEST_MISMATCH", "Kết quả của cuộc họp khác")
    chu = "\n".join(ng[p["ghi_chep_ref"]]["trang"])
    _cac_cau(r["ket_luan"] + r["viec"] + r["con_tranh_luan"], p["ghi_chep_ref"], ng)
    for x in r["viec"]:
        if x["nguoi"] and chuan(x["nguoi"]) not in chuan(chu):
            _loi("PERSON_NOT_FOUND", f"Người làm “{x['nguoi'][:60]}” không có trong ghi chép")
        if x["han"] and not _co_ngay(x["han"], x["trich"]):
            _loi("DATE_NOT_FOUND", f"Hạn {x['han']} không có trong câu trích của việc đó. Không nêu ngày thì để trống")
    viec = [chuan(x["viec"]) for x in r["viec"]]
    if len(viec) != len(set(viec)):
        _loi("DUPLICATE_ITEM", "Một việc bị ghi hai lần")
    if chung := {chuan(x["trich"]) for x in r["ket_luan"]} & {chuan(x["trich"]) for x in r["con_tranh_luan"]}:
        _loi("CONFLICTING_ITEM", f"Cùng một câu vừa là kết luận vừa là điều còn tranh luận: “{min(chung)[:60]}”")
    for x in r["ket_luan"]:
        if re.search(r"(?i)chưa (?:thống nhất|chốt|quyết|đồng ý)|còn tranh luận|bàn tiếp|xem lại sau", x["trich"]):
            _loi("CONFLICTING_ITEM", f"Câu “{x['trich'][:60]}” chưa thống nhất, không được ghi là kết luận")


def rut_bai_hoc(yc, kq, ng):
    import tu_hoc as th
    if not (r := kq["result"]):
        return
    p = yc["payload"]
    if r["ma_su_viec"] != p["ma_su_viec"]:
        _loi("REQUEST_MISMATCH", "Kết quả của sự việc khác")
    ref, _, vt = r["loi"]["nguon"].partition("#")
    if ref not in p["tinh_huong_refs"]:
        _loi("UNKNOWN_EVIDENCE", f"Nguồn {r['loi']['nguon']} không phải tình huống được giao")
    _trich(r["loi"]["trich"], ng[ref]["trang"], int(vt[1:]) if re.fullmatch(r"p\d+", vt) else None, ref)
    cu = {b["ma"]: b for b in ng[p["bai_cu_ref"]].get("dl", {}).get("bai_hoc", [])}
    if r["trung_voi"] and r["trung_voi"] not in cu:
        _loi("UNKNOWN_EVIDENCE", f"Bài học {r['trung_voi']} không có trong danh sách bài cũ")
    if x := th.noi_long(r["thuc_hien"]):
        _loi("CONTROL_REMOVED", f"Bài học đòi bỏ một bước kiểm soát: “{x}”")
    if th.la_chinh_sach(r["khi_gap"], r["thuc_hien"]) and not r["can_nguoi_duyet"]:
        _loi("APPROVAL_REQUIRED", "Bài học chạm chính sách, quyền, công thức hoặc luật thì phải ghi cần người duyệt")
    if len({chuan(x) for x in r["ca_thu"].values()}) < 3:
        _loi("DUPLICATE_ITEM", "Ba ca thử phải khác nhau")


KIEM = {f.__name__.replace("_", "-"): f for f in (nhan_dien_vi_tri, trich_xuat_cv, doi_chieu_tieu_chi, soan_phieu_so_van, kiem_minh_chung_kpi, lap_dong_thoi_gian,
                                                     doc_cong_van, tach_viec_hop, rut_bai_hoc)}


# Mã vấn đề mà Agent được dùng. Để Agent tự đặt thì mỗi lần một tên, không lọc và đếm được.
MA_VAN_DE = {"AMBIGUOUS_POSITION": "không xác định được đúng một vị trí", "MISSING_INPUT": "gói thiếu dữ liệu cần để làm", "SOURCE_UNREADABLE": "nguồn không đọc được",
             "CONFLICTING_DATA": "hai nguồn trong gói mâu thuẫn", "NEEDS_DECISION": "cần người có quyền quyết"}


def ma_van_de(agent: str) -> dict[str, str]:
    """Agent soát có thêm một mã: bản đang soát phải sửa."""
    import danh_muc as dm
    soat = dm.tac_nhan().get(agent, {}).get("vai") == "SOAT"
    return {k: v for k, v in MA_VAN_DE.items() if not dm.tac_nhan().get(agent, {}).get("vai") or k != "AMBIGUOUS_POSITION"} | ({"DOCUMENT_NEEDS_FIX": "văn bản còn lỗi phải sửa hoặc phải dừng"} if soat else {})


def kiem(yc: dict, kq: dict, ng: dict[str, dict]) -> None:
    """ng: mã nguồn → nội dung đã đọc (đã che). Chỉ áp dụng cho tác nhân đọc hiểu; hàm đã có ca thử riêng."""
    import danh_muc as dm
    duoc = ma_van_de(yc["agent"])
    if (i := kq.get("issue")) and i["code"] not in duoc:
        _loi("UNKNOWN_ISSUE_CODE", f"Mã vấn đề {i['code']} không có trong danh sách: {', '.join(duoc)}")
    if dm.tac_nhan()[yc["agent"]].get("vai"):
        import soan_soat
        soan_soat.hau_kiem(yc, kq, ng)
    if f := KIEM.get(yc["agent"]):
        f(yc, kq, ng)
