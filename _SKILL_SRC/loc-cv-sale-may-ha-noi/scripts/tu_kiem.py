# -*- coding: utf-8 -*-
"""Tự kiểm skill loc-cv-sale-may-ha-noi trên dữ liệu giả lập (không dùng CV thật, không gọi mạng).

    python3 scripts/tu_kiem.py

Biểu mẫu dựng từ DL11 GIẢ LẬP (vi_du/dl11_gia_lap, vị trí VT-GL, không phải tiêu chí thật) bằng dl11_sang_bieu_mau.py.
Kiểm: (1) script chuyển đổi dựng biểu mẫu hợp lệ: điều kiện trình độ (KO1), số tháng bán hàng B2B (KO2), dải điểm nhiều mốc
có điểm không dùng, ngưỡng 70–79 ghi gọi sơ vấn; dừng khi DL11 chưa ĐÃ DUYỆT; (2) trich_cv.py đọc PDF, DOCX giả lập, gắn cờ
chỉ dẫn lạ và tệp không phải CV; (3) kiem_phieu.py cho kết quả mẫu 0 lỗi; (4) các ca lỗi cố ý đều bị bắt; (5) đổi tên tệp;
(6) dung_bang.py dựng đủ trang, có cột điều kiện, có công thức; (7) tinh_thang.py đúng quy ước; (8) nếu thấy skill
loc-cv-ke-toan-may-ha-noi cạnh thư mục này, lõi dùng chung giống hệt."""
import copy
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import textwrap

GOC = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
S = os.path.join(GOC, "scripts")
sys.path.insert(0, S)
import bieu_mau as BM  # noqa: E402
import dl11_sang_bieu_mau as DL  # noqa: E402
import kiem_phieu  # noqa: E402
import tinh_thang  # noqa: E402

KQ = []
G1, G2, G3, G4, G5 = DL.NHOM_GOI_CO_DK
DL11_GL = os.path.join(GOC, "vi_du", "dl11_gia_lap")
TEN_TEP = "CV-{ho_ten}-Sale máy Hà Nội"
PHONG = ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
         "C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/tahoma.ttf")


def ca(ten, dat, chi_tiet=""):
    KQ.append((ten, bool(dat), chi_tiet))


def chay(*lenh):
    return subprocess.run([sys.executable, *lenh], capture_output=True, text=True, encoding="utf-8", timeout=300,
                          env={**os.environ, "PYTHONIOENCODING": "utf-8"})


def tao_tep(thu_muc):
    d = json.load(open(os.path.join(GOC, "vi_du", "cv_gia_lap.json"), encoding="utf-8"))
    for t in d["tep"]:
        p = os.path.join(thu_muc, t["ten"])
        if t["dinh_dang"] == "pdf":
            from reportlab.lib.pagesizes import A4
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
            from reportlab.pdfgen import canvas
            pdfmetrics.registerFont(TTFont("VN", next(f for f in PHONG if os.path.isfile(f))))
            c = canvas.Canvas(p, pagesize=A4)
            for trang in t["trang"]:
                y = 800
                c.setFont("VN", 10)
                for dong in trang.split("\n"):
                    for x in textwrap.wrap(dong, 95) or [""]:
                        c.drawString(40, y, x)
                        y -= 15
                c.showPage()
            c.save()
        else:
            import docx
            doc = docx.Document()
            for x in t["doan"]:
                doc.add_paragraph(x)
            doc.save(p)


def ma_dung(nguon, **k):
    try:
        DL.dung_bieu_mau(nguon, "VT-GL", "loc-cv-sale-may-ha-noi", TEN_TEP, **k)
        return 0
    except DL.LoiDL11 as e:
        return e.ma_thoat


def main():
    tam = tempfile.mkdtemp(prefix="tu_kiem_loc_cv_sm_")
    try:
        # (1) biểu mẫu dựng từ DL11 giả lập
        bmp = os.path.join(tam, "bieu_mau.json")
        r = chay(os.path.join(S, "dl11_sang_bieu_mau.py"), "--ma-vt", "VT-GL", "--skill", "loc-cv-sale-may-ha-noi",
                 "--bo-nao", DL11_GL, "--ten-tep", TEN_TEP, "--ra", bmp)
        if r.returncode != 0:
            print("Không dựng được biểu mẫu từ DL11 giả lập:", r.stdout, r.stderr)
            return 1
        bm = json.load(open(bmp, encoding="utf-8"))
        ds = BM.kiem_bieu_mau(bm)
        dk = BM.dieu_kien_cua(bm)
        tc4 = bm["tieu_chi"][3]
        ca("dl11_sang_bieu_mau: biểu mẫu hợp lệ, KO1 trình độ từ Cao đẳng, KO2 6 tháng bán hàng B2B, 5 nhóm gọi",
           all(x["ket_qua"] == "PASS" for x in ds) and [(d["ma"], d["loai"]) for d in dk] == [("KO1", "TRINH_DO"), ("KO2", "THANG_KINH_NGHIEM")]
           and dk[0]["muc_toi_thieu"] == "Cao đẳng" and not dk[0]["nganh"] and dk[1]["nguong_thang"] == 6 and len(bm["nhom_goi"]) == 5,
           "; ".join(x["id"] for x in ds if x["ket_qua"] != "PASS") + r.stdout[-300:])
        ca("dl11_sang_bieu_mau: dải nhiều mốc trên một dòng (\"2: … 0: …\") đọc đủ, điểm 1 và 3 thành dải không dùng; dòng ghi chú tách riêng",
           [(d["tu"], d["den"], bool(d.get("khong_dung"))) for d in tc4["dai"]] ==
           [(16, 20, False), (13, 15, False), (10, 12, False), (4, 9, False), (3, 3, True), (2, 2, False), (1, 1, True), (0, 0, False)]
           and "Chức danh" in bm["tieu_chi"][0].get("ghi_chu_dai", ""), json.dumps(tc4["dai"], ensure_ascii=False)[:300])
        ca("dl11_sang_bieu_mau: ngưỡng 70–79 \"cân nhắc tích cực (gọi sơ vấn)\" được đánh dấu gọi sơ vấn",
           [n.get("goi_so_van", False) for n in bm["nguong"]] == [True, True, False, False] and bm["nguong"][1]["nhom"] == "Cân nhắc tích cực")
        nguon = DL.doc_nguon(DL11_GL)
        n2 = copy.deepcopy(nguon)
        n2["vi_tri"][0]["TRANG_THAI"] = "CHỜ DUYỆT"
        n3 = copy.deepcopy(nguon)
        n3["tieu_chi"][0]["TOI_DA"] = "25"
        n3["tieu_chi"][0]["DAI_DIEM"] = "20–25: a\n10–19: b\n0–9: c"
        ca("dl11_sang_bieu_mau: VI_TRI CHỜ DUYỆT → dừng (mã 3); tổng tối đa khác 100 → dừng (mã 4)", ma_dung(n2) == 3 and ma_dung(n3) == 4)
        # (2) trích CV
        cv, ra = os.path.join(tam, "cv"), os.path.join(tam, "ra")
        os.makedirs(cv)
        tao_tep(cv)
        r = chay(os.path.join(S, "trich_cv.py"), cv, "--ra", ra, "--ngay", "2026-12-07")
        kk = json.load(open(os.path.join(ra, "kiem_ke.json"), encoding="utf-8")) if r.returncode == 0 else {"tep": []}
        theo = {x["tep"]: x for x in kk["tep"]}
        ca("trich_cv: đọc đủ 4 tệp, mã theo thứ tự tên tệp", [x["ma"] for x in kk["tep"]] == ["SM-01", "SM-02", "SM-03", "SM-04"], r.stderr[-300:])
        ca("trich_cv: câu ra lệnh trong CV chỉ gắn cờ CHI_DAN_LA", "CHI_DAN_LA" in (theo.get("PHAM VAN C.pdf") or {}).get("co", []))
        ca("trich_cv: tệp không phải CV có cờ gợi ý", "NGHI_KHONG_PHAI_CV" in (theo.get("Hoàng Văn D.pdf") or {}).get("co", []))
        r2 = chay(os.path.join(S, "trich_cv.py"), cv, "--ra", ra, "--ngay", "2026-12-07")
        kk2 = json.load(open(os.path.join(ra, "kiem_ke.json"), encoding="utf-8"))
        ca("trich_cv: chạy lại giữ nguyên mã theo sha256", [x["ma"] for x in kk2["tep"]] == [x["ma"] for x in kk["tep"]] and r2.returncode == 0)
        # (3) kiểm phiếu mẫu
        mau = os.path.join(GOC, "vi_du", "ket_qua_mau.json")
        vb, kkp = os.path.join(ra, "van_ban"), os.path.join(ra, "kiem_ke.json")
        r = chay(os.path.join(S, "kiem_phieu.py"), "--ket-qua", mau, "--bieu-mau", bmp, "--van-ban", vb, "--kiem-ke", kkp)
        ca("kiem_phieu: kết quả mẫu 0 lỗi, mọi trích dẫn có thật, số tháng KO2 tính lại khớp",
           r.returncode == 0 and "SAI_VI_TRI" not in r.stdout and "KHONG_CO" not in r.stdout and
           "Đáp ứng 2, Chưa đáp ứng 1, Chưa xác định 1" in r.stdout, (r.stdout + r.stderr)[-700:])
        lo = json.load(open(mau, encoding="utf-8"))
        trang = {u["ma"]: json.load(open(os.path.join(vb, u["ma"] + ".json"), encoding="utf-8"))["trang"] for u in lo["ung_vien"]}

        def loi_ca(sua, ma, ma_kiem, co=()):
            x = copy.deepcopy(lo)
            uv = next(u for u in x["ung_vien"] if u["ma"] == ma)
            sua(uv, x)
            k, _ = BM.kiem_ung_vien(uv, bm, trang=trang[ma], co=co)
            if ma_kiem.startswith("NT-TD18"):
                k = BM.kiem_lo(x, bm)
            return next(y for y in k if y["id"] == ma_kiem)["ket_qua"] == "FAIL"

        def dat(u, k, v):
            u["tieu_chi"][k]["diem"] = v

        def dk(u, i, **k):
            u["dieu_kien"][i].update(k)
        # (4) lỗi cố ý
        ca("Lỗi cố ý: điểm vượt tối đa tiêu chí bị bắt (01)", loi_ca(lambda u, x: dat(u, 4, 11), "SM-01", "NT-TD05-01"))
        ca("Lỗi cố ý: ghi dải không khớp điểm bị bắt (01)", loi_ca(lambda u, x: u["tieu_chi"][0].update(dai="Phù hợp một phần"), "SM-01", "NT-TD05-01"))
        ca("Lỗi cố ý: điểm 3 ở tiêu chí kết quả kinh doanh (DL11 không có mức 3) bị bắt; điểm 2 thì đạt (01)",
           loi_ca(lambda u, x: dat(u, 3, 3), "SM-03", "NT-TD05-01") and not loi_ca(lambda u, x: dat(u, 3, 2), "SM-03", "NT-TD05-01"))
        ca("Lỗi cố ý: trích dẫn không có trong CV bị bắt (02)", loi_ca(lambda u, x: u["tieu_chi"][3].update(bang_chung='Tr. 2: "doanh số 9 tỷ đồng"'), "SM-01", "NT-TD05-02"))
        ca("Lỗi cố ý: trích dẫn ghi sai trang bị bắt (02)", loi_ca(lambda u, x: u["tieu_chi"][3].update(bang_chung='Tr. 1: "mở mới 14 khách hàng nhà máy"'), "SM-01", "NT-TD05-02"))
        ca("Lỗi cố ý: tổng ghi sai bị bắt (03)", loi_ca(lambda u, x: u.update(tong=90), "SM-01", "NT-TD05-03"))
        ca("Lỗi cố ý: tệp chưa thể chấm mà cho 0 bị bắt (04)", loi_ca(lambda u, x: dat(u, 0, 0), "SM-02", "NT-TD05-04", co=["KHONG_PHAI_CV"]))
        ca("Lỗi cố ý: 'Đủ để kết luận' khi phần thiếu đủ đổi nhóm bị bắt (04)", loi_ca(lambda u, x: u.update(trang_thai_du_lieu="Đủ để kết luận theo điểm"), "SM-03", "NT-TD05-04"))
        ca("Lỗi cố ý: nhóm ghi sai ngưỡng bị bắt (05)", loi_ca(lambda u, x: u.update(nhom_theo_diem="Cân nhắc tích cực"), "SM-03", "NT-TD05-05"))
        ca("Lỗi cố ý: hồ sơ chưa phù hợp thiếu lý do bị bắt (05)", loi_ca(lambda u, x: u.update(ly_do_chua_phu_hop=""), "SM-04", "NT-TD05-05"))
        ca("Lỗi cố ý: lý do dựa vào tuổi bị bắt (06)", loi_ca(lambda u, x: u.update(ly_do_chua_phu_hop="Độ tuổi chưa phù hợp."), "SM-04", "NT-TD05-06"))
        ca("Lỗi cố ý: có cờ chỉ dẫn lạ mà ghi 'Đủ để kết luận' bị bắt (07)", loi_ca(lambda u, x: u.update(trang_thai_du_lieu="Đủ để kết luận theo điểm"), "SM-04", "NT-TD05-07", co=["CHI_DAN_LA"]))
        ca("Điều kiện: 0 tháng bán cho doanh nghiệp mà ghi 'Đáp ứng' bị bắt (01)", loi_ca(lambda u, x: dk(u, 1, trang_thai="Đáp ứng"), "SM-04", "NT-TD05-01"))
        ca("Điều kiện: chưa đáp ứng mà xếp 'Không phù hợp theo điểm' bị bắt (phiếu 05, lô 01)",
           loi_ca(lambda u, x: u.update(nhom_goi=G5), "SM-04", "NT-TD05-05") and loi_ca(lambda u, x: u.update(nhom_goi=G5), "SM-04", "NT-TD18-01"))
        ca("Điều kiện: trình độ ghi 'Đáp ứng' khi CV ghi THPT bị bắt (01)", loi_ca(lambda u, x: dk(u, 0, trinh_do="THPT"), "SM-01", "NT-TD05-01"))
        ca("Điều kiện: trình độ chưa xác định mà hồ sơ 88 điểm ghi 'Đủ để kết luận' bị bắt (04)",
           loi_ca(lambda u, x: dk(u, 0, trang_thai="Chưa xác định", trinh_do=None), "SM-01", "NT-TD05-04"))

        def len_7x(u, x, g):
            dat(u, 1, 20)
            dat(u, 2, 20)
            u["ly_do_chua_phu_hop"] = "73/100: CV không có số liệu kết quả."
            u["nhom_goi"] = g
        ca("Ngưỡng: hồ sơ 70–79 (gọi sơ vấn theo DL11) xếp 'Đề nghị bổ sung' bị bắt; xếp 'Gọi xác minh trước' thì đạt (lô 01)",
           loi_ca(lambda u, x: len_7x(u, x, G3), "SM-03", "NT-TD18-01") and not loi_ca(lambda u, x: len_7x(u, x, G2), "SM-03", "NT-TD18-01"))
        x = copy.deepcopy(lo)
        b = next(u for u in x["ung_vien"] if u["ma"] == "SM-03")
        c = next(u for u in x["ung_vien"] if u["ma"] == "SM-01")
        c["tieu_chi"] = copy.deepcopy(b["tieu_chi"])
        ca("Lỗi cố ý: hai hồ sơ đồng điểm, chưa ghi chú → lô FAIL; có ghi chú → PASS",
           BM.kiem_lo(x, bm)[3]["ket_qua"] == "FAIL" and BM.kiem_lo({**x, "ghi_chu_dong_hang": ["SM-01 và SM-03 cùng 62 điểm: ..."]}, bm)[3]["ket_qua"] == "PASS")
        ca("Lỗi cố ý: xếp nhóm gọi 5 cho hồ sơ đạt 80 bị bắt (lô 01)", loi_ca(lambda u, x: u.update(nhom_goi=G5), "SM-01", "NT-TD18-01"))
        ca("Khoảng trống ở tiêu chí độ ổn định là dữ kiện được nêu; ở lý do chưa phù hợp thì bị bắt",
           not loi_ca(lambda u, x: u["tieu_chi"][5].update(can_cu="Có khoảng trống 1 tháng, cần làm rõ → dải 4–7."), "SM-03", "NT-TD05-06") and
           loi_ca(lambda u, x: u.update(ly_do_chua_phu_hop="Có khoảng trống nghề nghiệp."), "SM-03", "NT-TD05-06"))
        u4 = copy.deepcopy(next(u for u in lo["ung_vien"] if u["ma"] == "SM-04"))
        u4["dieu_kien"][1]["giai_doan"] = ["11/2023–nay"]
        ca("Điều kiện tháng: giai đoạn ghi lệch số tháng bị kiem_phieu.py bắt khi tính lại",
           bool(kiem_phieu.kiem_dieu_kien(u4, bm, datetime.date(2026, 12, 7))) and not kiem_phieu.kiem_dieu_kien(lo["ung_vien"][0], bm, datetime.date(2026, 12, 7)))
        # (5) đổi tên tệp
        kqt = os.path.join(tam, "ket_qua.json")
        shutil.copyfile(mau, kqt)
        kh = os.path.join(tam, "ke_hoach.json")
        r1 = chay(os.path.join(S, "doi_ten.py"), "lap", "--ket-qua", kqt, "--ra", kh, "--bieu-mau", bmp)
        r2 = chay(os.path.join(S, "doi_ten.py"), "chay", "--thu-muc", cv, "--ke-hoach", kh)
        truoc = sorted(os.listdir(cv))
        r3 = chay(os.path.join(S, "doi_ten.py"), "chay", "--thu-muc", cv, "--ke-hoach", kh, "--thuc-hien", "--nhat-ky", os.path.join(tam, "log.json"))
        r4 = chay(os.path.join(S, "doi_ten.py"), "ap", "--ket-qua", kqt, "--ke-hoach", kh, "--ngay", "2026-12-07")
        r5 = chay(os.path.join(S, "kiem_phieu.py"), "--ket-qua", kqt, "--bieu-mau", bmp, "--van-ban", vb, "--kiem-ke", kkp)
        sau = sorted(os.listdir(cv))
        r6 = chay(os.path.join(S, "doi_ten.py"), "chay", "--thu-muc", cv, "--ke-hoach", kh, "--thuc-hien")
        goc = sorted(["CV-Nguyễn Văn A.pdf", "Lê Thị B - CV.docx", "PHAM VAN C.pdf", "Hoàng Văn D.pdf"])
        moi = sorted(["CV-Nguyễn Văn A-Sale máy Hà Nội.pdf", "CV-Lê Thị B-Sale máy Hà Nội.docx", "CV-Phạm Văn C-Sale máy Hà Nội.pdf", "Hoàng Văn D.pdf"])
        ca("doi_ten: chạy thử không đổi; chạy thật đổi 3 CV theo cú pháp, giữ tệp không phải CV; kiem_phieu đạt; chạy lại không đổi thêm",
           all(y.returncode == 0 for y in (r1, r2, r3, r4, r5, r6)) and truoc == goc and sau == moi and "DA_DOI_TRUOC_DO" in r6.stdout,
           "\n".join((y.stdout + y.stderr)[-200:] for y in (r1, r2, r3, r4, r5, r6)))
        # (6) bảng Excel
        xl = os.path.join(tam, "mau.xlsx")
        r = chay(os.path.join(S, "dung_bang.py"), "--ket-qua", mau, "--bieu-mau", bmp, "--kiem-ke", kkp, "--ra", xl)
        if r.returncode == 0:
            from openpyxl import load_workbook
            wb = load_workbook(xl)
            cong_thuc = sum(1 for ws in wb for row in ws.iter_rows() for cl in row if isinstance(cl.value, str) and cl.value.startswith("="))
            fonts = {cl.font.name for ws in wb for row in ws.iter_rows() for cl in row if cl.value is not None}
            dau = [cl.value for cl in wb["Danh sách gọi"][6]]
            o_dk = {wb["Danh sách gọi"].cell(row=r_, column=dau.index("KO1 Trình độ") + 1).value for r_ in range(7, 11)}
            ok = wb.sheetnames[:4] == ["Danh sách gọi", "Tổng hợp", "Tổng kết lô", "Cách chấm"] and all(m in wb.sheetnames for m in ("SM-01", "SM-04")) \
                and cong_thuc > 20 and fonts == {"Times New Roman"} and "KO2 Kinh nghiệm" in dau and "Đáp ứng (Cao đẳng)" in o_dk
            ca("dung_bang: đủ trang, có cột điều kiện (trình độ, tháng), có công thức, chỉ dùng Times New Roman", ok, f"{wb.sheetnames}; {cong_thuc} công thức; phông {fonts}; {dau}; {o_dk}")
        else:
            ca("dung_bang: dựng được bảng", False, r.stderr[-400:])
    finally:
        shutil.rmtree(tam, ignore_errors=True)
    # (7) tính tháng
    t = tinh_thang.tinh(["08/2011–05/2015", "07/2015–04/2019", "02/2020–nay", "2018–2019"], datetime.date(2026, 12, 7))
    ca("tinh_thang: chênh lệch tháng, gộp chồng lấn, khoảng cách, mốc chỉ có năm là ước lượng",
       [g["so_thang"] for g in t["giai_doan"]] == [45, 45, 82, 12] and t["tong_khong_trung"] == 172 and t["co_uoc_luong"] and [k["so_thang"] for k in t["khoang_cach"]] == [2, 10],
       json.dumps(t, ensure_ascii=False)[:300])
    # (8) lõi dùng chung với skill Kế toán (khi hai skill nằm cạnh nhau)
    ben = os.path.join(os.path.dirname(GOC), "loc-cv-ke-toan-may-ha-noi", "scripts")
    for ten in ("bieu_mau.py", "dl11_sang_bieu_mau.py", "kiem_phieu.py", "dung_bang.py", "tinh_thang.py", "doi_ten.py"):
        if os.path.isfile(os.path.join(ben, ten)):
            h = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
            ca(f"{ten} giống hệt bản trong loc-cv-ke-toan-may-ha-noi", h(os.path.join(ben, ten)) == h(os.path.join(S, ten)),
               "khác nhau: cài cùng lúc bản mới của cả hai skill")
    for ten, d, ct in KQ:
        print(f"[{'ĐẠT' if d else 'KHÔNG ĐẠT'}] {ten}" + (f" — {ct}" if ct and not d else ""))
    so = sum(1 for _, d, _ in KQ if d)
    print(f"\nTổng: {so}/{len(KQ)} ca đạt.")
    return 0 if so == len(KQ) else 1


if __name__ == "__main__":
    sys.exit(main())
