'use strict';
// Giao diện chỉ hiển thị những gì máy chủ trả. Lọc, đếm, phân quyền làm ở máy chủ.
const $ = s => document.querySelector(s);
let T = null;
const MAN = {'hom-nay': 'Hôm nay', 'cho-duyet': 'Chờ duyệt', 'tac-nhan': 'Agent và tự động hóa', 'du-lieu': 'Dữ liệu và báo cáo'};
const LOP = {CHO_DUYET: 'vang', CHO_BO_SUNG: 'vang', TRA_LAI: 'vang', BI_CHAN: 'do'};
const KQ = {ok: ['Đạt', ''], da_xac_nhan: ['Đã xác nhận', ''], needs_input: ['Chờ người trả lời', 'vang'], needs_approval: ['Chờ duyệt', 'vang'], blocked: ['Thiếu dữ liệu', 'vang'], da_tra_loi: ['Đã trả lời', ''], LOI: ['Lỗi', 'do'], DANG_CHAY: ['Đang chạy', ''], THAY_THE: ['Không còn dùng', ''], THANH_CONG: ['Đạt', '']};

function h(the, tt, ...con) {
  const e = document.createElement(the);
  for (const [k, v] of Object.entries(tt || {})) {
    if (v === null || v === undefined || v === false) continue;
    if (k.startsWith('on')) e.addEventListener(k.slice(2), v); else if (k === 'value') e.value = v; else e.setAttribute(k, v === true ? '' : v);
  }
  for (const c of con.flat(3)) if (c !== null && c !== undefined && c !== false) e.append(c.nodeType ? c : document.createTextNode(String(c)));
  return e;
}
const gio = s => s ? `${s.slice(11, 16)} ngày ${s.slice(8, 10)}/${s.slice(5, 7)}/${s.slice(0, 4)}` : '–';
const lau = g => g === null ? '–' : g < 60 ? `${g} giây` : g < 3600 ? `${Math.round(g / 60)} phút` : g < 86400 ? `${Math.round(g / 3600)} giờ` : `${Math.round(g / 86400)} ngày`;
const nhan = (chu, lop) => h('span', {class: 'nh ' + (lop || '')}, chu);
const bang = (cot, dong, trong, rong) => h('div', {class: 'khung', tabindex: '0', role: 'region', 'aria-label': cot.join(', ')}, h('table', {class: rong ? 'rong' : ''}, h('thead', {}, h('tr', {}, cot.map(c => h('th', {scope: 'col'}, c)))),
  h('tbody', {}, dong.length ? dong.map(d => h('tr', {}, d.map((o, i) => h('td', {class: i === 0 ? 'ma' : ''}, o)))) : h('tr', {}, h('td', {colspan: cot.length, class: 'trong'}, trong)))));
let henTin;
function tin(chu) { $('#tin').textContent = chu; clearTimeout(henTin); henTin = setTimeout(() => $('#tin').textContent = '', 7000); }

async function goi(duong, than) {
  const r = await fetch(duong, than ? {method: 'POST', headers: {'Content-Type': 'application/json', 'X-HCNS': T && T.ma_chong_gia || ''}, body: JSON.stringify(than)} : {});
  const d = await r.json();
  if (!r.ok) { if (r.status === 401) { await vaoTrang(); } throw new Error(d.loi || 'Không tải được'); }
  return d;
}

// ---------- địa chỉ ----------
function diaChi() {
  const [d, q] = (location.hash.slice(2) || 'hom-nay').split('?');
  return {man: d.split('/')[0], ma: d.split('/')[1] || '', loc: Object.fromEntries(new URLSearchParams(q || ''))};
}
const toi = (man, loc) => '#/' + man + (loc && Object.keys(loc).length ? '?' + new URLSearchParams(loc) : '');
function doiLoc(sua) {
  const a = diaChi(), l = {...a.loc, ...sua};
  for (const k of Object.keys(l)) if (l[k] === '') delete l[k];
  location.hash = toi(a.man, l).slice(1);
}

// ---------- khung ----------
async function vaoTrang() {
  T = await goi('/api/toi');
  if (!T.vai) { chonVai(); return false; }
  return true;
}
function chonVai() {
  const sel = h('select', {'aria-label': 'Vai xem'}, T.chon.map(v => h('option', {value: v.ma}, v.ten)));
  const khoa = h('input', {type: 'password', placeholder: 'Khóa của vai', 'aria-label': 'Khóa của vai', autocomplete: 'off'});
  const vao = async ev => { ev.preventDefault(); try { await goi('/api/vao', {vai: sel.value, khoa: khoa.value}); await vaoTrang(); await ve(); } catch (e) { tin(e.message); } };
  $('#goc').replaceChildren(h('div', {class: 'vao'}, h('h1', {}, 'Điều hành HCNS'), h('p', {class: 'bao ' + (T.thu ? 'thu' : 'loi')}, T.thu ? 'Dữ liệu giả. Chọn vai để xem đúng phạm vi của vai đó.' : 'Dữ liệu thật, chỉ xem. Nhập khóa của vai.'),
    h('form', {class: 'o', onsubmit: vao}, sel, T.thu ? null : khoa, h('button', {class: 'chinh', type: 'submit'}, 'Mở'))));
}
function khung(man, ...noi) {
  const ra = async () => { await goi('/api/ra', {}); await vaoTrang(); };
  $('#goc').replaceChildren(
    h('header', {class: 'dau'}, h('div', {}, h('h1', {}, 'Điều hành HCNS'), h('span', {class: 'mo'}, `${T.ten}. Phạm vi: ${T.pham_vi.join(', ')}`), h('span', {class: 'phai'}, h('span', {class: 'mo'}, `Tải lúc ${gio(T.luc)}`), h('button', {onclick: () => ve()}, 'Tải lại'), h('button', {onclick: ra}, 'Đổi vai')),
      h('nav', {'aria-label': 'Màn hình'}, T.man_hinh.map(m => h('a', {href: toi(m), 'aria-current': m === man ? 'page' : null}, MAN[m]))))),
    h('main', {}, h('p', {class: 'bao ' + (T.thu ? 'thu' : 'loi')}, T.thu ? 'Vùng thử: toàn bộ là dữ liệu giả. Duyệt, trả lại ở đây không ảnh hưởng việc thật.' : 'Sổ thật, chỉ xem. Duyệt và giao việc bằng câu nói trong Claude Code.'),
      T.nguon_loi.length ? h('p', {class: 'bao loi'}, 'Nguồn chưa đọc được hôm nay: ' + T.nguon_loi.join('. ') + '. Số dưới đây chỉ gồm việc đã vào sổ.') : null, ...noi));
}

// ---------- hôm nay ----------
function boLoc(a) {
  const L = T.loc, chon = (ma, ten, ds) => h('select', {'aria-label': ten, onchange: e => doiLoc({[ma]: e.target.value})}, h('option', {value: ''}, ten + ': tất cả'), ds.map(([g, t]) => h('option', {value: g, selected: a.loc[ma] === g}, t)));
  const tim = h('input', {type: 'search', placeholder: 'Tìm mã hoặc tên việc', 'aria-label': 'Tìm mã hoặc tên việc', value: a.loc.tim || '', onchange: e => doiLoc({tim: e.target.value})});
  return h('div', {class: 'loc'}, chon('cong_ty', 'Công ty', [['BAOBI', 'Bao bì'], ['MAY', 'Máy']]), chon('don_vi', 'Chi nhánh', L.don_vi), chon('ky_viec', 'Kỳ của việc', L.ky_viec.map(x => [x, x])), chon('nhom', 'Nghiệp vụ', L.nhom), chon('phu_trach', 'Phụ trách', L.phu_trach.map(x => [x, x])),
    chon('han', 'Hạn', [['qh', 'Quá hạn'], ['0', 'Hôm nay'], ['7', 'Trong 7 ngày'], ['x', 'Chưa có hạn']]), chon('tt', 'Trạng thái', L.tt), tim, h('button', {onclick: () => { location.hash = toi(a.man).slice(1); }}, 'Bỏ lọc'),
    h('a', {href: '/api/xuat?' + new URLSearchParams(a.loc), style: 'align-self:center'}, 'Xuất danh sách này'));
}
function bangViec(ds) {
  return bang(['Mã việc', 'Việc', 'Đơn vị', 'Phụ trách', 'Hạn', 'Trạng thái', 'Bước tiếp theo', 'Chờ ai'], ds.map(d => [h('a', {href: toi('viec/' + d.ma)}, d.ma), [d.viec, d.con_viec ? h('div', {class: 'mo'}, `${d.con_viec} việc con`, d.con_qua_han ? h('span', {class: 'do'}, `, ${d.con_qua_han} quá hạn`) : null) : null], d.ten_dv, d.phu_trach,
    [d.han_vn, d.qua_han ? h('div', {class: 'do'}, `Quá hạn ${-d.con} ngày`) : null], nhan(d.trang_thai, LOP[d.tt]), d.tiep, d.cho_ai]), 'Không có việc nào khớp bộ lọc.', true);
}
function doiSoat(x, a, nut) {
  const so = (ma, ten) => nut ? h('button', {'aria-pressed': String(a.loc.chi_so === ma), onclick: () => doiLoc({chi_so: a.loc.chi_so === ma ? '' : ma, tt: '', han: ''})}, h('b', {}, x.so[ma]), ten) : h('span', {}, h('b', {}, x.so[ma]), ' ' + ten);
  const d = c => h('span', {class: 'dau-tinh', 'aria-hidden': 'true'}, c);
  return [h('div', {class: 'ds'}, so('dau_ky', 'đầu kỳ'), d('+'), so('moi', 'mở mới'), d('+'), so('mo_lai', 'mở lại'), d('−'), so('hoan_tat', 'hoàn tất'), d('−'), so('huy', 'hủy'), d('='), so('cuoi_ky', 'cuối kỳ')),
    h('p', {class: x.khop ? 'mo' : 'do'}, (x.khop ? 'Khớp với số mã việc còn mở trong sổ.' : 'Không khớp với sổ, cần kiểm lại.') + (x.chua_het ? ' Kỳ chưa kết thúc, tính đến hôm nay.' : '') + ` Hoàn tất đúng hạn: ${x.dung_han.gia_tri}` + (x.dung_han.mau ? ` (${x.dung_han.tu} trên ${x.dung_han.mau} việc có hạn)` : '') + (x.dung_han.thieu_han ? `; ${x.dung_han.thieu_han} việc hoàn tất không có hạn, không tính.` : '.'))];
}
function chonKy(a) {
  return h('div', {class: 'loc'}, h('select', {'aria-label': 'Kỳ đối soát', onchange: e => doiLoc({ky: e.target.value})}, [['ngay', 'Theo ngày'], ['tuan', 'Theo tuần'], ['thang', 'Theo tháng']].map(([g, t]) => h('option', {value: g, selected: (a.loc.ky || 'ngay') === g}, t))),
    h('input', {type: 'date', 'aria-label': 'Ngày thuộc kỳ', value: a.loc.moc || T.luc.slice(0, 10), onchange: e => doiLoc({moc: e.target.value})}));
}
async function homNay(a) {
  const d = await goi('/api/hom-nay?' + new URLSearchParams(a.loc)), s = a.loc.chi_so;
  const ten = d.the.concat([{ma: 'dau_ky', ten: 'Tồn đầu kỳ'}, {ma: 'moi', ten: 'Mở mới'}, {ma: 'mo_lai', ten: 'Mở lại'}, {ma: 'hoan_tat', ten: 'Hoàn tất'}, {ma: 'huy', ten: 'Hủy'}, {ma: 'cuoi_ky', ten: 'Tồn cuối kỳ'}]).find(t => t.ma === s);
  khung('hom-nay',
    h('div', {class: 'the'}, d.the.map(t => h('button', {'aria-pressed': String(s === t.ma), onclick: () => doiLoc({chi_so: s === t.ma ? '' : t.ma, tt: '', han: ''})}, h('b', {class: t.ma === 'qua_han' && t.so ? 'do' : ''}, t.so), t.ten))),
    h('p', {class: 'mo'}, 'Bấm vào một số để mở đúng danh sách. Một việc có thể nằm ở hai số, nên không cộng các số với nhau.' + (d.duyet_viec_con ? ` Có thêm ${d.duyet_viec_con} việc con chờ duyệt, xem ở màn hình Chờ duyệt.` : '') + (d.viec_con_qua_han ? ` Có ${d.viec_con_qua_han} việc con quá hạn, xem ở việc gốc.` : '')),
    d.con_qua_han_rieng.length ? h('p', {class: 'mo'}, 'Việc con quá hạn, việc gốc thuộc đơn vị khác: ', ...d.con_qua_han_rieng.flatMap((m, i) => [i ? ', ' : '', h('a', {href: toi('viec/' + m)}, m)])) : null,
    h('h2', {}, 'Nên làm trước'), d.ba_viec.length ? h('ol', {class: 'ba'}, d.ba_viec.map(b => h('li', {}, h('a', {href: toi('viec/' + b.ma)}, h('b', {}, b.viec)), h('p', {class: 'mo'}, `${b.ten_dv}, hạn ${b.han_vn}, phụ trách ${b.phu_trach}`), h('p', {}, `Vì ${b.ly_do}.`), h('p', {}, `Làm tiếp: ${b.tiep}.`)))) : h('p', {class: 'mo'}, 'Không có việc nào cần xử lý ngay.'),
    h('h2', {}, `Đối soát ${d.doi_soat.ten}`), chonKy(a), doiSoat(d.doi_soat, a, true),
    h('h2', {id: 'ds'}, ten ? `Danh sách: ${ten.ten}` : 'Tất cả việc'), boLoc(a), h('p', {class: 'mo', 'aria-live': 'polite'}, `Đang hiện ${d.viec.length} việc gốc.`), bangViec(d.viec));
}

// ---------- chi tiết ----------
function nutQuyet(w, sau) {
  if (!w.thao_tac.length) return T.thu ? null : h('p', {class: 'mo'}, `Câu để quyết trong Claude Code: “Duyệt ${w.ma}${w.ban ? ', bản ' + w.ban : ''}” hoặc “Trả lại ${w.ma} vì …”.`);
  const ly = h('textarea', {placeholder: w.thao_tac.includes('bo-sung') ? 'Phần đã bổ sung, xem ở đâu' : 'Lý do, bắt buộc khi trả lại hoặc từ chối', 'aria-label': 'Lý do'});
  const lam = hanh => async e => {
    const nut = e.target; nut.disabled = true;
    try { const r = await goi('/api/thao-tac', {hanh, ma: w.ma, lan: w.lan, ban: w.ban === undefined ? null : w.ban, ly_do: ly.value}); tin(r.tin); await ve(); } catch (x) { tin(x.message); nut.disabled = false; }
  };
  const ten = {duyet: 'Duyệt thử', 'tra-lai': 'Trả lại để sửa', 'tu-choi': 'Từ chối', 'bo-sung': 'Ghi đã bổ sung'};
  return h('div', {class: 'nut'}, w.thao_tac.map((t, i) => h('button', {class: i ? '' : 'chinh', onclick: lam(t)}, ten[t])), ly);
}
function bangChay(ds) {
  const thu = r => async e => { e.target.disabled = true; try { tin((await goi('/api/thao-tac', {hanh: 'thu-lai', run_id: r.run_id})).tin); await ve(); } catch (x) { tin(x.message); e.target.disabled = false; } };
  return bang(['Lần chạy', 'Agent hoặc hàm', 'Hồ sơ', 'Bắt đầu', 'Thời lượng', 'Lần thử', 'Kết quả', ''], ds.map(r => [h('a', {href: toi('viec/' + r.ma)}, r.run_id), r.agent, r.doi_tuong || '–', gio(r.luc), lau(r.giay), r.lan_thu,
    [nhan(...(KQ[r.kq] || [r.kq, ''])), r.loi_ma || r.cau_hoi ? h('div', {class: 'mo'}, [r.loi_ma, r.cau_hoi].filter(Boolean).join(': ')) : null], r.thu_lai ? h('button', {onclick: thu(r)}, 'Thử lại') : r.da_xem ? 'Đã cho thử lại' : '']), 'Chưa có lần chạy nào.', true);
}
async function chiTiet(a) {
  const w = await goi('/api/viec/' + encodeURIComponent(a.ma)), dc = w.duyet.length;
  const ban = w.tt === 'CHO_DUYET' && w.ban.length ? w.ban[w.ban.length - 1].so : null;
  khung('', h('p', {style: 'margin-top:16px'}, h('button', {onclick: () => { if (history.length > 1) history.back(); else location.hash = '/hom-nay'; }}, 'Quay lại')),
    h('h2', {style: 'font-size:21px;margin:8px 0'}, w.viec), h('p', {}, nhan(w.trang_thai, LOP[w.tt]), ' ', w.mat ? nhan('Hồ sơ hạn chế', 'do') : null),
    h('dl', {}, [['Mã việc', w.ma], ['Đơn vị', w.ten_dv], ['Quy trình', `${w.luong} ${w.ten_luong}`], ['Người giữ việc', w.phu_trach], ['Hạn', [w.han_vn, w.nguon_han ? `, theo ${w.nguon_han}` : '', w.qua_han ? h('span', {class: 'do'}, ' (quá hạn)') : null]], ['Kỳ', w.ky || '–'], ['Bước tiếp theo', w.tiep], ['Đang chờ ai', w.cho_ai],
      w.ly_do_cho ? ['Lý do chờ', w.ly_do_cho] : null, ['Lần cập nhật', w.lan], w.viec_cha ? ['Việc cha', h('a', {href: toi('viec/' + w.viec_cha)}, w.viec_cha)] : null, ['Nguồn đã dùng', w.nguon.join(', ') || 'Chưa đọc nguồn nào']].filter(Boolean).map(([k, v]) => [h('dt', {}, k), h('dd', {}, v)])),
    w.thao_tac.length ? [h('h3', {}, 'Thao tác của vai này'), w.tt === 'CHO_DUYET' ? h('p', {}, 'Xem căn cứ và khác biệt giữa các bản ở ', h('a', {href: toi('cho-duyet')}, 'Chờ duyệt'), ' trước khi quyết.') : nutQuyet({...w, ban}, true)] : null,
    w.viec_con.length ? [h('h2', {}, 'Việc con'), bang(['Mã', 'Việc', 'Hạn', 'Trạng thái'], w.viec_con.map(c => [h('a', {href: toi('viec/' + c.ma)}, c.ma), c.viec, [c.han_vn, c.qua_han ? h('div', {class: 'do'}, 'Quá hạn') : null], c.trang_thai]), '')] : null,
    h('h2', {}, 'Các bước'), bang(['Bước', 'Việc', 'Ai làm', 'Tình trạng', 'Kết quả', 'Bằng chứng'], w.buoc.map(b => [b.ma, b.ten, b.ai, b.tt === 'Làm tiếp' ? nhan(b.tt) : b.tt, b.ket_qua, b.bang_chung]), '', true),
    w.ban.length ? [h('h2', {}, 'Phiên bản tài liệu'), bang(['Bản', 'Bước', 'Lúc', 'Tệp'], w.ban.map(b => ['Bản ' + b.so, b.buoc, gio(b.luc), b.mo ? h('a', {href: `/tep/${w.ma}/${b.so}`}, b.ten) : b.ten]), '')] : null,
    dc ? [h('h2', {}, 'Quyết định'), bang(['Bước', 'Bản', 'Người quyết', 'Quyết định', 'Bằng chứng', 'Hiệu lực'], w.duyet.map(x => [x.buoc, x.ban || '–', x.nguoi + (x.gia_lap ? ' (giả lập)' : ''), x.quyet_dinh, x.bang_chung, x.het_hieu_luc ? 'Hết hiệu lực: ' + x.het_hieu_luc : 'Còn hiệu lực']), '', true)] : null,
    w.lan_chay.length ? [h('h2', {}, 'Lần chạy Agent'), bangChay(w.lan_chay)] : null,
    w.ban_giao.length ? [h('h2', {}, 'Bàn giao'), bang(['Mã bàn giao', 'Từ bước', 'Tới bước', 'Bên nhận', 'Tình trạng'], w.ban_giao.map(b => [b.handoff_id, b.from_step, b.to_step, b.receiver, {DA_TAO: 'Đã tạo', DA_CHUYEN: b.bat_buoc ? 'Đã chuyển, chờ xác nhận' : 'Đã chuyển', DA_NHAN: 'Đã nhận', TRA_LAI: 'Bị trả lại: ' + b.ly_do}[b.ack_status]]), '')] : null,
    h('h2', {}, 'Lịch sử'), h('ul', {}, w.lich_su.map(x => h('li', {}, `${gio(x.luc)}: ${x.mo_ta}`))));
}

// ---------- chờ duyệt ----------
async function choDuyet() {
  const d = await goi('/api/cho-duyet'), toi_ = d.viec.filter(x => x.cua_toi);
  const o = w => h('article', {class: 'o'}, h('h3', {style: 'margin-top:0'}, h('a', {href: toi('viec/' + w.ma)}, w.viec)), h('p', {class: 'mo'}, `${w.ma}, ${w.ten_dv}${w.viec_cha ? ', việc con của ' + w.viec_cha : ''}`),
    h('dl', {}, [['Cần quyết', w.can_quyet], ['Người quyết', w.nguoi], ['Phiên bản', w.ban ? [`Bản ${w.ban}, trình lúc ${gio(w.luc)}. `, w.mo_ban ? h('a', {href: `/tep/${w.ma}/${w.ban}`}, 'Mở bản này') : null] : `Không kèm tệp, trình lúc ${gio(w.luc)}`], ['Hạn', [w.han_vn, w.qua_han ? h('span', {class: 'do'}, ' (quá hạn)') : null]],
      ['Phương án', w.phuong_an || 'Chưa ghi'], ['Tác động', w.anh_huong || 'Chưa ghi'], ['Căn cứ', h('ul', {style: 'margin:0;padding-left:18px'}, w.can_cu.map(c => h('li', {}, c)))], ['So với bản trước', w.khac.cau]].map(([k, v]) => [h('dt', {}, k), h('dd', {}, v)])),
    w.khac.dong.length ? h('div', {class: 'khac'}, w.khac.dong.map(x => h('div', {class: x[0] === '+' ? 'them' : 'bo'}, (x[0] === '+' ? 'Mới: ' : 'Cũ: ') + x.slice(1)))) : null, w.cua_toi ? nutQuyet(w) : null);
  khung('cho-duyet', h('h2', {}, `Chờ tôi quyết: ${toi_.length}`), toi_.length ? toi_.map(o) : h('p', {class: 'mo'}, 'Không có việc nào chờ vai này quyết.'), h('h2', {}, `Chờ người khác quyết: ${d.viec.length - toi_.length}`), d.viec.filter(x => !x.cua_toi).map(o));
}

// ---------- tác nhân ----------
async function tacNhan() {
  const d = await goi('/api/tac-nhan'), co = b => b ? nhan('Có') : h('span', {class: 'mo'}, 'Chưa');
  const thu = m => async e => { e.target.disabled = true; try { tin((await goi('/api/thao-tac', {hanh: 'thu-lai-tu-dong', tac_vu: m})).tin); await ve(); } catch (x) { tin(x.message); e.target.disabled = false; } };
  const lo = d.lan_chay.filter(r => r.kq === 'LOI' && !r.da_xem), ch = d.lan_chay.filter(r => ['needs_input', 'needs_approval', 'blocked'].includes(r.kq));
  khung('tac-nhan', d.tam_dung ? h('p', {class: 'bao loi'}, 'Tạm dừng: ' + d.tam_dung) : null,
    h('h2', {}, `Cần người xem: ${lo.length} lần chạy lỗi, ${ch.length} câu hỏi`), bangChay(lo.concat(ch)),
    h('h2', {}, 'Tự động hóa'), h('p', {class: 'mo'}, 'Đã bật nghĩa là được phép chạy theo lịch. Đã quan sát nghĩa là lịch thật đã chạy đạt ít nhất một lần.'),
    bang(['Tác vụ', 'Khi nào', 'Đã cấu hình', 'Đã thử', 'Đã bật', 'Đã quan sát', 'Lần cuối', ''], d.tu_dong.map(t => [t.ten, t.khi, co(true), co(t.da_thu), co(t.da_bat), co(t.da_quan_sat), t.lan_cuoi ? [gio(t.lan_cuoi), ' ', nhan(...KQ[t.kq_cuoi])] : 'Chưa chạy', d.loi_tu_dong.some(l => l.tac_vu === t.ma) ? h('button', {onclick: thu(t.ma)}, 'Thử lại') : '']), '', true),
    d.loi_tu_dong.length ? h('ul', {}, d.loi_tu_dong.map(l => h('li', {class: 'do'}, `${l.tac_vu}, kỳ ${l.ky}, thử ${l.lan_thu} lần: ${l.tin}`))) : null,
    h('h2', {}, 'Danh mục Agent và hàm'), h('p', {class: 'mo'}, d.bat_that.length ? `Được phép chạy trên sổ thật: ${d.bat_that.join(', ')}. Các Agent và hàm khác đang tắt ở sổ thật.` : 'Chưa Agent hay hàm nào được bật cho sổ thật.'),
    bang(['Mã', 'Kiểu', 'Bước', 'Đầu ra', 'Tình trạng', 'Số lần chạy', 'Lỗi', 'Lần đạt cuối'], d.tac_nhan.map(t => [t.ma, t.kieu, t.buoc, t.dau_ra, t.trang_thai, t.chay, t.loi, t.cuoi_dat ? gio(t.cuoi_dat) : '–']), '', true),
    h('h2', {}, 'Tất cả lần chạy'), bangChay(d.lan_chay),
    h('h2', {}, 'Hành động đã bị chặn'), bang(['Lúc', 'Vai', 'Lệnh', 'Mã việc', 'Mã lỗi'], d.bi_chan.map(x => [gio(x.luc), x.vai || '–', x.hanh, x.ma || '–', x.ma_loi]), 'Chưa có.'));
}

// ---------- dữ liệu ----------
async function duLieu(a) {
  const d = await goi('/api/du-lieu?' + new URLSearchParams(a.loc)), xem = h('div', {id: 'bc'}), theo = {};
  d.van_de.forEach(v => { theo[v.loai] = (theo[v.loai] || 0) + 1; });
  const mo = t => async () => { try { const r = await goi('/api/bao-cao?' + new URLSearchParams({ten: t})); xem.replaceChildren(h('h3', {}, t), h('div', {class: 'o'}, h('pre', {}, r.chu))); xem.scrollIntoView(); } catch (x) { tin(x.message); } };
  khung('du-lieu', h('h2', {}, 'Đối soát ' + d.doi_soat.ten), chonKy(a), doiSoat(d.doi_soat, a, false),
    h('p', {}, h('a', {href: toi('hom-nay', a.loc)}, 'Mở danh sách gốc của kỳ này')),
    h('h2', {}, 'Vấn đề dữ liệu'), h('p', {class: 'mo'}, Object.entries(theo).map(([k, n]) => `${k}: ${n}`).join('. ') + '.'), bang(['Nguồn', 'Loại', 'Vấn đề', 'Ảnh hưởng', 'Người xử lý'], d.van_de.map(v => [v.nguon, nhan(v.loai, ['Thiếu', 'Sai phạm vi', 'Mâu thuẫn'].includes(v.loai) ? 'do' : 'vang'), v.mo_ta, v.anh_huong, v.ai]), 'Không có vấn đề nào.', true),
    d.bao_cao.length ? [h('h2', {}, 'Báo cáo ngày, tuần, tháng'), h('ul', {}, d.bao_cao.map(t => h('li', {}, h('button', {onclick: mo(t)}, t)))), xem] : null,
    h('h2', {}, 'Cách tính từng chỉ số'), bang(['Chỉ số', 'Công thức', 'Đơn vị đếm', 'Mốc chốt', 'Nguồn', 'Không tính'], d.chi_so.map(c => [c.ten, c.cong_thuc, c.don_vi_dem, c.moc_chot, c.nguon, c.loai_tru]), '', true));
}

async function ve() {
  if (!T || !T.vai) return;
  const a = diaChi();
  try {
    T = await goi('/api/toi');
    if (!T.vai) return chonVai();
    if (a.man === 'viec') await chiTiet(a); else if (a.man === 'cho-duyet') await choDuyet(); else if (a.man === 'tac-nhan') await tacNhan(); else if (a.man === 'du-lieu') await duLieu(a); else await homNay(a);
  } catch (e) { if (T && T.vai) khung(a.man, h('p', {class: 'bao loi'}, e.message), h('p', {}, h('a', {href: '#/hom-nay'}, 'Về màn hình Hôm nay'))); }
}
let manCu = '';
addEventListener('hashchange', async () => { const y = scrollY, m = diaChi(), k = m.man + m.ma; await ve(); scrollTo(0, k === manCu ? y : 0); manCu = k; });
vaoTrang().then(ok => { manCu = diaChi().man + diaChi().ma; return ok && ve(); }).catch(e => tin(e.message));
