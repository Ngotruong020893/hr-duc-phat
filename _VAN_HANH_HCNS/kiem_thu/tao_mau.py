"""Dựng vùng mẫu có việc ở nhiều trạng thái, dữ liệu giả. Dùng: tao_mau.py <thư mục _VAN_HANH_HCNS> [tên vùng]. Vùng cũ cùng tên được dựng lại."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta
from pathlib import Path

GOC = Path(sys.argv[1]).resolve()
TEN = sys.argv[2] if len(sys.argv) > 2 else "mau"
sys.path[:0] = [str(GOC / "dong_co"), str(GOC / "kiem_thu")]
os.environ.pop("CLAUDE_CODE_SESSION_ID", None)
os.environ.pop("HCNS_THU", None)
import bang  # noqa: E402
import bao_cao  # noqa: E402
import tuyen_dung as td  # noqa: E402
from conftest import BanThu  # noqa: E402
from nen import GIO_VN, SKILL_SRC, bam_tep  # noqa: E402


def loc_lo_a(d: Path) -> Path:
    n = SKILL_SRC / "hr-sang-loc-ung-vien"
    nguon = n / "evals" / "nghiem-thu-lo-a-6-don" / "files"
    if not nguon.exists():
        nguon = Path(__file__).resolve().parents[2] / "_SKILL_SRC/hr-sang-loc-ung-vien/evals/nghiem-thu-lo-a-6-don/files"
    shutil.copytree(nguon, d, dirs_exist_ok=True)
    for a in (["tiep_nhan.py", "lap", "cv", "tiep_nhan.csv", "lam"],
              ["ban_giao_so_van.py", "loc", "--cau-hinh", "cau_hinh_thu.json", "--danh-muc", "lam/danh_muc.json", "--danh-gia", "danh_gia.json", "--tiep-nhan", "tiep_nhan.csv", "--so", "so.json", "--ra", "ra"]):
        subprocess.run([sys.executable, str(n / "scripts" / a[0]), *a[1:]], cwd=d, check=True, capture_output=True, env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1"})
    return d


def main():
    dich = GOC / "vung_thu" / TEN
    if dich.exists():
        shutil.rmtree(dich)
    dich.mkdir(parents=True)
    b = BanThu(dich)
    nay = datetime.now(GIO_VN).replace(minute=0, second=0, microsecond=0)
    luc = lambda lui, gio: b.gio((nay - timedelta(days=lui)).replace(hour=gio).isoformat())
    n = lambda k: (nay + timedelta(days=k)).strftime("%d/%m/%Y")
    luc(3, 8)
    so = b.so("MAU-1")
    bao_cao.mo_ngay(so)
    jd = so.nhan("Lập mô tả công việc thủ kho", "01B", "BAOBI-HN", doi_tuong="VT-THU-01", han=n(1), nguon_han="Trưởng phòng Kho đề nghị")[0]["ma"]
    tn = so.nhan("Lên kế hoạch tất niên", "10E", "MAY-HN", han=n(-1), nguon_han="Giám đốc giao tại họp giao ban")[0]["ma"]
    mua = so.nhan("Mua 5 ghế xoay cho phòng Kinh doanh", "11A", "MAY-HCM", han=n(5), nguon_han="Trưởng phòng Kinh doanh đề nghị")[0]["ma"]
    so.nhan("Soạn thông báo lịch nghỉ Tết Dương lịch", "05C", "", ky="2027")
    so.xong_buoc(mua, "B1", "Kho không còn ghế dùng được", bang_chung="Sổ tài sản thử")
    b.di(jd, dung_o="B4", phien="MAU-1")
    so = b.so("MAU-1")
    so.trinh(jd, "B4", "Ký mô tả công việc thủ kho", phuong_an="Ký bản 1, hoặc trả lại nêu phần cần sửa", anh_huong="Chưa ký thì chưa giao được phạm vi việc cho người mới")
    bao_cao.chot_ngay(so)
    luc(2, 9)
    so = b.so("MAU-2")
    bao_cao.mo_ngay(so)
    cv = so.nhan("Xử lý CV mới", "02B", "MAY-HN", doi_tuong="DOT-THU-A", ky=n(-2), han=n(0), nguon_han="chị giao")[0]["ma"]
    with tempfile.TemporaryDirectory() as t:
        lo = loc_lo_a(Path(t))
        td.quet(so, "DOT-THU-A", str(lo / "cv"))
        k = td.bon_bang(so, "DOT-THU-A", str(lo / "lam/danh_muc.json"), str(lo / "ra/ket_qua_loc.json"))
    b.di(cv, dung_o="B4", phien="MAU-2")
    so = b.so("MAU-2")
    so.ghi("BIEN_TAP", "TEP", {"bam": bam_tep(Path(k["tep"])), "tep": Path(k["tep"]).name, "loai": "bảng", "da_ra": "dữ liệu mẫu", "canh_bao": 0})
    so.xong_buoc(cv, "B4", "6 lượt: 1 đề xuất sơ vấn, 5 cần xử lý", tep=k["tep"])
    so.trinh(cv, "B5", "Có gọi sơ vấn lượt A01 không", phuong_an="Gọi A01; giữ 5 lượt còn lại ở bảng Cần xử lý", anh_huong="Chưa quyết thì chưa hẹn được ứng viên")
    vp = so.nhan("Mua giấy in quý tới", "11A", "MAY-HN")[0]["ma"]
    b.di(vp, phien="MAU-2")
    so = b.so("MAU-2")
    so.hoan_tat(vp, "Kế toán; chứng từ thử")
    bao_cao.chot_ngay(so)
    (dich / "dong_ho.txt").unlink()  # từ đây dùng giờ máy
    so = b.so("MAU-3")
    print(json.dumps({"jd": jd, "tat_nien": tn, "mua_ghe": mua, "cv": cv, "bang": bang.ghi_html(so)}, ensure_ascii=False))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
