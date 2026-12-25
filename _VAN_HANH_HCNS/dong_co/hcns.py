"""Bộ lệnh vận hành HCNS. Claude chạy các lệnh này theo Skill `hcns`; chị không cần gõ.

Xem mọi lệnh: hcns.py --help. Thử trên dữ liệu giả: thêm --thu <tên vùng thử>.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bang  # noqa: E402
import bao_cao  # noqa: E402
import bien_tap  # noqa: E402
import ket_noi as kn  # noqa: E402
import lenh_tac_nhan as tn  # noqa: E402
import lenh_tu_hoc  # noqa: E402
import quy_trinh as qt  # noqa: E402
import tu_hoc as th  # noqa: E402
import tuyen_dung as td  # noqa: E402
from nen import XUONG, LoiHCNS, Vung, bam_tep, ghi_chan, ngay_vn, ten_don_vi  # noqa: E402
from so import TT, So, phuc_hoi, tu_sao_luu  # noqa: E402

CHI_XEM = {"danh-muc", "kiem-quy-trinh", "chon-luong", "xem-luong", "viec", "bang", "cho-duyet", "qua-han", "kiem-so", "phuc-hoi", "sinh-tai-lieu", "mo-ngay",
           "chot-ngay", "bao-cao"}


def tom_viec(so: So, w: dict) -> str:
    d = bang.dong(so, w)
    l = so.luong(w)
    ra = [f"**{w['ma']} – {w['tieu_de']}**", f"Đơn vị: {d['ten_dv']}. Quy trình: {w['luong']} {l['ten']}. Phụ trách: {w['phu_trach']}. Hạn: {d['han_vn']}.",
          f"Trạng thái: {d['trang_thai']}" + (" (quá hạn)" if d["qua_han"] else "") + f". Bước tiếp theo: {d['tiep']}. Chờ: {d['cho_ai']}.",
          f"Lần cập nhật: {w['lan']}. Hồ sơ: {so.v.goc / d['ho_so']}"]
    if w.get("mat") == "M3":
        ra.append(f"Mức mật M3: lưu mọi tệp, kể cả bản nháp, ở {so.v.han_che / w['ma']}")
    return "\n".join(ra)


def chi_tiet_buoc(so: So, w: dict) -> str:
    ra = []
    if w["trang_thai"] in ("MOI", "DANG_XU_LY", "TRA_LAI") and not so._viec_cho(w):
        k, cb = th.mo(so.v, so.phien)
        ra += [cb] if cb else []
        for b in so.buoc_san_sang(w):
            ra.append(f"\nBước {b['ma']} – {b['ten']} ({qt.LOAI[b['loai']]}{', được bỏ qua khi có lý do' if b['tuy_chon'] else ''})\n"
                      f"- Người hoặc Skill: {qt.ten_nguoi(b['quyen'], w['don_vi'], w.get('ne_tranh', ())) if b['loai'] == 'DUYET' else b['ai']}\n- Dữ liệu nhận: {b['du_lieu']}\n- Thao tác, quy tắc: {b['thao_tac']}\n"
                      f"- Kết quả: {b['ket_qua']}{' (phải có tệp đã biên tập)' if b['tep'] else ''}\n- Kiểm tra: {b['kiem']}\n- Khi lỗi: {b['loi']}" + ("\n" + cd if (cd := kn.chi_dan(so, w, b)) else "") + ("\n" + bh if k and (bh := th.in_buoc(k, w["luong"], b)) else ""))
    if w["duyet"]:
        ra.append("\nQuyết định: " + "; ".join(f"{x['buoc']} {x['nguoi']} – {x['quyet_dinh']}" + (" (hết hiệu lực)" if x["het_hieu_luc"] else "") for x in w["duyet"]))
    if w["vong"]:
        ra.append("\nKết quả tuyển dụng: " + "; ".join(f"{x['luot']} {x['vong']} {x['ket_qua']}" for x in w["vong"]))
    return "\n".join(ra)


def lam(a: argparse.Namespace) -> tuple[str, dict]:
    v = Vung(a.thu, a.vung)
    c = a.lenh
    if c == "tu-hoc":
        return lenh_tu_hoc.lam(a)
    if c == "phuc-hoi":
        return (tu_sao_luu(v) if a.tu_sao_luu else phuc_hoi(v)), {}
    if c == "danh-muc":
        ra = []
        for m, n in sorted(qt.nhom().items()):
            ra.append(f"\n**{m}. {n['ten']}**")
            ra += [f"- {k} {l['ten']}. Khi: {l['kich_hoat']}. Không dùng: {l['loai_tru']}." for k, l in qt.tat_ca().items() if l["nhom"] == m]
        return "\n".join(ra).strip(), {}
    if c == "kiem-quy-trinh":
        loi = qt.kiem()
        return "\n".join(loi) or f"Đặc tả đạt: {len(qt.nhom())} nhóm, {len(qt.tat_ca())} luồng.", {"loi": loi}
    if c == "chon-luong":
        g = qt.chon_luong(a.cau, 4)
        return ("Gợi ý theo từ khóa, đọc phần Khi và Không dùng rồi mới chọn:\n" + "\n".join(
            f"- {m} {qt.luong(m)['ten']}. Khi: {qt.luong(m)['kich_hoat']}. Không dùng: {qt.luong(m)['loai_tru']}." for m, _ in g)) if g else \
            "Không khớp từ khóa nào. Xem danh-muc rồi chọn, hoặc hỏi chị một câu.", {"goi_y": g}
    if c == "xem-luong":
        l = qt.luong(a.ma)
        return "\n".join([f"**{l['ma']} {l['ten']}** (bản {l['phien_ban']})", f"Mục tiêu: {l['muc_tieu']}", f"Khi: {l['kich_hoat']}. Không dùng: {l['loai_tru']}.", f"Kết thúc khi: {l['ket_thuc']}",
                          *([f"Điểm chờ: {l['cho']}"] if l.get("cho") else []),
                          *[f"Thẩm quyền chưa chốt, phải nói rõ khi trình: {b['ma']} {b['ten']} – {qt.ten_nguoi_moi_noi(b)} ({r['NGUON'].split(';')[0]}: {r['TRANG_THAI_NGUON']})" for b, r in qt.quyen_chua_chot(l)], "Đầu vào:", *[f"- {' | '.join(x)}" for x in l["dau_vao"]],
                          "Đơn vị: ghi CHUNG được khi việc áp dụng cho cả ba nơi" if l.get("dung_chung") else "Đơn vị: tách từng đơn vị, mỗi đơn vị một việc", "Bước:", *[f"- {b['ma']} [{b['loai']}{'+' if b['tep'] else ''}{'?' if b['tuy_chon'] else ''}] {b['ten']} – {b['ai']} (sau {', '.join(b['sau']) or 'đầu'})" for b in l["buoc"]]]), {}
    if c == "sinh-tai-lieu":
        import tai_lieu
        return tai_lieu.sinh(), {}
    if c in ("tac-nhan", "kiem-tac-nhan", "kiem-ket-noi", "sinh-tac-nhan"):
        return tn.lam(None, a)
    if c == "bien-tap" and not a.loai_tai_lieu:
        if a.sua:
            print(f"Đã sửa an toàn {bien_tap.sua_an_toan(Path(a.tep))} dòng.")
        return _bao_bien_tap(bien_tap.kiem_tep(Path(a.tep)))
    so = So(v, a.phien)
    if c in tn.LENH:
        return tn.lam(so, a)
    if c == "kiem-so":
        k = so.kiem_so()
        return (f"Sổ việc toàn vẹn: {k['su_kien']} sự kiện, {k['viec']} việc." if not k["loi"] else "Sổ có lỗi:\n" + "\n".join(f"- {x}" for x in k["loi"])), k
    if c == "bien-tap":
        if a.sua:
            bien_tap.sua_an_toan(Path(a.tep))
        dien, hong = 0, []
        if a.da_ra and Path(a.tep).suffix.lower() == ".xlsx" and Path(a.tep).is_file():
            import tinh_o
            dien, hong = tinh_o.dien(Path(a.tep))
        k = bien_tap.kiem_tep(Path(a.tep))
        chu, dl = _bao_bien_tap(k)
        if k["loi"]:
            raise LoiHCNS(chu)
        if not a.da_ra:
            raise LoiHCNS("Máy không thấy lỗi cứng. Muốn xác nhận thì rà văn phong theo Skill bien-tap-tieng-viet rồi ghi --da-ra: đã rà gì, sửa gì.")
        bam = bam_tep(Path(a.tep))
        if bam not in so.bien_tap:
            so.ghi("BIEN_TAP", "TEP", {"bam": bam, "tep": Path(a.tep).name, "loai": a.loai_tai_lieu, "da_ra": a.da_ra, "canh_bao": len(k["canh_bao"])})
        them = f" Máy đã điền kết quả cho {dien} ô công thức, công thức giữ nguyên." if dien else ""
        if hong:
            them += f" Còn {len(hong)} ô máy không tính được ({'; '.join(hong[:3])}): mở bằng Excel, bấm Lưu rồi biên tập lại."
        return f"Đã xác nhận biên tập “{Path(a.tep).name}”: 0 lỗi, {len(k['canh_bao'])} cảnh báo.{them}", dl
    if c == "yeu-cau":
        return f"Mã yêu cầu: {(m := so.tao_yeu_cau(a.noi_dung))}", {"ma": m}
    if c == "nhan":
        w, tt = so.nhan(a.viec, a.luong, bang.loc_dv(a.don_vi) if a.don_vi else "", a.doi_tuong, a.ky, a.han, a.nguon_han, a.phu_trach, a.nguon, a.yeu_cau, a.bang_chung,
                        a.phu_thuoc.split(",") if a.phu_thuoc else [], a.khac_viec, a.dl33, a.tu_viec, a.viec_cha)
        dau = {"MOI": "Đã nhận việc mới.", "DA_CO": "Việc này đã có trong sổ, không tạo bản trùng.", "DA_DONG": "Việc này đã đóng. Muốn làm tiếp thì mở lại kèm lý do."}[tt]
        return f"{dau}\n{tom_viec(so, w)}\n{chi_tiet_buoc(so, w)}", {"ma": w["ma"], "tinh_trang": tt}
    if c == "viec":
        w = so.lay(a.ma)
        return tom_viec(so, w) + "\n" + chi_tiet_buoc(so, w), {"viec": w}
    if c == "bang":
        ds = bang.cac_dong(so, mo=None if a.tat_ca else True, don_vi=bang.loc_dv(a.don_vi) if a.don_vi else "", cong_ty=a.cong_ty.upper(), phu_trach=a.phu_trach,
                           trang_thai=a.trang_thai.upper(), nhom=a.nhom)
        them = [f"Bảng mở bằng trình duyệt: {bang.ghi_html(so)}"]
        if a.excel:
            them.append(f"Bản Excel để in: {bang.ghi_excel(so)}")
        return bang.bang_md(ds) + "\n\n" + "\n".join(them), {"viec": ds}
    if c == "cho-duyet":
        return bang.cho_duyet_md(so), bang.cho_duyet(so)
    if c == "qua-han":
        ds = bang.cac_dong(so, qua_han=True)
        kh = [d for d in bang.cac_dong(so, goc=True) if not d["han"]]
        con = sum(bool(d["viec_cha"]) for d in ds)
        return (f"Có {len(ds) - con} việc quá hạn" + (f", thêm {con} việc con" if con else "") + ".\n" + "\n".join(f"\n**{d['ma']} – {d['viec']}** ({d['ten_dv']}" + (f", việc con của {d['viec_cha']}" if d["viec_cha"] else "") + f")\n- Hạn {d['han_vn']}, quá {-d['con']} ngày. Phụ trách: {d['phu_trach']}\n"
                                                             f"- Đang: {d['trang_thai']}. Làm tiếp: {d['tiep']}. Chờ: {d['cho_ai']}" for d in ds) if ds else "Không có việc quá hạn trong sổ.") + \
            (f"\n\n{len(kh)} việc chưa có hạn nên chưa biết trễ hay không: {', '.join(d['ma'] for d in kh)}." if kh else ""), {"viec": ds}
    if c == "mo-ngay":
        s = bao_cao.mo_ngay(so)
        return s + f"\n\nBảng điều hành: {bang.ghi_html(so)}", {}
    if c == "chot-ngay":
        nd, moi, p = bao_cao.chot_ngay(so)
        bang.ghi_html(so)
        return nd + f"\n{'Đã ghi lần chốt.' if moi else 'Sổ không đổi từ lần chốt trước, không ghi thêm.'} Báo cáo: {p}", {"tep": p, "ghi_moi": moi}
    if c == "bao-cao":
        nd, p = bao_cao.bao_cao(so, a.ky, a.moc)
        return nd + f"\nBáo cáo: {p}", {"tep": p}
    if c == "ghi-nguon":
        bao_cao.ghi_nguon(so, a.nguon, not a.khong_doc_duoc, a.ghi_chu)
        return f"Đã ghi tình trạng nguồn {a.nguon.upper()}.", {}
    if c == "phan-hoi":
        n = bao_cao.phan_hoi(so, a.ma_loi, a.noi_dung, a.viec)
        return f"Đã ghi phản hồi. Loại lỗi này gặp {n} lần." + (" Đủ điều kiện mở luồng 12G để sửa gốc." if n >= 2 else ""), {"lan": n}
    if c == "cv-quet":
        k = td.quet(so, a.dot, a.thu_muc, a.toan_kho)
        p = v.tuyen_dung / a.dot
        return (p / "KET_QUA_QUET.md").read_text(encoding="utf-8") + f"\nDanh sách tệp cần xử lý (hạn chế): {p / '_M3' / 'tep_can_xu_ly.csv'}", k
    if c == "cv-bang":
        k = td.bon_bang(so, a.dot, a.danh_muc, a.ket_qua, a.toan_kho)
        return (f"Bốn bảng đợt {a.dot}: {k['so_tep']} tệp, {k['so_nguoi']} ứng viên, {k['so_luot']} lượt. Đề xuất sơ vấn {len(k['de_xuat'])}, cần xử lý {len(k['can_xu_ly'])}, khớp tổng.\n"
                + ("Đề xuất sơ vấn: " + ", ".join(k["de_xuat"]) + "\n" if k["de_xuat"] else "") + "\n".join(f"- {m}: {t}. {l}" for m, t, l in k["can_xu_ly"]) + f"\nTệp: {k['tep']}"), \
            {x: y for x, y in k.items() if x != "bang"}
    # ---- các lệnh trên một việc ----
    ma = a.ma
    if c == "buoc-xong":
        w = so.lay(ma)
        b, (k, cb) = qt.buoc(so.luong(w), a.buoc.upper()), th.mo(v, a.phien)
        kiem = th.xac_nhan_buoc(k, w["luong"], b, w["ma"], a.bai_hoc) if k and w["buoc"].get(b["ma"], {}).get("tt") != "XONG" else {}
        if w["buoc"].get(b["ma"], {}).get("tt") != "XONG" and not a.chua_xac_minh:
            kn.kiem_qua_agent(so, w, b, a.tep, a.khong_qua_agent)
        w, moi = so.xong_buoc(ma, a.buoc, a.ket_qua, a.tep, a.bang_chung, a.lan, a.chua_xac_minh, a.khong_qua_agent)
        dau = "Đã ghi." + (th.ghi_ap_dung(k, w["ma"], b["ma"], kiem) if kiem else "") if moi else "Bước này đã xong từ trước, không ghi lại."
        dau += " " + cb if cb else ""
    elif c == "bo-qua":
        w, dau = so.bo_qua(ma, a.buoc, a.ly_do), "Đã ghi bước không áp dụng."
    elif c == "trinh":
        w = so.trinh(ma, a.buoc, a.can_quyet, a.tep, a.phuong_an, a.anh_huong, a.lan)
        t = so.lay(ma)["trinh"]
        dau = f"Đã trình {t['nguoi']}. Mục “Nói tiếp” chép đúng câu này, không tự đổi số bản: " + bang.cau_tra_loi(w["ma"], t["ban"], t["nguoi"], any(d["ma"] == w["ma"] for d in bang.cho_duyet(so)["chi"]))
    elif c == "duyet":
        uq = {"cua": a.thay_cho, "giay": a.giay_uy_quyen, "den": a.uy_quyen_den} if a.thay_cho else None
        w, dau = so.duyet(ma, a.nguoi, a.bang_chung, a.quyet_dinh, a.ban, a.lan, uq), "Đã ghi quyết định" + (" giả lập." if v.thu else ".")
    elif c == "tra-lai":
        w, dau = so.tra_lai(ma, a.nguoi, a.ly_do, a.ve_buoc), "Đã trả lại để sửa."
    elif c == "tu-choi":
        w, dau = so.tu_choi(ma, a.nguoi, a.ly_do, a.bang_chung, a.ban, a.lan), "Đã ghi từ chối" + (" giả lập." if v.thu else ".")
    elif c == "lam-lai":
        w, dau = so.lam_lai(ma, a.ve_buoc, a.ly_do), "Đã mở lại bước. Quyết định trên bản cũ hết hiệu lực ở các bước làm lại."
    elif c == "cho-bo-sung":
        w, dau = so.cho_bo_sung(ma, a.thieu, a.ai, a.dieu_kien), "Đã chuyển chờ bổ sung."
    elif c == "bo-sung":
        w, dau = so.bo_sung(ma, a.noi_dung), "Đã nhận bổ sung."
    elif c == "chan":
        w, dau = so.chan(ma, a.nguyen_nhan, a.cach_go, a.ai), "Đã ghi bị chặn."
    elif c == "go-chan":
        w, dau = so.go_chan(ma, a.bang_chung), "Đã gỡ chặn."
    elif c == "xac-minh":
        w, dau = so.xac_minh(ma, a.buoc, a.da_xong, a.bang_chung), "Đã ghi kết quả xác minh."
    elif c == "huy":
        w, dau = so.huy(ma, a.nguoi, a.ly_do), "Đã hủy việc."
    elif c == "mo-lai":
        w, dau = so.mo_lai(ma, a.ly_do, a.ve_buoc), "Đã mở lại việc."
    elif c == "hoan-tat":
        w, dau = so.hoan_tat(ma, a.ban_giao, a.lan), "Đã hoàn tất."
        if ch := so.luong(w).get("chuyen"):
            dau += " Việc có thể mở tiếp: " + "; ".join(ch) + "."
    elif c == "sua":
        tr = {k: x for k, x in {"han": a.han, "nguon_han": a.nguon_han, "phu_trach": a.phu_trach, "don_vi": bang.loc_dv(a.don_vi) if a.don_vi else None, "tieu_de": a.viec,
                                "doi_tuong": a.doi_tuong, "ky": a.ky, "phu_thuoc": [x.strip().upper() for x in a.phu_thuoc.split(",") if x.strip()] if a.phu_thuoc is not None else None,
                                "ne_tranh": [x.strip() for x in a.ne_tranh.split(",") if x.strip()] if a.ne_tranh is not None else None}.items() if x is not None}
        if not tr:
            raise LoiHCNS("Chưa nêu thông tin cần sửa.")
        w, dau = so.sua(ma, tr, a.ly_do), "Đã sửa thông tin việc."
    elif c == "phut":
        w, dau = so.ghi_phut(ma, a.tay, a.chuan_bi, a.thao_tac, a.kiem_sua), "Đã ghi thời gian đo."
    elif c == "cv-vong":
        w, dau = so.ghi_vong(ma, a.luot, a.vong, a.ket_qua, a.nguoi, a.bang_chung), "Đã ghi kết quả vòng."
    elif c == "cv-tiep-nhan":
        w, tt = td.tiep_nhan(so, ma, a.luot, a.ngay)
        dau = "Đã mở việc tiếp nhận nhân viên mới." if tt == "MOI" else "Việc tiếp nhận của lượt này đã có, không tạo lại."
    else:
        raise LoiHCNS(f"Chưa có lệnh {c}.")
    if c not in CHI_XEM:
        try:
            bang.ghi_html(so)
        except LoiHCNS as e:
            dau += f" Bảng điều hành chưa làm mới: {e}"
    return f"{dau}\n{tom_viec(so, w)}\n{chi_tiet_buoc(so, w)}", {"ma": w["ma"], "trang_thai": w["trang_thai"], "lan": w["lan"]}


def _bao_bien_tap(k: dict) -> tuple[str, dict]:
    ra = [f"“{k['tep']}”: {len(k['loi'])} lỗi phải sửa, {len(k['canh_bao'])} cảnh báo nên xem."]
    for ten, ds in (("Lỗi", k["loi"]), ("Cảnh báo", k["canh_bao"])):
        ra += [f"- {ten}, {x['vi_tri']}: {x['loai']}. “{x['trich']}”. Cách sửa: {x['cach']}." for x in ds[:40]]
    return "\n".join(ra), k


class _KhongGhiDe(argparse.Action):
    """Tham số ghi hai lần: loại nhận danh sách thì gộp bằng dấu chấm phẩy, loại khác thì báo lỗi. argparse vốn lặng lẽ chỉ giữ giá trị cuối."""
    GOP = {("nap-buoc", x) for x in ("tep", "nguon", "loc", "duyet")} | {("nap-dau-vao", x) for x in ("nguon", "duyet")}

    def __call__(self, parser, ns, gia_tri, ten=None):
        da = ns.__dict__.setdefault("_da_ghi", set())
        if self.dest in da:
            if (parser.prog.split()[-1], self.dest) not in self.GOP:
                parser.error(f"tham số {ten} ghi hai lần. Chỉ ghi một lần rồi chạy lại.")
            gia_tri = f"{getattr(ns, self.dest)};{gia_tri}"
        da.add(self.dest)
        setattr(ns, self.dest, gia_tri)


def bo_lenh() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="hcns", description="Bộ lệnh vận hành HCNS")
    chung = argparse.ArgumentParser(add_help=False)
    chung.add_argument("--thu", help="tên vùng thử, dữ liệu giả")
    chung.add_argument("--vung", help="thư mục vùng thử")
    chung.add_argument("--phien", help="mã phiên giả lập, chỉ dùng ở vùng thử")
    chung.add_argument("--json", action="store_true")
    s = p.add_subparsers(dest="lenh", required=True)

    def l(ten: str, mo_ta: str, *bat_buoc: str, **tuy: object):
        x = s.add_parser(ten, help=mo_ta, parents=[chung])
        for b in bat_buoc:
            x.add_argument(b if not b.startswith("--") else b, **({"required": True, "action": _KhongGhiDe} if b.startswith("--") else {}))
        for k, md in tuy.items():
            t = "--" + k.replace("_", "-")
            if md is False:
                x.add_argument(t, action="store_true")
            elif md is int or md is float:
                x.add_argument(t, type=md)
            else:
                x.add_argument(t, default=md, action=_KhongGhiDe)
        return x
    l("danh-muc", "các luồng")
    l("kiem-quy-trinh", "kiểm đặc tả")
    l("chon-luong", "gợi ý luồng theo câu", "cau")
    l("xem-luong", "xem một luồng", "ma")
    l("sinh-tai-lieu", "sinh tài liệu đọc từ đặc tả")
    l("phuc-hoi", "cắt dòng ghi dở sau sự cố, hoặc dựng lại sổ từ bản sao lưu", tu_sao_luu=False)
    l("kiem-so", "kiểm toàn vẹn sổ việc")
    l("bien-tap", "kiểm và xác nhận biên tập một tệp", "tep", loai_tai_lieu="", da_ra="", sua=False)
    l("yeu-cau", "tạo mã yêu cầu khi một câu có nhiều việc", "noi_dung")
    l("nhan", "nhận việc", "--viec", "--luong", don_vi="", doi_tuong="", ky="", han="", nguon_han="", phu_trach="HCNS", nguon="", yeu_cau="", bang_chung="", phu_thuoc="", khac_viec="",
      dl33="", tu_viec="", viec_cha="")
    l("viec", "xem một việc", "ma")
    l("bang", "bảng điều hành", don_vi="", cong_ty="", phu_trach="", trang_thai="", nhom="", tat_ca=False, excel=False)
    l("cho-duyet", "phiếu chờ duyệt")
    l("qua-han", "việc quá hạn")
    l("mo-ngay", "mở ngày")
    l("chot-ngay", "chốt ngày")
    x = l("bao-cao", "báo cáo kỳ", moc="")
    x.add_argument("ky", choices=["tuan", "thang"])
    l("ghi-nguon", "ghi tình trạng đọc nguồn", "nguon", "--ghi-chu", khong_doc_duoc=False)
    l("phan-hoi", "ghi lỗi hoặc góp ý", "--ma-loi", "--noi-dung", viec="")
    l("buoc-xong", "ghi bước đã xong", "ma", "buoc", ket_qua="", tep="", bang_chung="", lan=int, chua_xac_minh="", bai_hoc="", khong_qua_agent="")
    l("bo-qua", "bước không áp dụng", "ma", "buoc", "--ly-do")
    l("trinh", "trình duyệt", "ma", "buoc", "--can-quyet", tep="", phuong_an="", anh_huong="", lan=int)
    l("duyet", "ghi quyết định đồng ý", "ma", "--nguoi", "--bang-chung", quyet_dinh="Đồng ý", ban=int, lan=int, thay_cho="", giay_uy_quyen="", uy_quyen_den="")
    l("tra-lai", "ghi trả lại để sửa", "ma", "--nguoi", "--ly-do", ve_buoc="")
    l("tu-choi", "ghi người có quyền không chấp thuận", "ma", "--nguoi", "--ly-do", "--bang-chung", ban=int, lan=int)
    l("lam-lai", "mở lại từ một bước", "ma", "--ve-buoc", "--ly-do")
    l("cho-bo-sung", "chờ thông tin", "ma", "--thieu", "--ai", dieu_kien="")
    l("bo-sung", "đã nhận bổ sung", "ma", "--noi-dung")
    l("chan", "việc bị chặn", "ma", "--nguyen-nhan", "--cach-go", ai="")
    l("go-chan", "gỡ chặn", "ma", "--bang-chung")
    l("xac-minh", "xác minh bước chưa rõ kết quả", "ma", "buoc", "--bang-chung", da_xong=False)
    l("huy", "hủy việc", "ma", "--nguoi", "--ly-do")
    l("mo-lai", "mở lại việc đã đóng", "ma", "--ly-do", ve_buoc="")
    l("hoan-tat", "hoàn tất việc", "ma", "--ban-giao", lan=int)
    l("sua", "sửa thông tin việc", "ma", "--ly-do", han=None, nguon_han=None, phu_trach=None, don_vi=None, viec=None, doi_tuong=None, ky=None, phu_thuoc=None, ne_tranh=None)
    x = l("phut", "ghi thời gian đo thật", "ma")
    for k in ("--tay", "--chuan-bi", "--thao-tac", "--kiem-sua"):
        x.add_argument(k, type=float, required=True)
    l("cv-quet", "quét CV mới theo mốc", "--dot", "--thu-muc", toan_kho=False)
    l("cv-bang", "dựng bốn bảng tuyển dụng", "--dot", "--danh-muc", "--ket-qua", toan_kho=False)
    l("cv-vong", "ghi kết quả một vòng của lượt", "ma", "--luot", "--vong", "--ket-qua", "--nguoi", "--bang-chung")
    l("cv-tiep-nhan", "mở tiếp nhận khi ứng viên nhận lời", "ma", "--luot", "--ngay")
    tn.khai_bao(l)
    lenh_tu_hoc.khai_bao(l)
    return p


def _xep_tham_so(argv: list[str]) -> list[str]:
    """Cho phép đặt --thu, --vung, --phien, --json trước tên lệnh: nhiều phiên thật đã gõ như vậy và bị báo lỗi."""
    i = 0
    while i < len(argv) and argv[i].startswith("--"):
        if argv[i] == "--json" or re.match(r"--(?:thu|vung|phien)=", argv[i]):
            i += 1
        elif argv[i] in ("--thu", "--vung", "--phien"):
            i += 2
        else:
            break
    return argv[i:i + 1] + argv[:i] + argv[i + 1:] if 0 < i < len(argv) else argv


def main(argv: list[str] | None = None) -> int:
    for f in (sys.stdout, sys.stderr):
        f.reconfigure(encoding="utf-8")
    a = bo_lenh().parse_args(_xep_tham_so(list(sys.argv[1:] if argv is None else argv)))
    try:
        chu, dl = lam(a)
    except LoiHCNS as e:
        ma_loi = getattr(e, "ma", "") or ("VUOT_QUYEN" if str(e).startswith("Vượt quyền") else "")
        if ma_loi:
            ghi_chan(Vung(a.thu, a.vung), a.lenh, getattr(a, "ma", ""), ma_loi)
        print(json.dumps({"loi": str(e)}, ensure_ascii=False) if a.json else f"CHƯA LÀM: {e}")
        return 2
    # đường dẫn in ra tính từ thư mục gốc dự án, để chị bấm mở được ngay trong Claude Code
    chu = re.sub(re.escape(str(XUONG)) + r"[\\/]([^\s`”]+)", lambda m: m.group(1).replace("\\", "/"), chu)
    print(json.dumps(dl, ensure_ascii=False, default=str) if a.json else chu.strip())
    return dl.get("ma_thoat", 0) if isinstance(dl, dict) else 0  # lệnh kiểm thấy lỗi thì mã thoát khác 0, để bước kiểm trước phát hành dừng lại


if __name__ == "__main__":
    raise SystemExit(main())
