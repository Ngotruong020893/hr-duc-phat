"""Bộ thử cong, kpi, bhxh, thue_tncn, luong, tro_cap, thang_luong, quy_luong (số liệu giả, đáp án tính tay trước). Chạy: uv run pytest -q"""
import csv
import json
import subprocess
import sys
from datetime import date
from decimal import Decimal as D
from pathlib import Path

import pytest

M = Path(__file__).resolve().parents[1] / "modules"
sys.path.insert(0, str(M))

import bhxh  # noqa: E402
import cong  # noqa: E402
import kpi  # noqa: E402
import luong  # noqa: E402
import quy_luong  # noqa: E402
import thang_luong as tl  # noqa: E402
import thue_tncn as tt  # noqa: E402
import tro_cap as tc  # noqa: E402
from so_tien import ThieuDuLieu, so_vn, tron  # noqa: E402

COT = ["MA_TS", "TEN", "GIA_TRI", "DON_VI", "PHAM_VI", "HIEU_LUC_TU", "HIEU_LUC_DEN", "VAN_BAN", "NGAY_TRA", "TRANG_THAI"]
# Số liệu giả, chỉ giống cấu trúc DL05
GIA = [("TS-BHXH-TRAN", "50.000.000", "đồng/tháng", ""), ("TS-BHXH-TRAN-BHTN", "100.000.000", "đồng/tháng", ""), ("TS-BHXH-TYLE-HUUTRI-CTY", "14", "%", ""),
       ("TS-BHXH-TYLE-HUUTRI-NLD", "8", "%", ""), ("TS-BHXH-TYLE-OMDAU-CTY", "3", "%", ""), ("TS-BHXH-TYLE-TNLD-CTY", "0,5", "%", ""),
       ("TS-BHXH-TYLE-BHYT-CTY", "3", "%", ""), ("TS-BHXH-TYLE-BHYT-NLD", "1,5", "%", ""), ("TS-BHXH-TYLE-BHTN-CTY", "1", "%", ""),
       ("TS-BHXH-TYLE-BHTN-NLD", "1", "%", ""), ("TS-KPCĐ", "2", "%", ""), ("TS-BHXH-KHONGLUONG", "14", "ngày làm việc", ""), ("TS-LTT", "5.000.000", "đồng/tháng", "Vùng I"),
       ("TS-GTGC", "15.500.000", "đồng/tháng", "Bản thân"), ("TS-GTGC", "6.200.000", "đồng/tháng", "Người phụ thuộc"),
       ("TS-BIEUTHUE-BAC1", "5", "%", "Đến 10 triệu đồng/tháng"), ("TS-BIEUTHUE-BAC2", "10", "%", "Trên 10 đến 30 triệu đồng/tháng"),
       ("TS-BIEUTHUE-BAC3", "20", "%", "Trên 30 đến 60 triệu đồng/tháng"), ("TS-BIEUTHUE-BAC4", "30", "%", "Trên 60 đến 100 triệu đồng/tháng"),
       ("TS-BIEUTHUE-BAC5", "35", "%", "Trên 100 triệu đồng/tháng"), ("TS-THUE-KHAUTRU-VANGLAI", "10", "%", ""), ("TS-THUE-VANGLAI-NGUONG", "5.000.000", "đồng/lần", ""),
       ("TS-LAMTHEM-THANG", "40", "giờ/tháng", ""), ("TS-LAMTHEM-NAM", "200", "giờ/năm", ""), ("TS-LAMTHEM-NAM-DACBIET", "300", "giờ/năm", ""),
       ("TS-LAMTHEM-HESO-NGAYTHUONG", "150", "%", ""), ("TS-LAMTHEM-HESO-NGHITUAN", "200", "%", ""), ("TS-LAMTHEM-HESO-LE", "300", "%", ""),
       ("TS-LAMTHEM-DEM", "30", "%", ""), ("TS-LAMTHEM-DEM-THEM", "20", "%", ""), ("TS-LUONG-KHAUTRU", "30", "%", ""), ("TS-PHEP-THUONG", "12", "ngày", ""),
       ("TS-PHEP-THAMNIEN", "5", "năm", ""), ("TS-PHEP-NUATHANG", "50", "%", ""), ("TS-TROCAP-DIEUKIEN", "12", "tháng", ""), ("TS-TROCAP-LE", "6", "tháng", ""),
       ("TS-TROCAP-THOIVIEC", "0,5", "tháng lương/năm", ""), ("TS-TROCAP-MATVIEC", "1", "tháng lương/năm", ""), ("TS-TROCAP-MATVIEC-MIN", "2", "tháng lương", ""),
       ("TS-THANHTOAN-NGHI", "14", "ngày làm việc", ""), ("TS-THANHTOAN-NGHI-KEODAI", "30", "ngày", ""), ("TS-BAOTRUOC-NLD-KXD", "45", "ngày", ""),
       ("TS-BAOTRUOC-NLD-XD-DUOI12", "3", "ngày làm việc", "")]
DL05 = [dict(zip(COT, (m, m, g, d, p, "01/01/2026", "", "Văn bản giả", "01/12/2026", "ĐÃ TRA"))) for m, g, d, p in GIA]
T12 = date(2026, 12, 31)


@pytest.mark.parametrize("x,kq", [("5.310.000 đồng", 5310000), ("0,5", D("0.5")), ("21.5", D("21.5")), ("1.234.567,8", D("1234567.8")), ("10,000,000", 10000000),
                                  ("", None), (None, None), (5310000.0, 5310000), ("150 %", 150)])
def test_so_vn(x, kq):
    assert so_vn(x) == kq


def test_so_vn_sai_va_tron():
    with pytest.raises(ThieuDuLieu):
        so_vn("mười triệu")
    assert (tron(D("0.5")), tron(D("1.5")), tron(D("2.4999"))) == (1, 2, 2)


# ---------- bảo hiểm ----------
def test_bhxh_nguoi_thuong_va_vuot_tran():
    ts = bhxh.lay_tham_so(DL05, T12)
    k = bhxh.tinh_nguoi(10_000_000, bhxh.doc_quy("TATCA"), ts)
    assert (k["tong_cty"], k["tong_nld"], k["kpcd"]) == (2_150_000, 1_050_000, 200_000)
    k = bhxh.tinh_nguoi(60_000_000, bhxh.doc_quy("TATCA"), ts)
    assert (k["muc_dong"], k["tong_nld"]) == (50_000_000, 4_000_000 + 750_000 + 600_000)


def test_bhxh_nghi_khong_luong_dung_nguong():
    ts = bhxh.lay_tham_so(DL05, T12)
    assert bhxh.tinh_nguoi(10_000_000, set(bhxh.QUY), ts, 13)["tong_nld"] == 1_050_000
    k = bhxh.tinh_nguoi(10_000_000, set(bhxh.QUY), ts, 14)
    assert k["tong_nld"] == k["tong_cty"] == k["kpcd"] == 0 and "báo giảm" in k["ghi_chu"]


def test_bhxh_thieu_khong_coi_la_0_va_tach_phap_nhan():
    ds = [{"MA_NS": "T01", "PHAP_NHAN": "MAY", "LUONG_DONG": "10.000.000", "QUY": "TATCA"}, {"MA_NS": "T02", "PHAP_NHAN": "MAY", "LUONG_DONG": "", "QUY": "TATCA"},
          {"MA_NS": "T03", "PHAP_NHAN": "BAOBI", "LUONG_DONG": "8.000.000", "QUY": "HUUTRI,OMDAU,TNLD,BHYT"}]
    kq = bhxh.tinh(ds, DL05, T12)
    assert [t["ma"] for t in kq["thieu"]] == ["T02"] and set(kq["tong"]) == {"MAY", "BAOBI"}
    assert kq["tong"]["BAOBI"]["nld"] == 640_000 + 120_000


def test_bhxh_thieu_tham_so_thi_dung():
    with pytest.raises(ThieuDuLieu, match="hr-kiem-phap-ly"):
        bhxh.lay_tham_so([r for r in DL05 if r["MA_TS"] != "TS-BHXH-TYLE-BHYT-NLD"], T12)
    with pytest.raises(ThieuDuLieu):
        bhxh.lay_tham_so(DL05, date(2025, 12, 31))


def test_bhxh_doi_chieu():
    kq = bhxh.tinh([{"MA_NS": "T01", "PHAP_NHAN": "MAY", "LUONG_DONG": "10.000.000", "QUY": "TATCA"}], DL05, T12)
    assert bhxh.doi_chieu(kq, [{"MA_NS": "T01", "BHXH_NLD": "1.050.001"}]) == []
    lech = bhxh.doi_chieu(kq, [{"MA_NS": "T01", "BHXH_NLD": "1.000.000"}, {"MA_NS": "T09", "BHXH_NLD": "5"}])
    assert [x["ma"] for x in lech] == ["T01", "T09"]


# ---------- thuế ----------
@pytest.mark.parametrize("tntt,thue", [(0, 0), (10_000_000, 500_000), (16_200_000, 1_120_000), (30_000_000, 2_500_000), (60_000_000, 8_500_000), (120_000_000, 27_500_000)])
def test_luy_tien(tntt, thue):
    assert tron(tt.luy_tien(D(tntt), tt.doc_bieu(DL05, T12))) == thue


def test_thue_nguoi_va_vang_lai():
    ts = tt.lay_tham_so(DL05, T12)
    k = tt.tinh_nguoi(41_500_000, 1_500_000, 2_100_000, 1, ts)
    assert (k["chiu_thue"], k["giam_tru"], k["tinh_thue"], k["thue"]) == (40_000_000, 21_700_000, 16_200_000, 1_120_000)
    ds = [dict(MA_NS=m, PHAP_NHAN="MAY", LOAI=l, THU_NHAP=t, MIEN_THUE="0", BAO_HIEM="0", SO_NPT=n) for m, l, t, n in
          (("T01", "VANGLAI", "4.999.999", ""), ("T02", "VANGLAI", "5.000.000", ""), ("T03", "HOPDONG", "20.000.000", ""), ("T04", "KHONGCUTRU", "20.000.000", "0"))]
    kq = tt.thang(ds, DL05, T12)
    assert [d["thue"] for d in kq["dong"]] == [0, 500_000] and [t["ma"] for t in kq["thieu"]] == ["T03", "T04"]


def test_bieu_khong_lien_bac():
    hong = [dict(r, PHAM_VI="Trên 12 đến 30 triệu") if r["MA_TS"] == "TS-BIEUTHUE-BAC2" else r for r in DL05]
    with pytest.raises(ThieuDuLieu, match="không liền bậc"):
        tt.doc_bieu(hong, T12)


# ---------- công ----------
def bang_cong(**doi):
    r = {"MA_NS": "T01"}
    for i in range(1, 32):
        r[str(i)] = "" if date(2026, 12, i).weekday() == 6 else "X"
    r.update({k.lstrip("n"): v for k, v in doi.items()})
    return r


def test_cong_tong_hop():
    kq = cong.tong_hop([bang_cong(n1="P", n2="1/2P", n3="CT", n4="KL")], "2026-12", set(range(6)), D(1), D(27), set())
    d = kq["dong"][0]
    assert (kq["cong_theo_lich"], d["P"], d["CT"], d["KL"], d["cong_huong_luong"], d["cong_thuc_te"]) == (27, 1.5, 1, 1, 26, 24.5)
    assert kq["ket_luan"].startswith("ĐỦ") and not kq["canh_bao"]


def test_cong_o_trong_ky_hieu_la_khong_tu_dien():
    kq = cong.tong_hop([bang_cong(n1="", n2="1/2", n3="ZZ", n6="X")], "2026-12", set(range(6)), D("0.5"), D(26), set())
    assert len(kq["phai_hoi"]) == 4 and kq["dong"][0]["chua_ro"] == 2.5
    assert kq["cong_theo_lich"] == 25 and kq["canh_bao"]


def test_cong_ngay_le_va_trung_ma():
    le = {date(2026, 12, 24)}
    assert "ngày lễ" in cong.tong_hop([bang_cong()], "2026-12", set(range(6)), D(1), D(27), le)["phai_hoi"][0]["van_de"].lower()
    assert not cong.tong_hop([bang_cong(n24="L")], "2026-12", set(range(6)), D(1), D(27), le)["phai_hoi"]
    with pytest.raises(ThieuDuLieu, match="hai dòng"):
        cong.tong_hop([bang_cong(), bang_cong()], "2026-12", set(range(6)), D(1), D(27), le)


def phieu(**d):
    return {"MA_NS": "T01", "NGAY": "02/12/2026", "GIO": "3", "LOAI": "NGAYTHUONG", "GIO_DEM": "", "NGAY_LAP": "01/12/2026", "NLD_DONG_Y": "CÓ", "NGUOI_DUYET": "GĐ", **d}


def test_lam_them_hop_le_va_khong():
    ds = [phieu(), phieu(NGAY="06/12/2026", LOAI="NGHITUAN"), phieu(NGAY_LAP="05/12/2026"), phieu(NLD_DONG_Y=""), phieu(NGUOI_DUYET=""), phieu(NGAY="06/12/2026")]
    kq = cong.lam_them(ds, DL05, "2026-12", set(range(6)), set(), {})
    assert kq["hop_le"][0]["tong_thang"] == 6 and len(kq["chua_hop_le"]) == 4
    assert kq["hop_le"][0]["luy_ke_nam"].startswith("CHƯA CÓ")


@pytest.mark.parametrize("gio,vuot", [("40", 0), ("40,5", 1)])
def test_lam_them_tran_thang(gio, vuot):
    assert len(cong.lam_them([phieu(GIO=gio)], DL05, "2026-12", set(range(6)), set(), {"T01": D(0)})["vuot_tran"]) == vuot


def test_lam_them_tran_nam():
    kq = cong.lam_them([phieu(GIO="10")], DL05, "2026-12", set(range(6)), set(), {"T01": D(195)})
    assert kq["hop_le"][0]["con_duoc_trong_nam"] == -5 and "một năm" in kq["vuot_tran"][0]["van_de"]


@pytest.mark.parametrize("vao,den,duoc", [(date(2018, 3, 1), T12, 13), (date(2024, 1, 1), T12, 12), (date(2026, 6, 15), T12, 7), (date(2026, 6, 20), T12, 6),
                                          (date(2022, 1, 1), T12, 13), (date(2022, 1, 2), T12, 12), (date(2020, 1, 1), date(2026, 10, 31), D("10.83"))])
def test_phep(vao, den, duoc):
    assert D(str(cong.phep(DL05, vao, den, D(0))["duoc_huong"])) == duoc


# ---------- KPI ----------
def dong_kpi(ma, ts, diem, mc="có", kps="", duyet="", ns="T01"):
    return {"MA_NS": ns, "MA_KPI": ma, "TRONG_SO": ts, "DIEM": diem, "MINH_CHUNG": mc, "KHONG_PHAT_SINH": kps, "NGUOI_DUYET_KPS": duyet}


def tinh_kpi(ds, **k):
    return kpi.tinh(ds, D(60), D(100), k.get("tv"), k.get("mv", set()), k.get("ns"), k.get("quy", {}))


def test_kpi_diem_san_tran():
    ds = [dong_kpi("K1", "0,5", "80"), dong_kpi("K2", "0,3", "100"), dong_kpi("K3", "0,2", "50"), dong_kpi("KL01", "Ngoài thang", "100")]
    d = tinh_kpi(ds, quy={"T01": D(4_000_000)})["dong"][0]
    assert (d["diem_tam"], d["tien_tam"], d["trang_thai"]) == (80.0, 3_200_000, "ĐỦ CĂN CỨ, CHỜ KÝ")


@pytest.mark.parametrize("diem,chi", [("59,99", 0), ("60", 60.0), ("60,01", 60.01)])
def test_kpi_nguong(diem, chi):
    assert tinh_kpi([dong_kpi("K1", "100", diem)])["dong"][0]["ty_le_chi"] == chi


def test_kpi_vuot_tran_va_khong_phat_sinh():
    ds = [dong_kpi("K1", "50", "150"), dong_kpi("K2", "50", "150")]
    kq = tinh_kpi(ds, tv=D(200), mv={"K1"})
    assert kq["dong"][0]["diem_tam"] == 125.0 and len(kq["dong_can_sua"]) == 1
    ds = [dong_kpi("K1", "50", "80"), dong_kpi("K2", "50", "", kps="CÓ", duyet="GĐ")]
    assert tinh_kpi(ds)["dong"][0]["diem_tam"] == 80.0
    ds[1]["NGUOI_DUYET_KPS"] = ""
    assert tinh_kpi(ds)["dong"][0]["trang_thai"] == "CHƯA CHỐT"


def test_kpi_thieu_minh_chung_thieu_phieu():
    kq = tinh_kpi([dong_kpi("K1", "100", "90", mc="")], ns=["T01", "T02"])
    assert kq["thieu_phieu"] == ["T02"] and kq["dong"][0]["trang_thai"] == "CHƯA CHỐT" and kq["ket_luan"] == "CHƯA CHỐT ĐƯỢC"


def test_kpi_kiem_bo():
    bo = [dict(KHOA="A", MA_KPI=f"K{i}", TIEU_CHI="Đơn đúng hạn", TRONG_SO="0,25", CHUAN_DAT="95%", NGUON_KIEM_CHUNG="Sổ") for i in range(4)]
    assert kpi.kiem_bo(bo, 3, 6)["so_bo_dat"] == 1
    bo[0].update(TRONG_SO="0,2", CHUAN_DAT="tốt", NGUON_KIEM_CHUNG="", TIEU_CHI="Đi muộn trừ tiền 50.000 đồng")
    assert len(kpi.kiem_bo(bo, 3, 6)["bo"][0]["loi"]) == 4


def test_kpi_canh_bao():
    ls = [{"KY": f"2026-{m:02d}", "MA_NS": "T01", "DIEM": "100", "DIEM_TU_CHAM": "100"} for m in range(7, 13)]
    ls += [{"KY": f"2026-{m:02d}", "MA_NS": "T02", "DIEM": "55", "DIEM_TU_CHAM": "55"} for m in (10, 11, 12)]
    c = kpi.canh_bao(ls, 6, 3, D(60), D(95), 3)["canh_bao"]
    assert {x["ai"] for x in c} == {"T01", "T02", "HCNS"}
    ls.pop()  # thiếu kỳ 12 của T02: 3 kỳ cuối chưa đủ
    assert "T02" not in {x["ai"] for x in kpi.canh_bao(ls, 6, 3, D(60), D(95), 3)["canh_bao"]}


# ---------- lương ----------
def nguoi(**d):
    return {"MA_NS": "T01", "PHAP_NHAN": "MAY", "LUONG_HD": "12.000.000", "CONG_HUONG_LUONG": "22", "GIO_NT": "10", "GIO_NN": "4", "GIO_LE": "0", "GIO_THEM_DEM_NT": "2",
            "PHU_CAP": "500.000", "HO_TRO_KHONG_THUE": "1.200.000", "TIEN_KPI": "3.000.000", "THUONG": "0", "LUONG_DONG": "12.000.000", "QUY": "TATCA",
            "NGHI_KHONG_LUONG": "0", "LOAI": "HOPDONG", "SO_NPT": "0", "KHAU_TRU": "1.000.000", "VAN_BAN_KHAU_TRU": "Đơn tạm ứng 01", **d}


def tinh_luong(*ds):
    return luong.tinh(list(ds), DL05, "2026-12", date(2027, 1, 8), D(24), D(192), "Vùng I")


def test_luong_tay():
    d = tinh_luong(nguoi())["dong"][0]
    assert (d["luong_cong"], d["lam_them"], d["bao_hiem"], d["tong_thu"], d["thue"], d["thuc_linh"]) == (11_000_000, 1_500_000, 1_260_000, 17_200_000, 0, 14_940_000)


def test_luong_gio_chuan_la_gio_ca_thang():
    with pytest.raises(ThieuDuLieu, match="CẢ THÁNG"):
        luong.tinh([nguoi()], DL05, "2026-12", date(2027, 1, 8), D(27), D(8), "Vùng I")


def test_kpi_danh_sach_ma(tmp_path):
    t = tmp_path / "ns.csv"
    t.write_text("MA_NS\nT01\nT02\n", encoding="utf-8")
    assert kpi.doc_nhan_su("T01, T02") == kpi.doc_nhan_su(str(t)) == ["T01", "T02"] and kpi.doc_nhan_su("") is None


def test_luong_kpi_chua_khoa():
    kq = tinh_luong(nguoi(TIEN_KPI=""), nguoi(MA_NS="T02"))
    assert kq["dong"][0]["thuc_linh"] == "CHƯA CHỐT" and kq["tong"]["MAY"]["chua_chot"] == 1 and kq["tong"]["MAY"]["thuc_linh"] == 14_940_000


def test_luong_tong_excel_khong_gom_nguoi_chua_chot(tmp_path):
    from openpyxl import load_workbook
    kq = tinh_luong(nguoi(TIEN_KPI=""), nguoi(MA_NS="T02"))
    t = kq["tong"]["MAY"]
    assert t["luong_cong"] == kq["dong"][1]["luong_cong"] and t["tong_thu"] - t["bao_hiem"] - t["thue"] - t["khau_tru"] == t["thuc_linh"]
    luong.ghi_excel(kq, str(tmp_path / "a.xlsx"))
    ws = load_workbook(tmp_path / "a.xlsx")["MAY"]
    assert ws.cell(ws.max_row, 4).value == '=SUMIF($N$3:$N$4,"<>CHƯA CHỐT",D3:D4)'


def test_luong_tien_phat_va_khau_tru():
    kq = tinh_luong(nguoi(KHAU_TRU="50.000", VAN_BAN_KHAU_TRU="Phạt đi muộn"))
    assert kq["dong"][0]["khau_tru"] == 0 and "không trừ" in kq["diem_can_duyet"][0]["van_de"]
    assert tinh_luong(nguoi(VAN_BAN_KHAU_TRU=""))["dong"][0]["khau_tru"] == 0
    k = tinh_luong(nguoi(KHAU_TRU="6.000.000"))
    assert k["dong"][0]["khau_tru"] == int((17_200_000 - 1_260_000) * 0.3)
    with pytest.raises(ThieuDuLieu, match="tiền phạt"):
        tinh_luong(nguoi(PHAT_DI_MUON="50000"))


def test_luong_duoi_toi_thieu_va_thieu():
    assert "tối thiểu" in tinh_luong(nguoi(LUONG_HD="4.999.999"))["diem_can_duyet"][0]["van_de"]
    kq = tinh_luong(nguoi(LUONG_DONG="", SO_NPT=""))
    assert kq["thieu"][0]["thieu"] == ["LUONG_DONG", "SO_NPT"] and not kq["dong"]


def test_luong_excel_cong_thuc(tmp_path):
    from openpyxl import load_workbook
    kq = tinh_luong(nguoi(), nguoi(MA_NS="T02", PHAP_NHAN="BAOBI"))
    luong.ghi_excel(kq, str(tmp_path / "a.xlsx"))
    wb = load_workbook(tmp_path / "a.xlsx")
    assert {"MAY", "BAOBI", "DIEM_CAN_DUYET", "NGUON_COT"} == set(wb.sheetnames) and str(wb["MAY"]["N3"].value).startswith("=")


# ---------- nghỉ việc ----------
@pytest.mark.parametrize("vao,nghi,bhtn,so", [(date(2007, 1, 1), T12, 216, 1.0), (date(2025, 6, 1), T12, 12, 0.5), (date(2025, 7, 1), T12, 12, 0.25), (date(2026, 1, 1), T12, 12, 0)])
def test_tro_cap_thoi_viec(vao, nghi, bhtn, so):
    assert tc.tro_cap(DL05, "THOIVIEC", vao, nghi, bhtn, 0, 0)["so_thang_luong"] == so


def test_tro_cap_dieu_kien_va_mat_viec():
    assert "chưa đủ" in tc.tro_cap(DL05, "THOIVIEC", date(2026, 1, 2), T12, 0, 0, 0)["ket_luan"]
    k = tc.tro_cap(DL05, "MATVIEC", date(2025, 7, 1), T12, 12, 0, 0, D(10_000_000))
    assert k["so_thang_luong"] == 2 and k["so_tien"] == "20.000.000 đồng"
    with pytest.raises(ThieuDuLieu):
        tc.tro_cap(DL05, "THOIVIEC", date(2025, 1, 1), T12, 30, 0, 0)


def test_bao_truoc_phep_han():
    t = set(range(6))
    assert tc.bao_truoc(DL05, "NLD", "KXD", date(2026, 12, 1), date(2027, 1, 15), t, set())["ket_luan"] == "ĐỦ"
    assert tc.bao_truoc(DL05, "NLD", "KXD", date(2026, 12, 1), date(2027, 1, 14), t, set())["ket_luan"] == "THIẾU 1 ngày"
    assert tc.bao_truoc(DL05, "NLD", "XD-DUOI12", date(2026, 12, 18), date(2026, 12, 22), t, set())["ket_luan"] == "ĐỦ"
    assert tc.phep(D("2.5"), D(12_000_000), D(24))["tron_dong"] == 1_250_000
    k = tc.han(DL05, T12, set(range(5)), {date(2027, 1, 1)})
    assert (k["thanh_toan"], k["keo_dai_toi_da"]) == ("21/01/2027", "30/01/2027")


# ---------- thang lương, quỹ lương ----------
def test_thang_luong():
    b = [dict(NHOM="C4", BAC=x, MUC=m, TY_LE_GHI=g) for x, m, g in (("I", "4.900.000", "—"), ("II", "5.300.000", "8,16"), ("III", "5.500.000", "0,09"), ("IV", "5.500.000", ""))]
    kq = tl.kiem(tl.doc_thang(b), D(5_000_000))
    assert len(kq["phai_sua"]) == 3 and "thiếu 100.000" in kq["phai_sua"][0] and "9.0%" in kq["phai_sua"][1]
    moi = tl.doc_thang([dict(NHOM="C4", BAC=1, MUC="5.100.000"), dict(NHOM="C4", BAC=2, MUC="5.200.000")])
    assert len(tl.so_sanh(tl.doc_thang(b), moi)["phai_xem"]) == 3
    ng = [dict(MA_NS="T01", NHOM="C4", BAC="II", LUONG_HIEN_TAI="5.300.000"), dict(MA_NS="T02", NHOM="C4", BAC="I", LUONG_HIEN_TAI="4.900.000"), dict(MA_NS="T03", NHOM="C9", BAC="I", LUONG_HIEN_TAI="1")]
    k = tl.xep_bac(ng, moi, D(5_000_000))
    assert [x["de_xuat"] for x in k["bang"]] == [5_300_000, 5_100_000] and k["tong_tang_thang"] == 200_000 and [v["ma"] for v in k["phai_xem"]] == ["T01", "T03"]


def test_quy_luong():
    ng = [dict(MA_NS="T01", PHAP_NHAN="MAY", LUONG_DONG="4.800.000", KHOAN_KHAC="0", QUY="TATCA", SO_THANG_LAM="12"),
          dict(MA_NS="T02", PHAP_NHAN="MAY", LUONG_DONG="10.000.000", KHOAN_KHAC="1.000.000", QUY="TATCA", SO_THANG_LAM="6")]
    pas = [dict(ten="Nâng sàn", kieu="SAN", gia_tri=5_000_000, ap_dung="TATCA"), dict(ten="Tăng 10%", kieu="PHAN_TRAM", gia_tri=10, ap_dung=["T02"]),
           dict(ten="Thưởng Tết", kieu="THUONG", gia_tri=1, ap_dung="TATCA")]
    kq = quy_luong.mo_phong(ng, pas, DL05, date(2027, 1, 1), "Vùng I", 12)
    a, b, c = kq["phuong_an"]
    assert a["tang_mot_thang"] == 200_000 + 43_000 + 4_000 and a["so_nguoi_anh_huong"] == 1 and not a["duoi_luong_toi_thieu"]
    assert b["tang_ca_ky"] == (1_000_000 + 215_000 + 20_000) * 12 and b["duoi_luong_toi_thieu"] == ["T01"]
    assert c["chi_mot_lan"] == 4_800_000 + 5_000_000 and c["tang_mot_thang"] == 0
    tn = next(x for x in DL05 if x["MA_TS"] == "TS-BHXH-TYLE-TNLD-CTY")
    doi = [x for x in DL05 if x is not tn] + [{**tn, "HIEU_LUC_DEN": "31/01/2027"}, {**tn, "GIA_TRI": "0,3", "HIEU_LUC_TU": "01/02/2027"}]
    d = quy_luong.mo_phong(ng, pas[1:2], doi, date(2027, 1, 1), "Vùng I", 12)
    assert [x["so_thang"] for x in d["doan_tham_so"]] == [1, 11]
    assert d["phuong_an"][0]["tang_ca_ky"] == b["tang_ca_ky"] - 11 * 2_000  # 0,2% của 1.000.000 đồng trong 11 tháng
    with pytest.raises(ThieuDuLieu):
        quy_luong.mo_phong(ng, [dict(ten="x", kieu="SAN", gia_tri=1, ap_dung=["T99"])], DL05, date(2027, 1, 1), "Vùng I", 12)


def test_dong_lenh_ma_thoat(tmp_path):
    dl = tmp_path / "dl05.csv"
    with open(dl, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(COT)
        w.writerows([[r[c] for c in COT] for r in DL05])
    ds = tmp_path / "ds.json"
    ds.write_text(json.dumps([list(nguoi()), list(nguoi().values())], ensure_ascii=False), encoding="utf-8")

    def chay(*a):
        r = subprocess.run([sys.executable, "-X", "utf8", str(M / a[0]), *map(str, a[1:])], capture_output=True, text=True, encoding="utf-8")
        assert "Traceback" not in r.stderr, r.stderr
        return r.returncode, json.loads(r.stdout)

    a = ("luong.py", "tinh", "--ds", ds, "--dl05", dl, "--ky", "2026-12", "--ngay-tra", "08/01/2027", "--cong-chuan", "24", "--gio-chuan", "192")
    assert chay(*a, "--ra", tmp_path / "l.xlsx")[0] == 0
    assert chay(*a[:-1], "0")[0] == 2
    assert chay("tro_cap.py", "han", "--dl05", dl, "--nghi", "31/12/2026", "--tuan-lam", "T2-T6")[0] == 1
    assert chay("cong.py", "phep", "--dl05", dl, "--vao-lam", "01/01/2024", "--den", "31/12/2026", "--da-nghi", "13")[1]["con_lai"] == -1
    assert chay("thue_tncn.py", "nguoi", "--dl05", dl, "--ngay", "31/12/2026", "--thu-nhap", "41.500.000", "--mien-thue", "1.500.000", "--bao-hiem", "2.100.000", "--npt", "1")[1]["thue"] == 1_120_000
