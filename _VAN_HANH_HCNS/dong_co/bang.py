"""Bảng điều hành: tính lại từ sổ việc mỗi lần xem, không lưu trạng thái riêng."""
from __future__ import annotations

import html
import io
import json
from datetime import date

import quy_trinh as qt
from nen import CHUNG, CONG_TY, DON_VI, GOC, LoiHCNS, doc_json, ghi_nguyen_tu, in_ngang, ngay_vn, ten_don_vi
from so import DONG, TT, So

COT = ("Ưu tiên", "Mã việc", "Việc cần làm", "Đơn vị", "Phụ trách", "Hạn", "Trạng thái", "Bước tiếp theo", "Chờ ai", "Mở hồ sơ")
NGUON_NGAY = {"DL38": "Trạng thái đồng bộ Drive", "DL33": "Bảng việc trên Drive", "DL07": "Lịch và hạn định kỳ", "DL35": "Nhật ký phiên",
              "TUYENDUNG": "Thư mục CV mới"}


def buoc_tiep(so: So, w: dict) -> tuple[str, str]:
    """Trả (bước tiếp theo, chờ ai)."""
    tt = w["trang_thai"]
    if tt in DONG:
        return "–", "–"
    if tt == "CHO_DUYET":
        return f"Quyết định: {w['trinh']['can_quyet']}", w["trinh"]["nguoi"]
    if tt == "CHO_BO_SUNG":
        return f"Bổ sung: {w['ly_do']}", w["cho_ai"] or "Chưa xác định"
    if tt == "BI_CHAN":
        return f"Gỡ chặn: {w['dieu_kien'] or w['ly_do']}", w["cho_ai"] or w["phu_trach"]
    if cho := so._viec_cho(w):
        return f"Chờ {', '.join(cho)} hoàn tất", "Việc trước"
    san = so.buoc_san_sang(w)
    if not san:
        return "Kiểm kết quả rồi hoàn tất", "HCNS"
    b = san[0]
    them = f" (và {len(san) - 1} bước song song)" if len(san) > 1 else ""
    ai = {"DUYET": "Trình " + qt.ten_nguoi(b["quyen"], w["don_vi"], w.get("ne_tranh", ())) if b["loai"] == "DUYET" else "", "NGUOI": b["ai"],
          "CONG": "AI, soát riêng"}.get(b["loai"], "AI")
    return f"{b['ma']} {b['ten']}{them}", ai


def dong(so: So, w: dict) -> dict:
    ts = doc_json(GOC / "cau_hinh" / "uu_tien.json")
    l, nay, mo = so.luong(w), so.v.ngay(), w["trang_thai"] not in DONG
    diem, ly_do, con = 0.0, [], None
    if w["han"]:
        con = (date.fromisoformat(w["han"]) - nay).days
        if mo and con < 0:
            diem += ts["qua_han"] - con
            ly_do.append(f"quá hạn {-con} ngày")
        elif mo and con == 0:
            diem += ts["han_hom_nay"]
            ly_do.append("đến hạn hôm nay")
        elif mo and con <= ts["so_ngay_sap_toi"]:
            diem += ts["han_sap_toi"]
            ly_do.append(f"còn {con} ngày")
    chan = [x["ma"] for x in so.viec.values() if w["ma"] in x["phu_thuoc"] and x["trang_thai"] not in DONG]
    if chan:
        diem += ts["moi_viec_bi_chan"] * len(chan)
        ly_do.append(f"{len(chan)} việc khác đang chờ")
    if w["trang_thai"] == "CHO_DUYET":
        diem += ts["cho_duyet"]
        ly_do.append("đang chờ quyết định")
    if w["trang_thai"] == "CHO_BO_SUNG":
        ly_do.append("đang thiếu thông tin nên chưa làm tiếp được")
    elif w["trang_thai"] == "BI_CHAN":
        ly_do.append("đang bị chặn")
    diem += ts["moi_muc_anh_huong"] * l["anh_huong"] + ts["moi_muc_rui_ro"] * l["rui_ro"]
    if l["anh_huong"] == 3:
        ly_do.append("ảnh hưởng trực tiếp tới người lao động")
    if l["rui_ro"] == 3:
        ly_do.append("rủi ro pháp lý, tiền hoặc dữ liệu cao")
    tiep, ai = buoc_tiep(so, w)
    return {"ma": w["ma"], "viec": w["tieu_de"], "don_vi": w["don_vi"], "ten_dv": ten_don_vi(w["don_vi"]), "cong_ty": CONG_TY.get(w["don_vi"], ""),
            "phu_trach": w["phu_trach"], "han": w["han"] or "", "han_vn": ngay_vn(w["han"]), "con": con, "nguon_han": w["nguon_han"],
            "tt": w["trang_thai"], "trang_thai": TT[w["trang_thai"]], "tiep": tiep, "cho_ai": ai, "diem": round(diem, 1) if mo else 0,
            "ly_do": "; ".join(ly_do) or "không có việc nào gấp hơn", "nhom": l["nhom"], "ten_nhom": qt.nhom()[l["nhom"]]["ten"], "luong": w["luong"],
            "ten_luong": l["ten"], "yeu_cau": w["yeu_cau"], "mo": mo, "viec_cha": w.get("viec_cha", ""), "mat": w.get("mat", ""), "ky": w["ky"], "qua_han": bool(mo and con is not None and con < 0), "lan": w["lan"],
            "xong_ngay": ngay_vn(w.get("xong_ngay")) if w.get("xong_ngay") else "", "ho_so": f"ho_so/{w['ma']}/HO_SO.html",
            "duyet_boi_chi": w["trang_thai"] == "CHO_DUYET" and "HCNS" in qt.nguoi_duyet(qt.buoc(l, w["trinh"]["buoc"])["quyen"], w["don_vi"], w.get("ne_tranh", ()))}


def cac_dong(so: So, *, mo: bool | None = True, don_vi: str = "", cong_ty: str = "", phu_trach: str = "", trang_thai: str = "", nhom: str = "",
             qua_han: bool = False, goc: bool = False) -> list[dict]:
    """goc: chỉ lấy việc gốc, để số đếm khớp với đối soát ngày; việc con xem trong việc cha."""
    ds = [dong(so, w) for w in so.viec.values()]
    ds = [d for d in ds if (mo is None or d["mo"] == mo) and (not don_vi or d["don_vi"] == don_vi) and (not cong_ty or d["cong_ty"] == cong_ty)
          and (not phu_trach or d["phu_trach"].lower() == phu_trach.lower()) and (not trang_thai or d["tt"] == trang_thai)
          and (not nhom or d["nhom"] == nhom.zfill(2)) and (not qua_han or d["qua_han"]) and not (goc and d["viec_cha"])]
    ds.sort(key=lambda d: (not d["mo"], -d["diem"], d["han"] or "9999", d["ma"]))
    for i, d in enumerate(ds, 1):
        d["uu_tien"] = i if d["mo"] else "–"
    return ds


def bang_md(ds: list[dict]) -> str:
    if not ds:
        return "Không có việc nào trong phạm vi này."
    o = lambda s: str(s).replace("|", "/").replace("\n", " ")
    return "\n".join(["| " + " | ".join(COT) + " |", "|" + "---|" * len(COT)] + [
        "| " + " | ".join(o(x) for x in (d["uu_tien"], d["ma"], d["viec"], d["ten_dv"], d["phu_trach"],
                                           d["han_vn"] + (" (quá hạn)" if d["qua_han"] else ""), d["trang_thai"], d["tiep"], d["cho_ai"],
                                           f"`{d['ho_so']}`")) + " |" for d in ds])


def ba_viec(ds: list[dict]) -> list[dict]:
    """Tối đa ba việc chị có thể tác động ngay: bỏ việc đang chờ người khác hoặc chờ việc trước."""
    return [d for d in ds if d["mo"] and d["cho_ai"] != "Việc trước" and (d["tt"] != "CHO_DUYET" or d["duyet_boi_chi"])][:3]


def cho_duyet(so: So) -> dict[str, list[dict]]:
    ra: dict[str, list[dict]] = {"chi": [], "khac": []}
    for d in cac_dong(so, trang_thai="CHO_DUYET"):
        t = so.viec[d["ma"]]["trinh"]
        ra["chi" if d["duyet_boi_chi"] else "khac"].append({**d, **{k: t[k] or "" for k in ("can_quyet", "phuong_an", "anh_huong", "nguoi", "tep")},
                                                              "ban": t["ban"], "trinh_luc": t["luc"]})
    return ra


def cau_tra_loi(ma: str, ban, nguoi: str, chi_quyet: bool) -> str:
    """Câu để chị trả lời, đúng số bản đang trình và đúng người quyết."""
    ban = f", bản {ban}" if ban else ""
    return f"“Duyệt {ma}{ban}” hoặc “Trả lại {ma} vì …”" if chi_quyet else f"“{nguoi} đã duyệt {ma}{ban}, lúc …, xem ở …”"


def cho_duyet_md(so: So) -> str:
    c, ra = cho_duyet(so), []
    dem = lambda ds: f"{sum(not d['viec_cha'] for d in ds)} việc" + (f", thêm {n} việc con" if (n := sum(bool(d["viec_cha"]) for d in ds)) else "")
    ra.append(f"**Chờ chị quyết: {dem(c['chi'])}.** Chờ người khác quyết: {dem(c['khac'])}.")
    for ten, ds in (("Chờ chị quyết", c["chi"]), ("Chờ người khác quyết", c["khac"])):
        if not ds:
            continue
        ra.append(f"\n### {ten}")
        for d in ds:
            ban = f", bản {d['ban']}" if d["ban"] else ""
            ra.append(f"\n**{d['ma']} – {d['viec']}** ({d['ten_dv']})\n"
                      f"- Cần quyết: {d['can_quyet']}\n- Người quyết: {d['nguoi']}\n- Hạn: {d['han_vn']}\n"
                      f"- Phương án: {d['phuong_an'] or 'Chưa ghi'}\n- Ảnh hưởng: {d['anh_huong'] or 'Chưa ghi'}\n"
                      f"- Bằng chứng: {'`' + str(so.v.goc / d['tep']) + '`' + ban if d['tep'] else 'Không có tệp, quyết định trực tiếp'}\n"
                      + ("- Trả lời: " if ten == "Chờ chị quyết" else "- Khi có ý kiến, chị báo: ") + cau_tra_loi(d["ma"], d["ban"], d["nguoi"], ten == "Chờ chị quyết"))
    return "\n".join(ra)


def nguon_hom_nay(so: So) -> list[dict]:
    nay, ra = so.v.ngay().isoformat(), []
    for k, ten in NGUON_NGAY.items():
        n = so.nguon.get(k)
        if not n:
            tt, mt = "CHUA", "Chưa kiểm tra lần nào"
        elif n["ngay"] != nay:
            tt, mt = "CHUA", f"Chưa kiểm tra hôm nay; lần gần nhất {ngay_vn(n['ngay'])}"
        else:
            tt, mt = ("DUOC", n.get("ghi_chu") or "Đã đọc") if n["tt"] == "DOC_DUOC" else ("LOI", f"Không đọc được: {n.get('ghi_chu') or 'chưa rõ lý do'}")
        ra.append({"ma": k, "ten": ten, "tt": tt, "mo_ta": mt})
    return ra


# ---------- xuất tệp ----------
_CSS = """
:root{--nen:#f6f5f1;--the:#fff;--chu:#23231f;--mo:#6b6a62;--vien:#dcd9cf;--chinh:#1f5c4a;--do:#a8321f;--dodo:#fbe9e4;--vang:#8a5a00;--vangnhat:#fbf1da;--xanhnhat:#e5f0ec}
@media(prefers-color-scheme:dark){:root{--nen:#191a18;--the:#232522;--chu:#ecebe4;--mo:#a5a398;--vien:#3b3d38;--chinh:#7cc4ab;--do:#f09a86;--dodo:#3f241e;--vang:#e6bf6d;--vangnhat:#3a301a;--xanhnhat:#20352e}}
*{box-sizing:border-box}body{margin:0;background:var(--nen);color:var(--chu);font:15px/1.55 "Segoe UI",system-ui,sans-serif}
main{max-width:1440px;margin:0 auto;padding:24px 20px 60px}h1{font-size:24px;margin:0}h2{font-size:17px;margin:30px 0 10px}p{margin:4px 0}
.mo{color:var(--mo)}.thu{background:var(--vangnhat);color:var(--vang);padding:8px 12px;border-radius:6px;margin:12px 0}
.so{display:flex;flex-wrap:wrap;gap:26px;margin:18px 0 4px}.so b{display:block;font-size:26px;line-height:1.15;font-variant-numeric:tabular-nums}.so .do b{color:var(--do)}
ol.ba{margin:0;padding:0;list-style:none;display:grid;gap:10px;grid-template-columns:repeat(auto-fit,minmax(290px,1fr))}
ol.ba li{background:var(--the);border:1px solid var(--vien);border-radius:8px;padding:12px 14px}ol.ba .t{font-weight:600}
.loc{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0 12px}select,input,button{font:inherit;color:inherit;background:var(--the);border:1px solid var(--vien);border-radius:6px;padding:6px 9px}
button{cursor:pointer}:focus-visible{outline:2px solid var(--chinh);outline-offset:1px}
.khung{overflow-x:auto;background:var(--the);border:1px solid var(--vien);border-radius:8px}table{border-collapse:collapse;width:100%;min-width:1080px}
th,td{text-align:left;padding:9px 11px;border-bottom:1px solid var(--vien);vertical-align:top}th{font-size:13px;color:var(--mo);font-weight:600;white-space:nowrap;position:sticky;top:0;background:var(--the)}
tr:last-child td{border-bottom:0}td.ma,td.han{white-space:nowrap;font-variant-numeric:tabular-nums}a{color:var(--chinh)}
.nh{display:inline-block;padding:1px 8px;border-radius:10px;font-size:13px;white-space:nowrap;background:var(--xanhnhat)}.nh.CHO_DUYET,.nh.CHO_BO_SUNG,.nh.TRA_LAI{background:var(--vangnhat);color:var(--vang)}.nh.BI_CHAN{background:var(--dodo);color:var(--do)}
.qh{color:var(--do);font-weight:600}ul.ng{margin:0;padding-left:18px}.trong{padding:18px;color:var(--mo)}
@media print{.loc{display:none}body{background:#fff}}
"""
e = html.escape


def ghi_html(so: So) -> str:
    v, ds = so.v, cac_dong(so, mo=None)
    mo = [d for d in ds if d["mo"]]
    goc = [d for d in mo if not d["viec_cha"]]  # số tổng đếm việc gốc, khớp với chốt ngày và Dashboard
    c = {k: [d for d in x if not d["viec_cha"]] for k, x in cho_duyet(so).items()}
    con = len(mo) - len(goc)
    pd = v.ho_so / "da_ghi.json"  # chỉ ghi lại trang hồ sơ của việc đã đổi, để sổ lớn vẫn nhanh
    da = doc_json(pd) if pd.exists() else {}
    for d in ds:
        dau = f"{d['lan']}|{d['tiep']}|{v.ngay() if d['mo'] else ''}"
        if da.get(d["ma"]) != dau or not (v.ho_so / d["ma"] / "HO_SO.html").exists():
            ghi_ho_so(so, so.viec[d["ma"]], d)
            da[d["ma"]] = dau
    ghi_nguyen_tu(pd, json.dumps(da, ensure_ascii=False))
    dl = json.dumps([{k: d[k] for k in ("uu_tien", "ma", "viec", "don_vi", "ten_dv", "cong_ty", "phu_trach", "han", "han_vn", "con", "tt", "trang_thai", "tiep",
                                         "cho_ai", "nhom", "ho_so", "mo", "qua_han", "ly_do", "duyet_boi_chi")} for d in ds], ensure_ascii=False).replace("</", "<\\/")
    chon = lambda id_, nhan, ds_: f'<select id="{id_}" aria-label="{nhan}"><option value="">{nhan}: tất cả</option>' + "".join(
        f'<option value="{e(a)}">{e(b)}</option>' for a, b in ds_) + "</select>"
    nhom = [(k, f"{k}. {n['ten']}") for k, n in sorted(qt.nhom().items())]
    ba = "".join(f'<li><div class="t">{e(d["viec"])}</div><div class="mo">{d["ma"]} · {e(d["ten_dv"])} · hạn {d["han_vn"]}</div>'
                 f'<p>Vì: {e(d["ly_do"])}.</p><p>Làm tiếp: {e(d["tiep"])}</p></li>' for d in ba_viec(mo))
    ng = "".join(f'<li>{e(n["ten"])}: <span class="{"" if n["tt"] == "DUOC" else "qh"}">{e(n["mo_ta"])}</span></li>' for n in nguon_hom_nay(so))
    trang = f"""<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Bảng điều hành HCNS</title><style>{_CSS}</style></head><body><main>
<h1>Bảng điều hành HCNS</h1><p class="mo">Cập nhật lúc {v.bay_gio():%H:%M ngày %d/%m/%Y}, giờ Việt Nam. Trang chỉ để xem; giao việc và duyệt bằng câu nói trong Claude Code.</p>
{'<p class="thu">Vùng thử: dữ liệu giả, không phải việc thật.</p>' if v.thu else ''}
<div class="so"><div><b>{len(goc)}</b>việc đang mở</div><div class="{'do' if any(d['qua_han'] for d in goc) else ''}"><b>{sum(d['qua_han'] for d in goc)}</b>quá hạn</div>
<div><b>{len(c['chi'])}</b>chờ chị quyết</div><div><b>{len(c['khac'])}</b>chờ người khác quyết</div><div><b>{sum(d['tt'] == 'BI_CHAN' for d in goc)}</b>bị chặn</div>
<div><b>{sum(not d['han'] for d in goc)}</b>chưa có hạn</div></div>
{f'<p class="mo">Có thêm {con} việc con đang mở, không cộng vào các số trên; bảng bên dưới có liệt kê.</p>' if con else ''}
<h2>Nên làm trước</h2>{f'<ol class="ba">{ba}</ol>' if ba else '<p class="mo">Chưa có việc nào cần chị xử lý ngay.</p>'}
<h2>Tất cả việc</h2><div class="loc">
{chon('ct', 'Công ty', [('BAOBI', 'Bao bì'), ('MAY', 'Máy')])}{chon('dv', 'Chi nhánh', [*DON_VI.items(), (CHUNG, ten_don_vi(CHUNG))])}
{chon('pt', 'Phụ trách', [(x, x) for x in sorted({d['phu_trach'] for d in ds})])}
{chon('hn', 'Hạn', [('qh', 'Quá hạn'), ('0', 'Hôm nay'), ('7', 'Trong 7 ngày'), ('x', 'Chưa xác định')])}
{chon('tt', 'Trạng thái', [('MO', 'Đang mở'), *TT.items()])}{chon('nh', 'Nhóm việc', nhom)}
<input id="tk" type="search" placeholder="Tìm mã hoặc tên việc" aria-label="Tìm mã hoặc tên việc"><button id="xoa" type="button">Bỏ lọc</button></div>
<p class="mo" id="dem" aria-live="polite"></p><div class="khung"><table><thead><tr>{''.join(f'<th scope="col">{x}</th>' for x in COT)}</tr></thead><tbody id="tb"></tbody></table></div>
<h2>Phạm vi đã kiểm tra hôm nay</h2><ul class="ng">{ng}</ul>
<script>const D={dl};const g=i=>document.getElementById(i),ids=['ct','dv','pt','hn','tt','nh','tk'];g('tt').value='MO';
const esc=s=>String(s).replace(/[&<>"]/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}})[c]);
const bo=s=>s.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'').replace(/đ/g,'d');
function ve(){{const f=Object.fromEntries(ids.map(i=>[i,g(i).value]));const r=D.filter(d=>(!f.ct||d.cong_ty===f.ct)&&(!f.dv||d.don_vi===f.dv)&&(!f.pt||d.phu_trach===f.pt)
&&(!f.tt||(f.tt==='MO'?d.mo:d.tt===f.tt))&&(!f.nh||d.nhom===f.nh)&&(!f.hn||(f.hn==='qh'?d.qua_han:f.hn==='x'?!d.han:f.hn==='0'?d.con===0:d.con!==null&&d.con>=0&&d.con<=7))
&&(!f.tk||bo(d.ma+' '+d.viec).includes(bo(f.tk))));
g('dem').textContent=`Đang hiện ${{r.length}} trên ${{D.length}} việc.`;
g('tb').innerHTML=r.map(d=>`<tr><td title="${{esc(d.ly_do)}}">${{d.uu_tien}}</td><td class="ma">${{d.ma}}</td><td>${{esc(d.viec)}}</td><td>${{esc(d.ten_dv)}}</td><td>${{esc(d.phu_trach)}}</td>
<td class="han">${{d.han_vn}}${{d.qua_han?'<br><span class="qh">Quá hạn '+(-d.con)+' ngày</span>':''}}</td><td><span class="nh ${{d.tt}}">${{d.trang_thai}}</span></td><td>${{esc(d.tiep)}}</td><td>${{esc(d.cho_ai)}}</td>
<td><a href="${{d.ho_so}}">Mở</a></td></tr>`).join('')||'<tr><td colspan="10" class="trong">Không có việc nào khớp bộ lọc.</td></tr>'}}
ids.forEach(i=>g(i).addEventListener('input',ve));g('xoa').onclick=()=>{{ids.forEach(i=>g(i).value='');ve()}};ve();</script></main></body></html>"""
    p = v.goc / "BANG_DIEU_HANH.html"
    ghi_nguyen_tu(p, trang)
    return str(p)


def ghi_ho_so(so: So, w: dict, d: dict) -> None:
    l, hang = so.luong(w), []
    ten = {"XONG": "Xong", "BO_QUA": "Không áp dụng", "CHUA_XAC_MINH": "Chưa xác minh"}
    san = {b["ma"] for b in so.buoc_san_sang(w)} if d["mo"] else set()
    for b in l["buoc"]:
        x = w["buoc"].get(b["ma"])
        ai = {"DUYET": qt.ten_nguoi(b["quyen"], w["don_vi"], w.get("ne_tranh", ())) if b["loai"] == "DUYET" else "", "NGUOI": b["ai"], "CONG": "AI, phiên soát riêng"}.get(b["loai"], "AI")
        hang.append(f"<tr><td>{b['ma']}</td><td>{e(b['ten'])}</td><td>{e(ai)}</td><td>{ten[x['tt']] if x else ('Làm tiếp' if b['ma'] in san else 'Chưa tới')}</td>"
                    f"<td>{e(x['ket_qua']) if x else ''}</td><td>{e(x['bang_chung']) if x else ''}</td></tr>")
    bang = lambda dau, ds: f'<div class="khung"><table style="min-width:720px"><thead><tr>{"".join(f"<th>{x}</th>" for x in dau)}</tr></thead><tbody>{"".join(ds)}</tbody></table></div>'
    lk = lambda x: f'<a href="../../{e(x["luu"])}">Mở bản lưu</a>' if x["luu"] else "Hồ sơ hạn chế: " + e(x["tep"].replace("\\", "/").rsplit("/", 1)[-1])
    ban = [f"<tr><td>Bản {x['so']}</td><td>{x['buoc']}</td><td>{ngay_vn(x['luc'])} {x['luc'][11:16]}</td><td>{lk(x)}</td></tr>" for x in w["ban"]]
    dy = [f"<tr><td>{x['buoc']}</td><td>{'Bản ' + str(x['ban']) if x['ban'] else 'Không kèm tệp'}</td><td>{e(x['nguoi'])}{' (giả lập)' if x['gia_lap'] else ''}</td>"
          f"<td>{e(x['quyet_dinh'])}</td><td>{e(x['bang_chung'])}</td><td>{'Hết hiệu lực: ' + e(x['het_hieu_luc']) if x['het_hieu_luc'] else 'Còn hiệu lực'}</td></tr>" for x in w["duyet"]]
    ls = "".join(f"<li>{ngay_vn(x['luc'])} {x['luc'][11:16]}: {e(x['mo_ta'] or TT[x['thanh']])}</li>" for x in reversed(w["lich_su"]))
    ghi_nguyen_tu(so.v.ho_so / w["ma"] / "HO_SO.html", f"""<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{w['ma']} – {e(w['tieu_de'])}</title><style>{_CSS}</style></head><body><main><p><a href="../../BANG_DIEU_HANH.html">Về bảng điều hành</a></p>
<h1>{e(w['tieu_de'])}</h1><p class="mo">{w['ma']} · {e(d['ten_dv'])} · Quy trình {w['luong']} {e(l['ten'])}, bản {w['pb_luong']} · Phụ trách {e(w['phu_trach'])}</p>
<p>Trạng thái: <span class="nh {w['trang_thai']}">{TT[w['trang_thai']]}</span> · Hạn: {d['han_vn']}{' (' + e(w['nguon_han']) + ')' if w['nguon_han'] else ''}</p>
<p><b>Bước tiếp theo:</b> {e(d['tiep'])}. <b>Chờ:</b> {e(d['cho_ai'])}.</p>{f"<p>Câu để làm tiếp: “Tiếp tục việc {w['ma']}”.</p>" if d['mo'] else ''}
<h2>Các bước</h2>{bang(('Bước', 'Việc', 'Ai làm', 'Tình trạng', 'Kết quả', 'Bằng chứng'), hang)}
{'<h2>Quyết định</h2>' + bang(('Bước', 'Bản', 'Người quyết', 'Quyết định', 'Bằng chứng', 'Hiệu lực'), dy) if dy else ''}
{'<h2>Phiên bản tài liệu</h2>' + bang(('Bản', 'Bước', 'Lúc', 'Tệp'), ban) if ban else ''}
<h2>Nhật ký</h2><ul>{ls or '<li>Mới tiếp nhận.</li>'}</ul></main></body></html>""")


def ghi_excel(so: So) -> str:
    import openpyxl
    from openpyxl.styles import Alignment, Font, PatternFill
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Bảng việc"
    ws.append(list(COT))
    for d in cac_dong(so, mo=None):
        ws.append([d["uu_tien"], d["ma"], d["viec"], d["ten_dv"], d["phu_trach"], date.fromisoformat(d["han"]) if d["han"] else "Chưa xác định",
                   d["trang_thai"] + (" (quá hạn)" if d["qua_han"] else ""), d["tiep"], d["cho_ai"], d["ho_so"]])
        o = ws.cell(ws.max_row, 10)
        o.hyperlink, o.value, o.font = d["ho_so"], "Mở", Font(color="1F5C4A", underline="single")
        ws.cell(ws.max_row, 6).number_format = "dd/mm/yyyy"
    for o in ws[1]:
        o.font, o.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F5C4A")
    for c, r in zip("ABCDEFGHIJ", (8, 14, 42, 26, 14, 14, 18, 44, 24, 10)):
        ws.column_dimensions[c].width = r
    for r in ws.iter_rows(min_row=2):
        for o in r:
            o.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes, ws.auto_filter.ref = "C2", ws.dimensions
    in_ngang(ws)
    g = wb.create_sheet("Ghi chú")
    for x in ("Tệp này chỉ để xem và in. Sửa ở đây không đổi trạng thái trong sổ việc.", f"Xuất lúc {so.v.bay_gio():%H:%M ngày %d/%m/%Y}.",
              *(["Vùng thử: dữ liệu giả."] if so.v.thu else [])):
        g.append([x])
    g.column_dimensions["A"].width = 90
    b = io.BytesIO()
    wb.save(b)
    p = so.v.goc / "BANG_DIEU_HANH.xlsx"
    ghi_nguyen_tu(p, b.getvalue())
    return str(p)


def loc_dv(s: str) -> str:
    from nen import chuan
    t = chuan(s)
    if not t:
        return ""
    for m in DON_VI:
        if t == chuan(m):
            return m
    if t in ("chung", "ca ba", "ca ba don vi", "chung ca ba don vi", "ca hai cong ty"):
        return CHUNG
    dung = [m for m, k in (("BAOBI-HN", "bao bi"), ("MAY-HCM", "may hcm"), ("MAY-HCM", "may tp hcm"), ("MAY-HCM", "sai gon"), ("MAY-HN", "may ha noi"), ("MAY-HN", "may hn"))
            if k in t]
    if len(set(dung)) == 1:
        return dung[0]
    raise LoiHCNS(f"Chưa rõ đơn vị “{s}”. Chọn một: {', '.join(f'{k} ({v})' for k, v in DON_VI.items())}.")
