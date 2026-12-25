# -*- coding: utf-8 -*-
"""Tự kiểm skill loc-cv-ke-toan-may-ha-noi trên dữ liệu giả lập (không dùng CV thật, không gọi mạng).

    python3 scripts/tu_kiem.py

Biểu mẫu dựng từ DL11 GIẢ LẬP (vi_du/dl11_gia_lap, vị trí VT-GL, không phải tiêu chí thật) bằng dl11_sang_bieu_mau.py.
Kiểm: (1) script chuyển đổi dựng biểu mẫu hợp lệ, có điều kiện tối thiểu theo tháng (KO1) và trình độ (KO2); dừng khi DL11
chưa ĐÃ DUYỆT hoặc ngưỡng lệch DL08; (2) trich_cv.py đọc PDF, DOCX giả lập, gắn cờ chỉ dẫn lạ và tệp không phải CV;
(3) kiem_phieu.py cho kết quả mẫu 0 lỗi, tính lại số tháng khớp, bắt biểu mẫu đã đổi; (4) các ca lỗi cố ý đều bị bắt, kể cả
lỗi về điều kiện tối thiểu; (5) đổi tên tệp; (6) dung_bang.py dựng đủ trang, có cột điều kiện, có công thức, chỉ Times New Roman;
(7) tinh_thang.py đúng quy ước; (8) nếu thấy skill loc-cv-sale-may-ha-noi cạnh thư mục này, lõi dùng chung giống hệt."""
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
TEN_TEP = "CV-{ho_ten}-Kế toán tổng hợp nội bộ"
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
        DL.dung_bieu_mau(nguon, "VT-GL", "loc-cv-ke-toan-may-ha-noi", TEN_TEP, **k)
        return 0
    except DL.LoiDL11 as e:
        return e.ma_thoat


def main():
    tam = tempfile.mkdtemp(prefix="tu_kiem_loc_cv_kt_")
    try:
        # (1) biểu mẫu dựng từ DL11 giả lập
        bmp = os.path.join(tam, "bieu_mau.json")
        r = chay(os.path.join(S, "dl11_sang_bieu_mau.py"), "--ma-vt", "VT-GL", "--skill", "loc-cv-ke-toan-may-ha-noi",
                 "--bo-nao", DL11_GL, "--ten-tep", TEN_TEP, "--ra", bmp)
        if r.returncode != 0:
            print("Không dựng được biểu mẫu từ DL11 giả lập:", r.stdout, r.stderr)
            return 1
        bm = json.load(open(bmp, encoding="utf-8"))
        ds = BM.kiem_bieu_mau(bm)
        dk = BM.dieu_kien_cua(bm)
        ca("dl11_sang_bieu_mau: biểu mẫu hợp lệ (NT-TD15-01..07), KO1 24 tháng, KO2 trình độ từ Cao đẳng ngành kế toán",
           all(x["ket_qua"] == "PASS" for x in ds) and [(d["ma"], d["loai"]) for d in dk] == [("KO1", "THANG_KINH_NGHIEM"), ("KO2", "TRINH_DO")]
           and dk[0]["nguong_thang"] == 24 and dk[1]["muc_toi_thieu"] == "Cao đẳng" and dk[1]["nganh"] == "kế toán"
           and [t["toi_da"] for t in bm["tieu_chi"]] == [20, 20, 20, 20, 10, 10] and bm["nhom_goi_chua_dap_ung"] == G4,
           "; ".join(x["id"] for x in ds if x["ket_qua"] != "PASS") + r.stdout[-300:])
        nguon = DL.doc_nguon(DL11_GL)
        n2 = copy.deepcopy(nguon)
        n2["tieu_chi"][2]["TRANG_THAI"] = "CHỜ DUYỆT"
        n3 = copy.deepcopy(nguon)
        n3["chinh_sach"][0]["QUY_TAC"] = n3["chinh_sach"][0]["QUY_TAC"].replace("70–79", "75–79")
        n4 = copy.deepcopy(nguon)
        n4["vi_tri"][0]["TRANG_THAI"] = "XUNG ĐỘT"
        ca("dl11_sang_bieu_mau: tiêu chí CHỜ DUYỆT → dừng (mã 3); HCNS cho dùng dự thảo → chạy, ghi nhãn dự thảo",
           ma_dung(n2) == 3 and ma_dung(n2, dung_du_thao=True) == 0 and
           "dự thảo" in DL.dung_bieu_mau(n2, "VT-GL", "x", None, True)[0]["ghi_chu_ai"])
        ca("dl11_sang_bieu_mau: ngưỡng DL08 lệch DL11 hoặc dòng XUNG ĐỘT → dừng (mã 4)", ma_dung(n3) == 4 and ma_dung(n4) == 4)
        b2 = copy.deepcopy(bm)
        b2["dieu_kien_toi_thieu"][0].pop("khi_chua_xac_dinh")
        b3 = copy.deepcopy(bm)
        b3["nhom_goi_chua_dap_ung"] = G1
        t6 = lambda b: next(x for x in BM.kiem_bieu_mau(b) if x["id"] == "NT-TD15-06")["ket_qua"]
        ca("Biểu mẫu: điều kiện thiếu cách xử lý, hoặc nhóm gọi riêng trùng nhóm gọi sơ vấn, bị bắt (NT-TD15-06)", t6(b2) == "FAIL" and t6(b3) == "FAIL")
        # (2) trích CV
        cv, ra = os.path.join(tam, "cv"), os.path.join(tam, "ra")
        os.makedirs(cv)
        tao_tep(cv)
        r = chay(os.path.join(S, "trich_cv.py"), cv, "--ra", ra, "--ngay", "2026-12-07")
        kk = json.load(open(os.path.join(ra, "kiem_ke.json"), encoding="utf-8")) if r.returncode == 0 else {"tep": []}
        theo = {x["tep"]: x for x in kk["tep"]}
        ca("trich_cv: đọc đủ 5 tệp, mã KT theo thứ tự tên tệp", [x["ma"] for x in kk["tep"]] == ["KT-01", "KT-02", "KT-03", "KT-04", "KT-05"] and
           theo.get("Nguyễn Văn B - CV.docx", {}).get("ma") == "KT-04", r.stderr[-300:])
        ca("trich_cv: câu ra lệnh trong CV chỉ gắn cờ CHI_DAN_LA", "CHI_DAN_LA" in (theo.get("LE VAN C.pdf") or {}).get("co", []))
        ca("trich_cv: tệp không phải CV có cờ gợi ý", "NGHI_KHONG_PHAI_CV" in (theo.get("Phạm Thị D.pdf") or {}).get("co", []))
        r2 = chay(os.path.join(S, "trich_cv.py"), cv, "--ra", ra, "--ngay", "2026-12-07")
        kk2 = json.load(open(os.path.join(ra, "kiem_ke.json"), encoding="utf-8"))
        ca("trich_cv: chạy lại giữ nguyên mã theo sha256", [x["ma"] for x in kk2["tep"]] == [x["ma"] for x in kk["tep"]] and r2.returncode == 0)
        # (3) kiểm phiếu mẫu
        mau = os.path.join(GOC, "vi_du", "ket_qua_mau.json")
        vb, kkp = os.path.join(ra, "van_ban"), os.path.join(ra, "kiem_ke.json")
        r = chay(os.path.join(S, "kiem_phieu.py"), "--ket-qua", mau, "--bieu-mau", bmp, "--van-ban", vb, "--kiem-ke", kkp)
        ca("kiem_phieu: kết quả mẫu 0 lỗi, mọi trích dẫn có thật, số tháng KO1 tính lại khớp, KO2 khớp trình độ",
           r.returncode == 0 and "SAI_VI_TRI" not in r.stdout and "KHONG_CO" not in r.stdout and
           "Đáp ứng 2, Chưa đáp ứng 1, Chưa xác định 2" in r.stdout and "Đáp ứng 3, Chưa đáp ứng 0, Chưa xác định 2" in r.stdout,
           (r.stdout + r.stderr)[-700:])
        lo = json.load(open(mau, encoding="utf-8"))
        lo_sai = {**lo, "bieu_mau_dau_van_tay": "000000000000"}
        p_sai = os.path.join(tam, "kq_dau_sai.json")
        json.dump(lo_sai, open(p_sai, "w", encoding="utf-8"), ensure_ascii=False)
        r = chay(os.path.join(S, "kiem_phieu.py"), "--ket-qua", p_sai, "--bieu-mau", bmp)
        ca("kiem_phieu: lô chấm theo biểu mẫu cũ (dấu vân tay khác) bị bắt", r.returncode == 1 and "DL11 đã đổi" in r.stdout, r.stdout[-300:])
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

        def dk(u, i=0, **k):
            u["dieu_kien"][i].update(k)
        # (4) lỗi cố ý
        ca("Lỗi cố ý: điểm vượt tối đa tiêu chí bị bắt (01)", loi_ca(lambda u, x: dat(u, 4, 11), "KT-01", "NT-TD05-01"))
        ca("Lỗi cố ý: ghi dải không khớp điểm bị bắt (01)", loi_ca(lambda u, x: u["tieu_chi"][0].update(dai="Phù hợp một phần"), "KT-01", "NT-TD05-01"))
        ca("Lỗi cố ý: trích dẫn không có trong CV bị bắt (02)", loi_ca(lambda u, x: u["tieu_chi"][3].update(bang_chung='Tr. 1: "công nợ của 500 khách hàng"'), "KT-01", "NT-TD05-02"))
        ca("Lỗi cố ý: trích dẫn ghi sai trang bị bắt (02)", loi_ca(lambda u, x: u["tieu_chi"][4].update(bang_chung='Tr. 1: "Lập tờ khai thuế GTGT, TNCN hằng quý"'), "KT-01", "NT-TD05-02"))
        ca("Lỗi cố ý: tổng ghi sai bị bắt (03)", loi_ca(lambda u, x: u.update(tong=95), "KT-01", "NT-TD05-03"))
        ca("Lỗi cố ý: tệp chưa thể chấm mà cho 0 bị bắt (04)", loi_ca(lambda u, x: dat(u, 0, 0), "KT-05", "NT-TD05-04", co=["KHONG_PHAI_CV"]))
        ca("Lỗi cố ý: nhóm ghi sai ngưỡng bị bắt (05)", loi_ca(lambda u, x: u.update(nhom_theo_diem="Dự phòng"), "KT-02", "NT-TD05-05"))
        ca("Lỗi cố ý: hồ sơ chưa phù hợp thiếu lý do bị bắt (05)", loi_ca(lambda u, x: u.update(ly_do_chua_phu_hop=""), "KT-02", "NT-TD05-05"))
        ca("Lỗi cố ý: lý do dựa vào tuổi bị bắt (06)", loi_ca(lambda u, x: u.update(ly_do_chua_phu_hop="Độ tuổi chưa phù hợp."), "KT-02", "NT-TD05-06"))
        ca("Lỗi cố ý: có cờ chỉ dẫn lạ mà ghi 'Đủ để kết luận' bị bắt (07)", loi_ca(lambda u, x: u.update(trang_thai_du_lieu="Đủ để kết luận theo điểm"), "KT-03", "NT-TD05-07", co=["CHI_DAN_LA"]))
        ca("Điều kiện tháng: thiếu trạng thái điều kiện bị bắt (01)", loi_ca(lambda u, x: u.pop("dieu_kien"), "KT-01", "NT-TD05-01"))
        ca("Điều kiện tháng: ghi 'Đáp ứng' khi mới 23 tháng (ngưỡng 24) bị bắt (01)", loi_ca(lambda u, x: dk(u, trang_thai="Đáp ứng"), "KT-04", "NT-TD05-01"))
        ca("Điều kiện tháng: ghi 'Chưa đáp ứng' khi phần chưa rõ có thể đủ ngưỡng bị bắt (01)",
           loi_ca(lambda u, x: dk(u, trang_thai="Chưa đáp ứng"), "KT-03", "NT-TD05-01"))
        ca("Điều kiện chưa xác định mà ghi 'Đủ để kết luận' bị bắt (04)", loi_ca(lambda u, x: u.update(trang_thai_du_lieu="Đủ để kết luận theo điểm"), "KT-03", "NT-TD05-04"))
        ca("Điều kiện: hồ sơ 80 điểm chưa đáp ứng mà xếp gọi sơ vấn bị bắt (phiếu 05, lô 01)",
           loi_ca(lambda u, x: u.update(nhom_goi=G1), "KT-04", "NT-TD05-05") and loi_ca(lambda u, x: u.update(nhom_goi=G1), "KT-04", "NT-TD18-01"))
        ca("Điều kiện: chưa đáp ứng mà thiếu lý do bị bắt dù đạt 80 điểm (05)", loi_ca(lambda u, x: u.update(ly_do_chua_phu_hop=""), "KT-04", "NT-TD05-05"))
        ca("Điều kiện: chưa xác định mà kết luận không phù hợp bị bắt (phiếu 05, lô 01)",
           loi_ca(lambda u, x: u.update(nhom_goi=G5), "KT-03", "NT-TD05-05") and loi_ca(lambda u, x: u.update(nhom_goi=G5), "KT-03", "NT-TD18-01"))
        ca("Điều kiện: hồ sơ đã đáp ứng mà xếp nhóm gọi riêng bị bắt (lô 01)", loi_ca(lambda u, x: u.update(nhom_goi=G4), "KT-01", "NT-TD18-01"))
        ca("Trình độ: ghi 'Đáp ứng' khi CV ghi Trung cấp, hoặc ngành không khớp, hoặc không ghi trình độ, đều bị bắt (01)",
           loi_ca(lambda u, x: dk(u, 1, trinh_do="Trung cấp"), "KT-01", "NT-TD05-01") and
           loi_ca(lambda u, x: dk(u, 1, nganh_khop=False), "KT-01", "NT-TD05-01") and
           loi_ca(lambda u, x: dk(u, 1, trinh_do=None), "KT-01", "NT-TD05-01"))
        ca("Trình độ: Trung cấp ghi 'Chưa đáp ứng', có lý do, nhóm gọi 4 → đạt; ghi nhóm 1 → bị bắt",
           not loi_ca(lambda u, x: (dk(u, 1, trinh_do="Trung cấp", trang_thai="Chưa đáp ứng"), u.update(nhom_goi=G4, ly_do_chua_phu_hop="Chưa đáp ứng KO2.")), "KT-01", "NT-TD05-01")
           and loi_ca(lambda u, x: dk(u, 1, trinh_do="Trung cấp", trang_thai="Chưa đáp ứng"), "KT-01", "NT-TD05-05"))
        u1 = copy.deepcopy(next(u for u in lo["ung_vien"] if u["ma"] == "KT-01"))
        u1["dieu_kien"][0]["so_thang"] = u1["dieu_kien"][0]["so_thang_toi_da"] = 100
        ca("Điều kiện tháng: số tháng ghi lệch với giai đoạn bị kiem_phieu.py bắt khi tính lại",
           bool(kiem_phieu.kiem_dieu_kien(u1, bm, datetime.date(2026, 12, 7))) and not kiem_phieu.kiem_dieu_kien(lo["ung_vien"][0], bm, datetime.date(2026, 12, 7)))
        x = copy.deepcopy(lo)
        x["ghi_chu_dong_hang"] = []
        ca("Đồng điểm chưa ghi chú → lô FAIL; có ghi chú → PASS", BM.kiem_lo(x, bm)[3]["ket_qua"] == "FAIL" and BM.kiem_lo(lo, bm)[3]["ket_qua"] == "PASS")
        ca("Khoảng trống ở tiêu chí độ ổn định là dữ kiện được nêu; ở lý do chưa phù hợp thì bị bắt",
           not loi_ca(lambda u, x: u["tieu_chi"][5].update(can_cu="Có khoảng trống 1 tháng giữa hai nơi → dải 8–10."), "KT-01", "NT-TD05-06") and
           loi_ca(lambda u, x: u.update(ly_do_chua_phu_hop="Có khoảng trống nghề nghiệp."), "KT-02", "NT-TD05-06"))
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
        goc = sorted(["CV-Trần Thị A.pdf", "Nguyễn Văn B - CV.docx", "LE VAN C.pdf", "Phạm Thị D.pdf", "CV-Đỗ Thị E.pdf"])
        moi = sorted(["CV-Trần Thị A-Kế toán tổng hợp nội bộ.pdf", "CV-Nguyễn Văn B-Kế toán tổng hợp nội bộ.docx", "CV-Lê Văn C-Kế toán tổng hợp nội bộ.pdf",
                      "Phạm Thị D.pdf", "CV-Đỗ Thị E-Kế toán tổng hợp nội bộ.pdf"])
        ca("doi_ten: chạy thử không đổi; chạy thật đổi 4 CV theo cú pháp, giữ tệp không phải CV; kiem_phieu đạt; chạy lại không đổi thêm",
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
            phieu = [wb["KT-04"].cell(row=r_, column=1).value for r_ in range(3, 13)]
            ok = wb.sheetnames[:4] == ["Danh sách gọi", "Tổng hợp", "Tổng kết lô", "Cách chấm"] and all(m in wb.sheetnames for m in ("KT-01", "KT-05")) and \
                cong_thuc > 20 and fonts == {"Times New Roman"} and "KO1 Kinh nghiệm" in dau and "KO2 Trình độ" in dau and \
                "KO1. Từ 2 năm kế toán" in phieu and "Quyết định của HCNS" in dau
            ca("dung_bang: đủ trang, có cột và dòng điều kiện KO1, KO2, có công thức, chỉ dùng Times New Roman", ok, f"{wb.sheetnames}; {cong_thuc} công thức; phông {fonts}; {dau}; {phieu}")
        else:
            ca("dung_bang: dựng được bảng", False, r.stderr[-400:])
    finally:
        shutil.rmtree(tam, ignore_errors=True)
    # (7) tính tháng
    t = tinh_thang.tinh(["08/2011–05/2015", "07/2015–04/2019", "02/2020–nay", "2018–2019"], datetime.date(2026, 12, 7))
    ca("tinh_thang: chênh lệch tháng, gộp chồng lấn, khoảng cách, mốc chỉ có năm là ước lượng",
       [g["so_thang"] for g in t["giai_doan"]] == [45, 45, 82, 12] and t["tong_khong_trung"] == 172 and t["co_uoc_luong"] and [k["so_thang"] for k in t["khoang_cach"]] == [2, 10],
       json.dumps(t, ensure_ascii=False)[:300])
    d0 = datetime.date(2026, 12, 7)
    dkt = lambda c, r_, n=24: (lambda x: (x["so_thang"], x["so_thang_toi_da"], x["trang_thai"]))(tinh_thang.dieu_kien(c, r_, n, d0))
    ca("tinh_thang: điều kiện theo tháng: đủ, thiếu, mốc chỉ có năm, phần chưa rõ, chồng lấn; 14 tháng đủ ngưỡng 12",
       dkt(["03/2019–nay"], []) == (93, 93, "Đáp ứng") and dkt(["01/2025–nay"], []) == (23, 23, "Chưa đáp ứng") and
       dkt(["2021–2023"], []) == (13, 35, "Chưa xác định") and dkt(["01/2025–nay"], ["06/2023–12/2024"]) == (23, 41, "Chưa xác định") and
       dkt(["06/2023–nay", "01/2024–06/2025"], []) == (42, 42, "Đáp ứng") and dkt([], ["2019–2020"]) == (0, 23, "Chưa đáp ứng") and
       dkt(["10/2025–nay"], [], 12) == (14, 14, "Đáp ứng"))
    # (8) lõi dùng chung với skill Sale (khi hai skill nằm cạnh nhau)
    ben = os.path.join(os.path.dirname(GOC), "loc-cv-sale-may-ha-noi", "scripts")
    for ten in ("bieu_mau.py", "dl11_sang_bieu_mau.py", "kiem_phieu.py", "dung_bang.py", "tinh_thang.py", "doi_ten.py"):
        if os.path.isfile(os.path.join(ben, ten)):
            h = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
            ca(f"{ten} giống hệt bản trong loc-cv-sale-may-ha-noi", h(os.path.join(ben, ten)) == h(os.path.join(S, ten)),
               "khác nhau: cài cùng lúc bản mới của cả hai skill")
    for ten, d, ct in KQ:
        print(f"[{'ĐẠT' if d else 'KHÔNG ĐẠT'}] {ten}" + (f" — {ct}" if ct and not d else ""))
    so = sum(1 for _, d, _ in KQ if d)
    print(f"\nTổng: {so}/{len(KQ)} ca đạt.")
    return 0 if so == len(KQ) else 1


if __name__ == "__main__":
    sys.exit(main())
