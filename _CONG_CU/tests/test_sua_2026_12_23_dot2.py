"""Giữ bốn điểm sửa F04, F07, F13, F14 (HCNS duyệt 23/12/2026) khỏi quay lại câu cũ."""
import re
from pathlib import Path

import pytest

GOC = Path(__file__).resolve().parents[2]
can_kien_truc = pytest.mark.skipif(not (GOC / "SKILL-REGISTRY.md").exists(), reason="Tài liệu kiến trúc giữ riêng, không có trong bản công khai")
SRC = GOC / "_SKILL_SRC"


def doc(p):
    return (GOC / p).read_text(encoding="utf-8")


def toan_bo(skill):
    d = SRC / skill
    return "\n".join(p.read_text(encoding="utf-8") for p in [d / "SKILL.md", *sorted((d / "references").glob("*.md"))])


def test_f04_giam_doc_bi_phan_anh_thi_tong_giam_doc_quyet():
    t = toan_bo("hr-giai-quyet-khieu-nai")
    assert "Giám đốc bị phản ánh thì Tổng Giám đốc quyết, không trình Giám đốc" in t
    assert re.search(r"\| R40-13 \|.*Tổng Giám đốc bị phản ánh: chưa chốt người quyết, dừng và hỏi", t)
    assert "Người bị phản ánh không kết luận, không ký" in t


@can_kien_truc
def test_f07_thu_moi_qua_du_hai_buoc_dung_thu_tu():
    t = doc("_SKILL_SRC/hr-moi-nhan-viec/SKILL.md")
    ban_giao = t.split("## 6. Bàn giao")[1].split("## 7.")[0]
    vi_tri = [ban_giao.index(x) for x in ("`hr-soat-truoc-ky`", "`hr-kiem-phap-ly`", "PN-KY-THUMOI", "`hr-quan-ly-van-thu`")]
    assert vi_tri == sorted(vi_tri)
    assert "16, 32 → 05 → 04 → người ký → 47 → 18, 19" in doc("SKILL-REGISTRY.md")


@can_kien_truc
def test_f13_skill_51_khong_bi_khoa():
    for tep in ("SKILL-ARCHITECTURE.md", "DATA-REGISTRY.md"):
        for dong in doc(tep).splitlines():
            if not dong.startswith("- Phiên bản") and not dong.startswith("- Trước đó"):
                assert "36, 41, 51" not in dong, (tep, dong[:120])
    t = toan_bo("hr-giai-dap-nhan-vien")
    assert "R51-09" in t and "Không trả lời theo dự thảo" in t


def test_f14_skill_16_tu_soan_cho_vi_tri_moi():
    t = doc("_SKILL_SRC/hr-to-chuc-phong-van/SKILL.md")
    assert "Vị trí chưa có phiếu năng lực → `hr-lap-tieu-chi-tuyen`" not in t
    assert "`references/vi-tri-moi.md`" in t and (SRC / "hr-to-chuc-phong-van/references/vi-tri-moi.md").exists()


def test_moi_skill_duoc_nhac_toi_deu_co_that():
    co = {p.name for p in SRC.iterdir() if p.is_dir()}
    for sk in ("hr-giai-quyet-khieu-nai", "hr-moi-nhan-viec", "hr-giai-dap-nhan-vien", "hr-to-chuc-phong-van"):
        nhac = set(re.findall(r"`(hr-[a-z-]+)`", toan_bo(sk)))
        assert nhac <= co, (sk, nhac - co)
