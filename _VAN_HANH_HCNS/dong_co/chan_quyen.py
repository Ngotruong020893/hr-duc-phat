"""Móc PreToolUse của tác nhân HCNS: chặn công cụ ngoài quyền trước khi chạy. Mã thoát 2 là chặn, lý do ghi ra stderr.

chan_quyen.py goi        tác nhân chuyên môn: chỉ Read, chỉ tệp GOI.md trong thư mục goi/<mã lần chạy>/ của hệ HCNS
chan_quyen.py dieu-phoi  điều phối: Bash chỉ chạy hcns.py và mã của Skill, mỗi lệnh nối thêm đều bị xét riêng; Write chỉ vào vùng dữ liệu HCNS, không vào sổ việc
chan_quyen.py viet-dang  Agent viết, đăng tin tuyển dụng: Bash chỉ chạy bốn lệnh hcns và công cụ rà bài; Write chỉ tạo bài mới trong _NOI_DUNG_PAGE_TUYEN_DUNG; web chỉ mở trang công ty và văn bản luật
"""
import json
import posixpath
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

GOC = Path(__file__).resolve().parents[1]
MA_CHAY = re.compile(r"(?:^|/)(?:_VAN_HANH_HCNS/dong_co/hcns|_SKILL_SRC/[\w-]+/scripts/\w+)\.py$")
VUNG_GHI = re.compile(r"(?:^|/)(?:van_hanh|vung_thu)(?:/|$)", re.I)  # nơi điều phối ghi được tệp, nên không được chạy mã ở đó
GHI_DUOC = {".md", ".txt", ".csv", ".json", ".html"}  # chỉ tệp chữ; không ghi được mã thì cũng không chạy được mã tự viết
GAN = re.compile(r"([A-Za-z_]\w*)=(.*)", re.S)
BIEN_CAM = re.compile(r"(?i)(?:.*PATH.*|PYTHON(?!IOENCODING$|UTF8$|DONTWRITEBYTECODE$).*|LD_.*|BASH.*|CLAUDE.*|ENV|IFS|SHELL.*|COMSPEC)")
CHI_XEM = {"ls", "cat", "head", "tail", "wc", "pwd", "cd", "echo", "grep", "cut", "true"}
DUONG_RA = ("--ra", "--bao-cao", "--nhat-ky", "--ket-qua", "--thu-muc", "--so")  # tham số mã Skill dùng làm nơi ghi, hoặc vừa đọc vừa ghi
NGOAC_NHON, DAI_DIEN = "\ue000", "\ue001"  # dấu { } và * ? [ ~ không nằm trong ngoặc: Bash sẽ khai triển thành chữ khác


def _toi(cho: str | None, tu: list[str]) -> str | None:
    """Thư mục đứng sau khi lệnh cd thành công. None: không đọc được."""
    t = tu[1].replace("\\", "/") if len(tu) == 2 else ""
    if not t or t[0] == "-" or NGOAC_NHON in t or DAI_DIEN in t:
        return None
    if m := re.match(r"/([a-zA-Z])(?:/|$)", t):
        t = f"{m[1]}:/" + t[3:]
    if not re.match(r"[A-Za-z]:/", t):
        if cho is None or t[0] == "/":
            return None
        t = posixpath.join(cho, t)
    return posixpath.normpath(t)


def _tach(lenh: str, cwd: str) -> list[tuple[str | None, list[str]]] | None:
    """Tách thành từng lệnh con (thư mục đang đứng, các chữ), theo dấu nối nằm ngoài ngoặc; thay biến đã gán chắc chắn trong chính lệnh đó.
    None: có thay thế lệnh, ghi ra tệp, ngoặc hở, biến chưa biết giá trị hoặc cách viết không đọc chắc chắn được."""
    ds, tu, co, ngoac, i, bien, noi = [], "", False, "", 0, {}, ""
    dang: list[str] = []
    vua: dict[str, str] = {}  # biến vừa gán trong chính lệnh con đang đọc
    lien, sach = False, True  # lien: đang ở giữa một chữ theo cách Bash cắt chữ, kể cả khi biến rỗng; sach: chữ này tới giờ chưa có ngoặc, biến, dấu \\
    gia = False  # đang ở phần giá trị của phép gán: Bash không cắt theo dấu cách
    chac, cho = True, cwd.replace("\\", "/")  # chac: lệnh con vừa rồi chắc chắn đã chạy và thành công
    la = False  # có chữ trông như phép gán mà Bash chạy như tên lệnh, hoặc export đứng sau phép gán: không đọc chắc được
    tuy = False  # cho chỉ đúng khi lệnh cd trước đó thành công, tức là còn trong chuỗi &&

    def het():
        nonlocal tu, co, lien, sach, gia, la
        if tu or co:
            if gia and dang[:1] != ["export"]:  # F=1 G=$F: Bash gán lần lượt, nên phép gán sau thấy giá trị vừa gán
                k, v = GAN.fullmatch(tu).groups()
                vua[k] = v
            if (tu == "export" and dang or GAN.fullmatch(tu) and not gia) and all(x == "export" or GAN.fullmatch(x) for x in dang):
                la = True
            dang.append(tu)
        tu, co, lien, sach, gia = "", False, False, True, False

    def het_lenh(sau: str):
        nonlocal dang, noi, chac, cho, tuy
        het()
        chay = (noi in ("", ";", "\n") or noi == "&&" and chac) and sau not in ("|", "|&", "&")
        noi_cu = noi
        gan = dang[1:] if dang[:1] == ["export"] else dang
        la_gan = bool(gan) and all(GAN.fullmatch(x) for x in gan)
        if la_gan:
            for x in gan:
                k, v = GAN.fullmatch(x).groups()
                if chay:
                    bien[k] = v
                else:
                    bien.pop(k, None)  # có thể không được gán: coi như chưa biết giá trị
        if dang:
            if tuy and noi != "&&":
                cho, tuy = None, False
            ds.append((cho, dang))
            noi, chac = sau, chay and la_gan
            if "cd" in dang[:1] or GAN.fullmatch(dang[0]) and "cd" in dang:
                cho = _toi(cho, dang) if dang[0] == "cd" and sau not in ("|", "|&", "&") and noi_cu not in ("||", "|", "|&") else None
                chac = chay and cho is not None and Path(cho).is_dir()
                tuy = not chac
        elif sau != "\n":
            noi = sau
        dang = []
        vua.clear()
    if "\r" in lenh or NGOAC_NHON in lenh or DAI_DIEN in lenh:
        return None
    lenh = re.sub(r"(?<!\S)(?:2>&1|[12]?>\s?/dev/null)(?=[\s;|&]|$)", " ", lenh.strip())
    while i < len(lenh):
        c = lenh[i]
        if ngoac != "'" and (c == "`" or lenh.startswith("$(", i)) or not ngoac and lenh.startswith(("$'", '$"'), i):
            return None
        if c == "#" and not ngoac and not lien:
            while i < len(lenh) and lenh[i] != "\n":
                i += 1
            continue
        if c == "\\" and ngoac != "'":
            if i + 1 == len(lenh):
                return None
            if lenh[i + 1] == "\n":  # Bash nối liền hai dòng, không chèn dấu cách
                i += 2
                continue
            lien, sach = True, False
            if not ngoac or lenh[i + 1] in '"\\$`':
                tu += lenh[i + 1]
                i += 2
                continue
        if ngoac or c not in " \t;|&\n":
            lien = True
        if c == "$" and ngoac != "'":
            sach = False
            if lenh.startswith("\\\n", i + 1):  # Bash nối dòng trước khi đọc tên biến
                return None
            if m := re.compile(r"\$(?:([A-Za-z_]\w*)|\{([A-Za-z_]\w*)\})").match(lenh, i):
                if m[1] and lenh.startswith("\\\n", m.end()):
                    return None
                if (gt := (gia and vua or {}).get(m[1] or m[2], bien.get(m[1] or m[2]))) is None:
                    return None
                if ngoac or gia:
                    tu += gt
                else:
                    for k, x in enumerate(re.split(r"[ \t\n]+", gt)):
                        if k:
                            het()
                        tu += re.sub(r"[*?\[]", DAI_DIEN, x)
                    lien, sach = True, False  # Bash cắt chữ trước khi thay biến, nên phần viết liền sau biến vẫn thuộc chữ này
                i = m.end()
                continue
            ke = lenh[i + 1:i + 2]
            if ke == "?":
                tu += "0"
                i += 2
                continue
            if ke and (ke.isalnum() or ke in "{@*#!-$_"):
                return None
        if ngoac:
            if c == ngoac:
                ngoac = ""
            else:
                tu += c
        elif c in "\"'":
            ngoac, co, sach = c, True, False
        elif c in "<>()":
            return None
        elif c in ";|&\n":
            dau = lenh[i:i + 2] if lenh[i:i + 2] in ("&&", "||", "|&") else c
            het_lenh(dau)
            i += len(dau)
            continue
        elif c in " \t":
            het()
        else:
            if c == "=" and not gia and re.fullmatch(r"[A-Za-z_]\w*", tu) and (dang == ["export"] or all(GAN.fullmatch(x) for x in dang) or dang[:1] == ["export"]):
                if not sach:  # tên biến nằm trong ngoặc hoặc ghép từ biến: Bash không coi là phép gán
                    return None
                gia = True
            tu += NGOAC_NHON if c in "{}" else DAI_DIEN if c in "*?[" or c == "~" and (not tu or tu[-1] in "=:") else c
        i += 1
    het_lenh("")
    return None if ngoac or la else ds


def _ghi_duoc(p: str) -> bool:
    """Tệp nằm trong vùng dữ liệu HCNS, trừ sổ việc, bản lưu đã duyệt, khóa Dashboard và gói đã giao cho tác nhân."""
    p = p.replace("\\", "/").lower()
    goc = GOC.as_posix().lower()
    phan = p[len(goc) + 1:].split("/")
    if not p.startswith(goc + "/") or phan[0] not in ("van_hanh", "vung_thu") or ":" in p[2:] or any(x != x.rstrip(" .") for x in phan):
        return False
    return not {"so_viec", "phien_ban"} & set(phan) and phan[-1] != "khoa_vai.json" and ("goi" not in phan or phan[-1] == "ket_qua.json")


def _tep_ra_duoc(tham: list[str], cho: str | None) -> bool:
    """Mã của Skill: đường dẫn nằm ngoài vùng dữ liệu chỉ được là tệp đầu vào, tức là tệp đầu tiên hoặc tệp đứng sau tham số không dùng để ghi."""
    truoc, dau = "", True
    for x in tham:
        co, gt = x.split("=", 1) if x.startswith("--") and "=" in x else (truoc, x)
        truoc = ""
        if x.startswith("-") and gt is x:
            truoc = x
            continue
        if not re.search(r"[/\\]|\.\w+$", gt) or re.fullmatch(r"[\d./]+", gt):
            continue
        vao = not any(r.startswith(co) for r in DUONG_RA) if co else dau
        dau = dau and bool(co)
        if not vao and not ((p := _toi(cho, ["cd", gt])) and _ghi_duoc(p)):
            return False
    return True


def _ma_chay(tu: list[str], cho: str | None) -> bool:
    """Đúng Python của dự án, đúng hcns.py hoặc mã của Skill, tính từ thư mục đang đứng."""
    if not re.fullmatch(r"(?:.*/)?(?:python3?|py)(?:\.exe)?", tu[0].replace("\\", "/"), re.I) or VUNG_GHI.search(tu[0].replace("\\", "/")):
        return False
    k = 1
    while k < len(tu) and (tu[k] in ("-B", "-u", "-I", "-Xutf8") or tu[k:k + 2] == ["-X", "utf8"]):
        k += 2 if tu[k] == "-X" else 1
    ma = tu[k].replace("\\", "/") if k < len(tu) else ""
    if not ma or ".." in ma or any(x in tu[0] + ma for x in (NGOAC_NHON, DAI_DIEN)):
        return False
    if not re.match(r"(?:[A-Za-z]:)?/", ma):
        if cho is None:
            return False
        ma = posixpath.normpath(posixpath.join(cho, ma))
    return bool(MA_CHAY.search(ma)) and not VUNG_GHI.search(ma) and (ma.endswith("/hcns.py") or _tep_ra_duoc(tu[k + 1:], cho))


def _lenh_duoc(tu: list[str], cho: str | None) -> bool:
    if tu[0] == "export":
        return len(tu) > 1 and all((m := GAN.fullmatch(x)) and not BIEN_CAM.fullmatch(m[1]) for x in tu[1:])
    while tu and (m := GAN.fullmatch(tu[0])):
        if BIEN_CAM.fullmatch(m[1]):
            return False
        tu = tu[1:]
    if not tu or tu[0] in CHI_XEM or tu == ["env"]:
        return True
    la = "".join(tu)
    if tu[0] == "date":
        return all(x.startswith("+") or x in ("-u", "-I", "-R", "-Iseconds", "-Iminutes") for x in tu[1:])
    if tu[0] == "find":
        return NGOAC_NHON not in la and not any(x.startswith(("-exec", "-ok", "-delete", "-fprint", "-fls")) for x in tu)
    if tu[0] == "sed":
        return NGOAC_NHON not in la and DAI_DIEN not in la and len(tu) > 2 and tu[1] == "-n" and bool(re.fullmatch(r"\d+(?:,(?:\d+|\$))?p", tu[2])) and not any(x.startswith("-") for x in tu[3:])
    if tu[0] == "sort":
        return NGOAC_NHON not in la and DAI_DIEN not in la and all(re.fullmatch(r"-[bdfghiMnrsuVz]*(?:[kt].*)?", x) for x in tu[1:] if x.startswith("-"))
    return _ma_chay(tu, cho)


LENH_VIET_DANG = {"viec", "xem-luong", "bien-tap", "dang-bai"}  # không có trinh, duyet, buoc-xong: Agent không tự ghi quyết định
RA_BAI = ".claude/skills/noi-dung-page-tuyen-dung-duc-phat/scripts/kiem_ban_dang.py"
TRANG_DUOC = ("baobiducphat.com", "ducphatvn.vn", "vbpl.vn", "chinhphu.vn")


def _viet_dang(cc: str, vao: dict, cwd: str) -> str:
    xuong = GOC.parent
    if cc == "Bash":
        ds = _tach(vao.get("command", ""), cwd)
        py = (xuong / "_CONG_CU/.venv/Scripts/python.exe").resolve()
        for cho, tu in ds or [(None, [])]:
            if cho is None or len(tu) < 3 or any(NGOAC_NHON in x or DAI_DIEN in x for x in tu):
                return "Agent này chỉ chạy lệnh hcns được giao và công cụ rà bài"
            if tu[1] == "-B":
                tu = [tu[0], *tu[2:]]
            ma = (Path(cho) / tu[1]).resolve()
            if (Path(cho) / tu[0]).resolve() != py or not (ma == GOC / "dong_co/hcns.py" and tu[2] in LENH_VIET_DANG or ma == (xuong / RA_BAI).resolve()):
                return "Agent này chỉ chạy lệnh hcns được giao (viec, xem-luong, bien-tap, dang-bai) và công cụ rà bài, bằng Python của dự án"
        return ""
    if cc == "Write":
        p = Path(vao.get("file_path") or "").resolve()
        if p.parent != (xuong / "_NOI_DUNG_PAGE_TUYEN_DUNG").resolve() or p.suffix.lower() != ".md" or ":" in p.name:
            return "Agent này chỉ ghi tệp bài .md trong _NOI_DUNG_PAGE_TUYEN_DUNG"
        return "Tệp đã có. Tạo tệp mới, thêm phiên bản hoặc ngày vào tên" if p.exists() else ""
    if cc == "WebFetch":
        u = urlsplit(vao.get("url") or "")
        if u.scheme != "https" or u.query or not any(u.hostname == x or (u.hostname or "").endswith("." + x) for x in TRANG_DUOC):
            return "Agent này chỉ mở trang công ty, vbpl.vn và chinhphu.vn, đường dẫn không kèm tham số"
        return ""
    return f"Agent này không được dùng {cc}"


def xet(che_do: str, d: dict) -> str:
    """Trả lý do chặn; rỗng là cho qua."""
    cc, vao = d.get("tool_name", ""), d.get("tool_input") or {}
    if che_do == "viet-dang":
        return _viet_dang(cc, vao, d.get("cwd") or str(GOC.parent))
    if che_do == "goi":
        if cc != "Read":
            return f"Tác nhân này chỉ được đọc gói việc, không được dùng {cc}"
        p = Path(vao.get("file_path") or "")
        if not p.is_absolute():
            p = Path(d.get("cwd") or ".") / p
        p = p.resolve()
        if not p.is_relative_to(GOC) or p.name != "GOI.md" or p.parent.parent.name != "goi":
            return "Chỉ được đọc tệp GOI.md của lần chạy được giao"
        return ""
    if cc == "Bash":
        lenh = vao.get("command", "")
        ds = _tach(lenh, d.get("cwd") or str(GOC.parent))
        if not ds or not all(_lenh_duoc(x, cho) for cho, x in ds):
            return "Điều phối chỉ chạy hcns.py và mã của Skill, không nối thêm lệnh khác, không ghi ra tệp"
        ds = [x for _, x in ds]
        chay = any(re.search(r"\.py$", y) for x in ds for y in x)
        if "su_kien.jsonl" in lenh or chay and any(x[0] == "cd" and (".." in " ".join(x) or VUNG_GHI.search(" ".join(x[1:]).replace("\\", "/"))) for x in ds):
            return "Lệnh có phần không được phép với vai điều phối"
        return ""
    if cc == "Write":
        p = Path(vao.get("file_path") or "").resolve()
        if not _ghi_duoc(p.as_posix()):
            return "Điều phối chỉ ghi bản nháp trong vùng dữ liệu HCNS, không ghi vào sổ việc, bản lưu đã duyệt, khóa Dashboard, mã hay cấu hình"
        if p.suffix.lower() not in GHI_DUOC or ":" in p.name:
            return "Điều phối chỉ ghi tệp chữ (.md, .txt, .csv, .json, .html), không ghi tệp mã"
    return ""


if __name__ == "__main__":
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        vao_ = json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}")
        ly_do = xet(sys.argv[1], vao_)
        if sys.argv[1] == "goi" and not ly_do:
            import chung_nhan
            chung_nhan.ghi_doc(vao_)
        if sys.argv[1] == "viet-dang" and not ly_do and vao_.get("tool_name") == "Write":  # để lại dấu: đúng Agent này viết tệp bài
            from datetime import datetime

            import ket_noi
            ket_noi.ghi_dau_rieng("viet-dang-tin-tuyen-dung", Path(vao_["tool_input"]["file_path"]).resolve(), str(vao_.get("agent_id") or vao_.get("session_id") or ""), str(vao_.get("session_id") or "")[:8], datetime.now().isoformat(timespec="seconds"))
    except Exception as e:  # noqa: BLE001 - không đọc được yêu cầu thì chặn, không cho qua
        ly_do = f"Không đọc được yêu cầu dùng công cụ ({type(e).__name__})"
    if ly_do:
        print(f"CHẶN: {ly_do}.", file=sys.stderr)
        raise SystemExit(2)
