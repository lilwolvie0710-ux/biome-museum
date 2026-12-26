import * as THREE from 'three';
import { shader, patch, U } from '../core/mat.js';
import { Geo, V3, rng, TAU, M, canvasTex, clamp, curvePts } from '../core/util.js';

/** Частицы вокруг камеры: снег, пыльца, планктон, пузыри, светлячки, искры, листья, дождь. */
const PK = {
  snow: { n: 2600, box: [34, 16, 34], v: [.35, -1.1, .2], sw: .5, size: 5.0, col: '#ffffff', a: .85 },
  blizzard: { n: 4200, box: [30, 12, 30], v: [5.5, -1.5, 2.2], sw: .7, size: 4.5, col: '#ffffff', a: .75 },
  dust: { n: 500, box: [26, 9, 26], v: [.35, .02, .2], sw: .5, size: 2.2, col: '#ffe8c0', a: .35 },
  sand: { n: 1600, box: [30, 5, 30], v: [4.5, .05, 1.8], sw: .5, size: 2.6, col: '#f0cf98', a: .30, low: 1 },
  pollen: { n: 420, box: [24, 8, 24], v: [.12, .05, .08], sw: .6, size: 3.0, col: '#fff6c8', a: .55 },
  plankton: { n: 1500, box: [22, 14, 22], v: [.10, -.05, .06], sw: .35, size: 2.4, col: '#cfe8f0', a: .45 },
  marine: { n: 1800, box: [20, 14, 20], v: [.05, -.16, .03], sw: .25, size: 2.6, col: '#a8c8d8', a: .5 },
  bubbles: { n: 160, box: [24, 14, 24], v: [0, 1.1, 0], sw: .25, size: 6, col: '#dff6ff', a: .6, ring: 1 },
  fireflies: { n: 130, box: [34, 4.5, 34], v: [0, 0, 0], sw: 1.6, size: 8, col: '#d8ff6a', a: 1, blink: 1, add: 1, glow: 3 },
  spores: { n: 420, box: [30, 12, 30], v: [.05, .16, .04], sw: .9, size: 7, col: '#8ffcf0', a: .9, blink: .6, add: 1, glow: 2.4 },
  embers: { n: 260, box: [28, 12, 28], v: [.3, .7, .1], sw: .8, size: 4, col: '#ff9a3c', a: 1, blink: .5, add: 1, glow: 4 },
  rain: { n: 2400, box: [26, 16, 26], v: [.6, -13, .3], sw: 0, size: 9, col: '#c8dce8', a: .34, streak: 1 },
  magic: { n: 300, box: [30, 10, 30], v: [0, .10, 0], sw: 1.1, size: 6, col: '#ffe6a0', a: .9, blink: .8, add: 1, glow: 2.5 },
};
export function particles(kind, o = {}, k = 1) {
  const S = { ...PK[kind], ...o }, n = Math.round(S.n * k), r = rng(9), p = new Float32Array(n * 3), s = new Float32Array(n);
  for (let i = 0; i < n; i++) { p.set([r(), r(), r()], i * 3); s[i] = r(); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('aS', new THREE.BufferAttribute(s, 1));
  const c = new THREE.Color(S.col).multiplyScalar(S.glow || 1);
  const m = shader({
    uni: { box: { value: V3(...S.box) }, vel: { value: V3(...S.v) }, col: { value: c }, pr: { value: new THREE.Vector4(S.sw, S.size, S.a, S.blink || 0) }, y0: { value: S.y0 ?? -1e3 }, y1: { value: S.y1 ?? 1e3 }, px: { value: innerHeight / 900 } }, transparent: true, depthWrite: false, blending: S.add ? THREE.AdditiveBlending : THREE.NormalBlending,
    vert: `attribute float aS; uniform vec3 box, vel; uniform vec4 pr; uniform float uTime, px, y0, y1; varying float vA; varying vec3 vW; varying float vR;
      void main(){ vec3 w = position * box + vel * uTime * (.6 + aS * .8); float a = aS * 60.; w += vec3(sin(uTime * .7 + a), sin(uTime * .53 + a * 1.7) * .6, cos(uTime * .61 + a * 2.3)) * pr.x; vec3 c = cameraPosition - box * .5; w = mod(w - c, box) + c; vec3 e = abs(w - cameraPosition) / (box * .5);
      vA = pr.z * smoothstep(1., .72, max(e.x, max(e.y, e.z))) * step(y0, w.y) * step(w.y, y1); if (pr.w > 0.) vA *= mix(1., pow(.5 + .5 * sin(uTime * (1.2 + aS * 2.) + a * 9.), 3.), pr.w); vW = w; vR = aS;
      vec4 mv = viewMatrix * vec4(w, 1.); gl_Position = projectionMatrix * mv; gl_PointSize = clamp(pr.y * px * (.5 + aS) * 6. / max(-mv.z, .25), 1., 60.); vA *= smoothstep(.25, 1., -mv.z); }`,
    frag: `uniform vec3 col; varying float vA, vR; varying vec3 vW; void main(){ vec2 p = gl_PointCoord * 2. - 1.; ${S.streak ? 'float a = smoothstep(.12, 0., abs(p.x)) * (1. - abs(p.y));' : S.ring ? 'float d = length(p); float a = smoothstep(1., .85, d) * (.25 + .75 * smoothstep(.55, .92, d)) + smoothstep(.3, .1, length(p - vec2(-.35, -.35))) * .8;' : `float a = ${S.glow ? 'pow(max(0., 1. - length(p)), 2.2)' : 'smoothstep(1., .35, length(p))'};`} a *= vA; if (a < .004) discard; gl_FragColor = vec4(col, a); ${S.add ? '' : 'gl_FragColor.rgb = applyFog(gl_FragColor.rgb, vW);'}
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
  });
  const pts = new THREE.Points(g, m); pts.frustumCulled = false; pts.renderOrder = 6; return pts;
}

/** Световые столбы (лес, вода). */
export function shafts({ n = 14, r = 22, h = 14, col = '#fff0c8', a = .10, dir = null, seed = 5, w = [.6, 2.2] }) {
  const R = rng(seed), G = new Geo({ aS: 1 }), D = (dir || U.uSunDir.value).clone().normalize();
  for (let i = 0; i < n; i++) { const an = R() * TAU, q = Math.sqrt(R()) * r, x = Math.sin(an) * q, z = Math.cos(an) * q, W = R.range(...w), ax = V3(D.z, 0, -D.x).normalize(); if (ax.lengthSq() < .1) ax.set(1, 0, 0); for (const t of [0, 1]) { const s = ax.clone().applyAxisAngle(D, t * Math.PI / 2), o = G.count; for (const [u, v] of [[-1, 0], [1, 0], [-1, 1], [1, 1]]) { const p = V3(x, 0, z).addScaledVector(D, v * h / D.y).addScaledVector(s, u * W * (1 - .25 * v)); G.vert(p.x, p.y, p.z, 0, 1, 0, u, v, new THREE.Color(1, 1, 1)); G.x.aS.push(i * 1.7); } G.i.push(o, o + 1, o + 2, o + 2, o + 1, o + 3); } }
  const m = shader({ uni: { col: { value: new THREE.Color(col) }, a: { value: a } }, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, vert: 'attribute float aS; varying vec2 vU; varying float vS; varying vec3 vW; void main(){ vU = uv; vS = aS; vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }', frag: 'uniform vec3 col; uniform float a, uTime; varying vec2 vU; varying float vS; varying vec3 vW; void main(){ float e = pow(max(0., 1. - vU.x * vU.x), 2.) * smoothstep(0., .22, vU.y) * smoothstep(1., .55, vU.y); float t = .55 + .45 * sin(uTime * .5 + vS * 3.) * sin(uTime * .31 + vS); float d = smoothstep(.8, 4., length(vW - cameraPosition)); gl_FragColor = vec4(col * e * t * a * d, 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
  const s = new THREE.Mesh(G.build(), m); s.frustumCulled = false; s.renderOrder = 5; return s;
}

/** Бабочки и стрекозы: инстансы с машущими крыльями. */
const BF = { monarch: ['#e8761c', '#1c1410', '#fff4d8'], blue: ['#2a7af0', '#0c1430', '#9fd4ff'], white: ['#fbf8ee', '#4a4438', '#ffffff'], yellow: ['#f8d02c', '#2c2418', '#fff8c8'], morpho: ['#1c9af8', '#06102c', '#d8f4ff'], red: ['#d8302c', '#20100c', '#ffd8a0'], swallow: ['#f4d84c', '#141410', '#4a7ae0'], glow: ['#7af8e8', '#1c3a5a', '#ffffff'], birdwing: ['#2fb04a', '#0a140c', '#f4d84c'], admiral: ['#3a221a', '#e8501c', '#ffffff'], apollo: ['#f4f2ea', '#8a8a84', '#d8302c'], lemon: ['#dfe84a', '#8fa02c', '#f0a02c'], ulysses: ['#18c0e8', '#06080c', '#9ff0ff'], peacock: ['#b0381c', '#1c1410', '#5a8af0'] };
export function butterflies(kinds, n, center, r, H = [.4, 2.2], sz = .12, glow = 0) {
  const tex = canvasTex(256 * kinds.length, 256, (g) => { kinds.forEach((k, i) => { const c = BF[k]; g.save(); g.translate(i * 256, 0); const w = (p, f) => { g.beginPath(); g.moveTo(...p[0]); for (let j = 1; j < p.length; j++) g.bezierCurveTo(...p[j]); g.closePath(); g.fillStyle = f; g.fill(); }; const up = [[6, 130], [40, 20, 170, 0, 240, 20], [250, 70, 170, 130, 6, 134]], lo = [[6, 128], [110, 118, 200, 140, 196, 190], [170, 250, 60, 240, 6, 134]]; for (const p of [lo, up]) { w(p, c[1]); g.save(); g.translate(16, 12); g.scale(.86, .88); w(p, c[0]); g.restore(); } g.strokeStyle = c[1]; g.lineWidth = 4; for (const [x, y] of [[190, 40], [215, 70], [160, 110], [150, 190], [90, 215], [175, 165]]) { g.beginPath(); g.moveTo(8, 130); g.lineTo(x, y); g.stroke(); } g.fillStyle = c[2]; for (const [x, y, R] of [[228, 34, 7], [232, 56, 6], [214, 80, 5], [184, 186, 6], [160, 212, 6], [130, 224, 5]]) { g.beginPath(); g.arc(x, y, R, 0, 7); g.fill(); } g.fillStyle = '#1a1410'; g.beginPath(); g.ellipse(5, 130, 7, 40, 0, 0, 7); g.fill(); g.restore(); }); });
  const K = kinds.length, G = new Geo(); for (const s of [-1, 1]) { const o = G.count; for (const [u, v] of [[0, 0], [1, 0], [0, 1], [1, 1]]) G.vert(s * u, 0, .55 - v * 1.1 + .05, 0, 1, 0, u / K, 1 - v, new THREE.Color(1, 1, 1)); G.i.push(o, o + 1, o + 2, o + 2, o + 1, o + 3); }
  const g = G.build(), R = rng(n * 3 + 1), ph = new Float32Array(n * 2); for (let i = 0; i < n; i++) { ph[i * 2] = R() * TAU; ph[i * 2 + 1] = Math.floor(R() * K) / K; } g.setAttribute('aP', new THREE.InstancedBufferAttribute(ph, 2));
  const m = new THREE.MeshLambertMaterial({ map: tex, side: THREE.DoubleSide, alphaTest: .4 }); if (glow) { m.emissive = new THREE.Color('#ffffff'); m.emissiveMap = tex; m.emissiveIntensity = glow; }
  patch(m, { id: 'bfly', foliage: .6, vPars: 'attribute vec2 aP;' }); const ob = m.onBeforeCompile; m.onBeforeCompile = s => { ob(s); s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', 'vec3 transformed = position; { float f = sin(uTime * (11. + aP.x) + aP.x * 9.) * .75 + .35; float c_ = cos(f), s_ = sin(f); transformed = vec3(position.x * c_, abs(position.x) * s_, position.z); }').replace('#include <uv_vertex>', '#include <uv_vertex>\n vMapUv.x += aP.y;'); };
  const mesh = new THREE.InstancedMesh(g, m, n); mesh.frustumCulled = false;
  const P = [...Array(n)].map(() => ({ s: R() * 100, c: V3(center.x + (R() - .5) * 2 * r, 0, center.z + (R() - .5) * 2 * r), q: R.range(.6, 1.4), y: R.range(...H), z: sz * R.range(.7, 1.3) }));
  const mm = new THREE.Matrix4(), q = new THREE.Quaternion(), e = new THREE.Euler(0, 0, 0, 'YXZ'), v = V3(), sc = V3(), pr = P.map(() => V3());
  mesh.userData.update = (dt, t, Pl, hall) => { for (let i = 0; i < n; i++) { const f = P[i], T = t * f.q * .55 + f.s; v.set(f.c.x + Math.sin(T) * 2.1 + Math.sin(T * 2.7) * .7, 0, f.c.z + Math.cos(T * .83) * 2.1 + Math.cos(T * 2.3) * .7); v.y = (hall ? hall.h(v.x, v.z) : 0) + f.y + Math.sin(T * 3.1) * .25 + Math.sin(T * 7) * .06; const y = Math.atan2(v.x - pr[i].x, v.z - pr[i].z); pr[i].copy(v); e.set(-.2 + Math.sin(T * 7) * .2, y, Math.sin(T * 2) * .3); q.setFromEuler(e); sc.setScalar(f.z); mm.compose(v, q, sc); mesh.setMatrixAt(i, mm); } mesh.instanceMatrix.needsUpdate = true; };
  return mesh;
}
/** Медузы. */
export function jellies(n, center, r, h, { col = '#f0a8d8', glow = .5, size = [.35, .8] } = {}) {
  const G = new Geo({ aSway: 1 }), c0 = new THREE.Color(col), W = new THREE.Color('#fff'); const pr = []; for (let i = 0; i <= 12; i++) { const a = i / 12 * 1.95; pr.push([Math.sin(a) * (a > 1.5 ? 1 - (a - 1.5) * .15 : 1) + .001, Math.cos(a) * .8]); } pr.reverse(); G.lathe(pr, null, c0, 28); const q = pr.map(p => [p[0] * .93, p[1] * .9]).reverse(); G.lathe(q, null, c0.clone().lerp(W, .3), 28); while (G.x.aSway.length < G.count) G.x.aSway.push(0);
  const R = rng(4); for (let i = 0; i < 22; i++) { const a = i / 22 * TAU, inn = i % 4 === 0, q0 = inn ? .25 : .9, L = inn ? 2.0 : R.range(1.6, 3.6), w = inn ? .16 : .018, o = G.count, K = 10; for (let k = 0; k <= K; k++) for (const j of [-1, 1]) { const u = k / K; G.vert(Math.sin(a) * q0 + Math.cos(a) * j * w * (1 - u * .6), -.25 - u * L, Math.cos(a) * q0 - Math.sin(a) * j * w * (1 - u * .6), Math.sin(a), 0, Math.cos(a), j * .5 + .5, u, inn ? c0.clone().lerp(W, .5) : c0); G.x.aSway.push(u + .01); } for (let k = 0; k < K; k++) { const p = o + k * 2; G.i.push(p, p + 1, p + 2, p + 2, p + 1, p + 3); } }
  const g = G.build(), rr = rng(7), ph = new Float32Array(n); for (let i = 0; i < n; i++) ph[i] = rr() * 6.28; g.setAttribute('aP', new THREE.InstancedBufferAttribute(ph, 1));
  const m = shader({ uni: { glow: { value: glow } }, transparent: true, depthWrite: false, side: THREE.DoubleSide, vert: 'attribute float aSway, aP; attribute vec3 color; varying vec3 vC, vN, vW; varying float vT; uniform float uTime; void main(){ vec3 p = position; float b = sin(uTime * 1.5 + aP); float rim = smoothstep(.75, -.1, p.y); if (aSway <= 0.) { p.xz *= 1. + b * .16 * rim; p.y *= 1. - b * .10; } else { p.xz *= 1. + b * .14 * (1. - aSway); p.x += sin(uTime * 1.1 - aSway * 4. + aP) * .32 * aSway; p.z += cos(uTime * .9 - aSway * 3.4 + aP) * .32 * aSway; } vT = aSway; vec4 w = modelMatrix * instanceMatrix * vec4(p, 1.); vW = w.xyz; vN = normalize(mat3(instanceMatrix) * normal); vC = color; gl_Position = projectionMatrix * viewMatrix * w; }', frag: 'varying vec3 vC, vN, vW; varying float vT; uniform float glow; uniform vec3 uSunCol; void main(){ vec3 V = normalize(cameraPosition - vW); float f = 1. - abs(dot(V, normalize(vN))); float a = vT > 0. ? .42 * (1. - vT * .8) : .12 + .75 * pow(f, 2.); vec3 c = vC * (uSunCol * .28 + glow) * (vT > 0. ? .9 : .6 + f); gl_FragColor = vec4(applyFog(c, vW), a);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
  const mesh = new THREE.InstancedMesh(g, m, n); mesh.frustumCulled = false; mesh.renderOrder = 4; const P = [...Array(n)].map(() => ({ c: V3(center.x + (rr() - .5) * 2 * r, center.y + (rr() - .5) * h, center.z + (rr() - .5) * 2 * r), s: rr.range(...size), t: rr() * 90 })); const mm = new THREE.Matrix4(), v = V3(), qq = new THREE.Quaternion(), e = new THREE.Euler();
  mesh.userData.update = (dt, t) => { for (let i = 0; i < n; i++) { const f = P[i], T = t * .12 + f.t; v.set(f.c.x + Math.sin(T) * 1.6, f.c.y + Math.sin(T * 1.7) * 1.1, f.c.z + Math.cos(T * .8) * 1.6); e.set(Math.sin(T * 1.3) * .25, T * .3, Math.cos(T) * .25); mm.compose(v, qq.setFromEuler(e), V3(f.s, f.s, f.s)); mesh.setMatrixAt(i, mm); } mesh.instanceMatrix.needsUpdate = true; };
  mesh.userData.at = i => P[i]; return mesh;
}
/** Стая птиц-силуэтов высоко в небе. */
export function flock(n, center, r, h, { col = '#2c2a28', size = .5, speed = 5, rate = 7, v = false } = {}) {
  const G = new Geo(), c = new THREE.Color(col); const q = (a, b, d) => { const o = G.count; for (const p of [a, b, d]) G.vert(...p, 0, 1, 0, 0, 0, c); G.i.push(o, o + 1, o + 2); }; for (const s of [-1, 1]) { q([0, 0, .16], [s * .5, 0, .10], [0, 0, -.14]); q([s * .5, 0, .10], [s * .45, 0, -.10], [0, 0, -.14]); q([s * .5, 0, .10], [s * 1.05, 0, -.16], [s * .45, 0, -.10]); } q([-.07, 0, .1], [.07, 0, .1], [0, 0, .5]); q([-.10, 0, -.1], [.10, 0, -.1], [0, 0, -.5]);
  const g = G.build(), R = rng(n), ph = new Float32Array(n); for (let i = 0; i < n; i++) ph[i] = R() * 6.28; g.setAttribute('aP', new THREE.InstancedBufferAttribute(ph, 1));
  const m = shader({ side: THREE.DoubleSide, vert: `attribute float aP; attribute vec3 color; varying vec3 vC, vW; uniform float uTime; void main(){ vec3 p = position; float f = sin(uTime * ${rate.toFixed(1)} + aP) * smoothstep(-.4, .3, sin(uTime * .5 + aP * 3.)); p.y += abs(p.x) * f * .55 - max(abs(p.x) - .5, 0.) * f * .35 + abs(p.x) * .12; vec4 w = modelMatrix * instanceMatrix * vec4(p, 1.); vW = w.xyz; vC = color; gl_Position = projectionMatrix * viewMatrix * w; }`, frag: 'varying vec3 vC, vW; uniform vec3 uSunCol; void main(){ gl_FragColor = vec4(applyFog(vC * (.35 + uSunCol * .3), vW), 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}' });
  const mesh = new THREE.InstancedMesh(g, m, n); mesh.frustumCulled = false; const P = [...Array(n)].map((_, i) => v ? { x: (i % 2 ? 1 : -1) * Math.ceil(i / 2) * size * 2.2, y: R() * .3, z: -Math.ceil(i / 2) * size * 2.4 } : { x: (R() - .5) * size * n * .8, y: (R() - .5) * size * 8, z: (R() - .5) * size * n * .8 }); const mm = new THREE.Matrix4(), e = new THREE.Euler(0, 0, 0, 'YXZ'), qq = new THREE.Quaternion(), p = V3();
  mesh.userData.update = (dt, t) => { const a = t * speed / r, y = -a, cx = center.x + Math.cos(a) * r, cz = center.z + Math.sin(a) * r, s = Math.sin(y), co = Math.cos(y); for (let i = 0; i < n; i++) { const f = P[i], w = Math.sin(t * .6 + i) * size * .6; p.set(cx + f.x * co + f.z * s + w, center.y + f.y + Math.sin(t * .4 + i * .7) * h * .2, cz - f.x * s + f.z * co); e.set(0, y, .12); mm.compose(p, qq.setFromEuler(e), V3(size, size, size)); mesh.setMatrixAt(i, mm); } mesh.instanceMatrix.needsUpdate = true; };
  return mesh;
}
/** Золотое семечко — спрятанный предмет. */
export function goldenSeed() {
  const g = new THREE.Group(), P = []; for (let i = 0; i <= 14; i++) { const u = i / 14; P.push([Math.sin(u * Math.PI) ** .8 * .085 * (1 - .35 * u) + .0005, u * .26 - .13]); }
  const m = patch(new THREE.MeshStandardMaterial({ color: '#ffc23c', roughness: .22, metalness: 1, emissive: '#ff9a1c', emissiveIntensity: .55 }), { id: 'seed' }); const s = new THREE.Mesh(new THREE.LatheGeometry(P.map(p => new THREE.Vector2(...p)), 20), m); g.add(s);
  const h = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: '#ffc860', blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: .8 })); h.scale.setScalar(.9); g.add(h); g.userData.spin = s; return g;
}
let _gt; export const glowTex = () => _gt || (_gt = canvasTex(128, 128, (g) => { const q = g.createRadialGradient(64, 64, 0, 64, 64, 64); q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(.25, 'rgba(255,255,255,.45)'); q.addColorStop(.6, 'rgba(255,255,255,.10)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 128, 128); }));
export function glowSprite(col, size, op = 1) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex(), color: col, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: op })); s.scale.setScalar(size); return s; }
