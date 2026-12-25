"""Skill 02 hr-dieu-phoi-viec: kiểm việc mới, tìm việc trùng, lập bảng việc trong ngày, kiểm quyết định trước khi ghi DL33.

Lệnh:
  them       --moi <viec.json> --so <VIEC_TON> --hom-nay dd/mm/yyyy [--skill-list references/dinh-tuyen.md]
             viec.json: [{"viec","phap_nhan","nguoi","han","dau_ra","skill","rui_ro","nhom","nguon"}, ...]
             Ra: dòng đủ điều kiện ghi (đúng cột DL33 › VIEC_TON), việc trùng, việc chưa đủ, tối đa 3 câu hỏi.
  bang       --so <VIEC_TON> --hom-nay dd/mm/yyyy [--phap-nhan MAY|BAOBI] [--nguoi HCNS] [--excel <tệp>]
             Ra: quá hạn, hôm nay, 7 ngày tới, hạn chưa rõ ngày, chưa có người, cặp việc trùng, việc phải hỏi giữ hay bỏ.
             Hạn ghi bằng chữ có tháng, quý được đổi ra ngày muộn nhất (han_ghi_trong_so giữ chữ gốc); "ngay", "trong tuần" vào han_tuong_doi.
  quyet-dinh --moi <qd.json> --so <QUYET_DINH> --hom-nay dd/mm/yyyy
             qd.json: [{"noi_dung","nguoi_quyet","ngay","bang_chung","han_thuc_hien","nguoi_lap"}, ...]
             Quyết định không có bằng chứng thì không cho ghi.
Tệp sổ nhận CSV, XLSX hoặc JSON get_values của connector Google Sheets. In JSON. Không tự ghi vào sổ.
Mã thoát: 0 đủ để ghi; 1 còn việc phải hỏi hoặc có trùng; 2 có mục bị chặn.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ngay_lam_viec import doc_ngay  # noqa: E402
from quet_han import HAN_TUONG_DOI, XONG, doc_bang, han_tu_chu  # noqa: E402

COT_GOC = ["Mã", "Nhóm", "Việc phải làm", "Vì sao — rủi ro nếu bỏ qua", "Ai làm", "Hạn", "Trạng thái", "Buổi phát sinh",
           "Buổi cập nhật", "NGUON", "TRANG_THAI"]
COT_THEM = ["PHAP_NHAN", "SKILL", "DAU_RA", "SO_LAN_DOI_HAN", "BANG_CHUNG_XONG"]  # thêm vào cuối, không đổi cột cũ
COT_QD = ["MA", "QUYET_DINH", "NGAY", "NGUOI_QUYET", "BANG_CHUNG", "HAN_THUC_HIEN"]
PHAP_NHAN = {"MAY", "BAOBI", "CHUNG"}
NHIEU_NGUOI = re.compile(r"\s*(?:,|;|/|\+|&|\bvà\b|\bcùng\b|\bhoặc\b)\s*", re.I)
CHAM_TIEN_LUAT = re.compile(r"(lương|bảng công|chấm công|chốt công|thưởng|thuế|bhxh|bảo hiểm|tiền|chi trả|thanh toán|phạt|luật|nghị định|hợp đồng|thanh tra|báo cáo .*(sở|cơ quan)|"
                            r"tai nạn|sa thải|kỷ luật|trợ cấp)", re.I)
MAT = [(re.compile(r"lương\s+(của\s+)?[\w\s]{0,20}?\d[\d.,]*\s*(triệu|tr\b|đ\b|vnd|k\b)", re.I), "mức lương"),
       (re.compile(r"\d{1,3}(?:[.,]\d{3}){2,}"), "số tiền"),
       (re.compile(r"(trầm cảm|ung thư|sảy thai|mang thai|bệnh\s+\w+|phẫu thuật|nhập viện)", re.I), "lý do sức khoẻ"),
       (re.compile(r"(?<!\d)0\d{11}(?!\d)"), "số định danh")]
LOI_NOI = re.compile(r"^(?:[-—–.?]*$|(?:lời|nói|theo lời|báo miệng|qua điện thoại|chưa có|không có|chị nói|sếp nói|giám đốc nói)\b)", re.I)
TU_BO = set("cho của và các những một là thì về tại theo với đã đang sẽ để lại giúp chị em này kia đi nhé việc làm".split())


def chuan(s: str) -> str:
    s = unicodedata.normalize("NFC", str(s or "")).lower()
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s/]", " ", s)).strip()


def tu_khoa(s: str) -> set[str]:
    return {t for t in chuan(s).split() if t not in TU_BO and len(t) > 1 and not re.search(r"\d", t)}


def giong(a: str, b: str) -> float:
    """Độ giống theo tập từ: phần chung trên tập nhỏ hơn, có phạt khi hai câu dài ngắn khác hẳn.
    Hai câu cùng có số (kỳ, số lượng) mà số không chứa nhau thì không trùng: 'tháng 11/2026' khác 'tháng 12/2026'."""
    x, y = tu_khoa(a), tu_khoa(b)
    if not x or not y:
        return 0.0
    so_x, so_y = ({str(int(n)) for n in re.findall(r"\d+", s)} for s in (a, b))
    if so_x and so_y and not (so_x <= so_y or so_y <= so_x):
        return 0.0
    chung = len(x & y)
    return round(0.5 * chung / min(len(x), len(y)) + 0.5 * chung / len(x | y), 2)


def tach_nguoi(s: str) -> list[str]:
    return [p for p in NHIEU_NGUOI.split(re.sub(r"\(.*?\)", "", s or "").strip()) if p]


def ten_skill(tep: str) -> set[str]:
    p = Path(tep) if tep else Path(__file__).resolve().parent.parent / "references" / "dinh-tuyen.md"
    return set(re.findall(r"`((?:hr|loc-cv)-[a-z-]+)`", p.read_text(encoding="utf-8"))) if p.exists() else set()


def ma_ke(ds_ma: list[str], dau: str, hn: date) -> int:
    so = [int(m.group(1)) for x in ds_ma if (m := re.fullmatch(rf"{dau}-{hn:%Y%m}-(\d+)", str(x).strip()))]
    return max(so, default=0) + 1


def dang_mo(r: dict) -> bool:
    return not XONG.search(r.get("Trạng thái", "")) and not re.search(r"(\bbỏ\b|huỷ|hủy|\bđóng\b)", r.get("Trạng thái", ""), re.I)


def _pn_khac(a: str, b: str) -> bool:
    return a in ("MAY", "BAOBI") and b in ("MAY", "BAOBI") and a != b


def them(moi: list[dict], so: list[dict], hn: date, skill_list: set[str]) -> dict:
    dong, trung, chua_du, hoi, canh_bao = [], [], [], [], []
    stt = ma_ke([r.get("Mã", "") for r in so], "V", hn)
    da_nhan: list[tuple[str, str, str]] = []
    for i, v in enumerate(moi, 1):
        v = {k: str(x or "").strip() for k, x in v.items()}
        viec, pn = v.get("viec", ""), v.get("phap_nhan", "").upper()
        thieu = []
        if not viec:
            canh_bao.append(f"Việc {i}: trống nội dung, bỏ qua")
            continue
        for mau, ten in MAT:
            if mau.search(" ".join((viec, v.get("rui_ro", ""), v.get("dau_ra", "")))):
                canh_bao.append(f"Việc {i}: có {ten} trong nội dung, sổ việc không ghi; thay bằng mã nhân sự và tên việc")
                thieu.append("bỏ " + ten)
        if pn not in PHAP_NHAN:
            thieu.append("pháp nhân")
            hoi.append((0, f"Việc '{viec[:60]}' làm cho Máy hay Bao bì?"))
        nguoi = tach_nguoi(v.get("nguoi", ""))
        if not nguoi:
            thieu.append("người làm")
            hoi.append((1, f"Ai làm việc '{viec[:60]}'?"))
        elif len(nguoi) > 1:
            thieu.append("một người chịu trách nhiệm")
            hoi.append((1, f"Việc '{viec[:60]}' ghi {len(nguoi)} người ({', '.join(nguoi)}): chốt ai chịu trách nhiệm chính?"))
        han = doc_ngay(v.get("han", ""))
        if not han:
            thieu.append("hạn")
            hoi.append((2, f"Hạn ngày nào cho việc '{viec[:60]}'?"))
        elif han < hn:
            thieu.append("hạn đã qua")
            hoi.append((2, f"Việc '{viec[:60]}' ghi hạn {han:%d/%m/%Y} đã qua: hạn mới là ngày nào?"))
        if not v.get("dau_ra"):
            thieu.append("đầu ra")
            hoi.append((3, f"Việc '{viec[:60]}' xong thì phải có gì trong tay?"))
        sk = v.get("skill", "")
        if sk.startswith(("hr-", "loc-cv-")) and skill_list and sk not in skill_list:
            canh_bao.append(f"Việc {i}: không có Skill tên '{sk}' trong bảng định tuyến")
            thieu.append("Skill đúng tên")
        elif not sk:
            canh_bao.append(f"Việc {i}: chưa ghi Skill phụ trách hoặc 'HCNS làm tay'")
            thieu.append("Skill phụ trách")
        giong_nhat = None
        for r in so:
            if dang_mo(r) and not _pn_khac(pn, r.get("PHAP_NHAN", "").upper()):
                d = giong(viec, r.get("Việc phải làm", ""))
                if d >= 0.6 and (giong_nhat is None or d > giong_nhat[0]):
                    giong_nhat = (d, r.get("Mã", ""), r.get("Việc phải làm", "")[:100], r.get("Ai làm", ""), r.get("Hạn", ""))
        for ma, vc, p in da_nhan:
            if not _pn_khac(pn, p) and giong(viec, vc) >= 0.6:
                giong_nhat = (giong(viec, vc), ma, vc[:100], "", "")
        if giong_nhat:
            trung.append({"viec_moi": viec, "giong": giong_nhat[0], "ma_cu": giong_nhat[1], "viec_cu": giong_nhat[2],
                          "nguoi_cu": giong_nhat[3], "han_cu": giong_nhat[4], "de_xuat": "Cập nhật dòng cũ, không thêm dòng mới"})
            continue
        da_nhan.append((f"việc mới số {i}", viec, pn))
        uu_tien = bool(CHAM_TIEN_LUAT.search(viec + " " + v.get("rui_ro", "")))
        if uu_tien and not v.get("rui_ro"):
            canh_bao.append(f"Việc {i}: chạm tiền hoặc luật, cần một dòng rủi ro nếu trễ")
        if thieu:
            chua_du.append({"viec": viec, "thieu": thieu})
            continue
        dong.append({"uu_tien": uu_tien, "han": han, "gia_tri": [
            "", v.get("nhom") or "Việc mới", viec, v.get("rui_ro", ""), nguoi[0], f"{han:%d/%m/%Y}", "⬜ Chưa làm",
            f"{hn:%d/%m/%Y}", f"{hn:%d/%m/%Y}", v.get("nguon") or "HCNS giao trong phiên", "", pn, sk, v["dau_ra"], "0", ""]})
    dong.sort(key=lambda x: (not x["uu_tien"], x["han"]))
    for k, d in enumerate(dong):
        d["gia_tri"][0] = f"V-{hn:%Y%m}-{stt + k:02d}"
    hoi.sort(key=lambda x: x[0])
    return {"cot": COT_GOC + COT_THEM, "dong": [d["gia_tri"] for d in dong], "so_dong_du": len(dong),
            "trung": trung, "chua_du": chua_du, "hoi": [h for _, h in hoi[:3]], "cau_hoi_con_lai": max(0, len(hoi) - 3),
            "canh_bao": canh_bao}


def bang(so: list[dict], hn: date, phap_nhan: str = "", nguoi: str = "") -> dict:
    nhom = {k: [] for k in ("QUÁ HẠN", "HÔM NAY", "7 NGÀY TỚI", "SAU ĐÓ", "HẠN CHƯA RÕ NGÀY")}
    chua_nguoi, giu_bo, mo, tuong_doi = [], [], [], []
    for r in so:
        if not dang_mo(r):
            continue
        pn = r.get("PHAP_NHAN", "").upper()
        if phap_nhan and pn and pn not in (phap_nhan, "CHUNG"):
            continue
        if nguoi and nguoi.lower() not in r.get("Ai làm", "").lower():
            continue
        mo.append(r)
        ngay_ghi = doc_ngay(r.get("Hạn", ""))
        han = ngay_ghi or han_tu_chu(r.get("Hạn", ""), hn)
        x = {"ma": r.get("Mã", ""), "viec": r.get("Việc phải làm", "")[:140], "phap_nhan": pn or "chưa ghi", "skill": r.get("SKILL", ""),
             "nguoi": r.get("Ai làm", ""), "han": f"{han:%d/%m/%Y}" if han else r.get("Hạn", "")[:50], "dau_ra": r.get("DAU_RA", ""),
             "trang_thai": r.get("Trạng thái", ""), "con_ngay": (han - hn).days if han else None,
             "cham_tien_luat": bool(CHAM_TIEN_LUAT.search(r.get("Việc phải làm", "")))}
        if han and not ngay_ghi:
            x["han_ghi_trong_so"] = r.get("Hạn", "")[:50]
        if not han and HAN_TUONG_DOI.search(r.get("Hạn", "")):
            tuong_doi.append({"ma": x["ma"], "viec": x["viec"][:80], "han_ghi_trong_so": r["Hạn"][:50], "cap_nhat_lan_cuoi": r.get("Buổi cập nhật", "")})
        if not han:
            nhom["HẠN CHƯA RÕ NGÀY"].append(x)
        else:
            nhom["QUÁ HẠN" if han < hn else "HÔM NAY" if han == hn else "7 NGÀY TỚI" if han <= hn + timedelta(days=7) else "SAU ĐÓ"].append(x)
        n = tach_nguoi(x["nguoi"])
        if len(n) != 1:
            chua_nguoi.append({"ma": x["ma"], "viec": x["viec"][:80], "nguoi_ghi": x["nguoi"] or "trống"})
        lan = re.sub(r"\D", "", r.get("SO_LAN_DOI_HAN", "") or "0") or "0"
        if int(lan) >= 2 or (int(lan) >= 1 and han and han < hn):
            giu_bo.append({"ma": x["ma"], "viec": x["viec"][:80], "so_lan_doi_han": int(lan), "han": x["han"]})
    for k in nhom:
        nhom[k].sort(key=lambda x: (not x["cham_tien_luat"], x["con_ngay"] if x["con_ngay"] is not None else 0))
    cap = []
    for i, a in enumerate(mo):
        for b in mo[i + 1:]:
            if _pn_khac(a.get("PHAP_NHAN", "").upper(), b.get("PHAP_NHAN", "").upper()):
                continue
            d = giong(a.get("Việc phải làm", ""), b.get("Việc phải làm", ""))
            if d >= 0.6:
                cap.append({"ma_1": a.get("Mã", ""), "ma_2": b.get("Mã", ""), "giong": d, "viec_1": a.get("Việc phải làm", "")[:90],
                            "viec_2": b.get("Việc phải làm", "")[:90]})
    truoc = (nhom["QUÁ HẠN"] or nhom["HÔM NAY"] or nhom["7 NGÀY TỚI"] or [None])[0]
    return {"hom_nay": f"{hn:%d/%m/%Y}", "dong_dau": f"{len(nhom['QUÁ HẠN'])} việc quá hạn, {len(nhom['HÔM NAY'])} việc hạn hôm nay, "
            f"{len(nhom['7 NGÀY TỚI'])} việc trong 7 ngày; làm trước: {truoc['viec'] if truoc else 'không có'}"
            + (f"; thêm {len(tuong_doi)} việc ghi hạn 'ngay', 'trong tuần'… không có ngày: coi là trễ cho tới khi HCNS chốt ngày" if tuong_doi else ""),
            "qua_han_ghi_bang_chu": [x["ma"] or x["viec"][:40] for x in nhom["QUÁ HẠN"] if x.get("han_ghi_trong_so")], "han_tuong_doi": tuong_doi,
            "tong_dang_mo": len(mo), "dem": {k: len(v) for k, v in nhom.items()}, "nhom": nhom,
            "chua_co_mot_nguoi": chua_nguoi, "hoi_giu_hay_bo": giu_bo, "cap_nghi_trung": sorted(cap, key=lambda x: -x["giong"])}


def quyet_dinh(moi: list[dict], so: list[dict], hn: date) -> dict:
    dong, chan, hoi = [], [], []
    stt = ma_ke([r.get("MA", "") for r in so], "QD", hn)
    for v in moi:
        v = {k: str(x or "").strip() for k, x in v.items()}
        nd, nq, bc, ngay = v.get("noi_dung", ""), v.get("nguoi_quyet", ""), v.get("bang_chung", ""), doc_ngay(v.get("ngay", ""))
        ly_do = []
        if not nd or not nq:
            ly_do.append("thiếu nội dung hoặc người quyết")
        if not bc or LOI_NOI.search(bc):
            ly_do.append("chưa có bằng chứng (văn bản ký, tin nhắn, email hoặc biên bản có đường dẫn)")
        if not ngay:
            ly_do.append("chưa rõ ngày quyết")
        elif ngay > hn:
            ly_do.append("ngày quyết ở tương lai")
        if nq and v.get("nguoi_lap") and chuan(nq) == chuan(v["nguoi_lap"]):
            ly_do.append("người lập và người duyệt là một")
        if not v.get("han_thuc_hien"):
            hoi.append(f"Quyết định '{nd[:60]}' phải thực hiện trước ngày nào?")
        if any(giong(nd, r.get("QUYET_DINH", "")) >= 0.75 and chuan(nq) == chuan(r.get("NGUOI_QUYET", "")) for r in so):
            ly_do.append("đã có quyết định gần giống trong sổ, kiểm trùng")
        if ly_do:
            chan.append({"noi_dung": nd, "ly_do": ly_do, "lam_gi": "Không ghi là đã duyệt; ghi một việc 'Xin xác nhận bằng văn bản' cho HCNS"})
            continue
        dong.append([f"QD-{hn:%Y%m}-{stt:02d}", nd, f"{ngay:%d/%m/%Y}", nq, bc, v.get("han_thuc_hien", "")])
        stt += 1
    return {"cot": COT_QD, "dong": dong, "bi_chan": chan, "hoi": hoi[:3]}


def ghi_excel(kq: dict, ra: Path) -> None:
    import openpyxl
    from openpyxl.styles import Font
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "BANG_VIEC"
    ws.append(["Nhóm", "Mã", "Việc", "Pháp nhân", "Skill", "Người làm", "Hạn", "Đầu ra", "Trạng thái"])
    for ten, ds in kq["nhom"].items():
        for x in ds:
            ws.append([ten, x["ma"], x["viec"], x["phap_nhan"], x["skill"], x["nguoi"], x["han"], x["dau_ra"], x["trang_thai"]])
    for c in ws[1]:
        c.font = Font(bold=True)
    for cot, rong in zip("ABCDEFGHI", (18, 14, 60, 11, 24, 18, 14, 30, 16)):
        ws.column_dimensions[cot].width = rong
    ws.freeze_panes = "A2"
    ra.parent.mkdir(parents=True, exist_ok=True)
    wb.save(str(ra))


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("lenh", choices=["them", "bang", "quyet-dinh"])
    for k in ("moi", "so", "hom_nay", "skill_list", "nguoi", "excel"):
        ap.add_argument("--" + k.replace("_", "-"), default="")
    ap.add_argument("--phap-nhan", default="", choices=["", "MAY", "BAOBI"])
    a = ap.parse_args(argv)
    hn = doc_ngay(a.hom_nay) or date.today()
    so = doc_bang(a.so) if a.so and Path(a.so).exists() else []
    moi = json.loads(Path(a.moi).read_text(encoding="utf-8")) if a.moi else []
    if a.lenh == "them":
        kq = them(moi, so, hn, ten_skill(a.skill_list))
        ma = 1 if kq["chua_du"] or kq["trung"] else 0
    elif a.lenh == "bang":
        kq = bang(so, hn, a.phap_nhan, a.nguoi)
        ma = 0
        if a.excel:
            ghi_excel(kq, Path(a.excel))
            kq["excel"] = a.excel
    else:
        kq = quyet_dinh(moi, so, hn)
        ma = 2 if kq["bi_chan"] else 0
    if not so:
        kq["luu_y"] = "Chưa đọc được sổ DL33: chưa kiểm trùng, mã việc bắt đầu từ 01"
    print(json.dumps(kq, ensure_ascii=False, indent=1))
    return ma


if __name__ == "__main__":
    sys.exit(main())
