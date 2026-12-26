import { logs, hang, edge, ss, fbm, noise, lerp, V3, M, TAU, Geo, THREE, props, mossy, mushroomGeo, patch } from './kit.js';
const stream = (x, z) => Math.abs(x - 7 - Math.sin(z * .13) * 6 - Math.sin(z * .05 + 1) * 4);
const height = (x, z) => { const r = Math.hypot(x, z); let y = fbm(x * .045, z * .045, 3) * 1.5 + fbm(x * .16, z * .16, 2) * .22 + ss(32, 80, r) * (2 + fbm(x * .03, z * .03, 2) * 6); return lerp(-.95, y * ss(0, 14, stream(x, z)) + .12, ss(1.2, 4.6, stream(x, z))); };
export default {
  id: 'rainforest', seed: 21, R: 34, height, step: 'grass',
  paths: [{ w: 1.0, pts: [[0, 31], [-3, 22], [-12, 16], [-20, 6], [-19, -8], [-10, -18], [-3, -10], [-5, 2], [-1, 12]] }, { w: .9, closed: false, pts: [[-3, -10], [4, -13], [14, -14], [22, -6], [23, 6], [16, 16], [5, 20], [-2, 23]] }],
  sun: { dir: [.35, .86, -.32], col: '#fff0c4', i: 3.5 }, amb: { sky: '#a8d0a0', gr: '#4a5a2c', i: 1.75 }, shadowR: 30,
  sky: { top: '#6aa8c8', mid: '#a8ccc0', hor: '#b8d0a8', bot: '#3f5a34', cloud: .6, cloudSharp: .5, sunI: 7, halo: 1 }, envGround: '#28361a',
  fog: { d: .016, h: .03, col: '#a4bf98', sun: '#e8efb8', max: .9, sk: .9 }, wind: [.6, .7, .22, .8], exposure: .86, look: { bloom: .7, shafts: .35, sat: 1.12, vig: .4 },
  ground: { layers: [{ t: 'jungle', size: 2.6 }, { t: 'mud', size: 2.4, tint: '#d8c0a0' }, { t: 'moss', size: 2.2 }, { t: 'gravel', size: 2 }], w: (x, z, y, sl, h) => { const p = h.pathD(x, z), s = stream(x, z), n = fbm(x * .15, z * .15, 3); return [1, (1 - ss(-.4, .7, p + n)) * 1.6 + ss(4.4, 2.6, s) * 1.4, ss(.05, .4, n) * .9 + ss(.12, .3, sl) * .5, ss(2.2, 1, s) * 3]; } },
  sound: { leaves: .4, insects: .6, cicada: .35, birds: 1.1, birdSet: ['parrot', 'whistle', 'bellbird', 'warble', 'trill', 'pygmy'], stream: .28, frogs: .5, drip: .2, bed: 'forest', reverb: .3 },
  async build(h) {
    const off = (x, z) => stream(x, z) > 4.6; h.wetLimit = -.3;
    await h.trees('kapok', { at: [[-8, 7], [11, 5], [-24, -14], [3, -24], [24, 19]], scale: [.9, 1.05], trunkK: 1.5, far: 12, farR: [37, 60] });
    await Promise.all([
      h.trees('jungle', { n: 22, r0: 7, far: 60, farR: [35, 66], min: 4, pad: 1.4, test: off, scale: [.75, 1.2] }), h.trees('treefern', { n: 14, r0: 5, min: 3, pad: .9, test: off, scale: [.7, 1.15], far: 12 }), h.trees('palm', { n: 7, r0: 8, min: 4, test: off, scale: [.5, .8], far: 10 }),
      h.trees('banana', { n: 11, r0: 5, min: 2.6, pad: .8, test: off, scale: [.7, 1.1] }), h.trees('monstera', { n: 26, r0: 4, min: 1.6, pad: .45, scale: [.8, 1.5], test: off }), h.trees('taro', { n: 34, r0: 3, min: 1.2, pad: .35, scale: [.7, 1.3], poi: false }), h.trees('fern', { n: 170, r0: 3, min: .8, pad: .15, scale: [.7, 1.4], test: off }), h.trees('bigfern', { n: 30, r0: 6, r1: 44, min: 2, pad: .8, test: off, scale: [.8, 1.3], poi: false }),
      h.grass('heliconia', { n: 46, w: .8, h: 1.5, pad: .5, test: off, dens: false, poi: 'p_heliconia' }), h.grass('orchid', { n: 70, w: .45, h: .55, pad: .15, test: off, dens: false, poi: 'p_orchid' }), h.grass('greengrass', { n: 3600, w: .7, h: .38, pad: .0, r1: 40, scale: [.5, 1.2] }),
      h.rocks('rock_dark', { n: 26, size: [.25, .9], test: (x, z) => stream(x, z) < 5 && stream(x, z) > 1.5, color: '#a8b0a0' }), h.bushes('jungle', { n: 20, size: 1.2, far: 40, test: off, color: '#c0d8b0' }),
    ]);
    h.water(-.36, { shallow: '#7a8a58', deep: '#20382c', clarity: 1.1, wave: .8, speed: 1.6, foam: .5, R: 44 });
    const T = await logs(h, [[-12, 3, 7, .42, 1.1], [9.5, -4, 11, .5, 1.9, .5], [-15, -14, 5, .34, .3], [19, 11, 6, .4, 2.4]], { moss: { amt: .62 } });
    const R = h.r, L = []; for (const [x, z, k, H] of h.placed) void [x, z, k, H]; for (let i = 0; i < 60; i++) { const a = R() * TAU, q = Math.sqrt(R()) * 33, x = Math.sin(a) * q, z = Math.cos(a) * q; if (h.pathD(x, z) < .4 && i % 3) continue; const L1 = R.range(5, 9), y = h.h(x, z) + R.range(7.5, 11.5); L.push([x, y, z, Math.min(L1, y - h.h(x, z) - .5), R.range(.7, 1.3)]); } await hang(h, 'liana', L, { sway: .5 });
    { const G = new Geo(); for (let i = 0; i < 5; i++) G.add(mushroomGeo(i, { h: .1, R: .07, cap: '#e8a03c', dots: false }), M(T[0].at(.2 + i * .1).x + (R() - .5) * .3, T[0].at(.2 + i * .1).y - .02, T[0].at(.2 + i * .1).z, 0, 0, 0, 1 + R())); props(h, G, { rough: .6 }); }
    const p0 = T[0].at(.62), p2 = T[1].at(.55);
    await Promise.all([
      h.animal('jaguar', { at: [p2.x, p2.z], y: p2.y - .02, yaw: T[1].yaw, lie: 1, rest: 1, look: 1.4, voice: 1, solid: false }), h.animal('gorilla', { at: [-13, 11.5], yaw: 2.4, voice: 1, scale: 1.05 }), h.animal('gorilla', { at: [-16, 9], yaw: 1.6, scale: .8 }), h.animal('gorilla', { at: [-14.6, 13.4], yaw: 2.9, scale: .5 }),
      h.herd('capybara', { n: 5, at: [3.5, -2], r: 3, graze: .6, young: 1 }), h.animal('tapir', { at: [15, 12], mode: 'roam', r: 4, graze: .5 }), h.animal('anaconda', { at: [1.5, 14.6], yaw: 2, look: .5 }), h.animal('iguana', { at: [p0.x, p0.z], y: p0.y, yaw: T[0].yaw, scale: .8 }),
      ...[[-5.2, 3.6, .3], [-1.8, 9, 2], [-17, -3.2, 4], [18, -9, 1]].map(([x, z, y]) => h.animal('frog_blue', { at: [x, z], yaw: y, scale: .55, mode: 'roam', r: .8 })), h.animal('frog_green', { at: [T[2].at(.5).x, T[2].at(.5).z], y: T[2].at(.5).y, yaw: 1, scale: .6 }), h.animal('spider', { at: [T[3].at(.4).x, T[3].at(.4).z], y: T[3].at(.4).y, scale: .22, yaw: 2 }),
      h.animal('macaw_fly', { mode: 'path', curve: h.ringPath(15, 9, { vy: 1.6 }), speed: 5.5, wave: .6 }), h.animal('macaw_fly', { mode: 'path', curve: h.ringPath(12, 10.5, { vy: 1.4, dir: -1, cx: 3 }), speed: 5.2, wave: .6, u: .4 }),
      (async () => { const t = await h.tex('bark_smooth'), G = new Geo(), W = new THREE.Color(1, 1, 1); const br = (a, r0) => { G.tube(a.map(p => V3(...p)), a.map((_, i) => r0 * (1 - i / a.length * .5)), W, 9, .8); }; const g1 = h.h(-8, 7), g2 = h.h(11, 5); br([[-8, g1 + 3.4, 7], [-6, g1 + 3.5, 8.6], [-4, g1 + 3.35, 10.2], [-2.6, g1 + 3.6, 11.4]], .13); br([[11, g2 + 3.0, 5], [9.2, g2 + 2.9, 7], [7.6, g2 + 3.1, 9.4]], .11); br([[-8, g1 + 4.6, 7], [-10, g1 + 4.8, 5], [-11.6, g1 + 4.6, 3.2]], .11); const o = new THREE.Mesh(G.build(), mossy((await import('../world/flora.js')).surfMat(t, {}), { amt: .5 })); o.castShadow = true; h.add(o);
        const yw = Math.atan2(2, 1.6); await Promise.all([h.animal('sloth', { at: [-4.9, 9.45], y: g1 + 3.28, yaw: yw, solid: false }), h.animal('toucan', { at: [8.6, 7.8], y: g2 + 3.08, yaw: 1.2, solid: false }), h.animal('macaw', { at: [-10, 5], y: g1 + 4.9, yaw: 1.0, solid: false, voice: 1 }), h.animal('macaw', { at: [-9.4, 5.5], y: g1 + 4.86, yaw: .5, solid: false })]); })(),
    ]);
    // муравьи-листорезы: дорожка с листочками
    { const c = h.loop([[-6, 0, 24], [-8, 0, 21], [-10.5, 0, 20.2], [-13, 0, 21.4], [-11, 0, 23.4], [-8, 0, 24.6]]); const N = 14; for (let i = 0; i < N; i++) { const a = await h.animal('ant', { mode: 'path', curve: c, u: i / N, speed: .16, scale: .13, onGround: true, solid: false, info: i % 4 === 0 }); const lf = new THREE.Mesh(new THREE.CircleGeometry(.34, 7).rotateY(Math.PI / 2), h._lf ||= patch(new THREE.MeshLambertMaterial({ color: '#6fae3a', side: THREE.DoubleSide }), { id: 'alf', foliage: .8 })); lf.position.set(0, .62, .2); lf.rotation.z = .3; lf.scale.setScalar(1.1); a.model.add(lf); } }
    h.butterflies(['morpho'], 9, [0, 4], 18, { id: 'butterfly_morpho', size: .19, H: [.8, 3.2] }); h.butterflies(['red', 'swallow'], 8, [-8, -4], 14, { id: 'butterfly_mead', size: .13 }); h.fx('pollen', { a: .5 }); h.rays({ n: 26, r: 28, h: 17, col: '#f4ffc8', a: .13, w: [.4, 1.6] }); edge(h, { col: '#a8f0a0' }); h.seed(-23.5, -16.6);
  },
};
