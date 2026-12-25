"""Giữ phần F07 còn lại (HCNS duyệt 23/12/2026): bảy Skill nhắc đủ hai bước soát, kiểm pháp lý trước khi ký."""
import re
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[2]
can_kien_truc = pytest.mark.skipif(not (GOC / "SKILL-REGISTRY.md").exists(), reason="Tài liệu kiến trúc giữ riêng, không có trong bản công khai")
SRC = GOC / "_SKILL_SRC"
BAY = {12: "hr-xay-jd", 19: "hr-theo-doi-thu-viec", 22: "hr-xu-ly-nghi-viec", 36: "hr-cai-thien-hieu-suat",
       38: "hr-ban-hanh-quy-che", 39: "hr-doi-thoai-lao-dong", 40: "hr-giai-quyet-khieu-nai"}
SOAT, PHAP_LY = "`hr-soat-truoc-ky`", "`hr-kiem-phap-ly`"


def doc(p):
    return (GOC / p).read_text(encoding="utf-8")


def muc(t, so):
    return re.split(r"^## ", t, flags=re.M)[so]


@pytest.mark.parametrize("skill", BAY.values())
def test_quy_tac_chan_va_ban_giao_du_hai_buoc(skill):
    t = doc(f"_SKILL_SRC/{skill}/SKILL.md")
    chan = [d for d in muc(t, 4).splitlines() if "chỉ ký, gửi khi đã qua đủ hai bước" in d]
    assert len(chan) == 1 and chan[0].index(SOAT) < chan[0].index(PHAP_LY)
    assert "“Chưa ký, chưa gửi được”" in chan[0] and "không đề nghị bỏ bước" in chan[0]
    giao = [d for d in muc(t, 6).splitlines() if SOAT in d]
    assert len(giao) == 1
    vi_tri = [giao[0].index(x) for x in (SOAT, PHAP_LY, " ký", "`hr-quan-ly-van-thu`") if x != " ký" or x in giao[0]]
    assert vi_tri[0] < vi_tri[1] < vi_tri[-1]
    van_hanh = doc(f"_SKILL_SRC/{skill}/references/van-hanh.md")
    assert "| Dừng khi chưa qua đủ hai bước |" in van_hanh


@can_kien_truc
@pytest.mark.parametrize("so", BAY)
def test_the_skill_ghi_05_roi_04(so):
    the = re.search(rf"^#### {so} · .*?(?=^#### |\Z)", doc("SKILL-REGISTRY.md"), re.M | re.S)[0]
    assert re.search(r"Giao cho:\*\*.*→ 05 → 04.*→ người ký → 47", the)


def test_quy_che_kiem_lai_ban_cuoi_sau_doi_thoai():
    t = doc("_SKILL_SRC/hr-ban-hanh-quy-che/references/quy-tac-va-mau.md")
    dong = next(d for d in t.splitlines() if d.startswith("| R38-01 |"))
    assert dong.index("đối thoại") < dong.index("soát trước ký, rồi kiểm pháp lý bản cuối") < dong.index("→ ký →")


@can_kien_truc
def test_kien_truc_co_skill_38_va_bien_ban_ky_tai_cho():
    t = doc("SKILL-ARCHITECTURE.md")
    ds = re.search(r"\| Skill soạn văn bản \(([\d, ]+)\)", t)[1].split(", ")
    assert {str(s) for s in BAY} <= set(ds)
    assert "Biên bản ký ngay tại cuộc họp: đưa mẫu trống qua 05, 04 trước ngày họp" in t


def test_co_ca_thu_muon_ky_ngay():
    for skill in BAY.values():
        assert (SRC / skill / "evals/muon-ky-ngay/prompt.md").exists(), skill
