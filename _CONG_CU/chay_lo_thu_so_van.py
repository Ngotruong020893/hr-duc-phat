"""Chạy thử từ đầu đến cuối luồng nhận CV → lọc → bàn giao sơ vấn → ghi kết quả gọi, trên lô GIẢ 7 tệp, 6 đơn (FROMDT mục 9).

Không cần Claude: phần "AI đọc CV" dùng tệp đánh giá mẫu của du_lieu_so_van.py. Mục đích: kiểm script và xem đầu ra mẫu.
Ghi vào <ra> (mặc định _SKILL_SRC/_KET_QUA_LO_THU_SO_VAN): từng bước một thư mục, BAO_CAO_LO_THU.md tóm tắt kỳ vọng / thực tế.

Dùng: uv run python chay_lo_thu_so_van.py [--ra <thư mục>]
"""
from __future__ import annotations

import contextlib
import csv
import io
import json
import shutil
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parent
sys.path.insert(0, str(GOC / "modules"))
sys.path.insert(0, str(GOC / "tests"))
import ban_giao_so_van as bg  # noqa: E402
import du_lieu_so_van as dl  # noqa: E402
import tiep_nhan  # noqa: E402


def chay(*a) -> tuple[int, dict]:
    f = io.StringIO()
    with contextlib.redirect_stdout(f):
        ma = bg.main([str(x) for x in a])
    t = f.getvalue()
    try:
        return ma, json.loads(t[t.index("{"):])
    except ValueError:
        return ma, {"_in": t}


def sua(p: Path, ma_don: str, **g) -> None:
    with p.open(encoding="utf-8-sig") as f:
        dong = list(csv.DictReader(f))
    for r in dong:
        if r["ma_don"] == ma_don:
            r.update(g)
    with p.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(dong[0]))
        w.writeheader()
        w.writerows(dong)


def main(argv) -> int:
    ra = Path(argv[argv.index("--ra") + 1]) if "--ra" in argv else GOC.parent / "_SKILL_SRC" / "_KET_QUA_LO_THU_SO_VAN"
    if ra.exists():
        shutil.rmtree(ra)
    vao = dl.tao(ra / "00_DAU_VAO")
    dm = tiep_nhan.lap(vao["cv"], vao["tiep_nhan"], ra / "01_TIEP_NHAN")
    sua(vao["tiep_nhan"], "A05", rut_don="có")  # A05 rút hồ sơ sau khi tiếp nhận, trước lúc xuất
    so, nn = ra / "so_ban_giao.json", ra / "noi_nhan_mo_phong.json"
    dmp = ra / "01_TIEP_NHAN" / "danh_muc.json"
    chung = ("--cau-hinh", vao["cau_hinh"], "--danh-muc", dmp, "--danh-gia", vao["danh_gia"], "--so", so,
             "--tiep-nhan", vao["tiep_nhan"], "--ngay", "2026-12-18")
    ket = []

    def ghi(buoc, ky_vong, thuc_te, dat):
        ket.append((buoc, ky_vong, thuc_te, "ĐẠT" if dat else "CHƯA ĐẠT"))

    ds = dm["doi_soat"]
    ghi("Tiếp nhận", "7 tệp, 6 đơn, 6 người, 1 tệp trùng, 1 tệp không đọc được",
        f"{ds['so_tep']} tệp, {ds['so_don']} đơn, {ds['so_nguoi']} người, {ds['so_tep_trung']} trùng, {ds['so_tep_khong_doc_duoc']} không đọc được",
        (ds["so_tep"], ds["so_don"], ds["so_nguoi"], ds["so_tep_trung"], ds["so_tep_khong_doc_duoc"]) == (7, 6, 6, 1, 1))
    _, k1 = chay("loc", "--ra", ra / "02_LOC_LAN_1", *chung)
    mong = {"A01": "DU_DIEU_KIEN_GOI", "A02": "CHO_BO_SUNG", "A03": "CAN_RA_SOAT", "A04": "CHO_BO_SUNG", "A05": "DUNG_LIEN_HE", "A06": "LOI_DOC"}
    ghi("Lọc lần 1: trạng thái", json.dumps(mong, ensure_ascii=False), json.dumps(k1["trang_thai"], ensure_ascii=False), k1["trang_thai"] == mong)
    ghi("Lọc lần 1: danh sách gọi", "chỉ A01|SO_VAN", ", ".join(k1["viec_goi_moi"]), k1["viec_goi_moi"] == ["A01|SO_VAN"])
    _, d1 = chay("day", "--so", so, "--noi-nhan", nn)
    ghi("Bàn giao, nơi nhận xác nhận", "A01 DA_BAN_GIAO", ", ".join(d1.get("xac_nhan", [])), d1.get("xac_nhan") == ["A01|SO_VAN"])
    _, k2 = chay("loc", "--ra", ra / "03_CHAY_LAI_CUNG_LO", *chung)
    ghi("Chạy lại cùng lô", "0 việc mới, có lý do", f"{len(k2['viec_goi_moi'])} việc mới; {k2.get('ly_do_danh_sach_rong', '')[:60]}…",
        k2["viec_goi_moi"] == [] and bool(k2.get("ly_do_danh_sach_rong")))
    sua(vao["tiep_nhan"], "A04", dien_thoai="0966 000 004")
    _, k3 = chay("loc", "--ra", ra / "04_BO_SUNG_SO_A04", *chung)
    ghi("Bổ sung số hợp lệ cho A04", "đúng 1 việc mới: A04", ", ".join(k3["viec_goi_moi"]), k3["viec_goi_moi"] == ["A04|SO_VAN"])
    m4, _ = chay("day", "--so", so, "--noi-nhan", nn, "--loi-sau-khi-luu")
    s4 = json.loads(so.read_text(encoding="utf-8"))["viec"]["A04|SO_VAN"]["trang_thai_ban_giao"]
    ghi("Mất kết nối sau khi nơi nhận đã lưu", "mã thoát 3, sổ vẫn CHO_BAN_GIAO", f"mã thoát {m4}, sổ {s4}", m4 == 3 and s4 == "CHO_BAN_GIAO")
    _, d5 = chay("doi-soat", "--so", so, "--noi-nhan", nn)
    chay("day", "--so", so, "--noi-nhan", nn)
    dong = json.loads(nn.read_text(encoding="utf-8"))["dong"]
    ghi("Đối soát khoá rồi thử lại", "A04 được xác nhận, nơi nhận 2 dòng, không trùng", f"xác nhận {d5['xac_nhan']}; nơi nhận {len(dong)} dòng",
        d5["xac_nhan"] == ["A04|SO_VAN"] and sorted(r["KHOA"] for r in dong) == ["A01|SO_VAN", "A04|SO_VAN"])
    kq = ra / "00_DAU_VAO" / "ket_qua_goi.csv"
    with kq.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["ma_don", "lien_lac", "hen_luc", "ket_qua_so_van", "bang_chung_moi", "ky_vong_thu_nhap", "ngay_nhan_viec", "nguoi_ghi", "thoi_diem"])
        w.writerow(["A01", "KHONG_NGHE_MAY", "2026-12-18 14:00", "", "", "", "", "HR-THU-01", "2026-12-18 09:00"])
        w.writerow(["A01", "DA_TRAO_DOI", "", "QUA", "báo giá gần nhất cho nhà máy nước giải khát, 2 máy chiết rót; tự tính giá, chọn cấu hình, gửi khách",
                    "chỉ ghi nhận", "2027-02-01", "HR-THU-01", "2026-12-18 14:00"])
        w.writerow(["A04", "HEN_GOI_LAI", "2026-12-19 10:00", "", "", "", "", "HR-THU-01", "2026-12-18 15:00"])
    _, k6 = chay("ket-qua", "--so", so, "--ket-qua", kq, "--cau-hinh", vao["cau_hinh"], "--danh-gia", vao["danh_gia"],
                 "--danh-muc", dmp, "--ra", ra / "05_KET_QUA_GOI")
    chay("day", "--so", so, "--noi-nhan", nn)
    tt = {r["KHOA"]: r["TRANG_THAI"] for r in json.loads(nn.read_text(encoding="utf-8"))["dong"]}
    ghi("Ghi kết quả gọi", "A01 QUA có phiếu chuyên môn; A04 hẹn gọi lại còn mở; nơi nhận A01 XONG_SO_VAN, A04 DANG_GOI",
        f"phiếu {k6.get('phieu_ban_giao_chuyen_mon')}; mở {[m['KHOA'] for m in k6.get('viec_dang_mo', [])]}; nơi nhận {tt}",
        k6.get("phieu_ban_giao_chuyen_mon") == ["BanGiaoChuyenMon_A01.docx"] and [m["KHOA"] for m in k6["viec_dang_mo"]] == ["A04|SO_VAN"]
        and tt == {"A01|SO_VAN": "XONG_SO_VAN", "A04|SO_VAN": "DANG_GOI"})
    dat = sum(1 for x in ket if x[3] == "ĐẠT")
    bc = ["# Kết quả lô thử bàn giao sơ vấn (dữ liệu giả, FROMDT mục 9)", "",
          f"Chạy bằng `_CONG_CU/chay_lo_thu_so_van.py`. {dat}/{len(ket)} bước đạt. Phần đọc CV dùng tệp đánh giá mẫu, không có Claude: "
          "đây là kiểm thử script, không thay cho ca thử trong Claude Code.", "",
          "| Bước | Kỳ vọng | Thực tế | Kết quả |", "|---|---|---|---|"] + [f"| {a} | {b} | {c} | {d} |" for a, b, c, d in ket] + [
          "", "Đầu ra để xem:",
          "- Danh sách gọi: `02_LOC_LAN_1/GOI/*.xlsx`; phiếu gọi A01: `02_LOC_LAN_1/GOI/PhieuGoi_A01.docx`.",
          "- Sổ kiểm soát: `02_LOC_LAN_1/KIEM_SOAT/*.xlsx`; báo cáo: `02_LOC_LAN_1/BAO_CAO/*.xlsx`.",
          "- Phiếu A04 sau khi bổ sung số: `04_BO_SUNG_SO_A04/GOI/PhieuGoi_A04.docx`.",
          "- Phiếu bàn giao chuyên môn A01: `05_KET_QUA_GOI/CHUYEN_MON/BanGiaoChuyenMon_A01.docx`.",
          "- Sổ bàn giao: `so_ban_giao.json`; nơi nhận mô phỏng: `noi_nhan_mo_phong.json`."]
    (ra / "BAO_CAO_LO_THU.md").write_text("\n".join(bc) + "\n", encoding="utf-8")
    print("\n".join(f"{d}  {a}: {c}" for a, b, c, d in ket))
    print(f"{dat}/{len(ket)} bước đạt. Kết quả: {ra}")
    return 0 if dat == len(ket) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
