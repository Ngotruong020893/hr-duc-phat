"""Đọc đặc tả Workflow (quy_trinh/nguon/WFnn.toml), kiểm lỗi và tra bước, người có quyền.

Mỗi dòng bước: mã[?] | loại | sau | tên bước | người hoặc Skill | dữ liệu nhận | thao tác, quy tắc | kết quả | kiểm tra | nhận hoặc duyệt | hạn | nhánh lỗi
  mã có dấu ? : bước tùy điều kiện, được bỏ qua khi ghi lý do.
  loại: TU (AI tự làm), NHAP (AI soạn, có tệp), CONG (cổng soát độc lập, khác phiên soạn), DUYET (người có quyền quyết),
        NGUOI (người làm thật, có bằng chứng). Thêm + là bắt buộc có tệp, thêm ! là không cần tệp.
        Thêm @MÃ-ĐƠN-VỊ ở cuối (ví dụ DUYET@BAOBI-HN) là bước chỉ áp dụng cho đơn vị đó; đơn vị khác tự bỏ qua.
  sau: các bước phải xong trước, cách nhau dấu phẩy. Nhiều bước cùng một "sau" là làm song song.
Dòng @TÊN|mã|sau|quyền dùng lại cổng chung ở cau_hinh/cong_chung.toml.
"""
from __future__ import annotations

import csv
import re
import tomllib
from functools import lru_cache

from nen import CHUNG, DON_VI, GOC, SKILL_SRC, LoiHCNS, chuan

NGUON = GOC / "quy_trinh" / "nguon"
CAU_HINH = GOC / "cau_hinh"
LOAI = {"TU": "AI tự làm", "NHAP": "AI soạn nháp", "CONG": "Cổng soát độc lập", "DUYET": "Người có quyền quyết", "NGUOI": "Người thực hiện"}
CHUC = {"HCNS": "Quản lý nhân sự", "GD": "Giám đốc", "TGD": "Tổng Giám đốc", "GDCN": "Giám đốc chi nhánh", "PGD": "Phó Giám đốc",
        "QLTT": "Quản lý trực tiếp", "KT": "Kế toán", "HD": "Hội đồng phỏng vấn", "CHUTRI": "Người chủ trì họp", "THIEU": "Chưa xác định người duyệt"}
_TEN_KHAC = {"hcns": "HCNS", "quan ly nhan su": "HCNS", "chi": "HCNS", "giam doc": "GD", "gd": "GD", "tong giam doc": "TGD", "tgd": "TGD",
             "giam doc chi nhanh": "GDCN", "gdcn": "GDCN", "pho giam doc": "PGD", "pgd": "PGD", "quan ly truc tiep": "QLTT", "qltt": "QLTT",
             "truong bo phan": "QLTT", "ke toan": "KT", "kt": "KT", "hoi dong": "HD", "hoi dong phong van": "HD", "hd": "HD",
             "nguoi chu tri hop": "CHUTRI", "nguoi chu tri": "CHUTRI", "chu tri": "CHUTRI"}
MAC_KIEM = {"TU": "Đủ dữ liệu, có nguồn từng dòng", "NHAP": "Đúng đơn vị, kỳ, đối tượng; đã qua Biên tập tiếng Việt",
            "CONG": "Kết luận đạt; không còn lỗi chặn", "DUYET": "Đúng người có quyền, đúng phiên bản, có bằng chứng",
            "NGUOI": "Có bằng chứng: ai xác nhận, lúc nào, xem ở đâu"}
MAC_LOI = {"TU": "Thiếu dữ liệu: Chờ bổ sung, làm tiếp phần độc lập", "NHAP": "Thiếu căn cứ: Chờ bổ sung; không tự điền",
           "CONG": "Không đạt: làm lại từ bước soạn, soát lại ở phiên khác", "DUYET": "Trả lại: sửa, soát lại rồi trình bản mới. Vắng mặt: chờ hoặc dùng giấy ủy quyền còn hạn",
           "NGUOI": "Chưa rõ kết quả: ghi Chưa xác minh, kiểm nơi nhận trước khi làm lại"}
MAC_HAN = "Chưa có quy định; đặt theo từng việc"
COT = ("ma", "loai", "sau", "ten", "ai", "du_lieu", "thao_tac", "ket_qua", "kiem", "nhan", "han", "loi")
BAT_BUOC = ("ma", "ten", "anh_huong", "rui_ro", "muc_tieu", "doi_tuong", "kich_hoat", "loai_tru", "cau_goi", "tu_khoa", "ket_thuc", "dau_vao",
            "buoc", "cot_ket_qua", "vi_du")


@lru_cache(maxsize=1)
def tham_quyen() -> dict[str, dict]:
    with open(CAU_HINH / "tham_quyen.csv", encoding="utf-8-sig", newline="") as f:
        return {r["MA_QUYEN"]: r for r in csv.DictReader(f)}


@lru_cache(maxsize=1)
def cong_chung() -> dict[str, str]:
    return tomllib.loads((CAU_HINH / "cong_chung.toml").read_text(encoding="utf-8"))["cong"]


def _dong_buoc(d: str, wf: str) -> dict:
    d = d.strip()
    if d.startswith("@"):
        x = [t.strip() for t in d[1:].split("|")]
        mau = cong_chung().get(x[0])
        if not mau:
            raise LoiHCNS(f"{wf}: không có cổng chung @{x[0]}.")
        d = mau.replace("{ma}", x[1]).replace("{sau}", x[2]).replace("{quyen}", x[3] if len(x) > 3 else "").replace("{them}", x[4] if len(x) > 4 else "")
    o = [t.strip() for t in d.split("|")]
    if len(o) > len(COT):
        raise LoiHCNS(f"{wf}: dòng bước có {len(o)} cột, tối đa {len(COT)}: {d[:60]}")
    b = dict(zip(COT, o + [""] * (len(COT) - len(o))))
    b["tuy_chon"] = b["ma"].endswith("?")
    b["ma"] = b["ma"].rstrip("?")
    b["loai"], _, dv = b["loai"].partition("@")
    b["chi_dv"] = [x.strip() for x in dv.split(",") if x.strip()]
    dau = b["loai"][-1:]
    b["loai"] = b["loai"].rstrip("+!")
    if b["loai"] not in LOAI:
        raise LoiHCNS(f"{wf} {b['ma']}: loại bước “{b['loai']}” không có.")
    b["tep"] = dau == "+" or (b["loai"] == "NHAP" and dau != "!")
    b["khong_tep"] = b["loai"] == "DUYET" and dau == "!"
    b["sau"] = [s.strip() for s in b["sau"].split(",") if s.strip() and s.strip() != "-"]
    b["quyen"] = b["nhan"] if b["loai"] == "DUYET" else ""
    b["skill"] = re.findall(r"(?:hr|loc-cv|noi-dung|bien-tap)-[a-z0-9-]+", b["ai"])
    b["kiem"] = b["kiem"] or MAC_KIEM[b["loai"]]
    b["loi"] = b["loi"] or MAC_LOI[b["loai"]]
    b["han"] = b["han"] or MAC_HAN
    b["dieu_kien"] = ("Xong " + ", ".join(b["sau"])) if b["sau"] else "Việc đã nhận, đúng đơn vị"
    return b


@lru_cache(maxsize=1)
def tat_ca() -> dict[str, dict]:
    ra, nhom = {}, {}
    for p in sorted(NGUON.glob("WF*.toml")):
        g = tomllib.loads(p.read_text(encoding="utf-8"))
        nhom[g["nhom"]["ma"]] = g["nhom"]
        for l in g["luong"]:
            if goc := l.pop("nhu", ""):
                cha = next(x for x in g["luong"] if x["ma"] == goc)
                l = {**{k: v for k, v in cha.items() if k not in ("ma", "ten")}, **l}
                l["_buoc_tho"] = l.get("buoc") if isinstance(l.get("buoc"), str) else cha["_buoc_tho"]
                l["_vao_tho"] = l.get("dau_vao") if isinstance(l.get("dau_vao"), str) else cha["_vao_tho"]
            else:
                l["_buoc_tho"], l["_vao_tho"] = l["buoc"], l["dau_vao"]
            l["buoc"] = [_dong_buoc(d, l["ma"]) for d in l["_buoc_tho"].strip().splitlines() if d.strip()]
            l["dau_vao"] = [[t.strip() for t in d.split("|")] for d in l["_vao_tho"].strip().splitlines() if d.strip()]
            l["nhom"], l["phien_ban"] = g["nhom"]["ma"], l.get("phien_ban", g["nhom"]["phien_ban"])
            l["mat"] = l.get("mat", g["nhom"].get("mat", ""))
            if l["ma"] in ra:
                raise LoiHCNS(f"Trùng mã luồng {l['ma']}.")
            ra[l["ma"]] = l
            for i, x in enumerate(g["luong"]):
                if x.get("ma") == l["ma"]:
                    g["luong"][i] = l
    tat_ca.nhom = nhom  # type: ignore[attr-defined]
    return ra


def nhom() -> dict[str, dict]:
    tat_ca()
    return tat_ca.nhom  # type: ignore[attr-defined]


def luong(ma: str) -> dict:
    ma = (ma or "").upper().removeprefix("WF")
    if ma not in tat_ca():
        raise LoiHCNS(f"Không có luồng {ma}. Xem danh mục bằng lệnh danh-muc.")
    return tat_ca()[ma]


def theo_don_vi(l: dict, don_vi: str) -> dict:
    """Luồng áp cho một đơn vị: bỏ bước dành riêng đơn vị khác, nối các bước đứng sau vào bước đứng trước nó."""
    bo = {b["ma"]: b["sau"] for b in l["buoc"] if b["chi_dv"] and don_vi in DON_VI and don_vi not in b["chi_dv"]}
    if not bo:
        return l

    def noi(ds: list[str]) -> list[str]:
        return list(dict.fromkeys(y for x in ds for y in (noi(bo[x]) if x in bo else [x])))
    return {**l, "buoc": [{**b, "sau": noi(b["sau"])} for b in l["buoc"] if b["ma"] not in bo]}


def ten_nguoi_moi_noi(b: dict) -> str:
    return " / ".join(dict.fromkeys(ten_nguoi(b["quyen"], d) for d in b["chi_dv"] or DON_VI))


def buoc(l: dict, ma: str) -> dict:
    for b in l["buoc"]:
        if b["ma"] == ma:
            return b
    raise LoiHCNS(f"Luồng {l['ma']} không có bước {ma}. Các bước: {', '.join(b['ma'] for b in l['buoc'])}.")


def to_tien(l: dict, ma: str) -> list[str]:
    """Các bước đứng trước (trực tiếp và gián tiếp), theo thứ tự khai báo."""
    da: set[str] = set()

    def di(m: str) -> None:
        for s in buoc(l, m)["sau"]:
            if s not in da:
                da.add(s)
                di(s)
    di(ma)
    return [b["ma"] for b in l["buoc"] if b["ma"] in da]


# ---------- quyền ----------
def ma_chuc(ten: str) -> str:
    t = chuan(ten)
    return ten.strip().upper() if ten.strip().upper() in CHUC else _TEN_KHAC.get(t, "")


def nguoi_duyet(quyen: str, don_vi: str, tranh: list[str] | tuple = ()) -> list[str]:
    """tranh: chức danh có liên quan nên không được quyết việc này. Giám đốc phải tránh thì Tổng Giám đốc quyết; Tổng Giám đốc cũng phải tránh thì chưa có người."""
    if tranh:
        con = [x for x in nguoi_duyet(quyen, don_vi) if x not in tranh]
        return con or (["TGD"] if "GD" in tranh and "TGD" not in tranh else ["THIEU"])
    r = tham_quyen().get(quyen)
    if r and don_vi == CHUNG:  # dùng chung chỉ khi cả ba nơi cùng một người quyết
        ba = {r[d] for d in DON_VI}
        return [x.strip() for x in ba.pop().split("/")] if len(ba) == 1 else ["THIEU"]
    if not r or don_vi not in DON_VI:
        return ["THIEU"]
    return [x.strip() for x in r[don_vi].split("/")] or ["THIEU"]


def quyen_chua_chot(l: dict) -> list[tuple[dict, dict]]:
    """Bước bắt buộc cần cấp trên quyết nhưng nguồn thẩm quyền chưa được duyệt. HCNS, người chủ trì họp tự xác nhận được nên không tính."""
    ra = []
    for b in l["buoc"]:
        r = tham_quyen().get(b["quyen"]) if b["loai"] == "DUYET" and not b["tuy_chon"] else None
        if r and r["TRANG_THAI_NGUON"] != "ĐÃ DUYỆT" and {r[d] for d in b["chi_dv"] or DON_VI} - {"HCNS", "CHUTRI", "THIEU"}:
            ra.append((b, r))
    return ra


def ten_nguoi(quyen: str, don_vi: str, tranh: list[str] | tuple = ()) -> str:
    return " hoặc ".join(CHUC.get(x, x) for x in nguoi_duyet(quyen, don_vi, tranh))


def dung_quyen(quyen: str, don_vi: str, nguoi: str, tranh: list[str] | tuple = ()) -> bool:
    m = ma_chuc(nguoi)
    return bool(m) and m != "THIEU" and m in nguoi_duyet(quyen, don_vi, tranh)


# ---------- kiểm đặc tả ----------
def kiem() -> list[str]:
    loi: list[str] = []
    ds = tat_ca()
    skill_co = {p.name for p in SKILL_SRC.iterdir() if p.is_dir() and re.match(r"(hr|loc-cv)-", p.name)}
    skill_du_an = {p.name for p in (GOC.parent / ".claude" / "skills").iterdir() if p.is_dir()}
    dung, chu, cau = set(), {}, {}
    for m, l in ds.items():
        for k in BAT_BUOC:
            if l.get(k) in (None, "", []):
                loi.append(f"{m}: thiếu {k}")
        mas = [b["ma"] for b in l["buoc"]]
        if len(set(mas)) != len(mas):
            loi.append(f"{m}: trùng mã bước")
        thay: set[str] = set()
        for b in l["buoc"]:
            for s in b["sau"]:
                if s not in mas:
                    loi.append(f"{m} {b['ma']}: chờ bước {s} không tồn tại")
                elif s not in thay:
                    loi.append(f"{m} {b['ma']}: chờ bước {s} nằm sau nó (vòng lặp)")
            thay.add(b["ma"])
            for c in ("ten", "ai", "du_lieu", "thao_tac", "ket_qua", "nhan"):
                if not b[c]:
                    loi.append(f"{m} {b['ma']}: trống cột {c}")
            if l.get("dung_chung") and (b["chi_dv"] or (b["loai"] == "DUYET" and nguoi_duyet(b["quyen"], CHUNG) == ["THIEU"])):
                loi.append(f"{m} {b['ma']}: luồng dùng chung nhưng người quyết khác nhau giữa các đơn vị")
            for d in b["chi_dv"]:
                if d not in DON_VI:
                    loi.append(f"{m} {b['ma']}: đơn vị {d} không có")
            if b["loai"] == "DUYET" and b["quyen"] not in tham_quyen():
                loi.append(f"{m} {b['ma']}: quyền {b['quyen'] or 'trống'} không có trong ma trận")
            for s in b["skill"]:
                dung.add(s)
                if s not in skill_co | skill_du_an:
                    loi.append(f"{m} {b['ma']}: không có Skill {s}")
                elif b["loai"] != "CONG":
                    chu.setdefault(s, set()).add(l["nhom"])
        du_buoc = all(s in mas for b in l["buoc"] for s in b["sau"])
        for b in l["buoc"] if du_buoc else []:
            if b["loai"] == "DUYET" and not b["khong_tep"] and not any(buoc(l, t)["tep"] for t in to_tien(l, b["ma"])):
                loi.append(f"{m} {b['ma']}: bước duyệt không có bản nào để trình")
        if l["buoc"] and len([b for b in l["buoc"] if not b["sau"]]) != 1:
            loi.append(f"{m}: phải có đúng một bước bắt đầu")
        for c in l["cau_goi"]:
            if chuan(c) in cau:
                loi.append(f"{m}: câu gọi “{c}” trùng với {cau[chuan(c)]}")
            cau[chuan(c)] = m
        for t in l.get("chuyen", []):
            if t.split(":")[0].strip() not in ds:
                loi.append(f"{m}: chuyển tiếp sang {t.split(':')[0]} không tồn tại")
    for s in sorted(skill_co - dung):
        loi.append(f"Skill {s} chưa thuộc luồng nào")
    return loi


def chon_luong(cau_noi: str, n: int = 3) -> list[tuple[str, float]]:
    """Gợi ý luồng theo từ khóa. Chỉ gợi ý; người hoặc AI đọc phần kích hoạt, loại trừ rồi mới chọn."""
    t = f" {chuan(cau_noi)} "

    def nang(k: str) -> float:
        k = chuan(k)
        vt = t.find(f" {k} ")
        # Câu giao việc thường nêu việc chính ngay đầu câu, nên cụm đứng đầu nặng gấp đôi.
        return 0.0 if vt < 0 else len(k.split()) ** 1.5 * (2 if len(t[:vt].split()) <= 1 else 1)
    diem = []
    for m, l in tat_ca().items():
        d = sum(map(nang, l["tu_khoa"])) - sum(map(nang, l.get("tu_khoa_tru", [])))
        if d > 0:
            diem.append((m, round(d, 2)))
    return sorted(diem, key=lambda x: -x[1])[:n]
