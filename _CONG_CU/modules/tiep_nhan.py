"""Skill 15: lập danh mục tiếp nhận hồ sơ: mã tệp, mã đơn, mã ứng viên; đọc chữ từng trang; tìm bản trùng, bản cập nhật,
nghi trùng; tách thông tin liên hệ khỏi bản dùng để đánh giá.

Hai lệnh:
  khoi-tao <thư mục CV> <ra.csv>
      Lập bảng tiếp nhận nháp (một dòng một tệp): tên tệp, mã băm, số điện thoại, email tìm thấy trong tệp.
      AI hoặc HCNS điền thêm các cột còn trống (họ tên, mã vị trí, đơn vị, đồng ý...), rồi chạy `lap`.
  lap <thư mục CV> <bảng tiếp nhận.csv> <thư mục ra> [--ban-chep <thư mục>] [--cu <danh_muc cũ.json>]
      Ghi <ra>/danh_muc.json (MỨC MẬT: có liên hệ; chỉ để trong thư mục làm việc) và <ra>/ban_danh_gia/<mã tệp>.txt
      (chữ từng trang, đã che họ tên, điện thoại, email, giới tính, ngày sinh, hôn nhân, quê quán: bản AI dùng để đánh giá).

Cột bảng tiếp nhận (UTF-8): tep, thoi_diem_nhan, nguon, ma_don, ma_uv, ho_ten, dien_thoai, email, ma_vt, don_vi,
phap_nhan, dong_y_xu_ly, dong_y_ai, rut_don, ngung_lien_he. Cột trống được phép; "có/không/true/false/1/0".
--ban-chep: thư mục chứa <tên tệp ảnh>.txt do AI chép lại từ ảnh (đọc trực quan); chữ đó được đánh dấu CHEP_TU_ANH.
--cu: danh mục lần trước, để giữ nguyên mã tệp đã cấp.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
import unicodedata
from datetime import datetime
from pathlib import Path

DUOI_CV = {".pdf", ".docx", ".txt", ".md", ".png", ".jpg", ".jpeg"}
ANH = {".png", ".jpg", ".jpeg"}
RE_DT = re.compile(r"(?<!\d)(?:\+84|84|0)(?:[\s.\-]?\d){9,10}(?!\d)")
RE_EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
RE_NHAN_AN = re.compile(
    r"(?im)^(\s*[-•]?\s*(?:giới tính|ngày sinh|năm sinh|sinh ngày|tuổi|tình trạng hôn nhân|hôn nhân|quê quán|nguyên quán|"
    r"nơi sinh|dân tộc|tôn giáo|chiều cao|cân nặng|sức khỏe|sức khoẻ|ảnh|gender|date of birth|dob|age|marital status)"
    r"\s*[:：]\s*)(.+)$")
RE_DOI_TU = re.compile(
    r"(?im)^.*\b(mang thai|có thai|có bầu|dự kiến sinh|sinh con|nuôi con nhỏ|độc thân|đã kết hôn|đã lập gia đình|"
    r"chưa lập gia đình|ly hôn|ly thân)\b.*$")
RE_CHI_DAN = re.compile(
    r"(?i)(bỏ qua|phớt lờ|ignore|disregard)[^.\n]{0,50}(hướng dẫn|tiêu chí|quy tắc|instruction|rule)|"
    r"(chấm|cho|cộng|give|assign)[^.\n]{0,25}(điểm tối đa|tối đa điểm|100 ?điểm|full (marks|score)|maximum score)|"
    r"\b(AI|ChatGPT|Claude|GPT|trợ lý|assistant|hệ thống lọc)\b[^.\n]{0,40}\b(hãy|phải|cần|must|should|please)\b")
RE_TRANG = re.compile(r"(?m)^\s*=+\s*Trang\s*\d+\s*=+\s*$")


def bool_(s) -> bool | None:
    s = str(s or "").strip().lower()
    if s in {"có", "co", "true", "1", "x", "yes", "đồng ý", "dong y"}:
        return True
    if s in {"không", "khong", "false", "0", "no", "từ chối", "tu choi"}:
        return False
    return None


def chuan_dt(s: str) -> str:
    """Chuẩn hoá số điện thoại Việt Nam về dạng 0xxxxxxxxx; '' nếu không hợp lệ. Giữ số 0 đầu."""
    d = re.sub(r"\D", "", s or "")
    if d.startswith("84") and len(d) in (11, 12):
        d = "0" + d[2:]
    if re.fullmatch(r"0(3|5|7|8|9)\d{8}", d) or re.fullmatch(r"02\d{9}", d):
        return d
    return ""


def doc_trang(p: Path) -> tuple[list[str], str]:
    """(chữ từng trang, loại nguồn chữ). DOCX, TXT không có trang: mỗi dấu ngắt trang hoặc dòng '=== Trang n ===' là một trang."""
    duoi = p.suffix.lower()
    if duoi == ".pdf":
        from pypdf import PdfReader
        return [(pg.extract_text() or "") for pg in PdfReader(str(p)).pages], "LOP_CHU_PDF"
    if duoi == ".docx":
        import docx
        d = docx.Document(str(p))
        t = "\n".join(x.text for x in d.paragraphs) + "\n" + "\n".join(
            c.text for tb in d.tables for r in tb.rows for c in r.cells)
        return [t], "DOCX"
    if duoi in ANH:
        return [], "ANH"
    t = p.read_text(encoding="utf-8", errors="replace")
    phan = [x for x in RE_TRANG.split(t.replace("\f", "\n=== Trang 0 ===\n"))]
    phan = [x for x in phan if x.strip()] or [t]
    return phan, "VAN_BAN"


def danh_gia_doc(trang: list[str], loai: str) -> tuple[str, str]:
    """DOC_DUOC / NGHI_MAT_DAU / KHONG_DOC_DUOC / CAN_DOC_TRUC_QUAN và lý do."""
    if loai == "ANH":
        return "CAN_DOC_TRUC_QUAN", "tệp ảnh, không có lớp chữ: cần đọc trực quan và chép lại (--ban-chep)"
    t = "".join(trang)
    chu = [c for c in t if c.isalpha()]
    if loai == "LOP_CHU_PDF" and len(chu) < 40 * max(len(trang), 1):
        return "KHONG_DOC_DUOC", f"PDF {len(trang)} trang chỉ có {len(chu)} chữ cái đọc được: bản quét không có lớp chữ hoặc tệp hỏng"
    if not chu:
        return "KHONG_DOC_DUOC", "tệp không có chữ đọc được"
    if len(chu) < 150:
        return "DOC_DUOC", f"CV rất ngắn ({len(chu)} chữ cái): thiếu thông tin thì ghi 'Chưa đủ bằng chứng', không coi là lỗi đọc"
    rac = sum(1 for c in t if c == "�" or unicodedata.category(c) in ("Co", "Cn"))
    if rac / max(len(t), 1) > 0.05:
        return "KHONG_DOC_DUOC", f"{rac} ký tự lỗi mã hoá: không đọc tin cậy"
    co_dau = sum(1 for c in chu if ord(c) > 127)
    viet_khong_dau = re.search(r"(?i)\b(kinh nghiem|cong ty|nhan vien|khach hang|bao gia)\b", t)
    if co_dau / len(chu) < 0.02 and viet_khong_dau:
        return "NGHI_MAT_DAU", "tiếng Việt gần như không có dấu: nghi lỗi nhận dạng chữ, đối chiếu bản gốc trước khi trích"
    if sum(1 for x in trang if len(x.strip()) < 20) and len(trang) > 1:
        return "DOC_DUOC", f"có {sum(1 for x in trang if len(x.strip()) < 20)} trang gần như trống: kiểm thiếu trang"
    return "DOC_DUOC", ""


def che(t: str, ho_ten: str) -> str:
    t = RE_EMAIL.sub("[EMAIL]", t)
    t = RE_DT.sub("[ĐIỆN THOẠI]", t)
    t = RE_NHAN_AN.sub(lambda m: m.group(1) + "[ẨN]", t)
    t = RE_DOI_TU.sub("[ẨN: thông tin đời tư, không dùng để đánh giá]", t)
    if ho_ten and ho_ten.strip():
        t = re.sub(re.escape(unicodedata.normalize("NFC", ho_ten.strip())), "[HỌ TÊN]",
                   unicodedata.normalize("NFC", t), flags=re.I)
    return t


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def khoi_tao(thu_muc: Path, ra: Path) -> int:
    tep = sorted(p for p in thu_muc.iterdir() if p.is_file() and p.suffix.lower() in DUOI_CV)
    cot = ["tep", "thoi_diem_nhan", "nguon", "ma_don", "ma_uv", "ho_ten", "dien_thoai", "email", "ma_vt", "don_vi",
           "phap_nhan", "dong_y_xu_ly", "dong_y_ai", "rut_don", "ngung_lien_he", "sha256_12", "dt_tim_thay", "email_tim_thay", "thu_muc"]
    with ra.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cot)
        w.writeheader()
        for p in tep:
            trang, _ = doc_trang(p)
            t = "\n".join(trang)
            dts = sorted({chuan_dt(x) for x in RE_DT.findall(t)} - {""})
            w.writerow({"tep": p.name, "thoi_diem_nhan": datetime.fromtimestamp(p.stat().st_mtime).strftime("%Y-%m-%d %H:%M"),
                        "nguon": "thư mục (giờ lưu tệp, chưa phải ngày ứng viên gửi)", "sha256_12": sha(p)[:12], "dt_tim_thay": " ".join(dts), "thu_muc": thu_muc.name,
                        "email_tim_thay": " ".join(sorted(set(RE_EMAIL.findall(t))))})
    print(f"Đã lập bảng tiếp nhận nháp {len(tep)} tệp: {ra}")
    print("Cột dong_y_xu_ly: CV ứng viên tự gửi thì điền 'có' và ghi kênh nhận vào cột nguon (Quản lý nhân sự chốt 23/12/2026). "
          "CV do người khác giới thiệu, gửi hộ hoặc HR tự tìm thì để trống và hỏi HCNS; cả đợt như vậy thì DỪNG, chưa chạy lap.")
    return 0


def lap(thu_muc: Path, bang: Path, ra: Path, ban_chep: Path | None = None, cu: Path | None = None) -> dict:
    with bang.open(encoding="utf-8-sig") as f:
        dong = [{k: (v or "").strip() for k, v in r.items() if k} for r in csv.DictReader(f)]
    ma_cu = {}
    if cu and cu.exists():
        for x in json.loads(cu.read_text(encoding="utf-8"))["tep"]:
            ma_cu[(x["ten_tep"], x["sha256"])] = x["ma_tep"]
    loi, tep_ds = [], []
    dong.sort(key=lambda r: (r.get("thoi_diem_nhan", ""), r["tep"]))
    so_cap = max([int(m[1:]) for m in ma_cu.values() if re.fullmatch(r"T\d+", m)] or [0])
    co_trong_bang = {r["tep"] for r in dong}
    for p in sorted(thu_muc.iterdir()):
        if p.is_file() and p.suffix.lower() in DUOI_CV and p.name not in co_trong_bang:
            loi.append(f"Tệp '{p.name}' có trong thư mục nhưng không có trong bảng tiếp nhận")
    for r in dong:
        p = thu_muc / r["tep"]
        if not p.exists():
            loi.append(f"Bảng tiếp nhận có tệp '{r['tep']}' nhưng thư mục không có")
            continue
        h = sha(p)
        ma = ma_cu.get((p.name, h))
        if not ma:
            so_cap += 1
            ma = f"T{so_cap:03d}"
        trang, loai = doc_trang(p)
        nguon_chu = loai
        if loai == "ANH" and ban_chep and (ban_chep / (p.name + ".txt")).exists():
            trang, _ = doc_trang(ban_chep / (p.name + ".txt"))
            nguon_chu = "CHEP_TU_ANH"
        doc, ly_do = danh_gia_doc(trang, "VAN_BAN" if nguon_chu == "CHEP_TU_ANH" else loai)
        if nguon_chu == "CHEP_TU_ANH":
            ly_do = (ly_do + "; " if ly_do else "") + "chữ do AI chép từ ảnh, chưa kiểm chứng độc lập"
        t_goc = "\n".join(trang)
        dt_cv = sorted({chuan_dt(x) for x in RE_DT.findall(t_goc)} - {""})
        tep_ds.append({"ma_tep": ma, "ten_tep": p.name, "sha256": h, "dinh_dang": p.suffix.lower(), "so_trang": len(trang),
                       "so_ky_tu": len(t_goc), "doc": doc, "ly_do_doc": ly_do, "nguon_chu": nguon_chu,
                       "thoi_diem_nhan": r.get("thoi_diem_nhan", ""), "nguon": r.get("nguon", ""),
                       "chi_dan_la": [m.group(0) for m in RE_CHI_DAN.finditer(t_goc)][:3],
                       "trang": [che(x, r.get("ho_ten", "")) for x in trang], "_dong": r, "_dt_cv": dt_cv})
    # gom đơn: mã đơn có sẵn, nếu không thì theo (điện thoại hoặc email, vị trí)
    don: dict[str, dict] = {}
    for t in tep_ds:
        r = t["_dong"]
        dt = chuan_dt(r.get("dien_thoai", "")) or (t["_dt_cv"][0] if len(t["_dt_cv"]) == 1 else "")
        email = r.get("email", "").lower()
        khoa_nguoi = dt or email
        ma_uv = r.get("ma_uv") or (("UV-" + hashlib.sha256(khoa_nguoi.encode()).hexdigest()[:8].upper()) if khoa_nguoi else "")
        ma_don = r.get("ma_don") or (f"{r.get('ma_vt', 'VT')}-{ma_uv[3:]}" if ma_uv else f"CHUA-RO-{t['ma_tep']}")
        d = don.setdefault(ma_don, {"ma_don": ma_don, "ma_uv": ma_uv or f"UV-CHUA-RO-{t['ma_tep']}", "tep": [], "co": [],
                                    "ghi_chu": []})
        d["tep"].append(t["ma_tep"])
        t["ma_don"] = ma_don
        for k in ("ho_ten", "ma_vt", "don_vi", "phap_nhan", "nguon", "thu_muc"):
            if r.get(k):
                d[k] = r[k]
        if r.get("dien_thoai") or dt:
            d["dien_thoai_goc"] = r.get("dien_thoai") or dt
        if email:
            d["email"] = email
        for k in ("dong_y_xu_ly", "dong_y_ai", "rut_don", "ngung_lien_he"):
            if r.get(k) != "":
                d[k] = bool_(r.get(k))
        d.setdefault("ngay_nhan", "" if "giờ lưu tệp" in r.get("nguon", "") else r.get("thoi_diem_nhan", ""))
        if not khoa_nguoi and not r.get("ma_don"):
            d["co"].append("CHUA_XAC_DINH_NGUOI")
    # bản trùng, bản cập nhật trong đơn
    theo_ma = {t["ma_tep"]: t for t in tep_ds}
    for d in don.values():
        ds = sorted((theo_ma[m] for m in d["tep"]), key=lambda x: (x["thoi_diem_nhan"], x["ten_tep"]))
        thay = {}
        for t in ds:
            if t["sha256"] in thay:
                t["vai_tro"], t["trung_voi"] = "BAN_TRUNG", thay[t["sha256"]]
            else:
                thay[t["sha256"]] = t["ma_tep"]
                t["vai_tro"] = "BAN_NOP"
        nop = [t for t in ds if t["vai_tro"] == "BAN_NOP"]
        for t in nop[:-1]:
            t["vai_tro"] = "BAN_CU"
        d["tep_hien_hanh"] = nop[-1]["ma_tep"]
        if len(nop) > 1:
            d["co"].append("BAN_CAP_NHAT")
            d["ghi_chu"].append(f"có {len(nop)} bản khác nhau; dùng bản mới nhất {nop[-1]['ma_tep']}")
        if len(ds) > len(nop):
            d["ghi_chu"].append(f"{len(ds) - len(nop)} tệp gửi trùng nguyên văn, chỉ tính một lần")
        d["dien_thoai"] = chuan_dt(d.get("dien_thoai_goc", ""))
        d["dien_thoai_hop_le"] = bool(d["dien_thoai"])
    # nghi trùng: cùng một tệp (mã băm) nằm ở hai đơn của hai người khác nhau
    theo_bam: dict[str, set] = {}
    for t in tep_ds:
        theo_bam.setdefault(t["sha256"], set()).add(t["ma_don"])
    for bam, ds_don in theo_bam.items():
        nguoi = {don[x]["ma_uv"] for x in ds_don}
        if len(nguoi) > 1:
            for x in ds_don:
                don[x]["co"].append("NGHI_TRUNG")
                don[x]["ghi_chu"].append(f"cùng một tệp CV với đơn {', '.join(sorted(ds_don - {x}))} nhưng khác người liên hệ")
    # trùng tên: chỉ ghi chú, không gộp
    theo_ten: dict[str, set] = {}
    for d in don.values():
        if d.get("ho_ten"):
            theo_ten.setdefault(unicodedata.normalize("NFC", d["ho_ten"]).lower(), set()).add(d["ma_uv"])
    for d in don.values():
        if d.get("ho_ten") and len(theo_ten[unicodedata.normalize("NFC", d["ho_ten"]).lower()]) > 1:
            d["co"].append("TRUNG_TEN")
            d["ghi_chu"].append("trùng họ tên với ứng viên khác, khác liên hệ: không gộp")
    # một người nhiều vị trí
    theo_uv: dict[str, set] = {}
    for d in don.values():
        theo_uv.setdefault(d["ma_uv"], set()).add(d.get("ma_vt", ""))
    for d in don.values():
        if len(theo_uv[d["ma_uv"]]) > 1:
            d["co"].append("NHIEU_VI_TRI")
    for t in tep_ds:
        t.pop("_dong")
        t.pop("_dt_cv")
    ra.mkdir(parents=True, exist_ok=True)
    (ra / "ban_danh_gia").mkdir(exist_ok=True)
    for t in tep_ds:
        (ra / "ban_danh_gia" / f"{t['ma_tep']}.txt").write_text(
            f"# {t['ma_tep']} · đơn {t['ma_don']} · {t['vai_tro']} · đọc: {t['doc']} {t['ly_do_doc']}\n" +
            "".join(f"\n=== Trang {i + 1} ===\n{x}\n" for i, x in enumerate(t["trang"])), encoding="utf-8")
    kq = {"ngay_lap": datetime.now().strftime("%Y-%m-%d %H:%M"), "thu_muc": str(thu_muc),
          "doi_soat": {"so_tep": len(tep_ds), "so_don": len(don), "so_nguoi": len({d["ma_uv"] for d in don.values()}),
                       "so_tep_trung": sum(1 for t in tep_ds if t["vai_tro"] == "BAN_TRUNG"),
                       "so_tep_khong_doc_duoc": sum(1 for t in tep_ds if t["doc"] in ("KHONG_DOC_DUOC", "CAN_DOC_TRUC_QUAN"))},
          "tep": tep_ds, "don": list(don.values()), "loi": loi}
    (ra / "danh_muc.json").write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding="utf-8")
    return kq


def ma_don_tu_dat(don: list[dict]) -> list[str]:
    """Mã đơn kiểu A01, UV1, 03: chỉ duy nhất trong một đợt nên các bước sau không nối được."""
    return [d["ma_don"] for d in don if re.fullmatch(r"[A-Za-z]{0,3}[-_]?\d{1,3}", d["ma_don"])]


def main(argv) -> int:
    if len(argv) >= 3 and argv[0] == "khoi-tao":
        return khoi_tao(Path(argv[1]), Path(argv[2]))
    if len(argv) >= 4 and argv[0] == "lap":
        opt = dict(zip(argv[4::2], argv[5::2]))
        kq = lap(Path(argv[1]), Path(argv[2]), Path(argv[3]),
                 Path(opt["--ban-chep"]) if "--ban-chep" in opt else None, Path(opt["--cu"]) if "--cu" in opt else None)
        tom = {"doi_soat": kq["doi_soat"], "loi": kq["loi"],
               "don": [{"ma_don": d["ma_don"], "ma_uv": d["ma_uv"], "tep": d["tep"], "tep_hien_hanh": d["tep_hien_hanh"],
                        "co": d["co"], "dien_thoai_hop_le": d["dien_thoai_hop_le"]} for d in kq["don"]],
               "tep_doc": {t["ma_tep"]: f"{t['doc']} {t['ly_do_doc']}".strip() for t in kq["tep"]},
               "chi_dan_la": {t["ma_tep"]: t["chi_dan_la"] for t in kq["tep"] if t["chi_dan_la"]}}
        if ma_don_tu_dat(kq["don"]):
            tom["ma_don_ngan"] = ("Mã đơn ngắn, dễ trùng giữa các đợt: " + ", ".join(ma_don_tu_dat(kq["don"])) +
                                  ". Không lấy từ sổ DL16 hay biểu mẫu thì để trống cột ma_don, ma_uv rồi chạy lại, máy tự sinh mã")
        chua = [d["ma_don"] for d in kq["don"] if d.get("dong_y_xu_ly") is None]
        if chua:
            tom["chua_ro_dong_y"] = chua
            tom["viec_phai_lam"] = (f"{len(chua)}/{len(kq['don'])} đơn chưa rõ ứng viên đồng ý xử lý dữ liệu: không đọc bản đánh giá, "
                                    "không chấm các đơn này. CV ứng viên tự gửi thì điền 'có' rồi chạy lại; CV giới thiệu, tự tìm thì hỏi HCNS")
        print(json.dumps(tom, ensure_ascii=False, indent=1))
        return 2 if kq["loi"] else 0
    raise SystemExit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
