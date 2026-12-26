import * as THREE from 'three';
import { clamp } from './util.js';

export const QUALITY = {
  low: { name: 'Низкое', dpr: 1, post: false, msaa: 0, shadow: 1024, shadowEvery: 3, grass: .35, detail: .5, reflect: false, aniso: 2, keep: 1, lod: .75 },
  mid: { name: 'Среднее', dpr: 1.25, post: true, msaa: 2, shadow: 1536, shadowEvery: 2, grass: .65, detail: .8, reflect: false, aniso: 4, keep: 2, lod: 1 },
  high: { name: 'Высокое', dpr: 1.75, post: true, msaa: 4, shadow: 2048, shadowEvery: 1, grass: 1, detail: 1, reflect: true, aniso: 8, keep: 3, lod: 1.4 },
};

const FS = /* glsl */`varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }`;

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
    this.mFinal = mk(/* glsl */`varying vec2 vUv; uniform sampler2D t, b, sh; uniform float exposure, bloom, vig, sat, con, time, water, grain, fade, shOn; uniform vec3 tint, lift, fadeCol; uniform vec2 res;
      vec3 RRT(vec3 v){ vec3 a=v*(v+0.0245786)-0.000090537; vec3 b=v*(0.983729*v+0.4329510)+0.238081; return a/b; }
      vec3 aces(vec3 c){ const mat3 I=mat3(vec3(0.59719,0.07600,0.02840),vec3(0.35458,0.90834,0.13383),vec3(0.04823,0.01566,0.83777)); const mat3 O=mat3(vec3(1.60475,-0.10208,-0.00327),vec3(-0.53108,1.10813,-0.07276),vec3(-0.07367,-0.00605,1.07602)); c*=exposure/.6; return clamp(O*RRT(I*c),0.,1.); }
      void main(){ vec2 uv=vUv; if(water>0.){ uv+=vec2(sin(uv.y*18.+time*1.3),cos(uv.x*15.+time*1.1))*.0016*water; }
        vec2 q=vUv-.5; vec3 c;
        if(water>0.){ float ca=dot(q,q)*.006*water; c=vec3(texture2D(t,uv+q*ca).r,texture2D(t,uv).g,texture2D(t,uv-q*ca).b); } else c=texture2D(t,uv).rgb;
        c+=texture2D(b,uv).rgb*bloom; if(shOn>0.) c+=texture2D(sh,uv).rgb*shOn;
        c=aces(c); c=pow(c,vec3(1./2.2));
        float l=dot(c,vec3(.299,.587,.114)); c=mix(vec3(l),c,sat); c=(c-.5)*con+.5; c=c*tint+lift*(1.-c);
        c*=1.-vig*smoothstep(.18,.95,dot(q,q)*2.2);
        float n=fract(sin(dot(gl_FragCoord.xy+fract(time)*61.,vec2(12.9898,78.233)))*43758.5453); c+=(n-.5)*(grain+.004);
        gl_FragColor=vec4(mix(clamp(c,0.,1.),fadeCol,fade),1.); }`,
      { t: { value: null }, b: { value: null }, sh: { value: null }, exposure: { value: 1 }, bloom: { value: .5 }, vig: { value: .3 }, sat: { value: 1 }, con: { value: 1 }, time: { value: 0 }, water: { value: 0 }, grain: { value: .02 }, fade: { value: 0 }, shOn: { value: 0 }, tint: { value: new THREE.Vector3(1, 1, 1) }, lift: { value: new THREE.Vector3() }, fadeCol: { value: new THREE.Color() }, res: { value: new THREE.Vector2() } });
    this.mFade = new THREE.MeshBasicMaterial({ color: '#000', transparent: true, depthTest: false, depthWrite: false, toneMapped: false });
    this.ft = 16; this.low = 0;
  }
  setQuality(k) {
    this.qk = k; this.q = QUALITY[k];
    this.scale = this.top = 1; this.low = 0; this.ft = 16; this.resize(true);
  }
  resize(force) {
    const w = innerWidth, h = innerHeight, d = Math.min(devicePixelRatio || 1, this.q.dpr) * this.scale;
    if (!force && w === this.w && h === this.h && d === this.d) return;
    this.w = w; this.h = h; this.d = d;
    this.r.setPixelRatio(d); this.r.setSize(w, h, true);
    const W = Math.max(2, Math.floor(w * d)), H = Math.max(2, Math.floor(h * d));
    this.main?.dispose(); this.mips?.forEach(m => m.forEach(x => x.dispose())); this.shaft?.dispose();
    this.main = null;
    if (this.q.post) {
      const o = { type: THREE.HalfFloatType, format: THREE.RGBAFormat, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false };
      this.main = new THREE.WebGLRenderTarget(W, H, { ...o, depthBuffer: true, samples: this.q.msaa });
      this.mips = []; let a = W, b = H;
      for (let i = 0; i < 6; i++) { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); this.mips.push([new THREE.WebGLRenderTarget(a, b, o), new THREE.WebGLRenderTarget(a, b, o)]); }
      this.shaft = new THREE.WebGLRenderTarget(Math.max(2, W >> 2), Math.max(2, H >> 2), o);
    }
    this.onResize?.(w, h);
  }
  pass(mat, target) { this.quad.material = mat; this.r.setRenderTarget(target); this.r.render(this.qs, this.qc); }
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
    let src = this.main;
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
    F.t.value = this.main.texture; F.b.value = up.texture; F.sh.value = this.shaft.texture; F.shOn.value = sh > .01 ? sh : 0;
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

export function detectQuality(r) {
  const gl = r.getContext(), e = gl.getExtension('WEBGL_debug_renderer_info');
  const n = (e ? gl.getParameter(e.UNMASKED_RENDERER_WEBGL) : '') + '';
  const touch = matchMedia('(pointer: coarse)').matches;
  if (/swiftshader|llvmpipe|software/i.test(n)) return 'low';
  if (touch) return /apple gpu|adreno \(tm\) (7|8)|mali-g7[1-9]|immortalis/i.test(n) ? 'mid' : 'low';
  if (/nvidia|geforce|rtx|radeon (rx|pro)|apple m/i.test(n)) return 'high';
  if (/hd graphics|uhd graphics 6|mali|videocore/i.test(n)) return 'low';
  return 'mid';
}
