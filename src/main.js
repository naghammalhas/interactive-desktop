import * as THREE from 'three'; import { COMMON } from './glsl.js'; import { palette, sunElevation, moonPhase } from './day.js'; import { makeUI } from './ui.js'; import { DEMO } from './icons.js'; import { REG } from './registry.js'; import { makeMusic } from './music.js'; import { makeRadio } from './radio.js';
// every 3D thing goes through the same film response as the painted plates, so they belong together
THREE.ShaderChunk.tonemapping_pars_fragment = THREE.ShaderChunk.tonemapping_pars_fragment.replace(/vec3 CustomToneMapping\(\s*vec3 color\s*\)\s*\{\s*return color;\s*\}/, 'vec3 CustomToneMapping(vec3 x){x=max(x,0.)*toneMappingExposure*.92;return clamp(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0.,1.);}');
const host = window.chrome?.webview, q = new URLSearchParams(location.search);
const app = window.__app = { host: !!host, set: { world: 'hara', look: 'toy', lang: 'ar', time: 'real', sound: true, tools: { clock: true, tasks: true, timer: true, notes: true } }, mine: { tasks: [], note: '', toys: {}, diary: {} }, items: [], worlds: Object.keys(REG), t: 0, px: innerWidth / 2, py: innerHeight / 2, pvx: 0, pvy: 0, sm: { x: .5, y: .5 }, idle: 99, over: false, audio: { l: 0, m: 0, h: 0 }, raw: { l: 0, m: 0, h: 0 }, beat: 0, paused: false, battery: false, winIcons: false, moon: moonPhase(new Date()), THREE };
const r = app.r = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'low-power', alpha: false }); r.toneMapping = THREE.CustomToneMapping; r.autoClear = false; r.info.autoReset = true; document.getElementById('gl').append(r.domElement);
app.send = m => { if (host) host.postMessage(m); else console.log('host<-', JSON.stringify(m)); };
app.put = (k, v) => { app.set[k] = v; app.send({ t: 'set', key: k, value: v }); };
app.save = () => app.send({ t: 'save', mine: app.mine });
const FIX = { morning: [7.4, 1], noon: [11.6, 1], golden: [15.35, 0], dusk: [16.55, 0], night: [21, 0] };
app.day = () => { const d = new Date(), f = FIX[q.get('time') || app.set.time], h = f ? f[0] : d.getHours() + d.getMinutes() / 60; return palette(f && app.set.time === 'night' ? -14 : sunElevation(f ? new Date(d.getFullYear(), 11, 20) : d, h), f ? f[1] : h < 12); };
app.radio = makeRadio(app); app.music = makeMusic(app); const ui = app.ui = makeUI(app);
function size() { const d = Math.min(devicePixelRatio, 1920 / innerWidth) * (app.world?.scale || 1); r.setPixelRatio(d); r.setSize(innerWidth, innerHeight); app.world?.resize?.(); }
addEventListener('resize', () => { size(); ui.refresh(); });
// ---- worlds ---------------------------------------------------------------------------------------------
let busy = false; const black = document.getElementById('black');
app.go = async (n, again) => {
  if (busy || (!again && app.world?.name === n)) return; if (!REG[n]) n = app.worlds[0]; busy = true; black.classList.add('on'); await new Promise(o => setTimeout(o, app.world ? 420 : 0));
  try { const old = app.world; app.world = null; ui.config({ name: n, clock: null }); old?.dispose?.(); r.renderLists.dispose(); const w = await REG[n](app); w.name = n; app.world = w; if (app.set.world !== n) app.put('world', n); size(); ui.config({ ...w.ui, name: n }); app.pal = app.target = app.day(); w.update(0.001, app.t); w.draw ? w.draw(r) : (r.clear(), r.render(w.scene, w.cam)); }
  catch (e) { app.send({ t: 'log', s: n + ' ' + (e.stack || e) }); console.error(e); window.__err = String(e.stack || e); if (n !== app.worlds[0]) { busy = false; return app.go(app.worlds[0]); } }
  busy = false; requestAnimationFrame(() => black.classList.remove('on')); app.ready = true;
};
// ---- pointer: from the host when behind the icons, from the page in a normal browser -----------------------
let hv = null, down = null; const sig = e => JSON.stringify(e.dataset); // a paper may be redrawn between press and release
function pointer(k, x, y, w) {
  if (k === 'l') { app.over = false; if (hv) { hv.classList.remove('hv'); hv = null; } app.world?.leave?.(); return; }
  if (k === 'm' || k === 'd') { app.pvx = app.pvx * .5 + (x - app.px) * 30 * .5; app.pvy = app.pvy * .5 + (y - app.py) * 30 * .5; app.px = x; app.py = y; app.idle = 0; app.over = true; }
  const e = document.elementFromPoint(x, y)?.closest('[data-act],.stopit'); if (k === 'm') { if (e !== hv) { hv?.classList.remove('hv'); hv = e; e?.classList.add('hv'); } ui.near(x, y); app.overUI = !!e || !!document.elementFromPoint(x, y)?.closest('.solid,.sheet.on,.paper.open,.all.on,.leaf.on,.book.on'); if (app.world?.move) app.world.move(x, y, !!down, app.overUI); }
  if (k === 'd') { down = { e, x, y, t: performance.now() }; if (!e && !document.elementFromPoint(x, y)?.closest('.box,.paper.open,.all.on,.leaf.on,.book.on')) { if (ui.close()) down.ate = true; else if (!app.winIcons) app.world?.down?.(x, y); } }
  if (k === 'u') { const d = down; down = null; if (d?.e && d.e === e && e.dataset.act) ui.act(e); else if (d?.e && e && sig(d.e) === sig(e) && e.dataset.act) ui.act(e); else if (d && !d.e) app.world?.up?.(x, y, Math.hypot(x - d.x, y - d.y)); }
  if (k === 'w') { const q = document.elementFromPoint(x, y)?.closest('.scr'); if (q) q.scrollTop -= Math.sign(w) * 70; else if (!e) app.world?.wheel?.(w); }
}
app.pointer = pointer;
if (!host) { for (const [n, k] of [['pointermove', 'm'], ['pointerdown', 'd'], ['pointerup', 'u']]) addEventListener(n, e => { if (e.target.closest?.('.tbox')) return; pointer(k, e.clientX, e.clientY); }); document.addEventListener('pointerleave', () => pointer('l')); }
// ---- typing --------------------------------------------------------------------------------------------------
const wait = {}; app.type = (e, value, multi, cb) => {
  const b = e.getBoundingClientRect(), c = getComputedStyle(document.body); const back = c.getPropertyValue('--type-bg').trim() || '#fff8e8', fore = c.getPropertyValue('--type-fg').trim() || '#3a2a1c', id = 'k' + Date.now();
  if (host) { wait[id] = cb; app.send({ t: 'type', id, x: b.x, y: b.y, w: b.width, h: b.height, vw: innerWidth, value, multi, back, fore, size: 13 }); return; }
  const x = document.createElement(multi ? 'textarea' : 'input'); x.className = 'tbox'; x.value = value; x.style.cssText = `position:fixed;left:${b.x}px;top:${b.y}px;width:${b.width}px;height:${b.height}px;background:${back};color:${fore}`; document.body.append(x); x.focus(); let f = 0; const end = ok => { if (f++) return; if (ok) cb(x.value); x.remove(); }; x.onblur = () => end(true); x.onkeydown = v => { if (v.key === 'Enter' && !multi) end(true); if (v.key === 'Escape') end(false); };
};
app.onIcons = on => { app.winIcons = on; ui.refresh(); };
host?.addEventListener('message', ({ data: m }) => {
  if (m.t === 'mouse') pointer(m.k, m.x * innerWidth, m.y * innerHeight, m.w); else if (m.t === 'audio') { app.raw = m; app.heard = 0; } else if (m.t === 'pause') { app.paused = m.on; app.world?.pause?.(m.on); if (!m.on) { last = 0; requestAnimationFrame(loop); } }
  else if (m.t === 'init') { Object.assign(app.set, m.settings || {}); if (m.mine) { app.mine.tasks = m.mine.tasks || []; app.mine.note = m.mine.note || ''; app.mine.toys = m.mine.toys || {}; app.mine.diary = m.mine.diary || {}; app.mine.lock = m.mine.lock; } start(); } else if (m.t === 'songs') app.radio.songs(m.items); else if (m.t === 'items') { app.items = m.items; ui.layoutIcons(); } else if (m.t === 'icons') app.onIcons(m.on); else if (m.t === 'typed') { if (m.ok) wait[m.id]?.(m.text); delete wait[m.id]; } else if (m.t === 'battery') app.battery = m.on; else if (m.t === 'chooser') ui.sheet(true);
});
// ---- the loop: 30 pictures a second is smooth for calm scenes and keeps the laptop cool ----------------------------
let last = 0, acc = 0, fr = 0, ft = 0, cost = 0, palT = 0;
function loop(n) {
  if (app.paused) return; requestAnimationFrame(loop); const step = app.battery ? 49 : app.idle > 90 ? 40 : 32; if (n - last < step - 6) return; const dt = Math.min(.1, last ? (n - last) / 1000 : .033); last = n; app.dt = dt; app.t += dt; app.idle += dt;
  const k = 1 - Math.exp(-dt * 3.2), over = app.over; app.sm.x += ((over ? app.px / innerWidth : .5 + Math.sin(app.t * .11) * .25) - app.sm.x) * k * .8; app.sm.y += ((over ? app.py / innerHeight : .5) - app.sm.y) * k * .8; app.pvx *= Math.exp(-dt * 9); app.pvy *= Math.exp(-dt * 9);
  app.heard = (app.heard || 0) + dt; const a = app.audio, w = app.heard > .3 ? { l: 0, m: 0, h: 0 } : app.raw; for (const c of 'lmh') a[c] += ((w[c] || 0) - a[c]) * Math.min(1, dt * (w[c] > a[c] ? 16 : 4)); app.beat = Math.max(app.beat * Math.exp(-dt * 6), Math.max(0, (w.l || 0) - (app.avg || 0) - .07) * 3); app.avg = (app.avg || 0) + ((w.l || 0) - (app.avg || 0)) * dt * 1.6; app.beat = Math.min(1, app.beat); app.music.update(dt);
  const W = app.world; if (!W) return; const c0 = performance.now(); palT -= dt; if (palT < 0 || !app.pal) { palT = .5; const p = app.day(); document.body.classList.toggle('dark', p.night > .5); app.target = p; if (!app.pal) app.pal = p; ui.clock(); } if (app.pal !== app.target) app.pal = blend(app.pal, app.target, Math.min(1, dt * 1.4));
  try { W.update(dt, app.t); if (W.draw) W.draw(r); else { r.clear(); r.render(W.scene, W.cam); } ui.swing(dt); } catch (e) { if (!window.__err) { window.__err = String(e.stack || e); app.send({ t: 'log', s: window.__err }); } }
  cost += performance.now() - c0; fr++; ft += dt; if (ft > 2) { window.__fps = +(fr / ft).toFixed(1); window.__ms = +(cost / fr).toFixed(2); fr = ft = cost = 0; }
}
const blend = (a, b, t) => { const o = {}; for (const k in b) o[k] = Array.isArray(b[k]) ? b[k].map((x, i) => a[k][i] + (x - a[k][i]) * t) : a[k] + (b[k] - a[k]) * t; return o; };
let started = false; async function start() { if (started) return; started = true; for (const k of ['world', 'look', 'lang', 'time']) if (q.get(k)) app.set[k] = q.get(k); await document.fonts.load('700 30px Playpen', 'اَ1a').catch(() => { }); await app.go(app.set.world); setInterval(() => { if (!app.set.daily || app.overUI && app.idle < 60) return; const d = new Date().toDateString(); if (app.set.dailyOn === d) return; app.put('dailyOn', d); app.go(app.worlds[(app.worlds.indexOf(app.set.world) + 1) % app.worlds.length]); }, 20000); requestAnimationFrame(loop); }
app.start = start;
if (host) app.send({ t: 'ready' }); else { app.items = DEMO(q.get('lang') || app.set.lang); app.mine.tasks = (q.get('lang') === 'en' ? [['Water the plants', 1], ['Read ten pages', 0], ['Call grandma', 0]] : [['سقي الزرع', 1], ['قراءة عشر صفحات', 0], ['مكالمة جدتي', 0]]).map(x => ({ t: x[0], d: !!x[1] })); start(); }

// the graphics driver can drop the picture (sleep, driver update, a busy card): start the page again, a few times at most
addEventListener('webglcontextlost', e => { if (!e.target.isConnected) return; const n = +(sessionStorage.gl || 0); if (n < 5) { sessionStorage.gl = n + 1; setTimeout(() => location.reload(), 1500); setTimeout(() => sessionStorage.gl = 0, 6e5); } }, true);
