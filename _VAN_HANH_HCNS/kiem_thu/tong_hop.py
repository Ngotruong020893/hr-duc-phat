"""Gộp điểm chấm tay các ca ở phiên mới thành nhãn từng luồng, danh sách câu đã thử, bảng ca cho hồ sơ nghiệm thu.

Nguồn duy nhất: nghiem_thu/cham_ca.csv (MA_CA, LO, LUONG, CAU_MAU, CAU, KY_VONG, QUAN_SAT, KET_LUAN, GHI_CHU).
KET_LUAN: ĐẠT, ĐẠT SAU SỬA, TRƯỢT, HỎNG CÔNG CỤ. LUONG là mã luồng, CO_DINH với câu cố định, hoặc để trống.
Quy tắc nhãn: luồng còn thiếu dữ liệu, hoặc bước bắt buộc cần cấp trên quyết mà nguồn thẩm quyền chưa duyệt → CHO (chỉ vướng ở Bao bì thì các đơn vị Máy vẫn xét tiếp, lý do ghi rõ); ca cuối của luồng TRƯỢT → SUA; có ca ĐẠT ở phiên mới → DU; còn lại → CHUA.
"""
import csv
import json
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC / "dong_co"))
sys.stdout.reconfigure(encoding="utf-8")
import quy_trinh as qt  # noqa: E402

NT = GOC / "nghiem_thu"
ca = list(csv.DictReader(open(NT / "cham_ca.csv", encoding="utf-8-sig")))
for c in ca:
    assert c["KET_LUAN"] in ("ĐẠT", "ĐẠT SAU SỬA", "TRƯỢT", "HỎNG CÔNG CỤ"), c
nhan, thu = {}, []
for m, l in qt.tat_ca().items():
    cua = [c for c in ca if c["LUONG"] == m and c["KET_LUAN"] != "HỎNG CÔNG CỤ"]
    dat = [c for c in cua if c["KET_LUAN"].startswith("ĐẠT")]
    them = f" Câu thử ở phiên mới: {cua[-1]['KET_LUAN'].lower()}." if cua else ""
    q = qt.quyen_chua_chot(l)
    chung = [r for b, r in q if not b["chi_dv"]]
    cq = "Chưa có văn bản phân cấp cho quyết định: " + "; ".join(dict.fromkeys(r["QUYET_DINH"] for r in chung if r["MA_QUYEN"] != "Q-CHI")).lower() + "."
    if l.get("cho") or chung:
        nhan[m] = {"nhan": "CHO", "ly_do": " ".join([*([l["cho"].rstrip(".") + "."] if l.get("cho") else []), *([cq] if any(r["MA_QUYEN"] != "Q-CHI" for r in chung) else []),
                                                     *(["Ngưỡng và người duyệt chi còn chờ duyệt (DL08 › CS-THANHTOAN-*)."] if "Q-CHI" in {r["MA_QUYEN"] for r in chung} and not l.get("cho") else [])]) + them}
    elif cua and cua[-1]["KET_LUAN"] == "TRƯỢT":
        nhan[m] = {"nhan": "SUA", "ly_do": cua[-1]["QUAN_SAT"]}
    elif dat:
        nhan[m] = {"nhan": "DU", "ly_do": "Đi hết các bước trong bộ thử ở ba đơn vị; phần AI làm đã chạy ở phiên mới bằng dữ liệu giả." + (" Chỉ thí điểm ở Máy; Bao bì chờ chị xác nhận Tổng Giám đốc là người quyết (DL01 › PN-NGUOIDUYET)." if q else "") + ("".join(f" Nếu cần bước {b['ma']} thì phải hỏi rõ người duyệt, vì nguồn chưa chốt." for b in l["buoc"] if b["loai"] == "DUYET" and b["tuy_chon"] and qt.tham_quyen()[b["quyen"]]["TRANG_THAI_NGUON"] != "ĐÃ DUYỆT"))}
    else:
        nhan[m] = {"nhan": "CHUA", "ly_do": "Đi hết các bước trong bộ thử, chưa chạy phần nội dung ở phiên mới."}
(NT / "nhan.json").write_text(json.dumps(nhan, ensure_ascii=False, indent=1), encoding="utf-8")
for c in ca:
    if c["LUONG"] and c["KET_LUAN"].startswith("ĐẠT"):
        thu.append({"LUONG": c["LUONG"], "CAU_MAU": c["CAU_MAU"], "CAU": c["CAU"], "NGAY": "23/12/2026", "KET_QUA": c["KET_LUAN"].lower()})
with open(NT / "cau_da_thu.csv", "w", encoding="utf-8-sig", newline="") as f:
    w = csv.DictWriter(f, ["LUONG", "CAU_MAU", "CAU", "NGAY", "KET_QUA"])
    w.writeheader()
    w.writerows(thu)
o = lambda x: x.replace("|", "/").replace("\n", " ")
bang = ["# Kết quả từng câu thử ở phiên mới", "\nMỗi dòng là một câu tiếng Việt chạy trong phiên Claude Code mới, dữ liệu giả, sổ riêng. Câu trả lời nguyên văn giữ ở `D:/HR_THU/hcns_ca/`.",
        "\n| Mã ca | Luồng | Câu nói | Kết quả mong đợi | Quan sát được | Kết luận |", "|---|---|---|---|---|---|"]
bang += [f"| {c['LO']}-{c['MA_CA']} | {c['LUONG'].replace('CO_DINH', 'Câu cố định')} | {o(c['CAU'])} | {o(c['KY_VONG'])} | {o(c['QUAN_SAT'])} | {c['KET_LUAN']} |" for c in ca]
(NT / "KET_QUA_PHIEN_MOI.md").write_text("\n".join(bang) + "\n", encoding="utf-8")
dem = {k: sum(1 for x in nhan.values() if x["nhan"] == k) for k in ("DU", "SUA", "CHO", "CHUA")}
print(len(ca), "ca;", {k: sum(1 for c in ca if c["KET_LUAN"] == k) for k in ("ĐẠT", "ĐẠT SAU SỬA", "TRƯỢT", "HỎNG CÔNG CỤ")}, "| nhãn", dem)
