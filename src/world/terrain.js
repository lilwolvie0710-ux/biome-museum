import * as THREE from 'three';
import { patch } from '../core/mat.js';
import { clamp, lerp, ss, noise, fbm } from '../core/util.js';

/** Земля: сетка со сгущением к центру, до 4 слоёв текстур с высотным смешиванием. */
export function makeTerrain({ R = 95, seg = 170, height, weights, layers, caus = false, tint = null, pow = 1.45, rough = 1, bump = 1 }) {
  const n = seg + 1, pos = new Float32Array(n * n * 3), nor = new Float32Array(n * n * 3), w = new Float32Array(n * n * 4), col = new Float32Array(n * n * 3), uv = new Float32Array(n * n * 2), idx = [];
  const g = u => { const s = u * 2 - 1; return Math.sign(s) * (Math.abs(s) * .35 + Math.pow(Math.abs(s), pow + .6) * .65) * R; };
  const H = (x, z) => height(x, z);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const k = j * n + i, x = g(i / seg), z = g(j / seg), y = H(x, z), e = .35;
    const nx = H(x - e, z) - H(x + e, z), nz = H(x, z - e) - H(x, z + e), l = Math.hypot(nx, 2 * e, nz);
    pos.set([x, y, z], k * 3); nor.set([nx / l, 2 * e / l, nz / l], k * 3); uv.set([x, z], k * 2);
    const a = weights(x, z, y, 1 - 2 * e / l); let s = 0; for (let q = 0; q < 4; q++) s += Math.max(0, a[q] || 0); s = s || 1; for (let q = 0; q < 4; q++) w[k * 4 + q] = Math.max(0, a[q] || 0) / s;
    const m = 1 + fbm(x * .045 + 9, z * .045, 3) * .30, t = tint ? tint(x, z, y) : null; col.set(t ? [t[0] * m, t[1] * m, t[2] * m] : [m, m, m], k * 3);
  }
  for (let j = 0; j < seg; j++) for (let i = 0; i < seg; i++) { const a = j * n + i, b = a + 1, c = a + n, d = c + 1; ((i + j) & 1) ? idx.push(a, c, b, b, c, d) : idx.push(a, c, d, a, d, b); }
  const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.BufferAttribute(pos, 3)); G.setAttribute('normal', new THREE.BufferAttribute(nor, 3)); G.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); G.setAttribute('aW', new THREE.BufferAttribute(w, 4)); G.setAttribute('color', new THREE.BufferAttribute(col, 3)); G.setIndex(idx);
  const L = layers.length, uni = {}; layers.forEach((l, i) => { uni['tA' + i] = { value: l.a }; uni['tN' + i] = { value: l.n }; });
  const sc = layers.map(l => (1 / (l.size || 3)).toFixed(4)), tn = layers.map(l => { const c = Array.isArray(l.tint) ? new THREE.Color(...l.tint) : new THREE.Color(l.tint || '#ffffff'); return `vec3(${c.r.toFixed(3)},${c.g.toFixed(3)},${c.b.toFixed(3)})`; });
  const rr = layers.map(l => (l.rough ?? 1).toFixed(2)), bb = layers.map(l => ((l.bump ?? 1) * bump).toFixed(2));
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, metalness: 0 }); m.envMapIntensity = .5;
  const seq = [...Array(L).keys()];
  patch(m, {
    id: 'ter' + L + sc.join() + tn.join() + rr.join() + bb.join(), caus, uni,
    vPars: 'attribute vec4 aW; varying vec4 vW;', vBody: 'vW = aW;',
    fPars: `varying vec4 vW; vec3 gTN; float gTR; ${seq.map(i => `uniform sampler2D tA${i}, tN${i};`).join('')}
      vec4 blendW(vec4 w, vec4 h){ vec4 q = w * 1.6 + h * .55 * step(.004, w); float m = max(max(q.x, q.y), max(q.z, q.w)) - .28; q = max(q - m, 0.) * step(.004, w); return q / max(q.x + q.y + q.z + q.w, 1e-4); }`,
    fColor: `{ vec2 p = vWPos.xz; float mv = smoothstep(10., 46., length(vWPos - cameraPosition));
      // крутые склоны: текстура проецируется сбоку, чтобы не тянулась полосами
      vec3 wB = inverseTransformDirection(normalize(vNormal), viewMatrix); float st = smoothstep(.24, .44, 1. - wB.y); vec3 px = dFdx(vWPos), py = dFdy(vWPos); bool sx = abs(wB.x) + sin(vWPos.y * 3.1 + vWPos.x * 1.7) * .08 > abs(wB.z); vec2 ps = sx ? vWPos.zy : vWPos.xy, dxs = sx ? px.zy : px.xy, dys = sx ? py.zy : py.xy; vec3 sn = vec3(0.);
      ${seq.map(i => `vec3 c${i} = vec3(.0); vec3 n${i} = vec3(.5, .5, .9); if (vW[${i}] > .004) { vec2 u = p * ${sc[i]}; vec3 a = texture2D(tA${i}, u).rgb; vec3 far = texture2D(tA${i}, u * .23 + .37).rgb; vec3 b = texture2D(tN${i}, u).rgb; if (st > .01) { vec2 v = ps * ${sc[i]}, dx = dxs * ${sc[i]}, dy = dys * ${sc[i]}; a = mix(a, textureGrad(tA${i}, v, dx, dy).rgb, st); far = mix(far, textureGrad(tA${i}, v * .23 + .37, dx * .23, dy * .23).rgb, st); b = mix(b, textureGrad(tN${i}, v, dx, dy).rgb, st); } c${i} = mix(a, far, mv * .65) * ${tn[i]}; n${i} = b; }`).join('\n')}
      vec4 hh = vec4(0.); ${seq.map(i => `hh[${i}] = dot(c${i}, vec3(.4));`).join('')}
      vec4 q = blendW(vW, hh); vec3 c = vec3(0.), nn = vec3(0.); float rg = 0.;
      ${seq.map(i => `c += c${i} * q[${i}]; nn += vec3((n${i}.xy * 2. - 1.) * ${bb[i]}, n${i}.z * ${rr[i]}) * q[${i}];`).join('')}
      nn.xy *= 1. - mv * .6; gTN = mix(vec3(nn.x, 0., nn.y), sx ? vec3(0., nn.y, nn.x) : vec3(nn.x, nn.y, 0.), st); gTR = nn.z; diffuseColor.rgb *= c; }`,
    fRough: `roughnessFactor = clamp(gTR * ${rough.toFixed(2)}, .04, 1.);`,
    fNormal: `{ vec3 wn = inverseTransformDirection(normal, viewMatrix); wn = normalize(wn + gTN * .9); normal = normalize((viewMatrix * vec4(wn, 0.)).xyz); }`,
  });
  const mesh = new THREE.Mesh(G, m); mesh.receiveShadow = true; mesh.name = 'terrain';
  return mesh;
}

/** Вода: рябь по нормалям, глубина в атрибуте, пена у берега. */
export function makeWater({ R = 60, seg = 90, y = 0, height, normalTex, shallow = '#6fb3a4', deep = '#123f4c', clarity = 1.2, foam = .6, wave = 1, speed = 1, rough = .06, opacity = .97, env = 1.4, cx = 0, cz = 0, scale = 1, weed = 0, weedC = '#7a9a2c', noise }) {
  const n = seg + 1, pos = new Float32Array(n * n * 3), dep = new Float32Array(n * n), idx = [];
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const u = i / seg * 2 - 1, v = j / seg * 2 - 1, x = cx + u * R, z = cz + v * R, k = j * n + i; pos.set([x, y, z], k * 3); dep[k] = height ? y - height(x, z) : 5; }
  for (let j = 0; j < seg; j++) for (let i = 0; i < seg; i++) { const a = j * n + i, b = a + 1, c = a + n, d = c + 1; if (Math.max(dep[a], dep[b], dep[c], dep[d]) < -.25) continue; idx.push(a, c, b, b, c, d); }
  const G = new THREE.BufferGeometry(); G.setAttribute('position', new THREE.BufferAttribute(pos, 3)); G.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(n * n * 3).map((_, i) => i % 3 === 1 ? 1 : 0), 3)); G.setAttribute('uv', new THREE.BufferAttribute(new Float32Array(n * n * 2), 2)); G.setAttribute('aD', new THREE.BufferAttribute(dep, 1)); G.setIndex(idx);
  const m = new THREE.MeshStandardMaterial({ color: '#ffffff', roughness: rough, metalness: 0, transparent: true, depthWrite: false }); m.envMapIntensity = env;
  const C = c => { const k = new THREE.Color(c); return new THREE.Vector3(k.r, k.g, k.b); }, mir = { uRef: { value: null }, uRM: { value: new THREE.Matrix4() }, uRo: { value: 0 } };
  patch(m, {
    id: 'water', uni: { tWN: { value: normalTex }, wSh: { value: C(shallow) }, wDp: { value: C(deep) }, wP: { value: new THREE.Vector4(clarity, foam, wave, speed) }, wO: { value: new THREE.Vector2(opacity, scale) }, wW: { value: new THREE.Vector4(...C(weedC).toArray(), weed) }, ...mir },
    vPars: 'attribute float aD; varying float vD;', vBody: 'vD = aD;',
    fPars: `varying float vD; uniform sampler2D tWN; uniform vec3 wSh, wDp; uniform vec4 wP; uniform vec2 wO; uniform vec4 wW; uniform sampler2D uNoise, uRef; uniform mat4 uRM; uniform float uRo; float gFoam, gWeed;
      vec2 wn2(vec2 p){ float t = uTime * wP.w; return (texture2D(tWN, p * .11 + t * vec2(.018, .011)).xy + texture2D(tWN, p * .23 - t * vec2(.021, -.016)).xy + texture2D(tWN, p * .043 + t * vec2(-.006, .009)).xy * 1.2) - 1.6; }`,
    fColor: `{ vec2 rp = wn2(vWPos.xz * wO.y); float d = max(vD, 0.); float k = 1. - exp(-d * wP.x); vec3 V = normalize(cameraPosition - vWPos); float fr = pow(1. - max(V.y, 0.), 4.);
      float fm = smoothstep(.22, .0, vD + rp.x * .10 + sin(uTime * .9 + vWPos.x * .7 + vWPos.z * .5) * .035) * wP.y * smoothstep(.35, .75, texture2D(tWN, vWPos.xz * .6 + uTime * .02).x + .35); gFoam = fm;
      diffuseColor.rgb = mix(mix(wSh, wDp, k), vec3(.92, .97, 1.), fm); diffuseColor.a = clamp(mix(.18, 1., k) + fr * .5 + fm, 0., wO.x) * smoothstep(-.02, .05, vD);
      gWeed = 0.; if (wW.w > 0.) { vec2 q = vWPos.xz + rp * .10; float a = texture2D(uNoise, q * .021).r * .62 + texture2D(uNoise, q * .11 + .3).g * .38, e = texture2D(uNoise, q * .9).r, f = texture2D(uNoise, q * 3.1).g; gWeed = smoothstep(1. - wW.w, 1. - wW.w + .035, a + (e - .5) * .16 + (f - .5) * .10); diffuseColor.rgb = mix(diffuseColor.rgb, wW.rgb * (.45 + .9 * f) * mix(vec3(1.), vec3(1.3, 1.1, .5), smoothstep(.45, .7, e)), gWeed); diffuseColor.a = max(diffuseColor.a, gWeed * smoothstep(-.02, .02, vD)); } }`,
    fRough: 'roughnessFactor = mix(mix(roughnessFactor, .8, gFoam), .92, gWeed);',
    fNormal: `{ vec2 r2 = wn2(vWPos.xz * wO.y) * .55 * wP.z * (1. - gWeed * .8); float ds = 1. / (1. + length(vWPos - cameraPosition) * .035); vec3 wn = normalize(vec3(r2.x * ds, 1., r2.y * ds)); if (!gl_FrontFacing) wn = -wn; normal = normalize((viewMatrix * vec4(wn, 0.)).xyz); }`,
    // зеркальный кадр вместо карты окружения: берега, деревья и звери отражаются в воде и дрожат на ряби
    fEnd: `if (uRo > 0.) { vec3 wn = inverseTransformDirection(normal, viewMatrix), V = cameraPosition - vWPos; float ds = length(V); vec4 q = uRM * vec4(vWPos + vec3(wn.x, 0., wn.z) * (.5 + ds * .09), 1.); vec3 rf = min(texture2D(uRef, clamp(q.xy / max(q.w, .05), .002, .998)).rgb, vec3(12.));
      float F = (.03 + .90 * pow(1. - saturate(dot(V / ds, normalize(mix(vec3(0., 1., 0.), wn, .6)))), 4.2)) * smoothstep(-.02, .05, vD) * (1. - gFoam * .85) * (1. - gWeed) * uRo, a = diffuseColor.a, a2 = 1. - (1. - a) * (1. - F);
      outgoingLight = ((outgoingLight - reflectedLight.indirectSpecular * (1. - gWeed)) * a * (1. - F) + rf * F) / max(a2, .01); diffuseColor.a = a2; }`,
  });
  const mesh = new THREE.Mesh(G, m); mesh.receiveShadow = true; mesh.renderOrder = 3; mesh.name = 'water'; mesh.userData.y = y; m.side = THREE.DoubleSide; mesh.userData.mir = mir;
  // где вода действительно есть: шары для проверки, видна ли она в кадре
  const K = 8, st = Math.max(1, Math.floor(seg / K)), wet = mesh.userData.wet = []; for (let j = 0; j < seg; j += st) for (let i = 0; i < seg; i += st) { let any = false; for (let b = j; b < Math.min(n, j + st + 1) && !any; b++) for (let a = i; a < Math.min(n, i + st + 1); a++) if (dep[b * n + a] > 0) { any = true; break; } if (any) wet.push(new THREE.Sphere(new THREE.Vector3(cx + ((i + st / 2) / seg * 2 - 1) * R, y, cz + ((j + st / 2) / seg * 2 - 1) * R), st / seg * R * 1.45)); }
  return mesh;
}
