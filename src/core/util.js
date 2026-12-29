import * as THREE from 'three';

export const TAU = Math.PI * 2;
export const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x;
export const lerp = (a, b, t) => a + (b - a) * t;
export const ss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const damp = (a, b, l, dt) => a + (b - a) * (1 - Math.exp(-l * dt));
export const angDiff = (a, b) => { let d = (b - a) % TAU; if (d > Math.PI) d -= TAU; if (d < -Math.PI) d += TAU; return d; };
export const dampAng = (a, b, l, dt) => a + angDiff(a, b) * (1 - Math.exp(-l * dt));
export const srgb = c => new THREE.Color(c);

/** Повторяемый генератор случайных чисел. */
export function rng(seed = 1) {
  let a = (seed * 2654435761) >>> 0;
  const r = () => {
    a = (a + 0x6D2B79F5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  r.range = (a, b) => a + (b - a) * r();
  r.pick = arr => arr[Math.floor(r() * arr.length)];
  r.sign = () => r() < .5 ? -1 : 1;
  r.int = (a, b) => Math.floor(a + (b - a + 1) * r());
  r.gauss = () => (r() + r() + r() + r() - 2) * 1.0;
  return r;
}

// ---- шум ----
const P = new Uint8Array(512);
{ const r = rng(77), p = [...Array(256).keys()]; for (let i = 255; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [p[i], p[j]] = [p[j], p[i]]; } for (let i = 0; i < 512; i++) P[i] = p[i & 255]; }
const GX = new Float32Array(256), GY = new Float32Array(256);
for (let i = 0; i < 256; i++) { GX[i] = Math.cos(i / 256 * TAU); GY[i] = Math.sin(i / 256 * TAU); }
export function noise(x, y) {
  const xi = Math.floor(x), yi = Math.floor(y), fx = x - xi, fy = y - yi;
  const u = fx * fx * fx * (fx * (fx * 6 - 15) + 10), v = fy * fy * fy * (fy * (fy * 6 - 15) + 10);
  const X = xi & 255, Y = yi & 255;
  const a = P[X] + Y, b = P[X + 1] + Y;
  const g = (h, dx, dy) => GX[h] * dx + GY[h] * dy;
  const n00 = g(P[a], fx, fy), n10 = g(P[b], fx - 1, fy), n01 = g(P[a + 1], fx, fy - 1), n11 = g(P[b + 1], fx - 1, fy - 1);
  return (lerp(lerp(n00, n10, u), lerp(n01, n11, u), v)) * 1.5;
}
export function fbm(x, y, o = 4, g = .5) {
  let a = 1, s = 0, r = 0;
  for (let i = 0; i < o; i++) { r += a * noise(x, y); s += a; a *= g; x = x * 2.03 + 17.1; y = y * 2.03 - 9.7; }
  return r / s;
}
export const ridge = (x, y, o = 4) => { let a = 1, s = 0, r = 0; for (let i = 0; i < o; i++) { const n = 1 - Math.abs(noise(x, y)) * 1.6; r += a * n * n; s += a; a *= .5; x = x * 2.1 + 11.3; y = y * 2.1 + 5.9; } return r / s; };

// ---- сборщик геометрии ----
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(), _v = new THREE.Vector3(), _n3 = new THREE.Matrix3();
export function M(px = 0, py = 0, pz = 0, rx = 0, ry = 0, rz = 0, sx = 1, sy = sx, sz = sx) {
  return new THREE.Matrix4().compose(V3(px, py, pz), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz, 'YXZ')), V3(sx, sy, sz));
}
/** Копит примитивы в одну геометрию (position, normal, uv, color, + произвольные атрибуты). */
export class Geo {
  constructor(extra = {}) { this.p = []; this.n = []; this.u = []; this.c = []; this.i = []; this.x = {}; this.xs = extra; this.duv = 0; for (const k in extra) this.x[k] = []; }
  get count() { return this.p.length / 3; }
  vert(x, y, z, nx, ny, nz, u, v, c) { this.p.push(x, y, z); this.n.push(nx, ny, nz); this.u.push(u, v); this.c.push(c.r, c.g, c.b); return this.p.length / 3 - 1; }
  tri(a, b, c) { this.i.push(a, b, c); }
  quad(a, b, c, d) { this.i.push(a, b, c, a, c, d); }
  add(g, m = null, col = null, uvs = 0) { uvs ||= this.duv;
    const o = this.count, P = g.attributes.position, N = g.attributes.normal, U = g.attributes.uv, C = g.attributes.color;
    const c = col ? (col.isColor ? col : new THREE.Color(col)) : null;
    if (m) _n3.getNormalMatrix(m);
    const flip = m && m.determinant() < 0;
    for (let k = 0; k < P.count; k++) {
      _v.fromBufferAttribute(P, k); if (m) _v.applyMatrix4(m); this.p.push(_v.x, _v.y, _v.z);
      const px = _v.x, py = _v.y, pz = _v.z;
      if (N) _v.fromBufferAttribute(N, k); else _v.set(0, 1, 0); if (m) _v.applyMatrix3(_n3).normalize(); this.n.push(_v.x, _v.y, _v.z);
      if (uvs) { // объёмная развёртка по мировым координатам
        const ax = Math.abs(_v.x), ay = Math.abs(_v.y), az = Math.abs(_v.z);
        if (ay > ax && ay > az) this.u.push(px * uvs, -pz * uvs); else if (ax > az) this.u.push((_v.x > 0 ? -pz : pz) * uvs, py * uvs); else this.u.push((_v.z > 0 ? px : -px) * uvs, py * uvs);
      } else if (U) this.u.push(U.getX(k), U.getY(k)); else this.u.push(0, 0);
      if (c) this.c.push(c.r, c.g, c.b); else if (C) this.c.push(C.getX(k), C.getY(k), C.getZ(k)); else this.c.push(1, 1, 1);
      for (const e in this.xs) { const s = this.xs[e], A = g.attributes[e]; for (let q = 0; q < s; q++) this.x[e].push(A ? A.getComponent(k, q) : 0); }
    }
    const I = g.index;
    const cnt = I ? I.count : P.count;
    for (let k = 0; k < cnt; k += 3) {
      const a = I ? I.getX(k) : k, b = I ? I.getX(k + 1) : k + 1, d = I ? I.getX(k + 2) : k + 2;
      let t = flip ? [o + a, o + d, o + b] : [o + a, o + b, o + d]; if (uvs) t = this.seam(t, uvs); this.i.push(...t);
    }
    return this;
  }
  /** Треугольник на стыке осей развёртки получает свои вершины, иначе рисунок на круглых телах растягивается полосой. */
  seam(t, k) {
    const N = this.n, P0 = this.p, ax = i => { const x = Math.abs(N[i * 3]), y = Math.abs(N[i * 3 + 1]), z = Math.abs(N[i * 3 + 2]); return y > x && y > z ? 0 : x > z ? (N[i * 3] > 0 ? 1 : 2) : N[i * 3 + 2] > 0 ? 3 : 4; };
    const [a, b, c] = t.map(i => i * 3), ux = P0[b] - P0[a], uy = P0[b + 1] - P0[a + 1], uz = P0[b + 2] - P0[a + 2], vx = P0[c] - P0[a], vy = P0[c + 1] - P0[a + 1], vz = P0[c + 2] - P0[a + 2]; let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; if (nx * nx + ny * ny + nz * nz < 1e-16) return t;
    if (nx * (N[a] + N[b] + N[c]) + ny * (N[a + 1] + N[b + 1] + N[c + 1]) + nz * (N[a + 2] + N[b + 2] + N[c + 2]) < 0) { nx = -nx; ny = -ny; nz = -nz; } const X = Math.abs(nx), Y = Math.abs(ny), Z = Math.abs(nz), q = Y > X * 1.001 && Y > Z * 1.001 ? 0 : X > Z * 1.001 ? (nx > 0 ? 1 : 2) : nz > 0 ? 3 : 4; if (ax(t[0]) === q && ax(t[1]) === q && ax(t[2]) === q) return t;
    return t.map(i => { if (ax(i) === q) return i; const P = this.p, C = this.c, x = P[i * 3], y = P[i * 3 + 1], z = P[i * 3 + 2]; P.push(x, y, z); N.push(N[i * 3], N[i * 3 + 1], N[i * 3 + 2]); C.push(C[i * 3], C[i * 3 + 1], C[i * 3 + 2]); q === 0 ? this.u.push(x * k, -z * k) : q < 3 ? this.u.push((q === 1 ? -z : z) * k, y * k) : this.u.push((q === 3 ? x : -x) * k, y * k); for (const e in this.xs) { const s = this.xs[e], A = this.x[e]; for (let j = 0; j < s; j++) A.push(A[i * s + j]); } return P.length / 3 - 1; });
  }
  box(w, h, d, m, col, uvs) { return this.add(new THREE.BoxGeometry(w, h, d), m, col, uvs); }
  cyl(r0, r1, h, m, col, seg = 24, uvs = 0, open = false) { return this.add(new THREE.CylinderGeometry(r0, r1, h, seg, 1, open), m, col, uvs); }
  sph(r, m, col, a = 20, b = 14, uvs = 0) { return this.add(new THREE.SphereGeometry(r, a, b), m, col, uvs); }
  lathe(pts, m, col, seg = 32, uvs = 0) { return this.add(new THREE.LatheGeometry(pts.map(p => new THREE.Vector2(p[0], p[1])), seg), m, col, uvs); }
  /** Скруглённый по вертикали профиль вдоль кривой: трубка с переменным радиусом. */
  tube(pts, rad, col, seg = 8, vlen = 1, cap = false) {
    const c = col.isColor ? col : new THREE.Color(col), n = pts.length, T = V3(), B = V3(), Nn = V3(), pB = V3();
    let L = 0; const base = this.count;
    for (let i = 0; i < n; i++) {
      T.copy(pts[Math.min(n - 1, i + 1)]).sub(pts[Math.max(0, i - 1)]).normalize();
      if (i === 0) { B.set(Math.abs(T.y) > .9 ? 1 : 0, Math.abs(T.y) > .9 ? 0 : 1, 0).cross(T).normalize(); } else { B.copy(pB).addScaledVector(T, -pB.dot(T)).normalize(); L += pts[i].distanceTo(pts[i - 1]); }
      pB.copy(B); Nn.crossVectors(T, B);
      const r = Array.isArray(rad) ? rad[i] : rad;
      for (let s = 0; s <= seg; s++) {
        const a = s / seg * TAU, cs = Math.cos(a), sn = Math.sin(a), nx = B.x * cs + Nn.x * sn, ny = B.y * cs + Nn.y * sn, nz = B.z * cs + Nn.z * sn;
        this.vert(pts[i].x + nx * r, pts[i].y + ny * r, pts[i].z + nz * r, nx, ny, nz, s / seg * Math.max(1, Math.round((Array.isArray(rad) ? rad[0] : rad) * TAU / vlen)), L / vlen, c);
        for (const e in this.xs) for (let q = 0; q < this.xs[e]; q++) this.x[e].push(0);
      }
    }
    for (let i = 0; i < n - 1; i++) for (let s = 0; s < seg; s++) { const a = base + i * (seg + 1) + s, b = a + seg + 1; this.i.push(a, a + 1, b, b, a + 1, b + 1); }
    if (cap) { const e = base + (n - 1) * (seg + 1); for (let s = 1; s < seg - 1; s++) this.i.push(e, e + s, e + s + 1); }
    return this;
  }
  build() {
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
    g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2));
    g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3));
    for (const k in this.xs) g.setAttribute(k, new THREE.Float32BufferAttribute(this.x[k], this.xs[k]));
    g.setIndex(this.count > 65535 ? new THREE.Uint32BufferAttribute(this.i, 1) : new THREE.Uint16BufferAttribute(this.i, 1));
    return g;
  }
}
export const curvePts = (arr, n = 24) => new THREE.CatmullRomCurve3(arr.map(a => a.isVector3 ? a : V3(...a)), false, 'centripetal').getPoints(n);

/** Инстансинг из списка матриц (или {m,c}). */
export function instanced(geo, mat, list, { shadow = true, receive = true } = {}) {
  const im = new THREE.InstancedMesh(geo, mat, list.length);
  list.forEach((l, i) => { im.setMatrixAt(i, l.m || l); if (l.c) im.setColorAt(i, l.c); });
  im.castShadow = shadow; im.receiveShadow = receive; im.instanceMatrix.needsUpdate = true;
  im.computeBoundingSphere();
  return im;
}
export function canvasTex(w, h, draw, { srgb = true, mip = true } = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.generateMipmaps = mip; if (!mip) t.minFilter = THREE.LinearFilter; return t;
}
