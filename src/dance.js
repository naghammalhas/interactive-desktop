// Dance steps, told only as numbers, so the 3D, pixel and cartoon toys all dance the same dance. b counts beats.
const P = Math.PI, S = Math.sin, up = b => Math.abs(S(P * b)), ease = x => x * x * (3 - 2 * x);
const Z = () => ({ bob: 0, lean: 0, turn: 0, aL: 0, aR: 0, head: 0, kL: 0, kR: 0, sq: 0 });
const MOVES = [
  b => ({ bob: .05 * up(b), lean: .13 * S(P * b), aL: .8 + .5 * S(P * b), aR: .8 - .5 * S(P * b), head: .14 * S(P * b), sq: .03 * up(b + .5) }),
  b => ({ bob: .17 * up(b), aL: 1.7 + .2 * S(P * 2 * b), aR: 1.7 - .2 * S(P * 2 * b), head: .06 * S(P * b), sq: .07 * (1 - up(b)) }),
  b => ({ bob: .05 * up(b), turn: .55 * S(P * b), aL: .9 + .9 * S(P * b), aR: .9 - .9 * S(P * b), head: -.10 * S(P * b), lean: .05 * S(P * b) }),
  b => ({ bob: .06 * up(b), lean: .10 * S(P * b), aL: 1.9 + .45 * S(P * b), aR: 1.9 - .45 * S(P * b), head: .16 * S(P * b) }),
  b => { const u = (b % 8) / 8; return { bob: .09 * up(b), turn: u < .5 ? ease(u * 2) * P * 2 : .35 * S(P * b), aL: 1.2, aR: 1.2, head: .08 * S(P * b) }; },
  b => { const s = S(P * b); return { bob: .05 * up(b), kL: Math.max(0, s) * .8, kR: Math.max(0, -s) * .8, aL: .9, aR: .9, lean: -.07 * s, head: .08 * s }; }];
/** free dancing: every toy changes its step each eight beats */
export const free = (b, who) => ({ ...Z(), ...MOVES[(Math.floor(b / 8) + who * 2 + (who > 2 ? 1 : 0)) % MOVES.length](b + (who % 2)) });
/** dabke in a row, hands joined: four steps to the side, a kick, a stamp */
export const dabke = b => { const n = b % 6, i = Math.floor(n), u = n - i, a = S(P * u), kick = i === 4 ? a : 0, stamp = i === 5 ? 1 : 0; return { ...Z(), bob: i < 4 ? .06 * a : kick * .09 + (stamp ? .07 * S(P * Math.min(1, u * 2)) : 0), kL: i % 2 === 0 && i < 4 ? .45 * a : stamp ? .5 * S(P * Math.min(1, u * 2)) : 0, kR: i % 2 && i < 4 ? .45 * a : kick * 1.05, aL: 1.15 + .10 * a, aR: 1.15 + .10 * a, lean: i < 4 ? .05 : -.06 * kick, head: .06 * S(P * b), sq: stamp && u > .45 ? .09 * (1 - u) * 2 : 0 }; };
/** how far the row has moved, in steps, after b beats: twelve beats to one side, twelve back */
export const row = b => { const q = b % 24, go = x => Math.min(4, x % 6) + Math.floor(x / 6) * 4; return q < 12 ? go(q) : 8 - go(q - 12); };
