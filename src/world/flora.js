import * as THREE from 'three';
import { Geo, V3, rng, TAU, lerp, clamp, ss, noise, fbm, M } from '../core/util.js';
import { patch } from '../core/mat.js';

const UP = V3(0, 1, 0), WH = new THREE.Color(1, 1, 1);
const { sin, cos, PI, max, min, abs, pow, sqrt } = Math;
const dirOf = (az, el) => V3(sin(az) * cos(el), sin(el), cos(az) * cos(el));

// ------------------------------------------------------------ материалы
export function leafMat(map, o = {}) {
  const m = new THREE.MeshLambertMaterial({ map, side: THREE.DoubleSide, vertexColors: true, alphaTest: .42, color: o.color || '#ffffff' });
  m.alphaToCoverage = true;
  if (o.emissive) { m.emissive = new THREE.Color(o.emissive); m.emissiveMap = map; m.emissiveIntensity = o.ei ?? 1; }
  return patch(m, { wind: o.wind || 'tree', foliage: o.trans ?? .8, cut: o.cut || 512, caus: o.caus, id: 'leaf' + (o.id || ''), ...(o.patch || {}) });
}
export function surfMat(t, o = {}) {
  const m = new THREE.MeshStandardMaterial({ map: t?.a || null, normalMap: t?.n || null, vertexColors: o.vc ?? true, color: o.color || '#ffffff', roughness: o.rough ?? .95, metalness: o.metal ?? 0, side: o.side || THREE.FrontSide });
  m.envMapIntensity = o.env ?? .5; if (t && o.bump !== undefined) m.normalScale.set(o.bump, o.bump);
  if (o.emissive) { m.emissive = new THREE.Color(o.emissive); m.emissiveIntensity = o.ei ?? 1; }
  return patch(m, { wind: o.wind, caus: o.caus, id: 'surf' + (t ? 1 : 0) + (o.id || ''), fRough: t ? 'roughnessFactor *= texture2D(normalMap, vNormalMapUv).b;' : undefined, ...(o.patch || {}) });
}

// ------------------------------------------------------------ листовые карточки
const LX = { aWind: 2 };
/** Карточка листвы: от base вдоль d, вокруг оси повёрнута на roll. Нормали — от центра кроны. */
function card(G, base, d, L, W, roll, cc, col, sway, r, bend = .25) {
  const s = V3().crossVectors(d, abs(d.y) > .95 ? V3(1, 0, 0) : UP).normalize().applyAxisAngle(d, roll), n = V3().crossVectors(s, d).normalize();
  const ph = .05 + r() * .95, o = G.count; const q = V3(), nn = V3();
  for (let i = 0; i <= 2; i++) for (let j = 0; j <= 1; j++) {
    const u = i / 2; q.copy(base).addScaledVector(d, u * L).addScaledVector(s, (j - .5) * W).addScaledVector(n, -bend * u * u * L);
    nn.copy(q).sub(cc).normalize().multiplyScalar(.85).addScaledVector(UP, .35).addScaledVector(n, .15).normalize();
    G.vert(q.x, q.y, q.z, nn.x, nn.y, nn.z, j, u, col); G.x.aWind.push(sway * (.6 + .4 * u), u > 0 ? ph : 0);
  }
  G.i.push(o, o + 1, o + 2, o + 2, o + 1, o + 3, o + 2, o + 3, o + 4, o + 4, o + 3, o + 5);
}
/** Длинный лист-лента (пальма, папоротник, банан). */
export function frond(G, base, az, el, L, W, droop, col, sway, seg = 6, fold = .35, tw = 0, r = Math.random) {
  const d = dirOf(az, el), s = V3(cos(az), 0, -sin(az)), o = G.count, p = V3(), t = V3(), pr = V3(), n = V3(), ss_ = V3(), ph = .05 + r() * .95;
  for (let i = 0; i <= seg; i++) {
    const u = i / seg; p.copy(base).addScaledVector(d, u * L); p.y -= droop * u * u * L; const back = droop * u * u * .30 * L; p.x -= sin(az) * back; p.z -= cos(az) * back;
    if (i === 0) t.copy(d); else t.copy(p).sub(pr).normalize(); pr.copy(p);
    ss_.copy(s).applyAxisAngle(t, tw * u); n.crossVectors(t, ss_).normalize(); if (n.y < 0) n.negate();
    for (let j = 0; j < 3; j++) { const v = j - 1; const x = p.x + ss_.x * v * W * .5 - n.x * abs(v) * W * fold * .5, y = p.y + ss_.y * v * W * .5 - n.y * abs(v) * W * fold * .5, z = p.z + ss_.z * v * W * .5 - n.z * abs(v) * W * fold * .5; const nn = V3().copy(n).addScaledVector(ss_, v * fold * .8).addScaledVector(UP, .25).normalize(); G.vert(x, y, z, nn.x, nn.y, nn.z, j / 2, .004 + u * .992, col); G.x.aWind.push(sway * u * u, u > .2 ? ph : 0); }
  }
  for (let i = 0; i < seg; i++) for (let j = 0; j < 2; j++) { const a = o + i * 3 + j; G.i.push(a, a + 1, a + 3, a + 3, a + 1, a + 4); }
}
const tint = (r, k = .16, warm = 0) => { const v = 1 + (r() - .5) * 2 * k; return new THREE.Color(v * (1 + warm * r()), v, v * (1 - r() * .12)); };
const vcol = v => new THREE.Color(v, v, v);

// ------------------------------------------------------------ виды деревьев
export const TREES = {
  oak: { bark: 'bark_oak', leaf: 'oak', h: [10, 13], r: .42, bare: .26, n: [9, 5], el: [.25, .95], len: .52, card: 1.95, k: 3, wob: .35, crown: .9 },
  broad: { bark: 'bark_smooth', leaf: 'broad', h: [11, 15], r: .33, bare: .34, n: [9, 5], el: [.45, 1.1], len: .42, card: 1.9, k: 3, wob: .2, crown: 1.1 },
  maple: { bark: 'bark_oak', leaf: 'maple', h: [9, 12], r: .30, bare: .28, n: [9, 5], el: [.4, 1.05], len: .45, card: 1.8, k: 3, wob: .2, crown: 1.05 },
  birch: { bark: 'bark_birch', leaf: 'birch', h: [11, 15], r: .17, bare: .34, n: [13, 3], el: [.5, 1.0], len: .26, card: 1.6, k: 3, wob: .12, crown: 1.6, droop: .5 },
  acacia: { bark: 'bark_oak', leaf: 'acacia', h: [6.5, 8.5], r: .24, umbrella: 1, n: [7, 6], len: .74, card: 1.75, k: 4, wob: .4 },
  euca: { bark: 'bark_euca', leaf: 'euca', h: [12, 17], r: .34, bare: .45, n: [8, 6], el: [.55, 1.15], len: .40, card: 2.3, k: 4, wob: .35, crown: 1, tuft: 1 },
  jungle: { bark: 'bark_smooth', leaf: 'jungle', h: [13, 18], r: .32, bare: .5, n: [8, 5], el: [.2, .9], len: .36, card: 2.3, k: 3, wob: .2, crown: .85 },
  kapok: { bark: 'bark_smooth', leaf: 'jungle', h: [24, 28], r: .85, bare: .66, n: [9, 6], el: [.12, .7], len: .40, card: 3.6, k: 3, wob: .12, crown: .6, buttress: 6 },
  mangrove: { bark: 'bark_smooth', leaf: 'mangrove', h: [6, 8.5], r: .20, bare: .45, n: [8, 4], el: [.2, .8], len: .50, card: 1.6, k: 3, wob: .4, crown: .8, stilt: 9 },
  willow: { bark: 'bark_oak', leaf: 'broad', h: [9, 11], r: .42, bare: .25, n: [9, 4], el: [.35, .9], len: .46, card: 1.5, k: 2, wob: .3, crown: .9, hang: 'willow' },
  baobab: { bark: 'bark_smooth', leaf: 'broad', h: [11, 13], r: 1.75, baobab: 1, n: [11, 5], el: [.25, .9], len: .34, card: 1.25, k: 2, wob: .3, crown: .7 },
  grandidier: { bark: 'bark_smooth', leaf: 'broad', h: [14, 17], r: 1.12, baobab: 1, n: [12, 5], el: [.05, .55], len: .24, card: 1.2, k: 3, wob: .25, crown: .7 },
  spruce: { bark: 'bark_pine', leaf: 'spruce', h: [11, 17], r: .22, conifer: 1, w: .20, card: 1, droop: .32, step: .52, low: .10 },
  fir: { bark: 'bark_pine', leaf: 'spruce', h: [8, 12], r: .20, conifer: 1, w: .25, card: 1, droop: .10, step: .50, low: .06 },
  larch: { bark: 'bark_pine', leaf: 'larch', h: [10, 15], r: .20, conifer: 1, w: .19, card: 1, droop: .06, step: .75, low: .16 },
  pine: { bark: 'bark_pine', leaf: 'pine', h: [13, 18], r: .30, bare: .55, n: [10, 4], el: [.1, .85], len: .30, card: 1.8, k: 3, wob: .15, crown: .8, tuft: 1 },
  dead: { bark: 'bark_oak', h: [5, 8], r: .22, bare: .3, n: [8, 4], el: [.3, 1.0], len: .42, wob: .5, crown: 1 },
  sakura: { bark: 'bark_oak', leaf: 'broad', h: [5, 7], r: .22, bare: .25, n: [8, 5], el: [.35, .95], len: .5, card: 1.4, k: 3, wob: .4, crown: .9 },
};

export function growTree(type, seed = 1, lod = 1) {
  const S = TREES[type], r = rng(seed * 131 + 7), h = r.range(...S.h), R0 = S.r * (h / ((S.h[0] + S.h[1]) / 2));
  const B = new Geo(LX), L = new Geo(LX); const cards = [];
  const sway = y => pow(clamp(y / h), 1.6) * .8;
  const pushB = n0 => { for (let i = n0; i < B.count; i++) { B.x.aWind[i * 2] = sway(B.p[i * 3 + 1]); B.x.aWind[i * 2 + 1] = 0; } };
  const seg0 = lod > .6 ? 10 : 6, seg1 = lod > .6 ? 6 : 4, vl = .9;
  if (S.conifer) {
    const pts = [], rad = []; for (let i = 0; i <= 8; i++) { const u = i / 8; pts.push(V3(noise(u * 2, seed) * .10 * u, u * h - .2, noise(u * 2, seed + 9) * .10 * u)); rad.push(R0 * pow(1 - u, .85) * (1 + .6 * pow(1 - u, 12)) + .012); }
    B.tube(pts, rad, vcol(.95), seg0, vl); pushB(0);
    const st = S.step / (lod > .6 ? 1 : .6); let az = r() * TAU;
    for (let y = h * S.low; y < h * .985; y += st * (1 - .45 * y / h)) {
      const u = y / h, W = h * S.w * pow(1 - u, .82) * (.35 + .65 * ss(S.low - .02, S.low + .16, u)) + .18, n = lod > .6 ? 6 : 4; az += .55;
      for (let i = 0; i < n; i++) {
        const a = az + i / n * TAU + (r() - .5) * .35, len = W * r.range(.85, 1.15), el = lerp(-S.droop, .75, pow(u, 3)) + (r() - .5) * .12;
        const b = V3(sin(a) * R0 * .2, y + (r() - .5) * st * .5, cos(a) * R0 * .2), d = dirOf(a, el), c = tint(r, .16); const dk = .62 + .38 * u; c.multiplyScalar(dk + .1);
        card(L, b, d, len * 1.06, len * .92, 0, V3(0, y - len * .6, 0), c, sway(y) + .15, r, S.droop > .2 ? .10 : -.08);
        if (lod > .6 || i % 2) card(L, b, d, len, len * .60, (r() < .5 ? 1 : -1) * r.range(.7, 1.1), V3(0, y - len * .6, 0), c, sway(y) + .15, r, .12);
      }
    }
    card(L, V3(0, h * .93, 0), V3(0, 1, 0), h * .10, h * .05, 0, V3(0, h * .8, 0), WH, 1, r, 0); card(L, V3(0, h * .93, 0), V3(0, 1, 0), h * .10, h * .05, PI / 2, V3(0, h * .8, 0), WH, 1, r, 0);
    return { bark: B.build(), leaf: L.build(), h, r: R0, S };
  }
  // ствол
  const lean = (r() - .5) * .16 * (S.wob * 3), la = r() * TAU, th = S.umbrella ? h * .52 : h * (S.baobab ? .74 : .93), N = 9, pts = [], rad = [];
  for (let i = 0; i <= N; i++) { const u = i / N; pts.push(V3(sin(la) * lean * u * h * .5 + noise(u * 2.4, seed) * S.wob * u * 1.2, u * th - .25 * (i === 0), cos(la) * lean * u * h * .5 + noise(u * 2.4, seed + 5) * S.wob * u * 1.2)); const fl = 1 + .55 * pow(1 - u, 9); rad.push(S.baobab ? R0 * (1.0 + .10 * sin(u * 7) - .52 * pow(u, 3)) * (1 + .25 * pow(1 - u, 10)) : R0 * fl * lerp(1, S.umbrella ? .6 : .22, pow(u, .85))); }
  B.tube(pts, rad, vcol(1), S.baobab ? 22 : seg0, vl);
  if (S.buttress) for (let i = 0; i < S.buttress; i++) { const a = i / S.buttress * TAU + r() * .4, H = r.range(2.4, 4.0), W = r.range(1.6, 2.6); const o = B.count, sd = V3(cos(a), 0, -sin(a)), out = V3(sin(a), 0, cos(a)); const K = 6; for (let k = 0; k <= K; k++) { const u = k / K, ow = R0 * .8 + W * pow(1 - u, 2.2), y = u * H - .25, tk = .10 + .10 * (1 - u); for (const sgn of [-1, 1]) { B.vert(out.x * ow + sd.x * tk * sgn, y, out.z * ow + sd.z * tk * sgn, sd.x * sgn * .9 + out.x * .4, .15, sd.z * sgn * .9 + out.z * .4, (ow + sgn * tk) * .8, y * .8, vcol(.95)); B.x.aWind.push(0, 0); B.vert(sd.x * tk * 1.6 * sgn, y, sd.z * tk * 1.6 * sgn, sd.x * sgn, .1, sd.z * sgn, 0, y * .8, vcol(.75)); B.x.aWind.push(0, 0); } } for (let k = 0; k < K; k++) { const q = o + k * 4; B.i.push(q, q + 4, q + 1, q + 1, q + 4, q + 5, q + 2, q + 3, q + 6, q + 6, q + 3, q + 7, q, q + 2, q + 4, q + 4, q + 2, q + 6); } }
  if (S.stilt) for (let i = 0; i < S.stilt; i++) { const a = i / S.stilt * TAU + r() * .5, y = r.range(.9, 2.2), W = r.range(1.0, 2.2); const c = []; for (let k = 0; k <= 6; k++) { const u = k / 6; c.push(V3(sin(a) * W * sin(u * PI / 2), y * cos(u * PI / 2 * .98) - .5 * u, cos(a) * W * sin(u * PI / 2))); } B.tube(c, c.map((_, k) => .055 - .02 * k / 6), vcol(.8), 5, vl); }
  pushB(0);
  const top = pts[N], at = u => { const f = clamp(u) * N, i = min(N - 1, Math.floor(f)); return V3().lerpVectors(pts[i], pts[i + 1], f - i); };
  const cc = V3(top.x * .7, S.umbrella ? h * .55 : h * .58, top.z * .7);
  const leafs = (b, d, y, sz, k) => { for (let i = 0; i < k; i++) { const e = d.clone().add(V3((r() - .5) * 1.5, S.umbrella ? -d.y + r() * .22 : (r() - .5) * 1.1 + (S.tuft ? .3 : .05) - (S.droop || 0) * .6, (r() - .5) * 1.5)).normalize(); const s = sz * r.range(.78, 1.25); const c = tint(r, .15, .06); c.multiplyScalar(.62 + .42 * clamp((b.distanceTo(cc)) / (h * .38))); cards.push(1); card(L, b, e, s, s, S.umbrella ? (r() - .5) * .7 : r() * TAU, cc, c, sway(y) + .2, r, S.umbrella ? .06 : .22); } };
  const branch = (b, d, len, rr, lv) => {
    const n = lv === 1 ? 6 : 4, P = [b.clone()], q = d.clone(), up = S.umbrella ? (lv === 1 ? .06 : -.02) : S.baobab ? .05 : (S.droop ? -.10 : .035);
    for (let i = 1; i <= n; i++) { q.add(V3((r() - .5) * S.wob * .7, up + (r() - .5) * S.wob * .35, (r() - .5) * S.wob * .7)).normalize(); P.push(P[i - 1].clone().addScaledVector(q, len / n)); }
    const n0 = B.count; if (lod > .6 || lv === 1) B.tube(P, P.map((_, i) => rr * lerp(1, .28, i / n)), vcol(.92), lv === 1 ? seg1 : 4, vl); pushB(n0);
    if (lv === 1) {
      const m = Math.round(S.n[1] * (lod > .6 ? 1 : .7)); for (let i = 0; i < m; i++) { const u = lerp(.34, 1, (i + r() * .6) / m), k = min(n - 1, Math.floor(u * n)), bb = V3().lerpVectors(P[k], P[k + 1], u * n - k); const e = P[k + 1].clone().sub(P[k]).normalize().add(V3((r() - .5) * 1.7, (r() - .5) * (S.umbrella ? .35 : 1.1) + .12, (r() - .5) * 1.7)).normalize(); branch(bb, e, len * r.range(.34, .55), rr * .42, 2); }
      if (S.leaf) leafs(P[n], q, P[n].y, S.card * (lod > .6 ? 1 : 1.35), max(1, Math.round(S.k * lod)));
    } else if (S.leaf) { const sz = S.card * (lod > .6 ? 1 : 1.45); leafs(P[n], q, P[n].y, sz, max(1, Math.round(S.k * lod))); if (!S.tuft && lod > .6) leafs(P[2], q, P[2].y, sz * .85, 1); if (S.hang) cards.hang = (cards.hang || []).concat([P[n], P[2]]); }
  };
  const n1 = S.n[0]; let az = r() * TAU;
  for (let i = 0; i < n1; i++) {
    az += 2.399 + (r() - .5) * .5; const u = (i + r() * .5) / n1;
    if (S.umbrella) { const el = r.range(.55, .95), b = at(lerp(.72, 1, u)); branch(b, dirOf(az, el), h * S.len * r.range(.62, 1), R0 * .42, 1); }
    else { const y = lerp(S.bare ?? .3, 1, pow(u, S.crown > 1.3 ? 1 : .85)), b = at(S.baobab ? lerp(.86, 1, u) : y), el = lerp(S.el[0], S.el[1], u) + (r() - .5) * .3, sh = S.baobab ? 1 : pow(sin(PI * clamp(lerp(.30, .95, u))), .7); branch(b, dirOf(az, el), h * S.len * sh * r.range(.8, 1.15), rad[min(N, Math.round(y * N))] * (S.baobab ? .30 : .55) + .02, 1); }
  }
  if (S.leaf && !S.baobab) leafs(top, V3(0, 1, 0), h, S.card * 1.05, 4);
  let hang = null; if (cards.hang) { const H = new Geo(LX); for (const p of cards.hang) for (let k = 0; k < 2; k++) { const a = r() * TAU, w = r.range(1.3, 1.9), l = min(p.y - .6, r.range(2.4, 4.4)); const o = H.count, sx = cos(a) * w / 2, sz = sin(a) * w / 2, nx = p.x - cc.x, nz = p.z - cc.z, nl = Math.hypot(nx, nz) || 1; for (let i = 0; i <= 3; i++) for (const j of [-1, 1]) { const u = i / 3; H.vert(p.x + sx * j, p.y + .3 - u * l, p.z + sz * j, nx / nl * .8, .55, nz / nl * .8, (j + 1) / 2, 1 - u, tint(r, .12)); H.x.aWind.push(.3 + u * 1.2, u > 0 ? .5 : 0); } for (let i = 0; i < 3; i++) { const q = o + i * 2; H.i.push(q, q + 2, q + 1, q + 1, q + 2, q + 3); } } hang = H.build(); }
  return { bark: B.build(), leaf: S.leaf ? L.build() : null, hang, h, r: R0, S };
}

/** Пальмы, бананы, папоротники, саговники: розетка лент на стволе. */
export function growPalm(kind, seed = 1, lod = 1) {
  const K = { palm: { card: 'palm', h: [6, 9], r: .16, n: 20, L: [2.6, 3.4], W: .95, droop: .55, el: [-.35, 1.25], bark: 'bark_palm' }, coconut: { card: 'palm', h: [6.5, 9], r: .15, n: 20, L: [2.8, 3.6], W: 1.0, droop: .6, el: [-.45, 1.2], bark: 'bark_palm', lean: .32 }, date: { card: 'palm', h: [5, 7.5], r: .22, n: 30, L: [2.4, 3.0], W: .75, droop: .42, el: [-.7, 1.3], bark: 'bark_palm' }, treefern: { card: 'fern', h: [2.6, 4.6], r: .12, n: 16, L: [1.9, 2.6], W: .85, droop: .5, el: [.05, .95], bark: 'bark_palm' }, fern: { card: 'fern', h: [0, 0], n: 11, L: [.7, 1.1], W: .34, droop: .45, el: [.35, 1.2] }, bigfern: { card: 'fern', h: [0, 0], n: 13, L: [1.2, 1.8], W: .55, droop: .5, el: [.35, 1.2] }, cycad: { card: 'cycad', h: [.5, 1.2], r: .20, n: 24, L: [1.1, 1.6], W: .42, droop: .38, el: [0, 1.25], bark: 'bark_palm' }, banana: { card: 'banana', h: [1.4, 2.2], r: .12, n: 9, L: [1.9, 2.6], W: .95, droop: .5, el: [.35, 1.3], bark: 'bark_palm', green: 1, fold: .22 }, taro: { card: 'taro', h: [0, 0], n: 8, L: [.7, 1.1], W: .72, droop: .35, el: [.3, 1.0], stem: 1 }, monstera: { card: 'monstera', h: [0, 0], n: 9, L: [.8, 1.2], W: .95, droop: .4, el: [.2, .95], stem: 1 }, glowfern: { card: 'glowfern', h: [0, 0], n: 12, L: [1.0, 1.8], W: .42, droop: .45, el: [.35, 1.2] }, glowleaf: { card: 'glowleaf', h: [0, 0], n: 7, L: [1.2, 2.0], W: 1.35, droop: .35, el: [.35, 1.1], stem: 1 } }[kind];
  const r = rng(seed * 71 + 3), h = r.range(...K.h), B = new Geo(LX), L = new Geo(LX); let top = V3(0, h, 0);
  if (h > 0) { const a = r() * TAU, ln = (K.lean || .10) * r.range(.5, 1.3), pts = [], rad = []; for (let i = 0; i <= 8; i++) { const u = i / 8; pts.push(V3(sin(a) * ln * h * u * u, u * h - .15 * (i === 0), cos(a) * ln * h * u * u)); rad.push(K.r * (1.25 - .4 * u + .5 * pow(1 - u, 8))); } B.tube(pts, rad, K.green ? new THREE.Color('#9fbf6a') : vcol(1), lod > .6 ? 9 : 6, .8, true); for (let i = 0; i < B.count; i++) { B.x.aWind[i * 2] = pow(max(0, B.p[i * 3 + 1] / h), 2) * .5; } top = pts[8]; }
  const n = Math.round(K.n * (lod > .6 ? 1 : .65));
  for (let i = 0; i < n; i++) {
    const u = (i + .5) / n, el = lerp(K.el[0], K.el[1], u) + (r() - .5) * .15, az = i * 2.399 + r() * .3, len = r.range(...K.L) * (1 - .18 * u), c = tint(r, .13, .05); c.multiplyScalar(.78 + .3 * u);
    if (K.stem) { const sl = len * r.range(.7, 1.3), d = dirOf(az, el + .25), e = top.clone().addScaledVector(d, sl); B.tube([top.clone(), top.clone().addScaledVector(d, sl * .55).add(V3(0, sl * .06, 0)), e], [.016, .013, .010], new THREE.Color('#7a9a4a'), 4, 1); while (B.x.aWind.length < B.count * 2) B.x.aWind.push(0, 0); frond(L, e, az, -.15 + (r() - .5) * .4, len, len * K.W, .25, c, .4, 3, .15, 0, r); }
    else frond(L, top, az, el, len, K.W * (len / K.L[1]) * (h > 0 || K.W < .6 ? 1 : 1), K.droop, c, .55, lod > .6 ? 6 : 4, K.fold ?? .35, (r() - .5) * .6, r);
  }
  while (B.x.aWind.length < B.count * 2) B.x.aWind.push(0, 0);
  return { bark: B.count ? B.build() : null, leaf: L.build(), h: h + 1, r: K.r || .1, S: { bark: K.bark || 'bark_palm', leaf: K.card } };
}

/** Бамбук: куртина. */
export function growBamboo(seed = 1, n = 12, H = [7, 11]) {
  const r = rng(seed * 19), B = new Geo(LX), L = new Geo(LX);
  for (let i = 0; i < n; i++) {
    const a = r() * TAU, q = sqrt(r()) * 1.1, x = sin(a) * q, z = cos(a) * q, h = r.range(...H), ln = r.range(.03, .16), la = r() * TAU, pts = [], rad = [], R = r.range(.045, .075), c = new THREE.Color().setHSL(.22 + r() * .05, .45, .36 + r() * .10);
    for (let k = 0; k <= 9; k++) { const u = k / 9; pts.push(V3(x + sin(la) * ln * h * pow(u, 2.4), u * h - .1, z + cos(la) * ln * h * pow(u, 2.4))); rad.push(R * (1 - .72 * u)); }
    const n0 = B.count; B.tube(pts, rad, c, 6, .55); for (let k = n0; k < B.count; k++) { B.x.aWind[k * 2] = pow(max(0, B.p[k * 3 + 1] / h), 2) * 1.1; B.x.aWind[k * 2 + 1] = 0; }
    for (let k = 0; k < 9; k++) { const u = r.range(.42, 1), f = u * 9, j = min(8, Math.floor(f)), p = V3().lerpVectors(pts[j], pts[j + 1], f - j); card(L, p, dirOf(r() * TAU, r.range(-.1, .6)), r.range(.9, 1.5), r.range(.9, 1.4), r() * TAU, V3(x, p.y - 1, z), tint(r, .15), u * u * 1.1, r, .3); }
  }
  return { bark: B.build(), leaf: L.build(), h: H[1], r: .9, S: { bark: 'bark_smooth', leaf: 'bamboo' } };
}

/** Куст: карточки во все стороны от земли. */
export function growBush(seed = 1, { size = 1.2, n = 26, flat = .75, card: cs = .8 } = {}) {
  const r = rng(seed * 53 + 1), L = new Geo(LX), cc = V3(0, size * .1, 0);
  for (let i = 0; i < n; i++) { const a = i * 2.399, u = (i + .5) / n, el = lerp(1.45, .02, sqrt(u)), d = dirOf(a, el), b = d.clone().multiplyScalar(size * r.range(.05, .45)); b.y *= flat; b.y = max(0, b.y); const s = size * cs * r.range(.8, 1.25), c = tint(r, .14); c.multiplyScalar(.75 + .3 * sin(el)); card(L, b, d.add(V3(0, .15, 0)).normalize(), s, s, r() * TAU, cc, c, .35, r, .15); }
  return L.build();
}

/** Пучок травы: 3 скрещённые карточки. uv.y — вес ветра. */
export function tuftGeo(n = 3, w = 1, h = 1, seed = 1, lean = .12) {
  const G = new Geo({ aSway: 1 }), r = rng(seed);
  for (let i = 0; i < n; i++) { const a = i / n * PI + r() * .3, cx = cos(a) * w / 2, cz = sin(a) * w / 2, lx = -sin(a) * lean * r.sign(), lz = cos(a) * lean * r.sign(), o = G.count; for (const [u, v] of [[0, 0], [1, 0], [0, 1], [1, 1]]) { G.vert((u * 2 - 1) * cx + lx * v, v * h, (u * 2 - 1) * cz + lz * v, lx * .3, 1, lz * .3, u, v, vcol(v ? 1.08 : .62)); G.x.aSway.push(1); } G.i.push(o, o + 1, o + 2, o + 2, o + 1, o + 3); }
  return G.build();
}
/** Настоящие травинки (для газонов): пучок из k узких лент. */
export function bladeGeo(k = 7, h = .30, w = .016, spread = .16, seed = 3, cols = ['#4f7a2c', '#7fa848']) {
  const G = new Geo({ aSway: 1 }), r = rng(seed), a0 = new THREE.Color(cols[0]), a1 = new THREE.Color(cols[1]);
  for (let i = 0; i < k; i++) { const a = r() * TAU, q = sqrt(r()) * spread, x = sin(a) * q, z = cos(a) * q, f = r() * TAU, H = h * r.range(.6, 1.2), ln = r.range(.15, .55) * H, sx = cos(f) * w, sz = -sin(f) * w, o = G.count, m = 1 + (r() - .5) * .3; const c0 = a0.clone().multiplyScalar(m * .55), c1 = a0.clone().lerp(a1, .6).multiplyScalar(m), c2 = a1.clone().multiplyScalar(m); [[0, 1, c0], [.5, .8, c1], [1, 0, c2]].forEach(([u, ww, c]) => { for (const j of ww ? [-1, 1] : [0]) { G.vert(x + sx * j * ww + sin(f) * ln * u * u, u * H, z + sz * j * ww + cos(f) * ln * u * u, sin(f) * .3, 1, cos(f) * .3, (j + 1) / 2, u, c); G.x.aSway.push(.5); } }); G.i.push(o, o + 1, o + 2, o + 2, o + 1, o + 3, o + 2, o + 3, o + 4); }
  return G.build();
}

// ------------------------------------------------------------ камни и формы
/** Камень/льдина: деформированная икосфера. */
export function rockGeo(seed = 1, { det = 3, sx = 1, sy = .7, sz = 1, rough = .35, facet = false, uv = .6, flatb = .35, cut = 0 } = {}) {
  let g = new THREE.IcosahedronGeometry(1, det); const p = g.attributes.position, v = V3(), r = rng(seed), cuts = []; for (let i = 0; i < cut; i++) cuts.push([V3(r() - .5, (r() - .5) * .8, r() - .5).normalize(), r.range(.55, .85)]);
  const s = seed * 7.13, n3 = (x, y, z, f) => (noise(x * f + s, y * f + z * f * .7) + noise(z * f - s, x * f * .6 - y * f)) * .5;
  for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).normalize(); let k = 1 + rough * (n3(v.x, v.y, v.z, 1.3) * 1.1 + n3(v.x, v.y, v.z, 2.9) * .5 + n3(v.x, v.y, v.z, 6.1) * .22); v.multiplyScalar(k); for (const [n, d] of cuts) { const q = v.dot(n); if (q > d) v.addScaledVector(n, (d - q) * .92); } v.x *= sx; v.y *= sy; v.z *= sz; if (v.y < -flatb * sy) v.y = -flatb * sy + (v.y + flatb * sy) * .15; p.setXYZ(i, v.x, v.y, v.z); }
  if (facet) { g.computeVertexNormals(); } else { // сгладить: икосфера неиндексирована — усредним нормали по позициям
    const key = i => `${p.getX(i).toFixed(3)},${p.getY(i).toFixed(3)},${p.getZ(i).toFixed(3)}`, mp = new Map(); g.computeVertexNormals(); const n = g.attributes.normal; for (let i = 0; i < p.count; i++) { const k = key(i), a = mp.get(k) || [0, 0, 0]; a[0] += n.getX(i); a[1] += n.getY(i); a[2] += n.getZ(i); mp.set(k, a); } for (let i = 0; i < p.count; i++) { const a = mp.get(key(i)), l = Math.hypot(...a) || 1; n.setXYZ(i, a[0] / l, a[1] / l, a[2] / l); } }
  const G = new Geo(); G.add(g, null, null, uv); const o = G.build(); const c = o.attributes.color, q = o.attributes.position;
  if (!o.index || o.index.count === q.count) { // развёртка по граням: без растяжения на стыках проекций
    const T = o.attributes.uv, ix = o.index ? o.index.array : null, a = V3(), b = V3(), d = V3(); for (let f = 0; f < q.count; f += 3) { const I = [0, 1, 2].map(k => ix ? ix[f + k] : f + k); a.fromBufferAttribute(q, I[0]); b.fromBufferAttribute(q, I[1]).sub(a); d.fromBufferAttribute(q, I[2]).sub(a); b.cross(d); const X = Math.abs(b.x), Y = Math.abs(b.y) * 1.15, Z = Math.abs(b.z), m = X > Y && X > Z ? 0 : Y > Z ? 1 : 2; for (const i of I) { const x = q.getX(i), y = q.getY(i), z = q.getZ(i); T.setXY(i, (m === 0 ? z + 3.1 : x) * uv, (m === 1 ? z : y) * uv); } }
  }
  for (let i = 0; i < c.count; i++) { const y = clamp((q.getY(i) / sy + flatb) / (1 + flatb)); const k = .55 + .5 * ss(0, .45, y); c.setXYZ(i, k, k, k); } return o;
}
/** Сталактит/сталагмит/термитник/башня: тело вращения с шумом. */
export function spireGeo(seed = 1, { h = 2, r = .4, seg = 14, rows = 16, pow: pw = 1.2, rough = .25, ribs = 0, down = false, tip = .02, base = 1, uv = .8 } = {}) {
  const G = new Geo(), s = seed * 3.7; const pos = [];
  for (let j = 0; j <= rows; j++) for (let i = 0; i <= seg; i++) { const u = j / rows, a = i / seg * TAU, q = (pow(1 - u, pw) * (1 - tip) + tip) * r * (1 + (base - 1) * pow(1 - u, 6)); const k = 1 + rough * (noise(cos(a) * 1.4 + s, sin(a) * 1.4 + u * h * 1.6 / max(r, .2) * .5) + .4 * noise(cos(a) * 3 - s, sin(a) * 3 + u * h * 3)) + ribs * sin(u * h * 9 / max(r, .3)); pos.push(V3(cos(a) * q * k, u * h, sin(a) * q * k)); }
  const n = seg + 1; for (let j = 0; j <= rows; j++) for (let i = 0; i <= seg; i++) { const a = pos[j * n + i], e = pos[j * n + (i + 1) % seg], w = pos[j * n + (i - 1 + seg) % seg], u = pos[min(rows, j + 1) * n + i], d = pos[max(0, j - 1) * n + i]; const nn = V3().crossVectors(u.clone().sub(d), e.clone().sub(w)).normalize(); const c = vcol(.62 + .4 * ss(0, .3, j / rows)); G.vert(a.x, a.y, a.z, nn.x, nn.y, nn.z, i / seg * max(1, Math.round(r * TAU * uv)), a.y * uv, c); }
  for (let j = 0; j < rows; j++) for (let i = 0; i < seg; i++) { const a = j * n + i, b = a + n; G.i.push(a, b, a + 1, a + 1, b, b + 1); }
  const g = G.build(); if (down) g.applyMatrix4(new THREE.Matrix4().makeScale(1, -1, -1)); return g;
}
/** Кактусы: ребристые трубы. */
export function cactusGeo(type = 'saguaro', seed = 1) {
  const r = rng(seed * 37), G = new Geo(), g0 = new THREE.Color('#5f8a4a'), g1 = new THREE.Color('#3f6a36');
  const col = (pts, rad, ribs = 11) => { const n = pts.length, seg = ribs * 2; const o = G.count; for (let i = 0; i < n; i++) { const T = pts[min(n - 1, i + 1)].clone().sub(pts[max(0, i - 1)]).normalize(); const A = V3().crossVectors(abs(T.y) > .9 ? V3(1, 0, 0) : UP, T).normalize(), Bb = V3().crossVectors(T, A); for (let s = 0; s <= seg; s++) { const a = s / seg * TAU, k = s % 2 ? .80 : 1.06, R = rad[i]; const d = A.clone().multiplyScalar(cos(a)).addScaledVector(Bb, sin(a)); const c = (s % 2 ? g1 : g0).clone().multiplyScalar(.85 + .25 * noise(i * .6 + seed, s)); G.vert(pts[i].x + d.x * R * k, pts[i].y + d.y * R * k, pts[i].z + d.z * R * k, d.x, d.y + (i === n - 1 ? 1 : 0), d.z, s / 2, i * .5, c); } } for (let i = 0; i < n - 1; i++) for (let s = 0; s < seg; s++) { const a = o + i * (seg + 1) + s, b = a + seg + 1; G.i.push(a, a + 1, b, b, a + 1, b + 1); } };
  const dome = (p0, dir, len, R) => { const pts = [], rad = [], n = 9; for (let i = 0; i <= n; i++) { const u = i / n; pts.push(p0.clone().addScaledVector(dir, u * len)); rad.push(R * (u < .85 ? .92 + .12 * sin(u * 3) : sqrt(max(0, 1 - pow((u - .85) / .15, 2))) * .99 + .01)); } return [pts, rad]; };
  if (type === 'saguaro') { const h = r.range(3.4, 5.2); col(...dome(V3(0, -.1, 0), UP, h, .26), 12); const m = r.int(1, 3); for (let i = 0; i < m; i++) { const a = r() * TAU, y = h * r.range(.35, .6), R = .16, ox = sin(a), oz = cos(a), l = r.range(1.0, 1.9), pts = [], rad = []; for (let k = 0; k <= 5; k++) { const q = k / 5 * PI / 2; pts.push(V3(ox * (.2 + .42 * sin(q)), y + .42 * (1 - cos(q)), oz * (.2 + .42 * sin(q)))); rad.push(R); } for (let k = 1; k <= 7; k++) { const u = k / 7; pts.push(V3(ox * .62, y + .42 + u * l, oz * .62)); rad.push(R * (u < .8 ? 1 : sqrt(max(0, 1 - pow((u - .8) / .2, 2))) * .99 + .01)); } col(pts, rad, 9); } return { geo: G.build(), h, r: .3 }; }
  if (type === 'barrel') { const h = r.range(.5, .8), pts = [], rad = []; for (let i = 0; i <= 9; i++) { const u = i / 9; pts.push(V3(0, u * h, 0)); rad.push(.34 * sqrt(max(.01, 1 - pow(u * 1.5 - .5, 2)))); } col(pts, rad, 15); for (let i = 0; i < 9; i++) { const a = i / 9 * TAU; G.sph(.035, M(sin(a) * .10, h * .97, cos(a) * .10), new THREE.Color(r.pick(['#f2c22c', '#e8781c'])), 6, 5); } return { geo: G.build(), h, r: .34 }; }
  // опунция
  const pad = (p, d, s, lv) => { const az = r() * PI; const m = new THREE.Matrix4().compose(p.clone().addScaledVector(d, s * .85), new THREE.Quaternion().setFromUnitVectors(UP, d).multiply(new THREE.Quaternion().setFromAxisAngle(UP, az)), V3(s * .62, s, s * .13)); G.sph(1, m, g0.clone().multiplyScalar(.85 + r() * .35), 12, 9); if (lv < 3) { const k = lv === 0 ? 3 : r.int(1, 2); for (let i = 0; i < k; i++) { const e = d.clone().add(V3((r() - .5) * 1.7, .35, (r() - .5) * 1.7)).normalize(); pad(p.clone().addScaledVector(d, s * 1.55), e, s * r.range(.72, .95), lv + 1); } } else if (r() < .7) G.sph(s * .16, M(p.x + d.x * s * 1.8, p.y + d.y * s * 1.8, p.z + d.z * s * 1.8), new THREE.Color('#d8343c'), 7, 6); };
  pad(V3(0, -.05, 0), UP.clone(), .30, 0); return { geo: G.build(), h: 1.4, r: .5 };
}
/** Агава/алоэ: толстые заострённые листья. */
export function agaveGeo(seed = 1, { n = 22, L = .8, w = .11, el = [.05, 1.35], c0 = '#6f8f6a', c1 = '#a8bd8a', curl = .25 } = {}) {
  const r = rng(seed * 11), G = new Geo(), A = new THREE.Color(c0), Bc = new THREE.Color(c1);
  for (let i = 0; i < n; i++) { const az = i * 2.399, u = i / n, e = lerp(el[0], el[1], u), d = dirOf(az, e), s = V3(cos(az), 0, -sin(az)), l = L * r.range(.8, 1.1) * (1 - .25 * u), o = G.count, K = 5; for (let k = 0; k <= K; k++) { const q = k / K, W = w * (k === 0 ? .7 : 1) * pow(1 - q, .75) * 1.05, p = d.clone().multiplyScalar(q * l + .03).addScaledVector(UP, curl * q * q * l), n = V3().crossVectors(d, s).normalize().multiplyScalar(n_(d)); const c = A.clone().lerp(Bc, q * .8 + r() * .1); for (const j of [-1, 0, 1]) { const up = j ? .05 : -.02; G.vert(p.x + s.x * j * W - n.x * up * w * 4 * -1, p.y - n.y * up * w * 4 * -1 + .02, p.z + s.z * j * W - n.z * up * w * 4 * -1, n.x - s.x * j * .5, n.y + .2, n.z - s.z * j * .5, (j + 1) / 2, q, c); } } for (let k = 0; k < K; k++) for (let j = 0; j < 2; j++) { const a = o + k * 3 + j; G.i.push(a, a + 1, a + 3, a + 3, a + 1, a + 4); } }
  return G.build();
}
const n_ = d => (d.y < 1 ? 1 : 1);

// ------------------------------------------------------------ кораллы и подводное
export function coralGeo(type, seed = 1, colr = '#e8916a', q = 1) {
  const lo = q < 1; if (q === 2) return [coralGeo(type, seed, colr, 1), coralGeo(type, seed, colr, .4)];
  const r = rng(seed * 91 + 5), G = new Geo(), C = new THREE.Color(colr), W = new THREE.Color('#fff4e4');
  const shade = k => C.clone().lerp(W, clamp(k * .62)).multiplyScalar(.62 + .45 * k);
  if (type === 'stag') { const go = (p, d, l, R, lv) => { const n = 4, P = [p]; const e = d.clone(); for (let i = 0; i < n; i++) { e.add(V3((r() - .5) * .35, .10, (r() - .5) * .35)).normalize(); P.push(P[i].clone().addScaledVector(e, l / n)); } const o = G.count; if (!lo) G.tube(P, P.map((_, i) => R * (1 - .22 * i / n) * (i === n ? .55 : 1)), C, 6, .4, true); else if (lv < 3) G.tube([P[0], P[2], P[4]], [R, R * .9, R * .6], C, 3, .4); for (let i = o; i < G.count; i++) { const k = clamp(G.p[i * 3 + 1] / .9) * .55 + lv * .10; const c = shade(k); G.c[i * 3] = c.r; G.c[i * 3 + 1] = c.g; G.c[i * 3 + 2] = c.b; } if (lv < 3) { const m = lv === 0 ? 4 : r.int(2, 3); for (let i = 0; i < m; i++) { const q = P[r.int(2, n)]; go(q, e.clone().add(V3((r() - .5) * 1.8, r() * .5, (r() - .5) * 1.8)).normalize(), l * r.range(.62, .85), R * .74, lv + 1); } } }; for (let i = 0; i < 4; i++) go(V3((r() - .5) * .2, -.05, (r() - .5) * .2), dirOf(r() * TAU, r.range(.6, 1.3)), .42, .055, 0); }
  else if (type === 'table') { const R = r.range(.6, 1.0), h = r.range(.35, .7); G.tube([V3(0, -.05, 0), V3(.02, h * .6, 0), V3(0, h, 0)], [.10, .08, .2], shade(.1), 8, .4); const KK = lo ? 3 : 8, II = lo ? 11 : 26; for (let k = 0; k <= KK; k++) for (let i = 0; i <= II; i++) { const a = i / II * TAU, q = k / KK * R * (1 + .14 * noise(cos(a) * 2 + seed, sin(a) * 2)), y = h + .10 * (k / KK) ** 2 + noise(cos(a) * q * 7, sin(a) * q * 7 + seed) * .035; const c = shade(k / KK * .6 + noise(cos(a) * q * 12, sin(a) * q * 12) * .3); G.vert(cos(a) * q, y, sin(a) * q, noise(q * 20, a * 5) * .5, 1, noise(a * 5, q * 20) * .5, cos(a) * q * 2, sin(a) * q * 2, c); } const o = G.count - (KK + 1) * (II + 1); for (let k = 0; k < KK; k++) for (let i = 0; i < II; i++) { const a = o + k * (II + 1) + i, b = a + II + 1; G.i.push(a, a + 1, b, b, a + 1, b + 1, a, b, a + 1, a + 1, b, b + 1); } }
  else if (type === 'brain') { const g = new THREE.IcosahedronGeometry(.5, lo ? 3 : 9), p = g.attributes.position, v = V3(), c = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i); const n = v.clone().normalize(), a = n.x * 5 + seed, b = n.z * 5 + n.y * 3; const w = sin((a + noise(a * .8, b * .8) * 3.2) * 4.2) * .5 + .5; const q = shade(w * .55); v.multiplyScalar(1 + w * .055 + noise(n.x * 2 + seed, n.z * 2) * .10); p.setXYZ(i, v.x, max(-.12, v.y * .82), v.z); c.set([q.r, q.g, q.b], i * 3); } g.computeVertexNormals(); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); G.add(g, null, null, 1.2); }
  else if (type === 'tube') { const n = r.int(5, 8); for (let i = 0; i < n; i++) { const a = r() * TAU, q = r() * .22, h = r.range(.35, .95), R = r.range(.055, .10), b = V3(sin(a) * q, -.05, cos(a) * q), t = V3(sin(a) * (q + h * .22), h, cos(a) * (q + h * .22)); G.tube([b, b.clone().lerp(t, .5).add(V3(0, .02, 0)), t, t.clone().add(V3(0, .012, 0)), t.clone().add(V3(0, -.10, 0))], [R * .8, R, R * 1.12, R * .8, R * .55], shade(.25 + r() * .3), lo ? 5 : 9, .4); } }
  else if (type === 'finger') { const n = r.int(9, 15); for (let i = 0; i < n; i++) { const a = r() * TAU, q = sqrt(r()) * .30, h = r.range(.2, .5), R = r.range(.04, .07), b = V3(sin(a) * q, -.05, cos(a) * q), t = V3(sin(a) * q * 1.5, h, cos(a) * q * 1.5); G.tube([b, b.clone().lerp(t, .5), t, t.clone().add(V3(0, R * .6, 0))], [R, R * 1.05, R, R * .25], shade(.2 + r() * .4), lo ? 4 : 7, .3, true); } }
  return G.build();
}
export function anemoneGeo(seed = 1, n = 60, L = .32) { // щупальца колышутся: aSway
  const r = rng(seed * 17), G = new Geo({ aSway: 1 }); for (let i = 0; i < n; i++) { const a = i * 2.399, q = sqrt((i + .5) / n) * .24, l = L * r.range(.8, 1.2), o = G.count, x = sin(a) * q, z = cos(a) * q, ox = sin(a) * q * .9, oz = cos(a) * q * .9; for (let k = 0; k <= 4; k++) { const u = k / 4, R = .016 * (k === 4 ? 1.25 : 1 - .35 * u); for (let s = 0; s <= 5; s++) { const b = s / 5 * TAU; G.vert(x + ox * u + cos(b) * R, .08 + u * l, z + oz * u + sin(b) * R, cos(b), .4 * u, sin(b), s / 5, u, k === 4 ? new THREE.Color('#ff9ad0') : new THREE.Color('#e8d0a0').lerp(new THREE.Color('#c98a6a'), 1 - u)); G.x.aSway.push(.35); } } for (let k = 0; k < 4; k++) for (let s = 0; s < 5; s++) { const p = o + k * 6 + s, b = p + 6; G.i.push(p, b, p + 1, p + 1, b, b + 1); } }
  const o = G.count; G.add(new THREE.SphereGeometry(.27, 16, 8, 0, TAU, 0, PI / 2), M(0, 0, 0, 0, 0, 0, 1, .42, 1), '#a8566a'); while (G.x.aSway.length < G.count) G.x.aSway.push(0); for (let i = o; i < G.count; i++) G.u[i * 2 + 1] = 0; return G.build();
}
/** Водоросль-лента, растущая вверх (карточка kelp / seagrass). */
export function kelpGeo(seed = 1, n = 5, H = [5, 9], w = 1.0) { const r = rng(seed * 23), G = new Geo({ aSway: 1 }); for (let i = 0; i < n; i++) { const x = (r() - .5) * 1.4, z = (r() - .5) * 1.4, h = r.range(...H), a = r() * PI, sg = 9; for (const q of [a, a + PI / 2]) { const o = G.count; for (let k = 0; k <= sg; k++) for (const j of [-1, 1]) { const u = k / sg; G.vert(x + cos(q) * j * w / 2, u * h, z + sin(q) * j * w / 2, sin(q) * .5, .7, cos(q) * .5, (j + 1) / 2, u, vcol(.6 + .5 * u)); G.x.aSway.push(2.4); } for (let k = 0; k < sg; k++) { const p = o + k * 2; G.i.push(p, p + 1, p + 2, p + 2, p + 1, p + 3); } } } const g = G.build(); g.userData.tile = 1; return g; }
export function mushroomGeo(seed = 1, { h = .16, R = .10, cap = '#c8321c', dots = true, stem = '#f0e8d8', flat = .62, gill = '#f4ead4' } = {}) {
  const r = rng(seed), G = new Geo(); G.lathe([[.001, 0], [R * .30, 0], [R * .24, h * .3], [R * .19, h * .75], [R * .20, h]], M(0, 0, 0), stem, 12); const P = []; for (let i = 0; i <= 10; i++) { const a = i / 10 * PI / 2; P.push([sin(a) * R + .0001, h * .96 + cos(a) * R * flat]); } P.reverse(); G.lathe(P, null, cap, 20); G.lathe([[R, h * .96], [R * .6, h * .99], [R * .2, h * 1.0]], null, gill, 20);
  if (dots) for (let i = 0; i < 16; i++) { const a = i * 2.399, e = 1 - (i + .4) / 16 * .92, th = Math.acos(e), s = R * r.range(.05, .11); const p = V3(sin(th) * sin(a) * R, h * .96 + cos(th) * R * flat, sin(th) * cos(a) * R); G.sph(1, new THREE.Matrix4().compose(p, new THREE.Quaternion().setFromUnitVectors(UP, V3(p.x, (p.y - h * .96) / flat / flat, p.z).normalize()), V3(s, s * .35, s)), '#fff8ea', 7, 5); }
  return G.build();
}
