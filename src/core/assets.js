import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { clone as skClone } from 'three/addons/utils/SkeletonUtils.js';
import { MeshoptSimplifier as SIM } from 'meshoptimizer/simplifier';
import INDEX from '../data/animals.json';
import { patch, U } from './mat.js';
import { OFFLINE } from './gfx.js';
import HDL from '../data/hd.json';
import FUR from '../data/fur.json';

export const BASE = (import.meta.env?.BASE_URL || './') + 'assets/';
/** Файл ресурса. В версии с диска браузер не даёт читать соседние файлы, поэтому там они лежат скриптами с base64. */
const PK = globalThis.__pk = globalThis.__pk || {}, HD = new Set(HDL);
const raw = p => new Promise((ok, no) => { PK[p] = s => { delete PK[p]; const b = atob(s), a = new Uint8Array(b.length); for (let i = 0; i < a.length; i++) a[i] = b.charCodeAt(i); ok(a.buffer); }; const s = document.createElement('script'); s.src = `${BASE}${p}.js`; s.onload = () => s.remove(); s.onerror = () => no(new Error('нет файла ' + p)); document.head.append(s); });
const TYPE = { webp: 'image/webp', jpg: 'image/jpeg', png: 'image/png' };
export { INDEX };

/** Загрузчик с кэшем и подсчётом ссылок: у каждого зала своя «корзина» ресурсов. */
export class Assets {
  constructor(gfx) {
    this.gfx = gfx; this.cache = new Map(); this.tl = new THREE.TextureLoader(); this.gl = new GLTFLoader(); this.gl.setMeshoptDecoder(MeshoptDecoder);
    this.pending = 0; this.done = 0;
  }
  async get(key, make) {
    let e = this.cache.get(key);
    if (!e) {
      this.pending++;
      e = { p: null, n: 0, v: null };
      e.p = make().then(v => { e.v = v; this.done++; return v; }, err => { this.done++; this.cache.delete(key); console.warn('asset', key, err); throw err; });
      this.cache.set(key, e);
    }
    return e.p;
  }
  progress() { return this.pending ? this.done / this.pending : 1; }
  texture(url, { srgb = false, repeat = true, aniso = 0, mip = true } = {}) {
    return this.get('t:' + url, async () => {
      const p = this.gfx.q.hd && HD.has(url) ? 'hd/' + url : url, u = OFFLINE ? URL.createObjectURL(new Blob([await raw(p)], { type: TYPE[p.split('.').pop()] })) : BASE + p, t = await this.tl.loadAsync(u); if (OFFLINE) URL.revokeObjectURL(u);
      if (srgb) t.colorSpace = THREE.SRGBColorSpace;
      if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
      t.anisotropy = aniso || this.gfx.q.aniso;
      if (!mip) { t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; }
      this.gfx.r.initTexture(t);
      return t;
    });
  }
  /** Пара цвет + нормаль/шероховатость. */
  async tex(name) { const [a, n] = await Promise.all([this.texture(`tex/${name}_a.webp`, { srgb: true }), this.texture(`tex/${name}_n.webp`)]); return { a, n }; }
  async bytes(p) { return new Uint8Array(OFFLINE ? await raw(p) : await (await fetch(BASE + p)).arrayBuffer()); }
  glb(p) { return OFFLINE ? raw(p).then(b => this.gl.parseAsync(b, '')) : this.gl.loadAsync(BASE + p); }
  card(name) { return this.texture(`cards/${name}.webp`, { srgb: true, repeat: false }); }
  animal(name) {
    return this.get('a:' + name, async () => {
      const g = await this.glb(`animals/${name}.glb`); await SIM.ready;
      const T = prepAnimal(name, g.scene, this.gfx); if (this.gfx.q.fur && FUR[name]) T.fur = makeFur(T, FUR[name], await (this.furBin ||= this.bytes('fur.bin')), this.gfx.q.fur); return T;
    });
  }
  model(name) {
    return this.get('m:' + name, async () => { const g = await this.glb(`models/${name}.glb`); await SIM.ready; return prepModel(name, g.scene, this.gfx); });
  }
  free(keys) {
    for (const k of keys) {
      const e = this.cache.get(k); if (!e || !e.v) continue;
      const v = e.v;
      if (v.isTexture) v.dispose();
      else if (v.a && v.a.isTexture) { v.a.dispose(); v.n.dispose(); }
      else { v.lod?.slice(1).forEach(g => g.dispose()); v.fur?.geo.dispose(); v.fur?.mat.dispose(); v.items?.forEach(i => i.parts.forEach(p => { p.geo.dispose(); p.far?.dispose(); p.mat.dispose(); })); (v.scene || v).traverse?.(o => { if (o.geometry) o.geometry.dispose(); const m = o.material; if (m) { for (const x of ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'aoMap', 'emissiveMap']) m[x]?.dispose(); [].concat(m).forEach(q => q.dispose?.()); } }); }
      this.cache.delete(k);
    }
  }
}

const FURRY = new Set(['cat', 'dog', 'bear', 'small', 'roo', 'sit', 'ape', 'hang', 'stand', 'hoof', 'bird', 'penguin', 'fly', 'spider']);
const EYE = { round: 'smoothstep(.215,.245,er)', big: 'smoothstep(.60,.64,er)', slit: 'smoothstep(.85,1.15,length(eu/vec2(.075,.36)))', flat: 'smoothstep(.85,1.15,length(eu/vec2(.40,.13)))' };

function eyeMat(m) {
  const pupil = m.userData.pupil || 'round', w = m.userData.white;
  const e = new THREE.MeshStandardMaterial({ color: m.color, roughness: .06, metalness: 0, name: 'eye' });
  e.envMapIntensity = 2.2;
  return patch(e, {
    id: 'eye' + pupil + (w ? w.map(x => x.toFixed(2)).join() : ''), vPars: 'varying vec2 vEu;', vBody: 'vEu = uv * 2. - 1.;', fPars: 'varying vec2 vEu;',
    fColor: `{ vec2 eu = vEu; float er = length(eu), an = atan(eu.y, eu.x); vec3 ir = diffuseColor.rgb;
      float fb = sin(an * 23. + sin(an * 7.) * 2.) * .5 + .5;
      vec3 c = ir * (.45 + 1.15 * smoothstep(.12, .46, er) * (.8 + .35 * fb)) * 1.15;
      c *= mix(.35, 1., smoothstep(.0, .5, .5 - eu.y * .8));
      c *= ${EYE[pupil] || EYE.round}; c *= 1. - .86 * smoothstep(.43, .54, er);
      c = mix(c, ${w ? `vec3(${w.map(x => x.toFixed(3)).join()})` : 'vec3(.035)'}, smoothstep(.54, .58, er)); diffuseColor.rgb = c + .004; }`,
  });
}

/** Упрощённые сетки для дальних планов: общие вершины, свой список треугольников. */
function lodChain(g, ks = [.34, .09]) {
  const P = g.attributes.position, n = P.count, p = new Float32Array(n * 3); for (let i = 0; i < n; i++) { p[i * 3] = P.getX(i); p[i * 3 + 1] = P.getY(i); p[i * 3 + 2] = P.getZ(i); }
  const ix = Uint32Array.from(g.index.array), out = [g];
  for (const k of ks) { const [r] = SIM.simplify(ix, p, 3, Math.floor(ix.length * k / 3) * 3, .2); const q = new THREE.BufferGeometry(); for (const a in g.attributes) q.setAttribute(a, g.attributes[a]); q.setIndex(new THREE.BufferAttribute(n > 65535 ? r : Uint16Array.from(r), 1)); q.boundingSphere = g.boundingSphere; q.boundingBox = g.boundingBox; out.push(q); }
  return out;
}

function prepAnimal(name, scene, gfx) {
  const meta = INDEX[name];
  scene.updateMatrixWorld(true);
  let bodyMat = null, lod = null;
  scene.traverse(o => {
    if (!o.isMesh) return;
    const m = o.material;
    if (m.name === 'eye') { o.material = eyeMat(m); o.castShadow = false; o.userData.eye = true; }
    else {
      const fur = FURRY.has(meta.k), marine = /fish|shark|whale|manta|octopus|squid|eel|sunfish|angler|seahorse|dumbo|fast|turtle/.test(meta.k);
      m.roughness = fur ? .92 : marine ? .52 : .78; m.metalness = 0; m.envMapIntensity = fur ? .35 : marine ? .9 : .6;
      if (m.normalMap) m.normalScale.set(1, 1);
      patch(m, { fuzz: fur ? .8 : .25, caus: marine, id: 'body' });
      bodyMat = m; o.castShadow = true; o.receiveShadow = true; o.userData.body = true; lod = lodChain(o.geometry);
    }
    if (o.isSkinnedMesh) { o.computeBoundingSphere(); o.boundingSphere.radius *= 1.3; }
    for (const k of ['map', 'normalMap']) if (o.material[k]) { o.material[k].anisotropy = gfx.q.aniso; gfx.r.initTexture(o.material[k]); }
  });
  return { name, scene, meta, mat: bodyMat, lod };
}
/** Модели Poly Haven (CC0). items — предметы с запечённой геометрией (для россыпей), scene — исходные узлы (часы, крышки, стрелки). */
function prepModel(name, scene, gfx) {
  scene.updateMatrixWorld(true); const done = new Map(), items = [], _m = new THREE.Matrix4();
  const conv = (m, plant) => {
    const k = m.uuid + (plant ? 'p' : ''); if (done.has(k)) return done.get(k); const u = m.userData, glass = !m.map && m.transparent, flame = !m.map && m.emissive?.r > .5; let q = plant && ![...done.values()].includes(m) ? m : plant ? m.clone() : m;
    if (flame) q = new THREE.MeshBasicMaterial({ color: new THREE.Color(5.2, 2.7, .9), name: 'flame' }); else if (glass) { q.depthWrite = false; q.envMapIntensity = 1.3; q.opacity = .2; }
    else { const cut = m.alphaTest > 0 ? m.map.image.width : 0; if (cut) { q.transparent = false; q.alphaToCoverage = true; q.side = THREE.DoubleSide; } q.envMapIntensity = u.pk ? .55 : 1;
      patch(q, { id: 'ph' + (u.pk || 0) + (plant ? 'p' : '') + (cut ? 'c' : ''), wind: plant ? 'tree' : undefined, foliage: plant && cut ? .9 : undefined, cut: cut || undefined, fRough: u.pk ? 'roughnessFactor *= texture2D(normalMap, vNormalMapUv).b;' : undefined }); }
    if (flame || glass) patch(q, { id: flame ? 'phf' : 'phg' }); for (const x of ['map', 'normalMap']) if (q[x]) { q[x].anisotropy = gfx.q.aniso; gfx.r.initTexture(q[x]); } done.set(k, q); return q;
  };
  for (const nd of scene.children) {
    const it = { name: nd.name, parts: [], lo: new THREE.Vector3(1e9, 1e9, 1e9), hi: new THREE.Vector3(-1e9, -1e9, -1e9) }; const pl = !!nd.userData.plant; const L = []; nd.traverse(o => { if (o.isMesh) L.push(o); });
    for (const o of L) {
      const s = o.geometry, n = s.attributes.position.count, g = new THREE.BufferGeometry(), P = new Float32Array(n * 3), N = new Float32Array(n * 3), uv = new Float32Array(n * 2), v = new THREE.Vector3(), A = s.attributes; const nm = new THREE.Matrix3().getNormalMatrix(_m.copy(o.matrixWorld));
      for (let i = 0; i < n; i++) { v.fromBufferAttribute(A.position, i).applyMatrix4(o.matrixWorld); it.lo.min(v); it.hi.max(v); v.toArray(P, i * 3); v.fromBufferAttribute(A.normal, i).applyMatrix3(nm).normalize().toArray(N, i * 3); uv[i * 2] = A.uv.getX(i); uv[i * 2 + 1] = A.uv.getY(i); }
      g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(s.index.clone()); g.computeBoundingSphere(); it.parts.push({ geo: g, src: o, mat0: o.material });
    }
    const H = Math.max(it.hi.y, .01); for (const p of it.parts) { const plant = pl && (it.parts.length < 2 || p.mat0.alphaTest > 0 || /lea(f|ves)/.test(p.mat0.name)); p.mat = conv(p.mat0, plant); p.src.material = p.mat; p.src.castShadow = p.src.receiveShadow = p.mat.name !== 'flame' && !p.mat.transparent;
      if (plant) { const n = p.geo.attributes.position.count, w = new Float32Array(n * 2), Q = p.geo.attributes.position; for (let i = 0; i < n; i++) { const y = Math.max(0, Q.getY(i) / H); w[i * 2] = Math.pow(y, 1.4) * Math.min(1, H * .55); w[i * 2 + 1] = .2 + (i % 7) * .1; } p.geo.setAttribute('aWind', new THREE.BufferAttribute(w, 2)); p.src.geometry = p.src.geometry.clone(); p.src.geometry.setAttribute('aWind', p.geo.attributes.aWind); }
      else if (p.geo.index.count > 1500) p.far = lodChain(p.geo, [.28])[1]; p.shadow = p.src.castShadow; delete p.src; delete p.mat0; }
    it.h = it.hi.y - it.lo.y; it.r = Math.max(it.hi.x - it.lo.x, it.hi.z - it.lo.z) / 2; items.push(it);
  }
  return { name, scene, items };
}
/** Куда прилегает шерсть: от носа к хвосту, на ногах вниз. */
const FLOW = n => /leg|paw|foot|arm|ank/i.test(n) ? [0, -1, -.12] : /head|jaw|ear/i.test(n) ? [0, -.10, -1] : /neck/i.test(n) ? [0, -.55, -.80] : /tail/i.test(n) ? [0, -.55, -.80] : [0, -.42, -1];
/** Шерсть «Ультра»: тело рисуется N раз, каждый раз чуть толще, и в каждом слое остаются только прядки. */
function makeFur(T, [off, n, L], bin, N) {
  let b = null; T.scene.traverse(o => { if (o.userData.body) b = o; }); const g = b.geometry, P = g.attributes.position, A = g.attributes; if (P.count !== n || !b.isSkinnedMesh) { console.warn('шерсть: не совпали вершины', T.name); return null; }
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9], v = [0, 0, 0]; for (let i = 0; i < n; i++) { v[0] = P.getX(i); v[1] = P.getY(i); v[2] = P.getZ(i); for (let k = 0; k < 3; k++) { if (v[k] < lo[k]) lo[k] = v[k]; if (v[k] > hi[k]) hi[k] = v[k]; } }
  const M = T.meta.s, ax = M.indexOf(Math.max(...M)), sc = M[ax] / (hi[ax] - lo[ax]), F = new Float32Array(n * 4), fl = b.skeleton.bones.map(q => FLOW(q.name)), t = new THREE.Vector3(), nr = new THREE.Vector3();
  for (let i = 0; i < n; i++) { const h = bin[off + n + i] / 255; t.set(0, 0, 0); for (let k = 0; k < 4; k++) { const w = A.skinWeight.getComponent(i, k), f = fl[A.skinIndex.getComponent(i, k)]; if (w) { t.x += f[0] * w; t.y += f[1] * w; t.z += f[2] * w; } } t.normalize(); t.y -= h * 1.6; nr.fromBufferAttribute(A.normal, i).normalize(); t.addScaledVector(nr, -t.dot(nr)); const l = t.length(); t.multiplyScalar(l > .05 ? Math.min(1, l * 1.6) * (1 + h * .5) / l : 0); F[i * 4] = t.x; F[i * 4 + 1] = t.y; F[i * 4 + 2] = t.z; F[i * 4 + 3] = bin[off + i] / 255; }
  const G = new THREE.InstancedBufferGeometry(); for (const k in A) G.setAttribute(k, A[k]); G.setAttribute('aFur', new THREE.BufferAttribute(F, 4)); G.setAttribute('aSh', new THREE.InstancedBufferAttribute(Float32Array.from({ length: N }, (_, i) => (i + 1) / N), 1));
  const ix = g.index.array, q = []; for (let i = 0; i < ix.length; i += 3) if (Math.max(F[ix[i] * 4 + 3], F[ix[i + 1] * 4 + 3], F[ix[i + 2] * 4 + 3]) > .035) q.push(ix[i], ix[i + 1], ix[i + 2]); G.setIndex(new THREE.BufferAttribute(new Uint16Array(q), 1)); G.instanceCount = N;
  const s = b.material, m = new THREE.MeshStandardMaterial({ map: s.map, normalMap: s.normalMap, roughness: .95, metalness: 0, name: 'fur' }); m.alphaToCoverage = true; m.envMapIntensity = .35; m.normalScale.copy(s.normalScale);
  patch(m, {
    id: 'fur', fuzz: .55, uni: { uFur: { value: new THREE.Vector3(L / sc, sc, Math.min(.0125, Math.max(.0022, L * .16))) } },
    vPars: 'attribute vec4 aFur; attribute float aSh; uniform vec3 uFur; varying vec3 vFp; varying vec2 vFs;',
    vPre: 'transformed += (normal * (1. - .35 * aSh) + aFur.xyz * aSh * .95) * aFur.w * uFur.x * aSh; vFp = position * uFur.y; vFs = vec2(aSh, aFur.w);',
    fPars: 'uniform vec3 uFur; varying vec3 vFp; varying vec2 vFs; vec3 fh3(vec3 p){ p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.xxy + p.yxx) * p.zyx); }',
    fColor: `{ if (vFs.y < .03) discard; vec3 q = vFp / uFur.z; float fw = max(length(dFdx(q)), length(dFdy(q))); vec3 r = fh3(floor(q) + 101.), f = fract(q) - .5; float hl = .45 + .55 * r.x, h = vFs.x / hl;
      float d = length(f - (r - .5) * .5) * 1.75, a = clamp((1.30 * (1. - pow(min(h, 1.), 1.5)) - d) / max(fw * 1.6, .05) + .5, 0., 1.) * step(h, 1.), av = (1. - vFs.x) * (1. - vFs.x) * .9; a = mix(a, av, smoothstep(.40, 1.0, fw)); if (a < .04) discard;
      diffuseColor.a = a; diffuseColor.rgb *= mix(.52, 1.16, pow(vFs.x, .8)) * (.84 + .32 * r.y); }`,
  });
  return { geo: G, mat: m, N, L };
}
export const cloneAnimal = tpl => skClone(tpl.scene);

/** Превратить скиннированную модель в обычную геометрию (для инстансинга стай). */
export function bakeStatic(tpl, lod = 0) {
  let body = null; tpl.scene.traverse(o => { if (o.isMesh && !o.userData.eye) body = o; });
  const g = body.geometry, n = g.attributes.position.count, p = new Float32Array(n * 3), nn = new Float32Array(n * 3), uv = new Float32Array(n * 2), v = new THREE.Vector3(), N = g.attributes.normal, T = g.attributes.uv;
  for (let i = 0; i < n; i++) { body.getVertexPosition(i, v); p[i * 3] = v.x; p[i * 3 + 1] = v.y; p[i * 3 + 2] = v.z; nn[i * 3] = N.getX(i); nn[i * 3 + 1] = N.getY(i); nn[i * 3 + 2] = N.getZ(i); uv[i * 2] = T.getX(i); uv[i * 2 + 1] = T.getY(i); }
  const o = new THREE.BufferGeometry();
  o.setAttribute('position', new THREE.BufferAttribute(p, 3)); o.setAttribute('normal', new THREE.BufferAttribute(nn, 3)); o.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); o.setIndex((tpl.lod?.[lod] || g).index.clone());
  return { geo: o, map: body.material.map, normalMap: body.material.normalMap };
}
export { U };
