"""Nối luồng tuyển dụng với Skill lọc CV: quét tệp mới theo mốc, dựng bốn bảng theo mã lượt, mở tiếp nhận khi có xác nhận.

Không chấm CV ở đây. Việc đọc, đối chiếu, kiểm câu trích là của Skill hr-sang-loc-ung-vien và hai Skill loc-cv-….
Tên tệp CV thường chứa họ tên nên chỉ nằm trong _M3/; mọi bảng chung dùng mã tệp, mã lượt.
"""
from __future__ import annotations

import io
import json
import re
from pathlib import Path

from nen import LoiHCNS, bam_tep, chuan, doc_json, ghi_nguyen_tu, in_ngang, ngay_vn, tim_rieng
from so import So

DUOI = {".pdf", ".docx", ".doc", ".txt", ".jpg", ".jpeg", ".png"}
BO_QUA = {".gdoc", ".gsheet", ".tmp", ".ini", ".lnk"}


def _thu_muc(so: So, dot: str) -> Path:
    if not re.fullmatch(r"[A-Za-z0-9][\w-]{2,60}", dot or ""):
        raise LoiHCNS("Mã đợt chỉ gồm chữ không dấu, số, gạch nối. Ví dụ DOT-202701-VT32-BAOBI.")
    return so.v.tuyen_dung / dot


def _doc_thu(p: Path) -> str:
    """Trả '' nếu mở được, ngược lại là lý do."""
    if p.stat().st_size == 0:
        return "tệp trống"
    d = p.suffix.lower()
    try:
        if d == ".pdf":
            from pypdf import PdfReader
            r = PdfReader(str(p))
            if r.is_encrypted and not r.decrypt(""):
                return "tệp có mật khẩu"
            len(r.pages)
        elif d == ".docx":
            import docx
            docx.Document(str(p))
        elif d == ".doc":
            return "định dạng Word cũ, cần lưu lại thành .docx hoặc PDF"
        elif d == ".txt":
            p.read_text(encoding="utf-8-sig")
        elif p.read_bytes()[:3] not in (b"\xff\xd8\xff", b"\x89PN"):
            return "tệp ảnh hỏng"
    except Exception as e:  # noqa: BLE001 - tệp do người ngoài gửi, lỗi kiểu nào cũng là chưa đọc được
        return f"tệp hỏng hoặc sai định dạng ({type(e).__name__})"
    return ""


def _la_anh(p: Path) -> bool:
    """Tệp mở được nhưng không có chữ: bản quét hoặc ảnh, phải đọc bằng mắt."""
    if p.suffix.lower() in (".jpg", ".jpeg", ".png"):
        return True
    if p.suffix.lower() != ".pdf":
        return False
    from pypdf import PdfReader
    try:
        return sum(len((t.extract_text() or "").strip()) for t in PdfReader(str(p)).pages[:5]) < 30
    except Exception:  # noqa: BLE001 - không trích được chữ thì coi như bản quét, vẫn để người đọc
        return True


def quet(so: So, dot: str, thu_muc: str, toan_kho: bool = False) -> dict:
    """So thư mục CV với mốc lần trước. Tệp chưa xử lý xong được nhắc lại ở lần sau, kể cả khi phiên bị ngắt."""
    g, tm = _thu_muc(so, dot), Path(thu_muc)
    if not tm.is_dir():
        raise LoiHCNS(f"Không mở được thư mục CV “{thu_muc}”. Phạm vi này chưa kiểm tra; không kết luận là không có CV mới.")
    pm = g / "_M3" / "moc_cv.json"
    moc = doc_json(pm) if pm.exists() else {"tep": {}, "lan": []}
    lan_dau, luc = not moc["lan"], so.v.bay_gio().isoformat()
    cu, thay = moc["tep"], {}
    theo_bam: dict[str, str] = {}
    for k, x in cu.items():
        theo_bam.setdefault(x["bam"], k)
    ra = {k: [] for k in ("co_san", "moi", "sua", "trung", "doi_ten", "khong_doi", "chua_doc", "bo_qua")}
    so_ma = max([int(x["ma"][1:]) for x in cu.values()] or [0])
    co = {}
    for p in sorted(x for x in tm.rglob("*") if x.is_file()):
        if p.suffix.lower() in BO_QUA or p.name.startswith(("~$", ".")):
            ra["bo_qua"].append(p.name)
            continue
        co[p.relative_to(tm).as_posix()] = (p, bam_tep(p))
    for k, (p, bam) in co.items():
        x = cu.get(k)
        loi = "định dạng chưa hỗ trợ" if p.suffix.lower() not in DUOI else ""
        if x and x["bam"] == bam:
            thay[k] = x
            loi = loi or (_doc_thu(p) if x["loi"] else "")
            x["loi"] = loi
            ra["chua_doc" if loi else "khong_doi"].append(x["ma"])
            continue
        loi = loi or _doc_thu(p)
        goc = theo_bam.get(bam)
        if goc and goc not in co and not x and cu[goc]["ma"] not in {t["ma"] for t in thay.values()}:  # cùng nội dung, tên cũ không còn: đổi tên
            thay[k] = {**cu[goc], "ten_cu": goc}
            ra["chua_doc" if loi else "doi_ten"].append(thay[k]["ma"])
            continue
        so_ma += 1
        ma = f"F{so_ma:04d}"
        n = {"ma": ma, "bam": bam, "luc": luc, "loi": loi, "xu_ly": "CHO", "thay_cho": x["ma"] if x else "", "anh": not loi and _la_anh(p)}
        if loi:
            nhom = "chua_doc"
        elif goc or bam in {t["bam"] for t in thay.values()}:
            nhom, n["xu_ly"] = "trung", "TRUNG"
            n["trung_voi"] = cu[goc]["ma"] if goc else next(t["ma"] for t in thay.values() if t["bam"] == bam)
        else:
            nhom = "sua" if x else ("co_san" if lan_dau else "moi")
        thay[k] = n
        ra[nhom].append(ma)
    # bản trùng mà bản gốc không còn trong thư mục thì lên làm bản chính, giữ tình trạng xử lý của bản gốc
    chinh, theo_ma = {x["bam"] for x in thay.values() if x["xu_ly"] != "TRUNG"}, {x["ma"]: x for x in cu.values()}
    for x in thay.values():
        if x["xu_ly"] == "TRUNG" and x["bam"] not in chinh:
            x["xu_ly"] = theo_ma.get(x["trung_voi"], {}).get("xu_ly", "CHO")
            chinh.add(x["bam"])
    mat = [x["ma"] for k, x in cu.items() if k not in co and x["ma"] not in {t["ma"] for t in thay.values()}]
    if toan_kho:
        for x in thay.values():
            if x["xu_ly"] == "XONG":
                x["xu_ly"] = "CHO"
    cho = [x["ma"] for x in thay.values() if x["xu_ly"] == "CHO" and not x["loi"]]
    vua = set(ra["co_san"] + ra["moi"] + ra["sua"])
    kq = {"dot": dot, "luc": luc, "lan_dau": lan_dau, "toan_kho": toan_kho, "tong_tep": len(co), **{k: v for k, v in ra.items() if k != "bo_qua"},
          "khong_phai_cv": len(ra["bo_qua"]), "khong_con_thay": mat, "can_xu_ly": cho, "ton_lan_truoc": [m for m in cho if m not in vua]}
    if sum(len(ra[k]) for k in ("co_san", "moi", "sua", "trung", "doi_ten", "khong_doi", "chua_doc")) != len(co):
        raise LoiHCNS("Đối soát số tệp không khớp, chưa lưu mốc.")
    moc["tep"] = thay
    moc["lan"].append({k: (len(v) if isinstance(v, list) else v) for k, v in kq.items()})
    ghi_nguyen_tu(pm, json.dumps(moc, ensure_ascii=False, indent=1))
    ds = {x["ma"]: k for k, x in thay.items() if x["ma"] in cho}
    ghi_nguyen_tu(g / "_M3" / "tep_can_xu_ly.csv", "ma_tep,tep\n" + "".join(f'{m},"{k}"\n' for m, k in sorted(ds.items())))
    ghi_nguyen_tu(g / "KET_QUA_QUET.md", quet_md(kq, thay))
    return kq


def quet_md(k: dict, tep: dict) -> str:
    ten = {"co_san": "Có sẵn trước khi đặt mốc", "moi": "Mới", "sua": "Đã sửa nội dung", "trung": "Trùng nội dung", "doi_ten": "Chỉ đổi tên",
           "khong_doi": "Không đổi", "chua_doc": "Chưa đọc được"}
    ra = [f"# Quét CV đợt {k['dot']}", f"\nLúc {k['luc'][11:16]} ngày {ngay_vn(k['luc'])}. " + ("Chế độ: rà toàn bộ kho." if k["toan_kho"] else "Chế độ: tìm CV mới.")]
    if k["lan_dau"]:
        ra.append("\n**Lần quét đầu tiên của đợt.** Em lập danh mục các tệp đang có và đặt mốc đối soát. Các tệp này không được tính là CV mới trong hôm nay.")
    elif not (k["moi"] or k["sua"]):
        ra.append("\n**Không có CV mới hoặc CV vừa sửa** so với lần quét trước.")
    ra += ["\n| Nhóm | Số tệp |", "|---|---|", *[f"| {t} | {len(k[m])} |" for m, t in ten.items() if k[m] or m in ("moi", "chua_doc")], f"| **Tổng** | **{k['tong_tep']}** |",
           f"\nCần xử lý: {len(k['can_xu_ly'])} tệp" + (f", trong đó {len(k['ton_lan_truoc'])} tệp còn lại từ lần trước." if k["ton_lan_truoc"] else ".")]
    loi = [x for x in tep.values() if x["loi"]]
    if loi:
        ra += ["\n## Tệp chưa đọc được", *[f"- {x['ma']}: {x['loi']}" for x in loi]]
    if anh := [x["ma"] for x in tep.values() if x.get("anh") and x["xu_ly"] == "CHO"]:
        ra.append(f"\nTrong các tệp cần xử lý có {len(anh)} tệp là bản quét hoặc ảnh, không có chữ để máy đọc: {', '.join(anh)}. Phải đọc bằng mắt; mờ hoặc trắng thì xin lại tệp.")
    if k["khong_con_thay"]:
        ra.append(f"\nCó {len(k['khong_con_thay'])} tệp ở lần trước nay không còn trong thư mục: {', '.join(k['khong_con_thay'])}.")
    if k["khong_phai_cv"]:
        ra.append(f"\nBỏ qua {k['khong_phai_cv']} tệp hệ thống hoặc lối tắt, không phải CV.")
    ra.append("\nTên tệp gốc nằm trong thư mục hạn chế `_M3`, không đưa vào bảng chung.")
    return "\n".join(ra) + "\n"


# ---------- bốn bảng ----------
TT_LUOT = {"DU_DIEU_KIEN_GOI": "Đề xuất sơ vấn", "CHO_BO_SUNG": "Chưa đủ thông tin", "CAN_RA_SOAT": "Cần rà soát", "LOI_DOC": "Chưa đọc được",
           "CHO_DIEU_KIEN": "Chờ điều kiện", "DUNG_LIEN_HE": "Dừng liên hệ"}
KQ_TC = {"Đạt": "Đáp ứng", "Có bằng chứng chưa đạt": "Không đáp ứng", "Chưa đủ bằng chứng": "Chưa đủ thông tin", "Mâu thuẫn": "Mâu thuẫn, cần xác minh"}
MUC = {"BAT_BUOC": "Bắt buộc", "UU_TIEN": "Ưu tiên", "XAC_MINH": "Cần xác minh"}
TIEP = {"CHO_BO_SUNG": ("Hỏi bổ sung rồi đối chiếu lại", "HCNS"), "CAN_RA_SOAT": ("Đọc lại hồ sơ và quyết định", "HCNS"),
        "LOI_DOC": ("Xin lại tệp đọc được hoặc đọc tay", "HCNS"), "CHO_DIEU_KIEN": ("Làm rõ điều kiện còn thiếu", "HCNS"),
        "DUNG_LIEN_HE": ("Không liên hệ; xem hạn xóa hồ sơ", "HCNS")}


def bon_bang(so: So, dot: str, danh_muc: str, ket_qua: str, toan_kho: bool = False) -> dict:
    dm, kq, g = doc_json(Path(danh_muc)), doc_json(Path(ket_qua)), _thu_muc(so, dot)
    don = {d["ma_don"]: d for d in dm["don"]}
    ct = kq["chi_tiet"]
    if len({c["ma_don"] for c in ct}) != len(ct):
        raise LoiHCNS("Kết quả lọc có mã lượt lặp lại. Chưa bàn giao.")
    if lech := set(don) ^ {c["ma_don"] for c in ct}:
        raise LoiHCNS(f"Lệch số lượt giữa danh mục tiếp nhận và kết quả lọc: {', '.join(sorted(lech))}. Chưa bàn giao; tìm lượt thiếu rồi chạy lại.")
    if kq.get("loi"):
        raise LoiHCNS(f"Skill lọc CV còn báo {len(kq['loi'])} lỗi chưa sửa. Sửa ở bước đối chiếu rồi lập bảng: {kq['loi'][0]}")
    tep = {t["ma_tep"]: t for t in dm["tep"]}
    b1, b2, b3, b4 = [], [], [], []
    for c in sorted(ct, key=lambda c: c["ma_don"]):
        m, d = c["ma_don"], don[c["ma_don"]]
        vuong = " ".join([c["ly_do"], *c["vuong_mac_khac"]])
        mo_ho = "sai đơn vị hoặc vị trí" in vuong or "thiếu pháp nhân, đơn vị hoặc vị trí" in vuong
        tt = "Cần xác nhận vị trí" if mo_ho else TT_LUOT[c["trang_thai"]]
        diem = "" if mo_ho or not c.get("diem") else (f"{c['diem']['chac']:g}" if c["diem"]["chac"] == c["diem"]["co_the"] else f"{c['diem']['chac']:g}–{c['diem']['co_the']:g}")
        ly = c["ly_do"] or "; ".join(c["ly_do_qua"][:1]) or "Đủ điều kiện"
        b1.append([m, c["ma_uv"], dot, d.get("don_vi", "") or "Cần xác nhận", d.get("ma_vt", "") or "Cần xác nhận", tt, ly, diem.replace(".", ","), tep.get(d["tep_hien_hanh"], {}).get("ma_tep", ""),
                   "; ".join(d.get("ghi_chu", []))])
        if not mo_ho:
            for x in c["doi_chieu"]:
                b2.append([m, x["MA_TIEU_CHI"], MUC.get(x["MUC"], x["MUC"]), KQ_TC.get(x["KET_QUA"], x["KET_QUA"]), x["TRICH_DAN"], x["TEP_TRANG"],
                           {"DUNG": "Khớp nguyên văn"}.get(x["KIEM_TRICH"], x["KIEM_TRICH"] or "Không có câu trích"), x["DIEN_GIAI"], x["CAN_XAC_MINH"]])
        if c["trang_thai"] == "DU_DIEU_KIEN_GOI" and not mo_ho:
            b3.append([m, c["ma_uv"], d.get("don_vi", ""), d.get("ma_vt", ""), "; ".join(c["ly_do_qua"]), "\n".join(c["can_hoi"]), "Chờ HCNS quyết"])
        else:
            tiep, ai = ("Xác nhận đơn vị, vị trí ứng tuyển; dừng đối chiếu riêng lượt này", "HCNS") if mo_ho else TIEP[c["trang_thai"]]
            can_cu = "" if mo_ho else "\n".join(f"{x['MA_TIEU_CHI']}: “{x['TRICH_DAN'].strip('“”')}”" for x in c["doi_chieu"] if x["KET_QUA"] != "Đạt" and x["TRICH_DAN"])
            b4.append([m, tt, ly, can_cu, "; ".join(c["vuong_mac_khac"]), "\n".join(c["can_hoi"]) if c["trang_thai"] == "CHO_BO_SUNG" else "", tiep, ai, "Chưa xác định"])
    if len(b1) != len(b3) + len(b4):
        raise LoiHCNS("Số lượt ở hai bảng Đề xuất sơ vấn và Cần xử lý không khớp tổng. Chưa bàn giao.")
    ds = dm["doi_soat"]
    bang = {
        "Kết quả từng lượt": (["Mã lượt", "Mã ứng viên", "Mã đợt", "Đơn vị", "Mã vị trí", "Kết quả", "Lý do", "Điểm", "Mã tệp", "Ghi chú"], b1),
        "Đối chiếu tiêu chí": (["Mã lượt", "Mã tiêu chí", "Mức", "Kết quả", "Câu trích trong CV", "Vị trí trích", "Kiểm câu trích", "Diễn giải", "Cần xác minh"], b2),
        "Đề xuất sơ vấn": (["Mã lượt", "Mã ứng viên", "Đơn vị", "Mã vị trí", "Căn cứ đề xuất", "Câu cần hỏi", "Quyết định của chị"], b3),
        "Cần xử lý": (["Mã lượt", "Tình trạng", "Lý do", "Câu trích trong CV", "Vướng mắc khác", "Câu hỏi bổ sung", "Việc tiếp theo", "Người xử lý", "Hạn"], b4),
        "Đối soát": (["Nội dung", "Số lượng", "Cách đếm"], [
            ["Tệp nhận", ds["so_tep"], "Mọi tệp trong bảng tiếp nhận"], ["Tệp trùng nội dung", ds["so_tep_trung"], "Cùng mã băm trong một lượt"],
            ["Tệp chưa đọc được", ds["so_tep_khong_doc_duoc"], "Bản quét, ảnh hoặc tệp hỏng"], ["Ứng viên", ds["so_nguoi"], "Theo số điện thoại hoặc email; trùng tên không gộp"],
            ["Lượt ứng tuyển", ds["so_don"], "Một người ứng tuyển nhiều vị trí là nhiều lượt"], ["Đề xuất sơ vấn", len(b3), "Bảng Đề xuất sơ vấn"], ["Cần xử lý", len(b4), "Bảng Cần xử lý"]])}
    rieng = {chuan(str(d.get(k, ""))) for d in dm["don"] for k in ("ho_ten", "dien_thoai", "email") if len(chuan(str(d.get(k, "")))) >= 6}
    for ten, (_, dong) in bang.items():
        for r in dong:
            chu = " ".join(str(x) for x in r)
            if tim_rieng(chu) and ten != "Đối soát" or any(x in chuan(chu) for x in rieng):
                raise LoiHCNS(f"Bảng “{ten}”, lượt {r[0]} còn thông tin riêng của ứng viên. Chưa xuất; che ở bước đối chiếu rồi chạy lại.")
    ngay = so.v.ngay().isoformat()
    p = g / f"{ngay}_BonBangTuyenDung_{dot}.xlsx"
    _xuat(bang, p, dot, toan_kho, so)
    pm = g / "_M3" / "moc_cv.json"
    da = 0
    if pm.exists():  # chỉ đánh dấu đã xử lý sau khi bốn bảng đã xuất và khớp
        moc, bam = doc_json(pm), {t["sha256"] for t in dm["tep"]}
        for x in moc["tep"].values():
            if x["bam"] in bam and x["xu_ly"] == "CHO":
                x["xu_ly"], da = "XONG", da + 1
        ghi_nguyen_tu(pm, json.dumps(moc, ensure_ascii=False, indent=1))
    return {"tep": str(p), "so_tep": ds["so_tep"], "so_nguoi": ds["so_nguoi"], "so_luot": len(b1), "de_xuat": [r[0] for r in b3],
            "can_xu_ly": [[r[0], r[1], r[2]] for r in b4], "tep_da_danh_dau": da, "bang": bang}


def _xuat(bang: dict, p: Path, dot: str, toan_kho: bool, so: So) -> None:
    import openpyxl
    from openpyxl.styles import Alignment, Font, PatternFill
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    for ten, (cot, dong) in bang.items():
        ws = wb.create_sheet(ten)
        ws.append([f"{ten} – đợt {dot}" + (" – Rà toàn bộ kho" if toan_kho else "") + (" – Vùng thử, dữ liệu giả" if so.v.thu else "")])
        ws["A1"].font = Font(bold=True, size=13)
        ws.append(cot)
        for r in dong or [["Không có dòng nào"]]:
            ws.append(r)
        for o in ws[2]:
            o.font, o.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F5C4A")
        for i, c in enumerate(cot, 1):
            dai = max([len(c)] + [min(48, len(str(r[i - 1]))) for r in dong if len(r) >= i])
            ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = min(50, max(11, dai + 3))
        for r in ws.iter_rows(min_row=3):
            for o in r:
                o.alignment = Alignment(wrap_text=True, vertical="top")
        ws.freeze_panes = "B3"
        in_ngang(ws, "1:2")
    b = io.BytesIO()
    wb.save(b)
    ghi_nguyen_tu(p, b.getvalue())


def tiep_nhan(so: So, ma: str, luot: str, ngay_bat_dau: str, phu_trach: str = "HCNS") -> tuple[dict, str]:
    """Mở luồng 03A chỉ khi lượt đã nhận lời, có bằng chứng."""
    w = so.lay(ma)
    v = next((x for x in reversed(w["vong"]) if x["luot"] == luot and x["vong"] == "THU_MOI"), None)
    if not v or v["ket_qua"] != "NHAN_LOI":
        hien = {"TU_CHOI": "đã từ chối", "CHUA_TRA_LOI": "chưa trả lời"}.get(v["ket_qua"], "") if v else "chưa có kết quả thư mời"
        raise LoiHCNS(f"Lượt {luot} {hien}. Chưa mở tiếp nhận nhân viên mới khi chưa có xác nhận nhận việc.")
    return so.nhan(f"Tiếp nhận nhân viên mới lượt {luot}", "03A", w["don_vi"], doi_tuong=luot, han=ngay_bat_dau, nguon_han="ngày bắt đầu trong thư mời",
                   phu_trach=phu_trach, bang_chung=f"{w['ma']}: {v['bang_chung']}", tu_viec=w["ma"], nguon=f"Từ {w['ma']}")
