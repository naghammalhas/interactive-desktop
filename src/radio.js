// The radio: plays the songs in this computer's own Music folder. It keeps playing while you move from one world to another.
export function makeRadio(app) {
  const A = new Audio(), R = { playing: false, list: [], at: 0, title: '', known: false }; A.preload = 'none'; let bad = 0, after = null, fade = 0;
  const vol = () => app.set.radioVol ?? .6, tell = () => app.ui.radio?.(), ramp = (to, done) => { clearInterval(fade); if (app.paused) { A.volume = to; done?.(); return; } fade = setInterval(() => { const d = to - A.volume; if (Math.abs(d) < .04) { A.volume = Math.max(0, Math.min(1, to)); clearInterval(fade); done?.(); } else A.volume = Math.max(0, Math.min(1, A.volume + Math.sign(d) * .035)); }, 40); };
  const start = () => { const s = R.list[R.at]; if (!s) return; if (A.dataset.u !== s.u) { A.src = 'https://radio.interactive-desktop.example/' + s.u; A.dataset.u = s.u; } R.title = s.n; A.volume = 0; R.playing = true; A.play().then(() => { bad = 0; ramp(vol() ** 1.6); }).catch(e => { if (e.name !== 'AbortError') skip(); }); tell(); };
  const skip = () => { if (++bad >= Math.min(R.list.length, 5)) { bad = 0; R.playing = false; tell(); return; } R.at = (R.at + 1) % R.list.length; start(); };
  A.onended = () => { R.at = (R.at + 1) % R.list.length; start(); }; A.onerror = () => { if (R.playing && A.dataset.u) skip(); };
  R.songs = l => { const now = R.list[R.at]?.u; R.list = l; R.known = true; R.at = Math.max(0, l.findIndex(s => s.u === now)); const f = after; after = null; f?.(); tell(); };
  R.ask = f => { after = f || null; if (app.host) app.send({ t: 'radio', do: 'list' }); else R.songs(R.list); };
  R.stop = () => { R.playing = false; ramp(0, () => A.pause()); tell(); };
  /** play or pause; with no songs yet, open the little paper that explains where songs go */
  R.toggle = () => { if (R.playing) return R.stop(); R.ask(() => { if (R.list.length) start(); else app.ui.openTab('radio'); }); };
  R.step = n => { if (!R.list.length) return; R.at = (R.at + n + R.list.length) % R.list.length; start(); };
  R.volume = n => { app.put('radioVol', +Math.max(.1, Math.min(1, vol() + n)).toFixed(1)); if (R.playing) ramp(vol() ** 1.6); tell(); return vol(); }; R.vol = vol;
  return R;
}
