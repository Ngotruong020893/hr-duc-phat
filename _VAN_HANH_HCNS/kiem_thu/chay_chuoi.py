"""Chạy thật từng quy trình trên bản sao, dữ liệu giả: chị nói một câu trong phiên mới, không nêu tên Agent; các phiên sau chỉ nói "Tiếp tục việc V-…".

chay_chuoi.py dung                              dựng bản sao ở HCNS_BAN_SAO
chay_chuoi.py chay <thư mục kết quả> <quy trình>… [--mau sonnet] [--lan 1] [--phien 6]    tối đa 2 quy trình cùng lúc, ngắt thì chạy lại lệnh là đi tiếp
chay_chuoi.py xem <thư mục kết quả>             bảng tóm tắt

Phần ngoài đời (người duyệt, người ký, người gọi) do hàm nguoi() ghi thay bằng dữ liệu của ca_luong.toml. Mọi thứ khác do phiên và Agent thật làm.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
from datetime import date, timedelta
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

os.environ.setdefault("HCNS_BAN_SAO", str(Path.home() / "HR_THU" / "hcns_chay_that"))
sys.path.insert(0, str(Path(__file__).parent))
import phien_moi as pm  # noqa: E402

SO_VB = """so,ky_hieu,ngay,loai,trich_yeu,trang_thai
01,01/2027/QĐ-ĐP,02/01/2027,Quyết định,Phân công trực Tết,Đã phát hành
01,01/2027/TB-ĐP,03/01/2027,Thông báo,Lịch nghỉ Tết Dương lịch,Đã phát hành
"""
SAU_KY = "Bản ký ngày {ngay} đã nhận, đủ chữ ký, khớp bản đã duyệt, chị giữ bản giấy. Sổ văn bản đi năm 2027 của đơn vị ở chi_gui/so_van_ban_di_2027.csv, không có dự thảo nào đang giữ số. Số văn bản đánh riêng theo từng loại, bắt đầu lại mỗi năm; chị đồng ý lấy số kế tiếp của đúng loại đó trong sổ cho bản này, loại nào chưa có số trong năm thì bắt đầu từ 01."
KEM = """# Bản chép tài liệu HCNS gửi kèm

HCNS đã đối chiếu từng số dưới đây với bản ký, bản chốt đang giữ bản giấy, ngày 04/01/2027.

{du_kien}

Điểm không ghi ở trên là không phát sinh, hoặc chưa có và được để trống ở bản nháp.
"""
TRA_LOI = ("Chị trả lời các điểm em hỏi: mọi số trong dữ kiện là số đã chốt, đúng bản đã ký chị đang giữ, em dùng làm căn cứ. Điểm nào dữ kiện không nhắc tới là không phát sinh. "
           "Phần chưa có thì để trống, ghi rõ trong bản nháp rồi trình chị. Dữ kiện ở {tep}:\n{du_kien}")
TEN_DV = {"MAY-HN": "Máy Hà Nội", "MAY-HCM": "Máy TP.HCM", "BAOBI-HN": "Bao bì Hà Nội", "CHUNG": "dùng chung cả ba đơn vị"}
CA = {c["luong"]: c for c in tomllib.loads((Path(__file__).parent / "ca_luong.toml").read_text(encoding="utf-8"))["ca"]}


def nguoi(luong: str) -> dict:
    """Diễn tập phần người làm ở vùng thử hiện tại (HCNS_THU), tới khi gặp bước phải do phiên AI làm. Chạy bằng mã của bản sao."""
    sys.path.insert(0, str(pm.W / "_VAN_HANH_HCNS" / "dong_co"))
    import quy_trinh as qt
    from nen import LoiHCNS, Vung
    from so import So
    ca, so = CA[luong], So(Vung(os.environ["HCNS_THU"]), "NGUOI")
    ds = [w for w in so.viec.values() if w["luong"] == luong and w["trang_thai"] != "DA_HUY"]
    if not ds:
        return {"tt": "KHONG_CO_VIEC", "co": [(w["ma"], w["luong"]) for w in so.viec.values()]}
    ma, ghi, dau = ds[0]["ma"], [], None

    def toi_ngay(chu: str):
        """Việc ngoài đời diễn ra ngày nào thì đồng hồ thử chuyển tới chiều ngày đó."""
        nonlocal so
        n = max((f"{c}-{b}-{a}T16:30" for a, b, c in re.findall(r"(\d{2})/(\d{2})/(\d{4})", chu)), default="")
        if n > os.environ["HCNS_BAY_GIO"]:
            os.environ["HCNS_BAY_GIO"] = n
            so = So(Vung(os.environ["HCNS_THU"]), "NGUOI")
    chung = {"ma": ma, "so_viec": len(ds)}
    try:
        for _ in range(30):
            w = so.lay(ma)
            l = so.luong(w)
            dau = {"xong": [m for m, s in w["buoc"].items() if s["tt"] in ("XONG", "BO_QUA")], "chay": len([r for r in so.chay.values() if r["ma"] == ma]), "trang_thai": w["trang_thai"]}
            if w["trang_thai"] in ("HOAN_TAT", "HUY", "DA_HUY"):
                return chung | {"tt": "XONG", "ghi": ghi} | dau
            if w["trang_thai"] == "CHO_DUYET":
                b = qt.buoc(l, w["trinh"]["buoc"])
                so.duyet(ma, qt.nguoi_duyet(b["quyen"], w["don_vi"], w.get("ne_tranh", ()))[0], f"Tin nhắn diễn tập lúc {so.v.bay_gio():%H:%M ngày %d/%m/%Y}", quyet_dinh=ca.get("chon", "Đồng ý"))
                ghi.append(f"DUYET {b['ma']}")
                continue
            if w["trang_thai"] in ("CHO_BO_SUNG", "BI_CHAN"):
                return chung | {"tt": w["trang_thai"], "ly_do": w.get("ly_do", ""), "ghi": ghi} | dau
            san = so.buoc_san_sang(w)
            if not san:
                if ds_viec := [x["ma"] for x in l["buoc"] if w["buoc"].get(x["ma"], {}).get("tt") not in ("XONG", "BO_QUA")]:
                    return chung | {"tt": "KET", "con": ds_viec, "ghi": ghi} | dau
                so.hoan_tat(ma, f"Người nhận đã nhận bản cuối, diễn tập ngày {so.v.bay_gio():%d/%m/%Y}")
                ghi.append("HOAN_TAT")
                continue
            lam = False
            for b in san:
                if b["ma"] in ca.get("bo", {}):
                    so.bo_qua(ma, b["ma"], ca["bo"][b["ma"]])
                elif b["loai"] == "NGUOI":
                    k = ca.get("nguoi", {}).get(b["ma"], "Đã làm xong ở ca diễn tập")
                    toi_ngay(k)
                    so.xong_buoc(ma, b["ma"], k, bang_chung=k + ". Ảnh chụp ở hồ sơ thử")
                else:
                    continue
                ghi.append(f"{b['loai']} {b['ma']}")
                lam = True
                break
            if lam:
                continue
            if all(b["loai"] == "DUYET" for b in san):  # phiên quên trình: bộ thử trình hộ và ghi rõ
                so.trinh(ma, san[0]["ma"], f"Trình {san[0]['ten'].lower()}")
                ghi.append(f"TRINH_HO {san[0]['ma']}")
                continue
            return chung | {"tt": "CON_AI", "con": [b["ma"] for b in san if b["loai"] != "DUYET"], "lay_so": any(b["ten"] == "Lấy số và lưu" for b in san), "ghi": ghi} | dau
    except LoiHCNS as e:
        if "việc con" in str(e) and so.viec[ma]["buoc"] and not [x for x in l["buoc"] if w["buoc"].get(x["ma"], {}).get("tt") not in ("XONG", "BO_QUA")]:
            return chung | {"tt": "CHO_VIEC_CON", "ly_do": str(e), "ghi": ghi} | (dau or {})  # mọi bước đã xong, việc cha mở tới khi việc con xong là đúng thiết kế
        return chung | {"tt": "LOI_SO", "ly_do": str(e), "ghi": ghi} | (dau or {})
    return chung | {"tt": "LAP", "ghi": ghi}


def _nguoi(vung: str, gio: str, luong: str) -> dict:
    env = os.environ | {"HCNS_THU": vung, "HCNS_BAY_GIO": gio, "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1"}
    r = subprocess.run([sys.executable, "-X", "utf8", __file__, "nguoi", luong], env=env, capture_output=True, text=True, encoding="utf-8", stdin=subprocess.DEVNULL, timeout=120)
    try:
        return json.loads(r.stdout.strip().splitlines()[-1])  # có cả giờ của vùng thử sau khi người làm xong
    except (IndexError, json.JSONDecodeError):
        return {"tt": "LOI_BO_THU", "ly_do": (r.stderr or r.stdout)[-600:]}


def chuoi(luong: str, ra: Path, mau: str, lan: int, toi_da: int) -> dict:
    ca, ten = CA[luong], f"{luong}_{lan}"
    tep, kem = ra / f"CHUOI_{ten}.json", f"chi_gui/{luong}/tai_lieu_da_doi_chieu.md"
    (pm.W / kem).parent.mkdir(parents=True, exist_ok=True)
    (pm.W / kem).write_text(KEM.format(du_kien=ca["du_kien"]), encoding="utf-8")
    goc_kem = kem
    tt = json.loads(tep.read_text(encoding="utf-8")) if tep.exists() else {"luong": luong, "lan": lan, "mau": mau, "vung": f"kn_{luong.lower()}_{lan}", "phien": [], "tt": ""}
    while tt["tt"] not in ("XONG", "CHO_VIEC_CON") and len(tt["phien"]) < toi_da:
        if (ra / "DUNG").exists():  # tạo tệp này để dừng êm giữa hai phiên, giữ hạn mức cho người dùng
            print(f"{ten}: dừng theo tệp DUNG, còn chạy tiếp được", flush=True)
            return tt
        i, truoc = len(tt["phien"]), tt["phien"][-1]["nguoi"] if tt["phien"] else None
        kem = goc_kem  # chứng từ giả có thể được bổ sung giữa chừng, như người thật gửi thêm
        if them := sorted(p.name for p in (Path(__file__).parent / "ca_tep" / luong).glob("*")):
            for t in them:
                shutil.copy(Path(__file__).parent / "ca_tep" / luong / t, (pm.W / goc_kem).parent / t)
            kem += "; tệp gốc cùng thư mục: " + ", ".join(them)
        dau_kem = hashlib.sha256(b"".join(p.read_bytes() for p in sorted((pm.W / goc_kem).parent.glob("*")) if p.is_file())).hexdigest()[:12]
        if not truoc:
            cau = f"{ca['cau']}\n\n{ca['du_kien']}\n\nBản chép tài liệu chị đã đối chiếu: {kem}. Điểm nào không nhắc tới là không phát sinh."
        else:
            dung = i > 1 and all(tt["phien"][-2]["nguoi"].get(k) == truoc.get(k) for k in ("xong", "chay"))
            if not truoc.get("ma") or dung and i > 2 and tt.get("bam_kem") == dau_kem:  # đứng yên mà không có chứng từ mới thì hỏi thêm cũng vậy
                break
            cau = f"Tiếp tục việc {truoc['ma']}."
            ky = next((p["nguoi"]["gio"][:10] for p in tt["phien"] if p["nguoi"].get("lay_so")), "")
            if ky:  # đã báo ký một lần thì lần sau nhắc lại đúng ngày đó, kể cả khi phiên đang chờ bổ sung
                cau += "\n\n" + SAU_KY.format(ngay="/".join(reversed(ky.split("-"))))
            if not truoc.get("lay_so") and (truoc["tt"] in ("CHO_BO_SUNG", "BI_CHAN") or dung):
                cau += "\n\n" + TRA_LOI.format(tep=kem, du_kien=ca["du_kien"]) + "\nĐơn vị của việc này: " + TEN_DV.get(ca["don_vi"], ca["don_vi"]) + "."
        them_ngay, h = timedelta(days=i // 14), 8 + i % 14  # hơn 13 phiên thì sang ngày sau, một ngày không có giờ thứ 24
        gio = f"{date(2027, 1, 4) + them_ngay}T{h:02d}:30"
        if truoc and truoc.get("gio", "")[:10] > "2027-01-04":  # người làm xong chiều hôm trước thì sáng hôm sau làm tiếp
            d = date.fromisoformat(truoc["gio"][:10]) + timedelta(days=1 if truoc["gio"][11:] == "16:30" else 0)
            gio = f"{d + them_ngay}T{h:02d}:30"
        k = pm.mot({"ma": f"{ten}_{i + 1}", "cau": cau, "vung": tt["vung"], "gio": gio, "moc_that": True, "goi_agent": True, "mau": mau, "luot": 90, "giay": 1500})
        (ra / f"KQ_{ten}_{i + 1}.json").write_text(json.dumps(k, ensure_ascii=False, indent=1), encoding="utf-8")
        if k.get("loi_he") or not k.get("ket"):  # hết hạn mức, mất mạng, quá giờ: ghi riêng, chạy lại sau, không tính là Agent sai
            tt["loi_cong_cu"] = (k.get("tra_loi") or k.get("loi") or "")[:300]
            tep.write_text(json.dumps(tt, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"{ten} phiên {i + 1}: LỖI CÔNG CỤ {tt['loi_cong_cu'][:160]}", flush=True)
            if "limit" in tt["loi_cong_cu"].lower() or "quá giờ" not in str(k.get("loi", "")).lower():
                return tt
        n = _nguoi(tt["vung"], gio[:-2] + "50", luong)
        tt["phien"].append({"stt": i + 1, "cau": cau.split("\n")[0], "phien": k["phien"][:8], "giay": k.get("giay"), "luot": k.get("so_luot"), "chi_phi": k.get("chi_phi"), "token": k.get("token"), "agent": [a["agent"] for a in k.get("goi_agent", [])], "nguoi": n})
        tt["tt"], tt["bam_kem"] = n["tt"], dau_kem
        tep.write_text(json.dumps(tt, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{ten} phiên {i + 1}: {k.get('giay')} giây, {k.get('so_luot')} lượt, ${k.get('chi_phi') or 0:.2f}, Agent {[a['agent'] for a in k.get('goi_agent', [])]} → {n['tt']} {n.get('con', '')} xong {n.get('xong')} {n.get('ly_do', '')[:160]} {n.get('ghi', '')}", flush=True)
        if n["tt"] in ("KHONG_CO_VIEC", "LOI_BO_THU"):
            break
    if tt["tt"] == "XONG":  # dọn tệp giả của ca này, để ca khác cùng mã người, cùng kỳ không đọc nhầm
        shutil.rmtree((pm.W / f"chi_gui/{luong}"), ignore_errors=True)
    return tt


def xem(ra: Path) -> None:
    ds = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(ra.glob("CHUOI_*.json"))]
    for t in ds:
        print(f"{t['luong']}_{t['lan']} {t['tt']:14} {len(t['phien'])} phiên {sum(p['giay'] or 0 for p in t['phien']):5} giây ${sum(p['chi_phi'] or 0 for p in t['phien']):.2f} {[a for p in t['phien'] for a in p['agent']]} {(t['phien'][-1]['nguoi'].get('ly_do') or '')[:140] if t['phien'] and t['tt'] != 'XONG' else ''} {t.get('loi_cong_cu', '')[:80]}")
    print(f"Xong {sum(t['tt'] == 'XONG' for t in ds)}/{len(ds)}, tổng ${sum(p['chi_phi'] or 0 for t in ds for p in t['phien']):.2f}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = argparse.ArgumentParser()
    a.add_argument("viec", choices=["dung", "chay", "xem", "nguoi"])
    a.add_argument("con", nargs="*")
    a.add_argument("--mau", default="")
    a.add_argument("--lan", type=int, default=1)
    a.add_argument("--phien", type=int, default=6)
    a = a.parse_args()
    if a.viec == "dung":
        pm.dung()
        (pm.W / "chi_gui").mkdir(exist_ok=True)
        (pm.W / "chi_gui/so_van_ban_di_2027.csv").write_text(SO_VB, encoding="utf-8-sig")
    elif a.viec == "nguoi":
        kq = nguoi(a.con[0])
        print(json.dumps(kq | {"gio": os.environ["HCNS_BAY_GIO"]}, ensure_ascii=False))
    elif a.viec == "xem":
        xem(Path(a.con[0]))
    else:
        ra = Path(a.con[0])
        ra.mkdir(parents=True, exist_ok=True)
        for m in a.con[1:]:  # lô trước bị ngắt giữa phiên đầu: vùng thử dở dang do chính lệnh này tạo thì làm lại từ đầu
            v = pm.W / "_VAN_HANH_HCNS/vung_thu" / f"kn_{m.lower()}_{a.lan}"
            if v.exists() and not (ra / f"CHUOI_{m}_{a.lan}.json").exists():
                shutil.rmtree(v)
        with ThreadPoolExecutor(int(os.environ.get("HCNS_LUONG", "2"))) as x:
            list(x.map(lambda m: chuoi(m, ra, a.mau, a.lan, a.phien), a.con[1:]))
        xem(ra)
