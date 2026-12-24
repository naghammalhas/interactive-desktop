// What the light is doing right now, from the real clock and date.
const LAT = 32 * Math.PI / 180;
export function sunElevation(d, hour) { // degrees; hour = local solar-ish hour
  const n = Math.floor((d - new Date(d.getFullYear(), 0, 0)) / 864e5), dec = -23.44 * Math.PI / 180 * Math.cos(2 * Math.PI * (n + 10) / 365);
  const h = (hour - 11.65) * 15 * Math.PI / 180; return Math.asin(Math.sin(LAT) * Math.sin(dec) + Math.cos(LAT) * Math.cos(dec) * Math.cos(h)) * 180 / Math.PI;
}
export function moonPhase(d) { return (((d / 864e5 - 10962.76) / 29.530588) % 1 + 1) % 1; } // 0 new, .5 full
const K = [ // elevation, sun rgb, sky rgb, lamps, zenith, horizon, stars, cloud light
  [-14, [.075, .115, .24], [.052, .088, .215], 1, [.010, .018, .062], [.045, .065, .17], 1, [.05, .07, .15]],
  [-7, [.10, .09, .22], [.15, .14, .33], .97, [.035, .05, .20], [.42, .20, .32], .45, [.30, .17, .30]],
  [-2, [.55, .20, .16], [.42, .30, .46], .8, [.13, .15, .42], [1.15, .46, .30], .04, [1.0, .42, .36]],
  [3, [1.55, .80, .34], [.60, .53, .70], .34, [.20, .32, .64], [1.35, .80, .44], 0, [1.5, .82, .50]],
  [11, [1.75, 1.18, .62], [.66, .72, .92], .06, [.16, .37, .78], [1.05, .86, .66], 0, [1.5, 1.2, .92]],
  [36, [1.62, 1.30, .88], [.72, .85, 1.05], .03, [.10, .34, .82], [.62, .82, .98], 0, [1.45, 1.38, 1.25]]];
const mix = (a, b, t) => Array.isArray(a) ? a.map((x, i) => x + (b[i] - x) * t) : a + (b - a) * t;
export function palette(e, am) {
  e = Math.max(-14, Math.min(36, e)); let i = 0; while (i < K.length - 2 && e > K[i + 1][0]) i++;
  let t = (e - K[i][0]) / (K[i + 1][0] - K[i][0]); t = t * t * (3 - 2 * t); const m = k => mix(K[i][k], K[i + 1][k], t);
  const p = { e, sun: m(1), sky: m(2), lamp: m(3), zen: m(4), hor: m(5), stars: m(6), cloud: m(7) };
  if (am && e > -9 && e < 14) { p.hor = mix(p.hor, [1.1, .66, .66], .35); p.sun = mix(p.sun, [p.sun[0] * .92, p.sun[1] * 1.05, p.sun[2] * 1.3], .6); } // mornings are pinker and clearer
  p.night = Math.max(0, Math.min(1, (-e - 1) / 7)); return p;
}
