"""Sổ việc: nơi duy nhất giữ trạng thái chính thức.

Sổ là chuỗi sự kiện chỉ ghi thêm (su_kien.jsonl). Trạng thái hiện tại tính lại từ chuỗi này, không lưu riêng,
nên không có hai nơi lệch nhau. Mỗi dòng mang mã băm của dòng trước để phát hiện dòng bị sửa hay mất.
"""
from __future__ import annotations

import json
import shutil
from datetime import date
from pathlib import Path

import quy_trinh as qt
from nen import (CHUNG, CXN_DON_VI, DON_VI, Khoa, LoiHCNS, Vung, bam_chu, bam_tep, chan_rieng, chuan, doc_ngay, giong, nfc,
                 ngay_vn)

TT = {
    "MOI": "Mới tiếp nhận", "DANG_XU_LY": "Đang xử lý", "CHO_BO_SUNG": "Chờ bổ sung", "CHO_DUYET": "Chờ duyệt",
    "TRA_LAI": "Trả lại để sửa", "BI_CHAN": "Bị chặn", "HOAN_TAT": "Hoàn tất", "DA_HUY": "Đã hủy",
}
DONG = {"HOAN_TAT", "DA_HUY"}
CHUYEN = {
    "MOI": {"DANG_XU_LY", "CHO_BO_SUNG", "CHO_DUYET", "BI_CHAN", "DA_HUY"},
    "DANG_XU_LY": {"CHO_BO_SUNG", "CHO_DUYET", "BI_CHAN", "HOAN_TAT", "DA_HUY"},
    "CHO_BO_SUNG": {"DANG_XU_LY", "BI_CHAN", "DA_HUY"},
    "CHO_DUYET": {"DANG_XU_LY", "TRA_LAI", "BI_CHAN", "DA_HUY"},
    "TRA_LAI": {"DANG_XU_LY", "CHO_BO_SUNG", "BI_CHAN", "DA_HUY"},
    "BI_CHAN": {"DANG_XU_LY", "CHO_DUYET", "DA_HUY"},
    "HOAN_TAT": {"DANG_XU_LY"}, "DA_HUY": {"DANG_XU_LY"},
}
NGUONG_GIONG = 0.6
THIEU_DON_VI = "Chưa rõ đơn vị áp dụng: Bao bì Hà Nội, Máy Hà Nội hay Máy TP.HCM"
KY_THUAT = {"CHAY", "KET_QUA", "TRA_LOI", "BAN_GIAO", "BG_XN", "TU_DONG"}


class So:
    def __init__(self, vung: Vung, phien: str | None = None):
        self.v = vung
        self.phien = vung.phien(phien)
        self.sk: list[dict] = []
        self.viec: dict[str, dict] = {}
        self.yeu_cau: dict[str, dict] = {}
        self.bien_tap: dict[str, dict] = {}
        self.nguon: dict[str, dict] = {}
        self.chot: dict[str, dict] = {}
        self.mo_ngay: dict[str, dict] = {}
        self.phan_hoi: list[dict] = []
        self.chay: dict[str, dict] = {}      # lần chạy Agent hoặc hàm, theo mã lần chạy
        self.ban_giao: dict[str, dict] = {}  # chuyển giao giữa các bước
        self.tu_dong: list[dict] = []        # lần chạy tự động và sự kiện đã nhận
        self.doc()

    # ---------- đọc ----------
    def doc(self) -> None:
        cu = self.viec
        self._doc_lai()
        for m, moi in list(self.viec.items()):  # giữ nguyên đối tượng cũ để nơi đang cầm việc thấy ngay dữ liệu mới
            if m in cu and cu[m] is not moi:
                cu[m].clear()
                cu[m].update(moi)
                self.viec[m] = cu[m]

    def _doc_lai(self) -> None:
        self.__dict__.update(sk=[], viec={}, yeu_cau={}, bien_tap={}, nguon={}, chot={}, mo_ngay={}, phan_hoi=[], chay={}, ban_giao={}, tu_dong=[])
        if not self.v.su_kien.exists():
            return
        truoc = ""
        dong = self.v.su_kien.read_text(encoding="utf-8").split("\n")
        for i, d in enumerate(dong):
            if not d.strip():
                continue
            try:
                e = json.loads(d)
            except json.JSONDecodeError:
                cuoi = not any(x.strip() for x in dong[i + 1:])
                raise LoiHCNS(f"Dòng {i + 1} của sổ việc bị {'ghi dở (có thể do mất điện)' if cuoi else 'hỏng'}. "
                              "Chạy lệnh phuc-hoi để sao lưu và cắt dòng dở; không sửa tay.") from None
            if e.get("truoc") != truoc or e.get("bam") != self._bam(e):
                raise LoiHCNS(f"Dòng {i + 1} của sổ việc không khớp chuỗi kiểm. Sổ đã bị sửa ngoài hệ thống; "
                              "chạy kiem-so để xem chi tiết, chưa ghi thêm gì.")
            truoc = e["bam"]
            self.sk.append(e)
            self._ap(e)

    @staticmethod
    def _bam(e: dict) -> str:
        return bam_chu(json.dumps({k: v for k, v in e.items() if k != "bam"}, ensure_ascii=False, sort_keys=True))

    def ghi(self, loai: str, ma: str, dl: dict, kiem=None) -> dict:
        """Ghi một sự kiện. Đọc lại sổ dưới khóa rồi mới ghi, sau đó đọc lại dòng vừa ghi để xác nhận.
        kiem: hàm chạy dưới khóa, sau khi đã đọc lại sổ; báo lỗi thì không ghi gì. Dùng để chống ghi trùng khi hai phiên cùng làm."""
        self.v.tao()
        if ma.upper() in self.viec:
            ma = ma.upper()
        with Khoa(self.v.su_kien):
            if self._so_dong_tren_dia() != len(self.sk):
                cu = self.viec.get(ma, {}).get("lan")
                self.doc()
                if loai == "TAO":
                    chac, nghi = self.tim_trung(dl["luong"], dl["don_vi"], dl["doi_tuong"], dl["ky"], dl["tieu_de"])
                    chac = None if dl.get("khac_viec") else chac or next(iter(nghi), None)
                    chac = next((w for w in self.viec.values() if dl.get("dl33") and w.get("dl33") == dl["dl33"]), chac)
                    if chac:
                        raise LoiHCNS(f"Phiên khác vừa nhận việc này: {chac['ma']} “{chac['tieu_de']}”. Không tạo bản trùng.")
                if loai in ("TAO", "YEU_CAU") and ma in (self.viec if loai == "TAO" else self.yeu_cau):
                    ma = self.dem_ma(ma.split("-")[0])
                if ma in self.viec and cu is not None and self.viec[ma]["lan"] != cu:
                    raise LoiHCNS(f"Việc {ma} vừa được phiên khác cập nhật. Em chưa ghi gì; xem lại việc rồi làm tiếp.")
            if kiem:
                kiem()
            gio = self.v.bay_gio()
            if self.sk and gio.date().isoformat() < self.sk[-1]["ngay"]:
                raise LoiHCNS(f"Giờ máy đang là {gio:%d/%m/%Y}, sớm hơn lần ghi cuối {ngay_vn(self.sk[-1]['ngay'])}. Kiểm lại ngày giờ máy; chưa ghi gì.")
            e = {"stt": len(self.sk) + 1, "luc": gio.isoformat(), "ngay": gio.date().isoformat(), "phien": self.phien,
                 "loai": loai, "ma": ma, "dl": dl, "truoc": self.sk[-1]["bam"] if self.sk else ""}
            e["bam"] = self._bam(e)
            dong = json.dumps(e, ensure_ascii=False)
            if self.sk and self.sk[-1]["ngay"] != e["ngay"]:
                _sao_luu(self.v, self.sk[-1]["ngay"])  # bản cuối của ngày trước, chụp trước khi ghi dòng đầu tiên của ngày mới
            with open(self.v.su_kien, "a", encoding="utf-8", newline="\n") as f:
                f.write(dong + "\n")
                f.flush()
            with open(self.v.su_kien, encoding="utf-8") as f:
                cuoi = f.read().rstrip("\n").rsplit("\n", 1)[-1]
            if cuoi != dong:
                raise LoiHCNS("Đọc lại sổ không thấy đúng dòng vừa ghi. Trạng thái: Chưa xác minh. Chạy kiem-so trước khi làm tiếp.")
            self.sk.append(e)
            self._ap(e)
            if e["stt"] % 10 == 0 or loai.startswith("CHOT"):
                _sao_luu(self.v, e["ngay"])
        return e

    def _so_dong_tren_dia(self) -> int:
        if not self.v.su_kien.exists():
            return 0
        return sum(1 for x in self.v.su_kien.read_text(encoding="utf-8").split("\n") if x.strip())

    # ---------- dựng trạng thái ----------
    def _ap(self, e: dict) -> None:
        loai, ma, dl = e["loai"], e["ma"], e["dl"]
        if loai == "YEU_CAU":
            self.yeu_cau[ma] = {"ma": ma, "noi_dung": dl["noi_dung"], "ngay": e["ngay"]}
            return
        if loai == "TAO":
            self.viec[ma] = {**dl, "ma": ma, "trang_thai": "MOI", "buoc": {}, "ban": [], "duyet": [], "lich_su": [], "ly_do": "",
                             "cho_ai": "", "tao_luc": e["luc"], "cap_nhat": e["luc"], "lan": 0, "phut": {}, "vong": [], "vuong": {}}
        elif loai == "BIEN_TAP":
            self.bien_tap[dl["bam"]] = {**dl, "luc": e["luc"], "phien": e["phien"]}
            return
        elif loai == "NGUON":
            self.nguon[ma] = {**dl, "luc": e["luc"], "ngay": e["ngay"]}
            return
        elif loai == "MO_NGAY":
            self.mo_ngay[ma] = {**dl, "luc": e["luc"]}
            return
        elif loai == "CHOT_NGAY":
            self.chot[ma] = {**dl, "luc": e["luc"], "lan_chot": self.chot.get(ma, {}).get("lan_chot", 0) + 1}
            return
        elif loai == "PHAN_HOI":
            self.phan_hoi.append({**dl, "luc": e["luc"], "ngay": e["ngay"]})
            return
        elif loai in KY_THUAT:  # trạng thái kỹ thuật: không đổi trạng thái việc, không tăng số lần cập nhật của việc
            self._ap_ky_thuat(e)
            return
        w = self.viec[ma]
        w["lan"] += 1
        w["cap_nhat"], w["phien_cuoi"] = e["luc"], e["phien"]
        cu = w["trang_thai"]
        moi = dl.get("tt")
        if moi:
            w["trang_thai"] = moi
        w["lich_su"].append({"luc": e["luc"], "ngay": e["ngay"], "phien": e["phien"], "loai": loai, "tu": cu, "thanh": w["trang_thai"],
                             "mo_ta": dl.get("mo_ta", "")})
        if loai == "BUOC":
            w["buoc"][dl["buoc"]] = {"tt": dl["kq"], "luc": e["luc"], "phien": e["phien"], "ket_qua": dl.get("ket_qua", ""),
                                     "bang_chung": dl.get("bang_chung", ""), "ban": dl.get("ban"), "agent": dl.get("agent") or {}, "khong_qua_agent": dl.get("khong_qua_agent", "")}
        elif loai == "BAN":
            w["ban"].append({k: dl[k] for k in ("so", "buoc", "tep", "bam", "luu")} | {"luc": e["luc"], "phien": e["phien"]})
        elif loai == "TRINH":
            w["trinh"] = {k: dl.get(k) for k in ("buoc", "ban", "bam", "can_quyet", "phuong_an", "anh_huong", "nguoi", "tep")} | {"luc": e["luc"]}
        elif loai in ("DUYET", "TU_CHOI"):
            w["duyet"].append({k: dl.get(k) for k in ("buoc", "ban", "bam", "nguoi", "quyet_dinh", "bang_chung", "gia_lap")}
                              | {"luc": e["luc"], "het_hieu_luc": ""})
            w["buoc"][dl["buoc"]] = {"tt": "XONG", "luc": e["luc"], "phien": e["phien"], "ket_qua": dl["quyet_dinh"],
                                     "bang_chung": dl["bang_chung"], "ban": dl.get("ban")}
            w["trinh"] = None
        elif loai == "LAM_LAI":
            for b in dl["buoc_mo"]:
                w["buoc"].pop(b, None)
                w.setdefault("mo_stt", {})[b] = e["stt"]  # kết quả Agent có trước mốc này không dùng cho lần làm mới
            for d in w["duyet"]:
                if d["buoc"] in dl["buoc_mo"] and not d["het_hieu_luc"]:
                    d["het_hieu_luc"] = dl["mo_ta"]
            if not dl.get("giu_trinh"):
                w["trinh"] = None
        elif loai == "SUA":
            w.update(dl["truong"])
        elif loai == "PHUT":
            w["phut"] = dl["phut"]
        elif loai == "VONG":
            w["vong"].append({k: dl[k] for k in ("luot", "vong", "ket_qua", "nguoi", "bang_chung")} | {"luc": e["luc"]})
        w["ly_do"] = dl.get("ly_do", "" if moi else w["ly_do"])
        w["cho_ai"] = dl.get("cho_ai", "" if moi else w["cho_ai"])
        w["dieu_kien"] = dl.get("dieu_kien", "" if moi else w.get("dieu_kien", ""))
        if moi in ("BI_CHAN", "CHO_BO_SUNG"):  # nhớ từng lý do đang vướng, gỡ cái nào mới mất cái đó
            if moi == "CHO_BO_SUNG":
                w["vuong"].pop("CHAN", None)
            if loai in ("CHAN", "THIEU"):
                w["vuong"][loai] = {k: w[k] for k in ("ly_do", "cho_ai", "dieu_kien")}
        elif moi:
            w["vuong"] = {}
        w["dem_tra_lai"] = w.get("dem_tra_lai", 0) + (1 if moi == "TRA_LAI" and cu != "TRA_LAI" else 0)
        if moi == "HOAN_TAT":
            w["xong_ngay"] = e["ngay"]
        if moi in DONG:  # việc đã đóng thì gói còn dở không còn ai chờ
            self._bo_goi_cu(lambda r: r["ma"] == ma)

    def _bo_goi_cu(self, dieu_kien) -> None:
        for r in self.chay.values():
            if r["kq"] == "DANG_CHAY" and dieu_kien(r):
                r.update(kq="THAY_THE", loi_ma="SUPERSEDED")

    def _ap_ky_thuat(self, e: dict) -> None:
        loai, dl = e["loai"], e["dl"]
        if loai == "CHAY":
            if dl.get("vai") == "SOAT":  # gói soát mới thay gói cũ chưa trả: kết quả gói cũ về sau bị từ chối, không còn hiện là đang chạy
                self._bo_goi_cu(lambda r: (r["ma"], r["buoc"], r["agent"], r["doi_tuong"]) == (e["ma"], dl["buoc"], dl["agent"], dl.get("doi_tuong", "")))
            self.chay[dl["run_id"]] = {**dl, "ma": e["ma"], "stt": e["stt"], "luc": e["luc"], "phien": e["phien"], "kq": "DANG_CHAY", "xong_luc": "", "loi_ma": "", "cau_hoi": ""}
        elif loai in ("KET_QUA", "TRA_LOI"):
            self.chay[dl["run_id"]].update({k: v for k, v in dl.items() if k != "run_id"} | {"xong_luc": e["luc"]})
        elif loai == "BAN_GIAO":
            self.ban_giao[dl["handoff_id"]] = {**dl, "ma": e["ma"], "luc": e["luc"], "nhan_luc": "", "bang_chung": "", "ly_do": ""}
        elif loai == "BG_XN":
            moc = "chuyen_luc" if dl["ack_status"] == "DA_CHUYEN" else "nhan_luc"
            for h in dl.get("handoff_ids") or [dl["handoff_id"]]:
                self.ban_giao[h].update({k: v for k, v in dl.items() if k not in ("handoff_id", "handoff_ids")} | {moc: e["luc"]})
        elif loai == "TU_DONG":
            self.tu_dong.append({**dl, "ma": e["ma"], "luc": e["luc"], "ngay": e["ngay"]})

    # ---------- tiện ích ----------
    def _kiem_lan(self, w: dict, lan: int | None) -> None:
        if lan is not None and w["lan"] != lan:
            raise LoiHCNS(f"Xung đột phiên bản ở {w['ma']}: chị đang xem lần {lan}, sổ đã ở lần {w['lan']}. Xem lại việc rồi ghi.")

    def lay(self, ma: str) -> dict:
        ma = (ma or "").strip().upper()
        if ma not in self.viec:
            gan = [m for m in self.viec if m.endswith(ma[-3:])] if len(ma) >= 3 else []
            raise LoiHCNS(f"Không thấy việc {ma} trong sổ." + (f" Có thể chị muốn hỏi: {', '.join(gan[:5])}." if gan else ""))
        return self.viec[ma]

    def luong(self, w: dict) -> dict:
        return qt.theo_don_vi(qt.luong(w["luong"]), w["don_vi"])

    def _doi(self, w: dict, moi: str) -> None:
        cu = w["trang_thai"]
        if moi != cu and moi not in CHUYEN[cu]:
            raise LoiHCNS(f"Việc {w['ma']} đang “{TT[cu]}”, không chuyển thẳng sang “{TT[moi]}” được.")

    @staticmethod
    def _lam_tiep(w: dict, xong: str = "") -> dict:
        """Trạng thái sau khi gỡ một vướng mắc (xong: CHAN, THIEU hoặc mã bước vừa xác minh). Còn vướng khác thì giữ nguyên vướng đó;
        hết vướng mà phiếu đang trình chưa ai quyết thì về lại Chờ duyệt, không rơi khỏi danh sách chờ."""
        if x := [b for b, s in w["buoc"].items() if s["tt"] == "CHUA_XAC_MINH" and b != xong]:
            return {"tt": "BI_CHAN", "ly_do": f"Bước {', '.join(x)} chưa xác minh", "dieu_kien": "Kiểm tra nơi nhận, rồi ghi kết quả bằng lệnh xac-minh"}
        for k, tt in (("CHAN", "BI_CHAN"), ("THIEU", "CHO_BO_SUNG")):
            if k != xong and k in w["vuong"]:
                return {"tt": tt, **w["vuong"][k]}
        t = w.get("trinh")
        return {"tt": "CHO_DUYET", "cho_ai": t["nguoi"], "ly_do": t["can_quyet"]} if t else {"tt": "DANG_XU_LY"}

    def _mo(self, w: dict) -> None:
        if w["trang_thai"] in DONG:
            raise LoiHCNS(f"Việc {w['ma']} đã {TT[w['trang_thai']].lower()}. Muốn làm tiếp thì mở lại kèm lý do.")

    def viec_con(self, ma: str) -> list[dict]:
        return [w for w in self.viec.values() if w.get("viec_cha") == ma]

    def dem_ma(self, dau: str) -> str:
        ngay = self.v.ngay().strftime("%y%m%d")
        n = sum(1 for m in (self.yeu_cau if dau == "YC" else self.viec) if m.startswith(f"{dau}-{ngay}-"))
        return f"{dau}-{ngay}-{n + 1:02d}"

    # ---------- nhận việc ----------
    def tim_trung(self, luong: str, don_vi: str, doi_tuong: str, ky: str, tieu_de: str) -> tuple[dict | None, list[dict]]:
        khoa = (luong, don_vi, chuan(doi_tuong), chuan(ky))
        chac, nghi = None, []
        for w in self.viec.values():
            k2 = (w["luong"], w["don_vi"], chuan(w["doi_tuong"]), chuan(w["ky"]))
            if khoa == k2 and (khoa[2] or khoa[3]):
                if chac is None or w["trang_thai"] not in DONG:
                    chac = w
            elif w["trang_thai"] not in DONG and w["don_vi"] in (don_vi, CXN_DON_VI) and giong(w["tieu_de"], tieu_de) >= NGUONG_GIONG \
                    and not (khoa[2] and k2[2] and khoa[2] != k2[2]) and not (khoa[3] and k2[3] and khoa[3] != k2[3]):
                nghi.append(w)
        return chac, nghi

    def nhan(self, tieu_de: str, luong: str, don_vi: str, doi_tuong: str = "", ky: str = "", han: str | None = None, nguon_han: str = "",
             phu_trach: str = "HCNS", nguon: str = "", yeu_cau: str = "", bang_chung: str = "", phu_thuoc: list[str] | None = None,
             khac_viec: str = "", dl33: str = "", tu_viec: str = "", viec_cha: str = "") -> tuple[dict, str]:
        """Trả (việc, tình trạng): MOI, DA_CO, DA_DONG."""
        tieu_de = " ".join(nfc(tieu_de).split())
        if len(chuan(tieu_de)) < 6:
            raise LoiHCNS("Tên việc quá ngắn. Ghi động từ và kết quả cần có, ví dụ “Soạn hợp đồng thử việc cho UV-012”.")
        chan_rieng(tieu_de, doi_tuong, nguon, bang_chung)
        l = qt.luong(luong)
        don_vi = (don_vi or CXN_DON_VI).upper()
        if don_vi == CHUNG:
            self._duoc_chung(l)
        elif don_vi not in DON_VI and don_vi != CXN_DON_VI:
            raise LoiHCNS(f"Đơn vị “{don_vi}” không có. Dùng: {', '.join(DON_VI)}; chưa rõ thì ghi {CXN_DON_VI}.")
        if l.get("chi_don_vi") and don_vi != CXN_DON_VI and don_vi not in l["chi_don_vi"]:
            raise LoiHCNS(f"Luồng {luong} chỉ dùng cho {', '.join(l['chi_don_vi'])}, không dùng cho {don_vi}.")
        if dl33:
            for w in self.viec.values():
                if w.get("dl33") == dl33:
                    return w, "DA_CO"
        chac, nghi = self.tim_trung(luong, don_vi, doi_tuong, ky, tieu_de)
        if chac and not khac_viec:
            return chac, "DA_DONG" if chac["trang_thai"] in DONG else "DA_CO"
        if nghi and not khac_viec:
            raise LoiHCNS("Nghi trùng với việc đang mở: " + "; ".join(f"{w['ma']} “{w['tieu_de']}”" for w in nghi[:3]) +
                          ". Đúng là việc khác thì ghi rõ khác ở điểm nào (--khac-viec).")
        if l.get("can_bang_chung_mo") and not bang_chung:
            raise LoiHCNS(f"Luồng {luong} chỉ mở khi có: {l['can_bang_chung_mo']}. Ghi bằng chứng (--bang-chung), chưa có thì chưa mở.")
        for p in [*(phu_thuoc or []), *([tu_viec] if tu_viec else [])]:
            self.lay(p)
        if viec_cha:
            cha = self.lay(viec_cha)
            self._mo(cha)
            if cha.get("viec_cha"):
                raise LoiHCNS(f"{cha['ma']} đã là việc con của {cha['viec_cha']}. Gắn việc mới vào việc gốc đó.")
            viec_cha = cha["ma"]
        if yeu_cau and yeu_cau not in self.yeu_cau:
            raise LoiHCNS(f"Không thấy mã yêu cầu {yeu_cau}.")
        han_iso = doc_ngay(han)
        ma = self.dem_ma("V")
        ma = self.ghi("TAO", ma, {"tieu_de": tieu_de, "luong": luong, "pb_luong": l["phien_ban"], "don_vi": don_vi, "doi_tuong": nfc(doi_tuong),
                             "ky": nfc(ky), "han": han_iso, "nguon_han": nguon_han or ("chưa có nguồn hạn" if han_iso else ""),
                             "phu_trach": phu_trach, "nguon": nfc(nguon), "yeu_cau": yeu_cau, "bang_chung_mo": nfc(bang_chung),
                             "phu_thuoc": phu_thuoc or [], "khac_viec": nfc(khac_viec), "dl33": dl33, "tu_viec": tu_viec, "viec_cha": viec_cha, "mat": l.get("mat", "")})["ma"]
        (self.v.ho_so / ma).mkdir(parents=True, exist_ok=True)
        if don_vi == CXN_DON_VI:
            self.cho_bo_sung(ma, THIEU_DON_VI, "HCNS", "Chị xác nhận đơn vị")
        return self.viec[ma], "MOI"

    @staticmethod
    def _duoc_chung(l: dict) -> None:
        if not l.get("dung_chung"):
            raise LoiHCNS(f"Luồng {l['ma']} phải tách từng đơn vị vì căn cứ hoặc người quyết khác nhau. Tạo mã yêu cầu chung rồi nhận mỗi đơn vị một việc.")

    def tao_yeu_cau(self, noi_dung: str) -> str:
        chan_rieng(noi_dung)
        nd = " ".join(nfc(noi_dung).split())
        for y in self.yeu_cau.values():
            if y["ngay"] == self.v.ngay().isoformat() and chuan(y["noi_dung"]) == chuan(nd):
                return y["ma"]
        ma = self.dem_ma("YC")
        return self.ghi("YEU_CAU", ma, {"noi_dung": nd})["ma"]

    def sua(self, ma: str, truong: dict, ly_do: str) -> dict:
        w = self.lay(ma)
        ma = w["ma"]
        self._mo(w)
        if not ly_do:
            raise LoiHCNS("Sửa thông tin việc cần ghi lý do hoặc căn cứ.")
        cho_phep = {"han", "nguon_han", "phu_trach", "don_vi", "tieu_de", "doi_tuong", "ky", "phu_thuoc", "ne_tranh"}
        if la := set(truong) - cho_phep:
            raise LoiHCNS(f"Không sửa được trường: {', '.join(la)}.")
        if "han" in truong:
            truong["han"] = doc_ngay(truong["han"])
        if truong.get("don_vi") == CHUNG:
            self._duoc_chung(self.luong(w))
        elif "don_vi" in truong and truong["don_vi"] not in DON_VI:
            raise LoiHCNS(f"Đơn vị “{truong['don_vi']}” không có. Dùng: {', '.join(DON_VI)}.")
        for p in truong.get("phu_thuoc", []):
            if p == ma or ma in self._chuoi_phu_thuoc(p):
                raise LoiHCNS(f"Không nối {ma} chờ {p} vì hai việc sẽ chờ lẫn nhau.")
        if "ne_tranh" in truong:
            if w["luong"] != "08A":
                raise LoiHCNS("Chỉ vụ khiếu nại, phản ánh mới ghi người phải tránh quyết định.")
            if w["trang_thai"] == "CHO_DUYET":
                raise LoiHCNS("Vụ đang trình người quyết. Rút bản trình bằng lệnh lam-lai, ghi người phải tránh, rồi trình lại.")
            ma_ne = [qt.ma_chuc(x) for x in truong["ne_tranh"]]
            if "" in ma_ne or "THIEU" in ma_ne:
                raise LoiHCNS("Người phải tránh ghi bằng chức danh: " + ", ".join(v for k, v in qt.CHUC.items() if k != "THIEU") + ".")
            truong["ne_tranh"] = ma_ne
        chan_rieng(*[str(x) for x in truong.values()], ly_do)
        if "don_vi" in truong and w["buoc"] and truong["don_vi"] != w["don_vi"]:
            raise LoiHCNS("Việc đã có bước hoàn thành theo đơn vị cũ. Hủy việc này và nhận việc mới đúng đơn vị để không lẫn căn cứ.")
        mo = "; ".join("đã ghi người phải tránh quyết định" if k == "ne_tranh" else f"{k}: {w.get(k) or 'trống'} → {v or 'trống'}" for k, v in truong.items())
        dl = {"truong": truong, "mo_ta": f"{mo}. Lý do: {ly_do}"}
        if "don_vi" in truong and w["trang_thai"] == "CHO_BO_SUNG" and w["don_vi"] == CXN_DON_VI:
            dl |= self._lam_tiep(w, "THIEU" if w["ly_do"] == THIEU_DON_VI else "")
        self.ghi("SUA", ma, dl)
        return self.viec[ma]

    def _chuoi_phu_thuoc(self, ma: str, da: set | None = None) -> set:
        da = da or set()
        for p in self.lay(ma)["phu_thuoc"]:
            if p not in da:
                da.add(p)
                self._chuoi_phu_thuoc(p, da)
        return da

    # ---------- bước ----------
    def buoc_san_sang(self, w: dict) -> list[dict]:
        l = self.luong(w)
        xong = {b for b, s in w["buoc"].items() if s["tt"] in ("XONG", "BO_QUA")}
        return [b for b in l["buoc"] if b["ma"] not in w["buoc"] and all(s in xong for s in b["sau"])]

    def _viec_cho(self, w: dict) -> list[str]:
        return [p for p in w["phu_thuoc"] if self.viec[p]["trang_thai"] != "HOAN_TAT"]

    def _kiem_vao_buoc(self, w: dict, ma_buoc: str) -> dict:
        self._mo(w)
        b = qt.buoc(self.luong(w), ma_buoc)
        if w["trang_thai"] == "BI_CHAN":
            raise LoiHCNS(f"Việc {w['ma']} đang bị chặn: {w['ly_do']}. Gỡ chặn trước.")
        if w["trang_thai"] == "CHO_BO_SUNG":
            raise LoiHCNS(f"Việc {w['ma']} đang chờ bổ sung: {w['ly_do']}. Ghi phần đã bổ sung trước (lệnh bo-sung).")
        if w["don_vi"] == CXN_DON_VI:
            raise LoiHCNS(f"Việc {w['ma']} chưa rõ đơn vị áp dụng nên chưa làm bước nào. Chị xác nhận đơn vị, rồi ghi bằng lệnh sua --don-vi.")
        if w["trang_thai"] == "CHO_DUYET" and b["loai"] == "DUYET" and w["trinh"]["buoc"] != b["ma"]:
            raise LoiHCNS(f"Việc {w['ma']} đang chờ {w['cho_ai']} quyết ở bước {w['trinh']['buoc']}. Có quyết định đó rồi mới tới bước {b['ma']}, để phiếu đang trình không bị ghi đè.")
        if w["trang_thai"] == "CHO_DUYET" and b["loai"] != "DUYET":
            song = {x["ma"] for x in self.buoc_san_sang(w)}
            if ma_buoc not in song:
                raise LoiHCNS(f"Việc {w['ma']} đang chờ {w['cho_ai']} duyệt. Không đi tiếp khi chưa có quyết định.")
        if cho := self._viec_cho(w):
            raise LoiHCNS(f"Việc {w['ma']} phải chờ {', '.join(cho)} hoàn tất trước.")
        thieu = [s for s in b["sau"] if w["buoc"].get(s, {}).get("tt") not in ("XONG", "BO_QUA")]
        if thieu:
            raise LoiHCNS(f"Chưa vào được bước {ma_buoc}: còn chờ {', '.join(thieu)}.")
        return b

    def _tep(self, w: dict, tep: str) -> tuple[Path, str]:
        p = Path(tep)
        if not p.is_absolute():
            p = next((g / tep for g in (self.v.han_che / w["ma"], self.v.ho_so / w["ma"], self.v.goc, Path.cwd()) if (g / tep).exists()), p)
        if not p.exists() or not p.is_file():
            raise LoiHCNS(f"Không thấy tệp “{tep}”. Chưa ghi hoàn thành bước.")
        if p.stat().st_size == 0:
            raise LoiHCNS(f"Tệp “{p.name}” đang trống. Chưa ghi hoàn thành bước.")
        if w.get("mat") == "M3" and not p.resolve().is_relative_to((self.v.han_che / w["ma"]).resolve()):
            raise LoiHCNS(f"Việc {w['ma']} có mức mật M3 mà tệp “{p.name}” nằm ngoài thư mục mật. Chuyển tệp và các bản nháp liên quan vào "
                          f"“{(self.v.han_che / w['ma']).as_posix()}”, không để lại bản sao ở chỗ cũ, rồi ghi lại bước.")
        return p.resolve(), bam_tep(p)

    def nop_ban(self, w: dict, ma_buoc: str, tep: str) -> dict:
        """Ghi một phiên bản tài liệu. Cùng nội dung thì trả lại phiên bản đã có, không tạo bản trùng."""
        p, bam = self._tep(w, tep)
        for x in w["ban"]:
            if x["bam"] == bam and x["buoc"] == ma_buoc:
                return x
        so = len(w["ban"]) + 1
        luu = ""
        if w.get("mat") != "M3":
            dich = self.v.ho_so / w["ma"] / "phien_ban" / f"v{so}_{ma_buoc}_{p.name}"
            dich.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, dich)
            if bam_tep(dich) != bam:
                raise LoiHCNS("Bản lưu không khớp tệp gốc. Trạng thái: Chưa xác minh; chưa ghi phiên bản.")
            luu = dich.relative_to(self.v.goc).as_posix()
        try:
            hien = p.relative_to(self.v.goc.resolve()).as_posix()
        except ValueError:
            hien = str(p)
        self.ghi("BAN", w["ma"], {"so": so, "buoc": ma_buoc, "tep": hien, "bam": bam, "luu": luu, "mo_ta": f"Bản {so} của bước {ma_buoc}: {p.name}"})
        return w["ban"][-1]

    def _can_bien_tap(self, bam: str, ten: str) -> None:
        if bam not in self.bien_tap:
            raise LoiHCNS(f"“{ten}” chưa qua Biên tập tiếng Việt (hoặc đã sửa sau khi biên tập). Rà theo Skill biên tập, "
                          "rồi chạy lệnh bien-tap cho đúng tệp này.")

    def xong_buoc(self, ma: str, ma_buoc: str, ket_qua: str, tep: str = "", bang_chung: str = "", lan: int | None = None,
                  chua_xac_minh: str = "", khong_qua_agent: str = "") -> tuple[dict, bool]:
        import ket_noi as kn
        w = self.lay(ma)
        ma = w["ma"]
        self._kiem_lan(w, lan)
        ma_buoc = ma_buoc.upper()
        chan_rieng(ket_qua, bang_chung, chua_xac_minh)
        da = w["buoc"].get(ma_buoc)
        if da and da["tt"] == "XONG":
            if tep and da.get("ban"):
                _, bam = self._tep(w, tep)
                if bam != next(x["bam"] for x in w["ban"] if x["so"] == da["ban"]):
                    raise LoiHCNS(f"Bước {ma_buoc} đã xong với bản {da['ban']}, tệp chị đưa có nội dung khác. Dùng lam-lai kèm lý do để mở lại đúng bước.")
            return w, False
        b = self._kiem_vao_buoc(w, ma_buoc)
        if b["loai"] == "DUYET":
            raise LoiHCNS(f"Bước {ma_buoc} là quyết định của {qt.ten_nguoi(b['quyen'], w['don_vi'], w.get('ne_tranh', ()))}. Trình duyệt rồi ghi quyết định; không tự đánh dấu xong.")
        if chua_xac_minh:
            if b["loai"] == "CONG":
                self._kiem_doc_lap(w, b)
            ban = None
            if tep:
                if b["tep"]:
                    self._can_bien_tap(self._tep(w, tep)[1], Path(tep).name)
                ban = self.nop_ban(w, ma_buoc, tep)["so"]
            self.ghi("BUOC", ma, {"buoc": ma_buoc, "kq": "CHUA_XAC_MINH", "ban": ban, "ket_qua": ket_qua, "tt": "BI_CHAN", "ly_do": f"Bước {ma_buoc} chưa xác minh: {chua_xac_minh}",
                                  "dieu_kien": "Kiểm tra nơi nhận, rồi ghi kết quả bằng lệnh xac-minh", "mo_ta": f"{ma_buoc}: chưa xác minh ({chua_xac_minh})"})
            return w, True
        if not ket_qua.strip():
            raise LoiHCNS(f"Bước {ma_buoc} cần câu ghi kết quả ngắn.")
        if b["loai"] == "NGUOI" and not bang_chung:
            raise LoiHCNS(f"Bước {ma_buoc} do người làm thật ({b['ai']}). Cần bằng chứng: ai xác nhận, lúc nào, xem ở đâu.")
        if b["loai"] == "CONG":
            self._kiem_doc_lap(w, b)
        ban = None
        if b["tep"]:
            if not tep:
                raise LoiHCNS(f"Bước {ma_buoc} phải có tệp kết quả: {b['ket_qua']}.")
            _, bam = self._tep(w, tep)
            self._can_bien_tap(bam, Path(tep).name)
            ban = self.nop_ban(w, ma_buoc, tep)["so"]
        elif tep:
            ban = self.nop_ban(w, ma_buoc, tep)["so"]
        self._kiem_hieu_luc(w)
        tt = {"tt": "DANG_XU_LY"} if w["trang_thai"] in ("MOI", "TRA_LAI") else {}
        ly_do = kn.kiem_ly_do(khong_qua_agent)
        agent = {} if ly_do else kn.gan_agent(self, w, b, self._tep(w, tep)[0] if tep else None)
        self.ghi("BUOC", ma, {"buoc": ma_buoc, "kq": "XONG", "ket_qua": ket_qua, "bang_chung": bang_chung, "ban": ban,
                              "mo_ta": f"{ma_buoc} {b['ten']}: {ket_qua}", **({"agent": agent} if agent else {}), **({"khong_qua_agent": ly_do} if ly_do else {}), **tt})
        kn.sau_khi_xong(self, w, b, agent)
        return w, True

    def _kiem_doc_lap(self, w: dict, b: dict) -> None:
        """Người soạn không tự soát bài mình: cổng do Agent soát riêng xác nhận đúng bản này, hoặc chạy ở phiên khác phiên soạn."""
        import soan_soat
        if soan_soat.xet_cong(self, w, b):
            return
        l = self.luong(w)
        for t in qt.to_tien(l, b["ma"]):
            x = w["buoc"].get(t)
            if x and x["phien"] == self.phien and qt.buoc(l, t)["loai"] == "NHAP":
                raise LoiHCNS(f"Bước {b['ma']} là cổng soát độc lập, phải chạy ở phiên khác phiên soạn. "
                              f"Chị mở phiên mới và gõ: Tiếp tục việc {w['ma']}. Hoặc giao Agent soát: nap-buoc {w['ma']} --buoc {b['ma']}.")

    def xac_minh(self, ma: str, ma_buoc: str, da_xong: bool, bang_chung: str) -> dict:
        w = self.lay(ma)
        ma = w["ma"]
        ma_buoc = ma_buoc.upper()
        if w["buoc"].get(ma_buoc, {}).get("tt") != "CHUA_XAC_MINH":
            raise LoiHCNS(f"Bước {ma_buoc} không ở trạng thái chưa xác minh.")
        if not bang_chung:
            raise LoiHCNS("Cần bằng chứng đã kiểm tra nơi nhận.")
        chan_rieng(bang_chung)
        b = qt.buoc(self.luong(w), ma_buoc)
        if da_xong and b["loai"] == "CONG":
            self._kiem_doc_lap(w, b)
        if da_xong:
            import ket_noi as kn
            so_ban = w["buoc"][ma_buoc].get("ban")
            tep = next((Path(x["tep"]) if Path(x["tep"]).is_absolute() else self.v.goc / x["tep"] for x in w["ban"] if x["so"] == so_ban), None)
            agent = kn.gan_agent(self, w, b, tep)
            self.ghi("BUOC", ma, {"buoc": ma_buoc, "kq": "XONG", "ket_qua": w["buoc"][ma_buoc]["ket_qua"], "bang_chung": bang_chung, "ban": so_ban,
                                  "mo_ta": f"{ma_buoc}: xác minh đã thành công, không làm lại", **({"agent": agent} if agent else {}), **self._lam_tiep(w, ma_buoc)})
            kn.sau_khi_xong(self, w, b, agent)
        else:
            self.ghi("LAM_LAI", ma, {"buoc_mo": [ma_buoc], "giu_trinh": True, "mo_ta": f"{ma_buoc}: xác minh chưa thành công, được làm lại. {bang_chung}", **self._lam_tiep(w, ma_buoc)})
        return w

    def bo_qua(self, ma: str, ma_buoc: str, ly_do: str) -> dict:
        w = self.lay(ma)
        ma = w["ma"]
        b = self._kiem_vao_buoc(w, ma_buoc.upper())
        if not b["tuy_chon"]:
            raise LoiHCNS(f"Bước {b['ma']} bắt buộc, không bỏ qua được.")
        if w["trang_thai"] == "CHO_DUYET" and w["trinh"]["buoc"] == b["ma"]:
            raise LoiHCNS(f"Bước {b['ma']} đang trình {w['trinh']['nguoi']}, chưa có quyết định nên không bỏ qua được. Trình nhầm thì rút bằng lam-lai kèm lý do.")
        if not ly_do:
            raise LoiHCNS("Bỏ qua bước cần ghi lý do.")
        chan_rieng(ly_do)
        tt = {"tt": "DANG_XU_LY"} if w["trang_thai"] in ("MOI", "TRA_LAI") else {}
        self.ghi("BUOC", ma, {"buoc": b["ma"], "kq": "BO_QUA", "ket_qua": f"Không áp dụng: {ly_do}", "mo_ta": f"{b['ma']} không áp dụng: {ly_do}", **tt})
        import ket_noi as kn
        kn.khi_bo_qua(self, w, b["ma"], ly_do)
        return w

    # ---------- duyệt ----------
    def _kiem_hieu_luc(self, w: dict) -> None:
        """Nội dung đổi sau khi duyệt thì quyết định cũ không còn áp dụng."""
        for d in w["duyet"]:
            if d["het_hieu_luc"] or not d["bam"]:
                continue
            x = next(b for b in w["ban"] if b["so"] == d["ban"])
            p = Path(x["tep"]) if Path(x["tep"]).is_absolute() else self.v.goc / x["tep"]
            if not p.exists():
                raise LoiHCNS(f"Không còn tệp “{p.name}” mà {d['nguoi']} đã duyệt ở bản {d['ban']}. Khôi phục đúng bản đã duyệt" + (f" từ “{x['luu']}”" if x["luu"] else "") +
                              f", hoặc dùng lam-lai {w['ma']} để soát và duyệt lại.")
            if bam_tep(p) != d["bam"]:
                raise LoiHCNS(f"Tệp “{p.name}” đã đổi sau khi {d['nguoi']} duyệt bản {d['ban']}. Quyết định cũ chỉ gắn với bản đó: "
                              f"khôi phục đúng bản đã duyệt, hoặc dùng lam-lai {w['ma']} để soát và duyệt lại.")

    def trinh(self, ma: str, ma_buoc: str, can_quyet: str, tep: str = "", phuong_an: str = "", anh_huong: str = "", lan: int | None = None) -> dict:
        w = self.lay(ma)
        ma = w["ma"]
        self._kiem_lan(w, lan)
        b = self._kiem_vao_buoc(w, ma_buoc.upper())
        if b["loai"] != "DUYET":
            raise LoiHCNS(f"Bước {b['ma']} không phải bước duyệt.")
        if not can_quyet:
            raise LoiHCNS("Cần ghi rõ điều phải quyết.")
        chan_rieng(can_quyet, phuong_an, anh_huong)
        l = self.luong(w)
        if x := [m for m in qt.to_tien(l, b["ma"]) if qt.buoc(l, m)["tep"] and w["buoc"].get(m, {}).get("tt") == "XONG" and not w["buoc"][m].get("ban")]:
            raise LoiHCNS(f"Bước {', '.join(x)} đã ghi xong nhưng chưa gắn tệp kết quả, nên không biết bản nào đã qua soát. Dùng lam-lai {', '.join(x)} rồi ghi lại kèm tệp.")
        soan = [m for m in qt.to_tien(l, b["ma"]) if qt.buoc(l, m)["tep"] and w["buoc"].get(m, {}).get("ban")]
        dang_dung = [next(x for x in w["ban"] if x["so"] == w["buoc"][m]["ban"]) for m in soan]
        if not tep and dang_dung:
            p = Path(dang_dung[-1]["tep"])
            tep = str(p if p.is_absolute() else self.v.goc / p)
        ban = bam = None
        if tep:
            _, bam = self._tep(w, tep)
            self._can_bien_tap(bam, Path(tep).name)
            if dang_dung and bam not in {x["bam"] for x in dang_dung}:
                raise LoiHCNS("Tệp trình khác với bản đã qua các bước soát. Trình đúng bản đã soát, hoặc dùng lam-lai để soát lại.")
            cu = next((x for x in reversed(w["ban"]) if x["bam"] == bam), None)
            ban = (cu or self.nop_ban(w, b["ma"], tep))["so"]
        elif not b.get("khong_tep"):
            raise LoiHCNS("Chưa có bản cần duyệt. Gắn tệp trước khi trình.")
        nguoi = qt.ten_nguoi(b["quyen"], w["don_vi"], w.get("ne_tranh", ()))
        if w.get("ne_tranh") and qt.nguoi_duyet(b["quyen"], w["don_vi"], w["ne_tranh"]) == ["THIEU"]:
            raise LoiHCNS("Người có quyền ở bước này đều liên quan tới vụ việc, chưa chốt ai quyết thay. Dừng và hỏi chị; chưa trình ai.")
        if w["trang_thai"] == "CHO_DUYET" and w.get("trinh") and w["trinh"]["buoc"] == b["ma"] and w["trinh"]["bam"] == bam:
            return w
        if w["trang_thai"] == "CHO_DUYET":
            raise LoiHCNS(f"Bước {b['ma']} đang trình {w['trinh']['nguoi']} bản {w['trinh']['ban']}. Muốn đổi tệp thì rút phiếu bằng lam-lai kèm lý do, rồi trình lại.")
        if w["trang_thai"] in ("MOI", "TRA_LAI"):
            self.ghi("TIEP", ma, {"tt": "DANG_XU_LY", "mo_ta": "Đủ điều kiện, chuyển xử lý"})
        self._doi(w, "CHO_DUYET")
        self.ghi("TRINH", ma, {"buoc": b["ma"], "ban": ban, "bam": bam, "tep": next((x["tep"] for x in w["ban"] if x["so"] == ban), ""), "can_quyet": can_quyet,
                               "phuong_an": phuong_an, "anh_huong": anh_huong, "nguoi": nguoi, "tt": "CHO_DUYET", "cho_ai": nguoi, "ly_do": can_quyet,
                               "mo_ta": f"Trình {nguoi}: {can_quyet}" + (f" (bản {ban})" if ban else "")})
        return w

    def duyet(self, ma: str, nguoi: str, bang_chung: str, quyet_dinh: str = "Đồng ý", ban: int | None = None, lan: int | None = None,
              uy_quyen: dict | None = None) -> dict:
        """uy_quyen = {"cua": người có quyền đang vắng, "giay": số hoặc nơi xem giấy ủy quyền, "den": ngày hết hạn}."""
        w = self.lay(ma)
        ma = w["ma"]
        self._kiem_lan(w, lan)
        t = w.get("trinh")
        if w["trang_thai"] != "CHO_DUYET" or not t:
            raise LoiHCNS(f"Việc {ma} không ở trạng thái chờ duyệt, chưa có gì để ghi quyết định.")
        b = qt.buoc(self.luong(w), t["buoc"])
        thay, tranh = "", w.get("ne_tranh", ())
        if qt.ma_chuc(nguoi) in tranh:
            raise LoiHCNS(f"{nguoi} liên quan tới vụ việc nên không được quyết, kể cả theo ủy quyền. Bước này cần {t['nguoi']}.")
        if uy_quyen:
            cua, giay, den = (uy_quyen.get(k, "") for k in ("cua", "giay", "den"))
            if not qt.dung_quyen(b["quyen"], w["don_vi"], cua, tranh):
                raise LoiHCNS(f"{cua or 'Người ủy quyền'} không có quyền ở bước này nên không ủy quyền được. Bước này cần {t['nguoi']}.")
            if not giay or not den:
                raise LoiHCNS("Duyệt theo ủy quyền cần giấy ủy quyền (số hoặc nơi xem) và ngày hết hạn.")
            if not doc_ngay(den):
                raise LoiHCNS("Chưa rõ ngày hết hạn của giấy ủy quyền. Xem lại giấy rồi ghi đúng ngày; chưa ghi duyệt.")
            if doc_ngay(den) < self.v.ngay().isoformat():
                raise LoiHCNS(f"Giấy ủy quyền hết hạn ngày {ngay_vn(doc_ngay(den))}. Chưa ghi duyệt.")
            thay = f" thay {cua} theo ủy quyền {giay}, hạn {ngay_vn(doc_ngay(den))}"
            chan_rieng(giay)
        elif not qt.dung_quyen(b["quyen"], w["don_vi"], nguoi, tranh):
            raise LoiHCNS(f"Vượt quyền: bước này cần {t['nguoi']} quyết định, không phải {nguoi}. Chưa ghi duyệt.")
        if not bang_chung or chuan(bang_chung) in {"im lang", "khong phan hoi", "khong phan doi", "mac nhien"}:
            raise LoiHCNS("Cần bằng chứng phê duyệt: ai nói, lúc nào, ở đâu. Im lặng không phải là đồng ý.")
        chan_rieng(bang_chung, quyet_dinh)
        if ban is not None and ban != t["ban"]:
            raise LoiHCNS(f"Chị duyệt bản {ban} nhưng bản đang trình là {t['ban']}. Chưa ghi duyệt.")
        if t["bam"]:
            x = next(k for k in w["ban"] if k["so"] == t["ban"])
            p = Path(x["tep"]) if Path(x["tep"]).is_absolute() else self.v.goc / x["tep"]
            if not p.exists() or bam_tep(p) != t["bam"]:
                raise LoiHCNS(f"Tệp trình đã đổi hoặc không còn sau khi trình bản {t['ban']}. Trình lại đúng bản cần duyệt.")
        self.ghi("DUYET", ma, {"buoc": t["buoc"], "ban": t["ban"], "bam": t["bam"], "nguoi": nguoi + thay, "quyet_dinh": quyet_dinh, "bang_chung": bang_chung,
                               "gia_lap": self.v.thu, "tt": "DANG_XU_LY", "mo_ta": f"{nguoi}{thay} duyệt bước {t['buoc']}" + (f", bản {t['ban']}" if t["ban"] else "") + f": {quyet_dinh}"})
        import ket_noi as kn
        kn.khi_quyet(self, w, t["buoc"], nguoi + thay, bang_chung)
        return w

    def tu_choi(self, ma: str, nguoi: str, ly_do: str, bang_chung: str, ban: int | None = None, lan: int | None = None) -> dict:
        """Người có quyền không chấp thuận đề xuất. Luồng coi “bị từ chối” là một kết thúc hợp lệ thì việc Hoàn tất; luồng khác thì Hủy."""
        w = self.lay(ma)
        ma = w["ma"]
        self._kiem_lan(w, lan)
        t = w.get("trinh")
        if w["trang_thai"] != "CHO_DUYET" or not t:
            raise LoiHCNS(f"Việc {ma} không ở trạng thái chờ duyệt, chưa có gì để từ chối.")
        l = self.luong(w)
        if not qt.dung_quyen(qt.buoc(l, t["buoc"])["quyen"], w["don_vi"], nguoi, w.get("ne_tranh", ())):
            raise LoiHCNS(f"Vượt quyền: bước này cần {t['nguoi']} quyết định, không phải {nguoi}. Chưa ghi gì.")
        if not ly_do or not bang_chung:
            raise LoiHCNS("Từ chối cần lý do và bằng chứng: ai nói, lúc nào, ở đâu.")
        if ban is not None and ban != t["ban"]:
            raise LoiHCNS(f"Chị từ chối bản {ban} nhưng bản đang trình là {t['ban']}. Chưa ghi gì.")
        chan_rieng(ly_do, bang_chung)
        self.ghi("TU_CHOI", ma, {"buoc": t["buoc"], "ban": t["ban"], "bam": t["bam"], "nguoi": nguoi, "quyet_dinh": f"Từ chối: {ly_do}", "bang_chung": bang_chung,
                                 "gia_lap": self.v.thu, "tt": "HOAN_TAT" if "từ chối" in l["ket_thuc"].lower() else "DA_HUY", "ly_do": ly_do,
                                 "mo_ta": f"{nguoi} từ chối bước {t['buoc']}" + (f", bản {t['ban']}" if t["ban"] else "") + f": {ly_do}. Các bước chưa làm dừng lại"})
        import ket_noi as kn
        kn.khi_quyet(self, w, t["buoc"], nguoi, bang_chung)
        return w

    def _mo_tu(self, w: dict, ve: str) -> list[str]:
        l = self.luong(w)
        qt.buoc(l, ve)
        return [ve] + [b["ma"] for b in l["buoc"] if ve in qt.to_tien(l, b["ma"]) and b["ma"] in w["buoc"]]

    def tra_lai(self, ma: str, nguoi: str, ly_do: str, ve_buoc: str = "") -> dict:
        w = self.lay(ma)
        ma = w["ma"]
        if w["trang_thai"] != "CHO_DUYET":
            raise LoiHCNS(f"Việc {ma} không ở trạng thái chờ duyệt nên không có bản để trả lại. Cần sửa thì dùng lam-lai.")
        if not ly_do:
            raise LoiHCNS("Trả lại cần ghi lý do để người soạn sửa đúng chỗ.")
        chan_rieng(ly_do)
        l, t = self.luong(w), w["trinh"]
        if not qt.dung_quyen(qt.buoc(l, t["buoc"])["quyen"], w["don_vi"], nguoi, w.get("ne_tranh", ())):
            raise LoiHCNS(f"Vượt quyền: phiếu đang chờ {t['nguoi']} quyết định, {nguoi or 'người này'} không trả lại thay được. HCNS muốn rút phiếu để sửa thì dùng lam-lai kèm lý do.")
        if not ve_buoc:
            ung = [b["ma"] for b in l["buoc"] if b["ma"] in qt.to_tien(l, t["buoc"]) and b["loai"] == "NHAP"]
            ve_buoc = ung[-1] if ung else l["buoc"][0]["ma"]
        mo = self._mo_tu(w, ve_buoc.upper())
        self.ghi("LAM_LAI", ma, {"buoc_mo": mo, "tt": "TRA_LAI", "ly_do": ly_do, "cho_ai": w["phu_trach"],
                                 "mo_ta": f"{nguoi} trả lại bản {t['ban'] or 'trình'}: {ly_do}. Làm lại từ {ve_buoc.upper()}"})
        import ket_noi as kn
        kn.khi_mo_lai(self, w, mo, nguoi, ly_do, toi=t["buoc"])
        return w

    def lam_lai(self, ma: str, ve_buoc: str, ly_do: str) -> dict:
        w = self.lay(ma)
        ma = w["ma"]
        self._mo(w)
        if not ly_do:
            raise LoiHCNS("Làm lại cần ghi lý do, ví dụ nguồn nào đã đổi.")
        chan_rieng(ly_do)
        mo = self._mo_tu(w, ve_buoc.upper())
        if x := [m for m in mo if w["buoc"].get(m, {}).get("tt") == "CHUA_XAC_MINH"]:
            raise LoiHCNS(f"Bước {', '.join(x)} chưa xác minh, làm lại có thể gửi hoặc ghi hai lần. Kiểm tra nơi nhận rồi dùng lệnh xac-minh.")
        t, ve = w.get("trinh"), mo[0]
        giu = bool(t) and ve != t["buoc"] and ve not in qt.to_tien(self.luong(w), t["buoc"])  # làm lại bước song song thì phiếu đang trình vẫn còn hiệu lực
        tt = {} if giu else self._lam_tiep({**w, "trinh": None})  # làm lại một bước không gỡ lý do chặn hay phần còn thiếu
        if tt == {"tt": w["trang_thai"]}:
            tt = {}
        self.ghi("LAM_LAI", ma, {"buoc_mo": mo, "giu_trinh": giu, "mo_ta": f"Làm lại {', '.join(mo)}: {ly_do}", **tt})
        import ket_noi as kn
        kn.khi_mo_lai(self, w, mo, "HCNS", ly_do, toi=t["buoc"] if t and not giu else "")
        return w

    # ---------- trạng thái khác ----------
    def cho_bo_sung(self, ma: str, thieu: str, ai: str, dieu_kien: str = "") -> dict:
        w = self.lay(ma)
        ma = w["ma"]
        self._mo(w)
        if not thieu or not ai:
            raise LoiHCNS("Cần ghi đúng thông tin thiếu và người có thể cung cấp.")
        chan_rieng(thieu, dieu_kien)
        if w["trang_thai"] == "CHO_BO_SUNG" and w["ly_do"] == thieu and w["cho_ai"] == ai:
            return w
        self._doi(w, "CHO_BO_SUNG")
        self.ghi("THIEU", ma, {"tt": "CHO_BO_SUNG", "ly_do": thieu, "cho_ai": ai, "dieu_kien": dieu_kien or "Nhận đủ thông tin trên", "mo_ta": f"Chờ {ai} bổ sung: {thieu}"})
        return w

    def bo_sung(self, ma: str, noi_dung: str) -> dict:
        w = self.lay(ma)
        ma = w["ma"]
        if w["trang_thai"] != "CHO_BO_SUNG":
            raise LoiHCNS(f"Việc {ma} không ở trạng thái chờ bổ sung.")
        if w["don_vi"] == CXN_DON_VI:
            raise LoiHCNS("Việc này đang chờ xác nhận đơn vị. Ghi đơn vị bằng lệnh sua --don-vi.")
        if not noi_dung:
            raise LoiHCNS("Ghi rõ phần đã bổ sung và nơi xem.")
        chan_rieng(noi_dung)
        self.ghi("BO_SUNG", ma, {"mo_ta": f"Đã bổ sung: {noi_dung}", **self._lam_tiep(w, "THIEU")})
        return w

    def chan(self, ma: str, nguyen_nhan: str, cach_go: str, ai: str = "") -> dict:
        w = self.lay(ma)
        ma = w["ma"]
        self._mo(w)
        if not nguyen_nhan or not cach_go:
            raise LoiHCNS("Chặn việc cần ghi nguyên nhân và cách khắc phục.")
        chan_rieng(nguyen_nhan, cach_go)
        self._doi(w, "BI_CHAN")
        self.ghi("CHAN", ma, {"tt": "BI_CHAN", "ly_do": nguyen_nhan, "dieu_kien": cach_go, "cho_ai": ai, "mo_ta": f"Bị chặn: {nguyen_nhan}. Mở lại khi: {cach_go}"})
        return w

    def go_chan(self, ma: str, bang_chung: str) -> dict:
        w = self.lay(ma)
        ma = w["ma"]
        if w["trang_thai"] != "BI_CHAN":
            raise LoiHCNS(f"Việc {ma} không bị chặn.")
        if x := [b for b, s in w["buoc"].items() if s["tt"] == "CHUA_XAC_MINH"]:
            raise LoiHCNS(f"Bước {', '.join(x)} chưa xác minh. Kiểm tra nơi nhận rồi dùng lệnh xac-minh.")
        if not bang_chung:
            raise LoiHCNS("Gỡ chặn cần ghi điều đã được khắc phục.")
        chan_rieng(bang_chung)
        self.ghi("GO_CHAN", ma, {"mo_ta": f"Gỡ chặn: {bang_chung}", **self._lam_tiep(w, "CHAN")})
        return w

    def huy(self, ma: str, nguoi: str, ly_do: str) -> dict:
        w = self.lay(ma)
        ma = w["ma"]
        self._mo(w)
        if not ly_do or not nguoi:
            raise LoiHCNS("Hủy việc cần người quyết định và căn cứ.")
        if qt.ma_chuc(nguoi) in ("", "THIEU"):
            raise LoiHCNS(f"“{nguoi}” không phải chức danh trong công ty nên không hủy việc được. Ghi đúng chức danh người quyết định, ví dụ HCNS hoặc Giám đốc.")
        chan_rieng(ly_do)
        self.ghi("HUY", ma, {"tt": "DA_HUY", "ly_do": ly_do, "mo_ta": f"{nguoi} hủy: {ly_do}. Các bước chưa làm dừng lại"})
        return w

    def mo_lai(self, ma: str, ly_do: str, ve_buoc: str = "") -> dict:
        w = self.lay(ma)
        ma = w["ma"]
        if w["trang_thai"] not in DONG:
            raise LoiHCNS(f"Việc {ma} đang mở, không cần mở lại.")
        if not ly_do:
            raise LoiHCNS("Mở lại cần ghi lý do.")
        chan_rieng(ly_do)
        mo = self._mo_tu(w, ve_buoc.upper()) if ve_buoc else []
        self.ghi("LAM_LAI", ma, {"buoc_mo": mo, "tt": "DANG_XU_LY", "mo_ta": f"Mở lại: {ly_do}" + (f". Làm lại {', '.join(mo)}" if mo else "")})
        return w

    def hoan_tat(self, ma: str, ban_giao: str, lan: int | None = None) -> dict:
        w = self.lay(ma)
        ma = w["ma"]
        if w["trang_thai"] == "HOAN_TAT":
            return w
        self._kiem_lan(w, lan)
        self._mo(w)
        l = self.luong(w)
        thieu = [b["ma"] for b in l["buoc"] if w["buoc"].get(b["ma"], {}).get("tt") not in ("XONG", "BO_QUA")]
        if thieu:
            raise LoiHCNS(f"Chưa hoàn tất được {ma}: còn bước {', '.join(thieu)}.")
        if con := [x["ma"] for x in self.viec_con(ma) if x["trang_thai"] not in DONG]:
            raise LoiHCNS(f"Chưa hoàn tất được {ma}: việc con {', '.join(con)} còn mở.")
        import ket_noi as kn
        if cho := kn.ky_nhan(self, w):
            raise LoiHCNS(f"Chưa hoàn tất được {ma}: bàn giao " + ", ".join(f"{b['handoff_id']} ({b['receiver']})" for b in cho) + " chưa có xác nhận của bên nhận.")
        if x := kn.con_treo(self, w):
            raise LoiHCNS(f"Chưa hoàn tất được {ma}: kết quả của Agent chưa có bên nhận dùng: " + "; ".join(f"{b['from_step']} → {b['to_step']} ({b['receiver']})" for b in x) + ".")
        if not ban_giao:
            raise LoiHCNS("Hoàn tất cần ghi đã bàn giao cho ai và kết quả nằm ở đâu.")
        chan_rieng(ban_giao)
        self._kiem_hieu_luc(w)
        for x in w["ban"]:
            if w["buoc"].get(x["buoc"], {}).get("ban") == x["so"] and qt.buoc(l, x["buoc"])["tep"]:
                self._can_bien_tap(x["bam"], Path(x["tep"]).name)
        self._doi(w, "HOAN_TAT")
        self.ghi("XONG", ma, {"tt": "HOAN_TAT", "ban_giao": ban_giao, "mo_ta": f"Hoàn tất. Bàn giao: {ban_giao}"})
        kn.khi_hoan_tat(self, w, ban_giao)
        return w

    def ghi_phut(self, ma: str, tay: float, chuan_bi: float, thao_tac: float, kiem_sua: float) -> dict:
        w = self.lay(ma)
        ma = w["ma"]
        if min(tay, chuan_bi, thao_tac, kiem_sua) < 0:
            raise LoiHCNS("Số phút không được âm.")
        self.ghi("PHUT", ma, {"phut": {"tay": tay, "chuan_bi": chuan_bi, "thao_tac": thao_tac, "kiem_sua": kiem_sua}, "mo_ta": "Ghi thời gian đo thật"})
        return w

    def ghi_vong(self, ma: str, luot: str, vong: str, ket_qua: str, nguoi: str, bang_chung: str) -> dict:
        w = self.lay(ma)
        ma = w["ma"]
        self._mo(w)
        cho = {"SO_VAN": {"QUA", "CHUA_QUA", "CAN_NGUOI_QUYET"}, "PHONG_VAN": {"CHOT", "CAN_NHAC", "KHONG_CHON"},
               "THU_MOI": {"NHAN_LOI", "TU_CHOI", "CHUA_TRA_LOI"}}
        vong, ket_qua = vong.upper(), ket_qua.upper()
        if vong not in cho or ket_qua not in cho[vong]:
            raise LoiHCNS("Vòng và kết quả hợp lệ: " + "; ".join(f"{k}: {', '.join(sorted(v))}" for k, v in cho.items()) + ".")
        if not nguoi or not bang_chung:
            raise LoiHCNS("Kết quả từng vòng cần người quyết định và bằng chứng (phiếu, biên bản).")
        chan_rieng(bang_chung)
        thu_tu = ["SO_VAN", "PHONG_VAN", "THU_MOI"]
        qua = {"SO_VAN": "QUA", "PHONG_VAN": "CHOT"}
        i = thu_tu.index(vong)
        cu = self.vong_cua(w, luot)
        if i and cu.get(thu_tu[i - 1]) != qua[thu_tu[i - 1]]:
            raise LoiHCNS(f"Lượt {luot} chưa có kết quả {qua[thu_tu[i - 1]]} ở vòng {thu_tu[i - 1]}, chưa ghi được vòng {vong}. "
                           "Kết quả vòng trước nằm ở việc khác thì nối việc này với việc đó khi nhận (--tu-viec).")
        if cu.get(vong) == ket_qua:
            return w
        self.ghi("VONG", ma, {"luot": luot, "vong": vong, "ket_qua": ket_qua, "nguoi": nguoi, "bang_chung": bang_chung,
                              "mo_ta": f"Lượt {luot}, vòng {vong}: {ket_qua} ({nguoi})"})
        return w

    def vong_cua(self, w: dict, luot: str) -> dict[str, str]:
        """Kết quả từng vòng của một lượt, kể cả vòng ghi ở việc đứng trước (tu_viec)."""
        chuoi, da = [w], {w["ma"]}
        while (t := chuoi[-1].get("tu_viec")) and t in self.viec and t not in da:
            da.add(t)
            chuoi.append(self.viec[t])
        return {x["vong"]: x["ket_qua"] for v in reversed(chuoi) for x in v["vong"] if x["luot"] == luot}

    # ---------- đối soát ngày ----------
    def dem_ngay(self, ngay: str, tu: str = "", loc=None) -> dict:
        """Đếm việc gốc theo lần chuyển trạng thái trong sổ, không theo số lần chạy lệnh. Có `tu` thì đếm cả kỳ từ ngày đó.
        loc: hàm nhận một việc, trả True nếu việc thuộc phạm vi cần đếm. Việc con không tính, chỉ hiện trong việc cha."""
        tu = tu or ngay
        mo_dau, mo = set(), set()
        moi, lai, xong, huy = [], [], [], []
        for e in self.sk:
            if e["ngay"] > ngay:
                break
            w = self.viec.get(e["ma"])
            if w and (w.get("viec_cha") or (loc and not loc(w))):
                continue
            if e["loai"] == "TAO":
                mo.add(e["ma"])
                if e["ngay"] >= tu:
                    moi.append(e["ma"])
            elif e["ma"] in self.viec and (tt := e["dl"].get("tt")):
                if tt in DONG and e["ma"] in mo:
                    mo.discard(e["ma"])
                    if e["ngay"] >= tu:
                        (xong if tt == "HOAN_TAT" else huy).append(e["ma"])
                elif tt not in DONG and e["ma"] not in mo:
                    mo.add(e["ma"])
                    if e["ngay"] >= tu:
                        lai.append(e["ma"])
            if e["ngay"] < tu:
                mo_dau = set(mo)
        d = {"dau_ngay": len(mo_dau), "moi": moi, "mo_lai": lai, "hoan_tat": xong, "huy": huy, "cuoi_ngay": len(mo), "con_mo": sorted(mo)}
        d["khop"] = d["dau_ngay"] + len(moi) + len(lai) - len(xong) - len(huy) == d["cuoi_ngay"]
        return d

    def tai_ngay(self, ngay: str) -> "So":
        """Sổ như ở cuối ngày chỉ định, dựng lại từ chuỗi sự kiện. Chỉ để đọc."""
        x = So.__new__(So)
        x.__dict__.update(v=self.v, phien=self.phien, sk=[], viec={}, yeu_cau={}, bien_tap={}, nguon={}, chot={}, mo_ngay={}, phan_hoi=[], chay={}, ban_giao={}, tu_dong=[])
        for e in self.sk:
            if e["ngay"] > ngay:
                break
            x.sk.append(e)
            x._ap(e)
        return x

    def kiem_so(self) -> dict:
        """Kiểm toàn vẹn: chuỗi băm (đã kiểm lúc đọc), tệp phiên bản, đối soát từng ngày."""
        loi = []
        for w in self.viec.values():
            for x in w["ban"]:
                if x["luu"]:
                    p = self.v.goc / x["luu"]
                    if not p.exists():
                        loi.append(f"{w['ma']}: mất bản lưu {x['luu']}")
                    elif bam_tep(p) != x["bam"]:
                        loi.append(f"{w['ma']}: bản lưu {x['luu']} bị sửa")
        for n in sorted({e["ngay"] for e in self.sk}):
            if not self.dem_ngay(n)["khop"]:
                loi.append(f"Ngày {ngay_vn(n)} không khớp đối soát")
        return {"su_kien": len(self.sk), "viec": len(self.viec), "loi": loi}


def _sao_luu(v: Vung, ngay: str) -> None:
    """Mỗi ngày một bản trong so_viec/sao_luu, giữ 60 bản gần nhất."""
    tm = v.su_kien.parent / "sao_luu"
    tm.mkdir(exist_ok=True)
    tam = tm / f"su_kien_{ngay}.tam"
    shutil.copy2(v.su_kien, tam)
    tam.replace(tm / f"su_kien_{ngay}.jsonl")
    for cu in sorted(tm.glob("su_kien_*.jsonl"))[:-60]:
        cu.unlink()


def _doan_lanh(chu: str, truoc: str = "") -> list[str]:
    """Các dòng đầu còn nguyên vẹn và nối đúng chuỗi kiểm."""
    ra = []
    for d in chu.split("\n"):
        if not d.strip():
            continue
        try:
            e = json.loads(d)
        except json.JSONDecodeError:
            break
        if e.get("truoc") != truoc or e.get("bam") != So._bam(e):
            break
        truoc = e["bam"]
        ra.append(d)
    return ra


def tu_sao_luu(v: Vung) -> str:
    """Dựng lại sổ: phần lành dài nhất giữa sổ hiện tại và các bản sao lưu, rồi nối tiếp những dòng sau đó của sổ hiện tại nếu còn khớp."""
    with Khoa(v.su_kien):
        nay = v.su_kien.read_text(encoding="utf-8", errors="replace") if v.su_kien.exists() else ""
        ban = {p.name: _doan_lanh(p.read_text(encoding="utf-8", errors="replace")) for p in sorted((v.su_kien.parent / "sao_luu").glob("su_kien_*.jsonl"))}
        dong_nay = [x for x in nay.split("\n") if x.strip()]
        ten, tot = max([("sổ hiện tại", _doan_lanh(nay)), *ban.items()], key=lambda x: len(x[1]))
        if not tot:
            raise LoiHCNS("Không có bản sao lưu nào đọc được. Chưa thay đổi gì.")
        if len(tot) == len(dong_nay) and ten == "sổ hiện tại":
            return "Sổ việc nguyên vẹn, không cần dựng lại."
        noi = _doan_lanh("\n".join(dong_nay[len(tot):]), json.loads(tot[-1])["bam"])
        giu = v.su_kien.with_name(f"su_kien.hong_{v.bay_gio().strftime('%Y%m%d_%H%M%S')}.jsonl")
        if v.su_kien.exists():
            shutil.copy2(v.su_kien, giu)
        v.su_kien.write_text("\n".join(tot + noi) + "\n", encoding="utf-8", newline="\n")
    mat = max(0, len(dong_nay) - len(tot) - len(noi))
    cuoi = json.loads((tot + noi)[-1])
    return (f"Đã dựng lại sổ từ {ten}: {len(tot) + len(noi)} dòng, dòng cuối lúc {cuoi['luc'][11:16]} ngày {ngay_vn(cuoi['ngay'])}. "
            + (f"Mất {mat} dòng ghi sau đó; hỏi chị các việc làm sau thời điểm này rồi ghi lại. " if mat else "Không mất dòng nào. " if noi or len(dong_nay) == len(tot)
               else "Sổ hỏng ngắn hơn bản sao lưu, nên việc làm sau thời điểm này có thể đã mất; hỏi chị rồi ghi lại. ") + f"Bản hỏng giữ ở {giu.name}.")


def phuc_hoi(v: Vung) -> str:
    """Cắt dòng cuối ghi dở, giữ bản sao nguyên trạng. Dòng hỏng ở giữa thì không tự sửa."""
    if not v.su_kien.exists():
        return "Chưa có sổ việc, không cần phục hồi."
    with Khoa(v.su_kien):
        nd = v.su_kien.read_text(encoding="utf-8", errors="replace")
        dong = [x for x in nd.split("\n") if x.strip()]
        hong = []
        for i, d in enumerate(dong):
            try:
                json.loads(d)
            except json.JSONDecodeError:
                hong.append(i)
        if not hong:
            return "Sổ việc không có dòng ghi dở."
        if hong != [len(dong) - 1]:
            raise LoiHCNS(f"Dòng {', '.join(str(i + 1) for i in hong)} hỏng ở giữa sổ. Chạy phuc-hoi --tu-sao-luu để dựng lại từ bản sao lưu gần nhất; bản hỏng được giữ nguyên.")
        sao = v.su_kien.with_name(f"su_kien.hong_{v.bay_gio().strftime('%Y%m%d_%H%M%S')}.jsonl")
        shutil.copy2(v.su_kien, sao)
        v.su_kien.write_text("\n".join(dong[:-1]) + ("\n" if len(dong) > 1 else ""), encoding="utf-8", newline="\n")
    return f"Đã cắt 1 dòng ghi dở, giữ bản nguyên trạng ở {sao.name}. Thao tác cuối có thể chưa được ghi: kiểm tra việc vừa làm rồi chạy lại nếu cần."


def ngay_lam_viec_ke(d: date) -> date:
    from datetime import timedelta
    d += timedelta(days=1)
    while d.weekday() == 6:
        d += timedelta(days=1)
    return d
