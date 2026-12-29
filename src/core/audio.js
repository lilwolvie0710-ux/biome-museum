import { clamp, lerp } from './util.js';
import CL from '../data/sounds.json';
import { VOICE } from './voices.js';
// Голоса зверей, птицы, лягушки и сверчки — настоящие записи (assets/snd, авторы в CREDITS.md). Ветер, вода, шаги, музыка и голоса, которых в природе нет, синтезируются на лету.
const R = Math.random, rr = (a, b) => a + R() * (b - a), pick = a => a[Math.floor(R() * a.length)];
const mtof = m => 440 * 2 ** ((m - 69) / 12);

const MOODS = {
  museum: { root: 50, ch: [[0, 7, 16, 21], [-4, 3, 12, 19], [3, 10, 14, 19], [-2, 5, 14, 17]], sc: [0, 2, 4, 7, 9], bell: .5, pad: .5, len: 9 },
  warm: { root: 48, ch: [[0, 7, 12, 16], [5, 12, 16, 21], [-3, 4, 12, 16], [-5, 2, 11, 14]], sc: [0, 2, 4, 7, 9], bell: .7, pad: .35, len: 8, tone: 'wood' },
  forest: { root: 50, ch: [[0, 7, 12, 17], [-2, 5, 12, 14], [3, 10, 15, 19], [-5, 2, 10, 14]], sc: [0, 2, 3, 7, 10], bell: .5, pad: .4, len: 9 },
  cold: { root: 45, ch: [[0, 7, 14, 19], [-4, 3, 12, 14], [3, 10, 17, 19], [-2, 5, 12, 19]], sc: [0, 3, 5, 7, 10], bell: .45, pad: .55, len: 11 },
  sea: { root: 43, ch: [[0, 7, 14, 18], [2, 9, 14, 21], [-3, 4, 11, 16], [5, 12, 16, 19]], sc: [0, 2, 4, 6, 7, 9, 11], bell: .4, pad: .6, len: 12 },
  deep: { root: 36, ch: [[0, 7, 13], [1, 8, 12], [-2, 5, 11], [0, 6, 13]], sc: [0, 1, 5, 7, 8], bell: .3, pad: .65, len: 14 },
  magic: { root: 52, ch: [[0, 7, 11, 16], [-4, 3, 7, 12], [1, 8, 13, 17], [-5, 2, 8, 11]], sc: [0, 2, 3, 7, 8, 11], bell: .7, pad: .45, len: 8 },
  alien: { root: 47, ch: [[0, 7, 14, 18], [4, 11, 16, 18], [-3, 6, 11, 16], [2, 9, 14, 18]], sc: [0, 2, 4, 6, 9, 11], bell: .7, pad: .5, len: 10 },
  desert: { root: 45, ch: [[0, 7, 12], [1, 8, 13], [0, 5, 12], [-2, 5, 10]], sc: [0, 1, 4, 5, 7, 8, 10], bell: .5, pad: .5, len: 11 },
  happy: { root: 60, ch: [[0, 4, 7], [5, 9, 12], [7, 11, 14], [0, 4, 9]], sc: [0, 2, 4, 5, 7, 9, 11], bell: 1.6, pad: .18, len: 3.2, tone: 'chip' },
  cube: { root: 55, ch: [[0, 4, 11], [-3, 4, 9], [5, 9, 16], [-5, 2, 11]], sc: [0, 2, 4, 7, 9, 11], bell: .9, pad: .25, len: 7, tone: 'piano' },
};

export class Audio {
  constructor(bytes) { this.c = null; this.bytes = bytes; this.bank = new Map(); this.on = []; this.recent = []; this.vol = .8; this.mus = .5; this.layers = []; this.t = 0; this.next = {}; this.cur = null; this.lp = { x: 0, y: 0, z: 0 }; }
  start() {
    if (this.c) { this.c.resume?.(); return; }
    const AC = globalThis.AudioContext || globalThis.webkitAudioContext; if (!AC) return;
    const c = this.c = new AC(); const comp = c.createDynamicsCompressor(); comp.threshold.value = -16; comp.ratio.value = 5; comp.connect(c.destination);
    this.master = c.createGain(); this.master.gain.value = this.vol; this.master.connect(comp);
    const bus = g => { const n = c.createGain(); n.gain.value = g; n.connect(this.master); return n; };
    this.amb = bus(1); this.sfx = bus(.9); this.mu = bus(this.mus); this.vo = bus(1.5);
    const mkIR = (len, dec) => { const b = c.createBuffer(2, len * c.sampleRate, c.sampleRate); for (let ch = 0; ch < 2; ch++) { const d = b.getChannelData(ch); let y = 0; for (let i = 0; i < d.length; i++) { const u = i / d.length; y = lerp(y, R() * 2 - 1, .9 - u * .6); d[i] = y * (1 - u) ** dec; } } return b; };
    this.rev = c.createConvolver(); this.rev.buffer = mkIR(3.4, 2.6); this.wet = c.createGain(); this.wet.gain.value = .25; this.rev.connect(this.wet); this.wet.connect(this.master);
    this.mu.connect(this.rev);
    const noise = (kind) => { const n = c.sampleRate * 5, b = c.createBuffer(1, n, c.sampleRate), d = b.getChannelData(0); let p = 0, q = 0, s = 0; for (let i = 0; i < n; i++) { const w = R() * 2 - 1; if (kind === 'white') d[i] = w * .5; else if (kind === 'pink') { p = .99765 * p + w * .099; q = .963 * q + w * .2965; s = .57 * s + w * 1.0526; d[i] = (p + q + s + w * .1848) * .12; } else { p = (p + .02 * w) / 1.02; d[i] = p * 3.2; } } const f = 4000; for (let i = 0; i < f; i++) { const u = i / f; d[i] = d[i] * u + d[n - f + i] * (1 - u); } return b; };
    this.N = { white: noise('white'), pink: noise('pink'), brown: noise('brown') };
    if (this.want) this.hall(...this.want);
  }
  setVol(v) { this.vol = v; if (this.c) this.master.gain.setTargetAtTime(v, this.c.currentTime, .05); }
  setMus(v) { this.mus = v; if (this.c) this.mu.gain.setTargetAtTime(v, this.c.currentTime, .1); }
  // ------------------------------------------------------------- кирпичики
  src(kind, loop = true) { const s = this.c.createBufferSource(); s.buffer = this.N[kind]; s.loop = loop; s.playbackRate.value = rr(.9, 1.1); return s; }
  filt(type, f, q = 1) { const x = this.c.createBiquadFilter(); x.type = type; x.frequency.value = f; x.Q.value = q; return x; }
  gain(v = 1) { const g = this.c.createGain(); g.gain.value = v; return g; }
  chain(...n) { for (let i = 0; i < n.length - 1; i++) n[i].connect(n[i + 1]); return n[n.length - 1]; }
  lfo(f, depth, target) { const o = this.c.createOscillator(); o.frequency.value = f; const g = this.gain(depth); o.connect(g); g.connect(target); o.start(); return o; }
  pan(x) { const p = this.c.createStereoPanner ? this.c.createStereoPanner() : this.gain(1); if (p.pan) p.pan.value = clamp(x, -1, 1); return p; }
  /** Нота с огибающей. fr: [[t, f], …] */
  tone({ type = 'sine', fr, dur, vol = .2, at = .01, rel = .1, out, t0 = this.c.currentTime, vib = 0, vf = 6, q = null, det = 0 }) {
    const o = this.c.createOscillator(), g = this.gain(0); o.type = type; o.detune.value = det; o.frequency.setValueAtTime(fr[0][1], t0); for (let i = 1; i < fr.length; i++) o.frequency.exponentialRampToValueAtTime(Math.max(20, fr[i][1]), t0 + fr[i][0]);
    g.gain.setValueAtTime(0, t0); g.gain.linearRampToValueAtTime(vol, t0 + at); g.gain.setValueAtTime(vol, t0 + Math.max(at, dur - rel)); g.gain.exponentialRampToValueAtTime(.0001, t0 + dur); if (vib) { const l = this.lfo(vf, vib, o.frequency); l.stop(t0 + dur + .1); }
    if (q) { const f = this.filt(q[0], q[1], q[2] || 1); o.connect(f); f.connect(g); } else o.connect(g); g.connect(out || this.sfx); o.start(t0); o.stop(t0 + dur + .05); return g;
  }
  hiss({ kind = 'white', type = 'bandpass', f = 1000, f1 = null, q = 1, dur = .1, vol = .2, at = .005, out, t0 = this.c.currentTime }) {
    const s = this.src(kind, true), x = this.filt(type, f, q), g = this.gain(0); if (f1) x.frequency.exponentialRampToValueAtTime(f1, t0 + dur); g.gain.setValueAtTime(0, t0); g.gain.linearRampToValueAtTime(vol, t0 + at); g.gain.exponentialRampToValueAtTime(.0001, t0 + dur); this.chain(s, x, g, out || this.sfx); s.start(t0, R() * 3); s.stop(t0 + dur + .05); return g;
  }
  // ------------------------------------------------------------- записи
  /** Загрузить и раскодировать запись. */
  clip(id) {
    if (!CL.clips[id] || !this.c) return Promise.resolve(null); let e = this.bank.get(id);
    if (!e) { e = { b: null }; e.p = this.bytes(`snd/${id}.mp3`).then(u => new Promise((ok, no) => { this.c.decodeAudioData(u.buffer, ok, no)?.catch?.(no); })).then(b => { e.b = b; e.env = this.env(b); return e; }, () => { this.bank.delete(id); return null; }); this.bank.set(id, e); }
    return e.p;
  }
  /** Громкость записи по шагам в 50 мс: по ней зверь открывает пасть. */
  env(b) { const d = b.getChannelData(0), n = Math.floor(b.sampleRate * .05), E = new Float32Array(Math.ceil(d.length / n)); let m = 1e-4; for (let i = 0; i < E.length; i++) { let q = 0; for (let j = i * n, z = Math.min(d.length, j + n); j < z; j += 8) q += d[j] * d[j]; m = Math.max(m, E[i] = Math.sqrt(q)); } return E.map(v => clamp(v / m * 1.7 - .12, 0, 1)); }
  play(b, out, v = 1, rate = 1) { const s = this.c.createBufferSource(), g = this.gain(v); s.buffer = b; s.playbackRate.value = rate; s.connect(g); g.connect(out); s.start(); return { s, g, end: this.c.currentTime + b.duration / rate }; }
  hush(o, t = .06) { const T = this.c.currentTime; o.g.gain.cancelScheduledValues(T); o.g.gain.setTargetAtTime(0, T, t); try { o.s.stop(T + t * 6); } catch { } o.end = 0; }
  /** Далёкий голос из записи: птица за деревьями, кит в глубине. */
  async far(id, v = .5) { const S = this.cur, e = await this.clip(id); if (!e || this.cur !== S || this.c.state !== 'running') return; const o = this.pan(rr(-.9, .9)), f = this.filt('lowpass', rr(3200, 11000), .3), w = this.gain(rr(.25, .6)); f.connect(o); o.connect(this.amb); o.connect(w); w.connect(this.rev); this.on.push(this.play(e.b, f, v * rr(.45, 1), rr(.98, 1.02))); }
  // ------------------------------------------------------------- фон зала
  /** S — настройки зала, names — кто в нём живёт: голоса подгружаются заранее. */
  hall(S = {}, id = '', names = []) {
    this.want = [S, id, names]; if (!this.c) return; const c = this.c, T = c.currentTime, ok = x => CL.clips[x[0]]; S = { ...S, loop: S.loop?.filter(ok), life: S.life?.filter(ok) }; if (!S.life?.length) S.life = null;
    for (const o of this.on) this.hush(o, .4); this.on = []; const need = new Set([...(S.loop || []), ...(S.life || [])].map(x => x[0])); for (const n of names) if (CL.clips[VOICE[n]?.s]) need.add(VOICE[n].s); for (const k of this.bank.keys()) if (!need.has(k)) this.bank.delete(k); (async () => { for (const k of need) { if (this.want[1] !== id) return; await this.clip(k); } })();
    for (const l of this.layers) { l.g.gain.cancelScheduledValues(T); l.g.gain.setTargetAtTime(0, T, .5); const n = l.n; setTimeout(() => n.forEach(x => { try { x.stop(); } catch { } }), 2600); }
    this.layers = []; const L = (g, ...n) => { g.gain.value = 0; this.layers.push({ g, n }); return g; };
    const fade = (g, v) => g.gain.setTargetAtTime(v, T + .3, 1.1);
    if (S.wind) { const s = this.src('pink'), f = this.filt('bandpass', S.windF || 420, .7), m = this.gain(1), g = this.gain(0); this.chain(s, f, m, g, this.amb); const a = this.lfo(.11, .35, m.gain), b = this.lfo(.07, 160, f.frequency), d = this.lfo(.31, .18, m.gain); s.start(); L(g, s, a, b, d); fade(g, S.wind * .9); }
    if (S.leaves) { const s = this.src('white'), f = this.filt('bandpass', 3200, .5), m = this.gain(.5), g = this.gain(0); this.chain(s, f, m, g, this.amb); const a = this.lfo(.09, .4, m.gain), b = this.lfo(.23, .2, m.gain); s.start(); L(g, s, a, b); fade(g, S.leaves * .13); }
    // Источник на месте: [запись, x, z, дальность, громкость] — громче вблизи, слышно, с какой стороны
    this.at = []; for (const [k, x, z, R, v] of (S.loop || []).filter(l => l.length > 4)) { const g = this.gain(0), o = this.pan(0), n = [], A = { g, o, x, z, R, v: 0 }; g.connect(o); o.connect(this.amb); L(g); this.layers.at(-1).n = n; this.at.push(A); this.clip(k).then(e => { if (!e || this.cur !== S) return; const q = c.createBufferSource(); q.buffer = e.b; q.loop = true; q.loopStart = .15; q.loopEnd = .15 + CL.clips[k].loop; q.connect(g); q.start(0, .15); n.push(q); A.v = v; }); }
    for (const [k, v, r = 1] of (S.loop || []).filter(l => l.length < 4)) { const g = this.gain(0), n = []; g.connect(this.amb); L(g); this.layers.at(-1).n = n; this.clip(k).then(e => { if (!e || this.cur !== S) return; const p = CL.clips[k].loop; for (const x of [-.75, .75]) { const q = c.createBufferSource(), o = this.pan(x); q.buffer = e.b; q.loop = true; q.loopStart = .15; q.loopEnd = .15 + p; q.playbackRate.value = r * (x < 0 ? 1 : 1.013); q.connect(o); o.connect(g); q.start(0, .15 + (x < 0 ? .1 : .55) * p); n.push(q); } g.gain.setTargetAtTime(v, c.currentTime, 1.4); }); }
    if (S.stream) { const g = this.gain(0), n = []; for (const [f, q, v] of [[600, 1.2, .8], [1500, 1.6, .5], [2900, 2, .28]]) { const s = this.src('white'), x = this.filt('bandpass', f, q), m = this.gain(v); this.chain(s, x, m, g); const a = this.lfo(rr(.5, 1.6), f * .22, x.frequency), b = this.lfo(rr(1, 3), v * .4, m.gain); s.start(); n.push(s, a, b); } g.connect(this.amb); L(g, ...n); fade(g, S.stream * .16); }
    if (S.surf) { const s = this.src('pink'), f = this.filt('lowpass', 900, .5), m = this.gain(.5), g = this.gain(0); this.chain(s, f, m, g, this.amb); const a = this.lfo(.12, .45, m.gain), b = this.lfo(.12, 500, f.frequency); s.start(); L(g, s, a, b); fade(g, S.surf * .5); }
    if (S.rain) { const s = this.src('white'), f = this.filt('highpass', 1400, .4), s2 = this.src('brown'), g = this.gain(0); this.chain(s, f, this.gain(.35), g); this.chain(s2, this.gain(.5), g); g.connect(this.amb); s.start(); s2.start(); L(g, s, s2); fade(g, S.rain * .22); }
    if (S.rumble) { const s = this.src('brown'), f = this.filt('lowpass', 95, .9), m = this.gain(.6), g = this.gain(0); this.chain(s, f, m, g, this.amb); const a = this.lfo(.07, .4, m.gain); s.start(); L(g, s, a); fade(g, S.rumble * 1.6); }
    if (S.under) { const s = this.src('brown'), f = this.filt('lowpass', S.under > 1 ? 160 : 340, .8), g = this.gain(0); this.chain(s, f, g, this.amb); const a = this.lfo(.08, 90, f.frequency); s.start(); L(g, s, a); fade(g, Math.min(1, S.under) * .5); }
    if (S.fire) { const s = this.src('pink'), f = this.filt('bandpass', 520, .6), g = this.gain(0); this.chain(s, f, g, this.amb); s.start(); L(g, s); fade(g, S.fire * .3); }
    if (S.hum) { const g = this.gain(0), n = []; for (const f of [55, 82.4, 110.3]) { const o = c.createOscillator(); o.type = 'triangle'; o.frequency.value = f * (S.humF || 1); const m = this.gain(.3); this.chain(o, m, g); n.push(o, this.lfo(rr(.05, .15), .15, m.gain)); o.start(); } g.connect(this.amb); L(g, ...n); fade(g, S.hum * .22); }
    if (S.room) { const s = this.src('brown'), f = this.filt('lowpass', 420, .5), g = this.gain(0); this.chain(s, f, g, this.amb); s.start(); L(g, s); fade(g, S.room * .16); }
    this.cur = S; this.wet.gain.setTargetAtTime(S.reverb ?? .22, T, .6); this.next = {}; this.lifeT = rr(1, 3); this.mood = MOODS[S.bed] || { savanna: MOODS.warm }[S.bed] || MOODS.forest; this.chT = T + 1.5; this.ci = 0; this.belT = T + 3;
  }
  /** Случайные события и музыка. */
  tick(dt) {
    const c = this.c; if (!c || !this.cur || c.state !== 'running') return; const S = this.cur, T = c.currentTime;
    const ev = (k, a, b, f) => { if (!S[k]) return; this.next[k] = (this.next[k] ?? rr(.5, 3)) - dt; if (this.next[k] < 0) { this.next[k] = rr(a, b) / Math.max(.2, S[k]); f(S[k]); } };
    ev('birds', .5, 2.4, k => this.bird(pick(S.birdSet || ['warble', 'tweet', 'whistle', 'trill']), rr(-.9, .9), rr(.02, .06) * Math.min(1.3, k * 1.6)));
    this.on = this.on.filter(o => o.end > T); if (S.life) { this.lifeT -= dt; if (this.lifeT < 0) { this.lifeT = rr(.5, 1.5) * (S.every || 5); const L = S.life.filter(x => !this.recent.includes(x[0])), x = pick(L.length ? L : S.life); this.recent = [...this.recent, x[0]].slice(-Math.min(2, S.life.length - 1)); if (S.life.length < 2) this.recent = []; this.far(x[0], x[1]); } }
    ev('drip', .3, 2.4, k => { const o = this.pan(rr(-1, 1)); o.connect(this.rev); o.connect(this.amb); const f = rr(900, 2300); this.tone({ fr: [[0, f * .7], [.03, f], [.08, f * 1.3]], dur: .09, vol: .05 * k, out: o }); });
    ev('bubbles', .3, 1.6, k => { const o = this.pan(rr(-1, 1)); o.connect(this.amb); const n = pick([1, 3, 6]); for (let i = 0; i < n; i++) { const f = rr(280, 800); this.tone({ fr: [[0, f], [.07, f * 1.9]], dur: .08, vol: .03 * k, out: o, t0: T + i * rr(.05, .12) }); } });
    ev('icecrack', 5, 16, k => { const o = this.pan(rr(-1, 1)); o.connect(this.amb); o.connect(this.rev); this.hiss({ kind: 'brown', type: 'lowpass', f: 900, f1: 80, dur: rr(.6, 1.8), vol: .35 * k, out: o }); for (let i = 0; i < 4; i++) this.hiss({ f: rr(1500, 4000), q: 4, dur: .04, vol: .1 * k, out: o, t0: T + i * rr(.03, .1) }); });
    ev('fire', .05, .5, k => this.hiss({ f: rr(900, 3500), q: 2, dur: .025, vol: .10 * k, out: this.amb })); ev('thunder', 14, 34, k => this.hiss({ kind: 'brown', type: 'lowpass', f: 260, f1: 50, dur: rr(2.5, 4), vol: .8 * k, at: .2, out: this.amb }));
    ev('chimes', 1.2, 4.5, k => { const o = this.pan(rr(-1, 1)); o.connect(this.rev); const n = this.mood.root + 36 + pick(this.mood.sc); this.bell(mtof(n), .035 * k, o, T); });
    // музыка
    const M = this.mood; if (this.mus > .01 && M) {
      if (T > this.chT) { const ch = M.ch[this.ci++ % M.ch.length]; this.chT = T + M.len; for (const n of ch) for (const d of [-6, 6]) { const o = c.createOscillator(), g = this.gain(0), f = this.filt('lowpass', 420 + n * 22, .4); o.type = M.tone === 'chip' ? 'triangle' : 'sawtooth'; o.frequency.value = mtof(M.root + n); o.detune.value = d + rr(-3, 3); const v = .035 * M.pad / Math.sqrt(ch.length) * 1.6; g.gain.setValueAtTime(0, T); g.gain.linearRampToValueAtTime(v, T + M.len * .42); g.gain.linearRampToValueAtTime(0, T + M.len * 1.35); f.frequency.linearRampToValueAtTime(700 + n * 30, T + M.len * .5); this.chain(o, f, g, this.mu); o.start(T); o.stop(T + M.len * 1.4); } }
      if (T > this.belT) { const o = this.pan(rr(-.6, .6)); o.connect(this.mu); const n = M.root + 12 + pick(M.sc) + pick([0, 12, 12, 24]); const v = .055 * rr(.5, 1); if (M.tone === 'wood') this.wood(mtof(n), v, o, T); else if (M.tone === 'chip') this.tone({ type: 'square', fr: [[0, mtof(n)]], dur: .16, vol: v * .35, out: o }); else this.bell(mtof(n), v, o, T, M.tone === 'piano'); this.belT = T + pick([.5, 1, 1, 2, 3]) * M.len / 6 / M.bell; }
    }
  }
  bell(f, v, out, t0, piano) { for (const [m, a, d] of piano ? [[1, 1, 2.4], [2, .4, 1.4], [3, .16, .8], [4, .08, .5]] : [[1, 1, 3], [2.01, .3, 2], [3.9, .12, .9], [6.2, .05, .4]]) { const o = this.c.createOscillator(), g = this.gain(0); o.frequency.value = f * m; g.gain.setValueAtTime(0, t0); g.gain.linearRampToValueAtTime(v * a, t0 + .006); g.gain.exponentialRampToValueAtTime(.0001, t0 + d); o.connect(g); g.connect(out); o.start(t0); o.stop(t0 + d + .05); } }
  wood(f, v, out, t0) { for (const [m, a, d] of [[1, 1, .9], [3.93, .28, .18], [9.2, .08, .06]]) { const o = this.c.createOscillator(), g = this.gain(0); o.frequency.value = f * m; g.gain.setValueAtTime(0, t0); g.gain.linearRampToValueAtTime(v * 1.4 * a, t0 + .003); g.gain.exponentialRampToValueAtTime(.0001, t0 + d); o.connect(g); g.connect(out); o.start(t0); o.stop(t0 + d + .05); } }
  bird(k, x, v, out) {
    const T = this.c.currentTime, o = out || this.pan(x); if (!out) { o.connect(this.amb); const s = this.gain(.35); o.connect(s); s.connect(this.rev); } const W = (fr, dur, t, vol = v, type = 'sine') => this.tone({ type, fr, dur, vol, out: o, t0: T + t, at: .008, rel: dur * .5 });
    if (k === 'warble') { let t = 0; const f = rr(2200, 3600); for (let i = 0, n = 4 + R() * 8; i < n; i++) { const a = f * rr(.8, 1.35), d = rr(.05, .13); W([[0, a], [d * .5, a * rr(1.05, 1.4)], [d, a * rr(.8, 1)]], d, t); t += d + rr(.01, .06); } }
    else if (k === 'tweet') { const f = rr(3000, 5000); for (let i = 0; i < pick([1, 2, 3]); i++) W([[0, f], [.04, f * 1.3], [.09, f * .85]], .1, i * .16); }
    else if (k === 'whistle') { const f = rr(1500, 2600); W([[0, f], [.25, f * 1.25], [.5, f * .9]], .55, 0); if (R() < .5) W([[0, f * 1.2], [.2, f * .8]], .3, .65); }
    else if (k === 'trill') { const f = rr(3200, 4600); for (let i = 0; i < 14; i++) W([[0, f], [.02, f * 1.15], [.035, f]], .04, i * .05); }
    else if (k === 'bellbird') { W([[0, 2700], [.4, 2690]], .7, 0, v); }
  }
  // ------------------------------------------------------------- голоса животных
  at3(pos, ref = 5) { const p = this.c.createPanner(); p.panningModel = 'equalpower'; p.distanceModel = 'inverse'; p.refDistance = ref; p.rolloffFactor = 1.1; const x = p.positionX ? null : 1; if (x) p.setPosition(pos.x, pos.y + 1, pos.z); else { p.positionX.value = pos.x; p.positionY.value = pos.y + 1; p.positionZ.value = pos.z; } p.connect(this.vo); const s = this.gain(.2); p.connect(s); s.connect(this.rev); return p; }
  listen(cam) { const c = this.c; if (!c) return; const l = c.listener, m = cam.matrixWorld.elements, T = c.currentTime; for (const o of this.on) if (o.p?.positionX && o.end > T) { o.p.positionX.setTargetAtTime(o.pos.x, T, .05); o.p.positionY.setTargetAtTime(o.pos.y + 1, T, .05); o.p.positionZ.setTargetAtTime(o.pos.z, T, .05); } const p = cam.position; for (const A of this.at || []) if (A.v) { const x = A.x - p.x, z = A.z - p.z, d = Math.hypot(x, z); A.g.gain.setTargetAtTime(A.v * Math.max(0, 1 - d / A.R) ** 1.6, T, .2); if (A.o.pan) A.o.pan.setTargetAtTime(clamp((x * m[0] + z * m[2]) / Math.max(d, 3), -1, 1) * .8, T, .12); } if (l.positionX) { l.positionX.setTargetAtTime(p.x, T, .03); l.positionY.setTargetAtTime(p.y, T, .03); l.positionZ.setTargetAtTime(p.z, T, .03); l.forwardX.setTargetAtTime(-m[8], T, .03); l.forwardY.setTargetAtTime(-m[9], T, .03); l.forwardZ.setTargetAtTime(-m[10], T, .03); l.upX.value = m[4]; l.upY.value = m[5]; l.upZ.value = m[6]; } else { l.setPosition(p.x, p.y, p.z); l.setOrientation(-m[8], -m[9], -m[10], m[4], m[5], m[6]); } }
  growl(o, { f = [90, 70], dur = 1.5, vol = .5, form = [420, 900], noise = .6, trem = 24, t = 0, at = .15 }) {
    const c = this.c, T = c.currentTime + t, g = this.gain(0); g.gain.setValueAtTime(0, T); g.gain.linearRampToValueAtTime(vol, T + at); g.gain.setValueAtTime(vol, T + dur * .5); g.gain.exponentialRampToValueAtTime(.0008, T + dur); g.connect(o); const m = this.gain(.7); m.connect(g); const l = this.lfo(trem, .3, m.gain); l.stop(T + dur + .1);
    const s = c.createOscillator(); s.type = 'sawtooth'; s.frequency.setValueAtTime(f[0], T); for (let i = 1; i < f.length; i++) s.frequency.linearRampToValueAtTime(f[i], T + dur * i / (f.length - 1)); const n = this.src('pink'), ng = this.gain(noise * 2.4); n.connect(ng); for (const [i, F] of form.entries()) { const b = this.filt('bandpass', F, 2.2), k = this.gain(i ? .7 : 1.4); s.connect(b); ng.connect(b); b.connect(k); k.connect(m); } const lp = this.filt('lowpass', form[0] * .8, .7), lk = this.gain(.8); s.connect(lp); lp.connect(lk); lk.connect(m); s.start(T); s.stop(T + dur + .1); n.start(T); n.stop(T + dur + .1);
  }
  /** Голос животного: запись или, у выдуманных, синтез. an — сам зверь, чтобы пасть двигалась в такт. */
  async voice(name, pos, sc = 1, an = null) {
    const w = VOICE[name]; if (!w || !this.c || this.c.state !== 'running') return; const T = this.c.currentTime, who = an || name; for (const o of this.on) if (o.who === who) this.hush(o);
    if (SYN[w.s]) { const o = this.gain(w.v || 1); o.connect(this.at3(pos, w.far || 4.5)); const q = SYN[w.s](this, o, T); an?.call(q); return; }
    const e = await this.clip(w.s); if (!e || this.c.currentTime - T > 2.5) return; const k = (w.r || 1) * rr(.97, 1.03), p = this.at3(pos, w.far || 4.5); this.on.push(Object.assign(this.play(e.b, p, w.v || 1, k), { who, p, pos })); an?.call(e.b.duration / k, e.env, k);
  }
  /** Громкое событие в зале: гейзер, разряд, выстрел требушета. */
  event(k, pos) { const c = this.c; if (!c || c.state !== 'running') return; const o = this.at3(pos, k === 'treb' ? 14 : 9); SYN[k]?.(this, o, c.currentTime); }
  // ------------------------------------------------------------- интерфейс и шаги
  step(s, run) {
    if (!this.c) return; const v = (run ? .15 : .09) * rr(.8, 1.2);
    if (s === 'stone') { this.hiss({ f: rr(1500, 2300), q: 1.4, dur: .05, vol: v * .8 }); this.tone({ fr: [[0, 170], [.04, 90]], dur: .06, vol: v * .7 }); const g = this.gain(.5); g.connect(this.rev); this.hiss({ f: 1900, q: 1.5, dur: .04, vol: v * .6, out: g }); }
    else if (s === 'snow') { for (let i = 0; i < 4; i++) this.hiss({ f: rr(1800, 3600), q: 1.2, dur: .05, vol: v * .7, t0: this.c.currentTime + i * .022 }); } else if (s === 'sand') this.hiss({ f: rr(1500, 2200), q: .6, dur: .16, at: .04, vol: v * .7 }); else if (s === 'water') { this.hiss({ f: 900, f1: 2200, q: .8, dur: .2, vol: v * 1.1 }); this.tone({ fr: [[0, 300], [.1, 620]], dur: .1, vol: v * .3 }); } else if (s === 'wood') { this.tone({ fr: [[0, 210], [.05, 120]], dur: .08, vol: v * 1.6 }); this.hiss({ f: 1100, q: 1, dur: .04, vol: v * .6 }); }
    else { this.hiss({ kind: 'pink', f: rr(600, 1000), q: .6, dur: .11, at: .02, vol: v * 1.5 }); this.hiss({ f: rr(3200, 5200), q: .8, dur: .09, at: .02, vol: v * .35 }); }
  }
  ui(k) {
    if (!this.c) return; const T = this.c.currentTime, o = this.gain(1); o.connect(this.sfx); const s = this.gain(.4); o.connect(s); s.connect(this.rev);
    if (k === 'click') this.wood(880, .05, o, T); else if (k === 'open') { this.wood(520, .06, o, T); this.wood(780, .05, o, T + .07); } else if (k === 'close') { this.wood(700, .05, o, T); this.wood(470, .05, o, T + .06); } else if (k === 'new') [0, 4, 7, 12].forEach((n, i) => this.bell(mtof(76 + n), .06, o, T + i * .08)); else if (k === 'seed') [0, 4, 7, 11, 12, 16, 19, 24].forEach((n, i) => this.bell(mtof(69 + n), .08, o, T + i * .09)); else if (k === 'shot') { this.hiss({ f: 3000, q: .7, dur: .04, vol: .3, out: o }); this.hiss({ f: 1600, q: .8, dur: .06, vol: .25, out: o, t0: T + .09 }); } else if (k === 'door') this.hiss({ kind: 'pink', f: 260, f1: 1700, q: .7, dur: 1.1, at: .35, vol: .5, out: o }); else if (k === 'good') { this.bell(mtof(79), .07, o, T); this.bell(mtof(83), .07, o, T + .1); } else if (k === 'bad') this.tone({ type: 'triangle', fr: [[0, 260], [.25, 170]], dur: .3, vol: .10, out: o }); else if (k === 'jump') this.tone({ type: 'square', fr: [[0, 220], [.18, 620]], dur: .2, vol: .05, out: o }); else if (k === 'coin') { this.tone({ type: 'square', fr: [[0, 988]], dur: .08, vol: .05, out: o }); this.tone({ type: 'square', fr: [[0, 1319]], dur: .4, vol: .05, out: o, t0: T + .08, rel: .3 }); } else if (k === 'thump') { this.tone({ fr: [[0, 90], [.2, 32]], dur: .35, vol: .8, out: o }); this.hiss({ kind: 'brown', type: 'lowpass', f: 300, dur: .3, vol: .5, out: o }); } else if (k === 'splash') this.hiss({ kind: 'white', f: 700, f1: 2600, q: .6, dur: .5, at: .03, vol: .3, out: o });
  }
}
/** Голоса, которых в природе нет. Возвращают длительность. */
const SYN = {
  tesla(A, o, T) { let t = 0; while (t < 2.9) { const d = rr(.05, .32), g = A.gain(rr(.5, 1)); g.connect(o); A.tone({ type: 'sawtooth', fr: [[0, rr(96, 124)], [d, rr(90, 130)]], dur: d, vol: .22, at: .002, rel: .02, out: g, t0: T + t, q: ['highpass', 700, .6] }); for (let i = 0; i < d * 90; i++) A.hiss({ type: 'highpass', f: rr(1800, 5200), q: .8, dur: rr(.004, .02), vol: rr(.1, .55), at: .001, out: g, t0: T + t + R() * d }); t += d + rr(.01, .09); } return t; },
  geyser(A, o, T) { A.hiss({ kind: 'brown', type: 'lowpass', f: 420, f1: 130, dur: 14, vol: 1.1, at: 1.2, out: o }); A.hiss({ kind: 'pink', f: 700, f1: 2400, q: .4, dur: 13, vol: .55, at: 1.6, out: o }); A.hiss({ type: 'highpass', f: 2600, q: .4, dur: 12, vol: .13, at: 2.2, out: o }); return 14; },
  treb(A, o, T) { for (let i = 0; i < 7; i++) A.tone({ type: 'sawtooth', fr: [[0, rr(150, 230)], [.05, rr(80, 120)]], dur: .06, vol: .12, out: o, t0: T + i * .06, q: ['bandpass', rr(500, 900), 5] }); A.hiss({ kind: 'pink', f: 300, f1: 1300, q: .8, dur: .75, vol: .55, at: .4, out: o, t0: T + .1 }); A.tone({ fr: [[0, 92], [.3, 38]], dur: .5, vol: .9, at: .004, out: o, t0: T + .62 }); A.hiss({ kind: 'brown', type: 'lowpass', f: 700, f1: 90, dur: .5, vol: .7, out: o, t0: T + .62 }); return 1.4; },
  ent(A, o) { for (let i = 0; i < 4; i++) A.growl(o, { f: [62, 78, 55], dur: 1.1, vol: .5, form: [200, 460], trem: 9, noise: .25, t: i }); return 4.2; },
  droid(A, o, T) { let t = 0; for (let i = 0; i < 9; i++) { const f = rr(500, 2600), d = rr(.05, .2); A.tone({ type: pick(['sine', 'square']), fr: [[0, f], [d, f * rr(.5, 2)]], dur: d, vol: .18, out: o, t0: T + t }); t += d + rr(0, .05); } return t; },
  shroom(A, o, T) { for (let i = 0; i < 3; i++) A.growl(o, { f: [150, 210, 130], dur: .24, vol: .4, form: [500, 1100], trem: 30, noise: .3, t: i * .3, at: .03 }); return 1; },
};
