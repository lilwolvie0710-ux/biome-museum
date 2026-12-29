// Общие детали «Корпуса открытий»: колёса, постаменты, пар, лепные фигуры, таблички, стеклянные крыши.
import { THREE, Geo, V3, M, TAU, props, patch, shader, canvasTex, glowSprite, lerp, rng } from './kit.js';
import { bakeStatic } from '../core/assets.js';
export * from './kit.js';
export const PI = Math.PI, C = x => new THREE.Color(x);
/** Движущаяся часть: свои оси, матрица считается каждый кадр. */
export function mover(h, G, o = {}, at) { const m = props(h, G, o); m.userData.dyn = 1; if (at) m.position.set(...at); return m; }
/** Группа с осями: внутрь кладём сетки. */
export function pivot(h, x, y, z, yaw = 0) { const g = new THREE.Group(); g.position.set(x, y, z); g.rotation.y = yaw; g.userData.dyn = 1; h.add(g); return g; }
export const into = (g, m) => { g.add(m); m.userData.dyn = 1; return m; };
/** Колесо с осью вдоль X (в осях m). */
export function wheel(G, m, R, w, n, col, { rim = R * .10, hub = R * .17, sp = R * .035, flange = 0, hubw = 1.25, tire } = {}) {
  const T = q => m.clone().multiply(q), Z = M(0, 0, 0, 0, 0, PI / 2), q = [[R - rim, -w / 2], [R, -w / 2], [R, w / 2], [R - rim, w / 2]];
  for (let i = 0; i < 4; i++) { const a = q[i], b = q[(i + 1) % 4]; G.lathe([a, b], T(Z), i === 1 && tire ? tire : col, 44); }
  if (flange) G.cyl(R + flange, R + flange, w * .22, T(M(w * .4, 0, 0)).multiply(Z), tire || col, 44);
  G.cyl(hub, hub, w * hubw, T(Z), col, 20); for (let i = 0; i < n; i++) G.cyl(sp, sp * 1.25, R - rim - hub * .6, T(M(0, 0, 0, i / n * TAU, 0, 0)).multiply(M(0, (R - rim + hub * .6) / 2, 0)), col, 6);
}
/** Зубчатое колесо, ось вдоль Z. */
export function gear(G, m, R, w, n, col, { hub = .16, holes = 5 } = {}) { const s = new THREE.Shape(), t = R * 2 * PI / n * .22; for (let i = 0; i < n; i++) { const a = i / n * TAU, d = TAU / n; for (const [k, r] of [[-.30, R - t], [-.16, R + t], [.16, R + t], [.30, R - t]]) { const b = a + k * d; (i || k > -.3) ? s.lineTo(Math.cos(b) * r, Math.sin(b) * r) : s.moveTo(Math.cos(b) * r, Math.sin(b) * r); } } for (let i = 0; i < holes; i++) { const a0 = i / holes * TAU + .12, a1 = (i + 1) / holes * TAU - .12, p = new THREE.Path(); p.absarc(0, 0, R * .80, a0, a1, false); p.absarc(0, 0, R * (hub + .10), a1 - .08, a0 + .08, true); p.closePath(); s.holes.push(p); } G.add(new THREE.ExtrudeGeometry(s, { depth: w, bevelEnabled: false, curveSegments: 10 }).translate(0, 0, -w / 2), m, col); G.cyl(R * hub * .8, R * hub * .8, w * 1.5, m.clone().multiply(M(0, 0, 0, PI / 2, 0, 0)), col, 18); }
/** Лепная фигура из tools/sculpt/zoo_korpus.py. */
export async function statue(h, name, x, z, { y, yaw = 0, s = 1, rough = .75, metal = 0, color = '#ffffff', env = .7, col = 0, top, tilt = 0, lod = 0, dyn = 0, raw = 0 } = {}) {
  const T = await h.tplt(name), k = name + lod; if (!h.bake.has(k)) h.bake.set(k, bakeStatic(T, lod)); const b = h.bake.get(k), m = patch(new THREE.MeshStandardMaterial({ map: b.map, normalMap: b.normalMap, color, roughness: rough, metalness: metal }), { id: 'stat' }); m.envMapIntensity = env; if (raw) return { geo: b.geo, mat: m };
  const o = new THREE.Mesh(b.geo, m); o.position.set(x, y ?? h.h(x, z), z); o.rotation.set(tilt, yaw, 0, 'YXZ'); o.scale.setScalar(s); o.castShadow = o.receiveShadow = true; if (dyn) o.userData.dyn = 1; if (col) h.circle(x, z, col, top ? o.position.y + top : 99); return h.add(o);
}
/** Ступенчатый постамент. */
export function plinth(G, x, y, z, w, d, H, col = '#c8c0b0', yaw = 0, uvs = .5) { const T = m => M(x, y, z, 0, yaw, 0).multiply(m); G.box(w + .24, H * .16, d + .24, T(M(0, H * .08, 0)), col, uvs); G.box(w, H * .84, d, T(M(0, H * .5, 0)), col, uvs); G.box(w + .14, H * .10, d + .14, T(M(0, H * .95, 0)), col, uvs); }
export function rplinth(G, x, y, z, r, H, col = '#c8c0b0', uvs = .5) { G.cyl(r + .16, r + .2, H * .2, M(x, y + H * .1, z), col, 48, uvs); G.cyl(r, r, H * .8, M(x, y + H * .5, z), col, 48, uvs); G.cyl(r + .08, r + .08, H * .12, M(x, y + H * .94, z), col, 48, uvs); }
/** Латунные столбики с канатом. */
export function rope(h, pts, { closed = false, col = '#7a1f28', solid = true, y } = {}) {
  const G = new Geo(), B = C('#c9a24c'), L = closed ? [...pts, pts[0]] : pts, Y = p => y ?? h.h(p[0], p[1]); for (const p of pts) { G.cyl(.15, .17, .03, M(p[0], Y(p) + .015, p[1]), B, 20); G.cyl(.018, .018, .92, M(p[0], Y(p) + .48, p[1]), B, 10); G.sph(.036, M(p[0], Y(p) + .96, p[1]), B, 12, 8); }
  const K = new Geo(); for (let i = 0; i < L.length - 1; i++) { const a = L[i], b = L[i + 1], d = Math.hypot(b[0] - a[0], b[1] - a[1]), q = []; for (let k = 0; k <= 10; k++) { const u = k / 10; q.push(V3(lerp(a[0], b[0], u), lerp(Y(a), Y(b), u) + .86 - Math.sin(u * PI) * Math.min(.28, d * .09), lerp(a[1], b[1], u))); } K.tube(q, .020, col, 7, 1); if (solid) for (let k = 0; k <= Math.ceil(d / .5); k++) { const u = k / Math.ceil(d / .5); h.circle(lerp(a[0], b[0], u), lerp(a[1], b[1], u), .12); } }
  props(h, G, { rough: .28, metal: .85, env: 1.2, id: 'rp' }); props(h, K, { rough: .95, id: 'rk' });
}
/** Дым или пар: клубы поднимаются и тают. o: {n, col, v — скорость, h — высота, s — размер, a — плотность, wind, on()} */
export function steam(h, x, y, z, { n = 8, col = '#e8e8ea', v = .22, H = 3, s0 = .5, s1 = 2.4, a = .3, dx = .5, dz = 0, on, add } = {}) {
  const g = pivot(h, x, y, z); for (let i = 0; i < n; i++) { const s = glowSprite(col, 1, a), ph = i / n; s.material.blending = add ? THREE.AdditiveBlending : THREE.NormalBlending; g.add(s); h.on((dt, t) => { const k = on ? on(t) : 1, u = (t * v + ph) % 1; s.position.set(u * dx + Math.sin(t * .9 + i * 2) * .12 * u, u * H, u * dz + Math.cos(t * .7 + i) * .10 * u); s.scale.setScalar(lerp(s0, s1, u)); s.material.opacity = a * k * Math.sin(Math.min(1, u * 1.15) * PI); s.visible = k > .02; }); } return g;
}
export const glass = (o = {}) => { const m = patch(new THREE.MeshStandardMaterial({ color: o.col || '#cfe2ea', roughness: .04, metalness: 0, transparent: true, opacity: o.a ?? .16, depthWrite: false, side: o.side ?? THREE.DoubleSide }), { id: 'kglass' }); m.envMapIntensity = o.env ?? 1.6; return m; };
export const glow = (col, k = 2) => new THREE.MeshBasicMaterial({ color: C(col).multiplyScalar(k) });
/** Плоская картинка-табличка. f(ctx, w, h) рисует. */
export function panel(h, w, H, px, f, m4, { emi = 0, rough = .7, both = false, alpha = false } = {}) { const t = canvasTex(px, Math.round(px * H / w), g => f(g, px, Math.round(px * H / w))), m = emi ? new THREE.MeshBasicMaterial({ map: t, color: C('#ffffff').multiplyScalar(emi), transparent: alpha, side: both ? THREE.DoubleSide : THREE.FrontSide }) : patch(new THREE.MeshStandardMaterial({ map: t, roughness: rough, transparent: alpha, side: both ? THREE.DoubleSide : THREE.FrontSide }), { id: 'pnl' }); const o = new THREE.Mesh(new THREE.PlaneGeometry(w, H), m); o.applyMatrix4(m4); o.receiveShadow = true; return h.add(o); }
/** Живой экран: f(g, w, h, t) перерисовывается k раз в секунду, пока посетитель рядом. */
export function screen(h, w, H, px, f, m4, { fps = 12, far = 14, k = 1.4 } = {}) {
  const c = document.createElement('canvas'); c.width = px; c.height = Math.round(px * H / w); const g = c.getContext('2d'), t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; const o = new THREE.Mesh(new THREE.PlaneGeometry(w, H), new THREE.MeshBasicMaterial({ map: t, color: C('#ffffff').multiplyScalar(k) })); o.applyMatrix4(m4); h.add(o); f(g, c.width, c.height, 0); const p = V3().setFromMatrixPosition(m4); let acc = 0; h.on((dt, T, P) => { acc += dt; if (acc < 1 / fps || Math.hypot(P.x - p.x, P.z - p.z) > far) return; acc = 0; f(g, c.width, c.height, T); t.needsUpdate = true; }); return o;
}
/** Экспонат с карточкой в дневнике. */
export const ex = (h, id, x, z, r, H, y, o = {}) => h.mark(id, x, y ?? h.h(x, z), z, r, H, { range: Math.max(5, r + 4), ...o });
export const wallPts = (h, x0, z0, x1, z1, r = .3) => { const L = Math.hypot(x1 - x0, z1 - z0), n = Math.max(1, Math.ceil(L / (r * 1.2))); for (let i = 0; i <= n; i++) h.circle(lerp(x0, x1, i / n), lerp(z0, z1, i / n), r); };
export { shader, glowSprite, rng };
