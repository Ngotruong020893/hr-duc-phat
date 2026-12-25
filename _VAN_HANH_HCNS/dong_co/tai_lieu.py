"""Sinh tài liệu đọc từ đặc tả TOML: 12 tệp Workflow, bảng đối chiếu nghiệp vụ, ma trận thẩm quyền, danh mục. Không sửa tay các tệp này."""
from __future__ import annotations

import csv
import json

import quy_trinh as qt
from nen import DON_VI, GOC, ghi_nguyen_tu

RA = GOC / "quy_trinh"
o = lambda s: str(s).replace("|", "/")
BANG_BUOC = ("Bước", "Điều kiện vào", "Người hoặc Skill thực hiện", "Dữ liệu nhận", "Thao tác và quy tắc", "Kết quả", "Kiểm tra", "Người nhận hoặc duyệt", "Hạn", "Bước tiếp hoặc nhánh lỗi")
NHAN = {"DU": "Đủ điều kiện thí điểm", "SUA": "Cần sửa", "CHO": "Chờ dữ liệu hoặc quyền", "CHUA": "Chưa kiểm chứng"}


def nhan() -> dict[str, dict]:
    p = GOC / "nghiem_thu" / "nhan.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def so_do(l: dict) -> str:
    ra = ["```mermaid", "flowchart TD"]
    for b in l["buoc"]:
        t = f"{b['ma']}. {b['ten']}".replace('"', "'")
        ra.append(f'  {b["ma"]}{{"{t}"}}' if b["loai"] == "DUYET" else f'  {b["ma"]}["{t}"]')
    for b in l["buoc"]:
        for s in b["sau"]:
            ra.append(f"  {s} -->|{'đồng ý' if qt.buoc(l, s)['loai'] == 'DUYET' else 'xong'}| {b['ma']}")
        if b["loai"] in ("DUYET", "CONG"):
            soan = [x for x in qt.to_tien(l, b["ma"]) if qt.buoc(l, x)["loai"] == "NHAP"]
            if soan:
                ra.append(f"  {b['ma']} -.->|{'trả lại' if b['loai'] == 'DUYET' else 'chưa đạt'}| {soan[-1]}")
    return "\n".join(ra + ["```"])


def cach_dung(l: dict) -> dict[str, str]:
    """Phần đọc dành cho chị, rút từ đầu vào và các bước của đặc tả."""
    hoi = [x[0] for x in l["dau_vao"] if x[-1].lower().startswith("hỏi")]
    tu = [x[0] for x in l["dau_vao"] if not x[-1].lower().startswith("hỏi")]
    co_tep = [b for b in l["buoc"] if b["tep"]] or [b for b in l["buoc"] if b["loai"] in ("TU", "NHAP")]
    dem = lambda b: f"{b['ten']} ({b['ma']})"
    return {"dua": "; ".join(hoi) or "Không cần thêm gì, trừ khi em hỏi", "tu_lay": "; ".join(tu) or "Không có",
            "nhan": "; ".join(dict.fromkeys(b["ket_qua"] for b in co_tep)), "kiem": "; ".join(dict.fromkeys(b["kiem"] for b in co_tep)),
            "nguoi": "; ".join(dem(b) for b in l["buoc"] if b["loai"] == "NGUOI"),
            "duyet": "; ".join(f"{dem(b)}: {qt.ten_nguoi_moi_noi(b)}" for b in l["buoc"] if b["loai"] == "DUYET"),
            "cong": ", ".join(b["ma"] for b in l["buoc"] if b["loai"] == "CONG")}


def da_thu() -> dict[str, list[dict]]:
    """Câu đã chạy thật ở phiên mới: luồng hoặc CO_DINH -> danh sách câu, kết quả."""
    p = GOC / "nghiem_thu" / "cau_da_thu.csv"
    ra: dict[str, list[dict]] = {}
    if p.exists():
        with open(p, encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                ra.setdefault(r["LUONG"], []).append(r)
    return ra


def mot_luong(l: dict, nh: dict) -> str:
    ma, bs = l["ma"], l["buoc"]
    sau = {b["ma"]: [x["ma"] for x in bs if b["ma"] in x["sau"]] for b in bs}
    dong = []
    for b in bs:
        ai = ", ".join(f"{qt.ten_nguoi(b['quyen'], d)} ({d})" for d in DON_VI) if b["loai"] == "DUYET" else b["ai"]
        if b["loai"] == "DUYET" and len({qt.ten_nguoi(b["quyen"], d) for d in DON_VI}) == 1:
            ai = qt.ten_nguoi(b["quyen"], "MAY-HN")
        tq = qt.tham_quyen().get(b["quyen"], {})
        nhan_ = f"Quyền {b['quyen']}, nguồn: {tq.get('TRANG_THAI_NGUON', '')}" if b["quyen"] else b["nhan"]
        tiep = "Tiếp: " + (", ".join(sau[b["ma"]]) or "hoàn tất, bàn giao") + f". Lỗi: {b['loi']}"
        dong.append("| " + " | ".join(o(x) for x in (f"**{b['ma']}** {b['ten']}" + (" (tùy điều kiện)" if b["tuy_chon"] else ""), b["dieu_kien"], ai, b["du_lieu"], b["thao_tac"],
                                                        b["ket_qua"] + (" (tệp đã biên tập)" if b["tep"] else ""), b["kiem"], nhan_, b["han"], tiep)) + " |")
    song = [f"sau {', '.join(k)}: {', '.join(m)}" for k, m in _nhom_sau(bs).items() if len(m) > 1]
    hop = [f"{b['ma']} chờ đủ {', '.join(b['sau'])}" for b in bs if len(b["sau"]) > 1]
    cong = [b["ma"] for b in bs if b["loai"] == "CONG"]
    k = nh.get(ma, {})
    nhieu = len(bs) >= 5
    ra = [f"## {ma}. {l['ten']}", f"\nPhiên bản {l['phien_ban']}. Tình trạng kiểm thử: **{NHAN.get(k.get('nhan', 'CHUA'))}**" + (f". {k['ly_do']}" if k.get("ly_do") else "."),
          f"\n- **Mục tiêu:** {l['muc_tieu']}", f"- **Đối tượng:** {l['doi_tuong']}", f"- **Bắt đầu khi:** {l['kich_hoat']}", f"- **Không dùng khi:** {l['loai_tru']}",
          f"- **Kết thúc khi:** {l['ket_thuc']}", "- **Chị nói:** " + "; ".join(f"“{c}”" for c in l["cau_goi"])]
    if l.get("can_bang_chung_mo"):
        ra.append(f"- **Chỉ mở khi có:** {l['can_bang_chung_mo']}")
    if l.get("cho"):
        ra.append(f"- **Điểm đang chờ:** {l['cho']}")
    if q := qt.quyen_chua_chot(l):
        ra.append("- **Thẩm quyền chưa chốt:** " + "; ".join(f"{b['ma']} {b['ten']} ({r['NGUON'].split(';')[0]}, {r['TRANG_THAI_NGUON'].lower()})" for b, r in q) + ". Khi trình, em nói rõ điểm này.")
    if l["mat"]:
        ra.append("- **Mức mật:** M3. Tệp để ở hồ sơ hạn chế, sổ việc chỉ giữ mã hồ sơ")
    c = cach_dung(l)
    ra += ["\n### Cách dùng", f"1. **Chị nói:** “{l['cau_goi'][0]}”, kèm tên đơn vị.", f"2. **Chị đưa:** {c['dua']}.", f"3. **Em tự lấy:** {c['tu_lay']}.", f"4. **Chị nhận được:** {c['nhan']}."]
    n = 5
    for ten, x in (("Chị kiểm", c["kiem"]), ("Người thật phải làm", c["nguoi"]), ("Người quyết", c["duyet"])):
        if x:
            ra.append(f"{n}. **{ten}:** {x}.")
            n += 1
    ra.append(f"{n}. **Chưa đúng thì nói:** “Trả lại <mã việc> vì …” khi đang chờ duyệt, hoặc “Làm lại <mã việc> từ bước …, vì …”.")
    ra += ["\n### Đầu vào", "| Trường | Mức | Nguồn chuẩn | Kiểu, đơn vị tính, kỳ | Kiểm hợp lệ | Ai lấy |", "|---|---|---|---|---|---|", *["| " + " | ".join(x) + " |" for x in l["dau_vao"]],
           "\n### Các bước", "| " + " | ".join(BANG_BUOC) + " |", "|" + "---|" * len(BANG_BUOC), *dong]
    ra.append("\n- **Làm song song:** " + ("; ".join(song) if song else "không có") + ". **Hợp nhất:** " + ("; ".join(hop) if hop else "không có") + ".")
    if cong:
        ra.append(f"- **Soát độc lập:** {', '.join(cong)} do Agent soát riêng làm khi Agent đó đã bật. Chưa bật thì chạy ở phiên khác phiên soạn: chị mở phiên mới và nói “Tiếp tục việc” kèm mã việc.")
    if nhieu:
        ra += ["\n### Sơ đồ", so_do(l)]
    ra += ["\n### Kết quả và nghiệm thu", f"- **Mẫu đầu ra:** `mau/WF{ma}_mau.csv`, gồm các cột: {', '.join(l['cot_ket_qua'])}.",
           f"- **Nơi lưu:** hồ sơ việc trên máy `van_hanh/ho_so/<mã việc>/`{' cho phiếu không mật; tệp mật ở `van_hanh/_M3/<mã việc>/`, để sai chỗ thì sổ không nhận' if l['mat'] else ''}. Lưu lên Drive chỉ khi chị cho phép; chưa lưu thì ghi “Chưa lưu lên Drive”.",
           f"- **Ví dụ ẩn danh:** {l['vi_du']}", f"- **Đạt khi:** đủ {len([b for b in bs if not b['tuy_chon']])} bước bắt buộc, mỗi bước đạt phép kiểm ở bảng trên; {l['ket_thuc'][0].lower() + l['ket_thuc'][1:]}."]
    if l.get("chuyen"):
        ra.append("- **Việc nối tiếp:** " + "; ".join(l["chuyen"]) + ".")
    return "\n".join(ra)


def _nhom_sau(bs: list[dict]) -> dict:
    ra: dict = {}
    for b in bs:
        if b["sau"]:
            ra.setdefault(tuple(b["sau"]), []).append(b["ma"])
    return ra


CHUNG = """## Quy tắc chung cho mọi luồng trong nhóm
- **Thiếu dữ liệu:** ghi Chờ bổ sung, nêu đúng thông tin thiếu và người có thể cung cấp; làm tiếp phần độc lập.
- **Nguồn mâu thuẫn:** ghi cả hai nguồn, chờ người có quyền chọn; không tự chọn.
- **Bị trả lại:** quay về bước soạn gần nhất, sửa, soát lại, trình bản mới. Quyết định trên bản cũ hết hiệu lực.
- **Tệp đổi sau khi duyệt:** hệ thống dừng, yêu cầu khôi phục đúng bản đã duyệt hoặc duyệt lại.
- **Công cụ lỗi hoặc chưa rõ đã ghi được chưa:** ghi Chưa xác minh, kiểm nơi nhận trước khi làm lại.
- **Phiên bị ngắt:** mở phiên mới, nói “Tiếp tục việc” kèm mã việc. Bước đã xong không làm lại.
- **Trễ hạn:** việc quá hạn lên đầu bảng. Trễ do người duyệt thì phiếu chờ duyệt nêu tên người đó để chị nhắc.
- **Người duyệt vắng:** việc giữ nguyên Chờ duyệt. Chỉ nhận người duyệt thay khi có giấy ủy quyền còn hạn; im lặng không phải là đồng ý.
- **Trước khi giao chị:** mọi văn bản qua Skill Biên tập tiếng Việt.
"""


CO_DINH = [  # câu, chị đưa, em tự lấy, kết quả, cách kiểm, câu khắc phục
    ("Mở ngày HCNS", "Không cần gì", "Sổ việc; bốn bảng đầu ngày trên Drive; đợt tuyển đang mở", "Tối đa ba việc nên làm trước, việc quá hạn, việc chờ chị, phạm vi chưa kiểm tra", "So số việc với bảng điều hành", "Đọc lại Drive rồi mở ngày lại giúp chị"),
    ("Nhận việc mới: …", "Việc, đơn vị, hạn nếu có", "Quy trình, dữ liệu chuẩn, việc trùng", "Mã việc, bước tiếp theo, câu hỏi còn thiếu", "Đúng đơn vị, đúng hạn, không trùng", "Sửa việc <mã>: đơn vị là …, hạn là …"),
    ("Xử lý CV mới", "Đợt tuyển hoặc thư mục CV", "Mốc quét lần trước, tiêu chí đã duyệt", "Bốn bảng theo mã lượt; danh sách đề xuất gọi", "Số lượt đề xuất cộng số lượt cần xử lý bằng tổng", "Xem lại lượt <mã lượt>, chị thấy chưa đúng ở …"),
    ("Việc nào đang chờ tôi duyệt?", "Không cần gì", "Sổ việc", "Từng việc: cần quyết gì, phương án, ảnh hưởng, tệp", "Mở đúng tệp, đúng số bản", "Cho chị xem lại bản … của <mã việc>"),
    ("Duyệt <mã việc>, bản <số>", "Mã việc, số bản", "Nội dung đang trình", "Quyết định ghi vào sổ, việc chạy tiếp", "Hồ sơ việc có dòng quyết định", "Chị duyệt nhầm <mã việc>, làm lại từ bước …"),
    ("Tiếp tục việc <mã việc>", "Mã việc", "Bước đang dở, tệp đã có", "Làm tiếp tới chỗ cần chị", "Bước đã xong không bị làm lại", "Việc <mã> đang vướng gì?"),
    ("Xử lý việc đang quá hạn", "Không cần gì", "Sổ việc", "Làm phần em tự làm được, soạn câu nhắc người đang giữ việc", "Mỗi việc quá hạn có hướng xử lý", "Đổi hạn <mã việc> sang …, lý do …"),
    ("Chốt ngày HCNS", "Không cần gì", "Mọi thay đổi trong ngày", "Báo cáo ngày, đối soát đầu ngày và cuối ngày", "Phép cộng ở mục Đối soát khớp", "Chốt lại ngày hôm nay"),
    ("Báo cáo tuần", "Không cần gì", "Sổ việc trong tuần", "Số việc, chỉ số có tử số và mẫu số", "Chỉ số chưa đo ghi rõ là chưa đo", "Báo cáo lại tuần có ngày …"),
    ("Chốt tháng", "Không cần gì", "Sổ việc trong tháng", "Như báo cáo tuần, tính cho cả tháng", "Như trên", "Báo cáo lại tháng có ngày …"),
]


def bo_lenh_chi(ds: dict, nh: dict) -> str:
    dt = da_thu()
    tt = lambda x: f"Đã thử {x['NGAY']}: {x['KET_QUA']}" if x else "Đề xuất, chưa thử nguyên câu"
    cd = {r["CAU_MAU"]: r for r in dt.get("CO_DINH", [])}
    dau = "| Câu chị nói | Chị đưa | Em tự lấy | Kết quả | Cách kiểm | Khi chưa đúng, nói | Tình trạng |\n|" + "---|" * 7
    n_thu = sum(1 for c in CO_DINH if c[0] in cd) + sum(1 for m in ds if m in dt)
    ra = ["# Bộ câu lệnh tiếng Việt", f"\nChị không cần nói đúng từng chữ. Cột cuối cho biết câu nào đã chạy thật trong phiên mới bằng dữ liệu giả ({n_thu} câu), câu nào mới là đề xuất.",
          "\nMỗi câu nên có: **việc cần làm, đơn vị, hạn**. Đơn vị là Bao bì Hà Nội, Máy Hà Nội hoặc Máy TP.HCM.", "\n## Câu dùng hằng ngày", dau]
    ra += ["| " + " | ".join([f"“{c[0]}”", *c[1:5], f"“{c[5]}”", tt(cd.get(c[0]))]) + " |" for c in CO_DINH]
    for m, g in sorted(qt.nhom().items()):
        ra += [f"\n## {m}. {g['ten']}", dau]
        for l in ds.values():
            if l["nhom"] == m:
                c, x = cach_dung(l), dt.get(l["ma"], [None])[0]
                ra.append("| " + " | ".join(o(y) for y in (f"“{x['CAU'] if x else l['cau_goi'][0]}”", c["dua"], c["tu_lay"], f"{l['ten']}: {c['nhan']}", c["kiem"], "“Trả lại <mã việc> vì …”", tt(x))) + " |")
    return "\n".join(ra) + "\n"


def bang_lenh() -> str:
    """Tham số của mọi lệnh, sinh từ chính bộ lệnh, để Skill hcns không phải dò --help."""
    import hcns
    ra = ["# Bảng tham số bộ lệnh", "", "Máy sinh từ `hcns.py`, không sửa tay. Tham số in đậm là bắt buộc. Mọi lệnh nhận thêm `--thu <tên>` để chạy trên dữ liệu giả.", "",
          "| Lệnh | Dùng để | Tham số |", "|---|---|---|"]
    con = next(a for a in hcns.bo_lenh()._actions if a.dest == "lenh")
    mo_ta = {a.dest: a.help for a in con._choices_actions}
    for ten, x in con.choices.items():
        ts = []
        for a in x._actions:
            if a.dest in ("help", "thu", "vung", "phien", "json"):
                continue
            chu = a.option_strings[0] if a.option_strings else f"<{a.dest}>"
            if a.choices:
                chu += " " + "/".join(a.choices)
            ts.append(f"**`{chu}`**" if a.required else f"`{chu}`")
        ra.append(f"| `{ten}` | {mo_ta[ten]} | {', '.join(ts) or 'Không có'} |")
    return "\n".join(ra) + "\n"


def sinh() -> str:
    ds, nh = qt.tat_ca(), nhan()
    if loi := qt.kiem():
        return "Đặc tả còn lỗi, chưa sinh tài liệu:\n" + "\n".join(loi)
    n = 0
    for m, g in sorted(qt.nhom().items()):
        ls = [l for l in ds.values() if l["nhom"] == m]
        nd = [f"# Workflow {m}. {g['ten']}", f"\n**Phạm vi:** {g['bao_phu']}.", f"\nPhiên bản {g['phien_ban']}. Tệp này do máy sinh từ `quy_trinh/nguon/WF{m}.toml`; muốn sửa thì sửa tệp nguồn.",
              "\n| Luồng | Tên | Dùng khi | Không dùng khi |", "|---|---|---|---|", *[f"| {l['ma']} | {l['ten']} | {l['kich_hoat']} | {l['loai_tru']} |" for l in ls], "", CHUNG,
              "\n\n".join(mot_luong(l, nh) for l in ls)]
        ghi_nguyen_tu(RA / f"WF{m}.md", "\n".join(nd) + "\n")
        n += 1
    for l in ds.values():
        ghi_nguyen_tu(GOC / "mau" / f"WF{l['ma']}_mau.csv", "\ufeff" + ",".join(f'"{c}"' if "," in c else c for c in l["cot_ket_qua"]) + "\n")
    dem = {k: sum(1 for m in ds if nh.get(m, {}).get("nhan", "CHUA") == k) for k in NHAN}
    dc = ["# Bảng đối chiếu nghiệp vụ", f"\n{len(ds)} luồng thuộc {len(qt.nhom())} nhóm. " + "; ".join(f"{NHAN[k]}: {v}" for k, v in dem.items()) + ".",
          "\n| Luồng | Nghiệp vụ | Sự kiện bắt đầu | Skill theo bước | Đầu vào bắt buộc | Đầu ra | Người nhận | Người duyệt | Tình trạng kiểm thử |", "|---|---|---|---|---|---|---|---|---|"]
    for m, l in ds.items():
        sk = "; ".join(f"{b['ma']}: {', '.join(b['skill'])}" for b in l["buoc"] if b["skill"])
        dy = "; ".join(dict.fromkeys(f"{b['ma']}: {qt.ten_nguoi_moi_noi(b)}" for b in l["buoc"] if b["loai"] == "DUYET"))
        nhan_cuoi = next((b["nhan"] for b in reversed(l["buoc"]) if b["loai"] != "DUYET"), "HCNS")
        dc.append("| " + " | ".join(o(x) for x in (m, l["ten"], l["kich_hoat"], sk, ", ".join(x[0] for x in l["dau_vao"] if x[1].startswith("Bắt buộc")), l["ket_thuc"], nhan_cuoi, dy or "Không có",
                                                     NHAN[nh.get(m, {}).get("nhan", "CHUA")])) + " |")
    ghi_nguyen_tu(RA / "DOI_CHIEU_NGHIEP_VU.md", "\n".join(dc) + "\n")
    dt = da_thu()
    dm = ["# Danh mục Workflow", f"\n{len(ds)} luồng, {len(qt.nhom())} nhóm. " + "; ".join(f"**{NHAN[k]}: {v}**" for k, v in dem.items()) + ".",
          "\nChị chỉ cần nói việc bằng câu thường, hệ tự chọn luồng. Bấm tên nhóm để xem từng bước, người duyệt, mẫu và cách tiếp tục. Luồng còn chờ dữ liệu hoặc quyền vẫn soạn nháp được, nhưng chưa dùng cho việc thật."]
    for m, g in sorted(qt.nhom().items()):
        dm += [f"\n## [{m}. {g['ten']}](WF{m}.md)", "| Luồng | Việc | Ví dụ câu nói | Xong khi | Tình trạng |", "|---|---|---|---|---|"]
        for l in ds.values():
            if l["nhom"] == m:
                k, x = nh.get(l["ma"], {}), dt.get(l["ma"])
                dm.append("| " + " | ".join(o(y) for y in (l["ma"], l["ten"], f"“{x[0]['CAU'] if x else l['cau_goi'][0]}”", l["ket_thuc"], NHAN[k.get("nhan", "CHUA")] + (": " + k["ly_do"].split(" Câu thử ở phiên mới")[0].rstrip(".") if k.get("nhan") == "CHO" else ""))) + " |")
    ghi_nguyen_tu(RA / "00_DANH_MUC.md", "\n".join(dm) + "\n")
    mt = ["# Ma trận thẩm quyền", "\nNguồn sửa: `cau_hinh/tham_quyen.csv`. Dòng ĐỀ XUẤT, CHỜ DUYỆT hoặc THIẾU chưa phải quy định; chị xác nhận rồi mới coi là chính thức.",
          "\n| Mã | Nghiệp vụ | Quyết định | Bao bì Hà Nội | Máy Hà Nội | Máy TP.HCM | AI tự làm | AI soạn nháp | Nguồn | Tình trạng nguồn | Ghi chú |", "|" + "---|" * 11]
    for r in qt.tham_quyen().values():
        mt.append("| " + " | ".join(o(x) for x in (r["MA_QUYEN"], r["NGHIEP_VU"], r["QUYET_DINH"], *[qt.ten_nguoi(r["MA_QUYEN"], d) for d in DON_VI], r["AI_TU_LAM"], r["AI_SOAN_NHAP"], r["NGUON"], r["TRANG_THAI_NGUON"],
                                                     r["GHI_CHU"])) + " |")
    mt += ["\n**AI không làm trong mọi trường hợp:** ký, chi tiền, gửi ra ngoài, đăng bài khi sổ chưa có lệnh cho phép đăng, xóa dữ liệu, ghi quyết định khi chưa có bằng chứng của người có quyền."]
    ghi_nguyen_tu(RA / "MA_TRAN_THAM_QUYEN.md", "\n".join(mt) + "\n")
    ghi_nguyen_tu(GOC / "huong_dan" / "02_BO_CAU_LENH.md", bo_lenh_chi(ds, nh))
    sk = GOC.parent / ".claude" / "skills" / "hcns" / "references"
    if sk.exists():
        ghi_nguyen_tu(sk / "bo-lenh.md", bang_lenh())
    return f"Đã sinh {n} tệp Workflow, {len(ds)} mẫu đầu ra, bảng đối chiếu nghiệp vụ và ma trận thẩm quyền."
