"""Dashboard HCNS chạy tại máy này. Mặc định mở dữ liệu giả.

Mở thử:        may_chu.py
Xem sổ thật:   may_chu.py --that        (chỉ đọc; cần khóa vai do chị tự đặt bằng --dat-khoa <VAI>)
Dừng:          Ctrl+C ở cửa sổ đang chạy
"""
from __future__ import annotations

import argparse
import csv
import difflib
import getpass
import hashlib
import hmac
import io
import json
import re
import secrets
import sys
import threading
import time
import tomllib
from datetime import date, datetime, timedelta
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

O_DAY = Path(__file__).resolve().parent
sys.path.insert(0, str(O_DAY.parent / "dong_co"))
import bang  # noqa: E402
import bao_cao as bc  # noqa: E402
import bien_tap  # noqa: E402
import danh_muc as dm  # noqa: E402
import dieu_phoi as dp  # noqa: E402
import quy_trinh as qt  # noqa: E402
import tu_dong as td  # noqa: E402
from nen import CHUNG, DON_VI, GOC, LoiHCNS, Vung, doc_chan, doc_json, ghi_chan, ghi_nguyen_tu, ngay_vn, ten_don_vi  # noqa: E402
from so import DONG, TT, So  # noqa: E402

QUYEN = tomllib.loads((O_DAY / "quyen.toml").read_text(encoding="utf-8"))
CHI_SO = {x["ma"]: x for x in doc_json(O_DAY / "chi_so.json")}
VUNG_GIA = "dashboard-thu"
LOAI_VD = {"MAU_THUAN": "Mâu thuẫn", "CHUA_RO_NGHIA": "Chưa rõ nghĩa", "SAI_PHAM_VI": "Sai phạm vi", "THIEU": "Thiếu", "CU": "Cũ"}
SAI_PV = {"ENTITY_MISMATCH": "Khác công ty", "SITE_MISMATCH": "Khác chi nhánh", "PERIOD_MISMATCH": "Sai kỳ", "SOURCE_EXPIRED": "Hết hiệu lực", "SOURCE_STALE": "Quá cũ", "SOURCE_NOT_ALLOWED": "Ngoài quyền đọc"}


class TuChoi(Exception):
    """Từ chối yêu cầu: mã HTTP, câu trả lời không để lộ dữ liệu."""

    def __init__(self, ma: int, cau: str):
        super().__init__(cau)
        self.ma, self.cau = ma, cau


# ---------- khóa vai cho dữ liệu thật ----------
def _tep_khoa(v: Vung) -> Path:
    return v.goc / "khoa_vai.json"


def _bam(khoa: str, muoi: bytes) -> str:
    return hashlib.scrypt(khoa.encode("utf-8"), salt=muoi, n=2 ** 14, r=8, p=1).hex()


def dat_khoa(v: Vung, vai: str) -> str:
    """Chị tự gõ khóa ở cửa sổ lệnh. Chỉ lưu bản băm."""
    if vai not in QUYEN:
        raise SystemExit(f"Vai gồm: {', '.join(QUYEN)}")
    k = getpass.getpass(f"Khóa cho vai {QUYEN[vai]['ten']} (ít nhất 8 ký tự, không hiện khi gõ): ")
    if len(k) < 8 or k != getpass.getpass("Gõ lại: "):
        raise SystemExit("Khóa ngắn hơn 8 ký tự hoặc hai lần gõ không giống nhau. Chưa lưu gì.")
    d, muoi = (doc_json(_tep_khoa(v)) if _tep_khoa(v).exists() else {}), secrets.token_bytes(16)
    d[vai] = {"muoi": muoi.hex(), "bam": _bam(k, muoi)}
    ghi_nguyen_tu(_tep_khoa(v), json.dumps(d, indent=1))
    return f"Đã đặt khóa cho vai {QUYEN[vai]['ten']}."


# ---------- dữ liệu theo quyền ----------
class Kho:
    """Đọc sổ cho một vai. Mọi hàm chỉ trả dữ liệu trong phạm vi của vai."""

    def __init__(self, v: Vung, vai: str):
        self.v, self.vai, self.q = v, vai, QUYEN[vai]
        self.so = So(v, f"DB-{vai}")

    def duoc(self, w: dict) -> bool:
        return w["don_vi"] in self.q["don_vi"] and (self.q["xem_mat"] or w.get("mat") != "M3")

    def viec(self, ma: str) -> dict:
        w = self.so.viec.get((ma or "").upper())
        if not w or not self.duoc(w):  # không phân biệt “không có” với “không được xem”
            raise TuChoi(404, "Không có việc này trong phạm vi của vai đang xem")
        return w

    def cua_toi(self, w: dict) -> bool:
        """Vai này có quyền quyết ở bước đang trình không."""
        if w["trang_thai"] != "CHO_DUYET" or not self.q["chuc"]:
            return False
        b = qt.buoc(self.so.luong(w), w["trinh"]["buoc"])
        return qt.dung_quyen(b["quyen"], w["don_vi"], self.q["chuc"], w.get("ne_tranh", ()))

    def tat_ca(self, goc: bool = True) -> list[dict]:
        return [{**d, "cua_toi": self.cua_toi(self.so.viec[d["ma"]])} for d in bang.cac_dong(self.so, mo=None, goc=goc) if self.duoc(self.so.viec[d["ma"]])]

    def loc(self, f: dict, ds: list[dict] | None = None) -> list[dict]:
        """Bộ lọc kết hợp. chi_so mở đúng danh sách của một con số trên thẻ hoặc trong đối soát."""
        ds = self.tat_ca() if ds is None else ds
        s = f.get("chi_so", "")
        if s in ("dau_ky", "moi", "mo_lai", "hoan_tat", "huy", "cuoi_ky"):
            ma = set(self.doi_soat(f)["ma"][s])
            ds = [d for d in ds if d["ma"] in ma]
        elif s:
            ds = [d for d in ds if d["mo"] and {"dang_mo": True, "qua_han": d["qua_han"], "den_han": d["con"] == 0, "bi_chan": d["tt"] in ("BI_CHAN", "CHO_BO_SUNG"),
                                                "cho_toi": d["cua_toi"], "chua_han": d["con"] is None}.get(s, False)]
        return [d for d in ds if self._khop(d, f)]

    @staticmethod
    def _khop(d: dict, f: dict) -> bool:
        han = f.get("han", "")
        return all((not f.get("cong_ty") or d["cong_ty"] == f["cong_ty"], not f.get("don_vi") or d["don_vi"] == f["don_vi"], not f.get("nhom") or d["nhom"] == f["nhom"],
                    not f.get("phu_trach") or d["phu_trach"] == f["phu_trach"], not f.get("ky_viec") or f["ky_viec"] in d["ky"],
                    not f.get("tt") or (d["mo"] if f["tt"] == "MO" else d["tt"] == f["tt"]),
                    not han or {"qh": d["qua_han"], "0": d["con"] == 0 and d["mo"], "7": d["con"] is not None and 0 <= d["con"] <= 7 and d["mo"], "x": d["con"] is None}.get(han, False),
                    not f.get("tim") or bc_chuan(f["tim"]) in bc_chuan(d["ma"] + " " + d["viec"])))

    def khoang(self, f: dict) -> tuple[date, date, str]:
        loai, moc = f.get("ky") or "ngay", f.get("moc", "")
        d = date.fromisoformat(moc) if re.fullmatch(r"\d{4}-\d\d-\d\d", moc) else self.v.ngay()
        if loai == "ngay":
            return d, d, f"ngày {ngay_vn(d.isoformat())}"
        if loai not in ("tuan", "thang"):
            raise TuChoi(400, "Kỳ là ngay, tuan hoặc thang")
        return bc.khoang(self.so, loai, d.isoformat())

    def doi_soat(self, f: dict) -> dict:
        a, b, ten = self.khoang(f)
        den = min(b, self.v.ngay())
        tinh = {d["ma"] for d in self.tat_ca() if self._khop(d, {k: v for k, v in f.items() if k in ("cong_ty", "don_vi", "nhom", "phu_trach")})}
        x = self.so.dem_ngay(den.isoformat(), a.isoformat(), loc=lambda w: w["ma"] in tinh)
        truoc = self.so.dem_ngay((a - timedelta(days=1)).isoformat(), loc=lambda w: w["ma"] in tinh)
        ma = {"dau_ky": truoc["con_mo"], "moi": x["moi"], "mo_lai": x["mo_lai"], "hoan_tat": x["hoan_tat"], "huy": x["huy"], "cuoi_ky": x["con_mo"]}
        cuoi = self.so.tai_ngay(den.isoformat()).viec  # kỳ đã qua giữ nguyên số dù việc được mở lại hoặc đổi hạn về sau
        xong = [cuoi[m] for m in dict.fromkeys(x["hoan_tat"]) if cuoi[m]["trang_thai"] == "HOAN_TAT"]
        han = [w for w in xong if w["han"]]
        dung = [w for w in han if w["xong_ngay"] <= w["han"]]
        return {"ten": ten, "tu": a.isoformat(), "den": den.isoformat(), "chua_het": den < b, "so": {k: len(v) for k, v in ma.items()}, "ma": ma, "khop": x["khop"] and len(truoc["con_mo"]) == x["dau_ngay"],
                "dung_han": {"tu": len(dung), "mau": len(han), "thieu_han": len(xong) - len(han), "gia_tri": f"{bc.so_vn(100 * len(dung) / len(han))}%" if han else "Chưa có dữ liệu tính"}}

    # ---------- màn hình ----------
    def hom_nay(self, f: dict) -> dict:
        nen = self.loc({k: v for k, v in f.items() if k in ("cong_ty", "don_vi", "nhom", "phu_trach", "ky_viec")})
        the = [{"ma": s, "ten": CHI_SO[s]["ten"], "so": len(self.loc({"chi_so": s}, nen))} for s in ("qua_han", "den_han", "bi_chan", "cho_toi", "chua_han", "dang_mo")]
        ba = [{k: d[k] for k in ("ma", "viec", "ten_dv", "han_vn", "ly_do", "tiep", "phu_trach")} for d in bang.ba_viec([d for d in nen if d["mo"] and (d["tt"] != "CHO_DUYET" or d["cua_toi"])])]
        con = sum(d["cua_toi"] for d in self.tat_ca(goc=False) if d["viec_cha"])
        viec = self.danh_sach(f)
        rieng = [d["ma"] for d in self.tat_ca(goc=False) if d["viec_cha"] and d["mo"] and d["qua_han"] and not self.duoc(self.so.viec[d["viec_cha"]])]  # việc gốc ngoài phạm vi của vai
        return {"viec_con_qua_han": sum(d["con_qua_han"] for d in viec), "con_qua_han_rieng": rieng, "the": the, "ba_viec": ba, "doi_soat": self.doi_soat(f), "viec": viec, "tong": len(nen), "duyet_viec_con": con, "nguon": bang.nguon_hom_nay(self.so)}

    def danh_sach(self, f: dict) -> list[dict]:
        giu = ("ma", "viec", "ten_dv", "phu_trach", "han_vn", "con", "qua_han", "tt", "trang_thai", "tiep", "cho_ai", "ten_nhom", "ky", "mat", "mo", "ly_do")
        tre = lambda m: sum(x["mo"] and x["qua_han"] for c in self.so.viec_con(m) if self.duoc(c) for x in [bang.dong(self.so, c)])
        return [{k: d[k] for k in giu} | {"con_viec": len(self.so.viec_con(d["ma"])), "con_qua_han": tre(d["ma"])} for d in self.loc(f)]

    def chi_tiet(self, ma: str) -> dict:
        w = self.viec(ma)
        so, d, l, mat = self.so, bang.dong(self.so, w), self.so.luong(w), w.get("mat") == "M3"
        san = {b["ma"] for b in so.buoc_san_sang(w)} if d["mo"] else set()
        ten = {"XONG": "Xong", "BO_QUA": "Không áp dụng", "CHUA_XAC_MINH": "Chưa xác minh"}
        buoc = [{"ma": b["ma"], "ten": b["ten"], "ai": qt.ten_nguoi(b["quyen"], w["don_vi"], w.get("ne_tranh", ())) if b["loai"] == "DUYET" else b["ai"],
                 "tt": ten[x["tt"]] if (x := w["buoc"].get(b["ma"])) else ("Làm tiếp" if b["ma"] in san else "Chưa tới"), "ket_qua": x["ket_qua"] if x else "", "bang_chung": x["bang_chung"] if x else ""} for b in l["buoc"]]
        return {**{k: d[k] for k in ("ma", "viec", "ten_dv", "phu_trach", "han_vn", "nguon_han", "qua_han", "tt", "trang_thai", "tiep", "cho_ai", "ten_luong", "luong", "ten_nhom", "lan", "ky", "viec_cha")},
                "mat": mat, "ly_do_cho": w["ly_do"] if w["trang_thai"] in ("CHO_BO_SUNG", "BI_CHAN", "TRA_LAI", "CHO_DUYET") else "", "buoc": buoc,
                "viec_con": [{"ma": c["ma"], "viec": c["tieu_de"], "trang_thai": TT[c["trang_thai"]], "han_vn": x["han_vn"], "qua_han": x["mo"] and x["qua_han"]} for c in so.viec_con(w["ma"]) if self.duoc(c) for x in [bang.dong(so, c)]],
                "ban": [{"so": x["so"], "buoc": x["buoc"], "luc": x["luc"], "mo": bool(x["luu"]) and not mat, "ten": Path(x["tep"].replace("\\", "/")).name if not mat else "Tệp hạn chế, mở tại máy theo thư mục _M3"} for x in w["ban"]],
                "duyet": [{k: x[k] for k in ("buoc", "ban", "nguoi", "quyet_dinh", "bang_chung", "het_hieu_luc", "gia_lap")} for x in w["duyet"]],
                "lich_su": [{"luc": x["luc"], "mo_ta": x["mo_ta"] or TT[x["thanh"]]} for x in reversed(w["lich_su"])],
                "lan_chay": [self._lan_chay(r) for r in so.chay.values() if r["ma"] == w["ma"]], "nguon": sorted({x["ref"] for r in so.chay.values() if r["ma"] == w["ma"] for x in r["nguon"]}),
                "ban_giao": [{k: b[k] for k in ("handoff_id", "from_step", "to_step", "receiver", "ack_status", "bat_buoc", "ly_do")} for b in so.ban_giao.values() if b["ma"] == w["ma"]],
                "thao_tac": self.thao_tac_duoc(w)}

    def thao_tac_duoc(self, w: dict) -> list[str]:
        if not self.v.thu:
            return []
        ra = ["duyet", "tra-lai", "tu-choi"] if self.cua_toi(w) else []
        return ra + (["bo-sung"] if w["trang_thai"] == "CHO_BO_SUNG" and w["don_vi"] in DON_VI and self.q["chuc"] == "HCNS" else [])

    def cho_duyet(self) -> list[dict]:
        ra = []
        for d in self.tat_ca(goc=False):
            w = self.so.viec[d["ma"]]
            if d["tt"] != "CHO_DUYET":
                continue
            t = w["trinh"]
            b = next((x for x in w["ban"] if x["so"] == t["ban"]), None)
            ra.append({**{k: d[k] for k in ("ma", "viec", "ten_dv", "han_vn", "qua_han", "cua_toi", "viec_cha", "lan")}, "can_quyet": t["can_quyet"], "nguoi": t["nguoi"], "ban": t["ban"], "buoc": t["buoc"], "phuong_an": t["phuong_an"],
                       "anh_huong": t["anh_huong"], "luc": t["luc"], "can_cu": [f"Bước {m}: {x['ket_qua']}" + (f" ({x['bang_chung']})" if x["bang_chung"] else "") for m, x in w["buoc"].items() if x["tt"] == "XONG"],
                       "mat": w.get("mat") == "M3", "khac": self.khac_biet(w, b), "mo_ban": bool(b and b["luu"] and w.get("mat") != "M3"), "thao_tac": self.thao_tac_duoc(w)})
        return sorted(ra, key=lambda x: (not x["cua_toi"], x["luc"]))

    def khac_biet(self, w: dict, b: dict | None) -> dict:
        if w.get("mat") == "M3":
            return {"cau": "Hồ sơ hạn chế: so bản cũ và mới tại máy, không hiện nội dung ở đây", "dong": []}
        if not b:
            return {"cau": "Không kèm tệp", "dong": []}
        cu = [x for x in w["ban"] if x["buoc"] == b["buoc"] and x["so"] < b["so"]]
        if not cu:
            return {"cau": "Bản đầu tiên, chưa có bản trước để so", "dong": []}
        try:
            a, c = ([t for _, t in bien_tap.doc(self.v.goc / x["luu"])] for x in (cu[-1], b))
        except Exception:  # noqa: BLE001 - tệp dạng lạ thì nói rõ là chưa so được
            return {"cau": "Chưa so được tự động dạng tệp này. Mở hai bản để đối chiếu", "dong": []}
        ds = [x for x in difflib.unified_diff(a, c, lineterm="", n=0) if not x.startswith(("---", "+++", "@@"))]
        return {"cau": f"So bản {b['so']} với bản {cu[-1]['so']}: {sum(x[0] == '+' for x in ds)} đoạn mới, {sum(x[0] == '-' for x in ds)} đoạn bỏ", "dong": ds[:60]}

    def _lan_chay(self, r: dict) -> dict:
        giay = (datetime.fromisoformat(r["xong_luc"]) - datetime.fromisoformat(r["luc"])).total_seconds() if r["xong_luc"] else None
        cung = [x["run_id"] for x in self.so.chay.values() if x["khoa"] == r["khoa"]]
        return {"run_id": r["run_id"], "ma": r["ma"], "agent": r["agent"], "kieu": r["kieu"], "doi_tuong": r["doi_tuong"], "buoc": r["buoc"], "luc": r["luc"], "giay": giay, "kq": r["kq"], "loi_ma": r["loi_ma"], "cau_hoi": r["cau_hoi"],
                "lan_thu": cung.index(r["run_id"]) + 1, "da_xem": bool(r.get("da_xem")), "thu_lai": self.v.thu and self.q["thu_lai"] and r["kq"] == "LOI" and not r.get("da_xem") and cung[-1] == r["run_id"]}

    def tac_nhan(self) -> dict:
        if "tac-nhan" not in self.q["man_hinh"]:
            raise TuChoi(403, "Vai này không mở màn hình tác nhân và tự động hóa")
        rs = [self._lan_chay(r) for r in self.so.chay.values() if self.duoc(self.so.viec[r["ma"]])]
        tn = []
        for t in dm.tac_nhan().values():
            x = [r for r in rs if r["agent"] == t["ma"]]
            ok = [r for r in x if r["kq"] in dp.XONG]
            tn.append({"ma": t["ma"], "kieu": "Agent" if t["kieu"] == "AGENT" else "Hàm", "buoc": ", ".join(t["buoc"]), "dau_ra": t["dau_ra"], "trang_thai": "Sẵn sàng chạy thử" if t["trang_thai"] == "SAN_SANG" else "Chờ dữ liệu: " + t["cho"],
                       "chay": len(x), "loi": sum(r["kq"] == "LOI" for r in x), "cuoi_dat": ok[-1]["luc"] if ok else ""})
        return {"lan_chay": rs[::-1][:200], "tac_nhan": tn, "tu_dong": td.tinh_trang(self.so), "loi_tu_dong": [{k: e[k] for k in ("tac_vu", "ky", "tin", "luc", "lan_thu")} for e in td.loi_cho(self.so)],
                "tam_dung": td.tam_dung(self.so), "thu_lai": self.v.thu and self.q["thu_lai"], "bat_that": dm.che_do()["bat"] if dm.che_do()["chay_that"] else [],
                "bi_chan": [{k: x[k] for k in ("luc", "vai", "hanh", "ma", "ma_loi")} for x in doc_chan(self.v)[::-1][:50]]}

    def du_lieu(self) -> dict:
        nay, ra = self.v.ngay(), []
        for r in csv.DictReader((GOC / "nguon_chuan" / "van_de.csv").read_text(encoding="utf-8-sig").splitlines()):
            ra.append({"nguon": r["MA_NGUON"], "loai": LOAI_VD[r["LOAI"]], "mo_ta": r["MO_TA"], "anh_huong": r["ANH_HUONG"], "ai": r["NGUOI_XU_LY"], "ngay": ngay_vn(r["NGAY_GHI"])})
        co = {x["nguon"] for x in ra}
        for m, n in dm.nguon().items():
            han = int(n["HAN_DO_CU_NGAY"])
            if n["TINH_TRANG"] in ("CHUA_CO", "TRONG", "CHUA_DU") and m not in co:
                ra.append({"nguon": m, "loai": "Thiếu", "mo_ta": f"{n['MO_TA']}: {n['GHI_CHU'] or 'chưa có dữ liệu'}", "anh_huong": "Tác nhân dùng nguồn này chưa chạy với dữ liệu thật", "ai": n["CHU"], "ngay": ""})
            if han and n["CAP_NHAT"] and (nay - date.fromisoformat(n["CAP_NHAT"])).days > han:
                ra.append({"nguon": m, "loai": "Cũ", "mo_ta": f"Cập nhật {ngay_vn(n['CAP_NHAT'])}, giới hạn {han} ngày", "anh_huong": "Bộ thực thi từ chối dùng", "ai": n["CHU"], "ngay": ""})
        if "tac-nhan" in self.q["man_hinh"]:
            for x in doc_chan(self.v):
                if x["ma_loi"] in SAI_PV:
                    ra.append({"nguon": x["ma"] or "–", "loai": "Sai phạm vi", "mo_ta": f"Đã chặn lúc giao việc: {SAI_PV[x['ma_loi']].lower()}", "anh_huong": "Không có dữ liệu nào được dùng", "ai": "HCNS", "ngay": ngay_vn(x["luc"])})
        bc_ = [] if self.vai != "QL_HCNS" else sorted((p.relative_to(self.v.bao_cao).as_posix() for p in self.v.bao_cao.rglob("*.md")), reverse=True)[:60]  # báo cáo gộp cả ba đơn vị nên chỉ vai xem được cả ba mới mở
        return {"van_de": ra, "bao_cao": bc_, "chi_so": list(CHI_SO.values()), "nguon": bang.nguon_hom_nay(self.so)}

    def bao_cao(self, ten: str) -> str:
        if self.vai != "QL_HCNS":
            raise TuChoi(403, "Báo cáo gộp cả ba đơn vị, vai này không mở được")
        p = (self.v.bao_cao / ten).resolve()
        if not p.is_relative_to(self.v.bao_cao.resolve()) or p.suffix != ".md" or not p.is_file():
            raise TuChoi(404, "Không có báo cáo này")
        return p.read_text(encoding="utf-8")

    def ban(self, ma: str, so_ban: str) -> tuple[str, bytes]:
        w = self.viec(ma)
        b = next((x for x in w["ban"] if str(x["so"]) == so_ban), None)
        if not b or not b["luu"] or w.get("mat") == "M3":
            raise TuChoi(404, "Không có bản này trong phạm vi của vai đang xem")
        p = (self.v.goc / b["luu"]).resolve()
        if not p.is_relative_to(self.v.ho_so.resolve()) or not p.is_file():
            raise TuChoi(404, "Tệp không còn ở chỗ cũ")
        return p.name, p.read_bytes()

    def xuat(self, f: dict) -> bytes:
        s = io.StringIO()
        c = csv.writer(s)
        c.writerow(["Mã việc", "Việc", "Đơn vị", "Phụ trách", "Hạn", "Trạng thái", "Bước tiếp theo", "Chờ ai"])
        an = lambda x: "'" + x if str(x)[:1] in "=+-@" else x  # chặn công thức khi mở bằng Excel
        for d in self.loc(f):
            kin = d["mat"] == "M3"  # tệp xuất có thể đi xa: việc mật chỉ còn mã
            c.writerow([an(x) for x in (d["ma"], "Việc hạn chế" if kin else d["viec"], d["ten_dv"], d["phu_trach"], d["han_vn"], d["trang_thai"], "" if kin else d["tiep"], d["cho_ai"])])
        return ("\ufeff" + s.getvalue()).encode("utf-8")

    # ---------- thao tác, chỉ ở vùng thử ----------
    def lam(self, x: dict) -> str:
        if not self.v.thu:
            raise TuChoi(403, "Dữ liệu thật chỉ xem. Quyết định ghi qua phiên Claude Code, có bằng chứng")
        h, nguoi = x.get("hanh", ""), self.q["chuc"]
        if h in ("thu-lai", "thu-lai-tu-dong"):
            if not self.q["thu_lai"]:
                raise TuChoi(403, "Vai này không được cho thử lại")
            return self._thu_lai(x) if h == "thu-lai" else self._thu_lai_td(x)
        w = self.viec(x.get("ma", ""))
        if h not in ("duyet", "tra-lai", "tu-choi", "bo-sung"):
            raise TuChoi(400, "Thao tác không có trong danh sách")
        if h not in self.thao_tac_duoc(w):
            raise TuChoi(403, "Vai này không có quyền với bước đang chờ, hoặc việc đã đổi trạng thái")
        if not isinstance(x.get("lan"), int):
            raise TuChoi(400, "Thiếu lần cập nhật đang xem")
        ly, bc_ = str(x.get("ly_do", "")).strip()[:500], f"Bấm trên Dashboard thử lúc {self.v.bay_gio():%H:%M %d/%m/%Y}, vai {self.q['ten']}"
        if h == "duyet":
            self.so.duyet(w["ma"], nguoi, bc_, ly or "Đồng ý", ban=x.get("ban"), lan=x["lan"])
            return "Đã ghi duyệt giả lập"
        if not ly:
            raise TuChoi(400, "Cần ghi lý do" if h != "bo-sung" else "Cần ghi phần đã bổ sung và nơi xem")
        self.so._kiem_lan(w, x["lan"])
        if h == "tra-lai":
            if x.get("ban") != w["trinh"]["ban"]:
                raise TuChoi(409, "Bản đang trình đã đổi. Tải lại trang rồi quyết")
            self.so.tra_lai(w["ma"], nguoi, ly)
            return "Đã ghi trả lại để sửa, giả lập"
        if h == "tu-choi":
            self.so.tu_choi(w["ma"], nguoi, ly, bc_, x.get("ban"), x["lan"])
            return "Đã ghi từ chối, giả lập"
        self.so.bo_sung(w["ma"], ly)
        return "Đã ghi phần bổ sung, việc tiếp tục"

    def _thu_lai(self, x: dict) -> str:
        r = self.so.chay.get(str(x.get("run_id", "")))
        if not r or not self.duoc(self.so.viec[r["ma"]]):
            raise TuChoi(404, "Không có lần chạy này trong phạm vi của vai đang xem")
        dp.thu_lai(self.so, r["run_id"], self.q["chuc"], str(x.get("ly_do", "")).strip() or "Đã xem trên Dashboard, cho thử lại")
        if r["kieu"] == "HAM":
            m, _ = dp.chay_ham(self.so, r["ma"], r["agent"], r["doi_tuong"])
            return f"Đã chạy lại, lần mới {m['run_id']}: {'đạt' if m['kq'] == 'ok' else m['cau_hoi'] or m['loi_ma']}"
        return "Đã mở cho thử lại. Phiên điều phối sẽ đóng gói lần mới khi chạy tiếp việc này"

    def _thu_lai_td(self, x: dict) -> str:
        r = td.chay(self.so, str(x.get("tac_vu", "")), "TAY", self.q["chuc"])
        return f"{r['tac_vu']}: {r['tin']}"


def bc_chuan(s: str) -> str:
    from nen import chuan
    return chuan(s)


# ---------- máy chủ ----------
class MayChu(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, cong: int, v: Vung):
        super().__init__(("127.0.0.1", cong), YeuCau)
        self.v, self.phien, self.sai, self.khoa = v, {}, [], threading.Lock()


class YeuCau(BaseHTTPRequestHandler):
    server: MayChu
    server_version, sys_version = "HCNS", ""

    def log_message(self, *a):  # không ghi đường dẫn có mã việc ra màn hình
        pass

    def _tra(self, ma: int, than: bytes, kieu: str, **dau) -> None:
        self.send_response(ma)
        for k, x in {"Content-Type": kieu, "Content-Length": str(len(than)), "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff", "X-Frame-Options": "DENY", "Referrer-Policy": "no-referrer",
                     "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; script-src 'self'; connect-src 'self'; img-src data:; base-uri 'none'; form-action 'none'; frame-ancestors 'none'", **dau}.items():
            self.send_header(k.replace("_", "-"), x)
        self.end_headers()
        self.wfile.write(than)

    def _json(self, d, ma: int = 200, **dau) -> None:
        self._tra(ma, json.dumps(d, ensure_ascii=False, default=str).encode("utf-8"), "application/json; charset=utf-8", **dau)

    def _phien(self) -> dict | None:
        c = SimpleCookie(self.headers.get("Cookie", "")).get("hcns")
        p = self.server.phien.get(c.value) if c else None
        return p if p and time.time() - p["luc"] < 8 * 3600 else None

    def _chay(self, viec) -> None:
        cong = self.server.server_address[1]
        if self.headers.get("Host") not in (f"127.0.0.1:{cong}", f"localhost:{cong}"):
            return self._json({"loi": "Địa chỉ không hợp lệ"}, 421)
        try:
            viec()
        except TuChoi as e:
            if e.ma in (403, 404):
                p = self._phien()
                ghi_chan(self.server.v, "dashboard " + urlsplit(self.path).path.split("/")[-1][:30] if e.ma == 403 else "dashboard xem", "", f"HTTP_{e.ma}", p["vai"] if p else "")
            self._json({"loi": e.cau}, e.ma)
        except LoiHCNS as e:
            p, loi = self._phien(), str(e)
            ghi_chan(self.server.v, "dashboard thao tác", "", getattr(e, "ma", "") or ("VUOT_QUYEN" if loi.startswith("Vượt quyền") else "KHONG_HOP_LE"), p["vai"] if p else "")
            self._json({"loi": loi}, 409)
        except (BrokenPipeError, ConnectionError):
            pass
        except Exception as e:  # noqa: BLE001 - không đưa chi tiết lỗi ra trình duyệt
            print(f"Lỗi máy chủ: {type(e).__name__}: {e}", file=sys.stderr)
            self._json({"loi": "Máy chủ gặp lỗi, xem cửa sổ đang chạy Dashboard"}, 500)

    def do_GET(self):
        self._chay(self._get)

    def do_POST(self):
        self._chay(self._post)

    def _get(self) -> None:
        u = urlsplit(self.path)
        f = {k: x[0][:80] for k, x in parse_qs(u.query).items()}
        if u.path == "/":
            return self._tra(200, (O_DAY / "index.html").read_bytes(), "text/html; charset=utf-8")
        if u.path == "/app.js":
            return self._tra(200, (O_DAY / "app.js").read_bytes(), "text/javascript; charset=utf-8")
        v, p = self.server.v, self._phien()
        if u.path == "/api/toi":
            vai = [{"ma": m, "ten": q["ten"]} for m, q in QUYEN.items()] if v.thu else [{"ma": m, "ten": QUYEN[m]["ten"]} for m in (doc_json(_tep_khoa(v)) if _tep_khoa(v).exists() else {})]
            if not p:
                return self._json({"vai": None, "thu": v.thu, "chon": vai})
            q = QUYEN[p["vai"]]
            k = Kho(v, p["vai"])
            ds = k.tat_ca()
            loi = [n for n in bang.nguon_hom_nay(k.so) if n["tt"] != "DUOC"]
            return self._json({"vai": p["vai"], "ten": q["ten"], "thu": v.thu, "ma_chong_gia": p["csrf"], "man_hinh": q["man_hinh"], "pham_vi": [ten_don_vi(x) for x in q["don_vi"] if x in DON_VI], "xem_mat": q["xem_mat"],
                               "luc": v.bay_gio().isoformat(), "so_cap_nhat": k.so.sk[-1]["luc"] if k.so.sk else "", "nguon_loi": [f"{n['ten']}: {n['mo_ta']}" for n in loi], "chon": vai,
                               "loc": {"don_vi": [[m, ten_don_vi(m)] for m in q["don_vi"] if m in DON_VI or m == CHUNG], "phu_trach": sorted({d["phu_trach"] for d in ds}),
                                       "nhom": [[m, n["ten"]] for m, n in sorted(qt.nhom().items())], "tt": [["MO", "Đang mở"], *TT.items()], "ky_viec": sorted({d["ky"] for d in ds if d["ky"]})}})
        if not p:
            raise TuChoi(401, "Chưa chọn vai xem")
        k, m = Kho(v, p["vai"]), u.path.split("/")[1:]
        match m:
            case ["api", "hom-nay"]:
                return self._json(k.hom_nay(f))
            case ["api", "viec"]:
                return self._json({"viec": k.danh_sach(f)})
            case ["api", "viec", ma]:
                return self._json(k.chi_tiet(ma))
            case ["api", "cho-duyet"]:
                if "cho-duyet" not in k.q["man_hinh"]:
                    raise TuChoi(403, "Vai này không mở màn hình chờ duyệt")
                return self._json({"viec": k.cho_duyet()})
            case ["api", "tac-nhan"]:
                return self._json(k.tac_nhan())
            case ["api", "du-lieu"]:
                return self._json(k.du_lieu() | {"doi_soat": k.doi_soat(f)})
            case ["api", "bao-cao"]:
                return self._json({"chu": k.bao_cao(f.get("ten", ""))})
            case ["api", "xuat"]:
                return self._tra(200, k.xuat(f), "text/csv; charset=utf-8", Content_Disposition='attachment; filename="viec_hcns.csv"')
            case ["tep", ma, so_ban]:
                ten, than = k.ban(ma, so_ban)
                return self._tra(200, than, "application/octet-stream", Content_Disposition="attachment; filename*=UTF-8''" + __import__("urllib.parse").parse.quote(ten))
        raise TuChoi(404, "Không có đường dẫn này")

    def _post(self) -> None:
        dai = int(self.headers.get("Content-Length") or 0)
        if dai > 20_000 or "application/json" not in self.headers.get("Content-Type", ""):
            raise TuChoi(400, "Yêu cầu không hợp lệ")
        try:
            x = json.loads(self.rfile.read(dai) or b"{}")
        except json.JSONDecodeError:
            raise TuChoi(400, "Yêu cầu không hợp lệ") from None
        goc = self.headers.get("Origin")
        if goc and urlsplit(goc).netloc != self.headers.get("Host"):
            raise TuChoi(403, "Yêu cầu đến từ trang khác")
        if self.path == "/api/vao":
            return self._vao(x)
        p = self._phien()
        if not p:
            raise TuChoi(401, "Chưa chọn vai xem")
        if not hmac.compare_digest(self.headers.get("X-HCNS", ""), p["csrf"]):
            raise TuChoi(403, "Thiếu mã chống giả mạo yêu cầu")
        if self.path == "/api/ra":
            c = SimpleCookie(self.headers.get("Cookie", ""))["hcns"].value
            self.server.phien.pop(c, None)
            return self._json({"xong": True})
        if self.path == "/api/thao-tac":
            with self.server.khoa:
                return self._json({"tin": Kho(self.server.v, p["vai"]).lam(x)})
        raise TuChoi(404, "Không có đường dẫn này")

    def _vao(self, x: dict) -> None:
        v, vai = self.server.v, str(x.get("vai", ""))
        if vai not in QUYEN:
            raise TuChoi(400, "Vai không có trong danh sách")
        if not v.thu:
            nay = time.time()
            self.server.sai = [t for t in self.server.sai if nay - t < 300]
            if len(self.server.sai) >= 5:
                raise TuChoi(429, "Nhập sai nhiều lần. Chờ 5 phút rồi thử lại")
            k = (doc_json(_tep_khoa(v)) if _tep_khoa(v).exists() else {}).get(vai)
            if not k or not hmac.compare_digest(_bam(str(x.get("khoa", "")), bytes.fromhex(k["muoi"])), k["bam"]):
                self.server.sai.append(nay)
                raise TuChoi(403, "Vai hoặc khóa không đúng")
        c = secrets.token_urlsafe(32)
        self.server.phien[c] = {"vai": vai, "csrf": secrets.token_urlsafe(24), "luc": time.time()}
        self._json({"xong": True}, Set_Cookie=f"hcns={c}; HttpOnly; SameSite=Strict; Path=/")


def main() -> int:
    for f in (sys.stdout, sys.stderr):
        f.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser(description="Dashboard HCNS, chạy tại máy này")
    a.add_argument("--that", action="store_true", help="xem sổ thật, chỉ đọc, cần khóa vai")
    a.add_argument("--thu", default=VUNG_GIA, help="tên vùng thử")
    a.add_argument("--vung", help="thư mục vùng thử")
    a.add_argument("--cong", type=int, default=8765)
    a.add_argument("--dat-khoa", metavar="VAI", help="chị tự đặt khóa xem sổ thật cho một vai")
    a.add_argument("--tao-moi", action="store_true", help="dựng thêm một bộ dữ liệu giả mới")
    a.add_argument("--mo", action="store_true", help="tự mở trình duyệt")
    x = a.parse_args()
    if x.dat_khoa:
        print(dat_khoa(Vung(), x.dat_khoa))
        return 0
    v = Vung() if x.that else Vung(x.thu, x.vung)
    if x.that and not v.su_kien.exists():
        print("Sổ việc thật chưa có việc nào. Giao việc đầu tiên trong Claude Code rồi mở lại.")
        return 2
    if x.that and not _tep_khoa(v).exists():
        if not (x.mo and sys.stdin.isatty()):
            print("Chưa có khóa vai nên không mở dữ liệu thật. Đặt khóa bằng --dat-khoa QL_HCNS.")
            return 2
        print("Lần đầu mở sổ thật: chị tự đặt khóa cho vai Quản lý nhân sự. Hệ chỉ lưu bản mã hóa một chiều.")
        print(dat_khoa(v, "QL_HCNS"))
    if not x.that and not x.vung and (x.tao_moi or not v.su_kien.exists()):
        import du_lieu_gia
        v = du_lieu_gia.dung(x.thu, moi=x.tao_moi)
    try:
        s = MayChu(x.cong, v)
    except OSError:
        print(f"Cổng {x.cong} đang có chương trình khác dùng. Thêm --cong với số khác, ví dụ --cong {x.cong + 1}.")
        return 2
    print(f"Dashboard HCNS ({'SỔ THẬT, chỉ đọc' if x.that else 'dữ liệu giả, vùng ' + v.goc.name}): http://127.0.0.1:{x.cong}\nDừng: Ctrl+C.", flush=True)
    if x.mo:
        import webbrowser
        webbrowser.open(f"http://127.0.0.1:{x.cong}")
    try:
        s.serve_forever()
    except KeyboardInterrupt:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
