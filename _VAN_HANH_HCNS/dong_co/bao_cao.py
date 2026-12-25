"""Mở ngày, chốt ngày, báo cáo tuần và tháng. Mọi số đếm từ sổ việc; chưa đo thì để trống và ghi rõ."""
from __future__ import annotations

import calendar
from collections import Counter
from datetime import date, datetime, timedelta

import bang
import ket_noi as kn
import lenh_tu_hoc
import tu_hoc as th
from nen import CHUNG, DON_VI, LoiHCNS, bam_chu, chan_rieng, ghi_nguyen_tu, ngay_vn, ten_don_vi
from so import DONG, So, ngay_lam_viec_ke

THU = ("thứ Hai", "thứ Ba", "thứ Tư", "thứ Năm", "thứ Sáu", "thứ Bảy", "Chủ nhật")


def ghi_nguon(so: So, ma: str, doc_duoc: bool, ghi_chu: str) -> None:
    ma = ma.upper()
    if ma not in bang.NGUON_NGAY:
        raise LoiHCNS(f"Nguồn “{ma}” không có trong danh sách: {', '.join(bang.NGUON_NGAY)}.")
    if not ghi_chu:
        raise LoiHCNS("Ghi ngắn kết quả đọc: mốc dữ liệu, số dòng hoặc lý do không đọc được.")
    chan_rieng(ghi_chu)
    tt = "DOC_DUOC" if doc_duoc else "KHONG_DOC_DUOC"
    cu = so.nguon.get(ma, {})
    if (cu.get("ngay"), cu.get("tt"), cu.get("ghi_chu")) != (so.v.ngay().isoformat(), tt, ghi_chu):
        so.ghi("NGUON", ma, {"tt": tt, "ghi_chu": ghi_chu})


def _dong_ngan(d: dict) -> str:
    return f"{d['ma']} – {d['viec']} ({d['ten_dv']}; hạn {d['han_vn']}; {d['trang_thai'].lower()})"


def _muc(ten: str, ds: list[str], trong: str) -> str:
    return f"\n### {ten}\n" + ("\n".join(f"- {x}" for x in ds) if ds else trong)


def mo_ngay(so: So) -> str:
    nay = so.v.ngay()
    if nay.isoformat() not in so.mo_ngay:
        so.ghi("MO_NGAY", nay.isoformat(), {"mo": len(bang.cac_dong(so, goc=True))})
    ds, c, ng = bang.cac_dong(so, goc=True), bang.cho_duyet(so), bang.nguon_hom_nay(so)
    moi = [d for d in ds if so.viec[d["ma"]]["tao_luc"][:10] == nay.isoformat()]
    ba = bang.ba_viec(ds)
    chua = [n for n in ng if n["tt"] != "DUOC"]
    truoc = max((n for n in so.chot if n < nay.isoformat()), default="")
    ra = [f"## Mở ngày {THU[nay.weekday()]}, {ngay_vn(nay.isoformat())}",
          f"Đang mở {len(ds)} việc: {sum(d['qua_han'] for d in ds)} quá hạn, {sum(not d['viec_cha'] for d in c['chi'])} chờ chị quyết, {sum(d['tt'] == 'CHO_BO_SUNG' for d in ds)} chờ bổ sung, "
          f"{len(moi)} mới trong hôm nay."]
    if con := sum(bool(d["viec_cha"]) for d in c["chi"]):
        ra.append(f"Ngoài ra có {con} việc con chờ chị quyết, liệt kê ở mục Chờ chị quyết, không cộng vào số trên.")
    if ba:
        ra.append("\n### Nên làm trước")
        ra += [f"{i}. **{d['ma']} – {d['viec']}** ({d['ten_dv']}). Vì {d['ly_do']}. Làm tiếp: {d['tiep']}." for i, d in enumerate(ba, 1)]
    else:
        ra.append("\nKhông có việc nào cần chị xử lý ngay trong sổ.")
    ra.append(_muc("Quá hạn", [f"{_dong_ngan(d)}. Làm tiếp: {d['tiep']}" for d in ds if d["qua_han"]], "Không có."))
    if tre_con := [d for d in bang.cac_dong(so, qua_han=True) if d["viec_cha"]]:
        ra.append(_muc("Việc con quá hạn, không cộng vào số trên", [f"{_dong_ngan(d)}. Thuộc việc {d['viec_cha']}. Làm tiếp: {d['tiep']}" for d in tre_con], ""))
    ra.append(_muc("Chờ chị quyết", [f"{d['ma']} – {d['can_quyet']}" for d in c["chi"]], "Không có."))
    if chua:
        ra.append(_muc("Phạm vi chưa kiểm tra", [f"{n['ten']}: {n['mo_ta']}" for n in chua], ""))
        ra.append("\nCác số trên chỉ gồm việc đã vào sổ, chưa gồm nguồn vừa liệt kê.")
    k, cb = th.mo(so.v, so.phien)
    if k and (no := th.quet_no(k, so, so.phien)):
        ra.append(_muc("Phiên còn nợ phiếu rút kinh nghiệm", [f"Phiên {p}: {x['ly_do']}" for p, x in no.items()], ""))
    if k and (cd := [b for b in k.bai.values() if th.cho_nguoi_duyet(b)]):
        ra.append(_muc("Bài học chờ chị duyệt", [f"{b['ma']}: khi {b['khi_gap']} thì {b['thuc_hien']}" for b in cd], ""))
    if cb:
        ra.append("\n" + cb)
    if truoc:
        ra.append(f"\nLần chốt ngày gần nhất: {ngay_vn(truoc)}.")
    elif not so.chot:
        ra.append("\nChưa có lần chốt ngày nào trước đó.")
    return "\n".join(ra)


def _van_tay(so: So, d: dict) -> str:
    return bam_chu("|".join([str(d["dau_ngay"]), ",".join(d["moi"]), ",".join(d["mo_lai"]), ",".join(d["hoan_tat"]), ",".join(d["huy"])]
                            + [f"{m}:{so.viec[m]['trang_thai']}:{so.viec[m]['lan']}" for m in d["con_mo"]]))


def chot_ngay(so: So) -> tuple[str, bool, str]:
    """Trả (báo cáo, có ghi lần chốt mới không, đường tệp). Chạy lại khi sổ không đổi thì không ghi thêm."""
    nay = so.v.ngay()
    n = nay.isoformat()
    d = so.dem_ngay(n)
    if not d["khop"]:
        raise LoiHCNS("Đối soát ngày không khớp, chưa chốt. Chạy kiem-so để tìm chỗ lệch.")
    vt, cu = _van_tay(so, d), so.chot.get(n)
    moi = not cu or cu["van_tay"] != vt
    if moi:
        so.ghi("CHOT_NGAY", n, {"van_tay": vt, **{k: (len(v) if isinstance(v, list) else v) for k, v in d.items() if k != "con_mo"}})
    ds = bang.cac_dong(so)
    theo = {x["ma"]: x for x in bang.cac_dong(so, mo=None)}
    ten = lambda ms: [f"{m} – {theo[m]['viec']} ({theo[m]['ten_dv']})" for m in ms]
    chua_xm = [f"{w['ma']} bước {b}: {w['ly_do']}" for w in so.viec.values() if w["trang_thai"] not in DONG for b, s in w["buoc"].items() if s["tt"] == "CHUA_XAC_MINH"]
    ke = ngay_lam_viec_ke(nay)
    lan = so.chot[n]["lan_chot"]
    ra = [f"# Chốt ngày HCNS {ngay_vn(n)}", f"\nChốt lần {lan}, cập nhật lúc {so.chot[n]['luc'][11:16]}, giờ Việt Nam." + (" **Vùng thử, dữ liệu giả.**" if so.v.thu else ""),
          "\n## Đối soát", "| Đầu ngày | Mới | Mở lại | Hoàn tất | Hủy | Cuối ngày |", "|---|---|---|---|---|---|",
          f"| {d['dau_ngay']} | {len(d['moi'])} | {len(d['mo_lai'])} | {len(d['hoan_tat'])} | {len(d['huy'])} | {d['cuoi_ngay']} |",
          f"\n{d['dau_ngay']} + {len(d['moi'])} + {len(d['mo_lai'])} − {len(d['hoan_tat'])} − {len(d['huy'])} = {d['cuoi_ngay']}, khớp với sổ."]
    muc = lambda t, x, trong="Không có.": ra.append(_muc(t, x, trong).replace("\n### ", "\n## "))
    muc("Đã hoàn tất", ten(d["hoan_tat"]))
    muc("Việc mới", ten(d["moi"]))
    if d["mo_lai"]:
        muc("Mở lại", ten(d["mo_lai"]))
    if d["huy"]:
        muc("Đã hủy", [f"{x}. Lý do: {so.viec[m]['ly_do']}" for m, x in zip(d["huy"], ten(d["huy"]))])
    muc("Chờ quyết định", [f"{x['ma']} – {x['viec']}. Chờ: {x['cho_ai']}" for x in ds if x["tt"] == "CHO_DUYET"])
    muc("Chờ bổ sung hoặc bị chặn", [f"{x['ma']} – {x['tiep']}. Chờ: {x['cho_ai']}" for x in ds if x["tt"] in ("CHO_BO_SUNG", "BI_CHAN")])
    muc("Quá hạn", [_dong_ngan(x) for x in ds if x["qua_han"]])
    muc("Chưa xác minh được", chua_xm)
    if cho_nhan := [b for b in so.ban_giao.values() if b["ack_status"] == "DA_CHUYEN" and b["bat_buoc"] and not kn.thay_moi(so, b)]:
        muc("Bàn giao chưa có xác nhận", [f"{b['handoff_id']} của việc {b['ma']}. Chờ: {b['receiver']}" for b in cho_nhan])
    if loi := [r for r in so.chay.values() if r["kq"] == "LOI" and not r.get("da_xem")]:
        muc("Lần chạy tác nhân bị lỗi", [f"{r['run_id']} ({r['agent']}): {r['loi_ma']}" for r in loi])
    muc(f"Ưu tiên {THU[ke.weekday()]}, {ngay_vn(ke.isoformat())}", [f"{x['ma']} – {x['viec']}. Làm tiếp: {x['tiep']}" for x in bang.ba_viec(ds)], "Chưa có việc nào cần chị xử lý.")
    muc("Nguồn chưa kiểm tra hôm nay", [f"{x['ten']}: {x['mo_ta']}" for x in bang.nguon_hom_nay(so) if x["tt"] != "DUOC"])
    ra.append("\n## Nhật ký dùng chung\nChưa lưu lên Drive. Dòng nháp ẩn danh cho nhật ký phiên (DL35):\n")
    lam = Counter(theo[m]["ten_nhom"] for m in {so.viec[e["ma"]].get("viec_cha") or e["ma"] for e in so.sk if e["ngay"] == n and e["ma"] in theo})
    ra.append("| Ngày | Nhiệm vụ | Kết quả | Phần dang dở |\n|---|---|---|---|\n"
              f"| {ngay_vn(n)} | {'; '.join(f'{k}: {v} việc' for k, v in lam.most_common()) or 'Không phát sinh'} | Hoàn tất {len(d['hoan_tat'])}, mới {len(d['moi'])} | {d['cuoi_ngay']} việc còn mở |")
    p = so.v.bao_cao / "ngay" / f"{n}_chot_ngay.md"
    nd = "\n".join(ra) + "\n"
    ghi_nguyen_tu(p, nd)
    return nd, moi, str(p)


# ---------- báo cáo kỳ ----------
def khoang(so: So, loai: str, moc: str = "") -> tuple[date, date, str]:
    d = date.fromisoformat(moc) if moc else so.v.ngay()
    if loai == "tuan":
        a = d - timedelta(days=d.weekday())
        return a, a + timedelta(days=6), f"tuần từ {ngay_vn(a.isoformat())} đến {ngay_vn((a + timedelta(days=6)).isoformat())}"
    if loai == "thang":
        return d.replace(day=1), d.replace(day=calendar.monthrange(d.year, d.month)[1]), f"tháng {d:%m/%Y}"
    raise LoiHCNS("Kỳ báo cáo là tuan hoặc thang.")


def _cho_duyet_gio(so: So, a: str, b: str) -> list[float]:
    ra = []
    vao = {}  # từ lúc trình tới lúc có quyết định; bị chặn giữa chừng không phải là quyết định
    for e in so.sk:
        ma, loai = e["ma"], e["loai"]
        if loai == "TRINH":
            vao[ma] = datetime.fromisoformat(e["luc"])
        elif ma in vao and (loai in ("DUYET", "TU_CHOI") or loai == "LAM_LAI" and e["dl"].get("tt") == "TRA_LAI"):
            if a <= e["ngay"] <= b:
                ra.append((datetime.fromisoformat(e["luc"]) - vao[ma]).total_seconds() / 3600)
            del vao[ma]
        elif loai == "HUY" or loai == "LAM_LAI" and not e["dl"].get("giu_trinh"):
            vao.pop(ma, None)  # rút phiếu hoặc hủy việc: chưa ai quyết
    return ra


def so_vn(x: float, le: int = 1) -> str:
    s = f"{x:,.{le}f}".replace(",", " ").replace(".", ",").replace(" ", ".")
    return s[:-2] if le == 1 and s.endswith(",0") else s


def chi_so(so: So, a: date, b: date) -> list[dict]:
    """Mỗi chỉ số có định nghĩa, nguồn, tử số, mẫu số. Mẫu số bằng 0 thì để trống. Đếm việc gốc như phần đối soát; việc con nằm trong việc cha."""
    ta, tb = a.isoformat(), min(b, so.v.ngay()).isoformat()
    s = so.tai_ngay(tb)
    goc = [w for w in s.viec.values() if not w.get("viec_cha")]
    xong = [w for w in goc if w["trang_thai"] == "HOAN_TAT" and ta <= w.get("xong_ngay", "") <= tb]
    co_han = [w for w in xong if w["han"]]
    dung = [w for w in co_han if w["xong_ngay"] <= w["han"]]
    mo = [w for w in goc if w["trang_thai"] not in DONG]
    tre = [w for w in mo if w["han"] and w["han"] < tb]
    cho = _cho_duyet_gio(s, ta, tb)
    trinh = sum(e["loai"] == "TRINH" and ta <= e["ngay"] for e in s.sk)
    tra = sum(e["loai"] == "LAM_LAI" and e["dl"].get("tt") == "TRA_LAI" and ta <= e["ngay"] for e in s.sk)
    ph = Counter(x["ma_loi"] for x in s.phan_hoi if ta <= x["ngay"] and x.get("ma_loi"))
    lap = {k: v for k, v in ph.items() if v >= 2}
    do = [w["phut"] for w in xong if w["phut"]]
    tk = sum(p["tay"] - p["chuan_bi"] - p["thao_tac"] - p["kiem_sua"] for p in do)
    ty = lambda t, m: f"{so_vn(100 * t / m)}%" if m else "Chưa có dữ liệu tính"
    return [
        {"ten": "Hoàn thành đúng hạn", "gia_tri": ty(len(dung), len(co_han)), "tu": len(dung), "mau": len(co_han),
         "dn": "Việc hoàn tất trong kỳ, không muộn hơn hạn, trên số việc hoàn tất có hạn" + (f". {len(xong) - len(co_han)} việc hoàn tất không có hạn, không tính" if len(xong) > len(co_han) else "")},
        {"ten": "Quá hạn còn mở", "gia_tri": f"{len(tre)} việc", "tu": len(tre), "mau": len(mo), "dn": "Việc còn mở cuối kỳ đã qua hạn, trên tổng việc còn mở. Chỉ đếm việc gốc, không đếm việc con"},
        {"ten": "Thời gian chờ duyệt", "gia_tri": f"{so_vn(sum(cho) / len(cho))} giờ" if cho else "Chưa có dữ liệu tính", "tu": so_vn(sum(cho)) if cho else 0, "mau": len(cho),
         "dn": "Tổng giờ từ lúc trình tới lúc có quyết định, chia cho số lần quyết trong kỳ. Tính giờ liên tục, gồm cả ngày nghỉ"},
        {"ten": "Tỷ lệ trả lại", "gia_tri": ty(tra, trinh), "tu": tra, "mau": trinh, "dn": "Số lần bị trả lại trên số lần trình trong kỳ"},
        {"ten": "Lỗi tái diễn", "gia_tri": f"{len(lap)} loại lỗi" if ph else "Chưa có dữ liệu tính", "tu": len(lap), "mau": len(ph), "dn": "Loại lỗi được ghi từ hai lần trở lên, trên số loại lỗi đã ghi trong kỳ"},
        {"ten": "Phút tiết kiệm", "gia_tri": f"{so_vn(tk)} phút" if do else "Chưa có dữ liệu tính", "tu": so_vn(tk) if do else "", "mau": len(do),
         "dn": f"Phút làm thủ công trừ phút chuẩn bị, thao tác AI, kiểm tra và sửa. Đo được {len(do)}/{len(xong)} việc hoàn tất; việc chưa đo để trống"},
    ]


def bao_cao(so: So, loai: str, moc: str = "") -> tuple[str, str]:
    a, b, ten = khoang(so, loai, moc)
    nay = so.v.ngay()
    if a > nay:
        raise LoiHCNS("Kỳ này chưa bắt đầu.")
    den = min(b, nay)
    s = so.tai_ngay(den.isoformat())
    d = s.dem_ngay(den.isoformat(), a.isoformat())
    cs = chi_so(so, a, b)
    dv = []
    for m in [*DON_VI, CHUNG, "CAN-XAC-NHAN"]:
        ws = {k for k, w in s.viec.items() if w["don_vi"] == m}
        if ws or m in DON_VI:
            dv.append(f"| {ten_don_vi(m)} | {len(ws & set(d['moi']))} | {len(ws & set(d['hoan_tat']))} | {len(ws & set(d['con_mo']))} | "
                      f"{sum(1 for k in ws & set(d['con_mo']) if s.viec[k]['han'] and s.viec[k]['han'] < den.isoformat())} |")
    mo = [w for w in s.viec.values() if w["trang_thai"] not in DONG]
    can = [w for w in mo if w["trang_thai"] == "CHO_DUYET"]
    con = lambda w: f" (việc con của {w['viec_cha']})" if w.get("viec_cha") else ""
    lau = sorted((w for w in mo if not w.get("viec_cha")), key=lambda w: w["tao_luc"])[:5]
    ngay_chot = [n for n in so.chot if a.isoformat() <= n <= den.isoformat()]
    ra = [f"# Báo cáo HCNS {ten}", f"\nSố liệu tính đến hết ngày {ngay_vn(den.isoformat())}" + ("; kỳ chưa kết thúc." if den < b else ".") + (" **Vùng thử, dữ liệu giả.**" if so.v.thu else ""),
          f"\n**Kết luận:** hoàn tất {len(d['hoan_tat'])} việc, còn mở {d['cuoi_ngay']} việc, trong đó {cs[1]['tu']} việc quá hạn và {sum(not w.get('viec_cha') for w in can)} việc chờ quyết định.",
          "\n## Đối soát kỳ", "| Đầu kỳ | Mới | Mở lại | Hoàn tất | Hủy | Cuối kỳ |", "|---|---|---|---|---|---|",
          f"| {d['dau_ngay']} | {len(d['moi'])} | {len(d['mo_lai'])} | {len(d['hoan_tat'])} | {len(d['huy'])} | {d['cuoi_ngay']} |",
          "\n## Theo đơn vị", "| Đơn vị | Mới | Hoàn tất | Còn mở | Quá hạn |", "|---|---|---|---|---|", *dv,
          "\n## Chỉ số", "| Chỉ số | Giá trị | Tử số | Mẫu số | Cách tính |", "|---|---|---|---|---|",
          *[f"| {x['ten']} | {x['gia_tri']} | {x['tu']} | {x['mau']} | {x['dn']} |" for x in cs],
          f"\nNguồn của mọi chỉ số: sổ việc HCNS, từ {ngay_vn(a.isoformat())} đến {ngay_vn(den.isoformat())}. Đã chốt ngày {len(ngay_chot)} lần trong kỳ."]
    ra.append(_muc("Việc chờ quyết định", [f"{w['ma']} – {w['tieu_de']}{con(w)}. Chờ: {w['cho_ai']}" for w in can], "Không có.").replace("### ", "## "))
    ra.append(_muc("Năm việc mở lâu nhất", [f"{w['ma']} – {w['tieu_de']}, mở từ {ngay_vn(w['tao_luc'])}" for w in lau], "Không có.").replace("### ", "## "))
    k, cb = th.mo(so.v, so.phien)
    if k or cb:
        ra.append("\n## Tự học\n" + (cb or lenh_tu_hoc.doan_bao_cao(th.chi_so(k, so, a.isoformat(), den.isoformat()))))
    p = so.v.bao_cao / loai / f"{a.isoformat()}_{'tuan' if loai == 'tuan' else 'thang'}.md"
    nd = "\n".join(ra) + "\n"
    ghi_nguyen_tu(p, nd)
    return nd, str(p)


def phan_hoi(so: So, ma_loi: str, noi_dung: str, viec: str = "") -> int:
    if not ma_loi or not noi_dung:
        raise LoiHCNS("Phản hồi cần tên loại lỗi ngắn và mô tả ẩn danh.")
    chan_rieng(ma_loi, noi_dung)
    if viec:
        viec = so.lay(viec)["ma"]
    so.ghi("PHAN_HOI", viec or "CHUNG", {"ma_loi": ma_loi.strip().upper().replace(" ", "-"), "noi_dung": noi_dung, "viec": viec})
    return sum(x["ma_loi"] == so.phan_hoi[-1]["ma_loi"] for x in so.phan_hoi)
