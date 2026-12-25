"""Nhóm lệnh hcns tu-hoc …: phiếu rút kinh nghiệm, bài học, ca thử, duyệt, ngừng, đo, đồng bộ với DL35."""
from __future__ import annotations

import json
from pathlib import Path

import tu_hoc as th
from nen import LoiHCNS, Vung
from so import So

VIEC = ("tinh-hinh", "phieu", "hoc", "ca-thu", "tai-dien", "duyet", "ngung", "bai-hoc", "no", "chi-so", "gop", "nap-dl35", "xuat-dl35", "da-day", "kiem", "phuc-hoi")


def khai_bao(l) -> None:
    x = l("tu-hoc", "tự học: phiếu rút kinh nghiệm, bài học, ca thử, duyệt, đo", viec_lam="", tot="", loi="", bang_chung="", nguyen_nhan="", xu_ly="", ket_qua="", dang_do="", tin_hieu="", cho_phien="",
          khi_gap="", thuc_hien="", kiem_bang="", ngoai_le="", skill="", nguon="", su_viec="", loai="", loai_ca="", truot=False, doi_chung="", nguoi="", ly_do="", khoi_phuc="", tep="", trang_thai="")
    x.add_argument("--viec", dest="viec_lam", help="đã làm gì trong phiên")
    x.add_argument("viec", choices=VIEC)
    x.add_argument("ma", nargs="?", default="")


def _mot(b: dict) -> str:
    return (f"- {b['ma']} [{b['trang_thai']}] {', '.join(b['skill'])}: khi {b['khi_gap']} thì {b['thuc_hien'].rstrip('. ')}. Kiểm bằng: {b['kiem_bang'].rstrip('. ')}. Tái diễn {b['tai_dien']} lần, đo: {th.ty_le(b)}."
            + (" Cần người có quyền duyệt." if th.cho_nguoi_duyet(b) else "") + (" Cần sửa gốc ở luồng 12G." if th.can_sua_goc(b) else ""))


def lam(a) -> tuple[str, dict]:
    v, c = Vung(a.thu, a.vung), a.viec
    if c == "phuc-hoi":
        return th.phuc_hoi(v), {}
    if c == "kiem":
        loi = th.kiem_he(v)
        return "\n".join(f"- {x}" for x in loi) or f"Cơ chế tự học đạt: móc đã khai báo, kho toàn vẹn, phủ {len(th.ten_skill())} Skill và {len(th.ten_agent())} tác nhân.", {"loi": loi}
    k = th.Kho(v, a.phien)
    if c == "tinh-hinh":
        x = th.tinh_hinh(k, So(v, a.phien), a.cho_phien or k.phien)
        return ("Đủ phiếu, không còn tín hiệu." if not x["ly_do"] else "Cần viết phiếu: " + "; ".join(x["ly_do"]) + "".join(f"\n- {t['id']}: {t['mo_ta']}" for t in x["tin_hieu"])), x
    if c == "phieu":
        p = th.viet_phieu(k, So(v, a.phien), a.cho_phien or k.phien, a.viec_lam, a.tot, a.loi, a.bang_chung, a.nguyen_nhan, a.xu_ly, a.ket_qua, a.dang_do, a.tin_hieu)
        return f"Đã ghi phiếu {p['ma']}: {len(p['tin_hieu'])} tín hiệu đã xử lý" + (f", gắn {', '.join(p['quy_tac'])}" if p["quy_tac"] else "") + ". Giờ gửi chị câu trả lời đầy đủ.", p
    if c == "hoc":
        b, tt = th.them(k, a.khi_gap, a.thuc_hien, a.kiem_bang, a.ngoai_le, a.skill, a.nguon, a.su_viec, a.loai)
        if tt == "TRUNG":
            return f"Đã có bài học {b['ma']}, cộng một lần tái diễn (tổng {b['tai_dien']})." + (" Bài đã có hiệu lực mà lỗi vẫn lặp: đề nghị mở luồng 12G để sửa gốc." if th.can_sua_goc(b) else ""), b
        return (f"Đã thêm {b['ma']}, trạng thái {b['trang_thai']}, loại {'chính sách, chỉ có hiệu lực khi người có quyền duyệt' if b['loai'] == 'CHINH_SACH' else 'kỹ thuật'}."
                + (f" Cùng tình huống nhưng khác cách làm với {b['mau_thuan']}: phải ngừng một trong hai bài." if b["mau_thuan"] else "")
                + " Muốn có hiệu lực: chạy ca gốc (kèm đối chứng), ca tương tự, ca ngoại lệ rồi ghi bằng tu-hoc ca-thu."), b
    if c == "ca-thu":
        b, chu = th.ca_thu(k, a.ma, a.loai_ca, not a.truot, a.bang_chung, a.doi_chung)
        return f"Đã ghi {th.CA[a.loai_ca.strip().upper().replace('-', '_')]} của {b['ma']}: {'trượt' if a.truot else 'đạt'}. {chu}", b
    if c == "tai-dien":
        b = th.tai_dien(k, a.ma, a.su_viec, (a.nguon or "TU_PHAT_HIEN").upper())
        return f"{b['ma']} tái diễn {b['tai_dien']} lần." + (" Đề nghị mở luồng 12G để sửa gốc." if th.can_sua_goc(b) else ""), b
    if c == "duyet":
        b = th.duyet(k, a.ma, a.nguoi, a.bang_chung)
        return f"{b['ma']} đã được duyệt, có hiệu lực từ bây giờ.", b
    if c == "ngung":
        b = th.ngung(k, a.ma, a.ly_do, a.khoi_phuc)
        return f"{b['ma']} đã ngừng, không còn áp vào bước nào.", b
    if c == "bai-hoc":
        ds = [k.lay(a.ma)] if a.ma else [b for b in k.bai.values() if (not a.skill or a.skill in b["skill"]) and (not a.trang_thai or th.chuan(a.trang_thai) == th.chuan(b["trang_thai"]))]
        return "\n".join(_mot(b) for b in ds) or "Chưa có bài học nào.", {"bai_hoc": ds}
    if c == "no":
        no = th.quet_no(k, So(v, a.phien), k.phien)
        return "\n".join(f"- Phiên {p}: {x['ly_do']}. Việc: {', '.join(x['viec']) or 'không ghi trong sổ'}" + "".join(f"\n  {t['id']}: {t['mo_ta']}" for t in x["tin_hieu"]) for p, x in no.items()) or "Không phiên nào còn nợ phiếu.", {"no": no}
    if c == "chi-so":
        s = th.chi_so(k, So(v, a.phien))
        return doan_bao_cao(s), s
    if c == "gop":
        ds = th.gop(k)
        return "\n".join(f"**{x['skill']}** ({x['viec']})" + "".join(f"\n  | {b['ma']} | {b['ngay_duyet']} | Khi {b['khi_gap']} thì {b['thuc_hien']} | {b['nguon']} |" for b in x["bai"]) for x in ds) or "Chưa có bài học nào đủ điều kiện gộp vào Skill.", {"gop": ds}
    if c == "nap-dl35":
        d = json.loads(Path(a.tep).read_text(encoding="utf-8-sig"))
        dong = th.doc_anh_dl35(d)
        k.ghi("NAP_DL35", {"ngay_doc": d.get("ngay_doc") or v.ngay().isoformat(), "dong": dong})
        lech = [f"{b['ma']} (máy {b['trang_thai']}, DL35 {b['lech_dl35']})" for b in k.bai.values() if b.get("lech_dl35")]
        return f"Đã nạp {len(dong)} bài học từ DL35, {sum(x['trang_thai'] in th.HIEU_LUC for x in dong)} bài có hiệu lực." + (f" Lệch, giữ bản ở máy và phải hỏi: {'; '.join(lech)}." if lech else ""), {"so": len(dong), "lech": lech}
    if c == "xuat-dl35":
        p, bs, ps = th.xuat_dl35(k)
        return f"Chờ đưa lên DL35: {len(bs)} bài học, {len(ps)} phiếu. Tệp ở {p}. Đưa lên xong, đọc lại đúng thì ghi tu-hoc da-day --bang-chung.", {"thu_muc": str(p), "bai_hoc": bs, "phieu": ps}
    if c == "da-day":
        _, bs, ps = th.xuat_dl35(k)
        if len(th.chuan(a.bang_chung)) < 8:
            raise LoiHCNS("Ghi bằng chứng đã đọc lại trên DL35: vùng ô, số dòng.")
        th.chan_rieng(a.bang_chung)
        if bs or ps:
            k.ghi("DA_DAY", {"ma": bs + ps, "bang_chung": th.cat(a.bang_chung, 300)})
        return f"Đã ghi nhận {len(bs)} bài học, {len(ps)} phiếu có trên DL35.", {"ma": bs + ps}
    raise LoiHCNS(f"Chưa có lệnh tu-hoc {c}.")


def doan_bao_cao(s: dict) -> str:
    """Mục Tự học trong báo cáo tuần, tháng. Chưa đo thì nói chưa có dữ liệu, không ghi 0%."""
    phu = "Chưa có dữ liệu đo" if not s["phien_co_ket_qua"] else f"{s['phien_co_phieu']}/{s['phien_co_ket_qua']} phiên"
    ra = [f"- Phiên có kết quả đã có phiếu rút kinh nghiệm: {phu}. Còn nợ: {s['no']} phiên.",
          f"- Tín hiệu lỗi, góp ý đã xử lý: {s['tin_hieu_da_xu_ly']}. Bài học mới hoặc vừa đổi: {s['bai_hoc_moi']}.",
          "- Bài học theo trạng thái: " + ("; ".join(f"{t.lower()} {n}" for t, n in s["trang_thai"].items()) or "chưa có") + "."]
    if s["ty_le"]:
        ra.append("- Tỷ lệ tái phạm: " + "; ".join(f"{m} {x}" for m, x in s["ty_le"].items()) + ".")
    if s["cho_duyet"]:
        ra.append(f"- Chờ chị duyệt: {', '.join(s['cho_duyet'])}.")
    if s["can_sua_goc"]:
        ra.append(f"- Đã nhắc mà vẫn lặp lỗi, cần sửa gốc: {', '.join(s['can_sua_goc'])}.")
    if s["cho_day"]:
        ra.append(f"- Chưa đưa lên DL35: {', '.join(s['cho_day'])}.")
    return "\n".join(ra)
