import * as THREE from 'three';
import { clamp } from './util.js';
import { shadowSamples } from './mat.js';

export const QUALITY = {
  low: { name: 'Низкое', dpr: 1, post: false, msaa: 0, shadow: 1024, shadowEvery: 3, grass: .35, detail: .5, reflect: false, aniso: 2, keep: 1, lod: .75 },
  mid: { name: 'Среднее', dpr: 1.25, post: true, msaa: 2, shadow: 1536, shadowEvery: 2, grass: .65, detail: .8, reflect: false, aniso: 4, keep: 2, lod: 1 },
  high: { name: 'Высокое', dpr: 1.75, post: true, msaa: 4, shadow: 2048, shadowEvery: 1, grass: 1, detail: 1, reflect: true, aniso: 8, keep: 3, lod: 1.4, ao: 2, dof: true, shN: 9 },
  // для мощных видеокарт: сглаживание сверхвыборкой, тени 4096, фактуры 2K, густая трава и шерсть, отражения в воде
  ultra: { name: 'Ультра', dpr: 2, ss: 1.5, post: true, msaa: 4, shadow: 4096, shadowEvery: 1, grass: 1.9, detail: 1.25, reflect: true, aniso: 16, keep: 4, lod: 2.4, ao: 3, dof: true, hd: true, mirror: true, fur: 18, shN: 16 },
};

/** Линейная глубина и точка в системе камеры — общие для затенения и размытия. */
const DEPTH = /* glsl */`uniform sampler2D tD; uniform vec4 uP;
  float lz(vec2 q){ return uP.z * uP.w / (uP.w - texture2D(tD, q).r * (uP.w - uP.z)); }
  vec3 vp(vec2 q){ float z = lz(q); return vec3((q * 2. - 1.) * uP.xy * z, -z); }
  float ign(vec2 p){ return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }`;
const FS = /* glsl */`varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }`;

const _t = new THREE.Vector3(), _n = new THREE.Vector3(), _pl = new THREE.Plane(), _c = new THREE.Vector4();
export class Gfx {
  constructor(canvas) {
    this.canvas = canvas;
    const r = this.r = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance', stencil: false, alpha: false });
    r.toneMapping = THREE.ACESFilmicToneMapping;
    r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.shadowMap.autoUpdate = false;
    r.info.autoReset = false;
    this.scale = 1; this.exposure = 1; this.frame = 0;
    this.look = { bloom: .5, thr: 1.0, vig: .35, sat: 1.05, con: 1.0, tint: [1, 1, 1], lift: [0, 0, 0], shafts: 0, water: 0, grain: .02 };
    this.fade = 0; this.fadeCol = new THREE.Color('#0a0c0b');
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.quad.frustumCulled = false;
    this.qs = new THREE.Scene(); this.qs.add(this.quad); this.qc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const mk = (frag, uni) => new THREE.ShaderMaterial({ vertexShader: FS, fragmentShader: frag, uniforms: uni, depthTest: false, depthWrite: false, toneMapped: false });
    this.mDown = mk(/* glsl */`varying vec2 vUv; uniform sampler2D t; uniform vec2 px; uniform vec2 thr;
      vec3 s(vec2 o){ return min(texture2D(t, vUv + o * px).rgb, vec3(24.)); }
      void main(){ vec3 a=s(vec2(-1,-1))+s(vec2(1,-1))+s(vec2(-1,1))+s(vec2(1,1)); vec3 b=s(vec2(-2,0))+s(vec2(2,0))+s(vec2(0,-2))+s(vec2(0,2)); vec3 c=s(vec2(0));
        vec3 o=a*.15+b*.05+c*.2; if(thr.x>0.){ float l=max(o.r,max(o.g,o.b)); o*=smoothstep(thr.x,thr.x+thr.y,l)*max(l-thr.x*.6,0.)/max(l,1e-4); } gl_FragColor=vec4(o,1.); }`,
      { t: { value: null }, px: { value: new THREE.Vector2() }, thr: { value: new THREE.Vector2() } });
    this.mUp = mk(/* glsl */`varying vec2 vUv; uniform sampler2D t, u; uniform vec2 px; uniform float k;
      void main(){ vec3 o=vec3(0.); for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){ float w=(x==0?2.:1.)*(y==0?2.:1.)/16.; o+=texture2D(t,vUv+vec2(x,y)*px).rgb*w; } gl_FragColor=vec4(texture2D(u,vUv).rgb+o*k,1.); }`,
      { t: { value: null }, u: { value: null }, px: { value: new THREE.Vector2() }, k: { value: .8 } });
    this.mShaft = mk(/* glsl */`varying vec2 vUv; uniform sampler2D t; uniform vec2 sun; uniform float k;
      void main(){ vec2 d=(sun-vUv)/28.*.9; vec2 p=vUv; vec3 o=vec3(0.); float w=1.; float j=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453); p+=d*j;
        for(int i=0;i<28;i++){ o+=min(texture2D(t,p).rgb,vec3(4.))*w; w*=.945; p+=d; } gl_FragColor=vec4(o/28.*k,1.); }`,
      { t: { value: null }, sun: { value: new THREE.Vector2() }, k: { value: 1 } });
    // затенение в складках (GTAO): по глубине ищем, какая часть полусферы над точкой заслонена
    const ao = SL => mk(/* glsl */`varying vec2 vUv; uniform vec2 px; uniform vec2 uR; ${DEPTH}
      const float PI = 3.14159265;
      void main(){ if (texture2D(tD, vUv).r > .999995) { gl_FragColor = vec4(1.); return; }
        vec3 P = vp(vUv), V = normalize(-P), r = vp(vUv + vec2(px.x, 0.)), l = vp(vUv - vec2(px.x, 0.)), u = vp(vUv + vec2(0., px.y)), d = vp(vUv - vec2(0., px.y));
        vec3 N = normalize(cross(abs(r.z - P.z) < abs(P.z - l.z) ? r - P : P - l, abs(u.z - P.z) < abs(P.z - d.z) ? u - P : P - d));
        float z = -P.z, R = uR.x * (1. + z * .035), rp = min(R / (z * uP.y) * .5 / px.y, uR.y), n1 = ign(gl_FragCoord.xy), n2 = fract(n1 * 7.13 + dot(gl_FragCoord.xy, vec2(.754877, .569840))), vis = 0.;
        if (rp < 1.5) { gl_FragColor = vec4(1.); return; }
        for (int s = 0; s < ${SL}; s++) { float ph = (float(s) + n1) * PI / float(${SL}); vec2 om = vec2(cos(ph), sin(ph)); vec3 D = vec3(om, 0.), ax = normalize(cross(D, V)), pN = N - ax * dot(N, ax), oD = D - V * dot(D, V); float ln = max(length(pN), 1e-4), cn = clamp(dot(pN, V) / ln, 0., 1.), n = (dot(oD, pN) < 0. ? -1. : 1.) * acos(cn); vec2 H = vec2(cos(n - PI * .5), cos(n + PI * .5)); vec2 L = H;
          for (int j = 0; j < 5; j++) { float q = (float(j) + n2) / 5.; q = q * q * rp + 1.; vec2 o = om * q * px; for (int e = 0; e < 2; e++) { vec3 S = vp(e == 0 ? vUv - o : vUv + o) - P; float l2 = dot(S, S), w = clamp(1.25 - l2 / (R * R) * 1.25, 0., 1.), c = dot(S, V) * inversesqrt(l2 + 1e-7); if (e == 0) H.x = max(H.x, mix(L.x, c, w)); else H.y = max(H.y, mix(L.y, c, w)); } }
          float h0 = n + max(-acos(clamp(H.x, -1., 1.)) - n, -PI * .5), h1 = n + min(acos(clamp(H.y, -1., 1.)) - n, PI * .5), sn = sin(n);
          vis += ln * .25 * ((cn + 2. * h0 * sn - cos(2. * h0 - n)) + (cn + 2. * h1 * sn - cos(2. * h1 - n))); }
        gl_FragColor = vec4(clamp(vis / float(${SL}), 0., 1.)); }`,
      { tD: { value: null }, uP: { value: new THREE.Vector4() }, px: { value: new THREE.Vector2() }, uR: { value: new THREE.Vector2(.85, 90) } });
    this.mAO = { 2: ao(2), 3: ao(3) };
    this.mBlur = mk(/* glsl */`varying vec2 vUv; uniform sampler2D t; uniform vec2 px; ${DEPTH}
      void main(){ float z = lz(vUv), s = texture2D(t, vUv).r, w = 1.; for (int i = -4; i <= 4; i++) { if (i == 0) continue; vec2 q = vUv + px * float(i); float k = exp(-abs(lz(q) - z) / (z * .008 + .015)) * exp(-float(i * i) * .06); s += texture2D(t, q).r * k; w += k; } gl_FragColor = vec4(s / w); }`,
      { t: { value: null }, tD: { value: null }, uP: { value: new THREE.Vector4() }, px: { value: new THREE.Vector2() } });
    // глубина резкости для фоторежима: диск из 56 проб, передний план не затекает на героя
    this.mDof = mk(/* glsl */`varying vec2 vUv; uniform sampler2D t; uniform vec2 px; uniform vec3 uF; ${DEPTH}
      float coc(float z){ return clamp(abs(z - uF.x) - uF.x * .07, 0., 99.) / z * uF.y; }
      void main(){ float z0 = lz(vUv), c0 = min(coc(z0), uF.z), w = 1., a0 = ign(gl_FragCoord.xy) * 6.2831853; vec3 a = texture2D(t, vUv).rgb;
        for (int i = 0; i < 56; i++) { float r = sqrt((float(i) + .5) / 56.) * uF.z, g = a0 + float(i) * 2.3999632; vec2 q = vUv + vec2(cos(g), sin(g)) * r * px; float z = lz(q), c = min(coc(z), uF.z); if (z > z0) c = min(c, c0 * 2.); a += mix(a / w, min(texture2D(t, q).rgb, vec3(14.)), smoothstep(r - 1.5, r + 1.5, c)); w += 1.; }
        gl_FragColor = vec4(a / w, c0 / uF.z); }`,
      { t: { value: null }, tD: { value: null }, uP: { value: new THREE.Vector4() }, px: { value: new THREE.Vector2() }, uF: { value: new THREE.Vector3() } });
    this.dof = 0; this.focus = 6;
    this.mFinal = mk(/* glsl */`varying vec2 vUv; uniform sampler2D t, b, sh, tAO; uniform vec3 aoP; uniform vec2 apx; ${DEPTH} uniform float exposure, bloom, vig, sat, con, time, water, grain, fade, shOn, aoB; uniform vec3 tint, lift, fadeCol; uniform vec2 res;
      vec3 RRT(vec3 v){ vec3 a=v*(v+0.0245786)-0.000090537; vec3 b=v*(0.983729*v+0.4329510)+0.238081; return a/b; }
      vec3 aces(vec3 c){ const mat3 I=mat3(vec3(0.59719,0.07600,0.02840),vec3(0.35458,0.90834,0.13383),vec3(0.04823,0.01566,0.83777)); const mat3 O=mat3(vec3(1.60475,-0.10208,-0.00327),vec3(-0.53108,1.10813,-0.07276),vec3(-0.07367,-0.00605,1.07602)); c*=exposure/.6; return clamp(O*RRT(I*c),0.,1.); }
      void main(){ vec2 uv=vUv; if(water>0.){ uv+=vec2(sin(uv.y*18.+time*1.3),cos(uv.x*15.+time*1.1))*.0016*water; }
        vec2 q=vUv-.5; vec3 c;
        if(water>0.){ float ca=dot(q,q)*.006*water; c=vec3(texture2D(t,uv+q*ca).r,texture2D(t,uv).g,texture2D(t,uv-q*ca).b); } else c=texture2D(t,uv).rgb;
        if(aoP.x>0.){ float z=lz(uv); vec2 g=uv/apx-.5, f=fract(g); g=(floor(g)+.5)*apx; float s=0., w=1e-4; for(int i=0;i<4;i++){ vec2 o=vec2(i&1,i>>1), p=g+o*apx; float k=(o.x>.5?f.x:1.-f.x)*(o.y>.5?f.y:1.-f.y)*exp(-abs(lz(p)-z)/(z*.02+.02))+1e-4; s+=texture2D(tAO,p).r*k; w+=k; }
          float a=pow(s/w,aoP.z), lm=dot(c,vec3(.3,.59,.11)), k=aoP.x*exp(-z/aoP.y)*(1.-.75*smoothstep(1.,4.,lm*exposure/.6)); if(aoB>0.) k*=1.-texture2D(t,uv).a*aoB; vec3 al=c/max(max(c.r,max(c.g,c.b)),1e-3)*.55, m=max(vec3(a),((a*(2.0404*al-.3324)-(4.7951*al-.6417))*a+(2.7552*al+.6903))*a); c*=mix(vec3(1.),m,k); }
        c+=texture2D(b,uv).rgb*bloom; if(shOn>0.) c+=texture2D(sh,uv).rgb*shOn;
        c=aces(c); c=pow(c,vec3(1./2.2));
        float l=dot(c,vec3(.299,.587,.114)); c=mix(vec3(l),c,sat); c=(c-.5)*con+.5; c=c*tint+lift*(1.-c);
        c*=1.-vig*smoothstep(.18,.95,dot(q,q)*2.2);
        float n=fract(sin(dot(gl_FragCoord.xy+fract(time)*61.,vec2(12.9898,78.233)))*43758.5453); c+=(n-.5)*(grain+.004);
        gl_FragColor=vec4(mix(clamp(c,0.,1.),fadeCol,fade),1.); }`,
      { t: { value: null }, b: { value: null }, sh: { value: null }, exposure: { value: 1 }, bloom: { value: .5 }, vig: { value: .3 }, sat: { value: 1 }, con: { value: 1 }, time: { value: 0 }, water: { value: 0 }, grain: { value: .02 }, fade: { value: 0 }, shOn: { value: 0 }, tint: { value: new THREE.Vector3(1, 1, 1) }, lift: { value: new THREE.Vector3() }, fadeCol: { value: new THREE.Color() }, res: { value: new THREE.Vector2() }, tAO: { value: null }, tD: { value: null }, uP: { value: new THREE.Vector4() }, aoP: { value: new THREE.Vector3() }, apx: { value: new THREE.Vector2(1, 1) }, aoB: { value: 0 } });
    this.mFade = new THREE.MeshBasicMaterial({ color: '#000', transparent: true, depthTest: false, depthWrite: false, toneMapped: false });
    this.ft = 16; this.low = 0;
  }
  setQuality(k) {
    this.qk = k; this.q = QUALITY[k]; shadowSamples(this.q.shN || 5);
    this.scale = this.top = 1; this.low = 0; this.ft = 16; this.resize(true);
  }
  resize(force) {
    const w = innerWidth, h = innerHeight, d = Math.min((devicePixelRatio || 1) * (this.q.ss || 1), this.q.dpr) * this.scale;
    if (!force && w === this.w && h === this.h && d === this.d) return;
    this.w = w; this.h = h; this.d = d;
    this.r.setPixelRatio(d); this.r.setSize(w, h, true);
    const W = Math.max(2, Math.floor(w * d)), H = Math.max(2, Math.floor(h * d));
    this.main?.dispose(); this.mips?.forEach(m => m.forEach(x => x.dispose())); this.shaft?.dispose(); this.main?.depthTexture?.dispose(); this.aoT?.forEach(x => x.dispose()); this.dofT?.dispose();
    this.main = this.aoT = this.dofT = null;
    if (this.q.post) {
      const o = { type: THREE.HalfFloatType, format: THREE.RGBAFormat, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false };
      this.main = new THREE.WebGLRenderTarget(W, H, { ...o, depthBuffer: true, samples: this.q.msaa });
      if (this.q.ao || this.q.dof) { const D = this.main.depthTexture = new THREE.DepthTexture(W, H, THREE.UnsignedIntType); D.minFilter = D.magFilter = THREE.NearestFilter; }
      if (this.q.ao) this.aoT = [0, 1].map(() => new THREE.WebGLRenderTarget(Math.max(2, W >> 1), Math.max(2, H >> 1), { format: THREE.RedFormat, type: THREE.UnsignedByteType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false }));
      this.mips = []; let a = W, b = H;
      for (let i = 0; i < 6; i++) { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); this.mips.push([new THREE.WebGLRenderTarget(a, b, o), new THREE.WebGLRenderTarget(a, b, o)]); }
      this.shaft = new THREE.WebGLRenderTarget(Math.max(2, W >> 2), Math.max(2, H >> 2), o);
    }
    this.onResize?.(w, h);
  }
  pass(mat, target) { this.quad.material = mat; this.r.setRenderTarget(target); this.r.render(this.qs, this.qc); }
  /** Зеркальный кадр относительно плоскости y. o: { rt, vc, uRef, uRM }; возвращает false, если камера ниже плоскости. */
  mirror(o, scene, cam, y, hide, { mip = true, sink = 0 } = {}) {
    cam.updateMatrixWorld(); const e = cam.matrixWorld.elements; if (e[13] - y < .05) return false;
    const r = this.r, w = Math.max(2, r.domElement.width >> 1), h = Math.max(2, r.domElement.height >> 1); if (!o.rt || o.rt.width !== w || o.rt.height !== h) { o.rt?.dispose(); o.rt = new THREE.WebGLRenderTarget(w, h, { type: THREE.HalfFloatType, generateMipmaps: mip, minFilter: mip ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter, samples: mip ? 4 : 2 }); o.uRef.value = o.rt.texture; }
    const v = o.vc ||= new THREE.PerspectiveCamera(); v.position.set(e[12], 2 * y - e[13], e[14]); v.up.set(e[4], -e[5], e[6]); _t.set(e[12] - e[8], 2 * y - (e[13] - e[9]), e[14] - e[10]); v.lookAt(_t); v.near = cam.near; v.far = cam.far; v.projectionMatrix.copy(cam.projectionMatrix); v.updateMatrixWorld(); v.matrixWorldInverse.copy(v.matrixWorld).invert(); o.uRM.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(v.projectionMatrix).multiply(v.matrixWorldInverse);
    // всё, что ниже плоскости, отсекаем наклонной ближней плоскостью
    _pl.set(_n.set(0, 1, 0), sink - y).applyMatrix4(v.matrixWorldInverse); _c.set(_pl.normal.x, _pl.normal.y, _pl.normal.z, _pl.constant); const P = v.projectionMatrix.elements, qx = (Math.sign(_c.x) + P[8]) / P[0], qy = (Math.sign(_c.y) + P[9]) / P[5], qw = (1 + P[10]) / P[14]; _c.multiplyScalar(2 / (_c.x * qx + _c.y * qy - _c.z + _c.w * qw)); P[2] = _c.x; P[6] = _c.y; P[10] = _c.z + 1; P[14] = _c.w; v.projectionMatrixInverse.copy(v.projectionMatrix).invert();
    const vis = hide.map(f => f.visible); for (const f of hide) f.visible = false; const t = r.getRenderTarget(); r.setRenderTarget(o.rt); r.render(scene, v); r.setRenderTarget(t); hide.forEach((f, i) => { f.visible = vis[i]; }); return true;
  }
  /** Кадр: сцена -> HDR -> блум и лучи -> тонмаппинг. */
  render(scene, camera, dt, t, sunDir) {
    const r = this.r, L = this.look, q = this.q; this.frame++;
    r.info.reset();
    r.shadowMap.needsUpdate = this.frame % q.shadowEvery === 0 || this.forceShadow; this.forceShadow = false;
    if (!q.post) {
      r.toneMappingExposure = this.exposure; r.setRenderTarget(null); r.render(scene, camera);
      if (this.fade > .001) { this.mFade.opacity = this.fade; this.mFade.color.copy(this.fadeCol); r.autoClear = false; this.pass(this.mFade, null); r.autoClear = true; }
      return;
    }
    r.setRenderTarget(this.main); r.render(scene, camera);
    const D = this.mDown.uniforms, X = this.mUp.uniforms, F = this.mFinal.uniforms;
    let src = this.main; const T = Math.tan(camera.fov * Math.PI / 360) / (camera.zoom || 1), pr = m => { m.uniforms.tD.value = this.main.depthTexture; m.uniforms.uP.value.set(T * camera.aspect, T, camera.near, camera.far); return m.uniforms; };
    const aoK = this.aoT && !this.noAO ? L.ao ?? .85 : 0; F.aoP.value.x = aoK; if (this.main.depthTexture) pr(this.mFinal);
    if (aoK > 0) { const [a, b] = this.aoT, m = this.mAO[q.ao]; pr(m).px.value.set(1 / a.width, 1 / a.height); m.uniforms.uR.value.set(L.aoR ?? .85, a.height * .16); this.pass(m, a); const B = pr(this.mBlur); B.t.value = a.texture; B.px.value.set(1 / a.width, 0); this.pass(this.mBlur, b); B.t.value = b.texture; B.px.value.set(0, 1 / a.height); this.pass(this.mBlur, a); F.tAO.value = a.texture; F.apx.value.set(1 / a.width, 1 / a.height); F.aoP.value.set(aoK, L.aoF ?? 38, 1.1); }
    const dof = q.dof && this.dof > .02 && this.main.depthTexture; F.aoB.value = dof ? 1 : 0;
    if (dof) { this.dofT ||= new THREE.WebGLRenderTarget(this.main.width, this.main.height, { type: THREE.HalfFloatType, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false }); const B = pr(this.mDof), k = this.main.height; B.t.value = this.main.texture; B.px.value.set(1 / this.main.width, 1 / k); B.uF.value.set(this.focus, k * .030 * this.dof, k * .0165 * Math.min(1, this.dof * 1.4)); this.pass(this.mDof, this.dofT); src = this.dofT; }
    const lit = src;
    for (let i = 0; i < this.mips.length; i++) { D.t.value = src.texture; D.px.value.set(1 / src.width, 1 / src.height); D.thr.value.set(i === 0 ? L.thr : 0, .6); this.pass(this.mDown, this.mips[i][0]); src = this.mips[i][0]; }
    let up = this.mips[this.mips.length - 1][0];
    for (let i = this.mips.length - 2; i >= 0; i--) { X.t.value = up.texture; X.u.value = this.mips[i][0].texture; X.px.value.set(1 / up.width, 1 / up.height); X.k.value = .85; this.pass(this.mUp, this.mips[i][1]); up = this.mips[i][1]; }
    let sh = 0;
    if (L.shafts > 0 && sunDir) {
      const p = this._sp || (this._sp = new THREE.Vector3()); p.copy(camera.position).addScaledVector(sunDir, 500).project(camera);
      const fw = this._sf || (this._sf = new THREE.Vector3()); camera.getWorldDirection(fw); const dt_ = fw.dot(sunDir);
      if (dt_ > .05) { sh = L.shafts * clamp((dt_ - .05) * 2) * clamp(2.2 - Math.max(Math.abs(p.x), Math.abs(p.y))); }
      if (sh > .01) { const S = this.mShaft.uniforms; S.t.value = this.mips[0][0].texture; S.sun.value.set(p.x * .5 + .5, p.y * .5 + .5); this.pass(this.mShaft, this.shaft); }
    }
    F.t.value = lit.texture; F.b.value = up.texture; F.sh.value = this.shaft.texture; F.shOn.value = sh > .01 ? sh : 0;
    F.exposure.value = this.exposure; F.bloom.value = L.bloom * .16; F.vig.value = L.vig; F.sat.value = L.sat; F.con.value = L.con; F.time.value = t % 97; F.water.value = L.water; F.grain.value = L.grain;
    F.tint.value.set(...L.tint); F.lift.value.set(...L.lift); F.fade.value = this.fade; F.fadeCol.value.copy(this.fadeCol);
    this.pass(this.mFinal, null);
  }
  /** Подстройка разрешения под частоту кадров. */
  adapt(ms) {
    this.ft += (Math.min(ms, 100) - this.ft) * .04;
    this.low = this.ft > 21 ? Math.max(0, this.low) + 1 : this.ft < 17.8 ? Math.min(0, this.low) - 1 : 0;
    if (this.low > 90 && this.scale > .55) { if (this.up && this.frame - this.up < 900) this.top = Math.max(.55, this.scale - .08); this.scale = Math.max(.55, this.scale - .12); this.low = 0; this.resize(); }
    else if (this.low < -480 && this.scale < this.top - .01) { this.scale = Math.min(this.top, this.scale + .08); this.up = this.frame; this.low = 0; this.resize(); }
    return this.scale <= .56 && this.low > 150 && this.ft > 30; // разрешение уже урезано, а кадры всё равно не успевают
  }
}

/** Версия для компьютера, запускаемая с диска: сразу «Ультра», а если видеокарта не тянет — ступенями ниже. */
export const OFFLINE = typeof __OFFLINE__ !== 'undefined' && __OFFLINE__;
export const LOWER = { ultra: 'high', high: 'mid', mid: 'low' };
export function detectQuality(r) {
  const gl = r.getContext(), e = gl.getExtension('WEBGL_debug_renderer_info');
  const n = (e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : '') + '';
  const touch = matchMedia('(pointer: coarse)').matches;
  if (/swiftshader|llvmpipe|software/i.test(n)) return 'low';
  if (touch) return /apple gpu|adreno \(tm\) (7|8)|mali-g7[1-9]|immortalis/i.test(n) ? 'mid' : 'low';
  if (OFFLINE) return 'ultra';
  if (/nvidia|geforce|rtx|radeon (rx|pro)|apple m/i.test(n)) return 'high';
  if (/hd graphics|uhd graphics 6|mali|videocore/i.test(n)) return 'low';
  return 'mid';
}
