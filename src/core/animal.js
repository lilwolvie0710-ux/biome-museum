import * as THREE from 'three';
import { ANIM, BONES, applyPose } from './anim.js';
import { cloneAnimal } from './assets.js';
import { clamp, lerp, damp, dampAng, angDiff, ss, rng, V3, TAU, noise } from './util.js';

const _a = V3(), _b = V3(), _c = V3();
const DUMMY = () => ({ rotation: { x: 0, y: 0, z: 0, set() { }, copy() { } }, position: { x: 0, y: 0, z: 0 }, userData: { x: 0, y: 0 }, isBone: false });

/** Живой экземпляр модели: скелет, поведение, взгляд. */
export class Animal {
  constructor(tpl, o = {}) {
    this.tpl = tpl; this.name = tpl.name; this.meta = tpl.meta; this.kind = o.kind || tpl.meta.k;
    const m = this.model = cloneAnimal(tpl); this.obj = new THREE.Group(); this.obj.add(m);
    this.scale = o.scale || 1; m.scale.setScalar(this.scale);
    const b = this.b = {}; const dm = DUMMY();
    m.traverse(x => { if (x.userData.body) this.mesh = x; else if (x.userData.eye) this.eyes = x; if (x.isBone) { b[x.name] = x; x.userData.x = x.position.x; x.userData.y = x.position.y; x.userData.z = x.position.z; } });
    for (const n of BONES) if (!b[n]) b[n] = dm;
    this.size = Math.max(...tpl.meta.s); this.seed = o.seed ?? Math.random() * 100; this.rnd = rng(1 + Math.floor(this.seed * 977));
    m.updateMatrixWorld(true);
    const w = n => b[n].isBone ? b[n].getWorldPosition(V3()).divideScalar(this.scale) : null;
    this.hip = (w('fleg1L')?.y) || (w('leg1L')?.y) || (w('hleg1L')?.y) || tpl.meta.s[1] * .5; if (this.hip < .02) this.hip = tpl.meta.s[1] * .5;
    this.t = this.seed; this.ph = this.rnd(); this.spd = 0; this.gz = 0; this.lie = 0; this.sit = 0; this.ly = 0; this.lp = 0; this.roar = 0; this.near = 0; this.mood = .5; this.bob = 0; this.turn = 0; this.poseP = 0; this.rollG = 0; this.pitchG = 0; this.hop = 0;
    this.fn = ANIM[this.kind] || ANIM.stand; this.o = o; this.yaw = o.yaw ?? this.rnd() * TAU; this.pos = this.obj.position; this.vyaw = this.yaw;
    this.mode = o.mode || 'idle'; this.state = 'idle'; this.timer = this.rnd() * 5; this.tg = { gz: 0, lie: o.lie ? 1 : 0, sit: o.sit ? 1 : 0 };
    this.lie = this.tg.lie; this.sit = this.tg.sit; this.lookOn = 0; this.lookT = 0; this.home = V3(); this.target = V3(); this.vmax = o.speed || this.hip * 1.1; this.top = tpl.meta.hi[1] * this.scale; this.rad = Math.max(.25, Math.min(tpl.meta.s[0], tpl.meta.s[2]) * .5 * this.scale);
    this.calib();
    const F = tpl.fur, B = this.mesh; if (F && B?.isSkinnedMesh) { const f = this.fur = new THREE.SkinnedMesh(F.geo, F.mat); f.position.copy(B.position); f.quaternion.copy(B.quaternion); f.scale.copy(B.scale); f.bind(B.skeleton, B.bindMatrix); f.receiveShadow = true; f.frustumCulled = false; f.visible = false; f.onBeforeRender = () => { F.geo.instanceCount = this.furN; }; B.parent.add(f); }
  }
  /** Численно подбираем наклон шеи до земли и посадку в позах «лёжа/сидя». */
  calib() {
    const T = this.tpl, C = T.calib || (T.calib = {}); const b = this.b;
    const zero = () => { for (const n in b) if (b[n].isBone) { b[n].rotation.set(0, 0, 0); b[n].position.y = b[n].userData.y; } };
    if (C.grz === undefined) {
      const o = this.obj, sc = this.model.scale.x; this.model.scale.setScalar(1);
      zero(); C.grz = 0;
      if (b.neck1.isBone && b.head.isBone && !/fly|flyer|sauropod|penguin|seal/.test(this.kind)) {
        const lo = T.meta.lo[1], mouth = _a.set(0, 0, 0), hz = Math.max(T.meta.hr * .30, .02); let best = 1e9;
        const J = b.jaw.isBone ? b.jaw : b.head;
        for (let g = 0; g < 2.3; g += .06) {
          b.neck1.rotation.x = g * .52; b.neck2.rotation.x = g * .28; b.head.rotation.x = g * .20; o.updateMatrixWorld(true);
          mouth.set(0, 0, hz).applyMatrix4(J.matrixWorld); const d = Math.abs(mouth.y - lo - T.meta.s[1] * .025); if (d < best) { best = d; C.grz = g; }
          if (mouth.y < lo) break;
        }
        zero();
      }
      if (/^(cat|dog|bear|hoof|small|elephant)$/.test(this.kind)) {
        let body = null; this.model.traverse(x => { if (x.isSkinnedMesh && !x.userData.eye) body = x; });
        const n = body.geometry.attributes.position.count, st = Math.max(1, Math.floor(n / 900)), y0 = T.meta.lo[1];
        const gi = body.geometry.attributes.skinIndex, gw = body.geometry.attributes.skinWeight, tb = new Set(body.skeleton.bones.map((q, i) => (/^tail/.test(q.name) ? i : -1)).filter(i => i >= 0)), isT = []; for (let i = 0; i < n; i += st) { let w = 0; for (let k = 0; k < 4; k++) if (tb.has(gi.getComponent(i, k))) w += gw.getComponent(i, k); isT.push(w > .3); }
        // хвост в посадке не участвует: иначе длиннохвостые кошки повисают в воздухе; его отдельно приподнимаем до земли
        const low = tail => { o.updateMatrixWorld(true); body.skeleton.update(); let m = 1e9; for (let i = 0, j = 0; i < n; i += st, j++) { if (isT[j] !== tail) continue; body.getVertexPosition(i, _a); if (_a.y < m) m = _a.y; } return m - y0; };
        const lift = y => { if (!b.tail1?.isBone || !isT.includes(true)) return 0; let q = 0; for (; q < 1.7; q += .1) { b.tail1.rotation.x = q; if (low(true) >= y - .01) break; } return q; };
        this.poseP = 0; applyPose(this, 'lie', 1); C.lie = low(false); C.lieT = lift(C.lie); zero();
        if (/cat|dog/.test(this.kind)) { this.poseP = 0; applyPose(this, 'sit', 1); b.root.rotation.x = this.poseP; C.sit = low(false); C.sitT = lift(C.sit); zero(); }
      }
      this.model.scale.setScalar(sc); o.updateMatrixWorld(true);
    }
    this.grz = C.grz; this.lieY = C.lie || 0; this.sitY = C.sit || 0; this.lieT = C.lieT || 0; this.sitT = C.sitT || 0;
  }
  place(x, y, z, yaw) { this.pos.set(x, y, z); if (yaw !== undefined) this.yaw = this.vyaw = yaw; this.home.set(x, y, z); this.obj.rotation.y = this.yaw; return this; }
  /** Подать голос: dur — сколько звучит, env — громкость записи по шагам в 50 мс. */
  call(dur = 1.6, env = null, rate = 1) { this.roarT = dur; this.env = env; this.envT = 0; this.envR = rate * 20; }
  update(dt, t, P, hall) {
    this.t += dt; this.fr = (this.fr || 0) + 1;
    const dx = P.x - this.pos.x, dz = P.z - this.pos.z, d = Math.hypot(dx, dz); this.dist = d;
    if (this.mesh && this.fr % 9 === 1) { const e = d / (this.size * this.scale) / (hall?.q.lod || 1), k = e < 2.8 ? 0 : e < 8.5 ? 1 : 2, L = this.tpl.lod; if (L && this.lv !== k) { this.lv = k; this.mesh.geometry = L[k]; if (this.eyes) this.eyes.visible = k < 2; } }
    if (this.fur) { const far = 2.8 + this.size * this.scale * 2.6, k = clamp((far - d) / (far * .32), 0, 1); this.furN = Math.round(this.tpl.fur.N * k); this.fur.visible = this.furN > 0 && !this.furOff && this.lv !== 1 && this.lv !== 2 && this.mesh.visible; if (this.fur.visible && !this.fur.material.envMap) this.fur.material.envMap = this.mesh.material.envMap; }
    if (d > 55 && this.fr % 3) return; if (d > 55) dt *= 3;
    const o = this.o;
    this.near = damp(this.near, d < 5 + this.size * this.scale * .8 ? 1 : 0, 2, dt);
    this.mood = damp(this.mood, .5 + noise(this.t * .1, this.seed) * .5, 1, dt);
    if (this.mode === 'path') this.path(dt, t, hall); else if (this.mode !== 'static') this.brain(dt, P, d, hall);
    // взгляд на посетителя
    let ty = 0, tp = 0; this.lookT -= dt;
    const reach = (o.look ?? 1) * (6 + this.size * this.scale * 2.2);
    if (this.lookT < 0) { this.lookT = 2 + this.rnd() * 5; this.lookOn = d < reach && this.rnd() < .78 ? 1 : 0; this.glY = (this.rnd() - .5) * 1.3; this.glP = (this.rnd() - .5) * .3; }
    if (this.lookOn && d < reach * 1.2 && !this.flying) {
      const a = angDiff(this.yaw, Math.atan2(dx, dz)); if (Math.abs(a) < 2.1) { ty = clamp(a, -1.25, 1.25); const hy = this.pos.y + this.top * .85; tp = clamp(Math.atan2(hy - (P.y - .1), Math.max(d, .6)), -.7, .8); } else { ty = clamp(a, -1, 1) * .4; }
    } else { ty = (this.glY || 0) * (this.spd > .1 ? .3 : 1); tp = this.glP || 0; }
    if (this.kind === 'coil' || this.kind === 'bird' && d < reach) this.near = Math.max(this.near, 1 - ss(3, 6, d));
    this.ly = damp(this.ly, ty, 2.6, dt); this.lp = damp(this.lp, tp, 2.6, dt);
    if (this.roarT > 0) { this.roarT -= dt; this.envT += dt; this.roar = damp(this.roar, this.env ? this.env[Math.floor(this.envT * this.envR)] || 0 : this.roarT > .35 ? 1 : 0, this.env ? 15 : 9, dt); } else this.roar = damp(this.roar, 0, 7, dt);
    this.gz = damp(this.gz, this.tg.gz * (this.spd > .15 ? .2 : 1), 1.7, dt); this.lie = damp(this.lie, this.tg.lie, 1.6, dt); this.sit = damp(this.sit, this.tg.sit, 2, dt);
    this.fn(this, dt);
  }
  brain(dt, P, d, hall) {
    const o = this.o; this.timer -= dt; let v = 0;
    const roam = this.mode === 'roam', body = this.size * this.scale; this.run = damp(this.run || 1, this.fear > 0 ? 2.1 : 1, 3, dt); this.fear = Math.max(0, (this.fear || 0) - dt); this.wish = (this.wish ?? 3 + this.rnd() * 6) - dt;
    // осторожные отбегают от посетителя, любопытные подходят познакомиться
    if (roam && o.shy && d < 3.6 + body && this.wish < 0) { this.wish = 1.2; const a = Math.atan2(this.pos.x - P.x, this.pos.z - P.z), D = 4.5 + body * 1.5, lim = (o.r || 6) * 1.6 + 4; for (let k = 0; k < 9; k++) { const w = a + (k & 1 ? 1 : -1) * ((k + 1) >> 1) * .38, x = this.pos.x + Math.sin(w) * D, z = this.pos.z + Math.cos(w) * D; if (Math.hypot(x - this.home.x, z - this.home.z) < lim && (!hall || hall.free(x, z, body * .4 + .3, this))) { this.target.set(x, 0, z); this.state = 'walk'; this.fear = 2.6; this.timer = 0; this.tg.gz = this.tg.lie = this.tg.sit = 0; break; } } }
    else if (roam && o.curious && this.wish < 0 && d > 2.6 + body && d < 13) { this.wish = 9 + this.rnd() * 14; const a = Math.atan2(this.pos.x - P.x, this.pos.z - P.z), q = 1.5 + body * .8, x = P.x + Math.sin(a) * q, z = P.z + Math.cos(a) * q; if (Math.hypot(x - this.home.x, z - this.home.z) < (o.r || 6) + 9 && (!hall || hall.free(x, z, body * .3 + .2, this))) { this.target.set(x, 0, z); this.state = 'walk'; this.timer = 0; this.meet = 1; this.tg.gz = this.tg.lie = this.tg.sit = 0; } }
    if (this.state === 'walk') {
      _a.copy(this.target).sub(this.pos); _a.y = 0; const L = _a.length();
      if (L < .3 + body * .12 || this.timer < -12) { this.state = 'idle'; this.timer = 4 + this.rnd() * 9; if (this.meet) { this.meet = 0; this.timer = 5 + this.rnd() * 5; if (/cat|dog/.test(this.kind)) this.tg.sit = 1; if (o.voice) hall?.voice(this); } }
      else {
        let want = Math.atan2(_a.x, _a.z);
        if (hall) { const av = hall.avoid(this, want, body); want = av; }
        const da = angDiff(this.yaw, want); const tr = clamp(1.6 / Math.sqrt(Math.max(.2, body)), .5, 4);
        this.turn = damp(this.turn, clamp(da, -1, 1), 4, dt); this.yaw += clamp(da, -1, 1) * tr * this.run * dt; v = this.vmax * this.run * (1 - .6 * clamp(Math.abs(da) - .4));
        if (d < body * .7 + .9 && Math.abs(angDiff(this.yaw, Math.atan2(P.x - this.pos.x, P.z - this.pos.z))) < 1.2) { v = 0; this.timer -= dt * 3; }
      }
    } else {
      this.turn = damp(this.turn, 0, 4, dt);
      if (this.timer < 0) {
        const r = this.rnd();
        if (roam && r < .55 && !(this.tg.lie > .5 && this.rnd() < .7)) {
          for (let k = 0; k < 8; k++) { const a = this.rnd() * TAU, q = Math.sqrt(this.rnd()) * (o.r || 6); this.target.set(this.home.x + Math.cos(a) * q, 0, this.home.z + Math.sin(a) * q); if (!hall || hall.free(this.target.x, this.target.z, body * .4 + .3, this)) break; }
          this.state = 'walk'; this.tg.gz = 0; this.tg.lie = 0; this.tg.sit = 0; this.timer = 0;
        } else {
          this.timer = 4 + this.rnd() * 10; this.tg.gz = o.graze && this.rnd() < o.graze ? 1 : 0;
          if (o.rest) this.tg.lie = this.rnd() < o.rest ? 1 : 0; else if (o.sits) this.tg.sit = this.rnd() < o.sits ? 1 : 0;
          if (o.voice && this.rnd() < .25 && d < 26) hall?.voice(this);
          if (this.tg.lie || this.tg.sit) this.tg.gz = 0;
        }
      }
      if (this.kind === 'frog') { this.hop = this.hopT > 0 ? 1 - this.hopT / .45 : 0; if (this.hopT > 0) { this.hopT -= dt; const s = this.size * this.scale * 3.4 / .45 * dt; this.pos.x += Math.sin(this.yaw) * s; this.pos.z += Math.cos(this.yaw) * s; } else if (roam && this.rnd() < dt * .22) { const hx = this.home.x - this.pos.x, hz = this.home.z - this.pos.z; this.yaw = Math.hypot(hx, hz) > (o.r || .8) ? Math.atan2(hx, hz) : this.yaw + (this.rnd() - .5) * 2; this.hopT = .45; } }
    }
    if (this.lie > .25 || this.sit > .25) v = 0;
    this.spd = damp(this.spd, v / this.scale, 3.5, dt);
    if (this.spd > .004) { const s = this.spd * this.scale * dt; this.pos.x += Math.sin(this.yaw) * s; this.pos.z += Math.cos(this.yaw) * s; }
    if (hall) this.ground(dt, hall);
    this.obj.rotation.y = this.yaw;
  }
  ground(dt, hall) {
    const o = this.o; if (o.y !== undefined) { this.pos.y = o.y; return; }
    const L = this.tpl.meta.s[2] * .30 * this.scale, s = Math.sin(this.yaw), c = Math.cos(this.yaw);
    const h1 = hall.h(this.pos.x + s * L, this.pos.z + c * L), h2 = hall.h(this.pos.x - s * L, this.pos.z - c * L), h0 = hall.h(this.pos.x, this.pos.z);
    const y = lerp(h0, (h1 + h2) / 2, .6) + (o.lift || 0); this.pos.y = this.init ? damp(this.pos.y, y, 12, dt) : y; this.init = 1;
    const p = clamp(Math.atan2(h2 - h1, 2 * L), -.5, .5); this.sl = damp(this.sl || 0, p * (this.top > 2 ? .5 : .85), 6, dt); this.model.rotation.x = this.sl;
  }
  /** Движение по замкнутой кривой: плавание, полёт, обход. */
  path(dt, t, hall) {
    const o = this.o, c = o.curve, L = c.len || (c.len = c.getLength()); this.u = ((this.u ?? (o.u ?? this.rnd())) + dt * this.vmax * (1 + .15 * noise(this.t * .1, this.seed)) / L) % 1;
    c.getPointAt(this.u, _a); c.getPointAt((this.u + Math.min(.02, (this.size * .5 * this.scale + .3) / L)) % 1, _b);
    if (o.off) { _a.add(o.off); _b.add(o.off); }
    if (o.wave) { const w = noise(this.t * .12, this.seed) * o.wave; _a.y += w; _b.y += w; }
    if (o.onGround) { _a.y = hall.h(_a.x, _a.z); _b.y = hall.h(_b.x, _b.z); }
    this.pos.copy(_a); _c.copy(_b).sub(_a); const y = Math.atan2(_c.x, _c.z), d = angDiff(this.vyaw, y); this.turn = damp(this.turn, clamp(d / Math.max(dt, .008) * .5, -1.5, 1.5), 2, dt); this.vyaw = y; this.yaw = dampAng(this.yaw, y, 5, dt);
    const p = Math.atan2(_c.y, Math.hypot(_c.x, _c.z)); this.pt = damp(this.pt || 0, p, 3, dt); this.spd = this.vmax / this.scale;
    this.obj.rotation.set(o.onGround ? 0 : -this.pt * .8, this.yaw, clamp(-this.turn * (o.bank ?? .5), -.8, .8), 'YXZ'); this.flying = !o.onGround;
  }
}

/** Косяк/стая: инстансы одной запечённой модели с изгибом в вершинном шейдере. */
export class Swarm {
  constructor({ geo, mat, n, center, r = 6, h = 2, speed = 1, scale = 1, vary = .25, seed = 1, avoid = 1.6, flat = false, ring = false, bankFly = 0 }) {
    this.n = n; this.c = center.clone(); this.r = r; this.hh = h; this.sp = speed; this.rn = rng(seed); this.avoid = avoid; this.flat = flat; this.ring = ring; this.bank = bankFly;
    const g = geo.clone ? geo : geo; const ph = new Float32Array(n); for (let i = 0; i < n; i++) ph[i] = this.rn() * TAU; g.setAttribute('aPh', new THREE.InstancedBufferAttribute(ph, 1));
    this.mesh = new THREE.InstancedMesh(g, mat, n); this.mesh.frustumCulled = false; this.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    this.p = []; for (let i = 0; i < n; i++) { const a = this.rn() * TAU, q = Math.sqrt(this.rn()); this.p.push({ p: V3(center.x + Math.cos(a) * q * r, center.y + (this.rn() - .5) * h, center.z + Math.sin(a) * q * r), v: V3(this.rn() - .5, 0, this.rn() - .5).normalize().multiplyScalar(speed), o: V3((this.rn() - .5) * r * .9, (this.rn() - .5) * h, (this.rn() - .5) * r * .9), s: scale * (1 + (this.rn() - .5) * 2 * vary), k: this.rn() }); }
    this.lead = center.clone(); this.t = this.rn() * 100; this.m = new THREE.Matrix4(); this.q = new THREE.Quaternion(); this.e = new THREE.Euler(0, 0, 0, 'YXZ');
  }
  update(dt, t, P) {
    this.t += dt; const T = this.t * this.sp / this.r, L = this.lead;
    L.set(this.c.x + Math.sin(T * .62) * this.r * (this.ring ? 1 : .75), this.c.y + Math.sin(T * .41 + 1) * this.hh * .35, this.c.z + Math.cos(T * (this.ring ? .62 : .47)) * this.r * (this.ring ? 1 : .75));
    const dd = Math.min(dt, .05);
    for (let i = 0; i < this.n; i++) {
      const f = this.p[i]; _a.copy(L).add(f.o).sub(f.p); const l = _a.length() || 1; _a.multiplyScalar(Math.min(1, l / 2) * this.sp * 1.7 / l);
      _a.y += Math.sin(this.t * .7 + i) * .15 * this.sp; _a.x += Math.sin(this.t * .9 + i * 2.1) * .3 * this.sp; _a.z += Math.cos(this.t * .8 + i * 1.7) * .3 * this.sp;
      _b.copy(f.p).sub(P); const d = _b.length(); if (d < this.avoid) _a.addScaledVector(_b, (this.avoid - d) * 5 * this.sp / Math.max(d, .1));
      f.v.lerp(_a, 1 - Math.exp(-1.6 * dd)); const s = f.v.length(), mn = this.sp * .35; if (s < mn) f.v.multiplyScalar(mn / Math.max(s, 1e-3)); f.p.addScaledVector(f.v, dd);
      const yaw = Math.atan2(f.v.x, f.v.z), pit = Math.atan2(f.v.y, Math.hypot(f.v.x, f.v.z)); const dy = angDiff(f.y ?? yaw, yaw); f.y = (f.y ?? yaw) + dy * Math.min(1, dd * 6); f.b = damp(f.b || 0, clamp(-dy * 2, -.9, .9) * this.bank, 3, dd);
      this.e.set(-pit * .7, f.y, f.b); this.q.setFromEuler(this.e); _c.setScalar(f.s); this.m.compose(f.p, this.q, _c); this.mesh.setMatrixAt(i, this.m);
    }
    this.mesh.instanceMatrix.needsUpdate = true;
  }
}
