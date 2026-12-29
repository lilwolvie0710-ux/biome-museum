import { THREE, Geo, V3, M, TAU, PI, C, props, ss, lerp, fbm, mover, plinth, glow, panel, ex, wallPts, rng } from './korpus.js';
import { unit, plates, flag, uzFlag, pishtaq, salute, girih } from './mil.js';
import { gate } from '../museum/portal.js';
import { HALL } from '../data/halls.js';
import { SP } from '../data/species.js';
// Военный плац: строй машин по обе стороны аллеи, самолёты на стоянке, впереди четыре ангара — двери в залы.
const PAV = [['armor', -.50], ['sky', -.168], ['fleet', .168], ['rockets', .50]], RP = 47, at = (a, r) => [Math.sin(a) * r, -Math.cos(a) * r];
const LEFT = ['t80uz', 't72uz', 'btr82uz', 'btr80uz', 'gvozdika', 'akatsiyauz', 'giatsint', 'uraganuz', 'pion'], RIGHT = ['qalqon', 'ejder', 'matvuz', 'btrd', 'bmd1uz', 'nona', 'd30uz', 'bat2', 'imr2'], Z = i => 34 - i * 6.4;
const pave = (x, z) => { const r = Math.hypot(x, z); return Math.max(Math.abs(x) - 49, r - 56) + (z > 46 ? Math.max(0, Math.abs(x) - 9) * .6 : 0); };
const height = (x, z) => { const d = pave(x, z); return ss(0, .1, d) * .08 + ss(.5, 9, d) * (.25 + fbm(x * .06, z * .06, 3) * .5) + ss(60, 110, Math.hypot(x, z)) * 5; };
export default {
  id: 'army', seed: 1992, R: 56, height, step: (x, z) => pave(x, z) < 0 ? 'stone' : 'grass', spawn: [0, 46, 0], gate: { id: 'plaza', label: 'На площадь', out: 'Выход на площадь', x: 0, z: 51.2, tex: 'brick', color: '#f0dcb8' }, sign: { x: 3.4, z: 43.5 },
  from: Object.fromEntries(PAV.map(([id, a]) => [id, [...at(a, 42), PI - a, 0]])), paths: [],
  sun: { dir: [-.46, .56, .52], col: '#ffe8c4', i: 3.5 }, amb: { sky: '#bcd4f0', gr: '#a08c6c', i: 1.35 }, sky: { top: '#2468c0', mid: '#80b4e8', hor: '#ecead8', cloud: .35, ridge: [.17, .075, .5, 0], ridgeC: '#8a9cb4', ridgeC2: '#a89878' }, envGround: '#a09078',
  fog: { d: .0028, h: .03, col: '#dcdccc' }, wind: [.8, .3, .3, .7], exposure: .90, look: { bloom: .5 },
  ground: { layers: [{ t: 'asphalt', size: 5, tint: '#ffffff' }, { t: 'grass_dry', size: 3, tint: '#c8b888' }, { t: 'plaster', size: 7, tint: '#a8a08e' }, { t: 'tiles', size: 3, tint: '#dccfb4' }], w: (x, z) => { const d = pave(x, z), al = Math.abs(x) < 6.5 && z < 48 && z > -42 ? 1 : 0, ap = Math.abs(x) > 24 ? 1 : 0, k = ss(-.6, .6, d), p = 2 - 2 * k; return [!al && !ap ? p : 0, k * 2, ap ? p : 0, al ? p : 0]; } },
  sound: { wind: .22, birds: .2, life: [['skylark', .3], ['jet', .10], ['helicopter', .12]], every: 14, bed: 'warm', reverb: .2 }, voice: 1,
  async build(h) {
    const jobs = []; const U = (...a) => jobs.push(unit(h, ...a));
    LEFT.forEach((id, i) => U(id, -14.5, Z(i), PI / 2)); RIGHT.forEach((id, i) => U(id, 14.5, Z(i), -PI / 2));
    U('mi35uz', -35, 34, PI / 2, { col: 'plane' }); U('su25uz', -34, 16.5, PI / 2, { col: 'plane' }); U('mig29uz', -34.5, 2.5, PI / 2, { col: 'plane' }); U('su17uz', -35, -10.5, PI / 2, { col: 'plane' }); U('l39uz', -33, -23, PI / 2, { col: 'plane' });
    U('c295', 38, 24, -PI / 2, { col: 'plane' }); U('an26uz', 38, -7, -PI / 2, { col: 'plane' }); U('h215uz', 33, -24.5, -PI / 2, { col: 'plane' }); U('mushshak', 33, -31.5, -PI / 2, { col: 'plane' }); U('tucanouz', -32.5, -34.5, PI / 2, { col: 'plane' });
    { // «соколы» на постаментах у входа
      const G = new Geo(); for (const [id, x] of [['lochin', -9.4], ['lochind', 9.4]]) { plinth(G, x, 0, 41, 3.6, 2.6, 1.0, '#d8c8a4'); jobs.push(unit(h, id, x, 41, x < 0 ? .5 : -.5, { y: 1.0, col: 'none', sign: { x: x * .78, z: 42.6, yaw: 0, y: 0 } })); wallPts(h, x - 1.2, 41, x + 1.2, 41, 1.5); } props(h, G, { tex: await h.tex('marble'), rough: .6, id: 'pl' }); }
    // беспилотники кружат над плацем
    for (const [id, R0, y, v, p0] of [['anka', 34, 24, .13, 0], ['wingloong', 40, 30, -.11, 2]]) jobs.push(unit(h, id, 0, 0, 0, { y, col: 'none', sign: false, dyn: 1 }).then(u => { let a = p0; h.on(dt => { a += dt * v; const s = Math.sign(v), x = Math.sin(a) * R0, z = Math.cos(a) * R0 - 4; u.g.position.set(x, y + Math.sin(a * 3) * 1.5, z); u.g.rotation.set(s * .28, a + s * PI / 2 - PI / 2, 0, 'YXZ'); u.m.pos.set(x, y, z); }); u.m.range = 60; u.m.r = 6; }));
    await Promise.all(jobs); plates(h, SP);
    { // разметка: строевые линии и дорожка из плиток
      const G = new Geo(), W = '#ece8dc'; for (const s of [-1, 1]) { G.box(.18, .012, 62, M(s * 7.4, .012, 7), W); G.box(.14, .012, 62, M(s * 22.6, .012, 7), '#d8b040'); for (let i = 0; i <= 9; i++) G.box(9, .012, .10, M(s * 14.6, .012, Z(i) + 3.2), W); for (let i = 0; i < 5; i++) G.box(13, .012, .16, M(s * 35, .012, [25, 9.5, -4, -16.8, -29][i]), '#d8b040'); } props(h, G, { rough: .8, shadow: false }); }
    // флаги
    for (const [x, z, H, w] of [[0, -30, 16, 5.2], [-4.2, -29, 12, 3.4], [4.2, -29, 12, 3.4]]) flag(h, x, z, uzFlag, { H, w, phase: x, yaw: .5 });
    { // ангары — двери в залы
      const cor = await h.tex('corrugated'), G = new Geo(), K = new Geo(), B = new Geo(), TI = { armor: '#8a9a78', sky: '#8aa4b8', fleet: '#7f98a4', rockets: '#b49a78' };
      for (const [id, a] of PAV) {
        const [x, z] = at(a, RP + 3.2), T = m => M(x, 0, z, 0, -a, 0).multiply(m), w = 13.4, R = w / 2, c = TI[id], n = 20; const sh = new THREE.Shape(); sh.moveTo(-R, 0); for (let i = 0; i <= n; i++) { const b = PI - i / n * PI; sh.lineTo(Math.cos(b) * R, 1.6 + Math.sin(b) * R * .92); } sh.lineTo(R, 0); sh.lineTo(1.7, 0); sh.lineTo(1.7, 4.9); sh.lineTo(-1.7, 4.9); sh.lineTo(-1.7, 0); sh.closePath();
        G.add(new THREE.ExtrudeGeometry(sh, { depth: .3, bevelEnabled: false }).translate(0, 0, 2.6), T(M(0, 0, 0)), c, .5); const v = new THREE.CylinderGeometry(R, R, 10, 40, 1, true, -PI / 2, PI).rotateX(PI / 2); G.add(v, T(M(0, 1.6, -2.1, 0, 0, 0, 1, .92, 1)), c, .5); for (const s of [-1, 1]) G.box(.2, 1.6, 10, T(M(s * R, .8, -2.1)), c, .5);
        for (let k = 0; k < 4; k++) { const q = []; for (let i = 0; i <= 24; i++) { const b = PI - i / 24 * PI; q.push(V3(Math.cos(b) * (R + .06), 1.6 + Math.sin(b) * (R * .92 + .06), 0)); } K.tube(q, .12, '#5a625c', 8, .5); const last = K; void last; } B.box(3.4, 5, .1, T(M(0, 2.5, 2.2)), '#12100e'); for (const s of [-1, 1]) { K.box(.24, 5, .4, T(M(s * 1.82, 2.5, 2.98)), '#3a4240'); K.box(1.9, 4.7, .16, T(M(s * 3.0, 2.4, 3.02)), '#6a746c'); for (let i = 0; i < 5; i++) K.box(1.9, .07, .22, T(M(s * 3.0, .5 + i * .95, 3.02)), '#4a524c'); } K.box(8.2, .26, .5, T(M(0, 5.0, 3.0)), '#3a4240');
        panel(h, 6.8, .86, 1024, (g, X, Y) => { g.fillStyle = '#20302a'; g.fillRect(0, 0, X, Y); g.strokeStyle = '#d9b25c'; g.lineWidth = 6; g.strokeRect(9, 9, X - 18, Y - 18); g.fillStyle = '#f0d9a0'; g.font = "400 78px 'Old Standard', serif"; g.textAlign = 'center'; g.textBaseline = 'middle'; g.letterSpacing = '8px'; g.fillText(HALL[id].name.toUpperCase(), X / 2, Y / 2 + 6); }, T(M(0, 6.0, 2.98)));
        const [gx, gz] = at(a, RP); await gate(h, { id, x: gx, z: gz, y: .02, yaw: -a, label: HALL[id].name, out: HALL[id].name, tint: '#fff0d0', color: '#c8ccc4', tex: 'concrete2' }); h.exits.at(-1).pre = true; h.poi.at(-1).sub = 'Войти в зал'; for (const s of [-1, 1]) { const A = V3(s * 1.95, 0, 2.9).applyMatrix4(T(M(0, 0, 0))), E = V3(s * 6.9, 0, 2.9).applyMatrix4(T(M(0, 0, 0))); wallPts(h, A.x, A.z, E.x, E.z, .45); }
      }
      props(h, G, { tex: cor, rough: .7, id: 'hang', side: THREE.DoubleSide }); props(h, B, { rough: 1 }); }
    // портал при входе и стена с орнаментом
    await pishtaq(h, M(0, 0, 53.4, 0, PI, 0), { w: 14, H: 12, aw: 5.4, ah: 7.4, title: 'ВОЕННЫЙ КОРПУС' }); for (const s of [-1, 1]) wallPts(h, s * 2.2, 51.4, s * 8.6, 52.2, .8);
    { // салют
      const G = new Geo(), x = 0, z = -22; plinth(G, x, 0, z, 1.3, 1.0, 1.0, '#d8c8a4'); props(h, G, { tex: await h.tex('marble'), rough: .6, id: 'pl' }); const B = new Geo(); B.cyl(.17, .21, .10, M(x, 1.05, z), '#c83a2a', 28); B.cyl(.26, .28, .05, M(x, 1.02, z), '#c9a24c', 28); props(h, B, { rough: .35, metal: .3 }); h.circle(x, z, .8); const fire = salute(h, 6); let w = 0; h.on(dt => { w -= dt; });
      h.mark('salute', x, 1.0, z, .5, .5, { label: 'Праздничный салют', sub: 'Нажать кнопку', range: 4.5, act: g => { if (w > 0) return; w = 7; g.audio?.ui('click'); g.audio?.voice?.('salute', V3(0, 18, -40)); const r = h.r, L = []; for (let i = 0; i < 9; i++) L.push([.3 + i * .62 + r() * .2, (r() - .5) * 50, 24 + r() * 12, -46 + r() * 14]); fire(L); g.ui.toast('Салют!', 'Настоящий дают из пушек: холостой выстрел и ракета с огоньками', { icon: '' }); } }); }
    { // деревья и тени: чинары вдоль ограды
      const L = []; for (let i = 0; i < 26; i++) { const a = i / 26 * TAU; if (Math.abs(Math.sin(a)) < .22 || Math.cos(a) < -.72) continue; L.push([Math.sin(a) * 60, Math.cos(a) * 60, .9 + h.r() * .35]); } await h.trees('broad', { at: L, variants: 3, far: 30, farR: [66, 100] }); }
    { // клумбы и фонари вдоль аллеи
      const G = new Geo(), D = new Geo(), K = new Geo(), E = new Geo(), F = [[], [], []]; for (const s of [-1, 1]) for (let i = 0; i < 9; i++) { const x = s * 5.85, z = Z(i) + 3.2; for (const q of [-1, 1]) { G.box(.12, .26, 3.8, M(x + q * .52, .13, z), '#e0d4b8', .8); G.box(1.16, .26, .12, M(x, .13, z + q * 1.9), '#e0d4b8', .8); } D.box(.96, .16, 3.7, M(x, .08, z), '#4a3626'); for (let k = 0; k < 34; k++) F[(i + (k % 5 ? 0 : 1)) % 3].push([x + (h.r() - .5) * .8, z + (h.r() - .5) * 3.4]); wallPts(h, x, z - 1.7, x, z + 1.7, .55);
        if (i % 2) { K.cyl(.10, .14, .3, M(x, .3, z), '#2c3438', 16); K.cyl(.04, .06, 3.2, M(x, 1.7, z), '#2c3438', 12); K.box(.9, .05, .05, M(x, 3.2, z), '#2c3438'); for (const q of [-1, 1]) { K.lathe([[.03, .2], [.17, .06], [.17, 0], [0, 0]], M(x + q * .42, 3.0, z), '#2c3438', 18); E.sph(.11, M(x + q * .42, 2.95, z), '#fff0c8', 14, 10); } } }
      props(h, G, { tex: await h.tex('marble'), rough: .6, id: 'pl' }); props(h, D, { rough: 1 }); props(h, K, { rough: .5, metal: .5 }); h.add(new THREE.Mesh(E.build(), glow('#ffe8b0', 2))); for (const [k, c] of [[0, 'tulip'], [1, 'daisy'], [2, 'lupin']]) await h.grass(c, { at: F[k], w: .45, h: .6 }); }
    void girih; void mover; void glow; void lerp; void rng; void C;
  },
};
