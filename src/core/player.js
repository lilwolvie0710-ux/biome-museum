import * as THREE from 'three';
import { V3, clamp, damp, lerp } from './util.js';
/** Посетитель: ходьба, прыжок, плавание, покачивание камеры. */
export class Player {
  constructor(cam) { this.cam = cam; this.pos = V3(); this.vel = V3(); this.yaw = 0; this.pitch = 0; this.eye = 1.66; this.gy = 0; this.vy = 0; this.on = true; this.bob = 0; this.step = 0; this.fov = 68; this.fk = 1; this.speed = 0; this.swim = false; this.focus = null; this.fz = 0; this.lean = 0; this.land = 0; }
  set(x, y, z, yaw = 0, pitch = 0) { this.pos.set(x, y, z); this.yaw = yaw; this.pitch = pitch; this.vel.set(0, 0, 0); this.vy = 0; this.gy = y; this.focus = null; this.fz = 0; }
  look(dx, dy) { const k = .0021 / this.fk; this.yaw -= dx * k; this.pitch = clamp(this.pitch - dy * k, -1.45, 1.45); }
  update(dt, m, world) {
    const s = Math.sin(this.yaw), c = Math.cos(this.yaw), sp = (this.swim ? 3.0 : 3.1) * (m.run ? 2.05 : 1); let wx = (m.x * c + m.y * s) * sp, wz = (-m.x * s + m.y * c) * sp, wy = 0;
    if (this.swim) { const cp = Math.cos(this.pitch); wx = (m.x * c + m.y * s * cp) * sp; wz = (-m.x * s + m.y * c * cp) * sp; wy = (-m.y * Math.sin(this.pitch) + (m.up - m.down) * .8) * sp; }
    const a = this.swim ? 2.2 : this.on ? 11 : 2.5; this.vel.x = damp(this.vel.x, wx, a, dt); this.vel.z = damp(this.vel.z, wz, a, dt);
    const n = Math.max(1, Math.ceil(Math.hypot(this.vel.x, this.vel.z) * dt / .2)), h = dt / n; for (let i = 0; i < n; i++) { this.pos.x += this.vel.x * h; this.pos.z += this.vel.z * h; world.collide(this.pos, .3); }
    const g = world.h(this.pos.x, this.pos.z, this.pos.y);
    if (this.swim) { this.vy = damp(this.vy, wy, 2.2, dt); this.pos.y += this.vy * dt; const lo = g + .02, hi = world.def?.swimTop ?? 9; if (this.pos.y < lo) { this.pos.y = lo; this.vy = Math.max(0, this.vy); } if (this.pos.y > hi) { this.pos.y = hi; this.vy = Math.min(0, this.vy); } this.on = this.pos.y - lo < .05; }
    else {
      const G = world.def?.gravity ?? 16; if (this.on) { if (m.up) { this.vy = world.def?.jump ?? 5.4; this.on = false; this.pos.y += .02; } else { const d = g - this.pos.y; if (d > -.5) this.pos.y = damp(this.pos.y, g, d > 0 ? 16 : 22, dt); else { this.on = false; this.vy = 0; } } }
      if (!this.on) { this.vy -= G * dt; this.pos.y += this.vy * dt; if (this.pos.y <= g && this.vy <= 0) { this.pos.y = g; this.on = true; this.land = Math.min(.16, -this.vy * .018); this.vy = 0; } }
    }
    const v = this.speed = Math.hypot(this.vel.x, this.vel.z); if (this.on && !this.swim) { const o = this.step; this.step += v * dt / (m.run ? 1.15 : .82); if (Math.floor(o) !== Math.floor(this.step)) this.onStep?.(m.run); }
    this.land = damp(this.land, 0, 8, dt); this.bob = damp(this.bob, this.on ? clamp(v / 4) : 0, 8, dt); this.lean = damp(this.lean, -m.x * clamp(v / 3) * .008, 6, dt);
  }
  camera(dt, t, reduced) {
    const b = reduced ? 0 : this.bob, p = this.step * Math.PI, sw = this.swim ? Math.sin(t * .9) * .04 : 0; const c = this.cam; c.position.set(this.pos.x + Math.cos(this.yaw) * Math.sin(p) * .022 * b, this.pos.y + this.eye - Math.abs(Math.cos(p)) * .045 * b + sw - this.land, this.pos.z - Math.sin(this.yaw) * Math.sin(p) * .022 * b); c.rotation.set(this.pitch, this.yaw, reduced ? 0 : this.lean + (this.swim ? Math.sin(t * .6) * .008 : 0), 'YXZ');
    if (this.focus || this.fz > .01) { // плавный наезд на рассматриваемый объект
      this.fz = damp(this.fz, this.focus ? 1 : 0, 5, dt); if (this.focus) { this.ft = this.ft || V3(); this.ft.copy(this.focus()); const d = this.ft.clone().sub(c.position), y = Math.atan2(-d.x, -d.z), pt = Math.atan2(d.y, Math.hypot(d.x, d.z)); let dy = (y + (this.foff || 0) - this.yaw) % (Math.PI * 2); if (dy > Math.PI) dy -= Math.PI * 2; if (dy < -Math.PI) dy += Math.PI * 2; this.yaw += dy * (1 - Math.exp(-4 * dt)); this.pitch = damp(this.pitch, clamp(pt + (this.poff || 0), -1.3, 1.3), 4, dt); }
    }
    this.fk = damp(this.fk, this.zoom || 1, 9, dt); const f = lerp(this.fov, this.fov * .74, this.fz) ; const ff = 2 * Math.atan(Math.tan(f * Math.PI / 360) / this.fk) * 180 / Math.PI; if (Math.abs(c.fov - ff) > .02) { c.fov = ff; c.updateProjectionMatrix(); }
  }
}
