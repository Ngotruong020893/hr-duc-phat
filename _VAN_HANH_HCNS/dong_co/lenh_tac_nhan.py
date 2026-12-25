"""Các lệnh giao việc cho tác nhân, bàn giao và tự động hóa. Được hcns.py gọi."""
from __future__ import annotations

import danh_muc as dm
import dieu_phoi as dp
import ket_noi as kn
from so import So

LENH = {"tac-nhan", "kiem-tac-nhan", "kiem-ket-noi", "tao-word", "sinh-tac-nhan", "nap-dau-vao", "cv-nap", "van-ban-nap", "nap-buoc", "chuoi", "chay-tiep", "giao", "nhan-ket-qua", "tra-loi", "thu-lai", "nhan-ban-giao", "tra-ban-giao",
        "cv-danh-gia", "tom-tat", "loi-tac-nhan", "tu-dong", "dang-bai"}


def khai_bao(l) -> None:
    l("tac-nhan", "danh mục tác nhân, hoặc phiếu của một tác nhân", ma="")
    l("kiem-tac-nhan", "kiểm chéo danh mục tác nhân, quy tắc, nguồn, hợp đồng")
    l("kiem-ket-noi", "kiểm mọi chỗ nối: đường gọi, Skill, quyền, nguồn, hợp đồng, bên nhận, vòng lặp, ca thử, phiên bản; xuất bản đồ kèm bằng chứng", ra="", so_viec="", chot=False, du=False)
    l("tao-word", "tạo tệp Word để trình ký từ đúng bản đã soát, đọc lại và so chữ", "ma")
    l("sinh-tac-nhan", "sinh .claude/agents, phiếu đặc tả, ma trận từ danh mục")
    l("nap-dau-vao", "nạp dữ liệu cho hàm (--ham <tên hàm>, chưa có --tep thì in khuôn), hoặc nạp cả phiếu đầu vào của một việc", "ma", tep="", ham="", nguon="", yeu_cau="", duyet="")
    l("cv-nap", "nạp hồ sơ ứng tuyển đã tiếp nhận vào việc 02B", "ma", "--danh-muc", "--cau-hinh", vi_tri_mo="")
    l("chuoi", "tình trạng từng hồ sơ trong chuỗi tác nhân", "ma")
    l("chay-tiep", "chạy hàm sẵn sàng, đóng gói việc cho Agent", "ma", toi_da=int)
    l("van-ban-nap", "nạp công văn đến (10B), ghi chép họp (10C) hoặc mô tả sự việc sai (12G) cho Agent đọc", "ma", "--tep")
    l("nap-buoc", "nạp dữ liệu cho Agent soạn hoặc Agent soát của một bước", "ma", "--buoc", yeu_cau="", tep="", nguon="", loc="", duyet="", ngay_ky="", nhom_viec="", cau_hinh="")
    l("giao", "giao một tác nhân", "ma", "--tac-nhan", doi_tuong="", buoc="")
    l("nhan-ket-qua", "nhận kết quả của một lần chạy", "ma", tep="")
    l("tra-loi", "người có quyền trả lời câu hỏi của tác nhân", "ma", "--nguoi", "--bang-chung", gia_tri="")
    l("thu-lai", "cho phép thử lại lần chạy lỗi", "ma", "--nguoi", "--ly-do")
    l("nhan-ban-giao", "bên nhận xác nhận đã nhận", "ma", "--nguoi", "--bang-chung")
    l("tra-ban-giao", "bên nhận trả lại", "ma", "--nguoi", "--ly-do")
    l("cv-danh-gia", "xuất kết quả đối chiếu cho bước lập bốn bảng", "ma", "--cau-hinh")
    l("tom-tat", "bảy mục trả lời chị", "ma")
    l("loi-tac-nhan", "lần chạy lỗi, câu hỏi đang chờ người")
    l("dang-bai", "xem trước, đăng hoặc hẹn giờ bài đã duyệt lên Page; đối chiếu; hủy lịch", "ma", gui=False, doi_chieu=False, huy="")
    x = l("tu-dong", "tự động hóa: xem, chạy thử, chạy, bật, tắt", tac_vu="", ky="", nguoi="", bang_chung="", dot="", thu_muc="", don_vi="")
    x.add_argument("viec", choices=["xem", "chay", "den-han", "bat", "tat", "theo-doi", "da-xem", "lenh-windows", "lam"])


def _dong_chuoi(x: dict) -> str:
    vai = dm.tac_nhan().get(x["agent"], {}).get("vai")
    ra = f"- {x['doi_tuong'] or (('Bước ' + x['buoc']) if vai or x['tinh_trang'] == 'CAN_NAP' else 'Cả việc')}: {dp.TEN_TT.get(x['tinh_trang'], 'đã đóng gói')}" + (f" ({x['agent']})" if x["agent"] else "")
    if x["cau_hoi"]:
        ra += f". {x['cau_hoi']}"
    if x["run_id"] and x["tinh_trang"] in ("CHO_NGUOI", "LOI", "GIAO", "DANG_CHAY"):
        ra += f". Mã lần chạy {x['run_id']}"
    return ra


def _goi_agent(so: So, ds: list[dict]) -> str:
    g = [x for x in ds if x["goi"]]
    if not g:
        return ""
    moi = all(dm.tac_nhan()[x["agent"]]["kieu"] == "AGENT" for x in g)
    cach = "Agent trả lời xong thì máy tự lưu kết quả vào gói; chưa thấy tệp `ket_qua.json` thì lưu nguyên văn JSON vào đó" if moi else "Lưu nguyên văn JSON Agent trả vào `ket_qua.json` cùng thư mục"
    return f"\n\nGọi Agent cho từng gói, lời giao chỉ gồm đường dẫn gói. {cach}, rồi chạy nhan-ket-qua <mã lần chạy>:\n" + \
        "\n".join(f"- Agent `{x['agent']}`: {(so.v.goc / x['goi'] / 'GOI.md').as_posix()}" for x in g)


def lam(so: So | None, a) -> tuple[str, dict]:
    c = a.lenh
    if c == "tac-nhan":
        if a.ma:
            t = dm.tac_nhan().get(a.ma) or dp._loi("UNKNOWN_AGENT", f"Không có tác nhân {a.ma}")
            return "\n".join(f"- {k}: {'; '.join(v) if isinstance(v, list) else v}" for k, v in t.items()), t
        ds = dm.tac_nhan().values()
        bat, ten = dm.che_do()["bat"], {"SOAT": "Agent soát", "SOAN": "Agent soạn"}
        return "\n".join(f"- {t['ma']} ({ten.get(t.get('vai'), 'Agent' if t['kieu'] == 'AGENT' else 'hàm')}, {'đang bật' if t['ma'] in bat else 'đang tắt'}, {', '.join(t['buoc'])}): {t['dau_ra']}" + (f". Chờ: {t['cho']}" if t["trang_thai"] != "SAN_SANG" else "") for t in ds), {"tac_nhan": list(ds)}
    if c == "kiem-tac-nhan":
        import kiem_ket_noi
        loi = dm.kiem() + [f"Kết nối {x['muc']}, {x['cho'] or x['nhom']}: {x['loi']}" for x in kiem_ket_noi.kiem() if x["muc"] != "P2" and x["nhom"] != "danh mục"]
        return "\n".join(loi) or f"Danh mục đạt: {len(dm.tac_nhan())} tác nhân, {len(dm.quy_tac())} quy tắc, {len(dm.nguon())} nguồn, không tham chiếu thiếu, trùng hay sai phiên bản.", {"loi": loi}
    if c == "kiem-ket-noi":
        import kiem_ket_noi
        chu, dl, ma = kiem_ket_noi.lenh(a)
        return chu, dl | {"ma_thoat": ma}
    if c == "sinh-tac-nhan":
        import sinh_tac_nhan
        return sinh_tac_nhan.sinh(), {}
    if c == "tao-word":
        import xuat_word
        return xuat_word.tao(so, a.ma)
    if c == "dang-bai":
        import dang_bai
        return dang_bai.lenh(so, a)
    if c == "tu-dong":
        import tu_dong
        return tu_dong.lenh(so, a)
    if c == "loi-tac-nhan":
        lo = [r for r in so.chay.values() if r["kq"] == "LOI" and not r.get("da_xem")]
        ch = [r for r in so.chay.values() if r["kq"] in dp.CHO_NGUOI]
        return f"{len(lo)} lần chạy lỗi, {len(ch)} câu hỏi đang chờ người trả lời." + "".join(f"\n- {r['run_id']} ({r['agent']}{', hồ sơ ' + r['doi_tuong'] if r['doi_tuong'] else ''}): {r['loi_ma']}. {r['cau_hoi']}" for r in lo + ch), {"loi": lo, "cho": ch}
    if c == "nap-dau-vao":
        if a.ham:
            tach = lambda s: [x.strip() for x in s.split(";") if x.strip()]  # noqa: E731
            v = dp.nap_ham(so, a.ma, a.ham, a.tep, tach(a.nguon), a.yeu_cau, tach(a.duyet))
            return f"Đã nạp dữ liệu cho {a.ham}. Bước sau: hcns chay-tiep {so.lay(a.ma)['ma']}", {"nguon": len(v["nguon"])}
        if not a.tep:
            dp._loi("MISSING_INPUT", "Nêu --ham <tên hàm> để nạp cho hàm, hoặc --tep <phiếu đầu vào>")
        v = dp.nap(so, a.ma, a.tep)
        return f"Đã nạp phiếu đầu vào: {len(v['nguon'])} nguồn, {len(v.get('doi_tuong', []))} hồ sơ.", {"nguon": len(v["nguon"])}
    if c == "van-ban-nap":
        v = dp.nap_van_ban(so, a.ma, a.tep)
        ag = dp.LUONG_VAN_BAN[so.lay(a.ma)["luong"]]
        return f"Đã nạp {len(v['nguon'])} nguồn. Bước sau: hcns giao {a.ma} --tac-nhan {ag}", {"nguon": len(v["nguon"]), "tac_nhan": ag}
    if c == "nap-buoc":
        def tach(s):
            return [x.strip() for x in s.split(";") if x.strip()]
        import soan_soat as ss
        cu = dp.kho(so, so.lay(a.ma)["ma"]) / "dau_vao.json"
        cu = dp.doc_json(cu) if cu.exists() else {"nguon": []}
        cu = {n["loai"] for n in cu["nguon"] if n["ref"] in cu.get("theo_buoc", {}).get(a.buoc.upper(), {}).get("tai_lieu_refs", [])}
        v = ss.nap_buoc(so, a.ma, a.buoc, a.yeu_cau, tach(a.tep), tach(a.nguon), tach(a.loc), tach(a.duyet), a.ngay_ky, a.nhom_viec, a.cau_hinh)
        tb = v["theo_buoc"][a.buoc.upper()]
        cho = [n["ref"] for n in v["nguon"] if n["ref"] in tb["tai_lieu_refs"] and n["trang_thai"] == "CHO_DUYET"]
        bot = sorted(cu - {n["loai"] for n in v["nguon"] if n["ref"] in tb["tai_lieu_refs"]})
        return f"Đã nạp bước {a.buoc.upper()} cho {tb['agent']}: {len(tb['tai_lieu_refs'])} tài liệu" + (f", {len(tb['ban'])} bản cần soát, máy tìm thấy {tb['so_phat_hien']} phát hiện" if "so_phat_hien" in tb else f", {len(tb['buoc_truoc_refs'])} kết quả bước trước") + "." + \
            (f"\nLần nạp trước có {', '.join(bot)}, lần này không có. Còn cần thì nạp lại kèm đủ --nguon, --tep." if bot else "") + \
            (f"\nNguồn chưa duyệt, chỉ dùng để dự thảo: {', '.join(cho)}. Đã có người duyệt thì nạp lại với --duyet “LOẠI=ai duyệt, lúc nào”." if cho else "") + \
            f"\nBước sau: hcns giao {so.lay(a.ma)['ma']} --tac-nhan {tb['agent']} --buoc {a.buoc.upper()}", {"theo_buoc": tb}
    if c == "cv-nap":
        v = dp.nap_cv(so, a.ma, a.danh_muc, a.cau_hinh, a.vi_tri_mo)
        dung = [d for d in v["doi_tuong"] if d.get("dung")]
        return f"Đã nạp {len(v['doi_tuong'])} hồ sơ, {len(v['doi_tuong']) - len(dung)} hồ sơ đọc được." + "".join(f"\n- {d['ma']}: {d['dung']}" for d in dung), {"doi_tuong": v["doi_tuong"]}
    if c in ("chuoi", "chay-tiep"):
        ds = dp.chuoi(so, a.ma) if c == "chuoi" else dp.chay_tiep(so, a.ma, a.toi_da or 4)
        return f"Việc {so.lay(a.ma)['ma']}:\n" + "\n".join(_dong_chuoi(x) for x in ds) + _goi_agent(so, ds), {"chuoi": ds}
    if c == "giao":
        kieu = (dm.tac_nhan().get(a.tac_nhan) or dp._loi("UNKNOWN_AGENT", f"Không có tác nhân {a.tac_nhan}"))["kieu"]
        r, tt = dp.chay_ham(so, a.ma, a.tac_nhan, a.doi_tuong) if kieu == "HAM" else dp.giao(so, a.ma, a.tac_nhan, a.doi_tuong, a.buoc)
        x = {"doi_tuong": r["doi_tuong"], "agent": r["agent"], "tinh_trang": {"DANG_CHAY": "GIAO", "ok": "XONG", "da_xac_nhan": "XONG", "LOI": "LOI"}.get(r["kq"], "CHO_NGUOI"), "cau_hoi": r["cau_hoi"],
             "run_id": r["run_id"], "buoc": r["buoc"], "goi": r["goi"] if r["kq"] == "DANG_CHAY" else ""}
        return ("" if tt == "MOI" else "Yêu cầu này đã có, không giao lần thứ hai.\n") + _dong_chuoi(x) + (f"\nKết quả: {r['artifact']}" if r.get("artifact") else "") + _goi_agent(so, [x]), {"lan_chay": r, "tinh_trang": tt}
    if c == "nhan-ket-qua":
        from pathlib import Path
        r, tt = dp.nhan(so, a.ma, Path(a.tep).read_text(encoding="utf-8-sig") if a.tep else None)
        import soan_soat as ss
        vai, them = dm.tac_nhan()[r["agent"]].get("vai"), ""
        if not vai and r["kq"] == "ok":
            them = f"\nBước sau: đọc tệp kết quả, rồi buoc-xong {r['ma']} {r['buoc']}. Bước kế tiếp tự nhận nội dung này khi nap-buoc."
        if vai == "SOAN" and (ds := ss.tep_nhap(so, r)):
            them = "\nBản nháp và phiếu kèm:" + "".join(f"\n- {p.as_posix()}" for p in ds)
            thieu = [x["muc"] for x in (dp.doc_json(so.v.goc / r["artifact"])["result"] or {}).get("con_thieu", [])]
            them += f"\nCòn trống: {'; '.join(thieu[:6])}. Hỏi chị cùng lúc, ghi rõ trong bản nháp." if thieu and r["kq"] == "ok" else ""
            them += f"\nBước sau: biên tập tiếng Việt, lưu bản cuối dạng .md hoặc bảng, ghi lệnh bien-tap, rồi buoc-xong {r['ma']} {r['buoc']}. Tệp Word để trình ký chỉ tạo bằng tao-word sau khi soát đạt." if r["kq"] == "ok" else f"\nChưa đủ để ghi xong bước. Hỏi người có dữ liệu, rồi nap-buoc {r['ma']} --buoc {r['buoc']} kèm --yeu-cau “phần đã trả lời”. Chưa tạo tệp Word."
        elif vai == "SOAT":
            them = "\n" + ss.tom_tat_soat(so, r)
            them += (f"\nBước sau: buoc-xong {r['ma']} {r['buoc']}" + (", ghi được ngay trong phiên này." if r.get("chung_nhan") else ". Kết quả này do phiên chính chép lại nên cổng vẫn phải ghi ở phiên khác phiên soạn.")) if r["kq"] == "ok" else \
                "\n" + kn.sau_soat_loi(so, r)
        return ("Đã nhận" if tt == "MOI" else "Kết quả này đã nhận từ trước, không ghi lại") + f": {r['run_id']} – {dict(ok='đạt').get(r['kq'], 'chờ người trả lời')}." + (f" {r['cau_hoi']}" if r["cau_hoi"] else "") + f"\nTệp: {r['artifact']}" + them, {"lan_chay": r, "tinh_trang": tt}
    if c == "tra-loi":
        r = dp.tra_loi(so, a.ma, a.nguoi, a.bang_chung, a.gia_tri)
        return f"Đã ghi câu trả lời của {a.nguoi} cho {r['run_id']}." + (f" Vị trí: {r['gia_tri']}." if r["gia_tri"] else " Nạp lại phiếu đầu vào đã sửa rồi chạy tiếp."), {"lan_chay": r}
    if c == "thu-lai":
        dp.thu_lai(so, a.ma, a.nguoi, a.ly_do)
        r = so.chay[a.ma.strip()]
        return ("Đã ghi hướng xử lý của người có quyền. " + kn.sau_soat_loi(so, r) if r.get("vai") == "SOAT" and r["kq"] != "LOI" else "Đã cho phép thử lại. Chạy chay-tiep để giao lần mới."), {}
    if c in ("nhan-ban-giao", "tra-ban-giao"):
        b = dp.xac_nhan(so, a.ma, a.nguoi, c == "nhan-ban-giao", a.bang_chung if c == "nhan-ban-giao" else a.ly_do)
        return f"Bàn giao {b['handoff_id']}: {'đã nhận' if b['ack_status'] == 'DA_NHAN' else 'bị trả lại'}.", {"ban_giao": b}
    if c == "cv-danh-gia":
        return f"Đã xuất tệp đánh giá: {dp.xuat_danh_gia(so, a.ma, a.cau_hinh)}", {}
    return dp.tra_loi_mau(so, a.ma), {}
