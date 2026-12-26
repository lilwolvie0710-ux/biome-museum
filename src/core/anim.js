// Процедурная анимация животных. В позе покоя у всех костей нулевой поворот:
// X>0 — нос вниз (нога назад), Y — рыскание, Z — крен.
import { clamp, lerp, ss, noise, TAU } from './util.js';
const { sin, cos, PI, max, min, abs } = Math;
const fr = x => x - Math.floor(x);
const wob = (t, s = 0) => noise(t, s * 7.3 + 3.1);            // плавный шум −1..1
const R = (b, x = 0, y = 0, z = 0) => b.rotation.set(x, y, z);

// опорная фаза: 1 впереди → −1 сзади; перенос: подъём 0..1
function step(ph, duty, o) {
  ph = fr(ph);
  if (ph < duty) { o.s = 1 - 2 * ph / duty; o.l = 0; } else { const q = (ph - duty) / (1 - duty); o.s = -cos(PI * q); o.l = sin(PI * q); }
  return o;
}
const S = { s: 0, l: 0 };
const WALK = [.25, .75, 0, .5], TROT = [.5, 0, 0, .5], GALL = [.44, .56, 0, .11]; // ПЛ, ПП, ЗЛ, ЗП

function gaitQuad(a, dt, o = {}) {
  const b = a.b, v = a.spd, H = a.hip, w = clamp(v / (H * .30)), k = v / max(H, .05);
  const run = ss(o.run0 ?? 2.6, o.run1 ?? 4.2, k), tr = ss(1.3, 2.1, k) * (1 - run);
  const A = (o.A ?? .30) + clamp(k * .055) * .9 + run * .16, duty = lerp(lerp(.66, .52, tr), .40, run);
  a.ph += dt * v / (2 * H * .92 * sin(A) / duty);
  const fx = (o.flex ?? 1) * (.75 + .55 * run + .2 * tr);
  for (let i = 0; i < 4; i++) {
    const off = lerp(lerp(WALK[i], TROT[i], tr), GALL[i], run); step(a.ph + off, duty, S);
    const s = S.s * A * w, l = S.l * w * fx, L = i % 2 ? 'R' : 'L', p = i < 2 ? 'fleg' : 'hleg';
    if (i < 2) { R(b[p + 1 + L], -s - l * .12); R(b[p + 2 + L], -l * .62 + max(0, -S.s) * .10 * w); R(b[p + 3 + L], l * 1.05); R(b[p + 4 + L], l * .55 + max(0, -S.s) * (1 - S.l) * .22 * w); }
    else { R(b[p + 1 + L], -s * 1.02 - l * .15); R(b[p + 2 + L], l * .78 - max(0, S.s) * .10 * w); R(b[p + 3 + L], -l * .92 + max(0, -S.s) * .16 * w); R(b[p + 4 + L], l * .60 + max(0, -S.s) * (1 - S.l) * .22 * w); }
  }
  const p1 = a.ph * TAU;
  a.bob = (-(1 - cos(A)) * H * .45 + abs(sin(p1)) * .018 * H * (1 + tr) + run * sin(p1 + .6) * .07 * H) * w;
  a.rollG = sin(p1) * .022 * w * (1 - run); a.pitchG = run * sin(p1 + 1.8) * .075 * w;
  R(b.spine, run * sin(p1 + .4) * .10 * w, sin(p1) * .035 * w, 0); R(b.hips, -run * sin(p1 + .4) * .16 * w, -sin(p1) * .045 * w, sin(p1) * .03 * w);
  return { w, run, p1 };
}
// голова и шея: взгляд, пастьба, дыхание
function neck(a, G, o = {}) {
  const b = a.b, t = a.t, g = a.gz, br = sin(t * 1.5 + a.seed) * .012;
  const nod = G ? sin(G.p1 * 2 + .5) * .035 * G.w : 0, y = a.ly * (1 - g * .85), p = a.lp * (1 - g);
  const chew = g > .5 ? sin(t * 7.5) * .5 + .5 : (o.chew ? max(0, wob(t * .15, a.seed)) * (sin(t * 6) * .5 + .5) : 0);
  const reach = a.grz || 0, sw = wob(t * .5, a.seed + 2) * .22 * g;
  R(b.neck1, reach * .52 * g + p * .30 + nod + br, y * .34 + sw, 0);
  R(b.neck2, reach * .28 * g + p * .30 - nod * .5, y * .30 + sw * .6, 0);
  R(b.head, reach * .20 * g + p * .40 - nod * .8 + wob(t * .35, a.seed) * .03 + (g > .5 ? sin(t * 3.7) * .035 : 0), y * .36, wob(t * .27, a.seed + 5) * .05 * (1 - g));
  R(b.jaw, chew * .10 + a.roar * .55);
}
function ears(a, k = 1) {
  const b = a.b, t = a.t, f = q => { const n = wob(t * .6 + q, a.seed + q); return n > .45 ? sin(t * 26) * (n - .45) * 1.6 : 0; };
  R(b.earL, 0, (wob(t * .4, a.seed) * .35 + f(1)) * k, 0); R(b.earR, 0, (wob(t * .4, a.seed + 9) * .35 - f(4)) * k, 0);
}
function tail(a, n, amp, sp, lag = .7, vert = 0, base = 0) {
  const t = a.t * sp + a.seed; for (let i = 1; i <= n; i++) { const q = a.b['tail' + i]; if (!q) break; R(q, (i === 1 ? base : 0) + sin(t * .7 - i * lag) * amp * vert, sin(t - i * lag) * amp * (.5 + i / n * .7), 0); }
}
const POSE = {
  lie: { cat: { fleg1: .42, fleg2: -1.86, fleg3: .05, fleg4: 1.40, hleg1: -.95, hleg2: 1.78, hleg3: -2.18, hleg4: 1.35 }, hoof: { fleg1: .55, fleg2: -1.95, fleg3: 2.85, fleg4: .35, hleg1: -.95, hleg2: 1.75, hleg3: -2.15, hleg4: .3 } },
  sit: { cat: { root: -.62, fleg1: .62, fleg2: -.02, fleg3: 0, fleg4: 0, hleg1: -.55, hleg2: 1.42, hleg3: -1.70, hleg4: 1.45, neck1: .32, head: .18 } },
};
export function applyPose(a, which, k) {
  const g = POSE[which], p = g[a.kind === 'hoof' ? 'hoof' : 'cat'] || g.cat;
  for (const n in p) for (const s of n.includes('leg') ? ['L', 'R'] : ['']) { const q = a.b[n + s]; q.rotation.x = q.rotation.x * (1 - k) + p[n] * k; if (n === 'root') a.poseP = p[n] * k; }
}

const K = {};
function quadruped(cfg) {
  return (a, dt) => {
    a.poseP = 0;
    const G = gaitQuad(a, dt, cfg), b = a.b, r = 1 - G.w;
    neck(a, G, cfg); ears(a, cfg.ear ?? 1);
    tail(a, 7, (cfg.tail ?? .2) * (.5 + .6 * a.mood), cfg.tsp ?? 1.2, cfg.lag ?? .6, cfg.tv ?? .25, cfg.tb ?? 0);
    R(b.chest, sin(a.t * 1.5 + a.seed) * .010 * r, a.ly * .06, 0);
    if (b.trunk1 && b.trunk1.isBone) {
      const t = a.t, g = a.gz, cy = max(0, sin(t * .45 + a.seed));
      for (let i = 1; i <= 6; i++) R(b['trunk' + i], sin(t * .8 - i * .55 + a.seed) * .10 + (g > .1 ? g * (cy * cy * -.42 * (i > 1 ? 1 : .2) + .05) : 0) - a.roar * .35, sin(t * .55 - i * .4 + a.seed) * .10, 0);
      const f = sin(t * 1.3 + a.seed) * .5 + .5; R(b.earL, 0, -f * .30, 0); R(b.earR, 0, f * .30, 0);
    }
    if (a.lie > .001) { applyPose(a, 'lie', a.lie); a.bob = a.bob * (1 - a.lie) - (a.lieY || 0) * a.lie; if (a.lieT) b.tail1.rotation.x += a.lieT * a.lie; }
    if (a.sit > .001) { applyPose(a, 'sit', a.sit); a.bob = a.bob * (1 - a.sit) - (a.sitY || 0) * a.sit; if (a.sitT) b.tail1.rotation.x += a.sitT * a.sit; }
    b.root.position.y = b.root.userData.y + a.bob; R(b.root, a.poseP + a.pitchG, 0, a.rollG);
    if (b.mleg1L && b.mleg1L.isBone) for (const s of ['L', 'R']) for (let i = 1; i <= 4; i++) b['mleg' + i + s].rotation.copy(b['fleg' + i + (s === 'L' ? 'R' : 'L')].rotation);
    if (b.wing1L && b.wing1L.isBone) { const f = sin(a.t * 1.1 + a.seed) * .06; R(b.wing1L, 0, 0, f); R(b.wing1R, 0, 0, -f); }
  };
}
K.cat = quadruped({ A: .30, tail: .30, tsp: 1.1, lag: .75, tv: .35 });
K.dog = quadruped({ A: .30, tail: .16, tsp: 1.6, lag: .5 });
K.bear = quadruped({ A: .30, tail: 0, ear: .7 });
K.hoof = quadruped({ A: .27, tail: .16, tsp: 2.1, lag: .5, chew: 1 });
K.elephant = quadruped({ A: .22, tail: .16, tsp: 1.4, flex: .8, run0: 6, run1: 9 });
K.small = quadruped({ A: .34, tail: .14, tsp: 1.8, run0: 4, run1: 7 });
K.ape = quadruped({ A: .26, tail: 0, ear: 0 });
K.roo = (a, dt) => {
  const b = a.b, v = a.spd, H = a.hip, w = clamp(v / (H * .5)); a.ph += dt * w * (1.5 + v * .12);
  const q = fr(a.ph), air = q > .34 ? sin((q - .34) / .66 * PI) : 0, cr = q <= .34 ? sin(q / .34 * PI) : 0;
  neck(a, null, { chew: 1 }); ears(a, 1.2);
  for (const s of ['L', 'R']) { R(b['hleg1' + s], (-air * .55 + cr * .35) * w); R(b['hleg2' + s], (-air * .1 + cr * .55) * w); R(b['hleg3' + s], (air * .65 - cr * .55) * w); R(b['hleg4' + s], air * .3 * w); R(b['fleg1' + s], .1 * w + wob(a.t * .5, a.seed + (s === 'L' ? 1 : 6)) * .10); R(b['fleg2' + s], -.15 * w); }
  tail(a, 6, .10, 1.0, .5, .3); const tl = b.tail1; tl.rotation.x += (air * -.30 + cr * .28) * w;
  R(b.root, (.10 * w + air * .12 * w), 0, 0); b.root.position.y = b.root.userData.y + (air * .42 * H * (1 + v * .05) - cr * .07 * H) * w;
};
K.sit = (a) => { const b = a.b, t = a.t; neck(a, null, { chew: 1 }); ears(a, .7); R(b.spine, sin(t * 1.2 + a.seed) * .015, wob(t * .15, a.seed) * .06); R(b.fleg1L, wob(t * .25, a.seed + 3) * .10); R(b.fleg1R, wob(t * .25, a.seed + 4) * .10); };
K.hang = (a) => { const b = a.b, t = a.t * .5; neck(a, null); for (const [n, i] of [['fleg1L', 1], ['fleg1R', 2], ['hleg1L', 3], ['hleg1R', 4]]) R(b[n], wob(t * .4, a.seed + i) * .16); R(b.root, wob(t * .2, a.seed) * .05, 0, sin(t * .7 + a.seed) * .05); };
K.stand = (a) => { const b = a.b, t = a.t; neck(a, null, { chew: 1 }); ears(a, .8); tail(a, 6, .16, 1.6, .6, .3); R(b.spine, sin(t * 1.7 + a.seed) * .02 + wob(t * .3, a.seed) * .05, wob(t * .22, a.seed + 2) * .16); for (const s of ['L', 'R']) { R(b['fleg1' + s], wob(t * .7, a.seed + (s === 'L' ? 1 : 8)) * .12); R(b['fleg2' + s], sin(t * 6) * .05 * max(0, wob(t * .2, a.seed))); } };
K.seal = (a, dt) => {
  const b = a.b, t = a.t, v = a.spd, w = clamp(v / .3); a.ph += dt * (1.1 + v) * w; const q = sin(a.ph * TAU);
  neck(a, null); for (const s of ['L', 'R']) { const m = s === 'L' ? 1 : -1; R(b['fleg1' + s], -q * .4 * w, 0, m * wob(t * .3, a.seed + m) * .10); R(b['hleg1' + s], 0, m * (.05 + wob(t * .4, a.seed + 3) * .10)); }
  R(b.spine, q * .10 * w, 0, 0); R(b.hips, -q * .14 * w); R(b.root, q * .06 * w, 0, wob(t * .15, a.seed) * .03); b.root.position.y = b.root.userData.y + max(0, q) * .06 * a.hip * w;
};
// ---------- птицы
K.bird = (a, dt) => {
  const b = a.b, t = a.t, v = a.spd, H = a.hip, w = clamp(v / (H * .3)), A = .42, duty = .60;
  a.ph += dt * v / (2 * H * .9 * sin(A) / duty);
  for (const [s, o] of [['L', 0], ['R', .5]]) { step(a.ph + o, duty, S); const l = S.l * w; R(b['leg1' + s], (-S.s * A) * w - l * .25); R(b['leg2' + s], l * .95); R(b['leg3' + s], -l * .55 + S.s * A * .7 * w * (1 - S.l)); }
  const p1 = a.ph * TAU, bobz = sin(p1 * 2) * .10 * w;
  // птицы переводят взгляд рывками
  const tk = Math.floor(t * .9 + a.seed), sy = noise(tk * 3.7, a.seed) * .8 * (1 - w) * (1 - a.gz), k = ss(0, .22, fr(t * .9 + a.seed)); a._hy = lerp(a._h0 ?? 0, sy, k); if (k >= 1) a._h0 = sy;
  const y = a.ly * .8 + a._hy * (1 - a.near), g = a.gz, pk = g * (.86 + .14 * max(0, sin(t * 5 + a.seed)));
  R(b.neck1, (a.grz || 0) * .55 * pk + bobz + a.lp * .3, y * .35, 0); R(b.neck2, (a.grz || 0) * .30 * pk - bobz * .6 + a.lp * .3, y * .3, 0); R(b.head, (a.grz || 0) * .15 * pk - bobz * .4 + a.lp * .4, y * .5, a._hy * .15);
  R(b.jaw, a.roar * .45 + (g > .5 ? max(0, sin(t * 9)) * .15 : 0));
  const fl = max(0, wob(t * .12, a.seed + 4) - .55) * 3 * (sin(t * 14) * .5 + .5) * (1 - w); R(b.wing1L, 0, 0, fl * .35 + a.roar * .25); R(b.wing1R, 0, 0, -fl * .35 - a.roar * .25);
  R(b.chest, sin(t * 1.8 + a.seed) * .012 + g * .22 * (a.grz ? 1 : 0), 0, sin(p1) * .03 * w); R(b.tail1, sin(t * 2.1 + a.seed) * .05, wob(t * .7, a.seed) * .08);
  if (b.leg1L.isBone && g > .01) for (const s of ['L', 'R']) b['leg1' + s].rotation.x -= g * .22;
  R(b.root, 0, 0, 0); b.root.position.y = b.root.userData.y + abs(sin(p1)) * .012 * H * w;
};
K.penguin = (a, dt) => { const b = a.b, t = a.t, v = a.spd, w = clamp(v / .15); a.ph += dt * (1.2 + v * 1.4) * w; const q = sin(a.ph * TAU); neck(a, null); const f = .10 + max(0, wob(t * .3, a.seed)) * .5 * (sin(t * 7) * .3 + .7) + .22 * w; R(b.wing1L, 0, 0, f); R(b.wing1R, 0, 0, -f); R(b.root, .03 * w, q * .14 * w, q * .15 * w); R(b.leg1L, -q * .45 * w); R(b.leg1R, q * .45 * w); b.root.position.y = b.root.userData.y + abs(q) * .012 * a.hip * w; };
const flap = (a, dt, rate, amp, glide) => { const g = glide ? ss(-.05, .25, wob(a.t * .16, a.seed)) : 0; a.ph += dt * rate * (1 - g * .7); const p = a.ph * TAU; const A = amp * (1 - g); return { p, A, g }; };
K.fly = (a, dt) => {
  const b = a.b, sz = a.size, F = flap(a, dt, clamp(1.6 / Math.sqrt(sz), .7, 5), .62, sz > .8), d = F.g * .10;
  for (const [s, m] of [['L', 1], ['R', -1]]) { R(b['wing1' + s], sin(F.p + 1.4) * F.A * .22, 0, m * (sin(F.p) * F.A + d)); R(b['wing2' + s], 0, m * max(0, cos(F.p)) * F.A * .18, m * (sin(F.p - .8) * F.A * .55 - d * .3)); R(b['wing3' + s], 0, 0, m * sin(F.p - 1.5) * F.A * .5); }
  R(b.tail1, wob(a.t * .5, a.seed) * .12, 0, wob(a.t * .4, a.seed + 3) * .2); R(b.neck1, 0, a.ly * .3); R(b.head, wob(a.t * .3, a.seed) * .15, a.ly * .4 + wob(a.t * .35, a.seed + 1) * .4);
  b.root.position.y = b.root.userData.y - sin(F.p) * F.A * .07 * sz;
};
K.bat = (a, dt) => { const b = a.b; a.ph += dt * 5; const p = a.ph * TAU; for (const [s, m] of [['L', 1], ['R', -1]]) { R(b['wing1' + s], 0, m * cos(p) * .2, m * sin(p) * .75); R(b['wing2' + s], 0, 0, m * sin(p - .9) * .5); R(b['wing3' + s], 0, 0, m * sin(p - 1.6) * .4); } b.root.position.y = b.root.userData.y - sin(p) * .05; };
K.flyer = (a, dt) => {
  const b = a.b, sz = a.size;
  if (a.mode !== 'path') { const q = wob(a.t * .25, a.seed) * .06, o = a.roar; for (const [s, m] of [['L', 1], ['R', -1]]) { for (const w of ['', 'r']) { if (!b[w + 'wing1' + s]?.isBone) continue; const e = w ? .8 : 1; R(b[w + 'wing1' + s], 0, m * (.55 - o * .4) * e, m * (.92 + q - o * .3)); R(b[w + 'wing2' + s], 0, m * (.35 - o * .3), m * (-1.62 + o * 1.3 - q)); R(b[w + 'wing3' + s], 0, m * .25, m * (-.62 + o * .5)); } R(b['leg1' + s], .05); } for (let i = 1; i <= 6; i++) { const n = b['neck' + i]; if (n?.isBone) R(n, sin(a.t * .7 - i * .5) * .03 - (i < 3 ? .10 : -.06) + a.lp * .06, a.ly * .2 + wob(a.t * .12 - i * .1, a.seed) * .07); } tail(a, 8, .16, .5, .5, .5); R(b.head, .12 + a.lp * .3, a.ly * .3); R(b.jaw, a.roar * .6 + max(0, wob(a.t * .12, a.seed + 2) - .5) * .4); b.root.position.y = b.root.userData.y + sin(a.t * 1.1) * .008 * sz; return; }
  const F = flap(a, dt, clamp(2.0 / Math.sqrt(sz), .35, 2), .55, true), d = F.g * .12;
  for (const [s, m] of [['L', 1], ['R', -1]]) for (const w of ['', 'r']) { const q = w ? .5 : 0, c = w ? .8 : 1; if (!b[w + 'wing1' + s]?.isBone) continue; R(b[w + 'wing1' + s], sin(F.p + 1.4 - q) * F.A * .16, 0, m * (sin(F.p - q) * F.A * c + d)); R(b[w + 'wing2' + s], 0, 0, m * (sin(F.p - .85 - q) * F.A * .6 * c - d * .6)); R(b[w + 'wing3' + s], 0, 0, m * sin(F.p - 1.6 - q) * F.A * .5 * c); }
  for (let i = 1; i <= 6; i++) { const n = b['neck' + i]; if (n?.isBone) R(n, sin(a.t * .8 - i * .5) * .035 + sin(F.p + i * .4) * .02, a.ly * .18 + wob(a.t * .2 - i * .1, a.seed) * .12); }
  tail(a, 8, .11, .9, .5, .5); R(b.head, wob(a.t * .3, a.seed) * .10, a.ly * .2); R(b.jaw, a.roar * .5 + max(0, wob(a.t * .15, a.seed + 2) - .4) * .5);
  for (const s of ['L', 'R']) R(b['leg1' + s], .55 + sin(F.p) * .06); b.root.position.y = b.root.userData.y - sin(F.p) * F.A * .05 * sz;
};
// ---------- рептилии
const sprawl = (a, dt, cfg) => {
  const b = a.b, t = a.t, v = a.spd, w = clamp(v / (a.size * .12)); a.ph += dt * v / (a.size * (cfg.st ?? .42)); const p = a.ph * TAU;
  for (const [n, o, m] of [['fleg', 0, 1], ['fleg', .5, -1], ['hleg', .5, 1], ['hleg', 0, -1]]) { const s = m > 0 ? 'L' : 'R'; step(a.ph + o, .6, S); const y = -m * S.s * (cfg.A ?? .5) * w; R(b[n + '1' + s], 0, y, m * S.l * .35 * w); R(b[n + '2' + s], 0, 0, -m * S.l * .30 * w); R(b[n + '3' + s], 0, -y * .5, 0); }
  const wv = cfg.wave ?? .12; R(b.chest, 0, sin(p) * wv * w); R(b.root, 0, -sin(p) * wv * .5 * w, 0);
  for (let i = 1; i <= 5; i++) R(b['tail' + i], 0, sin(p - i * .75) * wv * 1.5 * w + sin(t * .5 - i * .6 + a.seed) * .05 * (cfg.idle ?? 1));
  R(b.neck1, a.lp * .4 + sin(t * 1.1 + a.seed) * .02, a.ly * .4); R(b.head, a.lp * .4 + wob(t * .3, a.seed) * .06, a.ly * .4); R(b.jaw, a.roar * .5 + (cfg.gape ? ss(.1, .5, wob(t * .07, a.seed)) * .42 : max(0, wob(t * .4, a.seed) - .6) * .3));
  b.root.position.y = b.root.userData.y + sin(t * 1.2 + a.seed) * .004 * a.size;
};
K.croc = (a, dt) => sprawl(a, dt, { A: .42, wave: .10, gape: 1, st: .30 });
K.lizard = (a, dt) => sprawl(a, dt, { A: .55, wave: .16, st: .30 });
K.tortoise = (a, dt) => { const b = a.b, t = a.t, v = a.spd, w = clamp(v / .06); a.ph += dt * v / (a.size * .34); for (const [n, o, m] of [['fleg', 0, 1], ['fleg', .5, -1], ['hleg', .5, 1], ['hleg', 0, -1]]) { const s = m > 0 ? 'L' : 'R'; step(a.ph + o, .7, S); R(b[n + '1' + s], -S.s * .30 * w - S.l * .1 * w, -m * S.s * .18 * w, 0); R(b[n + '2' + s], S.l * .25 * w); } const g = a.gz; R(b.neck1, (a.grz || .6) * .6 * g + a.lp * .3 + wob(t * .2, a.seed) * .08, a.ly * .5); R(b.neck2, (a.grz || .6) * .2 * g, a.ly * .3); R(b.head, a.lp * .3 - .1 * g, a.ly * .3); R(b.jaw, g * max(0, sin(t * 3)) * .2); b.root.position.y = b.root.userData.y; };
K.turtle = (a, dt) => { const b = a.b; a.ph += dt * (.32 + a.spd * .16); const p = a.ph * TAU; for (const [s, m] of [['L', 1], ['R', -1]]) { R(b['fleg1' + s], cos(p) * .35, m * cos(p) * .28, m * sin(p) * .62); R(b['fleg2' + s], cos(p - .7) * .2, 0, m * sin(p - .8) * .42); R(b['fleg3' + s], 0, 0, m * sin(p - 1.5) * .35); R(b['hleg1' + s], 0, m * sin(p * .5) * .25, m * sin(p + 1) * .12); } R(b.neck1, sin(p) * .04 + a.lp * .3, a.ly * .3); R(b.head, 0, a.ly * .4); R(b.root, sin(p + .6) * .05); b.root.position.y = b.root.userData.y - sin(p) * .04 * a.size; };
K.frog = (a, dt) => { const b = a.b, t = a.t, br = sin(t * 9) * .02; R(b.chest, -.02 + br); R(b.head, a.lp * .3, a.ly * .3); R(b.jaw, br * 1.5 + a.roar * .15); const j = a.hop || 0, w = sin(j * PI); for (const s of ['L', 'R']) { R(b['hleg1' + s], w * .6, 0, 0); R(b['hleg2' + s], -w * .9); R(b['hleg3' + s], w * .6); R(b['fleg1' + s], w * .5); } b.root.position.y = b.root.userData.y + w * a.size * .9; };
const segs = a => a.nseg || (a.nseg = (() => { let n = 0; while (a.b['s' + (n + 1)]?.isBone) n++; return n; })());
K.snake = (a, dt) => { const b = a.b, n = segs(a), t = a.t; a.ph += dt * (a.spd / (a.size * .30) + .05); const p = a.ph * TAU, A = a.size * .045 * (.5 + .5 * clamp(a.spd * 4)); for (let i = 1; i <= n; i++) { const q = b['s' + i], u = i / n, e = 1 - ss(.8, 1, u) * .6; q.position.x = q.userData.x + sin(p + u * 9) * A * e; R(q, 0, cos(p + u * 9) * .38 * e * (A / (a.size * .045))); } R(b.head, a.lp * .3 + wob(t * .4, a.seed) * .06, a.ly * .3); R(b.jaw, a.roar * .8); };
K.coil = (a) => { const b = a.b, n = segs(a), t = a.t, al = .35 + .65 * a.near; for (let i = 1; i <= n; i++) { const u = i / n; if (i <= 2) R(b['s' + i], 0, sin(t * 70) * .22 * al, 0); else R(b['s' + i], sin(t * .9 + u * 3) * .012, 0, 0); } R(b['s' + n], a.lp * .2, a.ly * .2); R(b.head, sin(t * .8 + a.seed) * .06 + a.lp * .4, a.ly * .6 + sin(t * .6) * .10); R(b.jaw, a.near * .10); };
K.eel = (a, dt) => { const b = a.b, n = segs(a), t = a.t; a.ph += dt * (.35 + a.spd * .7); const p = a.ph * TAU; for (let i = 1; i <= n; i++) { const u = 1 - i / n, q = b['s' + i], A = a.size * .055 * (.15 + u * 1.3); q.position.x = q.userData.x + sin(p - u * 6.5) * A; R(q, 0, -cos(p - u * 6.5) * .42 * (.2 + u)); } R(b.head, a.lp * .3, a.ly * .4 + sin(p + .6) * .05); R(b.jaw, (.5 + .5 * sin(t * 1.9 + a.seed)) * .22 + a.near * .12); };
// ---------- членистоногие
const legsN = (a, dt, n, o = {}) => { const b = a.b, v = a.spd, w = clamp(v / (a.size * .1)); a.ph += dt * v / (a.size * .30); for (let i = 1; i <= n; i++) for (const [s, m] of [['L', 1], ['R', -1]]) { step(a.ph + ((i + (m > 0 ? 0 : 1)) % 2) * .5 + i * .04, .6, S); const id = wob(a.t * .5, a.seed + i * 3 + m) * .03; const d = o.side ? 0 : 1; R(b[`l${i}a${s}`], 0, -m * S.s * .30 * w * d, m * (S.l * .30 * w + id + (o.side ? m * S.s * .22 * w : 0))); R(b[`l${i}b${s}`], 0, 0, -m * S.l * .28 * w); } return w; };
K.spider = (a, dt) => { legsN(a, dt, 4); const b = a.b, t = a.t; for (const [s, m] of [['L', 1], ['R', -1]]) { R(b['palpa' + s], sin(t * 3 + m) * .10); R(b['palpb' + s], sin(t * 3.4 + m) * .14); } R(b.abd, sin(t * 1.1) * .04); b.root.position.y = b.root.userData.y + sin(t * 1.3 + a.seed) * .012 * a.size; };
K.scorpion = (a, dt) => { legsN(a, dt, 4); const b = a.b, t = a.t; for (let i = 1; i <= 6; i++) R(b['tail' + i], sin(t * .8 - i * .3 + a.seed) * .05 + a.near * .06, wob(t * .3, a.seed) * .05); R(b.sting, sin(t * 1.6) * .1); for (const [s, m] of [['L', 1], ['R', -1]]) { R(b['arm1' + s], 0, m * (wob(t * .35, a.seed + m) * .20), 0); R(b['arm2' + s], 0, m * wob(t * .4, a.seed + m + 4) * .2); R(b['claw' + s], 0, m * max(0, sin(t * 1.2 + m)) * .22); } };
K.crab = (a, dt) => { legsN(a, dt, 4, { side: 1 }); const b = a.b, t = a.t; for (const [s, m] of [['L', 1], ['R', -1]]) { R(b['arm1' + s], -max(0, sin(t * .9 + a.seed)) * .35, m * wob(t * .3, a.seed + m) * .15); R(b['arm2' + s], 0, m * .1); R(b['claw' + s], 0, m * max(0, sin(t * 2 + m)) * .3); } };
K.ant = (a, dt) => { legsN(a, dt, 3); const t = a.t; R(a.b.head, sin(t * 3 + a.seed) * .06, wob(t, a.seed) * .15); R(a.b.abd, sin(t * 2) * .03); };
// ---------- море
const tailwag = (a, dt, n, amp, rate, vert) => { a.ph += dt * rate * (.45 + a.spd * .55 / max(a.size * .5, .1)); const p = a.ph * TAU, b = a.b; for (let i = 1; i <= n; i++) { const v = sin(p - i * .75) * amp * (.35 + i / n * .85); vert ? R(b['s' + i], v, a.turn * -.12 / n * 3) : R(b['s' + i], 0, v - a.turn * .25 / n * 2); } vert ? R(b.head, -sin(p + .4) * amp * .25, a.turn * .2) : R(b.head, 0, -sin(p + .5) * amp * .30 + a.turn * .15); return p; };
K.fish = (a, dt) => { const p = tailwag(a, dt, 3, .30, 1.5), b = a.b; for (const [s, m] of [['L', 1], ['R', -1]]) R(b['pec' + s], 0, m * (.35 + sin(p * 1.3 + m) * .35), m * sin(p * 1.3) * .2); };
K.fast = (a, dt) => { tailwag(a, dt, 3, .22, 2.2); };
K.sunfish = (a, dt) => { a.ph += dt * .45; const p = a.ph * TAU, b = a.b, v = sin(p) * .42; R(b.fintop, 0, v * .7, 0); R(b.finbot, 0, v * .7, 0); R(b.s1, 0, -v * .10); R(b.s2, 0, -v * .2); for (const [s, m] of [['L', 1], ['R', -1]]) R(b['pec' + s], 0, m * sin(p * 2) * .4); };
K.shark = (a, dt) => { tailwag(a, dt, 4, .17, .75); const b = a.b, t = a.t; for (const [s, m] of [['L', 1], ['R', -1]]) R(b['pec' + s], sin(t * .6) * .05, 0, m * (wob(t * .3, a.seed) * .10 - a.turn * .2 * m)); R(b.jaw, max(0, wob(t * .1, a.seed)) * .18 + a.roar * .4); };
K.whale = (a, dt) => { const p = tailwag(a, dt, 4, a.size > 8 ? .13 : .17, a.size > 8 ? .55 : 1.1, true), b = a.b, t = a.t; R(b.fluke, sin(p - 3.7) * .32); for (const [s, m] of [['L', 1], ['R', -1]]) R(b['pec' + s], sin(t * .5) * .10, 0, m * (sin(t * .45 + a.seed) * .16)); R(b.jaw, max(0, wob(t * .12, a.seed + 1) - .3) * .3); };
K.manta = (a, dt) => { a.ph += dt * .36; const p = a.ph * TAU, b = a.b; for (const [s, m] of [['L', 1], ['R', -1]]) { R(b['wing1' + s], sin(p + 1.2) * .10, 0, m * (sin(p) * .30 + .04)); R(b['wing2' + s], sin(p + .6) * .08, 0, m * sin(p - .8) * .36); R(b['wing3' + s], 0, 0, m * sin(p - 1.6) * .40); } R(b.tail1, sin(p) * .05, wob(a.t * .3, a.seed) * .2); R(b.tail2, 0, wob(a.t * .3 - .4, a.seed) * .3); b.root.position.y = b.root.userData.y - sin(p) * .05 * a.size; };
K.seahorse = (a) => { const b = a.b, t = a.t; for (let i = 1; i <= 5; i++) R(b['tail' + i], sin(t * .7 - i * .4 + a.seed) * .10, 0); R(b.head, sin(t * .5) * .06, a.ly * .3); for (const [s, m] of [['L', 1], ['R', -1]]) R(b['pec' + s], 0, m * sin(t * 24) * .4); R(b.root, sin(t * .6 + a.seed) * .06, 0, sin(t * .45) * .04); b.root.position.y = b.root.userData.y + sin(t * .8 + a.seed) * .03; };
const arms = (a, n, ab, amp, sp, out) => { const b = a.b, t = a.t * sp; for (let i = 1; i <= n; i++) for (const [s, m] of [['L', 1], ['R', -1]]) for (let j = 0; j < ab.length; j++) { const q = b[`a${i}${ab[j]}${s}`]; if (!q?.isBone) continue; R(q, sin(t + i * 1.7 - j * .9 + a.seed) * amp * (.4 + j * .35), sin(t * .8 + i * 2.3 - j * .8) * amp * .6, m * (cos(t * .9 + i * 1.3 - j) * amp * .6 + (out || 0))); } };
K.octopus = (a) => { arms(a, 4, 'abcd', .20, 1.1); const p = sin(a.t * 1.6) * .5 + .5; a.b.mantle.scale?.setScalar(1 + p * .035); R(a.b.mantle, sin(a.t * .6) * .06, a.ly * .2, sin(a.t * .5) * .05); R(a.b.head, 0, a.ly * .2); };
K.squid = (a) => { arms(a, 5, 'abcd', .13, 1.2); const p = sin(a.t * 1.4) * .5 + .5; R(a.b.mantle, sin(a.t * .7) * .03, sin(a.t * .5) * .03); a.b.mantle.scale?.set(1 + p * .05, 1 + p * .05, 1); };
K.dumbo = (a, dt) => { a.ph += dt * .75; const p = a.ph * TAU, b = a.b; for (const [s, m] of [['L', 1], ['R', -1]]) { R(b['wing1' + s], 0, 0, m * (sin(p) * .55)); R(b['wing2' + s], 0, 0, m * sin(p - .8) * .55); } const q = sin(p * .5) * .5 + .5; for (let i = 1; i <= 4; i++) for (const [s, m] of [['L', 1], ['R', -1]]) for (const [j, c] of ['a', 'b', 'c'].entries()) { const e = b[`a${i}${c}${s}`]; if (e?.isBone) R(e, (i < 3 ? -1 : 1) * (q - .4) * .16 * (j + 1), 0, m * (q - .4) * .18 * (j + 1)); } b.root.position.y = b.root.userData.y - sin(p) * .06; };
K.angler = (a, dt) => { tailwag(a, dt, 2, .20, .8); const b = a.b, t = a.t; R(b.jaw, .10 + (sin(t * .8) * .5 + .5) * .16); R(b.lure1, sin(t * 1.1) * .12, sin(t * .8) * .16); R(b.lure2, sin(t * 1.1 - .8) * .2, sin(t * .8 - .7) * .22); for (const [s, m] of [['L', 1], ['R', -1]]) R(b['pec' + s], 0, m * sin(t * 3) * .3); };
// ---------- динозавры и сказочные
K.theropod = (a, dt) => {
  const b = a.b, t = a.t, v = a.spd, H = a.hip, w = clamp(v / (H * .22)), A = .34 + clamp(v / H * .05) * .5, duty = lerp(.62, .42, ss(2, 4, v / H));
  a.ph += dt * v / (2 * H * .95 * sin(A) / duty); const p1 = a.ph * TAU;
  for (const [s, o] of [['L', 0], ['R', .5]]) { step(a.ph + o, duty, S); const l = S.l * w; R(b['hleg1' + s], -S.s * A * w - l * .28); R(b['hleg2' + s], l * .85 - max(0, S.s) * .1 * w); R(b['hleg3' + s], -l * .85 + max(0, -S.s) * .2 * w); R(b['hleg4' + s], l * .8 + (1 - S.l) * S.s * A * .5 * w); }
  for (let i = 1; i <= 5; i++) R(b['tail' + i], sin(p1 * 2 - i * .5) * .02 * w + sin(t * .7 - i * .4) * .02, sin(p1 - i * .5) * .07 * w + sin(t * .5 - i * .5 + a.seed) * .05);
  R(b.chest, sin(t * 1.1 + a.seed) * .015 - a.roar * .10, sin(p1) * .03 * w); R(b.neck1, a.lp * .3 - a.roar * .15, a.ly * .35); R(b.neck2, a.lp * .3 + sin(p1 * 2) * .03 * w, a.ly * .3); R(b.head, a.lp * .3 + wob(t * .4, a.seed) * .06 - a.roar * .2, a.ly * .35); R(b.jaw, a.roar * .55 + max(0, wob(t * .2, a.seed + 1)) * .10);
  for (const [s, m] of [['L', 1], ['R', -1]]) { R(b['arm1' + s], wob(t * .7, a.seed + m) * .16); R(b['arm2' + s], wob(t * .9, a.seed + m + 3) * .2); }
  R(b.root, 0, 0, sin(p1) * .035 * w); b.root.position.y = b.root.userData.y + (abs(sin(p1)) * .02 - .012) * H * w;
};
K.sauropod = (a, dt) => { const G = gaitQuad(a, dt, { A: .20, flex: .7, run0: 9, run1: 12 }), b = a.b, t = a.t * .5, g = a.gz; for (let i = 1; i <= 5; i++) { R(b['neck' + i], sin(t * .8 - i * .35 + a.seed) * .045 + g * .10 + a.lp * .12, sin(t * .5 - i * .4 + a.seed) * .09 * (1 - a.near) + a.ly * .14); R(b['tail' + i], 0, sin(t * .7 - i * .5) * .08); } R(b.head, a.lp * .3 - g * .2, a.ly * .3); R(b.jaw, (sin(a.t * 3) * .5 + .5) * .10); b.root.position.y = b.root.userData.y + a.bob; R(b.root, 0, 0, a.rollG); return G; };
K.ent = (a, dt) => { const b = a.b, t = a.t * .6, v = a.spd, w = clamp(v / .5); a.ph += dt * v / 3.2; const p = a.ph * TAU; for (const [s, m] of [['L', 1], ['R', -1]]) { const q = sin(p + (m > 0 ? 0 : PI)); R(b['leg1' + s], -q * .32 * w); R(b['leg2' + s], max(0, cos(p + (m > 0 ? 0 : PI))) * .45 * w); R(b['arm1' + s], q * .22 * w + wob(t * .3, a.seed + m) * .14, 0, m * (.04 + wob(t * .25, a.seed + m * 2) * .08)); R(b['arm2' + s], -.10 + wob(t * .35, a.seed + m * 3) * .18); R(b['hand' + s], wob(t * .5, a.seed + m * 5) * .2); } R(b.spine, 0, sin(t * .5) * .05, sin(p) * .04 * w); R(b.chest, sin(t) * .012, a.ly * .2); R(b.head, a.lp * .3, a.ly * .5, sin(t * .4) * .04); R(b.jaw, a.roar * .2 + max(0, wob(t * .8, a.seed)) * .06); b.root.position.y = b.root.userData.y; };
K.shroom = (a, dt) => { const b = a.b, w = clamp(a.spd / .3); a.ph += dt * (1.6 * w + .01); const q = sin(a.ph * TAU); R(b.root, 0, 0, q * .14 * w); R(b.head, sin(a.t * 2 + a.seed) * .02, a.ly * .3); R(b.leg1L, -q * .5 * w); R(b.leg1R, q * .5 * w); b.root.position.y = b.root.userData.y + abs(q) * .05 * w; };

export const ANIM = K;
export const BONES = (() => { const o = ['root', 'hips', 'spine', 'chest', 'neck1', 'neck2', 'neck3', 'neck4', 'neck5', 'neck6', 'head', 'jaw', 'mantle', 'abd', 'sting', 'fluke', 'lure1', 'lure2', 'fintop', 'finbot']; for (let i = 1; i <= 8; i++) o.push('tail' + i); for (let i = 1; i <= 6; i++) o.push('trunk' + i); for (let i = 1; i <= 12; i++) o.push('s' + i); const pr = ['ear', 'pec', 'hand', 'claw', 'arm1', 'arm2', 'palpa', 'palpb']; for (let i = 1; i <= 4; i++) { pr.push('fleg' + i, 'hleg' + i, 'mleg' + i, 'leg' + i, 'wing' + i, 'rwing' + i, `l${i}a`, `l${i}b`); } for (const p of pr) o.push(p + 'L', p + 'R'); return o; })();
