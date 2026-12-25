"""Skill 04 hr-kiem-phap-ly: quét một văn bản nhân sự trước khi trình ký, tìm dấu hiệu sai pháp lý.

Script chỉ PHÁT HIỆN và gợi ý câu sửa; kết luận cuối cùng do Skill đọc lại văn bản và đối chiếu căn cứ.
Không chứa tham số luật hay danh mục văn bản: đọc từ DL05 (THAM_SO), DL06 (VAN_BAN, DIEU_KHOAN), DL01 (PHAP_NHAN).

Kiểm:
  1. Văn bản pháp luật được dẫn (số hiệu, "Bộ luật Lao động <năm>"): đối chiếu DL06 › VAN_BAN
     (HẾT HIỆU LỰC → CHẶN; chưa có hiệu lực tại ngày ký → SỬA; không có trong DL06 → CẦN TRA).
  2. Pháp nhân: tên, hậu tố số văn bản của pháp nhân kia xuất hiện → CHẶN; thiếu --phap-nhan → nêu dấu hiệu, không đoán.
  3. Thử việc: số ngày so với DL05 › TS-THUVIEC-* (dòng ĐÃ TRA còn hiệu lực); tỷ lệ lương thử việc so với
     TS-THUVIEC-LUONG; gia hạn hoặc thử việc lần hai.
  4. Dấu hiệu điều cấm: giữ bản chính giấy tờ, đặt cọc, làm để trả nợ (DK-BLLD-17); phạt tiền, cắt lương (DK-BLLD-127);
     né đóng BHXH (DỪNG, căn cứ phải tra); câu chữ phân biệt đối xử (module tu_cam, căn cứ phải tra).

Dùng:
  python quet_phap_ly.py --tep <văn bản .docx/.pdf/.txt/.md> --dl05 <THAM_SO> --van-ban <DL06 VAN_BAN>
         --dieu-khoan <DL06 DIEU_KHOAN> [--dl01 <DL01 PHAP_NHAN>] [--phap-nhan MAY|BAOBI]
         [--ngay-ky dd/mm/yyyy] [--nhom-thu-viec QUANLY|CAODANG|TRUNGCAP|KHAC]
Tệp dữ liệu: .csv hoặc .json (kết quả get_values). In JSON. Mã thoát: 0 không phát hiện; 1 có SỬA / CẦN TRA / NHẮC;
2 có CHẶN hoặc DỪNG.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tham_so import doc_bang, ngay, tra  # noqa: E402

try:
    from tu_cam import quet as quet_tu_cam  # noqa: E402
except ImportError:  # gói không kèm tu_cam
    quet_tu_cam = None

MUC_THU_TU = {"DỪNG": 0, "CHẶN": 1, "SỬA": 2, "CẦN TRA": 3, "NHẮC": 4}
RE_SO_HIEU = re.compile(r"\b(\d{1,3}/\d{4}/(?:QH\d{1,2}|NĐ-CP|ND-CP|NQ-CP|TT-[A-ZĐ]+|QĐ-TTg|UBTVQH\d{2}))\b")
RE_BLLD_NAM = re.compile(r"Bộ\s+luật\s+Lao\s+động(?:\s+(?:năm|số))?\s+(\d{4})\b", re.I)
CAM = [
    ("Giữ bản chính giấy tờ", "CHẶN", "DK-BLLD-17",
     r"(giữ|nộp|lưu|bàn\s+giao)\s+(lại\s+)?(bản\s+(chính|gốc)|bằng\s+gốc)",
     r"văn\s+bằng|bằng|chứng\s+chỉ|căn\s+cước|CCCD|giấy\s+tờ|hộ\s+chiếu|sổ",
     "Người lao động xuất trình bản chính để đối chiếu và nộp bản sao; công ty không giữ bản chính."),
    ("Buộc bảo đảm bằng tiền, tài sản", "CHẶN", "DK-BLLD-17",
     r"đặt\s+cọc|tiền\s+cọc|ký\s+quỹ|thế\s+chân|bảo\s+đảm\s+bằng\s+(tiền|tài\s+sản)", "",
     "Bỏ điều khoản đặt cọc, ký quỹ, thế chân."),
    ("Buộc làm việc để trả nợ", "CHẶN", "DK-BLLD-17", r"làm\s+việc\s+để\s+trả\s+nợ", "",
     "Bỏ điều khoản; khoản nợ (nếu có) xử lý bằng thỏa thuận riêng."),
    ("Phạt tiền, cắt lương thay kỷ luật", "CHẶN", "DK-BLLD-127",
     r"phạt\s+tiền|cắt\s+lương|phạt\s+\d|phạt[^.\n;]{0,30}(đi\s+muộn|về\s+sớm|vi\s+phạm|nghỉ\s+không\s+phép)"
     r"|trừ\s+(\d|lương|tiền)[^.\n;]{0,40}(đi\s+muộn|về\s+sớm|vi\s+phạm|nghỉ\s+không\s+phép)", "",
     "Bỏ phạt tiền, trừ lương; vi phạm xử lý theo hình thức kỷ luật trong Nội quy lao động đã đăng ký."),
    ("Né đóng bảo hiểm xã hội", "DỪNG", "",
     r"không\s+(tham\s+gia|đóng)\s+(BHXH|bảo\s+hiểm)|cam\s+kết\s+không\s+(tham\s+gia|đóng)"
     r"|tự\s+nguyện\s+(không|từ\s+chối)\s+(tham\s+gia|đóng)"
     r"|đóng\s+(BHXH|bảo\s+hiểm(\s+xã\s+hội)?)\s+(trên|theo)\s+(mức\s+)?(lương\s+)?(tối\s+thiểu|cơ\s+bản\s+thấp)", "",
     "Không sửa bằng câu chữ: dừng, báo Giám đốc. Căn cứ (pháp luật BHXH) phải tra trước khi nêu."),
]
RE_GIA_HAN = re.compile(r"gia\s+hạn\s+(thời\s+gian\s+)?thử\s+việc|kéo\s+dài\s+(thời\s+gian\s+)?thử\s+việc"
                        r"|thử\s+việc\s+(lần\s+(2|hai|thứ\s+hai)|thêm)", re.I)
RE_SO_NGAY = re.compile(r"thời\s+gian\s+thử\s+việc[^.\n;]{0,60}?(\d{1,3})\s*(ngày\s+làm\s+việc|ngày|tháng)", re.I)
RE_PHAN_TRAM = re.compile(r"(\d{1,3}(?:[.,]\d+)?)\s*%")


def doc_van_ban(tep: str) -> str:
    p = Path(tep)
    if p.suffix.lower() == ".docx":
        from docx import Document
        d = Document(str(p))
        phan = [x.text for x in d.paragraphs]
        for t in d.tables:
            for r in t.rows:
                phan.append(" | ".join(c.text for c in r.cells))
        return "\n".join(phan)
    if p.suffix.lower() == ".pdf":
        from pypdf import PdfReader
        return "\n".join((pg.extract_text() or "") for pg in PdfReader(str(p)).pages)
    return p.read_text(encoding="utf-8")


def vi_tri(vb: str, i: int) -> str:
    dong = vb.count("\n", 0, i) + 1
    dieu = list(re.finditer(r"(?m)^\s*(Điều\s+\d+[a-z]?)\b", vb[:i]))
    return f"dòng {dong}" + (f", {dieu[-1].group(1)}" if dieu else "")


def cau(vb: str, i: int, j: int) -> str:
    a = max(vb.rfind(".", 0, i), vb.rfind("\n", 0, i), vb.rfind(";", 0, i)) + 1
    b = min([x for x in (vb.find(".", j), vb.find("\n", j), vb.find(";", j)) if x != -1] or [len(vb)])
    return re.sub(r"\s+", " ", vb[a:b]).strip()[:220]


def ten_ngan(ten: str) -> str:
    return re.sub(r"^Công\s+ty\s+(TNHH|CP|Cổ\s+phần)\s+", "", ten.strip(), flags=re.I)


def quet(vb: str, dl05: list[dict], van_ban: list[dict], dieu_khoan: list[dict], dl01: list[dict],
         phap_nhan: str, ngay_ky: date, nhom: str) -> dict:
    ph, doi_chieu, khong_kiem = [], [], []
    dk_co = {r.get("MA_DK") for r in dieu_khoan if r.get("TRANG_THAI") == "ĐÃ TRA"}

    def them(nhom_loi, muc, i, j, can_cu, goi_y):
        ma_dk = (can_cu or "").split(";")[0].strip()
        if ma_dk.startswith("DK-") and ma_dk not in dk_co:
            can_cu, muc = f"{can_cu} ({ma_dk} chưa có trong DL06 – phải tra)", ("CẦN TRA" if muc == "SỬA" else muc)
        ph.append({"nhom": nhom_loi, "muc": muc, "vi_tri": vi_tri(vb, i), "trich": cau(vb, i, j),
                   "can_cu": can_cu or "Chưa có trong DL06 – phải tra hai nguồn trước khi nêu", "goi_y": goi_y})

    # 1. văn bản được dẫn
    vb_theo_so = {r.get("SO_HIEU", ""): r for r in van_ban}
    blld_nam = {r["SO_HIEU"].split("/")[1]: r["SO_HIEU"] for r in van_ban
                if r.get("TEN", "").lower().startswith("bộ luật lao động") and r.get("SO_HIEU", "").count("/") == 2}
    da_thay = set()
    dan = [(m.start(), m.end(), m.group(1)) for m in RE_SO_HIEU.finditer(vb)]
    dan += [(m.start(), m.end(), blld_nam.get(m.group(1), f"Bộ luật Lao động {m.group(1)}")) for m in RE_BLLD_NAM.finditer(vb)]
    for i, j, so in sorted(dan):
        r = vb_theo_so.get(so)
        if not r:
            if so not in da_thay:
                them("Dẫn văn bản chưa có trong DL06", "CẦN TRA", i, j, "",
                     f"Tra hiệu lực của '{so}' trên hai nguồn chính thống, ghi vào DL06 › VAN_BAN")
            da_thay.add(so)
            continue
        tt = r.get("TINH_TRANG", "")
        if so not in da_thay:
            doi_chieu.append(f"{so}: {tt} (tra {r.get('NGAY_TRA', '')})")
        da_thay.add(so)
        if tt.startswith("HẾT HIỆU LỰC"):
            m = re.search(r"thay bằng ([\w/.-]+)", r.get("GHI_CHU", ""))
            them("Dẫn văn bản hết hiệu lực", "CHẶN", i, j, f"DL06 › VAN_BAN › {so}",
                 f"Thay bằng văn bản còn hiệu lực{': ' + m.group(1) if m else ''} và đúng điều tương ứng")
        elif tt.startswith("CHƯA CÓ HIỆU LỰC") and ngay(r.get("HIEU_LUC_TU", "")) and ngay_ky < ngay(r["HIEU_LUC_TU"]):
            them("Dẫn văn bản chưa có hiệu lực tại ngày ký", "SỬA", i, j, f"DL06 › VAN_BAN › {so}",
                 f"Bỏ hoặc ghi rõ áp dụng từ {r['HIEU_LUC_TU']}")

    # 2. pháp nhân
    pn = {}
    for r in dl01:
        if r.get("MA_MUC") in ("PN-TEN", "PN-HAUTO") and r.get("PHAP_NHAN") in ("MAY", "BAOBI") and r.get("GIA_TRI"):
            pn.setdefault(r["PHAP_NHAN"], {})[r["MA_MUC"]] = r["GIA_TRI"].strip()
    co_mat = {}
    for ma, d in pn.items():
        for loai, gt in d.items():
            mau = re.escape(gt) + (r"\b" if loai == "PN-HAUTO" else "")  # hậu tố bắt đầu bằng "-": "-ĐP" không khớp "-BBĐP"
            for m in re.finditer(mau, vb, flags=re.I):
                co_mat.setdefault(ma, []).append((loai, m.start(), m.end()))
            if loai == "PN-TEN" and ten_ngan(gt) != gt:
                for m in re.finditer(re.escape(ten_ngan(gt)), vb, flags=re.I):
                    if not any(a <= m.start() < b for _, a, b in co_mat.get(ma, [])):
                        co_mat.setdefault(ma, []).append(("tên rút gọn", m.start(), m.end()))
    if not pn:
        khong_kiem.append("Không có DL01 › PN-TEN, PN-HAUTO: chưa kiểm được lẫn pháp nhân")
    elif not phap_nhan:
        khong_kiem.append("Chưa có pháp nhân của văn bản: không kiểm được lẫn pháp nhân (hỏi HCNS, không đoán)")
    else:
        khac = "BAOBI" if phap_nhan == "MAY" else "MAY"
        for loai, i, j in co_mat.get(khac, []):
            them(f"Lẫn pháp nhân: có {loai} của {khac}", "CHẶN", i, j, "DL01 › " + (loai if loai.startswith("PN-") else "PN-TEN"),
                 f"Thay bằng thông tin của {phap_nhan} theo DL01")
        if not any(l == "PN-TEN" for l, _, _ in co_mat.get(phap_nhan, [])):
            khong_kiem.append(f"Không thấy tên đầy đủ của pháp nhân {phap_nhan} (DL01 › PN-TEN) trong văn bản")

    # 3. thử việc
    if re.search(r"thử\s+việc", vb, re.I):
        ts = {r["MA_TS"]: r for r in tra(dl05, "TS-THUVIEC", ngay_ky)}
        if not ts:
            khong_kiem.append("DL05 chưa có dòng TS-THUVIEC ĐÃ TRA còn hiệu lực tại ngày ký: không kết luận phần thử việc")
        for m in RE_GIA_HAN.finditer(vb):
            them("Gia hạn hoặc thử việc lần hai", "CHẶN", m.start(), m.end(), "DK-BLLD-25; DL05 › TS-THUVIEC-SOLAN",
                 "Bỏ; kết luận thử việc đúng hạn (đạt hoặc không đạt)")
        tran = {k.replace("TS-THUVIEC-", ""): float(v["GIA_TRI"]) for k, v in ts.items()
                if k.replace("TS-THUVIEC-", "") in ("QUANLY", "CAODANG", "TRUNGCAP", "KHAC") and v.get("GIA_TRI")}
        for m in RE_SO_NGAY.finditer(vb):
            n, dv = int(m.group(1)), m.group(2).lower()
            so_ngay = n * 30 if dv == "tháng" else n
            if dv == "tháng":
                them("Thời gian thử việc ghi bằng tháng", "SỬA", m.start(), m.end(), "DK-BLLD-25",
                     f"Ghi bằng số ngày và ngày kết thúc cụ thể để so trần (khoảng {so_ngay} ngày)")
            if not tran:
                continue
            if nhom and nhom in tran:
                if so_ngay > tran[nhom]:
                    them("Thời gian thử việc vượt trần", "CHẶN", m.start(), m.end(),
                         f"DK-BLLD-25; DL05 › TS-THUVIEC-{nhom} = {tran[nhom]:g}",
                         f"Sửa thời gian thử việc ≤ {tran[nhom]:g} ngày")
            elif so_ngay > max(tran.values()):
                them("Thời gian thử việc vượt mọi trần", "CHẶN", m.start(), m.end(), "DK-BLLD-25; DL05 › TS-THUVIEC-*",
                     "Sửa thời gian thử việc theo trần của nhóm công việc")
            else:
                vuot = [k for k, v in tran.items() if so_ngay > v]
                if vuot:
                    khong_kiem.append(f"Thử việc {so_ngay} ngày vượt trần của nhóm {', '.join(vuot)}: "
                                      "cần xác định nhóm trình độ của vị trí (DL11 › VI_TRI) để kết luận")
        luong = ts.get("TS-THUVIEC-LUONG")
        for m in re.finditer(r"[^.\n;]*thử\s+việc[^.\n;]*", vb, re.I):
            for p in RE_PHAN_TRAM.finditer(m.group(0)):
                if not luong:
                    break
                tl = float(p.group(1).replace(",", "."))
                if tl < float(luong["GIA_TRI"]) and re.search(r"lương|hưởng", m.group(0), re.I):
                    them("Lương thử việc dưới tỷ lệ tối thiểu", "CHẶN", m.start() + p.start(), m.start() + p.end(),
                         f"DK-BLLD-26; DL05 › TS-THUVIEC-LUONG = {luong['GIA_TRI']}%",
                         f"Sửa lương thử việc ≥ {luong['GIA_TRI']}% mức lương của công việc")

    # 4. dấu hiệu điều cấm
    for ten, muc, dk, mau, can_co, goi_y in CAM:
        for m in re.finditer(mau, vb, flags=re.I):
            c = cau(vb, m.start(), m.end())
            if can_co and not re.search(can_co, c, re.I):
                continue
            if ten.startswith("Giữ bản chính") and re.search(r"đối\s+chiếu", c, re.I) and not re.search(r"\bgiữ\b", c, re.I):
                continue
            truoc = c[: max(0, c.find(m.group(0)))]
            if (re.search(r"(không|cấm)\s*$", truoc, re.I)
                    or re.search(r"\b(không\s+(được|yêu\s+cầu|bắt\s+buộc|thu)|nghiêm\s+cấm|cấm)\b", truoc, re.I)):
                continue  # câu đang nói điều cấm, không phải đặt ra điều cấm
            them(ten, muc, m.start(), m.end(), dk, goi_y)
    if quet_tu_cam:
        for x in quet_tu_cam(vb):
            them(f"Câu chữ có dấu hiệu phân biệt đối xử ({x['nhom']})", "SỬA", x["vi_tri"], x["vi_tri"] + len(x["cum_tu"]), "",
                 "Bỏ tiêu chí không gắn với yêu cầu công việc")
    else:
        khong_kiem.append("Không có module tu_cam: chưa quét câu chữ phân biệt đối xử")

    ph.sort(key=lambda x: (MUC_THU_TU[x["muc"]], int(re.search(r"\d+", x["vi_tri"]).group(0))))
    for k, x in enumerate(ph, 1):
        x["stt"] = k
    muc = {x["muc"] for x in ph}
    ket = "DỪNG" if "DỪNG" in muc else ("SỬA" if muc & {"CHẶN", "SỬA"} else
                                         ("CHƯA KẾT LUẬN" if "CẦN TRA" in muc or not phap_nhan else "ĐẠT"))
    return {"phap_nhan": phap_nhan or "CHƯA RÕ – hỏi HCNS",
            "dau_hieu_phap_nhan": {k: sorted({l for l, _, _ in v}) for k, v in co_mat.items()},
            "ngay_ky": f"{ngay_ky:%d/%m/%Y}", "ket_luan_phan_script": ket, "phat_hien": ph,
            "van_ban_da_doi_chieu": doi_chieu, "khong_kiem_duoc": khong_kiem}


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("--tep", required=True)
    p.add_argument("--dl05", required=True)
    p.add_argument("--van-ban", required=True)
    p.add_argument("--dieu-khoan", required=True)
    p.add_argument("--dl01", default="")
    p.add_argument("--phap-nhan", default="", choices=["", "MAY", "BAOBI"])
    p.add_argument("--ngay-ky", default="")
    p.add_argument("--nhom-thu-viec", default="", choices=["", "QUANLY", "CAODANG", "TRUNGCAP", "KHAC"])
    a = p.parse_args(argv)
    nk = ngay(a.ngay_ky) if a.ngay_ky else date.today()
    kq = quet(doc_van_ban(a.tep), doc_bang(a.dl05), doc_bang(a.van_ban), doc_bang(a.dieu_khoan),
              doc_bang(a.dl01) if a.dl01 else [], a.phap_nhan, nk, a.nhom_thu_viec)
    print(json.dumps(kq, ensure_ascii=False, indent=1))
    muc = {x["muc"] for x in kq["phat_hien"]}
    return 2 if muc & {"DỪNG", "CHẶN"} else (1 if muc or not a.phap_nhan else 0)


if __name__ == "__main__":
    sys.exit(main())
