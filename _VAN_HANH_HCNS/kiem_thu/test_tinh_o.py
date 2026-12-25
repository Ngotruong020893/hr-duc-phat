"""Ô công thức chưa có kết quả: máy tính, ghi, đọc lại. Ca thật: bảng lương nháp 06A ngày 25/12/2026, đối soát đọc thực lĩnh bằng 0."""
import openpyxl
import pytest

import hcns
import soan_soat as ss
import tinh_o
from nen import LoiHCNS


def _wb(p, o: dict, **trang):
    wb = openpyxl.Workbook()
    for ten, ds in {"A": o, **trang}.items():
        s = wb.active if ten == "A" else wb.create_sheet(ten)
        s.title = ten
        for k, v in ds.items():
            s[k] = v
    wb.save(p)
    return p


@pytest.mark.parametrize("ct,kq", [
    ("ROUND(B1*C1/$D$1,0)", 7200000), ("SUM(B1:D1)-B1", 50), ("SUMIF(A1:A3,\"<>CHƯA CHỐT\",B1:B3)", 7800010), ("IF(B1>5,\"có\",\"không\")", "có"), ("IF(D1=0,1/0,2)", 2), ("IFERROR(1/0,7)", 7),
    ("MAX(Khac!A1,3)*10%", 0.5), ("-2^2", 4), ("(1+2)*3-4/2", 7), ("ROUND(2.5,0)+ROUND(-2.5,0)", 0), ("ROUND(1.005*100,0)", 101), ("IF(OR(E9=\"\",B1=\"\"),\"\",1)", ""), ("AND(1=1,2>1)", True), ("COUNTIF(B1:B3,\">10\")", 2),
    ("INT(-1.5)", -2), ("\"Tổng \"&B2", "Tổng 10"), ("F1+1", 27)])
def test_tinh_dung_nhu_excel(tmp_path, ct, kq):
    p = _wb(tmp_path / "a.xlsx", {"A1": "x", "A2": "y", "A3": "CHƯA CHỐT", "B1": 7800000, "B2": 10, "B3": 30, "C1": 24, "D1": 26, "F1": "=C1+2", "H1": "=" + ct}, Khac={"A1": 5})
    n, hong = tinh_o.dien(p)
    assert (n, hong) == (2, [])
    v, c = openpyxl.load_workbook(p, data_only=True)["A"]["H1"].value, openpyxl.load_workbook(p)["A"]["H1"].value
    assert (v if v is not None else "") == kq and c == "=" + ct


@pytest.mark.parametrize("ct,chu", [("VLOOKUP(1,A1:B2,2)", "VLOOKUP"), ("H1+1", "vòng"), ("A1+1", "chữ"), ("1/0", "chia cho 0"), ("Xa!A1", "không có trang"), ("B1:B2*2", "vùng ô")])
def test_khong_biet_thi_noi_ro_khong_doan(tmp_path, ct, chu):
    p = _wb(tmp_path / "a.xlsx", {"A1": "x", "B1": 1, "B2": 2, "H1": "=" + ct})
    truoc = p.read_bytes()
    n, hong = tinh_o.dien(p)
    assert n == 0 and chu in hong[0] and "H1" in hong[0] and p.read_bytes() == truoc and tinh_o.chua_tinh(p) == ["A!H1"]


def test_dien_lan_hai_khong_doi_gi(tmp_path):
    p = _wb(tmp_path / "a.xlsx", {"B1": 1, "H1": "=B1+1"})
    tinh_o.dien(p)
    truoc = p.read_bytes()
    assert tinh_o.dien(p) == (0, []) and p.read_bytes() == truoc


def test_bien_tap_dien_san_va_cong_soat_chan_o_trong(ban, capsys):
    p = _wb(ban.v.goc / "bang.xlsx", {"A1": "Mã", "B1": "Thực nhận", "A2": "TEST01", "B2": "=9000000+500000"})
    with pytest.raises(LoiHCNS) as e:
        ss._chan_o_chua_tinh([p])
    assert e.value.ma == "FORMULA_NOT_CALCULATED" and "A!B2" in str(e.value)
    assert hcns.main(["bien-tap", str(p), "--loai-tai-lieu", "Bảng lương nháp", "--da-ra", "Rà tên cột, số tiền", "--vung", str(ban.v.goc), "--phien", "P1"]) == 0
    assert "điền kết quả cho 1 ô" in capsys.readouterr().out
    ss._chan_o_chua_tinh([p])
    assert ss.doc_bang(p)[0][1][1] == ["TEST01", "9500000"]
