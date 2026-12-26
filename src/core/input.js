import { clamp } from './util.js';
/** Клавиатура + мышь + касания (левый стик — ходьба, правая половина — взгляд). */
export class Input {
  constructor(el) {
    this.el = el; this.k = {}; this.mx = 0; this.my = 0; this.joy = { x: 0, y: 0 }; this.touch = matchMedia('(pointer: coarse)').matches; this.enabled = false; this.h = {}; this.sens = 1; this.drag = null; this.look = null; this.stick = null; this.up = 0; this.wheel = 0;
    addEventListener('keydown', e => { if (e.target.closest?.('input,textarea')) return; if (['Space', 'ArrowUp', 'ArrowDown', 'Tab'].includes(e.code) && this.enabled) e.preventDefault(); if (e.repeat) return; this.k[e.code] = 1; this.h.key?.(e.code, e); });
    addEventListener('keyup', e => { this.k[e.code] = 0; }); addEventListener('blur', () => { this.k = {}; });
    document.addEventListener('mousemove', e => { if (document.pointerLockElement === el) { this.mx += e.movementX; this.my += e.movementY; } else if (this.drag) { this.mx += (e.clientX - this.drag.x) * 1.6; this.my += (e.clientY - this.drag.y) * 1.6; this.drag.m += Math.abs(e.clientX - this.drag.x) + Math.abs(e.clientY - this.drag.y); this.drag.x = e.clientX; this.drag.y = e.clientY; } });
    el.addEventListener('mousedown', e => { if (!this.enabled || this.touch) return; if (document.pointerLockElement === el) { this.h.click?.(e.button); return; } this.drag = { x: e.clientX, y: e.clientY, m: 0 }; if (e.button === 0) this.lock(); });
    addEventListener('mouseup', () => { this.drag = null; }); el.addEventListener('contextmenu', e => e.preventDefault());
    el.addEventListener('wheel', e => { this.wheel += Math.sign(e.deltaY); }, { passive: true });
    document.addEventListener('pointerlockchange', () => this.h.lock?.(document.pointerLockElement === el));
    const ts = e => { this.touch = true; document.body.classList.add('touch'); for (const t of e.changedTouches) { if (t.clientX < innerWidth * .42 && !this.stick) { this.stick = { id: t.identifier, x: t.clientX, y: t.clientY }; this.h.stick?.(t.clientX, t.clientY, 0, 0, 1); } else if (!this.look) this.look = { id: t.identifier, x: t.clientX, y: t.clientY, x0: t.clientX, y0: t.clientY, t: performance.now() }; } e.preventDefault(); };
    const tm = e => { for (const t of e.changedTouches) { if (this.stick?.id === t.identifier) { const dx = t.clientX - this.stick.x, dy = t.clientY - this.stick.y, l = Math.hypot(dx, dy), m = 52, k = l > m ? m / l : 1; this.joy.x = dx * k / m; this.joy.y = dy * k / m; this.h.stick?.(this.stick.x, this.stick.y, dx * k, dy * k, 1); } else if (this.look?.id === t.identifier) { this.mx += (t.clientX - this.look.x) * 2.4; this.my += (t.clientY - this.look.y) * 2.4; this.look.x = t.clientX; this.look.y = t.clientY; } } e.preventDefault(); };
    const te = e => { for (const t of e.changedTouches) { if (this.stick?.id === t.identifier) { this.stick = null; this.joy.x = this.joy.y = 0; this.h.stick?.(0, 0, 0, 0, 0); } else if (this.look?.id === t.identifier) { if (performance.now() - this.look.t < 260 && Math.hypot(t.clientX - this.look.x0, t.clientY - this.look.y0) < 12) this.h.tap?.(t.clientX, t.clientY); this.look = null; } } };
    el.addEventListener('touchstart', ts, { passive: false }); el.addEventListener('touchmove', tm, { passive: false }); el.addEventListener('touchend', te); el.addEventListener('touchcancel', te);
  }
  lock() { if (this.touch) return; try { const p = this.el.requestPointerLock?.({ unadjustedMovement: true }); p?.catch?.(() => { try { this.el.requestPointerLock()?.catch?.(() => { }); } catch { } }); } catch { } }
  unlock() { document.exitPointerLock?.(); }
  get locked() { return document.pointerLockElement === this.el; }
  move() { const k = this.k; let x = (k.KeyD || k.ArrowRight ? 1 : 0) - (k.KeyA || k.ArrowLeft ? 1 : 0) + this.joy.x, y = (k.KeyS || k.ArrowDown ? 1 : 0) - (k.KeyW || k.ArrowUp ? 1 : 0) + this.joy.y; const l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } return { x, y, run: k.ShiftLeft || k.ShiftRight || (this.joy.x || this.joy.y) && Math.hypot(this.joy.x, this.joy.y) > .97 && this.runTouch, up: (k.Space || this.up > 0) ? 1 : 0, down: k.KeyC || k.ControlLeft || this.up < 0 ? 1 : 0 }; }
  take() { const o = [this.mx * this.sens, this.my * this.sens]; this.mx = this.my = 0; return o; }
}
