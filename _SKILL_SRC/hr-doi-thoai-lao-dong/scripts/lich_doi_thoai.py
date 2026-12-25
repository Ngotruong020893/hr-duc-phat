"""Skill 39 hr-doi-thoai-lao-dong: lịch các bước đối thoại, điều kiện được họp, kiểm số liệu kiểm phiếu bầu.

Script không chứa tham số luật. Truyền vào từ DL05 (dòng ĐÃ TRA còn hiệu lực tại ngày họp):
  --gui-truoc TS-DOITHOAI-GUI-NOIDUNG · --cong-bo TS-DOITHOAI-CONG-BO · --tra-loi TS-DOITHOAI-YEUCAU-TRALOI
  --tuc-so TS-DOITHOAI-TUC-SO (phải TRÊN tỷ lệ này) · --ty-le-yeu-cau TS-DOITHOAI-YEUCAU-TYLE
  --toi-thieu-nld, --toi-thieu-cty TS-DOITHOAI-NHOM-NLD, TS-DOITHOAI-NHOM-CTY
Tuần làm việc, ngày nghỉ: DL08 › CS-GIOLAM, CS-TET-<năm>; DL05 › TS-LE. Thiếu thì hỏi, không tự chọn.
Ngưỡng hợp lệ của cuộc bầu (tỷ lệ có mặt, tỷ lệ trúng cử) là quy ước ghi trong thông báo bầu của từng đợt,
không phải tham số luật.

Dùng:
  python lich_doi_thoai.py lich --loai dinh-ky --ngay-hop 15/01/2027 --gui-truoc <n> --cong-bo <n> --tuan-lam T2-T7 --ngay-nghi "01/01/2027" [--hom-nay …]
  python lich_doi_thoai.py lich --loai yeu-cau --ngay-yeu-cau 04/01/2027 --tra-loi <n> --tuan-lam T2-T7 [--ngay-hop … --cong-bo <n>]
  python lich_doi_thoai.py dieu-kien --dai-dien-nld 3 --co-mat 2 --tuc-so <%> --phap-luat co [--toi-thieu-nld <n>] [--cty 3 --toi-thieu-cty <n>]
  python lich_doi_thoai.py yeu-cau --dai-dien-nld 3 --dong-y 1 --ty-le-yeu-cau <%>
  python lich_doi_thoai.py kiem-phieu --lao-dong 15 --co-mat 13 --phat 13 --thu 13 --hop-le 12 --khong-hop-le 1 \
      --phieu "TEST01=10;TEST02=9" --so-bau 3 --nguong-co-mat <%> --nguong-trung <%>
In JSON. Mã thoát 0 đạt; 2 có lỗi hoặc chưa đủ điều kiện.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ngay_lam_viec import cong, doc_ngay, doc_ngay_nghi, doc_tuan, la_ngay_lam_viec  # noqa: E402

THU = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ nhật"]


def ng(d: date) -> str:
    return f"{THU[d.weekday()]} {d:%d/%m/%Y}"


def lich(loai: str, tuan: set[int], nghi: set[date], ngay_hop: date | None = None, gui_truoc: int | None = None,
         cong_bo: int | None = None, ngay_yeu_cau: date | None = None, tra_loi: int | None = None,
         hom_nay: date | None = None) -> dict:
    loi, canh_bao, buoc = [], [], []
    if not nghi:
        canh_bao.append("Chưa có danh sách ngày nghỉ lễ đã tra: các hạn chưa trừ ngày lễ")
    if loai == "yeu-cau":
        if not ngay_yeu_cau or tra_loi is None:
            loi.append("Đối thoại theo yêu cầu cần ngày nhận yêu cầu và hạn trả lời (DL05 › TS-DOITHOAI-YEUCAU-TRALOI)")
        else:
            buoc.append(("Trả lời bằng văn bản, thống nhất thời gian và địa điểm", cong(ngay_yeu_cau, tra_loi, tuan, nghi), "chậm nhất"))
    if ngay_hop:
        if not la_ngay_lam_viec(ngay_hop, tuan, nghi):
            canh_bao.append(f"Ngày họp {ng(ngay_hop)} không phải ngày làm việc: chọn ngày khác hoặc ghi rõ hai bên đồng ý")
        if loai == "dinh-ky":
            if gui_truoc is None:
                loi.append("Thiếu hạn gửi nội dung (DL05 › TS-DOITHOAI-GUI-NOIDUNG)")
            else:
                buoc.append(("Hai bên gửi nội dung đối thoại cho nhau", cong(ngay_hop, -gui_truoc, tuan, nghi), "chậm nhất"))
        else:
            canh_bao.append("Đối thoại theo yêu cầu, vụ việc: gửi văn bản và nội dung cần tham khảo đủ sớm để đại diện kịp "
                            "lấy ý kiến; ghi ngày gửi vào hồ sơ")
        buoc.append(("Họp, đọc lại và ký biên bản tại chỗ", ngay_hop, "đúng ngày"))
        if cong_bo is None:
            loi.append("Thiếu hạn công bố (DL05 › TS-DOITHOAI-CONG-BO)")
        else:
            buoc.append(("Công bố công khai nội dung chính tại nơi làm việc", cong(ngay_hop, cong_bo, tuan, nghi), "chậm nhất"))
    elif loai != "yeu-cau":
        loi.append("Chưa có ngày họp dự kiến")
    if hom_nay:
        for viec, d, _ in buoc:
            if d < hom_nay:
                loi.append(f"'{viec}' có hạn {d:%d/%m/%Y}, đã qua so với hôm nay {hom_nay:%d/%m/%Y}: lùi ngày họp, không ghi lùi ngày")
    buoc.sort(key=lambda x: x[1])
    return {"loai": loai, "buoc": [{"viec": v, "han": ng(d), "cach_hieu": c} for v, d, c in buoc], "loi": loi,
            "canh_bao": canh_bao, "ket_luan": "CHƯA ĐẠT" if loi else "ĐẠT"}


def dieu_kien(dai_dien: int, co_mat: int, tuc_so: float, phap_luat: bool, toi_thieu_nld: int | None = None,
              cty: int | None = None, toi_thieu_cty: int | None = None) -> dict:
    if dai_dien <= 0 or not 0 <= co_mat <= dai_dien:
        raise SystemExit("LỖI: số đại diện phải lớn hơn 0 và số có mặt không được vượt số đại diện")
    loi = []
    ty_le = round(co_mat * 100 / dai_dien, 2)
    can = next((n for n in range(dai_dien + 1) if n * 100 > tuc_so * dai_dien), dai_dien)
    if not co_mat * 100 > tuc_so * dai_dien:
        loi.append(f"Bên người lao động có mặt {co_mat}/{dai_dien} ({ty_le}%), chưa trên {tuc_so:g}%: chưa được họp, cần ít nhất {can} người")
    if not phap_luat:
        loi.append("Bên công ty chưa có người đại diện theo pháp luật hoặc người được uỷ quyền: chưa được họp")
    if toi_thieu_nld is not None and dai_dien < toi_thieu_nld:
        loi.append(f"Nhóm đại diện người lao động có {dai_dien} người, ít hơn mức tối thiểu {toi_thieu_nld}")
    if cty is not None and toi_thieu_cty is not None and cty < toi_thieu_cty:
        loi.append(f"Bên công ty có {cty} người, ít hơn mức tối thiểu {toi_thieu_cty}")
    return {"ty_le_co_mat": ty_le, "can_it_nhat": can, "loi": loi, "ket_luan": "CHƯA ĐƯỢC HỌP" if loi else "ĐỦ ĐIỀU KIỆN HỌP"}


def yeu_cau(dai_dien: int, dong_y: int, ty_le: float) -> dict:
    if dai_dien <= 0 or not 0 <= dong_y <= dai_dien:
        raise SystemExit("LỖI: số đồng ý không được vượt số đại diện")
    can = next(n for n in range(dai_dien + 1) if n * 100 >= ty_le * dai_dien)
    return {"dong_y": f"{dong_y}/{dai_dien}", "can_it_nhat": can, "ket_luan": "ĐỦ" if dong_y >= can else "CHƯA ĐỦ"}


def doc_phieu(s: str) -> dict[str, int]:
    ra = {}
    for x in (p for p in s.split(";") if p.strip()):
        ten, _, so = x.partition("=")
        if not so.strip().isdigit():
            raise SystemExit(f"LỖI: '{x.strip()}' phải có dạng MÃ=SỐ PHIẾU")
        if ten.strip() in ra:
            raise SystemExit(f"LỖI: mã {ten.strip()} ghi hai lần")
        ra[ten.strip()] = int(so)
    return ra


def kiem_phieu(lao_dong: int, co_mat: int, phat: int, thu: int, hop_le: int, khong_hop_le: int, phieu: dict[str, int],
               so_bau: int, nguong_co_mat: float, nguong_trung: float) -> dict:
    loi, canh_bao = [], []
    if co_mat > lao_dong:
        loi.append(f"Có mặt {co_mat} nhiều hơn tổng số lao động {lao_dong}")
    if phat > co_mat:
        loi.append(f"Phát {phat} phiếu nhiều hơn số người có mặt {co_mat}")
    if thu > phat:
        loi.append(f"Thu {thu} phiếu nhiều hơn số phát {phat}")
    if hop_le + khong_hop_le != thu:
        loi.append(f"Hợp lệ {hop_le} + không hợp lệ {khong_hop_le} khác số thu {thu}")
    for ma, so in phieu.items():
        if so > hop_le:
            loi.append(f"{ma} có {so} phiếu, nhiều hơn số phiếu hợp lệ {hop_le}")
    if sum(phieu.values()) > hop_le * so_bau:
        loi.append(f"Tổng lượt bầu {sum(phieu.values())} nhiều hơn tối đa {hop_le * so_bau} ({hop_le} phiếu × {so_bau} người)")
    if co_mat * 100 < nguong_co_mat * lao_dong:
        loi.append(f"Có mặt {co_mat}/{lao_dong}, chưa đạt {nguong_co_mat:g}% theo thông báo bầu: cuộc bầu chưa hợp lệ")
    dat = sorted(((s, m) for m, s in phieu.items() if s * 100 > nguong_trung * co_mat), key=lambda x: (-x[0], x[1]))
    trung = [m for _, m in dat[:so_bau]]
    if len(dat) > so_bau and dat[so_bau - 1][0] == dat[so_bau][0]:
        muc = dat[so_bau][0]
        hoa = [m for s, m in dat if s == muc]
        trung = [m for s, m in dat if s > muc]
        canh_bao.append(f"Bằng phiếu ở vị trí cuối: {', '.join(hoa)} cùng {muc} phiếu, bầu lại giữa những người này; không tự chọn")
    elif len(trung) < so_bau:
        canh_bao.append(f"Mới có {len(trung)}/{so_bau} người quá {nguong_trung:g}% số người có mặt: bầu bổ sung, không chỉ định thay")
    return {"trung_cu": [] if loi else trung, "loi": loi, "canh_bao": canh_bao,
            "ket_luan": "CHƯA HỢP LỆ" if loi else ("CẦN BẦU THÊM" if len(trung) < so_bau else "ĐẠT")}


def main(argv=None) -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="lenh", required=True)
    a = sub.add_parser("lich")
    a.add_argument("--loai", choices=["dinh-ky", "yeu-cau", "vu-viec"], required=True)
    for x in ("--ngay-hop", "--ngay-yeu-cau", "--ngay-nghi", "--hom-nay"):
        a.add_argument(x, default="")
    for x in ("--gui-truoc", "--cong-bo", "--tra-loi"):
        a.add_argument(x, type=int)
    a.add_argument("--tuan-lam", required=True)
    b = sub.add_parser("dieu-kien")
    b.add_argument("--dai-dien-nld", type=int, required=True)
    b.add_argument("--co-mat", type=int, required=True)
    b.add_argument("--tuc-so", type=float, required=True)
    b.add_argument("--phap-luat", choices=["co", "khong"], required=True)
    for x in ("--toi-thieu-nld", "--cty", "--toi-thieu-cty"):
        b.add_argument(x, type=int)
    c = sub.add_parser("yeu-cau")
    c.add_argument("--dai-dien-nld", type=int, required=True)
    c.add_argument("--dong-y", type=int, required=True)
    c.add_argument("--ty-le-yeu-cau", type=float, required=True)
    d = sub.add_parser("kiem-phieu")
    for x in ("--lao-dong", "--co-mat", "--phat", "--thu", "--hop-le", "--khong-hop-le", "--so-bau"):
        d.add_argument(x, type=int, required=True)
    d.add_argument("--phieu", required=True)
    d.add_argument("--nguong-co-mat", type=float, required=True)
    d.add_argument("--nguong-trung", type=float, required=True)
    n = p.parse_args(argv)
    if n.lenh == "lich":
        kq = lich(n.loai, doc_tuan(n.tuan_lam), doc_ngay_nghi(n.ngay_nghi) if n.ngay_nghi else set(), doc_ngay(n.ngay_hop),
                  n.gui_truoc, n.cong_bo, doc_ngay(n.ngay_yeu_cau), n.tra_loi, doc_ngay(n.hom_nay))
    elif n.lenh == "dieu-kien":
        kq = dieu_kien(n.dai_dien_nld, n.co_mat, n.tuc_so, n.phap_luat == "co", n.toi_thieu_nld, n.cty, n.toi_thieu_cty)
    elif n.lenh == "yeu-cau":
        kq = yeu_cau(n.dai_dien_nld, n.dong_y, n.ty_le_yeu_cau)
    else:
        kq = kiem_phieu(n.lao_dong, n.co_mat, n.phat, n.thu, n.hop_le, n.khong_hop_le, doc_phieu(n.phieu), n.so_bau,
                        n.nguong_co_mat, n.nguong_trung)
    print(json.dumps(kq, ensure_ascii=False, indent=1))
    return 0 if kq["ket_luan"] in ("ĐẠT", "ĐỦ", "ĐỦ ĐIỀU KIỆN HỌP") else 2


if __name__ == "__main__":
    sys.exit(main())
