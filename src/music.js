// Is it a song, and where is its beat? Works from three loudness numbers a moment (low, middle, high); hears no words and keeps nothing.
// Speech is full of short gaps and has no steady beat; a song has few gaps, or a beat that keeps repeating. That tells them apart.
const R = 30, N = R * 8;
export function makeMusic(app) {
  const M = { on: false, k: 0, n: 0, period: .58, sure: 0 }, V = new Float32Array(N), F = new Float32Array(N); let at = 0, full = 0, acc = 0, look = 0, pl = 0, pm = 0, ph = 0, vote = 0, target = 0, off = 0;
  const get = (A, back) => A[(at - 1 - back + N * 2) % N];
  function tempo() { // which spacing of beats fits best, and where the last beat fell
    const n = Math.min(full, N); if (n < R * 4) return; let mean = 0; for (let i = 0; i < n; i++) mean += get(F, i); mean /= n; const ac = l => { let s = 0; const a = Math.floor(l), f = l - a; for (let i = 0; i + a + 1 < n; i++) s += (get(F, i) - mean) * ((get(F, i + a) - mean) * (1 - f) + (get(F, i + a + 1) - mean) * f); return s / (n - a); };
    const z = ac(0) || 1e-9; let best = -1, L = 0; for (let l = 10; l <= 29; l += .25) { const s = (ac(l) + .7 * ac(l * 2) + .4 * ac(l * 3)) / z * Math.exp(-.5 * (Math.log2(l / 17) / .75) ** 2); if (s > best) { best = s; L = l; } } M.sure += (Math.max(0, Math.min(1, best / .55)) - M.sure) * .4; if (best < .12) return;
    if (Math.abs(L / R / M.period - 1) > .08) { if (++vote < 2) return; } vote = 0; M.period += (L / R - M.period) * (Math.abs(L / R / M.period - 1) > .08 ? 1 : .3); let bs = -1, bp = 0; for (let p = 0; p < L; p += .5) { let s = 0; for (let k = 0, x = p; x < n - 1; k++, x = p + k * L) { const a = Math.floor(x), f = x - a; s += (get(F, a) * (1 - f) + get(F, a + 1) * f) * Math.exp(-k * .12); } if (s > bs) { bs = s; bp = p; } } target = bp / L; ph = 1;
  }
  M.update = dt => {
    acc += dt; while (acc > 1 / R) { acc -= 1 / R; const w = app.heard > .3 ? { l: 0, m: 0, h: 0 } : app.raw, l = w.l || 0, m = w.m || 0; V[at] = Math.max(l, m); F[at] = Math.max(0, l - pl) + .7 * Math.max(0, m - pm); pl = l; pm = m; at = (at + 1) % N; full++; }
    look -= dt; if (look < 0) { look = .5; const n = Math.min(full, R * 5); let top = 0, gap = 0, low = 0; for (let i = 0; i < n; i++) top = Math.max(top, get(V, i)); for (let i = 0; i < n; i++) { const v = get(V, i); if (v < top - .30) gap++; if (v < .04) low++; } const radio = !!app.radio?.playing, song = n >= R * 3 && top > .14 && low / n < .15 && (gap / n < (M.on ? .28 : .14) || M.sure > (M.on ? .52 : .64)); M.gap = gap / n; off = radio || song ? 0 : off + 1; M.on = radio || song || M.on && off < 6; // a quiet moment inside a song does not end the dance
      tempo(); }
    M.k += ((M.on ? 1 : 0) - M.k) * Math.min(1, dt * (M.on ? 1.8 : 1.1)); let step = dt / M.period; if (ph) { let e = target - (M.n % 1); e -= Math.round(e); M.n += e * Math.min(1, .25); ph = 0; } M.n += step;
  };
  return M;
}
