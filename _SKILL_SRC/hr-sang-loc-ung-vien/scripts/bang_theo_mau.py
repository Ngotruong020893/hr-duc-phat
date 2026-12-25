"""Bảng lọc CV theo mẫu Excel của HCNS (assets/bang_loc_cv_mau.xlsx) và bước chấm lần hai.

  python3 bang_theo_mau.py can-cham-lai <bang.json>            in mã lượt phải chấm lần hai (chưa có điểm lần hai)
  python3 bang_theo_mau.py dien <bang.json> <ra.xlsx>          kiểm rồi điền vào bản sao của mẫu

bang.json: {"nguong": {"loai": 60, "goi": 70, "moi": 80}, "bien": 5, "vi_tri": [...], "luot": [...], "doi_chieu": [...]}
Tên trường của từng mục là khóa của VI_TRI, LUOT, DOI_CHIEU bên dưới; nghĩa của chúng ở references/bang-theo-mau.md. Ngưỡng lấy từ DL08 › CS-TUYEN-NGUONG-CV.
Chỉ điền cột dữ liệu của AI. Không đụng công thức, không đụng cột HR (G, H, J–O). Có lỗi thì không tạo tệp.
"""
from __future__ import annotations

import collections
import json
import math
import sys
from pathlib import Path

MAU = Path(__file__).resolve().parent.parent / "assets" / "bang_loc_cv_mau.xlsx"
DONG_DAU = 10
VI_TRI = dict(ma_tin="B", ten="C", don_vi="D", so_tieu_chi="K", duyet="L", phien_ban="M", lien_ket="N", nguong_loai="P", thang_diem="Q", dot="R")
LUOT = dict(ma_luot="B", ho_ten="C", ly_do="F", ma_uv="P", ma_tin="Q", duong_dan_cv="R", vi_tri_tren_don="S", can_cu_nhan_dien="T", nhan_dien="U", tinh_trang_cv="V", theo_quy_tac="W",
            cau_hoi="X", dien_thoai="Y", diem="Z", toi_da="AA", ma_lo="AB")
DOI_CHIEU = dict(ma_luot="B", ma_tc="C", loai="D", yeu_cau="E", ket_qua="F", trich="G", trang="H", cau_hoi="I", diem="J", toi_da="K")
CHON = {"nhan_dien": {"Đã xác định", "Vị trí dự kiến", "Cần xác nhận vị trí", "Ngoài danh mục"}, "tinh_trang_cv": {"Đọc đủ", "Đọc một phần", "Chưa đọc được"},
        "theo_quy_tac": {"Đủ điều kiện", "Cần xác minh", "Không đạt bắt buộc", "Dưới ngưỡng loại", "Chưa có quy tắc", "Mâu thuẫn"}}
CHON_DC = {"loai": {"Bắt buộc", "Ưu tiên"}, "ket_qua": {"Đạt", "Không đạt", "Chưa đủ thông tin", "Mâu thuẫn"}}
CHON_VT = {"duyet": {"Đã duyệt", "Chờ bộ tiêu chí", "Mâu thuẫn", "Hết hiệu lực"}}
TOI_DA = {"vi_tri": 150, "luot": 3000, "doi_chieu": 30000}


def phai_cham_lai(diem, nguong: dict, bien: float = 5) -> bool:
    """Từ ngưỡng gọi trở lên, hoặc cách một ngưỡng không quá `bien` điểm."""
    return diem is not None and (diem >= nguong["goi"] or any(abs(diem - n) <= bien for n in nguong.values()))


def khac_nhom(a: float, b: float, nguong: dict) -> bool:
    """Hai lần chấm khác nhóm của bảng (dưới loai, giữa, từ goi) thì để người xem, không lấy trung bình, không chọn lần cao hơn.
    Mốc moi không đổi nhóm của bảng: hai lần đều từ goi mà lệch quanh moi thì xử lý theo mức thấp hơn, gọi sơ vấn."""
    return any((a >= nguong[k]) != (b >= nguong[k]) for k in ("loai", "goi"))


def kiem(b: dict) -> list[str]:
    loi, ng, bien = [], b["nguong"], b.get("bien", 5)
    if set(ng) != {"loai", "goi", "moi"} or not ng["loai"] < ng["goi"] <= ng["moi"]:
        return ["nguong phải có loai, goi, moi tăng dần, lấy từ DL08"]
    for k, cot, chon in (("vi_tri", VI_TRI, CHON_VT), ("luot", LUOT, CHON), ("doi_chieu", DOI_CHIEU, CHON_DC)):
        if len(b[k]) > TOI_DA[k]:
            loi.append(f"{k}: {len(b[k])} dòng, mẫu chỉ có công thức cho {TOI_DA[k]} dòng")
        for i, x in enumerate(b[k], 1):
            if la := set(x) - set(cot) - {"diem_lan_hai"}:
                loi.append(f"{k} dòng {i}: khóa lạ {', '.join(sorted(la))}")
            loi += [f"{k} dòng {i}: {c} = {x.get(c)!r} không có trong danh sách của mẫu" for c, v in chon.items() if x.get(c) not in v]
    tin, dc = {x["ma_tin"]: x for x in b["vi_tri"]}, collections.defaultdict(list)
    ma = [x["ma_luot"] for x in b["luot"]]
    loi += [f"Trùng mã lượt {m}" for m, n in collections.Counter(ma).items() if n > 1]
    for x in b["doi_chieu"]:
        dc[x["ma_luot"]].append(x)
    loi += [f"Đối chiếu có mã lượt lạ {m}" for m in dc if m not in set(ma)]
    for m, ds in dc.items():
        loi += [f"{m}: tiêu chí {t} lặp" for t, n in collections.Counter(x["ma_tc"] for x in ds).items() if n > 1]
        loi += [f"{m} {x['ma_tc']}: ghi {x['ket_qua']} nhưng thiếu câu trích hoặc trang" for x in ds if x["ket_qua"] in ("Đạt", "Không đạt") and not (x.get("trich") and x.get("trang"))]
        loi += [f"{m} {x['ma_tc']}: chưa đủ thông tin nhưng thiếu câu hỏi" for x in ds if x["ket_qua"] == "Chưa đủ thông tin" and not x.get("cau_hoi")]
    for x in b["luot"]:
        m, d, d2, q = x["ma_luot"], x.get("diem"), x.get("diem_lan_hai"), x["theo_quy_tac"]
        if x.get("ma_tin") and x["ma_tin"] not in tin:
            loi.append(f"{m}: mã tin {x['ma_tin']} không có ở trang Theo vị trí")
        if d is not None and (not x.get("ma_tin") or len(dc[m]) != tin.get(x["ma_tin"], {}).get("so_tieu_chi")):
            loi.append(f"{m}: có điểm nhưng thiếu mã tin hoặc sai số tiêu chí")
        if q == "Đủ điều kiện" and (d is None or d < ng["goi"]):
            loi.append(f"{m}: Đủ điều kiện nhưng chưa có điểm hoặc dưới ngưỡng gọi")
        if x["nhan_dien"] == "Đã xác định" and phai_cham_lai(d, ng, bien) and q in ("Đủ điều kiện", "Dưới ngưỡng loại"):
            if d2 is None:
                loi.append(f"{m}: {d} điểm phải chấm lần hai trước khi kết luận {q}")
            elif khac_nhom(d, d2, ng):
                loi.append(f"{m}: lần một {d}, lần hai {d2} khác nhóm, phải ghi Mâu thuẫn")
        if q in ("Đủ điều kiện", "Dưới ngưỡng loại", "Không đạt bắt buộc") and not (x.get("ly_do") and x.get("cau_hoi")):
            loi.append(f"{m}: thiếu lý do hoặc việc cần làm")
    return loi


def dien(b: dict, ra: Path, mau: Path = MAU) -> None:
    import openpyxl
    if loi := kiem(b):
        raise SystemExit(f"Chưa tạo bảng, còn {len(loi)} lỗi:\n- " + "\n- ".join(loi[:40]))
    wb = openpyxl.load_workbook(mau)
    for ten, khoa, cot in (("Theo vị trí", "vi_tri", VI_TRI), ("Kết quả", "luot", LUOT), ("Đối chiếu", "doi_chieu", DOI_CHIEU)):
        ws = wb[ten]
        for i, x in enumerate(b[khoa], DONG_DAU):
            cao = 1
            for k, c in cot.items():
                if (v := x.get(k)) is None:
                    continue
                o = ws[f"{c}{i}"]
                if o.data_type == "f":
                    raise SystemExit(f"Mẫu đã đổi: {ten}!{c}{i} là công thức, không ghi đè")
                o.value = v
                if isinstance(v, str):
                    o.data_type = "s"  # chữ bắt đầu bằng dấu = trong CV không thành công thức
                    if not v.startswith("http"):
                        cao = max(cao, sum(max(1, math.ceil(len(z) * 1.12 / (ws.column_dimensions[c].width or 10))) for z in v.split("\n")))
            if khoa != "vi_tri":
                ws.row_dimensions[i].height = min(400, cao * 15 + 4)
    if b["luot"]:
        wb["HR kiểm tra"]["C5"] = b["luot"][0]["ma_luot"]
    wb.calculation.fullCalcOnLoad = True
    wb.save(ra)


def main(a: list[str]) -> int:
    if len(a) < 2 or a[0] not in ("can-cham-lai", "dien") or (a[0] == "dien" and len(a) < 3):
        print(__doc__)
        return 2
    b = json.loads(Path(a[1]).read_text(encoding="utf-8-sig"))
    if a[0] == "can-cham-lai":
        ds = [x["ma_luot"] for x in b["luot"] if x.get("diem_lan_hai") is None and phai_cham_lai(x.get("diem"), b["nguong"], b.get("bien", 5))]
        print(f"{len(ds)} lượt phải chấm lần hai" + (": " + ", ".join(ds) if ds else ""))
        return 0
    dien(b, Path(a[2]))
    n = collections.Counter(x["theo_quy_tac"] for x in b["luot"])
    print(f"Đã lập bảng {len(b['luot'])} lượt: {a[2]}\n" + "\n".join(f"- {k}: {v}" for k, v in n.most_common()))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
