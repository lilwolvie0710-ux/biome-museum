import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { clone as skClone } from 'three/addons/utils/SkeletonUtils.js';
import { MeshoptSimplifier as SIM } from 'meshoptimizer/simplifier';
import INDEX from '../data/animals.json';
import { patch, U } from './mat.js';

export const BASE = (import.meta.env?.BASE_URL || './') + 'assets/';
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
      const t = await this.tl.loadAsync(BASE + url);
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
  card(name) { return this.texture(`cards/${name}.webp`, { srgb: true, repeat: false }); }
  animal(name) {
    return this.get('a:' + name, async () => {
      const g = await this.gl.loadAsync(`${BASE}animals/${name}.glb`); await SIM.ready;
      return prepAnimal(name, g.scene, this.gfx);
    });
  }
  model(name) {
    return this.get('m:' + name, async () => { const g = await this.gl.loadAsync(`${BASE}models/${name}.glb`); return g.scene; });
  }
  free(keys) {
    for (const k of keys) {
      const e = this.cache.get(k); if (!e || !e.v) continue;
      const v = e.v;
      if (v.isTexture) v.dispose();
      else if (v.a && v.a.isTexture) { v.a.dispose(); v.n.dispose(); }
      else { v.lod?.slice(1).forEach(g => g.dispose()); (v.scene || v).traverse?.(o => { if (o.geometry) o.geometry.dispose(); const m = o.material; if (m) { for (const x of ['map', 'normalMap']) m[x]?.dispose(); m.dispose(); } }); }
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
