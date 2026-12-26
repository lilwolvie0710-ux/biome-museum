import * as THREE from 'three';
import { shader, U } from '../core/mat.js';

/** Небесный купол: градиент, солнце/луны, облака, звёзды, сияние, силуэты гор на горизонте. */
export function makeSky(o = {}, noiseTex) {
  const c = x => { const k = new THREE.Color(x); return new THREE.Vector3(k.r, k.g, k.b); };
  const uni = {
    top: { value: c(o.top || '#2f6fc0').multiplyScalar(o.gain ?? 1) }, mid: { value: c(o.mid || '#8fbce6').multiplyScalar(o.gain ?? 1) }, hor: { value: c(o.hor || '#dfe9ee').multiplyScalar(o.gain ?? 1) }, bot: { value: c(o.bot || o.hor || '#b8bfb8').multiplyScalar(o.gain ?? 1) },
    sunC: { value: c(o.sunC || '#fff3d8').multiplyScalar(o.sunI ?? 6) }, sunR: { value: o.sunR ?? .018 }, halo: { value: o.halo ?? .5 },
    cl: { value: new THREE.Vector4(o.cloud ?? .5, o.cloudScale ?? 1, o.cloudSpeed ?? 1, o.cloudSharp ?? .35) }, clA: { value: c(o.cloudA || '#ffffff').multiplyScalar(o.gain ?? 1) }, clB: { value: c(o.cloudB || '#9fb2c4').multiplyScalar(o.gain ?? 1) },
    stars: { value: o.stars ?? 0 }, bw: { value: o.botW ?? .12 }, aur: { value: o.aurora ?? 0 }, aurA: { value: c(o.aurA || '#2fffa0') }, aurB: { value: c(o.aurB || '#b04cff') },
    m1: { value: new THREE.Vector4(...(o.moon || [0, 1, 0, 0])) }, m1c: { value: c(o.moonC || '#dfe6f0').multiplyScalar(o.moonI ?? 1) }, m2: { value: new THREE.Vector4(...(o.moon2 || [0, 1, 0, 0])) }, m2c: { value: c(o.moon2C || '#dfe6f0').multiplyScalar(o.moonI ?? 1) },
    s2: { value: new THREE.Vector4(...(o.sun2 || [0, 1, 0, 0])) }, s2c: { value: c(o.sun2C || '#ffb070').multiplyScalar(o.sun2I ?? 6) },
    ridge: { value: new THREE.Vector4(...(o.ridge || [0, 1, 0, 0])) }, rcA: { value: c(o.ridgeC || '#7f95a8') }, rcB: { value: c(o.ridgeC2 || o.ridgeC || '#7f95a8') }, tN: { value: noiseTex }, snow: { value: o.ridgeSnow ?? 0 },
  };
  const m = shader({
    uni, side: THREE.BackSide, depthWrite: false, fog: false, toneMapped: true,
    vert: 'varying vec3 vD; void main(){ vD = normalize(position); vec4 p = projectionMatrix * mat4(mat3(modelViewMatrix)) * vec4(position, 1.); gl_Position = p.xyww; }',
    frag: /* glsl */`varying vec3 vD; uniform vec3 top, mid, hor, bot, sunC, clA, clB, aurA, aurB, m1c, m2c, s2c, rcA, rcB, uSunDir; uniform float sunR, halo, bw, stars, aur, uTime, snow; uniform vec4 cl, m1, m2, s2, ridge; uniform sampler2D tN;
    float h31(vec3 p){ p = fract(p * vec3(.1031, .1030, .0973)); p += dot(p, p.yxz + 33.33); return fract((p.x + p.y) * p.z); }
    float n1(float x, float s){ return texture2D(tN, vec2(x, s)).r; }
    vec3 moon(vec3 col, vec3 d, vec4 m, vec3 mc){ float a = dot(d, normalize(m.xyz)); float r = m.w; if (r <= 0.) return col; float e = acos(clamp(a, -1., 1.)) / r; if (e < 1.) { vec3 z = normalize(m.xyz), x = normalize(cross(vec3(0., 1., 0.), z)), y = cross(z, x); vec2 p = vec2(dot(d, x), dot(d, y)) / sin(r); vec3 n = vec3(p, sqrt(max(0., 1. - dot(p, p)))); vec3 L = normalize(vec3(dot(uSunDir, x), dot(uSunDir, y), dot(uSunDir, z) + .25)); float t = texture2D(tN, p * .22 + .5).r * .6 + texture2D(tN, p * .7).g * .4; float l = smoothstep(-.1, .5, dot(n, L)); return mix(col, mc * (.45 + .75 * t) * (.06 + l), smoothstep(1., .985, e)); } return col + mc * .10 * exp(-(e - 1.) * 2.2); }
    void main(){ vec3 d = normalize(vD); float y = d.y; vec3 c = mix(hor, mid, smoothstep(0., .28, y)); c = mix(c, top, smoothstep(.12, .85, y)); c = mix(c, bot, smoothstep(0., 1., -y / bw));
      float sd = dot(d, uSunDir), ang = acos(clamp(sd, -1., 1.));
      c += sunC * (.035 * halo * pow(max(sd, 0.), 6.) + .08 * halo * pow(max(sd, 0.), 60.));
      if (stars > 0. && y > -.05) { vec3 q = d * 190.; vec3 iq = floor(q); float h = h31(iq); vec3 f = fract(q) - .5; float s = smoothstep(.22, 0., length(f)) * step(.9925, h); float tw = .7 + .3 * sin(uTime * (1. + h * 3.) + h * 90.); float mw = texture2D(tN, vec2(atan(d.x, d.z) * .32, d.y * .5 + d.x * .3)).r; float band = exp(-pow(dot(d, normalize(vec3(.5, .35, -.7))) * 3.2, 2.)); c += (s * tw * vec3(.9, .95, 1.) * 1.6 + band * mw * mw * vec3(.10, .11, .19)) * stars * smoothstep(-.02, .2, y); }
      if (aur > 0. && y > .04) { vec2 p = d.xz / (y + .22); float a = 0.; vec3 ac = vec3(0.); for (int i = 0; i < 12; i++) { float h = float(i) / 12.; vec2 q = p * (1. + h * .55); float n = texture2D(tN, q * .055 + vec2(uTime * .0022, uTime * .0013)).r; float r = pow(clamp(1. - abs(n - .5) * 9., 0., 1.), 2.5) * texture2D(tN, q * .17 + uTime * .004).r; ac += mix(aurA, aurB, h) * r * (1. - h) * .21; } c += ac * aur * smoothstep(.04, .3, y); }
      c = moon(c, d, m1, m1c); c = moon(c, d, m2, m2c);
      float disk = smoothstep(sunR, sunR * .82, ang); 
      if (cl.x > 0. && y > .01) { vec2 p = d.xz / (y + .16) * .085 * cl.y; float t = uTime * .0011 * cl.z; float n = texture2D(tN, p + t).r * .58 + texture2D(tN, p * 2.3 - t * 1.3).r * .27 + texture2D(tN, p * 5.1 + t * .7).g * .15; float k = smoothstep(1. - cl.x, 1. - cl.x + cl.w, n); float n2 = texture2D(tN, p + t + uSunDir.xz * .012).r; float lit = clamp(.55 + (n - n2) * 4. + .3 * (1. - k), 0., 1.); vec3 cc = mix(clB, clA, lit) + sunC * .05 * pow(max(sd, 0.), 10.); float a = k * smoothstep(.01, .16, y); c = mix(c, cc, a * .92); disk *= 1. - a * .9; }
      c += sunC * disk; if (s2.w > 0.) { float q = max(dot(d, normalize(s2.xyz)), 0.); c += s2c * (smoothstep(s2.w, s2.w * .82, acos(min(q, 1.))) + .03 * halo * pow(q, 8.) + .07 * halo * pow(q, 70.)); }
      if (ridge.x > 0.) { float az = atan(d.x, d.z) / 6.2831853; for (int i = 0; i < 2; i++) { float fi = float(i); float n = n1(az * 2. + fi * .31, .13 + fi * .3) * .6 + n1(az * 7. + fi * .2, .37) * .28 + n1(az * 23., .71 + fi * .1) * .12; float h = ridge.y + (n - .32) * ridge.x * (1. - fi * .45); float e = smoothstep(h + .0018, h - .0018, y); vec3 rc = mix(rcA, rcB, fi); if (snow > 0.) { float sn = texture2D(tN, vec2(az * 26., y * 9.)).g; rc = mix(rc, vec3(.93, .96, 1.) * (.62 + .45 * sn), snow * smoothstep(h - ridge.x * .75, h - ridge.x * .12, y + sn * .02) * step(fi, .5)); } rc = mix(rc, hor, smoothstep(.05, -.03, y) * (.55 - fi * .25)); c = mix(c, rc, e * step(-.2, y)); } }
      gl_FragColor = vec4(max(c, 0.), 1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
  });
  const g = new THREE.SphereGeometry(1, 48, 32); const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; mesh.renderOrder = -10; mesh.name = 'sky'; mesh.scale.setScalar(10);
  return mesh;
}

/** Карта окружения из неба (для бликов воды, глаз, металла). */
export function envFromSky(r, sky, ground = '#6a6a5a', extra = []) {
  const p = new THREE.PMREMGenerator(r), s = new THREE.Scene(); const par = sky.parent; s.add(sky);
  const f = new THREE.Mesh(new THREE.CircleGeometry(60, 32), new THREE.MeshBasicMaterial({ color: ground })); f.rotation.x = -Math.PI / 2; f.position.y = -2.2; s.add(f); extra.forEach(e => s.add(e));
  const tm = r.toneMapping; r.toneMapping = THREE.NoToneMapping; const rt = p.fromScene(s, .02, .1, 200); r.toneMapping = tm; if (par) par.add(sky); f.geometry.dispose(); f.material.dispose(); p.dispose();
  return rt;
}
