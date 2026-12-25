"""Đăng bài đã duyệt lên Page tuyển dụng. Nơi duy nhất được gửi bài ra Facebook.

Chữ gửi đi lấy từ bản lưu mà người có quyền đã duyệt; giờ đăng lấy từ chính câu cho phép đăng trong sổ. Không nhận chữ hay giờ từ tham số lệnh.
Mỗi lần gửi được ghi dấu trước khi gọi Facebook, nên mất mạng giữa chừng cũng không đăng hai lần.
"""
from __future__ import annotations

import ctypes
import importlib.util
import json
import re
import sys
import tomllib
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta
from functools import lru_cache
from pathlib import Path

import quy_trinh as qt
from nen import CONG_TY, GIO_VN, GOC, XUONG, Khoa, LoiHCNS, bam_chu, bam_tep, chuan, doc_json, ghi_nguyen_tu, nfc

CAU_HINH = GOC / "cau_hinh" / "dang_bai.toml"
TEP_KHOA = GOC / "van_hanh" / "_khoa" / "page.dat"
SKILL = XUONG / ".claude" / "skills" / "noi-dung-page-tuyen-dung-duc-phat"
DOT_TUYEN = XUONG / "_NOI_DUNG_PAGE_TUYEN_DUNG" / "DOT_TUYEN_DANG_MO.md"
BUOC = {"02A": ("B4", "B5", "B6", "B7"), "02F": ("B1", "B2", "B3", "B4")}  # soạn, duyệt nội dung, cho phép đăng, đăng
TRE = timedelta(hours=2)          # quá giờ đã duyệt hơn mức này thì xin giờ mới
SOM, XA = timedelta(minutes=15), timedelta(days=29)  # Facebook nhận hẹn giờ từ 10 phút đến 30 ngày; chừa lề hai đầu
TEN_TT = {"DANG_GUI": "chưa rõ kết quả", "DA_HEN": "đã hẹn giờ trên Facebook", "DA_DANG": "đã đăng", "LOI": "gửi lỗi", "DA_HUY": "đã hủy lịch"}


class ChuaRo(Exception):
    """Không biết Facebook đã nhận hay chưa."""


def cau_hinh() -> dict:
    return tomllib.loads(CAU_HINH.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _cong_cu_ra():
    sp = importlib.util.spec_from_file_location("kiem_ban_dang", SKILL / "scripts" / "kiem_ban_dang.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


# ---------- đọc bài ----------
def tach_bai(chu: str) -> list[dict]:
    ra = []
    for khoi in re.split(r"(?m)^(?=# )", nfc(chu)):
        if not khoi.startswith("# "):
            continue
        ten = khoi.splitlines()[0][2:].strip()
        dang = [v for _, v in _cong_cu_ra().tach_ban_dang(khoi) if v]
        phieu = {k.strip(): v.strip() for k, v in re.findall(r"(?m)^\|([^|\n]+)\|(.*)\|[ \t]*$", khoi.split("## Phiếu cho HR", 1)[-1])}
        ra.append({"ma": ten.split("|")[0].strip(), "ten": ten, "chu": dang[0] if len(dang) == 1 else "", "so_ban_dang": len(dang), "phieu": phieu})
    return ra


def doc_gio(quyet_dinh: str, ma: str) -> datetime | None:
    """'T1C lúc 19:30 ngày 02/01/2027' trong câu cho phép đăng."""
    m = re.search(rf"(?<![\w-]){re.escape(ma)}(?![\w-])\s*:?\s*(?:đăng\s+)?(?:lúc\s+)?(\d{{1,2}})(?::|h|g)(\d{{2}})\s*(?:,\s*)?(?:ngày\s+)?(\d{{1,2}})/(\d{{1,2}})/(\d{{4}})", nfc(quyet_dinh), re.I)
    if not m:
        return None
    try:
        return datetime(int(m[5]), int(m[4]), int(m[3]), int(m[1]), int(m[2]), tzinfo=GIO_VN)
    except ValueError:
        return None


def _bang_tuyen(so) -> list[dict]:
    p = so.v.goc / "DOT_TUYEN_DANG_MO.md"
    dong = [[o.strip() for o in x.strip().strip("|").split("|")] for x in nfc((p if so.v.thu and p.exists() else DOT_TUYEN).read_text(encoding="utf-8")).splitlines() if x.startswith("|")]
    return [dict(zip(dong[0], x)) for x in dong[2:]] if dong else []


def _loi_dot_tuyen(so, b: dict, ngay: date, han: int) -> list[str]:
    c = f" {chuan(b['chu'])} "
    khop = [r for r in _bang_tuyen(so) if chuan(r["Công ty"]) == chuan(b["phieu"].get("Đơn vị", "")) and f" {chuan(r['Vị trí']).removeprefix('nhan vien ')} " in c and f" {chuan(r['Nơi làm'])} " in c]
    if not khop:
        return ["không khớp vị trí nào trong danh sách vị trí đang tuyển"]
    loi = []
    for r in khop:
        o = f"{r['Vị trí']}, {r['Nơi làm']}"
        if r["Trạng thái"] != "ĐANG TUYỂN":
            loi.append(f"{o}: {r['Trạng thái'].lower()}")
            continue
        try:
            xn = datetime.strptime(r["Ngày xác nhận"], "%d/%m/%Y").date()
        except ValueError:
            loi.append(f"{o}: chưa ghi ngày xác nhận còn tuyển")
            continue
        if (ngay - xn).days > han:
            loi.append(f"{o}: xác nhận còn tuyển ngày {xn:%d/%m/%Y}, cách ngày đăng quá {han} ngày. Hỏi lại “còn tuyển không”")
        if m := re.search(r"\d{1,2}/\d{1,2}/\d{4}", r.get("Hạn nhận hồ sơ", "")):
            if datetime.strptime(m[0], "%d/%m/%Y").date() < ngay:
                loi.append(f"{o}: ngày đăng sau hạn nhận hồ sơ {m[0]}")
    return loi


def _loi_bai(so, w: dict, b: dict, ngay: date) -> list[str]:
    p, loi, nhom = b["phieu"], [], b["phieu"].get("Nhóm bài", "")
    if not b["chu"]:
        return ["không có bản đăng" if not b["so_ban_dang"] else "có nhiều bản đăng trong một bài, chưa rõ dùng bản nào"]
    if not re.match(r"[1-8]\b", nhom):
        loi.append("phiếu chưa ghi nhóm bài từ 1 đến 8")
    if not p.get("Trạng thái", "").startswith("Sẵn sàng trình duyệt"):
        loi.append(f"trạng thái ở phiếu là “{p.get('Trạng thái', 'trống')}”, chưa phải “Sẵn sàng trình duyệt”")
    if not re.match(r"(chưa có|không có|không cần)", p.get("Ảnh chính, ảnh phụ", ""), re.I):
        loi.append("bài có ảnh. Lệnh này mới đăng được bài chữ, bài có ảnh thì người đăng tự đăng")
    tuyen = nhom.startswith("1")
    loi += [f"công cụ rà: {x}" for x in _cong_cu_ra().ra_mot(b["chu"], not tuyen, nhom.startswith("8"))[0]]
    if tuyen:
        if w["luong"] != "02A":
            loi.append("tin tuyển phải đi quy trình “Mở đợt và đăng tin tuyển”, do Giám đốc (Máy) hoặc Tổng Giám đốc (Bao Bì) cho phép đăng")
        elif ("BAOBI" if "bao bi" in chuan(p.get("Đơn vị", "")) else "MAY") != CONG_TY.get(w["don_vi"]):
            loi.append("tin của công ty khác với công ty của việc này")
        loi += _loi_dot_tuyen(so, b, ngay, cau_hinh()["so_ngay_xac_nhan_tuyen"])
    return loi


# ---------- kế hoạch ----------
def _duyet_con(w: dict, buoc: str) -> dict | None:
    return next((d for d in reversed(w["duyet"]) if d["buoc"] == buoc and not d["het_hieu_luc"] and not d["quyet_dinh"].startswith("Từ chối")), None)


def ke_hoach(so, ma: str) -> tuple[dict, list[dict]]:
    """Các bài được phép đăng, kèm lý do nếu chưa gửi được. Chỉ đọc."""
    w = so.lay(ma)
    if w["luong"] not in BUOC:
        raise LoiHCNS(f"Việc {w['ma']} không thuộc quy trình đăng tin tuyển hay bài Page.")
    so._mo(w)
    soan, nd, cp, dang = BUOC[w["luong"]]
    n, c = _duyet_con(w, nd), _duyet_con(w, cp)
    if not n or not c:
        raise LoiHCNS(f"Việc {w['ma']} chưa đủ hai quyết định: {'đã' if n else 'chưa'} duyệt nội dung, {'đã' if c else 'chưa'} cho phép đăng. Chưa đăng.")
    if w["buoc"].get(dang, {}).get("tt") != "XONG":
        so._kiem_vao_buoc(w, dang)
    ban = next((x for x in w["ban"] if x["so"] == w["buoc"].get(soan, {}).get("ban")), None)
    if not ban or n["bam"] != ban["bam"] or c["bam"] != ban["bam"]:
        raise LoiHCNS("Bản được duyệt nội dung, bản được phép đăng và bản đã soạn không phải cùng một tệp. Trình lại đúng tệp bài ở cả hai bước.")
    p = so.v.goc / ban["luu"]
    if not ban["luu"] or not p.is_file() or bam_tep(p) != ban["bam"]:
        raise LoiHCNS("Bản lưu đã duyệt bị mất hoặc đã đổi. Chưa đăng.")
    nay, ghi, ra = so.v.bay_gio(), _doc_ghi(so), []
    tat = tach_bai(p.read_text(encoding="utf-8-sig"))
    if len({b["ma"] for b in tat}) != len(tat):
        raise LoiHCNS("Tệp có hai bài trùng mã. Sửa mã bài rồi trình lại.")
    for b in tat:
        luc = doc_gio(c["quyet_dinh"], b["ma"])
        if not luc:
            continue
        g = ghi.get(_khoa_bai(b))
        x = b | {"luc": luc, "ghi": g, "cach": "", "loi": []}
        if g and g["viec"] != w["ma"] and g["tt"] not in ("LOI", "DA_HUY"):
            x["loi"] = [f"bài đúng nguyên chữ này {TEN_TT[g['tt']]} ở việc {g['viec']}. Muốn đăng lại thì viết bản mới"]
        elif not g or g["tt"] in ("LOI", "DA_HUY"):
            x["loi"] = _loi_bai(so, w, b, luc.date())
            if g and g["tt"] == "DA_HUY" and g["huy_luc"] >= c["luc"]:
                x["loi"].append("lịch đăng đã bị hủy sau khi cho phép. Muốn đăng lại thì xin phép đăng mới")
            if nay - luc > TRE:
                x["loi"].append(f"đã quá giờ được duyệt ({luc:%H:%M %d/%m/%Y}). Xin giờ đăng mới")
            elif luc - nay > XA:
                x["loi"].append("còn hơn 29 ngày, Facebook chưa nhận hẹn. Chạy lại khi gần ngày")
            elif nay < luc < nay + SOM:
                x["loi"].append("còn dưới 15 phút, Facebook không nhận hẹn. Chạy lại khi tới giờ")
            else:
                x["cach"] = "NGAY" if luc <= nay else "HEN"
        ra.append(x)
    if not ra:
        raise LoiHCNS("Câu cho phép đăng chưa ghi giờ cho bài nào. Cần dạng: “T1C lúc 19:30 ngày 02/01/2027”. Mã bài trong tệp: " + ", ".join(b["ma"] for b in tat) + ".")
    return w, ra


# ---------- dấu gửi ----------
def _tep_ghi(so) -> Path:
    return so.v.ho_so / "dang_bai.json"


def _doc_ghi(so) -> dict:
    p = _tep_ghi(so)
    return doc_json(p) if p.exists() else {}


def _khoa_bai(b: dict) -> str:
    return bam_chu(" ".join(b["chu"].split()))[:24]  # theo chữ, nên cùng một bài nằm ở hai việc cũng chỉ đăng một lần


def _luu(so, khoa: str, moi: dict, chi_khi=None) -> dict:
    with Khoa(_tep_ghi(so)):
        d = _doc_ghi(so)
        if chi_khi and not chi_khi(d.get(khoa)):
            raise LoiHCNS("Phiên khác vừa xử lý bài này. Xem lại tình trạng rồi chạy tiếp.")
        d[khoa] = {**d.get(khoa, {}), **moi}
        ghi_nguyen_tu(_tep_ghi(so), json.dumps(d, ensure_ascii=False, indent=1))
        return d[khoa]


# ---------- Facebook ----------
class Facebook:
    """Graph API. Khóa Page đi trong đầu yêu cầu, không nằm trong đường dẫn, không in ra."""

    def __init__(self, khoa: str):
        self._khoa, self.ch = khoa, cau_hinh()
        tt = self.goi("GET", "me", {"fields": "id,name"})
        if nfc(tt.get("name", "")).strip() != nfc(self.ch["ten_page"]):
            raise LoiHCNS(f"Khóa đang dùng mở ra “{tt.get('name', 'không rõ')}”, không phải Page “{self.ch['ten_page']}”. Chưa gửi gì.")
        self.page = tt["id"]

    def goi(self, cach: str, duong: str, tham: dict) -> dict:
        dl = urllib.parse.urlencode(tham)
        u = f"https://graph.facebook.com/{self.ch['phien_ban_api']}/{duong}"
        yc = urllib.request.Request(u if cach == "POST" or not dl else f"{u}?{dl}", data=dl.encode() if cach == "POST" else None, method=cach, headers={"Authorization": f"Bearer {self._khoa}"})
        try:
            with urllib.request.urlopen(yc, timeout=40) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            try:
                loi = json.loads(e.read().decode("utf-8"))["error"]
            except Exception:  # noqa: BLE001
                loi = {}
            if e.code >= 500 or not loi or loi.get("code") in (1, 2):
                raise ChuaRo(f"Facebook lỗi {e.code}") from None
            raise LoiHCNS(f"Facebook từ chối (mã {loi.get('code')}): {str(loi.get('message', ''))[:300]}") from None
        except (OSError, ValueError) as e:
            raise ChuaRo(f"Không nhận được trả lời ({type(e).__name__})") from None

    def dang(self, chu: str, luc: datetime | None) -> str:
        t = {"message": chu} | ({"published": "false", "scheduled_publish_time": int(luc.timestamp())} if luc else {})
        i = self.goi("POST", f"{self.page}/feed", t).get("id")
        if not i:
            raise ChuaRo("Facebook không trả mã bài")
        return i

    def xem(self, i: str) -> dict:
        return self.goi("GET", i, {"fields": "id,message,is_published,permalink_url"})

    def gan_day(self) -> list[dict]:
        return [x for e in ("scheduled_posts", "feed") for x in self.goi("GET", f"{self.page}/{e}", {"fields": "id,message", "limit": 50})["data"]]

    def huy(self, i: str) -> None:
        self.goi("DELETE", i, {})


class FacebookThu:
    """Facebook giả cho vùng thử: ghi vào một tệp, bài hẹn tự thành đã đăng khi đồng hồ thử tới giờ."""

    def __init__(self, so):
        self.so, self.p = so, so.v.goc / "mo_phong" / "facebook.json"

    def _doc(self) -> dict:
        return doc_json(self.p) if self.p.exists() else {}

    def _ghi(self, d: dict) -> None:
        ghi_nguyen_tu(self.p, json.dumps(d, ensure_ascii=False, indent=1))

    def dang(self, chu, luc):
        d = self._doc()
        i = f"THU_{len(d) + 1}"
        self._ghi(d | {i: {"id": i, "message": chu, "luc": (luc or self.so.v.bay_gio()).isoformat()}})
        return i

    def xem(self, i):
        if i not in (d := self._doc()):
            raise LoiHCNS("Facebook từ chối: không có bài này")
        return d[i] | {"is_published": datetime.fromisoformat(d[i]["luc"]) <= self.so.v.bay_gio(), "permalink_url": f"https://facebook.example.test/{i}"}

    def gan_day(self):
        return list(self._doc().values())

    def huy(self, i):
        d = self._doc()
        d.pop(i, None)
        self._ghi(d)


def ket_noi(so):
    if so.v.thu:
        return FacebookThu(so)
    c = cau_hinh()
    if not (c["bat"] is True and c["nguoi_quyet"] and c["bang_chung"]):
        raise LoiHCNS("Đăng lên Page thật đang tắt. Chỉ bật khi chị nói rõ.")
    return Facebook(doc_khoa())


# ---------- khóa Page: chị tự nhập ở cửa sổ riêng, mã hóa theo tài khoản Windows ----------
class _Khoi(ctypes.Structure):
    _fields_ = [("n", ctypes.c_ulong), ("p", ctypes.POINTER(ctypes.c_char))]


def _dpapi(ham: str, dl: bytes) -> bytes:
    dem = ctypes.create_string_buffer(dl, len(dl))
    vao, ra = _Khoi(len(dl), ctypes.cast(dem, ctypes.POINTER(ctypes.c_char))), _Khoi()
    if not getattr(ctypes.windll.crypt32, ham)(ctypes.byref(vao), None, None, None, None, 1, ctypes.byref(ra)):
        raise LoiHCNS("Không mã hóa hoặc không mở được khóa Page trên tài khoản Windows này. Nhập lại khóa.")
    try:
        return ctypes.string_at(ra.p, ra.n)
    finally:
        ctypes.windll.kernel32.LocalFree(ctypes.cast(ra.p, ctypes.c_void_p))


def doc_khoa() -> str:
    if not TEP_KHOA.exists():
        raise LoiHCNS("Chưa có khóa Page. Chị bấm đúp tệp DAT_KHOA_PAGE.cmd trong _VAN_HANH_HCNS và tự dán khóa ở cửa sổ đó.")
    return _dpapi("CryptUnprotectData", TEP_KHOA.read_bytes()).decode()


def dat_khoa() -> int:
    import getpass
    if not sys.stdin.isatty():
        print("Khóa chỉ nhập được ở cửa sổ do chị mở.")
        return 2
    k = getpass.getpass("Dán khóa Page rồi bấm Enter (chữ không hiện ra): ").strip()
    try:
        Facebook(k)
    except (LoiHCNS, ChuaRo) as e:
        print(f"CHƯA LƯU: {e}")
        return 2
    TEP_KHOA.parent.mkdir(parents=True, exist_ok=True)
    TEP_KHOA.write_bytes(_dpapi("CryptProtectData", k.encode()))
    print(f"Đã lưu khóa của Page “{cau_hinh()['ten_page']}”, mã hóa theo tài khoản Windows này.")
    return 0


# ---------- ba thao tác ----------
def gui(so, ma: str, fb=None) -> tuple[dict, list[dict]]:
    w, ds = ke_hoach(so, ma)
    can = [b for b in ds if b["cach"] and not b["loi"]]
    if can:
        fb = fb or ket_noi(so)
    for b in can:
        k = _khoa_bai(b)
        b["ghi"] = _luu(so, k, {"tt": "DANG_GUI", "viec": w["ma"], "bai": b["ma"], "luc_dang": b["luc"].isoformat(), "gui_luc": so.v.bay_gio().isoformat(), "id": "", "link": "", "ghi_chu": ""},
                        lambda g: not g or g["tt"] in ("LOI", "DA_HUY"))
        try:
            i = fb.dang(b["chu"], b["luc"] if b["cach"] == "HEN" else None)
        except ChuaRo as e:
            b["ghi"] = _luu(so, k, {"ghi_chu": str(e)})
        except LoiHCNS as e:
            b["ghi"] = _luu(so, k, {"tt": "LOI", "ghi_chu": str(e)})
        else:
            b["ghi"] = _luu(so, k, {"tt": "DA_HEN", "id": i})  # chỉ coi là đã đăng sau khi mở lại thấy đúng bài
    return doi_chieu(so, ma, fb) if can else (w, ds)


def doi_chieu(so, ma: str, fb=None) -> tuple[dict, list[dict]]:
    """Mở lại từng bài trên Facebook, so chữ với bản đã duyệt. Đủ bài thì ghi xong bước đăng kèm liên kết."""
    w, ds = ke_hoach(so, ma)
    fb = fb or ket_noi(so)
    gon = lambda s: " ".join(nfc(s or "").split())  # noqa: E731
    for b in ds:
        g, k = b["ghi"], _khoa_bai(b)
        if not g or g["viec"] != w["ma"] or g["tt"] not in ("DANG_GUI", "DA_HEN"):
            continue
        try:
            if not g["id"]:
                if so.v.bay_gio() - datetime.fromisoformat(g["gui_luc"]) < timedelta(minutes=10):
                    continue
                i = next((x["id"] for x in fb.gan_day() if gon(x.get("message")) == gon(b["chu"])), "")
                g = _luu(so, k, {"tt": "DA_HEN", "id": i, "ghi_chu": ""} if i else {"tt": "LOI", "ghi_chu": "Facebook không có bài này. Gửi lại được"})
                b["ghi"] = g
                if not i:
                    continue
            x = fb.xem(g["id"])
            if gon(x.get("message")) != gon(b["chu"]):
                b["ghi"] = _luu(so, k, {"ghi_chu": "Chữ trên Facebook khác bản đã duyệt. Cần người mở bài xem"})
            elif x.get("is_published"):
                b["ghi"] = _luu(so, k, {"tt": "DA_DANG", "link": x.get("permalink_url") or f"https://www.facebook.com/{g['id']}", "ghi_chu": ""})
        except (ChuaRo, LoiHCNS) as e:
            b["ghi"] = _luu(so, k, {"ghi_chu": f"Chưa đối chiếu được: {e}"})
    dang = BUOC[w["luong"]][3]
    if all(b["ghi"] and b["ghi"]["viec"] == w["ma"] and b["ghi"]["tt"] == "DA_DANG" for b in ds) and w["buoc"].get(dang, {}).get("tt") != "XONG":
        so.xong_buoc(w["ma"], dang, "Đã đăng " + ", ".join(b["ma"] for b in ds), bang_chung="Đã mở lại bài trên Page, đúng bản duyệt: " + "; ".join(f"{b['ma']} {b['ghi']['link']}" for b in ds))
    return w, ds


def huy(so, ma: str, bai: str, fb=None) -> dict:
    """Bỏ lịch của bài đã hẹn mà chưa lên, ví dụ khi đóng tuyển. Bài đã lên Page thì người xử lý."""
    w = so.lay(ma)
    k, g = next(((k, g) for k, g in _doc_ghi(so).items() if g["viec"] == w["ma"] and g["bai"] == bai and g["tt"] == "DA_HEN"), ("", None))
    if not g:
        raise LoiHCNS(f"Bài {bai} của việc {w['ma']} không có lịch hẹn nào để hủy.")
    fb = fb or ket_noi(so)
    try:
        if fb.xem(g["id"]).get("is_published") is not False:
            raise LoiHCNS(f"Bài {bai} đã lên Page. Lệnh này không gỡ bài đã đăng; chị xem và quyết trên Page.")
        fb.huy(g["id"])
    except ChuaRo as e:
        raise LoiHCNS(f"Chưa chắc đã hủy được: {e}. Mở phần bài đã lên lịch của Page để xem.") from None
    return _luu(so, k, {"tt": "DA_HUY", "huy_luc": so.v.bay_gio().isoformat()})


def lenh(so, a) -> tuple[str, dict]:
    if sum(map(bool, (a.gui, a.doi_chieu, a.huy))) > 1:
        raise LoiHCNS("Mỗi lần chỉ chọn một việc: gửi, đối chiếu hoặc hủy lịch.")
    if a.huy:
        g = huy(so, a.ma, a.huy)
        return f"Đã hủy lịch đăng bài {g['bai']}.", {"bai": g}
    w, ds = (gui if a.gui else doi_chieu if a.doi_chieu else ke_hoach)(so, a.ma)
    ra = [f"Việc {w['ma']}: {len(ds)} bài được phép đăng." + (" Vùng thử, không gửi ra ngoài." if so.v.thu else "")]
    for b in ds:
        g = b["ghi"]
        tt = TEN_TT[g["tt"]] if g else "chưa gửi"
        ra.append(f"\n**{b['ten']}** – {b['luc']:%H:%M %d/%m/%Y}: {tt}" + (f" {g['link']}" if g and g["link"] else "") + (f". {g['ghi_chu']}" if g and g["ghi_chu"] else ""))
        ra += [f"- Chưa gửi được: {x}" for x in b["loi"]]
        if not (a.gui or a.doi_chieu) and b["cach"] and not b["loi"]:
            ra += [f"- Sẽ {'đăng ngay' if b['cach'] == 'NGAY' else 'hẹn giờ trên Facebook'}, đúng nguyên văn:", "", b["chu"]]
    return "\n".join(ra), {"bai": [{"ma": b["ma"], "luc": b["luc"].isoformat(), "tt": b["ghi"]["tt"] if b["ghi"] else "", "loi": b["loi"]} for b in ds]}


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(dat_khoa())
