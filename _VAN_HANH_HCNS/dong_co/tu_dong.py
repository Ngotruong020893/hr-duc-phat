"""Tự động hóa có kiểm soát: lệnh tay, sự kiện, lịch đều đi qua đây rồi vào cùng bộ lệnh hcns.

Mỗi lần chạy có khóa chống trùng ghi trong sổ việc. Việc thật làm trong tiến trình con có giới hạn thời gian.
Lỗi tạm thời được thử lại; thiếu căn cứ, sai quyền thì vào danh sách lỗi, chờ người.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import time
import tomllib
from datetime import datetime, timedelta
from functools import cache
from pathlib import Path

import bang
import bao_cao as bc
import quy_trinh as qt
from nen import GOC, LoiHCNS, bam_chu, bam_tep, chan_rieng, doc_json, ghi_nguyen_tu, khong_dau, ngay_vn
from so import DONG, So

LICH = GOC / "tu_dong" / "lich.toml"
DA_THU = GOC / "tu_dong" / "da_thu.json"
TAM = re.compile(r"đang được phiên khác ghi|vừa được phiên khác cập nhật|PermissionError|ConnectionError|TimeoutError|OSError")


@cache
def lich() -> dict[str, dict]:
    d = tomllib.loads(LICH.read_text(encoding="utf-8"))
    return {t["ma"]: {**d["chung"], **t} for t in d["tac_vu"]}


def _tv(ma: str) -> dict:
    t = lich().get((ma or "").upper().replace("-", "_"))
    if not t:
        raise LoiHCNS(f"Không có tác vụ “{ma}”. Có: {', '.join(lich())}.")
    return t


def van_tay_cau_hinh(t: dict) -> str:
    """Đổi cấu hình thì lần thử cũ hết giá trị."""
    return bam_chu(json.dumps({k: v for k, v in t.items() if k != "bat"}, ensure_ascii=False, sort_keys=True))[:12]


# ---------- bốn trạng thái ----------
def dang_bat(so: So, ma: str) -> bool:
    e = next((x for x in reversed(so.tu_dong) if x["tac_vu"] == ma and x["kq"] in ("BAT", "TAT")), None)
    return e["kq"] == "BAT" if e else lich()[ma]["bat"]


def tinh_trang(so: So) -> list[dict]:
    thu = doc_json(DA_THU) if DA_THU.exists() else {}
    ra = []
    for m, t in lich().items():
        x = [e for e in so.tu_dong if e["tac_vu"] == m and e["kq"] in ("THANH_CONG", "LOI", "DANG_CHAY")]
        theo_lich = [e for e in x if e["kq"] == "THANH_CONG" and e["cach"] == "LICH"]
        th = thu.get(m, {})
        ra.append({"ma": m, "ten": t["ten"], "khi": t["khi"], "kieu": t["kieu"], "da_cau_hinh": True, "da_thu": th.get("cfg") == van_tay_cau_hinh(t), "thu_luc": th.get("luc", ""),
                   "da_bat": dang_bat(so, m), "da_quan_sat": bool(theo_lich) and not so.v.thu, "lan_cuoi": x[-1]["luc"] if x else "", "kq_cuoi": x[-1]["kq"] if x else "",
                   "tin_cuoi": x[-1].get("tin", "") if x else "", "nguoi_xu_ly": t["nguoi_xu_ly"], "chay_bu": t["chay_bu"], "khoa": t["khoa"]})
    return ra


CHAY_LAI = re.compile(r"\s*CHE[_ ]DO\s*(?:[=:]|LA\b)?\s*[\"“']?CHAY[\"”']?\s*(?:[;,.(]|$)")
DUNG_LAI = re.compile(r"TAM[\s_-]*DUNG|CHE[_ ]DO\s*(?:[=:]|LA\b)\s*[\"“']?(?!CHAY\b)\w")  # chế độ ghi ra mà không phải CHAY thì coi là dừng
HET_DUNG = re.compile(r"\b(?:HET|DA GO|DA BO)\s+TAM[\s_-]*DUNG")


def tam_dung(so: So) -> str:
    """Tôn trọng TAM_DUNG ghi ở DL38. Trả lý do, rỗng là được chạy."""
    for e in reversed(so.sk):  # lần đọc lỗi hoặc không nêu chế độ thì không gỡ được cờ dừng đã ghi trước đó
        if e["loai"] != "NGUON" or e["ma"] != "DL38":
            continue
        chu = khong_dau(e["dl"].get("ghi_chu", "")).upper()
        chay = e["dl"].get("tt") == "DOC_DUOC" and CHAY_LAI.match(chu)  # chỉ nhận khi chế độ CHAY đứng đầu ghi chú, không nhận câu kể lại
        if DUNG_LAI.search(HET_DUNG.sub("", chu) if chay else chu):
            return f"DL38 ghi TAM_DUNG ngày {ngay_vn(e['ngay'])}. Chỉ chạy lại sau khi đọc DL38 thấy chế độ CHAY và ghi chú bắt đầu bằng “CHE_DO=CHAY”"
        if chay:
            return ""
    return ""


# ---------- khóa, kỳ ----------
def _den_gio(t: dict, luc: datetime) -> bool:
    if "ngay_trong_thang" in t:
        return True if luc.day > t["ngay_trong_thang"] else luc.day == t["ngay_trong_thang"] and luc.strftime("%H:%M") >= t["gio"]
    if t["ma"] == "BAO_CAO_TUAN":
        return True  # kỳ tính theo tuần đã xong, xem _ky
    return luc.isoweekday() in t["thu"] and luc.strftime("%H:%M") >= t["gio"]


def _ky(so: So, t: dict, theo_lich: bool) -> str:
    luc = so.v.bay_gio()
    d = luc.date()
    if t["ma"] == "BAO_CAO_THANG":
        return (d.replace(day=1) - timedelta(days=1)).strftime("%Y-%m") if theo_lich else d.strftime("%Y-%m")
    if t["ma"] == "BAO_CAO_TUAN":
        dau = d - timedelta(days=d.weekday())
        if theo_lich and not (luc.isoweekday() > 6 or luc.isoweekday() == 6 and luc.strftime("%H:%M") >= t["gio"]):
            dau -= timedelta(days=7)  # tuần này chưa xong, xét tuần trước
        return dau.isoformat()
    return d.isoformat()


def _phien_ban(so: So, t: dict) -> str:
    """Phần dữ liệu có nghĩa của khóa. Không dùng mã lần chạy."""
    if t["ma"] == "SAP_HAN":
        return bam_chu("|".join(sorted(f"{w['ma']}:{w['han']}:{w['trang_thai']}" for w in so.viec.values() if w["trang_thai"] not in DONG)))[:12]
    if t["ma"] == "HO_SO_MOI":
        return bam_chu("|".join(f"{d}:{x}" for d, c in sorted(_theo_doi(so).items()) for x in _cv_trong(c["thu_muc"])))[:12]
    if t["ma"] == "BO_SUNG_DUYET":
        return bam_chu("|".join(sorted(f"{p.name}:{p.stat().st_mtime_ns}:{bam_tep(p)}" for p in _hop(so).glob("*.json"))))[:12]  # phiếu còn trong hộp là phiếu chưa xử lý
    return "1"


def _cv_trong(p: str) -> list[str]:
    g = Path(p)
    return sorted(bam_tep(x)[:16] for x in g.rglob("*") if x.is_file()) if g.is_dir() else ["KHONG-MO-DUOC"]


def _viec_su_kien(so: So, t: dict) -> bool:
    return bool(_theo_doi(so)) if t["ma"] == "HO_SO_MOI" else any(_hop(so).glob("*.json")) if t["ma"] == "BO_SUNG_DUYET" else True


# ---------- chạy ----------
class _DaCo(Exception):
    pass


def chay(so: So, ma: str, cach: str = "TAY", nguoi: str = "", lenh_con: list[str] | None = None) -> dict:
    """Chạy một tác vụ đúng một lần cho mỗi khóa. nguoi: người đã xem lỗi và cho thử lại."""
    t = _tv(ma)
    ma = t["ma"]
    if ly := tam_dung(so):
        return {"tac_vu": ma, "kq": "TAM_DUNG", "tin": ly}
    if cach == "LICH" and not dang_bat(so, ma):
        return {"tac_vu": ma, "kq": "DANG_TAT", "tin": "Tác vụ chưa bật"}
    if not _viec_su_kien(so, t):
        return {"tac_vu": ma, "kq": "KHONG_CO_GI", "tin": "Không có sự kiện mới"}
    ky = _ky(so, t, cach == "LICH")
    khoa = f"{ma}|{t['pham_vi'][:9]}|{ky}|{_phien_ban(so, t)}"
    han = t["timeout_giay"] * (t["so_lan_thu"] + 1)

    def kiem():
        cu = next((e for e in reversed(so.tu_dong) if e.get("khoa") == khoa), None)
        if not cu:
            return
        if cu["kq"] == "DANG_CHAY" and (so.v.bay_gio() - datetime.fromisoformat(cu["luc"])).total_seconds() > han:
            return  # tiến trình trước đã chết; các lệnh đều chạy lại được an toàn
        if cu["kq"] == "LOI" and nguoi:
            return
        if cu["kq"] != "DA_XEM":
            raise _DaCo(cu)
    goc = {"tac_vu": ma, "khoa": khoa, "ky": ky, "cach": cach, "cfg": van_tay_cau_hinh(t)}
    try:
        so.ghi("TU_DONG", ma, goc | {"kq": "DANG_CHAY", "lan_thu": 0, "tin": f"{nguoi} cho thử lại" if nguoi else ""}, kiem=kiem)
    except _DaCo as e:
        cu = e.args[0]
        return {"tac_vu": ma, "kq": "DA_CO", "tin": {"THANH_CONG": f"Đã chạy xong lúc {cu['luc'][11:16]} ngày {ngay_vn(cu['ngay'])}, không chạy lần hai", "DANG_CHAY": "Tiến trình khác đang chạy",
                                                    "LOI": f"Đang nằm trong danh sách lỗi: {cu['tin']}. Cần người xem rồi cho thử lại"}[cu["kq"]]}
    ok, tin, lan = False, "", 0
    for lan in range(1, t["so_lan_thu"] + 1):
        ok, tin, tam = _tien_trinh(so, t, ky, lenh_con)
        if ok or not tam:
            break
        if lan < t["so_lan_thu"]:
            time.sleep(t["cho_giua_lan_giay"])
    so.doc()
    kq = goc | {"kq": "THANH_CONG" if ok else "LOI", "lan_thu": lan, "tin": tin[:300]}
    so.ghi("TU_DONG", ma, kq)
    if ok and so.v.thu and so.v.goc.parent == GOC / "vung_thu":
        d = doc_json(DA_THU) if DA_THU.exists() else {}
        d[ma] = {"cfg": kq["cfg"], "luc": datetime.now().isoformat(timespec="minutes"), "vung": so.v.goc.name}
        ghi_nguyen_tu(DA_THU, json.dumps(d, ensure_ascii=False, indent=1))
    return kq


def _tien_trinh(so: So, t: dict, ky: str, lenh_con: list[str] | None) -> tuple[bool, str, bool]:
    """Trả (đạt, tin, lỗi tạm thời)."""
    vung = ["--vung", str(so.v.goc)] if so.v.thu else []
    lenh = lenh_con or [sys.executable, "-B", str(GOC / "dong_co" / "hcns.py"), "tu-dong", "lam", "--tac-vu", t["ma"], "--ky", ky, *vung]
    try:
        r = subprocess.run(lenh, capture_output=True, timeout=t["timeout_giay"], creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
    except subprocess.TimeoutExpired:
        return False, f"Quá {t['timeout_giay']} giây chưa xong", True
    except OSError as e:
        return False, f"Không mở được tiến trình: {type(e).__name__}", True
    ra = r.stdout.decode("utf-8", "replace").strip()
    if r.returncode == 0:
        return True, ra.splitlines()[-1] if ra else "Xong", False
    loi = (ra or r.stderr.decode("utf-8", "replace").strip()).splitlines()
    tin = loi[-1] if loi else f"Mã thoát {r.returncode}"
    return False, tin, bool(TAM.search(" ".join(loi)))


def den_han(so: So) -> list[dict]:
    """Một nhịp của lịch: chạy các tác vụ đang bật đã tới giờ. Mỗi kỳ một lần, kể cả khi máy tắt lúc tới giờ."""
    luc = so.v.bay_gio()
    return [chay(so, m, "LICH") for m, t in lich().items() if dang_bat(so, m) and _den_gio(t, luc)]


def da_xem(so: So, ma: str, nguoi: str, ly_do: str) -> int:
    """Người có chức danh đã xem lỗi của một tác vụ. Lần chạy sau được phép làm lại."""
    if not nguoi or not qt.ma_chuc(nguoi) or not ly_do:
        raise LoiHCNS("Cần người có chức danh và cách đã xử lý.")
    chan_rieng(ly_do)
    ds = [e for e in loi_cho(so) if e["tac_vu"] == _tv(ma)["ma"]]
    for e in ds:
        so.ghi("TU_DONG", e["tac_vu"], {k: e[k] for k in ("tac_vu", "khoa", "ky", "cach", "cfg")} | {"kq": "DA_XEM", "nguoi": nguoi, "tin": ly_do, "lan_thu": 0})
    return len(ds)


def loi_cho(so: So) -> list[dict]:
    """Danh sách lỗi: lần cuối của mỗi khóa là LOI."""
    cuoi = {e["khoa"]: e for e in so.tu_dong if e.get("khoa")}
    return [e for e in cuoi.values() if e["kq"] == "LOI"]


# ---------- nội dung từng tác vụ, chạy trong tiến trình con ----------
def _theo_doi(so: So) -> dict[str, str]:
    p = so.v.goc / "tu_dong" / "theo_doi.json"
    return doc_json(p) if p.exists() else {}


def _hop(so: So) -> Path:
    return so.v.goc / "tu_dong" / "hop_nhan"


def lam(so: So, ma: str, ky: str) -> str:
    t = _tv(ma)
    return {"MO_NGAY": _mo_ngay, "SAP_HAN": _sap_han, "HO_SO_MOI": _ho_so_moi, "BO_SUNG_DUYET": _hop_nhan, "CHOT_NGAY": _chot_ngay,
            "BAO_CAO_TUAN": lambda s, k: _bao_cao(s, "tuan", k), "BAO_CAO_THANG": lambda s, k: _bao_cao(s, "thang", k + "-01")}[t["ma"]](so, ky)


def _mo_ngay(so: So, ky: str) -> str:
    nd = bc.mo_ngay(so)
    ghi_nguyen_tu(so.v.bao_cao / "ngay" / f"{ky}_mo_ngay.md", nd + "\n")
    bang.ghi_html(so)
    return f"Mở ngày {ngay_vn(ky)}: {len(bang.cac_dong(so, goc=True))} việc đang mở, {len(bang.cac_dong(so, qua_han=True, goc=True))} quá hạn"


def _sap_han(so: So, ky: str) -> str:
    tat, moc = bang.cac_dong(so), doc_json(GOC / "cau_hinh" / "uu_tien.json")["so_ngay_sap_toi"]
    ds = [d for d in tat if not d["viec_cha"]]
    con = [d for d in tat if d["viec_cha"] and d["con"] is not None and d["con"] <= moc]
    nhom = (("Quá hạn", [d for d in ds if d["qua_han"]]), ("Đến hạn hôm nay", [d for d in ds if d["con"] == 0]), (f"Đến hạn trong {moc} ngày tới", [d for d in ds if d["con"] is not None and 0 < d["con"] <= moc]),
            ("Chưa có hạn", [d for d in ds if d["con"] is None]))
    ra = [f"# Theo dõi hạn ngày {ngay_vn(ky)}", "\nMỗi việc một dòng, tính theo hạn có căn cứ trong sổ. Chưa nhắc ai; cần nhắc thì chị bảo em soạn."]
    for ten, x in nhom:
        ra += [f"\n## {ten}: {len(x)}"] + [f"- {d['ma']} – {d['viec']} ({d['ten_dv']}). Hạn {d['han_vn']}. Chờ {d['cho_ai']}. Làm tiếp: {d['tiep']}." for d in x]
    if con:
        ra += [f"\n## Việc con quá hạn hoặc sắp đến hạn: {len(con)}", "Không cộng vào các số trên."] + [f"- {d['ma']} – {d['viec']}, thuộc {d['viec_cha']}. Hạn {d['han_vn']}. Chờ {d['cho_ai']}. Làm tiếp: {d['tiep']}." for d in con]
    ghi_nguyen_tu(so.v.bao_cao / "han" / f"{ky}_theo_doi_han.md", "\n".join(ra) + "\n")
    return "; ".join(f"{ten.lower()}: {len(x)}" for ten, x in nhom) + (f"; việc con quá hạn hoặc sắp đến hạn: {len(con)}" if con else "")


def _ho_so_moi(so: So, ky: str) -> str:
    import tuyen_dung as td
    ra = []
    for dot, c in _theo_doi(so).items():
        k = td.quet(so, dot, c["thu_muc"])
        moi = k["moi"] + k["sua"] + k["co_san"]
        if not moi:
            ra.append(f"{dot}: không có hồ sơ mới")
            continue
        dv = c["don_vi"]
        co = next((w for w in so.viec.values() if w["luong"] == "02B" and w["doi_tuong"] == dot and w["trang_thai"] not in DONG and w["buoc"].get("B1", {}).get("tt") != "XONG"), None)
        if co:
            ra.append(f"{dot}: {len(moi)} hồ sơ mới hoặc bản mới, gộp vào việc {co['ma']} chưa bắt đầu")
        else:
            w, tt = so.nhan(f"Xử lý hồ sơ mới đợt {dot}", "02B", dv, doi_tuong=dot, ky=so.v.bay_gio().strftime("%d/%m/%Y"), nguon="Quét thư mục CV")
            ra.append(f"{dot}: {len(moi)} hồ sơ mới hoặc bản mới, việc {w['ma']}{'' if tt == 'MOI' else ' đã có'}")
    return "; ".join(ra)


def _hop_nhan(so: So, ky: str) -> str:
    """Mỗi phiếu xử lý một lần. Người, bản, lần cập nhật do chính hàm của sổ kiểm; sai thì giữ phiếu ở mục lỗi."""
    xong, loi = [], []
    for p in sorted(_hop(so).glob("*.json")):
        dich = "da_xu_ly"
        try:
            x = doc_json(p)
            xong.append(_mot_phieu(so, x))
        except (LoiHCNS, KeyError, json.JSONDecodeError) as e:
            dich = "loi"
            loi.append(f"{p.stem}: {'thiếu mục ' + str(e) if isinstance(e, KeyError) else e}")
        g = _hop(so) / dich
        g.mkdir(exist_ok=True)
        p.replace(g / f"{p.stem}_{bam_tep(p)[:8]}.json")
    if loi:
        ghi_nguyen_tu(_hop(so) / "loi" / f"LY_DO_{so.v.bay_gio():%Y%m%d_%H%M%S}.txt", "\n".join(loi) + "\n")
    if loi:  # phiếu đạt đã ghi xong; vẫn báo lỗi để phiếu sai nằm trong danh sách chờ người xem
        raise LoiHCNS("; ".join(["Không nhận " + y for y in loi] + xong))
    return "; ".join(xong)


def _mot_phieu(so: So, x: dict) -> str:
    w, dau = so.lay(x["ma"]), f"tu_dong:{bam_chu(json.dumps(x, ensure_ascii=False, sort_keys=True))[:10]}"
    if any(dau in e["dl"].get("mo_ta", "") + e["dl"].get("bang_chung", "") for e in so.sk if e["ma"] == w["ma"]):
        return f"{w['ma']}: phiếu đã xử lý trước đó"
    if x["lan"] != w["lan"]:
        raise LoiHCNS(f"{w['ma']} đã ở lần cập nhật {w['lan']}, phiếu viết cho lần {x['lan']}")
    if x["loai"] == "BO_SUNG":
        if not qt.ma_chuc(x["nguoi"]) and x["nguoi"] != w["cho_ai"]:
            raise LoiHCNS(f"{w['ma']} đang chờ {w['cho_ai']}, không phải {x['nguoi']}")
        so.bo_sung(w["ma"], f"{x['noi_dung']} ({x['nguoi']}, {dau})")
        return f"{w['ma']}: đã nhận bổ sung, việc tiếp tục"
    if x["loai"] not in ("DUYET", "TRA_LAI", "TU_CHOI"):
        raise LoiHCNS(f"Không nhận loại phiếu {x['loai']}")
    if not so.v.thu:
        return f"{w['ma']}: có phiếu {x['loai']} của {x['nguoi']}, chờ người điều phối đối chiếu bằng chứng rồi ghi"
    if x["loai"] == "DUYET":
        so.duyet(w["ma"], x["nguoi"], f"{x['bang_chung']} ({dau})", ban=x["ban"], lan=x["lan"])
        return f"{w['ma']}: đã ghi duyệt giả lập"
    if x["loai"] == "TU_CHOI":
        so.tu_choi(w["ma"], x["nguoi"], x["noi_dung"], f"{x['bang_chung']} ({dau})", x["ban"], x["lan"])
        return f"{w['ma']}: đã ghi từ chối giả lập"
    so.tra_lai(w["ma"], x["nguoi"], f"{x['noi_dung']} ({dau})")
    return f"{w['ma']}: đã ghi trả lại giả lập"


def _chot_ngay(so: So, ky: str) -> str:
    _, moi, p = bc.chot_ngay(so)
    bang.ghi_html(so)
    co = {e["ngay"] for e in so.sk}
    lo = [n for n in sorted(co) if n < ky and n not in so.chot][-5:]
    return f"Chốt ngày {ngay_vn(ky)}, {'đã ghi' if moi else 'sổ không đổi'}" + (f". Ngày có việc nhưng chưa chốt: {', '.join(map(ngay_vn, lo))}" if lo else "")


def _bao_cao(so: So, loai: str, moc: str) -> str:
    _, p = bc.bao_cao(so, loai, moc)
    return f"Đã lập báo cáo {'tuần' if loai == 'tuan' else 'tháng'}: {Path(p).name}"


# ---------- bật, tắt ----------
def dat(so: So, ma: str, bat: bool, nguoi: str, bang_chung: str) -> None:
    t = _tv(ma)
    if not nguoi or not qt.ma_chuc(nguoi) or not bang_chung:
        raise LoiHCNS("Bật, tắt cần người có chức danh và bằng chứng: ai quyết, lúc nào, ở đâu.")
    chan_rieng(bang_chung)
    if bat and not so.v.thu and not next(x for x in tinh_trang(so) if x["ma"] == t["ma"])["da_thu"]:
        raise LoiHCNS(f"{t['ten']} chưa chạy thử đạt với cấu hình hiện tại. Chạy ở vùng thử trước rồi mới bật.")
    if dang_bat(so, t["ma"]) != bat:
        so.ghi("TU_DONG", t["ma"], {"tac_vu": t["ma"], "kq": "BAT" if bat else "TAT", "nguoi": nguoi, "bang_chung": bang_chung})


def lenh_windows() -> str:
    t = next(iter(lich().values()))
    py, hc = GOC.parent / "_CONG_CU/.venv/Scripts/pythonw.exe", GOC / "dong_co" / "hcns.py"
    return ("Lịch này chưa được tạo. Chỉ tạo sau khi chị quyết. Điều kiện chạy: máy bật, chị đã đăng nhập Windows; không cần mở Claude Code.\nTạo lịch, chạy trong PowerShell:\n"
            f"schtasks /Create /TN \"HCNS Duc Phat\" /SC MINUTE /MO {t['nhip_phut']} /TR '\\\"{py}\\\" -B \\\"{hc}\\\" tu-dong den-han'\n"
            "Xem lần chạy gần nhất:\nschtasks /Query /TN \"HCNS Duc Phat\" /V /FO LIST\nDừng hẳn:\nschtasks /Delete /TN \"HCNS Duc Phat\"")


def lenh(so: So, a) -> tuple[str, dict]:
    cv = a.viec
    if cv == "lam":
        if ly_do := tam_dung(so):
            raise LoiHCNS(ly_do + ".")
        return lam(so, a.tac_vu, a.ky), {}
    if cv == "lenh-windows":
        return lenh_windows(), {}
    if cv == "theo-doi":
        if not a.dot or not Path(a.thu_muc).is_dir() or a.don_vi not in ("BAOBI-HN", "MAY-HN", "MAY-HCM"):
            raise LoiHCNS("Cần --dot, --thu-muc có thật và --don-vi BAOBI-HN, MAY-HN hoặc MAY-HCM.")
        ghi_nguyen_tu(so.v.goc / "tu_dong" / "theo_doi.json", json.dumps(_theo_doi(so) | {a.dot: {"thu_muc": str(Path(a.thu_muc).resolve()), "don_vi": a.don_vi}}, ensure_ascii=False, indent=1))
        return f"Đã theo dõi thư mục hồ sơ của đợt {a.dot}.", {}
    if cv in ("bat", "tat"):
        dat(so, a.tac_vu, cv == "bat", a.nguoi, a.bang_chung)
        return f"{_tv(a.tac_vu)['ten']}: {'đã bật' if cv == 'bat' else 'đã tắt'}." + ("" if so.v.thu else " Lịch Windows là bước riêng, xem tu-dong lenh-windows."), {}
    if cv == "da-xem":
        return f"Đã ghi {da_xem(so, a.tac_vu, a.nguoi, a.bang_chung)} lỗi đã xem.", {}
    if cv == "den-han":
        ds = den_han(so)
        return "\n".join(f"- {x['tac_vu']}: {x['kq']}. {x['tin']}" for x in ds) or "Không có tác vụ nào đang bật tới giờ chạy.", {"chay": ds}
    if cv == "chay":
        x = chay(so, a.tac_vu, "TAY", a.nguoi if a.bang_chung else "")
        if x["kq"] == "LOI":
            raise LoiHCNS(f"{x['tac_vu']} chạy {x['lan_thu']} lần không đạt: {x['tin']}")
        return f"{_tv(a.tac_vu)['ten']}: {x['tin']}", x
    d = lambda b: "có" if b else "chưa"
    ds, lo = tinh_trang(so), loi_cho(so)
    return "\n".join(["| Tác vụ | Khi nào | Đã cấu hình | Đã thử | Đã bật | Đã quan sát chạy theo lịch | Lần cuối |", "|---|---|---|---|---|---|---|"] + [
        f"| {x['ten']} | {x['khi']} | có | {d(x['da_thu'])} | {d(x['da_bat'])} | {d(x['da_quan_sat'])} | {x['kq_cuoi'] or '–'}{(' ' + x['lan_cuoi'][:16].replace('T', ' ')) if x['lan_cuoi'] else ''} |" for x in ds]
        + ([f"\nTạm dừng: {tam_dung(so)}."] if tam_dung(so) else []) + [f"\nLỗi chờ người xem: {len(lo)}."] + [f"- {e['tac_vu']} kỳ {e['ky']}: {e['tin']}" for e in lo]), {"tac_vu": ds, "loi": lo}
