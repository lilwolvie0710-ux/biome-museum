import * as THREE from 'three';
import { shader, U, patch } from '../core/mat.js';
import { Geo, V3, M, canvasTex, TAU } from '../core/util.js';
import { surfMat } from '../world/flora.js';

export const SER = "'Old Standard', Georgia, serif", SAN = "'Golos', system-ui, sans-serif";
/** Полуциркульная арка: контур из точек. */
export function archShape(w, h, seg = 24, path = new THREE.Shape()) { const r = w / 2, y = h - r; path.moveTo(-r, 0); path.lineTo(-r, y); for (let i = 1; i <= seg; i++) { const a = Math.PI - i / seg * Math.PI; path.lineTo(Math.cos(a) * r, y + Math.sin(a) * r); } path.lineTo(r, 0); path.closePath(); return path; }

/** Поверхность портала: панорама зала с параллаксом, словно за стеклом настоящий объём. */
export function portalSurface(tex, { w = 3, h = 4.2, k = 1, tint = '#9fd8ff', flat = 0 } = {}) {
  const g = new THREE.ShapeGeometry(archShape(w, h), 1); const c = new THREE.Color(tint);
  const m = shader({
    uni: { tP: { value: tex }, inv: { value: new THREE.Matrix4() }, k: { value: k }, on: { value: 0 }, tint: { value: new THREE.Vector3(c.r, c.g, c.b) }, S: { value: new THREE.Vector2(w, h) }, exI: { value: 1 }, has: { value: tex ? 1 : 0 } }, side: THREE.FrontSide,
    vert: 'varying vec3 vL, vC, vW; uniform mat4 inv; void main(){ vL = position; vec4 w = modelMatrix * vec4(position, 1.); vW = w.xyz; vC = (inv * vec4(cameraPosition, 1.)).xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
    frag: `varying vec3 vL, vC, vW; uniform sampler2D tP; uniform float k, on, uTime, exI, has; uniform vec3 tint; uniform vec2 S;
      void main(){ vec3 rd = normalize(vL - vC); vec3 C = vec3(0., 1.7, -3.2); vec3 o = vL - C; float R = 9.; float b = dot(o, rd), cc = dot(o, o) - R * R; float t = -b + sqrt(max(b * b - cc, 0.)); vec3 d = normalize(o + rd * t);
        if (d.y < -.02) { float tf = (0.02 - vL.y) / min(rd.y, -.001); vec3 pf = vL + rd * tf - C; if (dot(pf, pf) < R * R) d = normalize(pf); }
        vec2 uv = vec2(atan(d.x, -d.z) / 6.2831853 + .5, asin(clamp(d.y, -1., 1.)) / 3.14159265 + .5); vec3 y = textureLod(tP, uv, 0.).rgb;
        y = min(y, vec3(.975)); vec3 A = 2.51 - 2.43 * y, B = .03 - .59 * y; vec3 c = (-B + sqrt(B * B + 4. * A * .14 * y)) / (2. * A) * exI; c = mix(tint * .25, c, has);
        float r = S.x * .5, yy = S.y - r; vec2 q = vL.xy; float e = q.y > yy ? r - length(vec2(q.x, q.y - yy)) : r - abs(q.x); e = min(e, q.y + .3);
        float fr = pow(1. - max(dot(-rd, vec3(0., 0., 1.)), 0.), 3.); c *= mix(.42, 1., smoothstep(0., .45, e)); c *= k; float rip = sin(length(q - vec2(0., 1.5)) * 9. - uTime * 2.2) * .5 + .5;
        c += tint * (smoothstep(.10, 0., e) * (.5 + on * 1.6) + fr * .10 + on * .05 * rip); c += vec3(.9, .95, 1.) * smoothstep(.06, 0., abs(fract((q.x + q.y * .55) * .23 - uTime * .012) - .5) - .03) * .028;
        gl_FragColor = vec4(c, 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}`,
  });
  const mesh = new THREE.Mesh(g, m); mesh.name = 'portal'; mesh.userData.setInv = () => { mesh.updateWorldMatrix(true, false); m.uniforms.inv.value.copy(mesh.matrixWorld).invert(); }; void flat; return mesh;
}

/** Табличка с текстом (холст). */
export function plate(lines, { w = 1024, h = 256, bg = '#1a2b25', fg = '#e9c987', pad = 40, border = true, align = 'center' } = {}) {
  return canvasTex(w, h, g => { g.fillStyle = bg; g.fillRect(0, 0, w, h); if (border) { g.strokeStyle = fg; g.lineWidth = 4; g.strokeRect(14, 14, w - 28, h - 28); g.lineWidth = 1.5; g.strokeRect(24, 24, w - 48, h - 48); } g.textAlign = align; g.textBaseline = 'middle'; const x = align === 'center' ? w / 2 : pad; for (const l of lines) { g.fillStyle = l.c || fg; let s = l.s; g.font = `${l.i ? 'italic ' : ''}${l.b || 400} ${s}px ${l.f || SER}`; while (g.measureText(l.t).width > w - pad * 2 && s > 12) { s -= 2; g.font = `${l.i ? 'italic ' : ''}${l.b || 400} ${s}px ${l.f || SER}`; } g.fillText(l.t, x, l.y); } });
}
export function wrap(g, text, x, y, mw, lh, max = 99) { let l = '', n = 0; for (const w of text.split(' ')) { const t = l ? l + ' ' + w : w; if (g.measureText(t).width > mw && l) { g.fillText(l, x, y); y += lh; l = w; if (++n >= max) return y; } else l = t; } if (l) { g.fillText(l, x, y); y += lh; } return y; }

/** Климатограмма (как в учебнике). */
export function climatogram(c, W = 640, H = 300, dark = '#10201b') {
  const cv = document.createElement('canvas'); cv.width = W; cv.height = H; const g = cv.getContext('2d'); g.clearRect(0, 0, W, H); const x0 = 46, x1 = W - 46, y0 = H - 34, y1 = 26, n = 12, bw = (x1 - x0) / n; const pm = c.p ? Math.max(50, ...c.p) : 1, tn = Math.min(0, ...c.t), tx = Math.max(10, ...c.t); const ty = v => y0 - (v - tn) / (tx - tn) * (y0 - y1);
  g.font = `15px ${SAN}`; g.textBaseline = 'middle'; if (c.p) { g.fillStyle = '#6fa3b8'; c.p.forEach((v, i) => g.fillRect(x0 + i * bw + 5, y0 - v / pm * (y0 - y1) * .92, bw - 10, v / pm * (y0 - y1) * .92)); g.fillStyle = '#41748a'; g.textAlign = 'left'; g.fillText(Math.max(...c.p) + ' мм', x1 - 44, 10); }
  g.strokeStyle = '#8a7a55'; g.lineWidth = 1; g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1, y0); if (tn < 0) { g.moveTo(x0, ty(0)); g.lineTo(x1, ty(0)); } g.stroke(); g.strokeStyle = '#b4502f'; g.lineWidth = 3; g.lineJoin = 'round'; g.beginPath(); c.t.forEach((v, i) => g[i ? 'lineTo' : 'moveTo'](x0 + (i + .5) * bw, ty(v))); g.stroke(); g.fillStyle = '#b4502f'; c.t.forEach((v, i) => { g.beginPath(); g.arc(x0 + (i + .5) * bw, ty(v), 3.5, 0, 7); g.fill(); });
  g.textAlign = 'right'; for (const v of [...new Set([tn, 0, tx])]) g.fillText((v > 0 ? '+' : '') + v + '°', x0 - 6, ty(v)); g.fillStyle = dark; g.textAlign = 'center'; 'ЯФМАМИИАСОНД'.split('').forEach((m, i) => g.fillText(m, x0 + (i + .5) * bw, y0 + 17)); return cv;
}

const GATE = new Map();
/** Каменные ворота: стоят в каждом зале и ведут обратно в музей. */
export async function gate(hall, { x = 0, z, y, yaw = 0, w = 3, h = 4.3, id = 'museum', label = 'В музей', out = 'Выход в музей', tex = 'sandstone', color = '#ffffff', tint = '#ffe2a8', k = .9 } = {}) {
  z = z ?? hall.R - 1.2; y = y ?? hall.h(x, z) - .05; const t = await hall.tex(tex), G = new Geo(), r = w / 2, C = new THREE.Color(1, 1, 1), D = new THREE.Color(.86, .84, .8); void GATE;
  for (const s of [-1, 1]) { G.box(.62, h - r, .8, M(s * (r + .31), (h - r) / 2, 0), C, .5); G.box(.86, .5, 1.02, M(s * (r + .31), .25, 0), D, .5); G.box(.78, .2, .96, M(s * (r + .31), h - r, 0), D, .5); }
  const n = 11; for (let i = 0; i < n; i++) { const a = (i + .5) / n * Math.PI, R = r + .31 + (i === 5 ? .10 : 0); G.box(.62 + (i === 5 ? .2 : 0), (Math.PI * (r + .62) / n) * .985, i === 5 ? .98 : .8, M(-Math.cos(a) * R, h - r + Math.sin(a) * R, 0, 0, 0, -a + Math.PI), i % 2 ? C : D, .5); }
  G.box(w + 2.4, .22, 2.4, M(0, -.02, 0), D, .5); G.box(w + 1.7, .2, 1.8, M(0, .1, 0), C, .5);
  const o = new THREE.Group(); o.position.set(x, y, z); o.rotation.y = yaw; const st = new THREE.Mesh(G.build(), surfMat(t, { color, rough: 1 })); st.castShadow = st.receiveShadow = true; o.add(st);
  const pt = await hall.g.assets.texture(`pano/${id}.webp`, { srgb: true, mip: false }).catch(() => null); hall.use(`t:pano/${id}.webp`); const p = portalSurface(pt, { w, h, k, tint }); p.position.set(0, .2, .02); p.scale.y = (h - .2) / h; o.add(p); p.material.uniforms.exI.value = .6 / (hall.def.exposure ?? .75) * 1.0;
  const back = new THREE.Mesh(new THREE.ShapeGeometry(archShape(w, h)), new THREE.MeshBasicMaterial({ color: '#1c1814' })); back.rotation.y = Math.PI; back.position.set(0, .2, -.02); o.add(back);
  const pl = plate([{ t: label, s: 96, y: 128 }], { w: 768, h: 240, bg: '#22342d' }); const pm = patch(new THREE.MeshStandardMaterial({ map: pl, roughness: .5, metalness: .2 }), { id: 'plate' }); for (const s of [1, -1]) { const q = new THREE.Mesh(new THREE.PlaneGeometry(1.5, .47), pm); q.position.set(0, h + .86, .02 * s); if (s < 0) q.rotation.y = Math.PI; o.add(q); } const bx = new THREE.Mesh(new THREE.BoxGeometry(1.6, .56, .03), new THREE.MeshStandardMaterial({ color: '#8a6a34', roughness: .4, metalness: .8 })); patch(bx.material, { id: 'pb' }); bx.position.set(0, h + .86, 0); o.add(bx); for (const s of [-1, 1]) { const q = new THREE.Mesh(new THREE.BoxGeometry(.04, .5, .04), bx.material); q.position.set(s * .6, h + .45, 0); o.add(q); }
  hall.add(o); p.userData.setInv(); const c = Math.cos(yaw), s = Math.sin(yaw); for (const e of [-1, 1]) hall.circle(x + c * e * (r + .33), z - s * e * (r + .33), .46);
  const E = { id, x, z, yaw, w, h, p, y }; hall.exits.push(E); hall.mark('gate', x, y, z, r * .8, h * .8, { label: out, sub: 'Войти', act: g => g.go(id), range: 5 }); hall.on((dt, t, P) => { const d = Math.hypot(P.x - x, P.z - z); p.material.uniforms.on.value += ((d < 4 ? 1 : 0) - p.material.uniforms.on.value) * Math.min(1, dt * 4); }); return o;
}

/** Пюпитр с описанием. */
export async function lectern(hall, { x, z, yaw = 0, y, title, sub, text, canvas, act, dl, acts, color = '#e9c987', id = 'sign' }) {
  y = y ?? hall.h(x, z); const G = new Geo(), B = new THREE.Color('#2b2f2c'), T = new THREE.Color('#8a6a34'); G.cyl(.045, .06, .92, M(0, .46, -.05), B, 12); G.cyl(.26, .30, .05, M(0, .025, -.05), B, 24); G.box(.98, .05, .68, M(0, 1.0, 0, .62, 0, 0), B); G.box(1.02, .02, .72, M(0, .985, 0, .62, 0, 0), T);
  const o = new THREE.Group(); o.position.set(x, y, z); o.rotation.y = yaw; const m = patch(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .45, metalness: .55 }), { id: 'lect' }); const s = new THREE.Mesh(G.build(), m); s.castShadow = true; s.receiveShadow = true; o.add(s);
  const tx = canvasTex(900, 620, g => { g.fillStyle = '#f3ecda'; g.fillRect(0, 0, 900, 620); g.strokeStyle = '#a08a5a'; g.lineWidth = 3; g.strokeRect(16, 16, 868, 588); g.lineWidth = 1.2; g.strokeRect(24, 24, 852, 572); g.fillStyle = '#10201b'; g.textBaseline = 'alphabetic'; g.textAlign = 'left'; let sz = 68; g.font = `400 ${sz}px ${SER}`; while (g.measureText(title).width > 800) { sz -= 3; g.font = `400 ${sz}px ${SER}`; } g.fillText(title, 50, 100); g.fillStyle = '#7a6231'; g.font = `italic 400 31px ${SER}`; g.fillText(sub || '', 52, 144); g.fillStyle = '#24332c'; g.font = `400 26px ${SAN}`; const y1 = wrap(g, Array.isArray(text) ? text[0] : text, 52, 200, 800, 38, canvas ? 5 : 10); if (canvas) g.drawImage(canvas, 40, Math.max(y1 - 10, 380), 820, 210); });
  const f = new THREE.Mesh(new THREE.PlaneGeometry(.93, .64), patch(new THREE.MeshStandardMaterial({ map: tx, roughness: .75 }), { id: 'sheet' })); f.rotation.x = -Math.PI / 2 + .62; f.position.set(0, 1.028, .018); f.receiveShadow = true; o.add(f); hall.add(o); hall.circle(x, z, .34); void color;
  hall.mark(id, x, y, z, .5, 1.3, { label: title, sub: 'Прочитать', range: 3.4, act: act || (g => g.info({ title, sub, text, canvas, dl, acts }, V3(x, y + 1, z))) }); return o;
}
export { TAU, U };
