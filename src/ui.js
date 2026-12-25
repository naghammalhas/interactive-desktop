import { T, W } from './text.js'; import { svg, kindOf } from './icons.js';
const el = (c, h, p) => { const e = document.createElement('div'); if (c) e.className = c; if (h != null) e.innerHTML = h; p?.append(e); return e; };
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
export function makeUI(app) {
  const root = document.getElementById('ui'), t = () => T[app.set.lang]; const U = { root }; let icons = [], wire, page = 0, open = null, cfg = {};
  const strip = el('strip', '', root), wireBox = el('wire', '', root), paper = el('paper', '', root), pill = el('pill', '', root), veil = el('sheet', '', root), all = el('all', '', root), clock = el('clock', '', root), toast = el('toast', '', root), bubbles = el('bubs', '', root);
  // ---- small icons -------------------------------------------------------------------------------
  function tile(i, more) { const e = el('ic' + (more ? ' more' : ''), `<i>${svg(more ? 'more' : kindOf(i))}</i><b>${esc(more ? t().all : i.name)}</b>`, null); e.dataset.act = more ? 'all' : 'open'; if (i) e.dataset.id = i.id; e.title = i ? i.name : ''; return e; }
  U.layoutIcons = () => {
    strip.innerHTML = ''; wireBox.innerHTML = ''; icons = []; if (!cfg.icons) return; const n = cfg.icons.n, its = app.items, more = its.length > n, list = its.slice(0, more ? n - 1 : n); const N = list.length + (more ? 1 : 0); if (!N) return;
    const f = cfg.icons.at; const total = Math.max(N, cfg.icons.min || 0);
    for (let k = 0; k < N; k++) { const e = tile(list[k], k >= list.length); strip.append(e); const p = f(total === 1 ? .5 : (k + (total - N) / 2) / (total - 1), innerWidth, innerHeight, k); e.style.setProperty('--hue', k); icons.push({ e, x: p.x, y: p.y, r: p.r || 0, a: 0, v: 0, s: 1 }); }
    if (cfg.icons.wire) { let d = ''; if (cfg.icons.wire === 'line') icons.forEach((i, k) => { d += (k ? 'L' : 'M') + i.x.toFixed(1) + ' ' + (i.y + 17).toFixed(1); }); else for (let k = 0; k <= 60; k++) { const u = -.045 + k / 60 * 1.09, p = f(u, innerWidth, innerHeight, u * (total - 1)); d += (k ? 'L' : 'M') + p.x.toFixed(1) + ' ' + p.y.toFixed(1); } wireBox.innerHTML = `<svg width="${innerWidth}" height="${innerHeight}"><path d="${d}" class="w2"/><path d="${d}" class="w1"/></svg>`; }
  };
  U.swing = dt => { // tiles hang from a line: the pointer passing by makes them swing a little
    const k = cfg.icons?.swing ?? 0; for (const i of icons) { if (k) { const dx = i.x - app.px, dy = i.y + 20 - app.py, d = Math.hypot(dx, dy); if (d < 90) i.v += app.pvx * .00045 * (1 - d / 90) * k; i.v += (-i.a * 60 - i.v * 3.2 + Math.sin(app.t * 1.1 + i.x * .013) * .35 * k + app.beat * (i.x % 2 ? 1 : -1) * .5) * dt; i.a += i.v * dt; } const h = i.e.classList.contains('hv') ? 1.16 : 1; i.s += (h - i.s) * Math.min(1, dt * 14); i.e.style.transform = `translate(${i.x.toFixed(1)}px,${i.y.toFixed(1)}px) rotate(${(i.r + i.a * 18).toFixed(2)}deg) scale(${i.s.toFixed(3)})`; }
  };
  function showAll(on) { all.classList.toggle('on', on); if (!on) return; all.dir = t().dir; const per = 32, pages = Math.ceil(app.items.length / per); page = Math.min(page, pages - 1); all.innerHTML = `<h3>${t().all}<span class="x" data-act="allx">${svg('x')}</span></h3>`; const g = el('grid', '', all); app.items.slice(page * per, page * per + per).forEach(i => g.append(tile(i))); if (pages > 1) { const d = el('dots', '', all); for (let k = 0; k < pages; k++) { const b = el('dot' + (k === page ? ' on' : ''), String(k + 1), d); b.dataset.act = 'page'; b.dataset.n = k; } } }
  // ---- little papers: tasks, timer, note ------------------------------------------------------------
  const M = app.mine; let left = 25 * 60, len = 25, run = false, tick = 0;
  const mm = s => String(Math.floor(s / 60)).padStart(2, '0') + ':' + String(s % 60).padStart(2, '0');
  function draw() {
    paper.dir = t().dir; const tabs = ['tasks', 'timer', 'notes'].filter(k => app.set.tools?.[k] !== false); if (!tabs.length) { paper.style.display = 'none'; return; } paper.style.display = '';
    const p = cfg.paper || {}; paper.style.cssText = (p.css || 'right:26px;top:26px;') + (t().dir === 'rtl' ? '' : ''); paper.className = 'paper' + (open ? ' open' : '') + (/^\s*left/.test(p.css || '') ? ' atl' : '');
    let h = `<div class="tabs">${tabs.map(k => `<span class="tab${open === k ? ' on' : ''}" data-act="tab" data-k="${k}" title="${t()[k]}">${svg({ tasks: 'tasks', timer: 'timer', notes: 'note' }[k])}${k === 'timer' && run ? `<em>${mm(left)}</em>` : k === 'tasks' && !open && M.tasks.some(x => !x.d) ? `<em>${M.tasks.filter(x => !x.d).length}</em>` : ''}</span>`).join('')}</div>`;
    if (open === 'tasks') h += `<div class="body"><h3>${t().tasks}</h3>${M.tasks.length ? '<ul>' + M.tasks.slice(-7).map(k => { const i = M.tasks.indexOf(k); return `<li class="${k.d ? 'd' : ''}"><span class="ck" data-act="ck" data-i="${i}"></span><span class="tx" data-act="ck" data-i="${i}">${esc(k.t)}</span><span class="rm" data-act="rm" data-i="${i}">${svg('x')}</span></li>`; }).join('') + '</ul>' : `<p class="em">${t().empty}</p>`}<div class="in" data-act="addtask">${t().addTask}</div></div>`;
    if (open === 'timer') h += `<div class="body c"><div class="big">${mm(left)}</div><div class="row">${[5, 15, 25, 50].map(k => `<span class="chip${k === len ? ' on' : ''}" data-act="len" data-n="${k}">${k}</span>`).join('')}</div><div class="row"><span class="btn" data-act="run">${run ? t().pause : t().start}</span><span class="btn q" data-act="rst">${t().reset}</span></div></div>`;
    if (open === 'notes') h += `<div class="body"><h3>${t().notes}</h3><div class="in multi" data-act="note">${M.note ? esc(M.note).replace(/\n/g, '<br>') : t().note}</div></div>`;
    paper.innerHTML = h;
  }
  const keep = () => { app.save(); draw(); };
  setInterval(() => { if (!run) return; const n = Date.now(); left = Math.max(0, Math.round((tick - n) / 1000)); if (left <= 0) { run = false; left = len * 60; U.say(t().done, 9000); app.world?.party?.(); } if (!app.paused) { const b = paper.querySelector('.big'), e = paper.querySelector('.tab em'); if (b && run) b.textContent = mm(left); else draw(); } }, 1000);
  U.say = (s, ms = 4000) => { toast.textContent = s; toast.dir = t().dir; toast.classList.add('on'); clearTimeout(U._t); U._t = setTimeout(() => toast.classList.remove('on'), ms); };
  // ---- clock ---------------------------------------------------------------------------------------
  U.time = () => { const d = new Date(), h = d.getHours(); const hh = app.set.clock24 ? String(h).padStart(2, '0') : String(h % 12 || 12); return [hh + ':' + String(d.getMinutes()).padStart(2, '0'), d.toLocaleDateString(app.set.lang === 'ar' ? 'ar-PS-u-nu-latn' : 'en-GB', { weekday: 'long', day: 'numeric', month: 'long' })]; };
  let lastC = ''; U.clock = force => { const [a, b] = U.time(); if (a + b + app.set.lang === lastC && !force) return; lastC = a + b + app.set.lang; clock.dir = t().dir; clock.style.display = app.set.tools?.clock === false || cfg.clock === null ? 'none' : ''; clock.style.cssText = (cfg.clock?.css || '') + (app.set.tools?.clock === false || cfg.clock === null ? ';display:none' : ''); clock.innerHTML = `<div class="hm">${a}</div><div class="dt">${b}</div>`; app.world?.minute?.(a, b); };
  U.clockEl = clock;
  // ---- chooser ----------------------------------------------------------------------------------------
  function sheet(on) {
    veil.classList.toggle('on', on); if (!on) return; const L = app.set.lang; veil.dir = t().dir; const tm = ['real', 'morning', 'noon', 'golden', 'dusk', 'night'];
    veil.innerHTML = `<div class="box"><span class="x" data-act="sheetx">${svg('x')}</span><h2>${t().worlds}</h2><div class="cards n${app.worlds.length}">${app.worlds.map(w => `<div class="card${w === app.set.world ? ' on' : ''}" data-act="world" data-w="${w}"><img src="thumbs/${w}.webp" alt=""><strong>${W[w][L][0]}</strong><small>${W[w][L][1]}</small></div>`).join('')}</div>
    <div class="opts"><div><label>${t().time}</label>${tm.map(k => `<span class="chip${(app.set.time || 'real') === k ? ' on' : ''}" data-act="time" data-k="${k}">${t()[k]}</span>`).join('')}</div>${app.worlds.includes('toys') ? `<div><label>${t().look}</label>${['toy', 'pixel', 'flat'].map(k => `<span class="chip${app.set.look === k ? ' on' : ''}" data-act="look" data-k="${k}">${t()[k]}</span>`).join('')}</div>` : ''}
    <div><span class="chip${app.set.sound !== false ? ' on' : ''}" data-act="sound">${t().sound}</span><span class="chip${app.winIcons ? ' on' : ''}" data-act="win">${t().winIcons}</span><span class="chip" data-act="lang">${t().lang}</span><span class="chip stop" data-act="stop">${svg('power')}${t().stop}</span></div></div></div>`;
  }
  U.sheet = sheet;
  function drawPill() { pill.dir = t().dir; pill.style.cssText = cfg.pill?.css || 'left:50%;bottom:calc(var(--bar) + 10px);transform:translateX(-50%)'; pill.innerHTML = `<span data-act="sheet">${svg('worlds')}${t().change}</span><span data-act="win" class="${app.winIcons ? 'on' : ''}">${svg('pc')}${app.winIcons ? t().world : t().winIcons}</span><span data-act="stop" class="stop">${svg('power')}${t().stop}</span>`; }
  // ---- everything clickable --------------------------------------------------------------------------
  U.act = e => {
    const a = e.dataset.act, i = +e.dataset.i; if (a !== 'all' && a !== 'allx' && a !== 'open' && a !== 'page') showAll(false);
    ({ open() { app.send({ t: 'open', id: e.dataset.id }); e.classList.add('go'); setTimeout(() => e.classList.remove('go'), 600); showAll(false); }, all() { showAll(!all.classList.contains('on')); }, allx() { showAll(false); }, page() { page = +e.dataset.n; showAll(true); },
      tab() { open = open === e.dataset.k ? null : e.dataset.k; draw(); }, ck() { M.tasks[i].d = !M.tasks[i].d; if (M.tasks[i].d) app.world?.party?.(e); keep(); }, rm() { M.tasks.splice(i, 1); keep(); },
      addtask() { app.type(e, '', false, s => { s = s.trim(); if (s) { M.tasks.push({ t: s, d: false }); keep(); } }); }, note() { app.type(e, M.note || '', true, s => { M.note = s; keep(); }); },
      len() { len = +e.dataset.n; left = len * 60; run = false; draw(); }, run() { run = !run; tick = Date.now() + left * 1000; draw(); }, rst() { run = false; left = len * 60; draw(); },
      sheet() { sheet(!veil.classList.contains('on')); }, sheetx() { sheet(false); }, world() { sheet(false); app.go(e.dataset.w); }, time() { app.put('time', e.dataset.k); sheet(true); }, look() { app.put('look', e.dataset.k); sheet(false); if (app.set.world !== 'toys') app.go('toys'); else app.go('toys', true); },
      sound() { app.put('sound', app.set.sound === false); sheet(true); }, win() { app.send({ t: 'icons', on: !app.winIcons }); if (!app.host) app.onIcons(!app.winIcons); }, lang() { app.put('lang', app.set.lang === 'ar' ? 'en' : 'ar'); U.refresh(); sheet(true); }, stop() { app.send({ t: 'stop' }); } }[a] || (() => { }))();
  };
  U.near = (x, y) => { const b = pill.getBoundingClientRect(); pill.classList.toggle('near', x > b.left - 150 && x < b.right + 150 && y > b.top - 120 || veil.classList.contains('on')); };
  U.close = () => { let r = all.classList.contains('on') || veil.classList.contains('on'); showAll(false); sheet(false); if (open) { open = null; draw(); r = true; } return r; };
  U.config = c => { cfg = c; document.body.dataset.world = c.name; U.refresh(); };
  U.refresh = () => { document.documentElement.lang = app.set.lang; document.body.classList.toggle('winicons', !!app.winIcons); U.layoutIcons(); draw(); drawPill(); U.clock(true); };
  /** speech bubble that follows a point: returns {move,remove} */
  U.bubble = (text, cls = '') => { const b = el('bub ' + cls, '', bubbles); b.dir = t().dir; b.textContent = text; requestAnimationFrame(() => b.classList.add('on')); return { e: b, move(x, y) { const w = b.offsetWidth / 2 + 8; b.style.transform = `translate(${Math.max(w, Math.min(innerWidth - w, x)).toFixed(1)}px,${Math.max(46, y).toFixed(1)}px) translate(-50%,-100%)`; }, remove() { b.classList.remove('on'); setTimeout(() => b.remove(), 350); } }; };
  /** places an element flat on a surface in the scene (four screen corners: tl,tr,br,bl) */
  U.pin = (e, w, h, q) => { const s = [[0, 0], [w, 0], [w, h], [0, h]], A = [], B = []; for (let i = 0; i < 4; i++) { const [x, y] = s[i], { x: u, y: v } = q[i]; A.push([x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]); B.push(u, v); } for (let i = 0; i < 8; i++) { let m = i; for (let r = i + 1; r < 8; r++) if (Math.abs(A[r][i]) > Math.abs(A[m][i])) m = r;[A[i], A[m]] = [A[m], A[i]];[B[i], B[m]] = [B[m], B[i]]; for (let r = i + 1; r < 8; r++) { const f = A[r][i] / A[i][i]; for (let c = i; c < 8; c++) A[r][c] -= f * A[i][c]; B[r] -= f * B[i]; } } const X = Array(8); for (let i = 7; i >= 0; i--) { let z = B[i]; for (let c = i + 1; c < 8; c++) z -= A[i][c] * X[c]; X[i] = z / A[i][i]; } e.style.width = w + 'px'; e.style.height = h + 'px'; e.style.transformOrigin = '0 0'; e.style.transform = `matrix3d(${[X[0], X[3], 0, X[6], X[1], X[4], 0, X[7], 0, 0, 1, 0, X[2], X[5], 0, 1].map(n => n.toFixed(7)).join(',')})`; };
  return U;
}
