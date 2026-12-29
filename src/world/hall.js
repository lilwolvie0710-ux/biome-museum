import * as THREE from 'three';
import { U, patch, shader } from '../core/mat.js';
import { Geo, V3, rng, TAU, M, lerp, clamp, ss, noise, fbm, instanced, canvasTex, curvePts, angDiff } from '../core/util.js';
import { makeTerrain, makeWater } from './terrain.js';
import { makeSky, envFromSky } from './sky.js';
import { TREES, growTree, growPalm, growBamboo, growBush, tuftGeo, bladeGeo, rockGeo, leafMat, surfMat } from './flora.js';
import { particles, shafts, butterflies, jellies, flock, goldenSeed, glowSprite } from './fx.js';
import { Animal, Swarm } from '../core/animal.js';
import { bakeStatic, INDEX } from '../core/assets.js';

const _v = V3();
/** Растения, которые узнаются по типу дерева/карточки. */
const PLANT_OF = { oak: 'p_oak', broad: 'p_beech', maple: 'p_maple', birch: 'p_birch', acacia: 'p_acacia', euca: 'p_euca', kapok: 'p_kapok', mangrove: 'p_mangrove', willow: 'p_willow', baobab: 'p_baobab', spruce: 'p_spruce', fir: 'p_fir', larch: 'p_larch', pine: 'p_pine', palm: 'p_palm', coconut: 'p_palm', date: 'p_date', treefern: 'p_treefern', cycad: 'p_cycad', banana: 'p_banana', monstera: 'p_monstera', bamboo: 'p_bamboo', fern: 'p_fern', bigfern: 'p_fern' };

/** Камни из Poly Haven вместо нарисованных: какие модели и в какой тон. */
const PH_ROCKS = { rock: { m: ['mossrocks1', 'mossrocks2'], c: '#ffffff' }, rock_red: { m: ['boulder3', 'boulder4', 'boulder6'], c: '#ffd2b0' }, rock_dark: { m: ['mossrocks1', 'mossrocks2'], c: '#8c949c' } };

const _fr = new THREE.Frustum(), _pv = new THREE.Matrix4(), _vi = new THREE.Matrix4();
export class Hall {
  constructor(game, def) {
    this.g = game; this.def = def; this.id = def.id; this.A = game.assets; this.q = game.gfx.q; this.scene = new THREE.Scene(); this.R = def.R || 36; this.r = rng(def.seed || 5);
    this.ups = []; this.animals = []; this.col = []; this.grid = new Map(); this.poi = []; this.keys = new Set(); this.seeds = []; this.geos = []; this.exits = []; this.bake = new Map(); this.wat = null; this.doors = []; this.solids = [];
  }
  use(k) { this.keys.add(k); return this.g.assets; }
  tex(n) { this.use('t:tex/' + n + '_a.webp'); this.use('t:tex/' + n + '_n.webp'); return this.A.tex(n); }
  card(n) { this.use('t:cards/' + n + '.webp'); return this.A.card(n); }
  tplt(n) { this.use('a:' + n); return this.A.animal(n); }
  add(o) { this.scene.add(o); return o; }
  on(f) { this.ups.push(f); return f; }
  // ---------------------------------------------------------------- высоты, дорожка, коллайдеры
  h(x, z) { return this.def.height ? this.def.height(x, z) : 0; }
  circle(x, z, r, top = 99, bot = -99) { const c = { x, z, r, top, bot }; this.col.push(c); const k = 6; for (let i = Math.floor((x - r) / k); i <= Math.floor((x + r) / k); i++) for (let j = Math.floor((z - r) / k); j <= Math.floor((z + r) / k); j++) { const q = i * 1000 + j; if (!this.grid.has(q)) this.grid.set(q, []); this.grid.get(q).push(c); } return c; }
  nearCol(x, z) { return this.grid.get(Math.floor(x / 6) * 1000 + Math.floor(z / 6)) || []; }
  path(pts, w = 1.5, closed = true) { const c = new THREE.CatmullRomCurve3(pts.map(p => V3(p[0], 0, p[1])), closed, 'centripetal'); this.paths = this.paths || []; this.paths.push({ p: c.getPoints(Math.max(60, pts.length * 14)), w }); return c; }
  pathD(x, z) { let d = 1e9; for (const P of this.paths || []) { const a = P.p; for (let i = 0; i < a.length - 1; i++) { const ax = a[i].x, az = a[i].z, bx = a[i + 1].x - ax, bz = a[i + 1].z - az, t = clamp(((x - ax) * bx + (z - az) * bz) / (bx * bx + bz * bz + 1e-6)); const q = Math.hypot(x - ax - bx * t, z - az - bz * t) - P.w; if (q < d) d = q; } } return d; }
  free(x, z, r, self) { if (Math.hypot(x, z) > this.R + 1) return false; for (const c of this.nearCol(x, z)) if (Math.hypot(x - c.x, z - c.z) < c.r + r) return false; if (this.wetLimit !== undefined && this.h(x, z) < this.wetLimit) return false; for (const a of this.animals) if (a !== self && a.mode !== 'path' && Math.hypot(x - a.pos.x, z - a.pos.z) < a.rad + r) return false; return true; }
  /** Где появиться, если пришли из другого зала. */
  spawn(from) { return this.def.from?.[from]; }
  /** Мягкий обход препятствий: поворачиваем курс, если впереди занято. */
  avoid(a, want, body) { const L = body * .7 + .8; for (const d of [0, .5, -.5, 1.0, -1.0, 1.6, -1.6]) { const w = want + d; if (this.free(a.pos.x + Math.sin(w) * L, a.pos.z + Math.cos(w) * L, a.rad * .8, a)) return w; } a.timer = -13; return want; }
  /** Случайные точки. */
  spots(n, { r0 = 0, r1 = this.R, pad = 1, min = 1.5, test, cx = 0, cz = 0, col = .5 } = {}) {
    const o = []; let k = 0; while (o.length < n && k++ < n * 30) { const a = this.r() * TAU, q = Math.sqrt(lerp(r0 * r0, r1 * r1, this.r())), x = cx + Math.sin(a) * q, z = cz + Math.cos(a) * q; if (pad > -5 && this.pathD(x, z) < pad) continue; if (Math.hypot(x, z - this.R + 3) < 6 && !cx) continue; if (test && !test(x, z)) continue; if (min && o.some(p => (p[0] - x) ** 2 + (p[1] - z) ** 2 < min * min)) continue; if (col && this.nearCol(x, z).some(c => Math.hypot(x - c.x, z - c.z) < c.r + col)) continue; o.push([x, z]); } return o;
  }
  /** Высота самой верхней поверхности (земля или камень) в точке: луч сверху по настоящим сеткам камней. */
  surface(x, z) {
    let y = this.h(x, z); const ray = this.ray ||= new THREE.Raycaster(), t = this.rayM ||= new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }));
    for (const s of this.solids) { const r = s.r ||= (s.geo.boundingSphere || s.geo.computeBoundingSphere(), s.geo.boundingSphere.center.length() + s.geo.boundingSphere.radius); for (const m of s.ms) { const e = m.elements, k = Math.max(Math.hypot(e[0], e[1], e[2]), Math.hypot(e[8], e[9], e[10])); if (Math.hypot(e[12] - x, e[14] - z) > r * k) continue; t.geometry = s.geo; t.matrixWorld.copy(m); ray.set(V3(x, 80, z), V3(0, -1, 0)); const q = []; t.raycast(ray, q); for (const i of q) y = Math.max(y, i.point.y); } }
    return y;
  }
  /** Закрыт ли отрезок a → b землёй или камнем. */
  blocked(a, b) {
    const d = V3().subVectors(b, a), L = d.length(); d.multiplyScalar(1 / L); if (this.def.height) for (let i = 1; i < 14; i++) { const u = L * i / 14; if (a.y + d.y * u < this.h(a.x + d.x * u, a.z + d.z * u) - .1) return true; }
    const ray = this.ray ||= new THREE.Raycaster(), t = this.rayM ||= new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshBasicMaterial({ side: THREE.DoubleSide }));
    for (const s of this.solids) { const r = s.r ||= (s.geo.boundingSphere || s.geo.computeBoundingSphere(), s.geo.boundingSphere.center.length() + s.geo.boundingSphere.radius); for (const m of s.ms) { const e = m.elements, k = Math.max(Math.hypot(e[0], e[1], e[2]), Math.hypot(e[4], e[5], e[6]), Math.hypot(e[8], e[9], e[10])), X = e[12] - a.x, Y = e[13] - a.y, Z = e[14] - a.z, q = Math.min(L, Math.max(0, X * d.x + Y * d.y + Z * d.z)); if (Math.hypot(X - d.x * q, Y - d.y * q, Z - d.z * q) > r * k) continue; t.geometry = s.geo; t.matrixWorld.copy(m); ray.set(a, d); ray.far = L - .2; const o = []; t.raycast(ray, o); ray.far = Infinity; if (o.length) return true; } }
    return false;
  }
  /** Звери с пометкой on встают на камень под собой: берём несколько точек под телом. */
  settle() {
    for (const a of this.animals) { if (!a.o.on) continue; const L = a.meta.s[2] * a.scale * .30, W = a.meta.s[0] * a.scale * .22, s = Math.sin(a.yaw), c = Math.cos(a.yaw), Y = [[0, 0], [0, L], [0, -L], [W, L * .5], [-W, L * .5], [W, -L * .5], [-W, -L * .5]].map(([p, q]) => this.surface(a.pos.x + q * s + p * c, a.pos.z + q * c - p * s)).sort((p, q) => p - q), y = a.top < .9 ? this.surface(a.pos.x, a.pos.z) : Y[a.o.lie ? 4 : 3]; a.o.y = a.pos.y = a.home.y = y - Math.min(.03, a.top * .02); }
  }
  mark(id, x, y, z, r, h, o = {}) { const p = { id, pos: V3(x, y, z), r, h, ...o }; this.poi.push(p); return p; }
  // ---------------------------------------------------------------- сборка базовой сцены
  async base() {
    const d = this.def, s = this.scene; this.noise = await this.A.texture('tex/noise.webp'); this.wn = await this.A.texture('tex/water_n.webp'); U.uNoise.value = this.noise;
    this.sunDir = V3(...(d.sun?.dir || [.4, .7, .4])).normalize(); U.uSunDir.value.copy(this.sunDir);
    const L = d.sun || {}; const sun = this.sun = new THREE.DirectionalLight(L.col || '#fff0d8', L.i ?? 3.2); sun.position.copy(this.sunDir).multiplyScalar(60); sun.castShadow = d.shadow !== false; const S = d.shadowR || 34; const c = sun.shadow.camera; c.left = -S; c.right = S; c.top = S; c.bottom = -S; c.near = 1; c.far = 160; sun.shadow.mapSize.set(this.q.shadow, this.q.shadow); sun.shadow.bias = -.0004; sun.shadow.normalBias = .05; sun.shadow.radius = 2; s.add(sun, sun.target);
    this.hemi = new THREE.HemisphereLight(d.amb?.sky || '#bcd4ee', d.amb?.gr || '#6a5a40', d.amb?.i ?? 1.5); s.add(this.hemi);
    this.sky = makeSky(d.sky || {}, this.noise); s.add(this.sky);
    this.envRT = envFromSky(this.g.gfx.r, this.sky, d.envGround || '#5a5444'); this.env = this.envRT.texture; s.add(this.sky);
    if (d.paths) for (const p of d.paths) this.path(p.pts, p.w, p.closed ?? true);
    if (d.ground) {
      const g = d.ground, ls = await Promise.all(g.layers.map(async l => ({ ...l, ...(await this.tex(l.t)) })));
      this.terrain = this.add(makeTerrain({ R: g.R || 100, seg: Math.round((g.seg || 170) * (this.q.detail < .6 ? .7 : 1)), height: (x, z) => this.h(x, z), weights: (x, z, y, sl) => g.w(x, z, y, sl, this), layers: ls, caus: !!d.caus, tint: g.tint, rough: g.rough, bump: g.bump }));
    }
  }
  /** Вода. */
  water(y, o = {}) { const w = makeWater({ y, height: (x, z) => this.h(x, z), normalTex: this.wn, R: 46, ...o }); w.userData.ground = 1; this.add(w); this.wat = { y, o, mesh: w }; return w; }
  /** Отражения в воде («Ультра»): зеркальный кадр, только если вода видна. */
  pre(gfx, cam) {
    const w = this.wat?.mesh; if (!w) return; const M = w.userData.mir; M.uRo.value = 0; if (!gfx.q.mirror || this.noRef) return; cam.updateMatrixWorld(); _fr.setFromProjectionMatrix(_pv.multiplyMatrices(cam.projectionMatrix, _vi.copy(cam.matrixWorld).invert())); if (w.userData.wet.some(s => _fr.intersectsSphere(s)) && gfx.mirror(this.mir ||= { ...M }, this.scene, cam, this.wat.y, [w], { mip: false, sink: .03 })) M.uRo.value = 1;
  }
  finish() {
    if (this.blobs === undefined) this.blobs = this.contact();
    // карта окружения — всем PBR-материалам сцены; неподвижному — без пересчёта матриц
    this.scene.traverse(o => { const ms = Array.isArray(o.material) ? o.material : o.material ? [o.material] : []; for (const m of ms) if (m.isMeshStandardMaterial) m.envMap = this.env; if (o.isMesh && !o.isSkinnedMesh && !o.isInstancedMesh && !o.userData.dyn && !o.userData.update && o.parent === this.scene) { o.updateMatrix(); o.matrixAutoUpdate = false; } });
  }
  enter() {
    const d = this.def, F = d.fog || {}; const C = (u, c, k = 1) => u.value.set(c).multiplyScalar(k);
    U.uSunDir.value.copy(this.sunDir); U.uSunCol.value.set(d.sun?.col || '#fff0d8').multiplyScalar((d.sun?.i ?? 3.2) / 3); C(U.uFogCol, F.col || d.sky?.hor || '#c8d4dc', F.k ?? 1); C(U.uFogSun, F.sun || d.sky?.sunC || F.col || '#ffe8c0', F.sk ?? 1);
    U.uFogP.value.set(F.d ?? .006, F.h ?? .06, F.y ?? 0, F.max ?? .97); U.uWind.value.set(...(d.wind || [.8, .6, .35, 1])); U.uCaus.value.set(d.caus || 0, d.causY ?? 99, d.causK ?? .25, 0); U.uNoise.value = this.noise;
    const g = this.g.gfx; g.exposure = d.exposure ?? .75; Object.assign(g.look, { bloom: .5, thr: 1.1, vig: .22, sat: 1.06, con: 1.03, tint: [1, 1, 1], lift: [0, 0, 0], shafts: 0, water: 0, grain: .018 }, d.look || {});
    this.finish();
  }
  update(dt, t, P) {
    const u = this.sun; if (u) { const S = 2; const tx = Math.round(P.x / S) * S, tz = Math.round(P.z / S) * S; u.target.position.set(tx, P.y - 1, tz); u.position.copy(u.target.position).addScaledVector(this.sunDir, 70); }
    for (const a of this.animals) a.update(dt, t, P, this);
    for (const f of this.ups) f(dt, t, P); this.blobs?.();
  }
  /** Мягкие тени-пятна под зверями: в тени деревьев без них лапы «висят». */
  contact() {
    const L = this.def.swimTop ? [] : this.animals.filter(a => a.mode !== 'path' || a.o.onGround); if (!L.length) return null;
    const m = shader({ transparent: true, depthWrite: false, vert: 'varying vec2 vP; varying vec3 vW; void main(){ vP = position.xz * 2.; vec4 w = modelMatrix * instanceMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; gl_Position.z -= .0006 * gl_Position.w; }', frag: 'varying vec2 vP; varying vec3 vW; void main(){ float a = pow(max(0., 1. - length(vP)), 1.25) * .62 * smoothstep(42., 18., length(vW - cameraPosition)); if (a < .004) discard; gl_FragColor = vec4(0., 0., 0., a); }' });
    const o = new THREE.InstancedMesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), m, L.length); o.frustumCulled = false; o.renderOrder = 1; o.userData.dyn = 1; this.add(o); const mm = new THREE.Matrix4(), q = new THREE.Quaternion(), q2 = new THREE.Quaternion(), up = V3(0, 1, 0), n = V3(), p = V3(), s = V3(), C = L.map(() => [1e9, 0, 0, 0, 0]);
    return () => { L.forEach((a, i) => { const c = C[i], x = a.pos.x, z = a.pos.z; if (Math.abs(c[0] - x) + Math.abs(c[1] - z) > .06) { const e = .3, g = this.h(x, z, a.pos.y + .5); c[0] = x; c[1] = z; c[2] = g; c[3] = (this.h(x - e, z, a.pos.y + .5) - this.h(x + e, z, a.pos.y + .5)) / (2 * e); c[4] = (this.h(x, z - e, a.pos.y + .5) - this.h(x, z + e, a.pos.y + .5)) / (2 * e); } const on = a.obj.visible !== false && a.dist < 44 && Math.abs(a.pos.y - c[2]) < .22 * Math.max(1, a.top); n.set(clamp(c[3], -.9, .9), 1, clamp(c[4], -.9, .9)).normalize(); q.setFromUnitVectors(up, n).multiply(q2.setFromAxisAngle(up, a.yaw)); const k = a.scale, M_ = a.meta.s; p.set(x, c[2] + .025, z); s.set(on ? Math.max(M_[0] * 1.9, M_[2] * .42) * k : 1e-5, 1, on ? M_[2] * 1.02 * k : 1e-5); o.setMatrixAt(i, mm.compose(p, q, s)); }); o.instanceMatrix.needsUpdate = true; };
  }
  /** Зверь подал голос сам. Больше двух разом не кричат. */
  voice(a) { const A = this.g.audio; if (A && A.on.filter(o => o.who).length < 2) A.voice(a.name, a.pos, a.scale, a); }
  dispose() {
    const own = new Set(); this.scene.traverse(o => { if (o.isSkinnedMesh) { o.skeleton?.dispose?.(); return; } if (o.geometry) own.add(o.geometry); const ms = Array.isArray(o.material) ? o.material : [o.material]; for (const m of ms) if (m) { own.add(m); if (m.map && m.map.isCanvasTexture) own.add(m.map); } if (o.isInstancedMesh) o.dispose(); }); own.forEach(x => x.dispose()); this.mir?.rt?.dispose(); this.sun?.shadow.dispose?.(); this.envRT?.dispose(); this.scene.clear(); this.gone = true;
  }
  // ---------------------------------------------------------------- флора
  /** Деревья: ближние (с коллайдерами) и дальние (упрощённые). */
  async trees(type, o = {}) {
    const { n = 14, r0 = 8, r1 = this.R, far = 0, farR = [this.R + 2, this.R + 38], variants = 3, scale = [.85, 1.15], pad = 1.6, min = 3.2, test, at, seed = 1, sink = .1, color, leaf, bark, trans = .8, trunkK = 1, poi, lod = 1, opts } = o;
    const isP = !TREES[type] && type !== 'bamboo', mk = (s, l) => type === 'bamboo' ? growBamboo(s, l > .6 ? 11 : 7) : isP ? growPalm(type, s, l) : growTree(type, s, l);
    const probe = mk(seed, 1), bn = bark || probe.S.bark, bt = await this.tex(bn), cn = leaf || probe.S.leaf, ct = cn ? await this.card(cn) : null, wl = probe.hang ? await this.card('willow') : null;
    const bm = surfMat(bt, { wind: 'tree', env: .25, id: 'bark', color: o.barkColor }), lm = ct ? leafMat(ct, { trans, color, cut: ct.image.height, emissive: o.emissive, ei: o.ei }) : null, hm = wl ? leafMat(wl, { trans, cut: 512, color }) : null;
    const put = (list, l, vs, near) => {
      for (let v = 0; v < vs; v++) {
        const T = v === 0 && l === 1 ? probe : mk(seed + v * 7 + (near ? 0 : 50), l), ms = list.filter((_, i) => i % vs === v); if (!ms.length) continue;
        const mats = ms.map(([x, z, s, y, yaw]) => { const k = s || lerp(...scale, this.r()); const yy = (y ?? this.h(x, z)) - sink * k; if (near) { const tr = Math.max(.12, T.r * 1.15 * k * trunkK); if (!T.S.leaf || T.r > .05) this.circle(x, z, tr); this.placed.push([x, z, k, T.h * k, tr]); } return M(x, yy, z, 0, yaw ?? this.r() * TAU, 0, k); });
        if (T.bark) this.lodSet([T.bark], bm, mats, { shadow: near }); if (T.leaf && lm) this.lodSet([T.leaf], lm, mats, { shadow: near, receive: near }); if (T.hang) this.lodSet([T.hang], hm, mats, { shadow: false });
      }
    };
    this.placed = []; const near = at || this.spots(n, { r0, r1, pad, min, test }); put(near, lod, Math.min(variants, near.length), true);
    if (far) { const pts = []; for (let i = 0; i < far * (this.q.detail < .6 ? .6 : 1); i++) { const a = this.r() * TAU, q = Math.sqrt(lerp(farR[0] ** 2, farR[1] ** 2, this.r())), x = Math.sin(a) * q, z = Math.cos(a) * q; if (o.farTest && !o.farTest(x, z)) continue; pts.push([x, z]); } put(pts, .5, Math.min(2, variants), false); }
    const id = poi === false ? null : poi || PLANT_OF[type]; if (id) for (const [x, z, k, h, tr] of this.placed.slice(0, 12)) this.mark(id, x, this.h(x, z), z, Math.max(tr, .35) + .15, Math.min(h * .55, 6), { plant: 1 });
    return this.placed;
  }
  /** Трава и цветы карточками, порезано на клетки для отсечения. */
  async grass(cardName, { n = 1200, r1 = this.R + 5, r0 = 0, w = .9, h = .8, pad = .15, test, scale = [.7, 1.3], color, trans = .7, cards = 3, clump = 0, wind = 'grass', cell = 13, tintv = .18, at, poi, sink = .03, dens = true, caus, up = 1, emissive, ei } = {}) {
    const t = await this.card(cardName), g = tuftGeo(cards, w, h, 3), m = leafMat(t, { wind, trans, color, cut: t.image.height, id: 'g', caus, emissive, ei }); const N = at ? at.length : Math.round(n * (dens ? this.q.grass : 1)), C = new Map(); let k = 0, i = 0;
    while (i < N && k++ < N * 12) {
      let x, z; if (at) { [x, z] = at[i]; } else { const a = this.r() * TAU, q = Math.sqrt(lerp(r0 * r0, r1 * r1, this.r())); x = Math.sin(a) * q; z = Math.cos(a) * q; if (clump && noise(x * .16 + clump, z * .16 - clump) < -.02) continue; if (pad > -5 && this.pathD(x, z) < pad) continue; if (test && !test(x, z)) continue; }
      i++; const s = lerp(...scale, this.r()), y = this.h(x, z), e = .5, nx = (this.h(x - e, z) - this.h(x + e, z)), nz = (this.h(x, z - e) - this.h(x, z + e)); const mm = M(x, y - sink, z, nz * .5, this.r() * TAU, 0, s, s * (.85 + this.r() * .3) * up, s), key = Math.round(x / cell) * 100 + Math.round(z / cell); const v = 1 + (this.r() - .5) * 2 * tintv + noise(x * .12, z * .12) * .18; if (!C.has(key)) C.set(key, []); C.get(key).push({ m: mm, c: new THREE.Color(v, v, v * .96) }); void nx;
      if (poi && this.poi.length < 200 && i % Math.max(1, Math.floor(N / 14)) === 0 && Math.hypot(x, z) < this.R - 1) this.mark(poi, x, y, z, w * .5 * s, h * s, { plant: 1 });
    }
    for (const l of C.values()) { const im = instanced(g, m, l, { shadow: false }); this.add(im); }
  }
  /** Газон из настоящих травинок. */
  async lawn({ n = 9000, h = .22, r1 = this.R, cols, pad = .1, test, cell = 10, k = 7, spread = .17, w = .014, scale = [.7, 1.3], trans = .8 } = {}) {
    const g = bladeGeo(k, h, w, spread, 3, cols), m = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide }); patch(m, { wind: 'grass', foliage: trans, id: 'blade' }); const N = Math.round(n * this.q.grass), C = new Map(); let i = 0, q = 0;
    while (i < N && q++ < N * 6) { const a = this.r() * TAU, d = Math.pow(this.r(), .62) * r1, x = Math.sin(a) * d, z = Math.cos(a) * d; if (this.pathD(x, z) < pad || (test && !test(x, z))) continue; i++; const s = lerp(...scale, this.r()), key = Math.round(x / cell) * 100 + Math.round(z / cell), v = 1 + (this.r() - .5) * .3 + noise(x * .13, z * .13) * .3; if (!C.has(key)) C.set(key, []); C.get(key).push({ m: M(x, this.h(x, z) - .02, z, 0, this.r() * TAU, 0, s), c: new THREE.Color(v, v, v * .95) }); }
    for (const l of C.values()) this.add(instanced(g, m, l, { shadow: false }));
  }
  async bushes(cardName, { n = 12, size = 1.1, r0 = 6, r1 = this.R, far = 0, scale = [.7, 1.3], pad = 1, min = 2, test, at, color, trans = .8, poi, cnt = 26, flat = .75, cs = .8, solid = .35, emissive, ei } = {}) {
    const t = await this.card(cardName), m = leafMat(t, { trans, color, cut: t.image.height, emissive, ei }); const sp = at || this.spots(n, { r0, r1, pad, min, test }); const g = [growBush(3, { size, n: cnt, flat, card: cs }), growBush(8, { size, n: cnt, flat, card: cs })];
    for (let i = 0; i < far; i++) { const a = this.r() * TAU, q = lerp(this.R + 1, this.R + 28, this.r()); sp.push([Math.sin(a) * q, Math.cos(a) * q, 0, 1]); }
    for (let v = 0; v < 2; v++) { const l = sp.filter((_, i) => i % 2 === v); if (!l.length) continue; this.add(instanced(g[v], m, l.map(([x, z, , f]) => { const s = lerp(...scale, this.r()); if (solid && !f) this.circle(x, z, size * s * solid); if (poi && !f) this.mark(poi, x, this.h(x, z), z, size * s * .8, size * s, { plant: 1 }); return M(x, this.h(x, z) - .05, z, 0, this.r() * TAU, 0, s); }), { shadow: true })); }
  }
  // ---------------------------------------------------------------- модели Poly Haven
  ph(n) { this.use('m:' + n); return this.A.model(n); }
  /** Одна вещь на своём месте. o: { y, yaw, s, col (радиус препятствия), top, tilt: [x, z], tint, only, shadow, dyn } */
  async prop(n, x, z, o = {}) {
    const T = await this.ph(n), g = T.scene.clone(), s = o.s ?? 1; if (o.only) for (const c of [...g.children]) if (!o.only.test(c.name)) g.remove(c); const y = o.y ?? this.h(x, z); g.position.set(x, y, z); g.rotation.set(o.tilt?.[0] || 0, o.yaw || 0, o.tilt?.[1] || 0, 'YXZ'); g.scale.setScalar(s);
    g.traverse(q => { if (!q.isMesh) return; if (o.shadow === false) q.castShadow = false; if (o.tint) { const k = q.material.uuid; q.material = (g.userData.mt ||= {})[k] ||= this.tinted(q.material, o.tint); } if (!o.dyn) q.matrixAutoUpdate = true; }); if (o.col) this.circle(x, z, o.col, o.top ? y + o.top : 99); g.userData.dyn = 1; this.add(g); if (!o.dyn) { g.updateMatrixWorld(true); g.traverse(q => { q.matrixAutoUpdate = false; q.matrixWorldAutoUpdate = true; }); } return g;
  }
  tinted(m, c) { const q = m.clone(); q.color.set(c); q.onBeforeCompile = m.onBeforeCompile; q.customProgramCacheKey = m.customProgramCacheKey; return q; }
  /** Живые растения и коряги Poly Haven: число зависит от уровня графики. */
  greens(names, { n = 20, lum = 1.5, ...o } = {}) { return this.phs(names, { tint: new THREE.Color(lum, lum, lum * .88), n: Math.max(1, Math.round(n * Math.min(1.25, this.q.detail))), pad: .25, sink: .01, scale: [.85, 1.35], ...o }); }
  /** Россыпь моделей. at: [[x, z, масштаб, курс, y]]; pick — отбор вариантов; norm — привести к радиусу 1 (камни). */
  async phs(names, o = {}) {
    const { n = 10, r0 = 5, r1 = this.R + 6, size, scale = [.8, 1.2], pad = .7, min = 1, test, at, pick, norm, sink = .02, tilt = 0, solid = 0, shadow = true, tint, poi, dist = 12, max, flat = [1, 1, 1], far = 0, moss } = o;
    const its = (await Promise.all([names].flat().map(q => this.ph(q)))).flatMap(T => T.items).filter(i => !pick || pick.test(i.name)), sp = (at || this.spots(n, { r0, r1, pad, min, test })).slice(); for (let i = 0; i < far; i++) { const a = this.r() * TAU, q = lerp(this.R + 1, this.R + 26, this.r()); sp.push([Math.sin(a) * q, Math.cos(a) * q]); }
    const mc = new Map(), mt = m => { if (!tint && !moss) return m; if (!mc.has(m)) { const q = this.tinted(m, tint || '#ffffff'); moss?.(q); mc.set(m, q); } return mc.get(m); };
    its.forEach((it, v) => {
      const L = sp.filter((_, i) => i % its.length === v); if (!L.length) return; const k = norm ? 1 / it.r : 1;
      const ms = L.map(([x, z, s0, yw, y0]) => { const s = s0 || (size ? lerp(...size, Math.pow(this.r(), 1.8)) : lerp(...scale, this.r())), y = y0 ?? this.h(x, z), S = s * k; if (solid && Math.hypot(x, z) < this.R + 2) this.circle(x, z, it.r * S * solid * Math.max(flat[0], flat[2]), y + it.h * S * flat[1] * (1 - sink)); if (poi && Math.hypot(x, z) < this.R) this.mark(poi, x, y, z, Math.max(.25, it.r * S), Math.max(.3, it.h * S), { plant: 1 }); return M(x, y - sink * it.h * S * flat[1], z, (this.r() - .5) * tilt, yw ?? this.r() * TAU, (this.r() - .5) * tilt, S * flat[0], S * flat[1], S * flat[2]); });
      if (norm) for (const p of it.parts) this.solids.push({ geo: p.geo, ms }); for (const p of it.parts) this.lodSet(p.far ? [p.geo, p.far] : [p.geo], mt(p.mat), ms, { dist: dist * Math.max(1, it.r * k), max, shadow: shadow && p.shadow });
    }); return its;
  }
  async rocks(texName, o = {}) {
    const P = o.ph === undefined ? PH_ROCKS[texName] : o.ph; if (!P || o.caus || o.opt?.cut) return this.rocks0(texName, o);
    const q = o.opt || {}; return this.phs(P.m, { n: 14, r0: 6, r1: this.R + 14, size: [.4, 1.6], pad: .8, min: 1.2, solid: .8, ...o, tilt: (o.tilt ?? .25) * .45, norm: 1, sink: (o.sink ?? .2) * .8 + .06, flat: [q.sx || 1, (q.sy ?? .7) / .7, q.sz || 1], tint: new THREE.Color(P.c).multiply(new THREE.Color(o.color || '#ffffff')) });
  }
  async rocks0(texName, { n = 14, r0 = 6, r1 = this.R + 14, size = [.4, 1.6], variants = 3, pad = .8, min = 1.2, test, at, opt = {}, color, solid = .8, sink = .2, caus, rough = 1, tilt = .25, shadow = true, env } = {}) {
    const t = await this.tex(texName), m = surfMat(t, { color, caus, rough, id: 'rock', env }); const sp = at || this.spots(n, { r0, r1, pad, min, test });
    for (let v = 0; v < variants; v++) { const l = sp.filter((_, i) => i % variants === v); if (!l.length) continue; const G = rockGeo(11 + v * 5 + (opt.seed || 0), { ...opt }), ms = l.map(([x, z, s0, y]) => { const s = s0 || lerp(...size, Math.pow(this.r(), 1.8)); if (solid && Math.hypot(x, z) < this.R + 2) this.circle(x, z, s * solid * Math.max(opt.sx || 1, opt.sz || 1) * .9, (y ?? this.h(x, z)) + s * (opt.sy ?? .7)); return M(x, (y ?? this.h(x, z)) - sink * s, z, (this.r() - .5) * tilt, this.r() * TAU, (this.r() - .5) * tilt, s); }); this.solids.push({ geo: G, ms }); this.add(instanced(G, m, ms, { shadow })); }
  }
  /** Инстансы с двумя уровнями детализации. Списки пересобираются, когда посетитель отходит или поворачивается: то, что у него за спиной, рисуется только в тень. */
  lodSet(geos, mat, mats, { dist = 13, max = 1e9, shadow = true, receive = true } = {}) {
    const P = mats.map(m => { const l = m.m || m, e = l.elements; return { l, c: m.c, x: e[12], z: e[14], s: Math.hypot(e[0], e[1], e[2]) }; }), D = dist * this.q.lod, H = im => { im.onBeforeShadow = () => { im.count = im.all; }; im.onBeforeRender = () => { im.count = im.vis; }; im.vis = im.all = mats.length; return im; }; let rr = 0; const pa = geos[0].attributes.position; for (let i = 0; i < pa.count; i++) rr = Math.max(rr, Math.hypot(pa.getX(i), pa.getZ(i)));
    const im = geos.map(g => { const o = H(new THREE.InstancedMesh(g, mat, mats.length)); o.castShadow = shadow; o.receiveShadow = receive; o.frustumCulled = false; o.userData.dyn = 1; o.instanceMatrix.setUsage(THREE.DynamicDrawUsage); return this.add(o); }), hid = im.map(() => []); let lx = 1e9, lz = 1e9, ly = 0, lp = 0, lf = 0, la = 0;
    const f = (dt, t, p) => { const cam = this.g.cam, C = this.g.player, yaw = C.yaw, pt = C.pitch, all = !!this.nocull || this.g.state === 'title'; if (Math.hypot(p.x - lx, p.z - lz) < 1.2 && Math.abs(yaw - ly) < .06 && Math.abs(pt - lp) < .06 && Math.abs(cam.fov - lf) < 2 && all === la) return; lx = p.x; lz = p.z; ly = yaw; lp = pt; lf = cam.fov; la = all;
      const tv = Math.tan((cam.fov + 3) * Math.PI / 360), fw = Math.cos(pt) - tv * Math.abs(Math.sin(pt)) - .04, half = all || fw < .05 ? 9 : Math.atan2(tv * cam.aspect, fw) + .12, vx = -Math.sin(yaw), vz = -Math.cos(yaw), n = im.map(() => 0); hid.forEach(h => { h.length = 0; });
      const put = (k, q) => { im[k].setMatrixAt(n[k], q.l); if (q.c) im[k].setColorAt(n[k], q.c); n[k]++; };
      for (const q of P) { const dx = q.x - lx, dz = q.z - lz, d0 = Math.hypot(dx, dz), d = d0 / Math.max(q.s, .3); if (d > max) continue; const k = d < D ? 0 : im.length - 1, r = rr * q.s + 1.6; if (half > 3 || d0 < r || Math.acos(clamp((dx * vx + dz * vz) / d0, -1, 1)) - Math.asin(r / d0) < half) put(k, q); else hid[k].push(q); }
      im.forEach((o, k) => { o.vis = n[k]; if (shadow) for (const q of hid[k]) put(k, q); o.all = o.count = n[k]; o.visible = n[k] > 0; o.instanceMatrix.needsUpdate = true; if (o.instanceColor) o.instanceColor.needsUpdate = true; }); }; this.on(f); return im;
  }
  /** Инстансы готовой геометрии по точкам. */
  scatter(geo, mat, sp, { scale = [.8, 1.2], sink = .02, tilt = 0, solid = 0, shadow = true, poi, ph = 1, y, dist, max } = {}) { const l = sp.map(([x, z, s0]) => { const s = s0 || lerp(...scale, this.r()), yy = y ?? this.h(x, z); if (solid) this.circle(x, z, solid * s); if (poi) this.mark(poi, x, yy, z, Math.max(.25, solid * s), ph * s, { plant: 1 }); return M(x, yy - sink * s, z, (this.r() - .5) * tilt, this.r() * TAU, (this.r() - .5) * tilt, s); }); if (!l.length) return null; if (solid) this.solids.push({ geo: Array.isArray(geo) ? geo[0] : geo, ms: l }); if (Array.isArray(geo)) return this.lodSet(geo, mat, l, { dist, max, shadow }); return this.add(instanced(geo, mat, l, { shadow })); }
  // ---------------------------------------------------------------- фауна
  async animal(name, o = {}) {
    const T = await this.tplt(name); const a = new Animal(T, { seed: this.r() * 100, ...o }); const [x, z] = o.at || [0, 0]; if (a.mode === 'path') { a.obj.position.set(0, -50, 0); } else a.place(x, o.y ?? this.h(x, z), z, o.yaw ?? this.r() * TAU);
    if (o.home) a.home.set(o.home[0], 0, o.home[1]); this.scene.add(a.obj); this.animals.push(a); if (o.eyeGlow) a.model.traverse(m => { if (m.userData.eye) { m.material = m.material.clone(); m.material.emissive.set(o.eyeGlow); } });
    if (o.info !== false) a.poi = this.mark(o.id || name, 0, 0, 0, Math.max(a.rad, .3) + .12, Math.max(a.top, .35), { animal: a }); return a;
  }
  async herd(name, { n = 4, at = [0, 0], r = 6, scale = [.92, 1.08], young = 0, ...o } = {}) { const l = []; for (let i = 0; i < n; i++) { let x, z, k = 0; do { const a = this.r() * TAU, q = Math.sqrt(this.r()) * r; x = at[0] + Math.sin(a) * q; z = at[1] + Math.cos(a) * q; } while (k++ < 30 && !this.free(x, z, INDEX[name].s[2] * .55)); const y = i >= n - young; l.push(await this.animal(name, { at: [x, z], home: at, r, mode: 'roam', scale: (y ? .55 : 1) * lerp(...scale, this.r()), ...o, id: o.id || name })); } return l; }
  loop(pts, closed = true) { return new THREE.CatmullRomCurve3(pts.map(p => V3(...p)), closed, 'centripetal'); }
  ringPath(r, y, { cx = 0, cz = 0, wob = .2, vy = 0, n = 9, dir = 1, ph = 0 } = {}) { const p = []; for (let i = 0; i < n; i++) { const a = dir * i / n * TAU + ph, q = r * (1 + (this.r() - .5) * 2 * wob); p.push([cx + Math.sin(a) * q, y + (this.r() - .5) * 2 * vy, cz + Math.cos(a) * q]); } return this.loop(p); }
  /** Стая/косяк по модели. mode: fish | bird */
  async swarm(name, { n = 30, at = [0, 3, 0], r = 6, h = 2, speed = 1, scale = 1, vary = .25, mode = 'fish', info = true, ring = false, amp = 1, rate = 1, seed = 3, lv = 1 } = {}) {
    const T = await this.tplt(name), bk = name + lv; if (!this.bake.has(bk)) this.bake.set(bk, bakeStatic(T, lv)); const b = this.bake.get(bk), L = INDEX[name].s[2]; const m = new THREE.MeshStandardMaterial({ map: b.map, normalMap: b.normalMap, roughness: .5 }); m.envMapIntensity = .8;
    const f = v => v.toFixed(3); patch(m, { id: 'swarm' + mode + f(L) + f(amp) + f(rate), caus: true, vPars: 'attribute float aPh;' }); const ob = m.onBeforeCompile; m.onBeforeCompile = s => { ob(s); s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', mode === 'fish' ? `vec3 transformed = position; { float k = clamp(.5 - position.z / ${f(L)}, 0., 1.); transformed.x += sin(uTime * ${f(9 * rate)} + aPh * 3. - k * 3.6) * k * k * ${f(L * .11 * amp)}; }` : `vec3 transformed = position; { float ax = abs(position.x); float fl = sin(uTime * ${f(9 * rate)} + aPh * 5.) * .62 + .10; transformed.y += ax * fl * .9 - max(ax - ${f(INDEX[name].s[0] * .25)}, 0.) * fl * .7; }`); };
    const geo = b.geo.clone(); const s = new Swarm({ geo, mat: m, n: Math.max(4, Math.round(n * (this.q.detail < .6 ? .6 : 1))), center: V3(...at), r, h, speed, scale, vary, seed, ring }); s.mesh.castShadow = false; s.mesh.receiveShadow = false; this.add(s.mesh); s.mesh.userData.dyn = 1; this.on((dt, t, P) => s.update(dt, t, P));
    if (info) { for (let i = 0; i < 3; i++) { const p = this.mark(name, 0, 0, 0, Math.max(.35, L * scale * .7), Math.max(.5, L * scale)); p.track = () => { const q = s.p[(i * 7) % s.n].p; p.pos.set(q.x, q.y - p.h / 2, q.z); }; } } return s;
  }
  /** Большой косяк мелкой серебристой рыбы. */
  school({ n = 600, at = [0, 3, 0], r = 6, h = 5, speed = 1.8, size = .22, seed = 4, back = '#2c4a66', side = '#c8dce8', belly = '#f4faff', avoid = 3, metal = .55, glow = 0, vary = .2, ring } = {}) {
    const G = new Geo(), B = new THREE.Color(back), S = new THREE.Color(side), W = new THREE.Color(belly), c = new THREE.Color(), K = [[.5, .004, 0], [.38, .075, .055], [.16, .125, .085], [-.10, .115, .075], [-.32, .05, .03], [-.40, .035, .016]], sg = 8; K.forEach(([z, ry, rx]) => { for (let i = 0; i < sg; i++) { const a = i / sg * TAU, y = Math.cos(a), x = Math.sin(a); c.copy(S).lerp(y > 0 ? B : W, Math.min(1, Math.abs(y) * 1.1)); G.vert(x * rx * size * 1.6, y * ry * size * 1.6, z * size, x, y * .6, 0, 0, 0, c); } }); for (let k = 0; k < K.length - 1; k++) for (let i = 0; i < sg; i++) { const a = k * sg + i, b = k * sg + (i + 1) % sg, d = a + sg, e = b + sg; G.i.push(a, b, d, b, e, d); } const o = G.count, T = c.copy(S).multiplyScalar(.7); G.vert(0, 0, -.36 * size, 1, 0, 0, 0, 0, T); G.vert(0, .17 * size, -.56 * size, 1, 0, 0, 0, 0, T); G.vert(0, -.17 * size, -.56 * size, 1, 0, 0, 0, 0, T); G.vert(0, 0, -.47 * size, 1, 0, 0, 0, 0, T); G.i.push(o, o + 1, o + 3, o, o + 3, o + 2); G.vert(0, .17 * size, .1 * size, 1, 0, 0, 0, 0, B); G.vert(0, .25 * size, -.04 * size, 1, 0, 0, 0, 0, B); G.vert(0, .14 * size, -.16 * size, 1, 0, 0, 0, 0, B); G.i.push(o + 4, o + 5, o + 6);
    const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .28, metalness: metal, side: THREE.DoubleSide }); if (glow) { m.emissive.set(side); m.emissiveIntensity = glow; } const f = v => v.toFixed(3); patch(m, { id: 'school' + f(size), caus: true, vPars: 'attribute float aPh;' }); const ob = m.onBeforeCompile; m.onBeforeCompile = s => { ob(s); s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', `vec3 transformed = position; { float k = clamp(.5 - position.z / ${f(size)}, 0., 1.); transformed.x += sin(uTime * 13. + aPh * 3. - k * 3.6) * k * k * ${f(size * .16)}; }`); };
    const s = new Swarm({ geo: G.build(), mat: m, n: Math.round(n * (this.q.detail < .6 ? .5 : this.q.detail)), center: V3(...at), r, h, speed, scale: 1, vary, seed, ring, avoid }); s.mesh.castShadow = s.mesh.receiveShadow = false; s.mesh.userData.dyn = 1; this.add(s.mesh); this.on((dt, t, P) => s.update(dt, t, P)); return s;
  }
  // ---------------------------------------------------------------- эффекты
  fx(kind, o, k = 1) { return this.add(particles(kind, o, k * (this.q.detail < .6 ? .45 : 1))); }
  rays(o) { if (this.q.detail < .6) o = { ...o, n: Math.round((o.n || 14) * .5) }; return this.add(shafts({ dir: this.sunDir, ...o })); }
  upd(mesh) { this.add(mesh); mesh.userData.dyn = 1; this.on((dt, t, P) => mesh.userData.update(dt, t, P, this)); return mesh; }
  butterflies(kinds, n, at, r, o = {}) { const m = this.upd(butterflies(kinds, Math.round(n * (this.q.detail < .6 ? .6 : 1)), V3(at[0], 0, at[1]), r, o.H, o.size, o.glow)); if (o.id) for (let i = 0; i < 3; i++) { const p = this.mark(o.id, 0, 0, 0, .35, .4); p.track = () => { m.getMatrixAt(i, _mm); p.pos.setFromMatrixPosition(_mm); p.pos.y -= .2; }; } return m; }
  jellies(n, at, r, h, o = {}) { const m = this.upd(jellies(n, V3(...at), r, h, o)); if (o.id) for (let i = 0; i < Math.min(4, n); i++) { const p = this.mark(o.id, 0, 0, 0, .6, 1.2); p.track = () => { m.getMatrixAt(i, _mm); p.pos.setFromMatrixPosition(_mm); p.pos.y -= .8; }; } return m; }
  flock(n, at, r, h, o) { return this.upd(flock(n, V3(...at), r, h, o)); }
  seed(x, z, y) { const g = goldenSeed(), i = this.seeds.length; g.position.set(x, y ?? this.h(x, z) + .55, z); g.userData.key = this.id; this.add(g); this.seeds.push(g); this.on((dt, t) => { if (!g.visible) return; g.userData.spin.rotation.y = t * 1.4; g.children[0].position.y = Math.sin(t * 1.7 + i) * .06; }); return g; }
  /** Проверка столкновений игрока. */
  collide(p, rad) {
    const L = Math.hypot(p.x, p.z), lim = this.R; if (L > lim) { p.x *= lim / L; p.z *= lim / L; }
    for (const c of this.nearCol(p.x, p.z)) { if (p.y > c.top - .15 || p.y + 1.6 < c.bot) continue; const dx = p.x - c.x, dz = p.z - c.z, d = Math.hypot(dx, dz), m = c.r + rad; if (d < m && d > 1e-4) { p.x = c.x + dx / d * m; p.z = c.z + dz / d * m; } }
    for (const a of this.animals) { if (a.mode === 'path' && !a.o.onGround || a.o.solid === false || a.top < .4) continue; const dx = p.x - a.pos.x, dz = p.z - a.pos.z, s = Math.sin(a.yaw), c = Math.cos(a.yaw), hl = Math.max(0, a.meta.s[2] * a.scale * .36), al = clamp(dx * s + dz * c, -hl, hl), qx = a.pos.x + s * al, qz = a.pos.z + c * al, ex = p.x - qx, ez = p.z - qz, d = Math.hypot(ex, ez), m = Math.min(a.rad, 1.6) + rad * .7; if (a.pos.y > p.y + 1.7) continue; if (d < m && d > 1e-4) { p.x = qx + ex / d * m; p.z = qz + ez / d * m; } }
  }
}
const _mm = new THREE.Matrix4();
