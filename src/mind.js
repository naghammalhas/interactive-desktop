// A small mind for every toy. Nothing here is a fixed script: each toy has a character, needs that rise and fall,
// feelings about the others, and a memory of what happened. When it is free it weighs what it could do and picks.
export const NATURE = { // how strongly each need grows, and what the toy cares about
  bear: { hug: 1.5, talk: 1.0, play: .5, rest: 1.2, look: .7, brave: .4, wants: 'friend' },
  bunny: { hug: .8, talk: 1.3, play: 1.2, rest: .4, look: 1.1, brave: .3, wants: 'moon' },
  robot: { hug: .7, talk: .9, play: .7, rest: .3, look: 1.6, brave: .8, wants: 'heart' },
  duck: { hug: .6, talk: 1.0, play: 1.7, rest: .5, look: .8, brave: 1.0, wants: 'sea' },
  elephant: { hug: 1.2, talk: 1.1, play: .5, rest: .9, look: .9, brave: .6, wants: 'remember' } };
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), KEYS = ['hug', 'talk', 'play', 'rest', 'look'], day = () => new Date().toDateString();
export function makeMinds(app, C) {
  const old = app.mine.toys || {}, st = { days: old.days || 0, last: old.last || '', pets: old.pets || {}, bond: old.bond || {}, goals: old.goals || 0, dreams: old.dreams || {}, told: old.told || {} };
  if (st.last !== day()) { st.days++; st.away = st.last ? Math.round((Date.now() - new Date(st.last)) / 864e5) : 0; st.last = day(); }
  const M = {}; for (const c of C) { const n = {}; for (const k of KEYS) n[k] = .2 + Math.random() * .5; M[c.k] = { k: c.k, need: n, nat: NATURE[c.k], joy: .62, tired: .2, mem: [], did: {} }; }
  const pair = (a, b) => [a, b].sort().join('+'), S = {
    M, st, bond: (a, b) => st.bond[pair(a, b)] ?? .4,
    like(a, b, d) { const k = pair(a, b); st.bond[k] = +cl((st.bond[k] ?? .4) + d).toFixed(3); },
    remember(k, what) { const m = M[k]; m.mem = m.mem.filter(x => x.w !== what); m.mem.push({ w: what, t: Date.now() }); if (m.mem.length > 6) m.mem.shift(); },
    knows: (k, w, within = 9e5) => M[k].mem.some(x => x.w === w && Date.now() - x.t < within), forget(k, w) { M[k].mem = M[k].mem.filter(x => x.w !== w); },
    /** the feeling others would notice */
    mood(k) { const m = M[k]; return m.tired > .8 ? 'sleepy' : m.need.hug > .85 ? 'lonely' : m.joy > .76 ? 'happy' : m.joy < .34 ? 'low' : m.need.look > .7 ? 'curious' : 'calm'; },
    fed(k, need, by = .8, joy = .08) { const m = M[k]; m.need[need] = cl(m.need[need] - by); m.joy = cl(m.joy + joy); },
    tick(dt) { const n = app.pal?.night || 0; for (const c of C) { const m = M[c.k]; for (const k of KEYS) m.need[k] = cl(m.need[k] + dt * .0062 * m.nat[k] * (k === 'rest' ? .4 + 1.3 * n : 1.25)); m.tired = cl(m.need.rest * .75 + n * .25); const lack = Math.max(m.need.hug, m.need.talk, m.need.play); m.joy = cl(m.joy + dt * .012 * (.58 - m.joy) - dt * .0022 * Math.max(0, lack - .8)); } },
    /** what would this toy like to do right now? every option gets a score, the best one (with a little whim) wins */
    decide(c, w) {
      const m = M[c.k], n = m.need, O = [], now = w.t, tired = k => .55 * Math.exp(-(now - (m.did[k] ?? -999)) / 80), add = (what, s, o) => s > 0 && O.push({ what, s: s + Math.random() * .22 - tired(what), o });
      for (const o of C) if (o !== c && !o.busy && !(o.freeze > 0) && !(o.sleep > 0 && Math.random() < .8)) { const near = 1 - Math.min(1, Math.hypot(o.x - c.x, o.y - c.y) / 3.6), b = S.bond(c.k, o.k), mo = S.mood(o.k); add('talk', w.canTalk ? n.talk * 1.1 + b * .22 + near * .12 + .12 : 0, o); add('comfort', w.canTalk && (mo === 'low' || mo === 'lonely') ? .24 + b * .45 + (c.k === 'bear' ? .22 : 0) : 0, o); add('hug', w.canTalk ? n.hug * .8 + b * .28 - .12 : 0, o); }
      add('ball', w.ballFree ? n.play * .95 + (m.joy - .5) * .2 : 0); add('window', n.look * .82 + (c.k === 'bunny' ? w.night * .2 : 0)); add('visit', w.userNear ? .30 + n.hug * .4 + (S.knows(c.k, 'petted') ? .22 : 0) : 0); add('nap', m.tired > .55 ? n.rest * .9 + w.night * .15 : 0); add('build', n.look * .5 + n.play * .3); add('wander', .30); O.sort((a, b) => b.s - a.s); if (O[0]) m.did[O[0].what] = now; return O[0];
    },
    save() { app.mine.toys = { days: st.days, last: st.last, pets: st.pets, bond: st.bond, goals: st.goals, dreams: st.dreams, told: st.told }; app.save(); } };
  return S;
}
