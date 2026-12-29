import './ui/style.css';
import './core/lang.js';
import * as THREE from 'three';
import { Gfx, detectQuality, QUALITY, OFFLINE, LOWER } from './core/gfx.js';
import { Assets, BASE } from './core/assets.js';
import { Audio } from './core/audio.js';
import { Hall } from './world/hall.js';
import { Player } from './core/player.js';
import { Input } from './core/input.js';
import { U } from './core/mat.js';
import { UI, ACH, ALL, thumb, plural } from './ui/ui.js';
import { I } from './ui/icons.js';
import { SP } from './data/species.js';
import { MORE } from './halls/more.js';
import { VOICE, voiceNote } from './core/voices.js';
import { HALL, HALLS, WINGS } from './data/halls.js';
import { gate, lectern, climatogram } from './museum/portal.js';
import { V3, clamp, damp } from './core/util.js';
import PRE from './data/preload.json';

const Q = new URLSearchParams(location.search), DEV = Q.has('dev') || Q.has('hall');
const KEY = 'museum-of-biomes-1', blank = () => ({ seen: {}, seeds: {}, visited: {}, photos: [], ach: {}, flags: {}, quiz: 0, set: { vol: .8, mus: .5, sens: 1, fov: 68, bob: matchMedia('(prefers-reduced-motion: reduce)').matches ? 0 : 1, q: null } });
const load = () => { const b = blank(); try { const s = JSON.parse(localStorage.getItem(KEY)); if (s) { for (const k in b) if (s[k] !== undefined) b[k] = k === 'set' ? { ...b.set, ...s.set } : s[k]; } } catch { } return b; };

class Game {
  constructor() {
    this.save = load(); this.fresh = !Object.keys(this.save.visited).length; this.canvas = document.getElementById('c');
    try { this.gfx = new Gfx(this.canvas); } catch (e) { document.getElementById('ui').innerHTML = '<p class="empty" style="inset:0;margin:auto;height:max-content">Музею нужен WebGL 2, а этот браузер его не включил. Попробуйте свежий Chrome, Firefox, Edge или Safari.</p>'; throw e; }
    const q = Q.get('q') || this.save.set.q || this.save.set.aq || detectQuality(this.gfx.r); this.gfx.setQuality(QUALITY[q] ? q : 'mid'); this.assets = new Assets(this.gfx); this.audio = new Audio(p => this.assets.bytes(p)); this.input = new Input(this.canvas); if (this.input.touch) document.body.classList.add('touch');
    this.cam = new THREE.PerspectiveCamera(68, innerWidth / innerHeight, .07, 700); this.player = new Player(this.cam); this.player.eye0 = 1.66; this.gfx.onResize = (w, h) => { this.cam.aspect = w / h; this.cam.updateProjectionMatrix(); }; this.ui = new UI(this); this.halls = new Map(); this.world = null; this.state = 'boot'; this.t = 0; this.ro = V3(); this.rd = V3(); this.tgt = null; this.applySet();
    addEventListener('resize', () => this.gfx.resize()); this.bind(); this.player.onStep = r => this.audio.step(this.surf(), r);
    document.addEventListener('visibilitychange', () => { if (this.audio.c) document.hidden ? this.audio.c.suspend() : this.audio.c.resume(); });
  }
  store() { try { localStorage.setItem(KEY, JSON.stringify(this.save)); } catch { while (this.save.photos.length > 4) { this.save.photos.pop(); try { localStorage.setItem(KEY, JSON.stringify(this.save)); return; } catch { } } } }
  applySet() { const s = this.save.set; this.audio.setVol(s.vol); this.audio.setMus(s.mus); this.input.sens = s.sens; this.player.fov = innerWidth < innerHeight ? Math.min(100, s.fov + 14) : s.fov; }
  setQuality(k, auto) { if (auto) this.save.set.aq = k; else { this.save.set.q = k; delete this.save.set.aq; } this.store(); this.gfx.setQuality(k); for (const [id, h] of this.halls) if (h !== this.world) { h.dispose(); this.assets.free([...h.keys].filter(k => !this.world?.keys.has(k))); this.halls.delete(id); } if (this.world) { const h = this.world; h.q = this.gfx.q; h.sun?.shadow.map?.dispose(); if (h.sun) { h.sun.shadow.map = null; h.sun.shadow.mapSize.set(h.q.shadow, h.q.shadow); } this.gfx.forceShadow = true; } this.ui.toast(auto ? 'Упростили графику' : 'Графика: ' + QUALITY[k].name.toLowerCase(), auto ? 'Так музей пойдёт плавнее. Вернуть можно в настройках' : 'Новые залы откроются уже с ним', { icon: I.star }); }
  surf() { const p = this.player.pos, w = this.world; if (!w) return 'grass'; if (w.wat && p.y < w.wat.y - .03 && !w.def.swimTop) return 'water'; const s = w.def.step; return typeof s === 'function' ? s(p.x, p.z) : s || 'grass'; }
  // ------------------------------------------------------------- управление
  bind() {
    const h = this.input.h; h.key = c => { if (c === 'Escape') { if (this.state !== 'play') this.act('back'); else if (!this.input.locked) this.act('menu'); return; } const m = { KeyE: 'use', Enter: 'use', KeyQ: 'voice', KeyF: 'photo', KeyJ: 'journal', KeyM: 'map', KeyP: 'menu', KeyH: 'menu' }[c]; if (this.state === 'play') this.world?.def.key?.(c, this); if (m) { if ((c === 'Enter' || c === 'KeyE') && this.ui.open) return; this.act(m); } };
    h.click = b => { if (this.state === 'photo') { if (b === 0) this.shoot(); else this.act('photo'); } else if (this.state === 'play') { if (b === 0) this.act('use'); else if (b === 2) this.act('photo'); } else if (this.state === 'info') this.act('use'); };
    h.lock = on => { if (!on && this.state === 'play' && !this.nolock) this.act('menu'); this.nolock = 0; }; h.stick = (...a) => this.ui.stick(...a);
    h.pinch = () => this.state === 'photo'; h.tap = (x, y) => { if (this.state === 'photo') return; if (this.state === 'info') { this.act('use'); return; } if (this.state !== 'play') return; const v = V3(x / innerWidth * 2 - 1, 1 - y / innerHeight * 2, .5).unproject(this.cam).sub(this.cam.position).normalize(); const p = this.pick(this.cam.position, v, 1.6); if (p) this.use(p); else this.world.def.use?.(this, this.world, v); };
  }
  act(a) {
    const s = this.state; if (s === 'trans' || s === 'boot' || s === 'title') return;
    if (a === 'use') { if (s === 'info') this.closeInfo(); else if (s === 'play') { if (this.tgt) this.use(this.tgt); else this.world.def.use?.(this, this.world); } }
    else if (a === 'voice') { const q = s === 'info' ? this.cur : this.tgt, an = q?.animal; if (!an && VOICE[q?.id]) this.audio.voice(q.id, q.pos, 1); if (an) { if (VOICE[an.name]) this.audio.voice(an.name, an.pos, an.scale, an); else if (s === 'play') this.ui.toast(SP[an.name]?.n || 'Тишина', 'Не подаёт голоса', { icon: I.paw }); } }
    else if (a === 'back') { if (this.ui.open) { this.ui.closeScr(); this.ui.hideInfo(); this.audio.ui('close'); this.resume(); } else if (s === 'info') this.closeInfo(); else if (s === 'photo') this.act('photo'); }
    else if (a === 'photo') { if (s === 'info') this.closeInfo(); if (this.ui.open) this.act('back'); const on = this.state !== 'photo'; this.state = on ? 'photo' : 'play'; this.ui.hud(!on); this.player.zoom = 1; this.ui.photoHud(on); if (on && this.input.touch) { this.ui.show(this.ui.bar, true); } }
    else if (['journal', 'map', 'menu'].includes(a)) { if (s === 'info') this.closeInfo(true); if (this.state === 'photo') this.act('photo'); if (this.ui.open && this.scr === a) { this.act('back'); return; } this.scr = a; this.nolock = 1; this.state = 'menu'; this.input.enabled = false; this.input.unlock(); this.ui.hud(false); this.ui[a](); }
  }
  resume() { this.state = 'play'; this.input.enabled = true; this.ui.hud(true); this.ui.counts(); this.nolock = 0; if (!this.input.touch) this.input.lock(); }
  // ------------------------------------------------------------- объекты
  pick(o, d, fat = 1) {
    let best = null, bt = 1e9; const w = this.world; for (const p of w.poi) {
      if (p.off) continue; p.track?.(); let cx = p.pos.x, cy = p.pos.y, cz = p.pos.z, x0, x1, y0, y1, z0, z1, yaw = 0, rng = p.range || 5; const a = p.animal; if (a) { const m = a.meta, s = a.scale; cx = a.pos.x; cy = a.pos.y; cz = a.pos.z; yaw = a.yaw; x0 = m.lo[0] * s; x1 = m.hi[0] * s; y0 = m.lo[1] * s; y1 = m.hi[1] * s; z0 = m.lo[2] * s; z1 = m.hi[2] * s; rng = 7 + Math.max(...m.s) * s * 3.2; if (a.obj.visible === false) continue; } else { x0 = z0 = -p.r; x1 = z1 = p.r; y0 = 0; y1 = p.h; if (p.track) rng = 9; }
      const X = o.x - cx, Y = o.y - cy, Z = o.z - cz, D = Math.hypot(X, Y, Z); if (D > rng + Math.max(x1, z1)) continue; const s = Math.sin(yaw), c = Math.cos(yaw), lx = X * c - Z * s, lz = X * s + Z * c, dx = d.x * c - d.z * s, dz = d.x * s + d.z * c, e = (.05 + D * .012) * fat; let t0 = 0, t1 = rng; const sl = (q, v, a0, a1) => { if (Math.abs(v) < 1e-6) { if (q < a0 || q > a1) t1 = -1; return; } let u = (a0 - q) / v, n = (a1 - q) / v; if (u > n) [u, n] = [n, u]; t0 = Math.max(t0, u); t1 = Math.min(t1, n); }; sl(lx, dx, x0 - e, x1 + e); sl(Y, d.y, y0 - e, y1 + e); sl(lz, dz, z0 - e, z1 + e); if (t0 > t1) continue; const pr = t0 + (p.plant ? 1.2 : 0) + (a || p.act ? 0 : .3); if (pr < bt) { let hid = false; if (w.def.height && t0 > 2) for (let i = 1; i < 8; i++) { const u = t0 * i / 8; if (o.y + d.y * u < w.h(o.x + d.x * u, o.z + d.z * u) - .12) { hid = true; break; } } if (!hid) { bt = pr; best = p; } }
    } return best;
  }
  prompt(p) { if (!p) return null; const s = SP[p.id]; if (p.act || p.label) return { key: p.id + p.label, n: p.label, s: p.sub || '' }; if (!s) return null; const f = !this.save.seen[p.id]; return { key: p.id + f, n: s.n, s: f ? (s.s === 'X' ? 'Новый экспонат' : 'Новый вид') : 'Рассмотреть', fresh: f }; }
  use(p) { if (p.act) { this.audio.ui('click'); p.act(this, p); return; } const s = SP[p.id]; if (!s) return; this.see(p.id); this.info({ sp: s, voice: VOICE[p.animal?.name || p.id] ? voiceNote(p.animal?.name || p.id) : null }, null, p); if (p.animal && /lion|tiger|wolf|elephant|mammoth|gorilla|penguin|seal|trex|raptor|macaw|kookaburra|frog/.test(p.animal.name) && Math.random() < .5) this.act('voice'); }
  see(id) { if (this.save.seen[id]) return; this.save.seen[id] = 1; this.store(); this.audio.ui('new'); this.ui.toast(SP[id].n, 'Новая запись в дневнике', { img: thumb(id) }); this.ui.counts(); this.checkAch(); }
  info(o, at, p) {
    this.cur = p || null; this.state = 'info'; this.ui.setPrompt(null); this.ui.showInfo(o); this.audio.ui('open'); const v = V3(); const W = innerWidth, H = innerHeight, tv = Math.tan(this.player.fov * .74 * Math.PI / 360), port = W <= 760 && H > W; this.player.foff = port ? 0 : -Math.atan(Math.min(1, 418 / W) * tv * W / H) * .8; this.player.poff = port ? -Math.atan(.56 * tv) : 0;
    this.player.focus = p ? () => { const a = p.animal; p.track?.(); if (a) { const s = a.scale, hz = a.kind && a.meta.hz ? a.meta.hz : a.meta.hi[2] * .6; return v.set(a.pos.x + Math.sin(a.yaw) * hz * s * .55, a.pos.y + (a.meta.lo[1] + a.meta.s[1] * (a.lie > .5 ? .35 : .62)) * s, a.pos.z + Math.cos(a.yaw) * hz * s * .55); } return v.copy(p.pos).setY(p.pos.y + Math.min(p.h * .6, 3)); } : at ? () => at : null; this.ip = this.player.pos.clone(); if (this.input.locked === false && !this.input.touch) return;
  }
  closeInfo(q) { if (this.state !== 'info') return; this.ui.hideInfo(); this.player.focus = null; this.player.foff = this.player.poff = 0; this.cur = null; this.state = 'play'; if (!q) this.audio.ui('close'); }
  checkAch() { for (const a of ACH) if (!this.save.ach[a.id] && a.t(this.save)) { this.save.ach[a.id] = 1; this.store(); setTimeout(() => { this.audio.ui('seed'); this.ui.toast(a.n, a.d, { gold: 1, icon: I[a.i] }); }, 1400); } }
  takeSeed(id) { this.save.seeds[id] = 1; this.store(); this.audio.ui('seed'); const n = Object.keys(this.save.seeds).length; this.ui.toast('Золотое семя', n < HALLS.length ? `${n} из ${HALLS.length}. Древо жизни в атриуме подросло` : 'Все семена найдены! Загляните к Древу жизни', { gold: 1, icon: I.seed }); this.ui.counts(); this.checkAch(); }
  // ------------------------------------------------------------- фото
  /** Главный герой кадра: крупнее, ближе к середине, мордой к нам и не за камнем. */
  frame() { const L = []; const c = this.cam, v = V3(), n = V3(); for (const p of this.world.poi) { if (p.act || p.label || !SP[p.id] || p.animal?.obj.visible === false) continue; p.track?.(); const a = p.animal, s = a ? Math.max(...a.meta.s) * a.scale : Math.max(p.h, p.r * 2); v.copy(a ? a.pos : p.pos); v.y += a ? (a.meta.lo[1] + a.meta.hi[1]) / 2 * a.scale : p.h / 2; const d = v.distanceTo(c.position); if (d > 60) continue; n.copy(v).project(c); if (n.z > 1 || Math.abs(n.x) > .8 || Math.abs(n.y) > .85) continue; const size = s / d / (2 * Math.tan(c.fov * Math.PI / 360)); const cen = 1 - Math.hypot(n.x, n.y) / 1.2; let face = .6; if (a) { const w = Math.atan2(c.position.x - a.pos.x, c.position.z - a.pos.z); face = .5 + .5 * Math.cos(w - a.yaw - a.ly); } const sc = clamp(1 - Math.abs(Math.log(Math.max(size, .01) / .62)) * .55) * .55 + cen * .2 + face * .25; const w = sc * (p.plant ? .55 : 1); if (size > .10) L.push({ p, w, sc, size, v: v.clone() }); }
    // виден ли: у зверя смотрим на голову и спину в нынешней позе, у растения — на середину и верхушку
    const pts = o => { const b = o.p.animal?.b, q = b ? ['head', 'spine', 'chest', 'mantle'].filter(n => b[n]?.isBone).slice(0, 2).map(n => V3().setFromMatrixPosition(b[n].matrixWorld)) : []; return q.length ? q : [o.v, V3(o.v.x, o.v.y + o.p.h * .42, o.v.z)]; };
    L.sort((p, q) => q.w - p.w); return L.find(o => pts(o).some(q => !this.world.blocked?.(c.position, q))) || null; }
  shoot() {
    if (this.state !== 'photo') return; const f = this.frame(); this.gfx.render(this.world.scene, this.cam, .001, this.t, this.world.sunDir); const W = 480, H = 300, cv = document.createElement('canvas'); cv.width = W; cv.height = H; const g = cv.getContext('2d'), s = this.canvas, r = Math.max(W / s.width, H / s.height) ; g.drawImage(s, (W - s.width * r) / 2, (H - s.height * r) / 2, s.width * r, s.height * r); this.ui.doFlash(); this.audio.ui('shot');
    const stars = f ? clamp(Math.round(f.sc * 6.2), 1, 5) : 1, ph = { id: f?.p.id, h: this.world.id, r: stars, src: cv.toDataURL('image/jpeg', .78) }; const L = this.save.photos, old = L.findIndex(x => x.id && x.id === ph.id); if (old >= 0 && L[old].r <= stars) L.splice(old, 1); if (old < 0 || L[old]?.id !== ph.id || L[old].r <= stars) L.unshift(ph); while (L.length > 24) L.pop(); this.store();
    this.ui.toast(f ? SP[f.p.id].n : 'Пейзаж', '★'.repeat(stars) + '☆'.repeat(5 - stars) + (stars >= 5 ? '  Идеальный кадр!' : f && f.size < .3 ? (this.input.touch ? '  Подойдите ближе или приблизьте двумя пальцами' : '  Подойдите ближе или приблизьте колесом') : ''), { img: ph.src }); if (f) { this.see(f.p.id); f.p.animal && (f.p.animal.lookT = 0); } this.checkAch();
  }
  // ------------------------------------------------------------- залы
  async make(id, tick) {
    if (id === 'museum') { const { Museum } = await import('./museum/museum.js'); const m = new Museum(this); await m.base(); await m.build(); return m; }
    const meta = HALL[id], def = (await meta.load()).default; Object.assign(def, { ...meta, load: undefined, build: def.build }); const h = new Hall(this, def); tick?.(); await h.base(); await def.build(h); if (MORE[id]) await MORE[id](h); h.settle();
    if (def.exit !== false) await gate(h, { label: 'В музей', yaw: Math.PI, ...(def.gate || {}) });
    if (!def.noSign) { const cg = meta.clim ? climatogram(meta.clim) : null; const sx = def.sign?.x ?? 2.35, sz = def.sign?.z ?? h.R - 8.7; await lectern(h, { x: sx, z: sz, yaw: def.sign?.yaw ?? -.5, title: meta.name, sub: meta.sub, text: [meta.text, meta.tip], canvas: cg, dl: meta.clim ? [['Климат', `${meta.temp}; ${meta.rain}`], ['График', meta.clim.at + (meta.clim.p ? ': красная линия — температура, столбики — осадки' : ': температура по месяцам')]] : [['Климат', `${meta.temp}; ${meta.rain}`]] }); }
    if (this.save.seeds[id]) h.seeds.forEach(s => { s.visible = false; }); return h;
  }
  /** Пока гость гулял, сайт обновили, и файлов старой версии больше нет: открываем новую. Дневник хранится в браузере и не пропадёт. */
  async renew(e) {
    if (!/dynamically imported|Importing a module|module script/i.test(e?.message || '')) return false; try { if (Date.now() - +(sessionStorage.fresh || 0) < 6e4 || !(await fetch(location.href, { cache: 'no-store' })).ok) return false; sessionStorage.fresh = Date.now(); } catch { return false; }
    this.store(); this.ui.toast('Музей обновился', 'Открываем новую версию', { icon: I.door }); setTimeout(() => location.reload(), 1600); return true;
  }
  async go(id, { map = false, first = false } = {}) {
    if (this.state === 'trans' || this.world?.id === id) return; const from = this.world?.id; if (this.state === 'info') this.closeInfo(true); this.state = 'trans'; this.tgt = null; this.ui.setPrompt(null); const meta = HALL[id] || { id: 'museum' }; this.audio.ui('door'); this.input.enabled = false; const t0 = performance.now(); if (!first) await this.ui.showTrans(meta); this.ui.hud(false);
    let h = this.halls.get(id); const A = this.assets, d0 = A.done, p0 = A.pending; const iv = setInterval(() => { const n = A.pending - p0; this.ui.prog(n ? .1 + .75 * (A.done - d0) / Math.max(n, 12) : .06); }, 120);
    try {
      if (!h) { h = await this.make(id); this.halls.set(id, h); this.ui.prog(.9); h.enter(); await this.gfx.r.compileAsync(h.scene, this.cam).catch(() => { }); } else h.enter();
    } catch (e) { console.error(e); clearInterval(iv); this.halls.delete(id); this.ui.hideTrans(); if (await this.renew(e)) return; this.ui.toast('Зал не открылся', 'Проверьте связь и попробуйте ещё раз', { icon: I.door }); if (this.world) this.world.enter(); this.state = 'play'; this.ui.hud(true); this.input.enabled = true; return; }
    clearInterval(iv); this.ui.prog(1); this.halls.delete(id); this.halls.set(id, h); for (const [k, o] of this.halls) { if (this.halls.size <= this.gfx.q.keep + 1) break; if (k !== id && k !== 'museum' && k !== from) { o.dispose(); const use = new Set(); for (const [z, y] of this.halls) if (z !== k) y.keys.forEach(x => use.add(x)); A.free([...o.keys].filter(x => !use.has(x))); this.halls.delete(k); } }
    this.world = h; const P = this.player, sp = h.spawn?.(from, map) || h.def.spawn || [0, h.R - 5.2, 0]; if (h.def.dive) h.def.swimTop = undefined; P.swim = !!h.def.swimTop; P.set(sp[0], sp[3] ?? h.h(sp[0], sp[1]), sp[1], sp[2] || 0, sp[4] || 0); P.eye = P.eye0; this.gfx.forceShadow = true; for (let i = 0; i < 3; i++) this.step(.02, true); this.audio.hall(h.def.sound || {}, id, [...h.animals.map(a => a.name), ...h.poi.filter(q => VOICE[q.id]).map(q => q.id)]);
    const wait = first || DEV ? 0 : id === 'museum' ? 300 : this.save.visited[id] ? 900 : 2600; await new Promise(r => setTimeout(r, Math.max(0, wait - (performance.now() - t0)))); this.ui.hideTrans(); if (first) return; this.resume(); if (id !== 'museum') { this.ui.setPlace(meta.name, meta.sub); if (!this.save.visited[id]) { this.save.visited[id] = 1; this.store(); this.checkAch(); } if (h.hint) setTimeout(() => { if (this.world === h) this.ui.toast(h.hint, '', { icon: I.star }); }, 3500); if (P.swim && !this.save.flags.swim) { this.save.flags.swim = 1; this.store(); this.ui.toast('Здесь можно плавать', this.input.touch ? 'Стрелки справа: вверх и вниз' : 'Пробел — вверх, C — вниз', { icon: I.wave }); } } else this.ui.setPlace('Атриум', 'Музей Земли имени Ёкубова');
  }
  /** Заранее тянем файлы зала, к порталу которого подошли. */
  prefetch(id) { if (OFFLINE || !PRE[id] || (this.pf ||= new Set()).has(id)) return; this.pf.add(id); HALL[id]?.load?.().catch(() => { }); for (const u of PRE[id]) fetch(BASE + u, { priority: 'low' }).then(r => r.blob()).catch(() => { }); }
  // ------------------------------------------------------------- кадр
  step(dt, dry) {
    const w = this.world, P = this.player; if (!w) return; this.t += dt; U.uTime.value = this.t; U.uPlayer.value.copy(P.pos); const inp = this.input, live = this.state === 'play' || this.state === 'photo'; const [mx, my] = inp.take(); if (live || this.state === 'info') P.look(mx, my); let mv = live || this.state === 'info' ? inp.move() : { x: 0, y: 0, up: 0, down: 0 };
    if (!P.swim) { const cr = live && mv.down ? 1 : 0; P.eye = damp(P.eye, P.eye0 - cr * .72, 9, dt); if (cr) mv = { ...mv, run: 0, x: mv.x * .5, y: mv.y * .5 }; this.crouch = cr; }
    if (this.state !== 'title') P.update(dt, mv, w); w.update(dt, this.t, P.pos); P.camera(dt, this.t, !this.save.set.bob); this.cam.updateMatrixWorld(); if (this.state === 'title') w.cine?.(this.cam, this.t); this.audio.listen(this.cam); if (dry) return;
    this.audio.tick(dt);
    if (this.state === 'photo') { if (inp.wheel) { P.zoom = clamp((P.zoom || 1) * 1.15 ** -inp.wheel, 1, 5); } this.fT = (this.fT || 0) - dt; if (this.fT < 0) { this.fT = .3; const f = this.frame(); if (f) { const a = f.p.animal; this.gfx.want = this.cam.position.distanceTo(V3(a ? a.pos.x : f.p.pos.x, a ? a.pos.y + a.top * .6 : f.p.pos.y + f.p.h * .5, a ? a.pos.z : f.p.pos.z)); } this.gfx.sub = !!f; this.ui.photoHud(true, f ? SP[f.p.id].n : null); } } inp.wheel = 0;
    if (this.state === 'play') { this.pT = (this.pT || 0) - dt; if (this.pT < 0) { this.pT = .09; this.cam.getWorldDirection(this.rd); this.tgt = this.pick(this.cam.position, this.rd); this.ui.setPrompt(this.prompt(this.tgt)); }
      for (const s of w.seeds) if (s.visible && s.position.distanceTo(V3(P.pos.x, P.pos.y + .8, P.pos.z)) < 1.35) { s.visible = false; this.takeSeed(w.id); }
      for (const e of w.exits) { const dx = P.pos.x - e.x, dz = P.pos.z - e.z, c = Math.cos(e.yaw), s = Math.sin(e.yaw), lx = dx * c - dz * s, lz = dx * s + dz * c, d = Math.hypot(dx, dz); if (e.pre && d < 9) this.prefetch(e.id); if (Math.abs(lx) < e.w / 2 && lz < (e.depth ?? .35) && lz > -1.2 && Math.abs(P.pos.y - (e.y ?? 0)) < 4) { this.go(e.id); return; } } }
    else if (this.state === 'info' && this.ip.distanceTo(P.pos) > (this.player.swim ? 3 : 1.8)) this.closeInfo();
    w.def.tick?.(this, w, dt, this.t);
  }
  /** Размытие фона включается в фоторежиме, когда в кадре есть герой. */
  bokeh(dt) { const G = this.gfx, on = this.state === 'photo' && G.sub; G.dof = damp(G.dof, on ? 1 : 0, 5, dt); if (G.want) G.focus = G.dof < .05 ? G.want : damp(G.focus, G.want, 6, dt); }
  loop(now) {
    requestAnimationFrame(n => this.loop(n)); if (this.halt) return; const ms = Math.min(100, now - (this.last || now)); this.last = now; if (!this.world || this.state === 'trans' && !this.render2) return; if (document.hidden) return; this.step(Math.min(.05, ms / 1000)); if (this.state === 'menu' && (this.sk = !this.sk)) return; this.bokeh(ms / 1000); this.world.pre?.(this.gfx, this.cam); this.gfx.render(this.world.scene, this.cam, ms / 1000, this.t, this.world.sunDir); if (this.state === 'play' && this.gfx.adapt(ms) && !this.save.set.q && !Q.get('q') && this.gfx.qk !== 'low') this.setQuality(LOWER[this.gfx.qk], true);
  }
  async boot() {
    await Promise.all(['400 30px "Old Standard"', 'italic 400 30px "Old Standard"', '700 30px "Old Standard"', '400 20px Golos', '600 20px Golos'].map(f => document.fonts.load(f, 'Музей Museum'))).catch(() => { });
    if (DEV) { const id = Q.get('hall') || 'museum'; this.state = 'play'; const [x, z] = (Q.get('pos') || '').split(',').map(Number); await this.go(id, { map: true }); this.halt = true; const P = this.player; if (Q.has('pos')) P.set(x, Q.has('y') ? +Q.get('y') : this.world.h(x, z, 2), z, 0, 0); if (Q.has('yaw')) P.yaw = +Q.get('yaw') * Math.PI / 180; if (Q.has('pitch')) P.pitch = +Q.get('pitch') * Math.PI / 180; const dev = await import('./dev.js'); dev.install(this, Q, { THREE, U, ALL, SP, plural }); return; }
    requestAnimationFrame(n => this.loop(n)); const t = this.ui.title(!this.fresh); this.state = 'boot'; const A = this.assets, iv = setInterval(() => this.ui.prog(Math.min(.95, A.pending ? A.done / Math.max(A.pending, 24) : .05)), 150); await this.go('museum', { first: true }); clearInterval(iv); this.state = 'title'; this.ui.ready(); const wipe = await t; if (wipe) { const st = this.save.set; this.save = blank(); this.save.set = st; this.store(); this.world.refresh?.(); } this.audio.start(); this.resume(); this.ui.setPlace('Атриум', 'Музей Земли имени Ёкубова'); this.world.welcome?.(this);
    if (this.save.set.q === null && this.gfx.qk === 'low' && !this.input.touch) this.ui.toast('Включено низкое качество', 'Поменять можно в меню, клавиша Esc', { icon: I.star });
  }
}
const g = window.__museum = new Game(); g.boot().catch(e => { console.error(e); }); export { WINGS };
