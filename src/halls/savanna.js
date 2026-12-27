import * as THREE from 'three';
import { ss, fbm, noise, lerp, clamp, M, V3 } from '../core/util.js';
import { spireGeo, surfMat } from '../world/flora.js';

const pond = (x, z) => Math.hypot((x - 13) / 1.25, z + 6);
const height = (x, z) => {
  const r = Math.hypot(x, z); let y = fbm(x * .03, z * .03, 3) * .9 + fbm(x * .11, z * .11, 2) * .12;
  y += ss(40, 95, r) * (3 + fbm(x * .02 + 5, z * .02, 3) * 9);
  y = lerp(-1.1, y, ss(3.5, 9.5, pond(x, z))); y += Math.exp(-(((x + 17) / 7) ** 2 + ((z + 15) / 6) ** 2)) * 2.6; return y;
};
export default {
  id: 'savanna',
  seed: 11, R: 38, height,
  paths: [{ w: 1.3, pts: [[0, 36], [2, 27], [-6, 18], [-19, 12], [-26, -2], [-20, -24], [-4, -29], [12, -24], [25, -14], [28, 2], [20, 14], [8, 19]] }],
  sun: { dir: [-.55, .42, -.45], col: '#ffd9a0', i: 4.0 }, amb: { sky: '#c9d6ea', gr: '#a07c48', i: 1.55 },
  sky: { top: '#3a72b8', mid: '#9cc0dc', hor: '#f4dcb4', bot: '#cfa870', cloud: .46, cloudScale: .9, cloudSharp: .3, cloudB: '#b7a79c', sunI: 9, halo: 1.2, ridge: [.05, .012, 0, 0], ridgeC: '#a79a90', ridgeC2: '#8d8478' },
  fog: { d: .0052, h: .05, col: '#e8cfa6', sun: '#ffdca0', max: .85 }, wind: [.8, .5, .5, 1], exposure: .70, look: { bloom: .55, shafts: .22, sat: 1.08 }, ground_: 'grass',
  ground: {
    layers: [{ t: 'grass_dry', size: 2.6 }, { t: 'dirt', size: 3.2, tint: '#ffdcb4' }, { t: 'clay', size: 2.6 }, { t: 'mud', size: 3 }],
    w: (x, z, y, sl, h) => { const p = h.pathD(x, z), d = pond(x, z), n = fbm(x * .12, z * .12, 3); const path = 1 - ss(-.4, .9, p + n * .8); return [1 - path, path * .9 + ss(.15, .45, n) * .7, ss(11, 7.5, d) * ss(5.0, 7.5, d) * 1.6, ss(6.8, 5.2, d) * 3]; },
  },
  sound: { wind: .30, loop: [['crickets', .3]], life: [['hadada', .5], ['hornbill', .5], ['redcuckoo', .5], ['guinea', .4], ['oriole_af', .5], ['lion', .12], ['elephant', .1], ['hippo', .1]], every: 6, bed: 'savanna' }, voice: 1,
  async build(h) {
    h.wetLimit = -.75;
    await Promise.all([
      h.trees('acacia', { n: 13, r0: 9, far: 46, min: 6, pad: 2.2, scale: [.85, 1.25], test: (x, z) => pond(x, z) > 11 }),
      h.trees('baobab', { at: [[-27, 9], [16, -33]], far: 5, variants: 1, trunkK: .9 }),
      h.grass('tallgrass', { n: 5200, r1: 46, w: 1.0, h: .95, pad: .3, test: (x, z) => pond(x, z) > 8.5 && noise(x * .13 + 3, z * .13) > -.35, scale: [.6, 1.25], poi: 'p_tallgrass' }),
      h.grass('reed', { n: 170, r1: 60, w: .8, h: 1.5, pad: -9, test: (x, z) => { const d = pond(x, z); return d > 5.6 && d < 7.4 && noise(x * .5, z * .5) > .05; }, dens: false }),
      h.greens('shrub2', { n: 14, r0: 8, r1: 44, min: 4, pad: .6, scale: [.7, 1.15], tint: new THREE.Color(1.6, 1.4, 1), test: (x, z) => pond(x, z) > 9 }), h.phs('trunk2', { at: [[7.4, 13.6, 1.25, .6], [-22, 14, 1.4, 2.4]], solid: .35, tint: '#ffe8cc' }),
      h.bushes('sage', { n: 12, size: 1.0, far: 30, test: (x, z) => pond(x, z) > 10, color: '#d8d4a0' }),
      h.rocks('rock_red', { n: 12, size: [.25, .8], color: '#e8d0b0', test: (x, z) => pond(x, z) > 8 }),
      h.rocks('rock_red', { at: [[-17, -15, 3.4], [-20.5, -13, 2.2], [-14.6, -17.2, 1.9], [-15, -12.6, 1.3], [-22, -17, 1.6]], opt: { sy: .62, det: 4, rough: .42, uv: .8 }, color: '#dcc4a4', sink: .3 }),
      h.herd('zebra', { n: 6, at: [4, 6], r: 9, graze: .6 }), h.herd('wildebeest', { n: 5, at: [-9, 2], r: 8, graze: .65 }),
      h.herd('elephant', { n: 3, at: [16, -17], r: 7, graze: .5, young: 1, scale: [.95, 1.05], voice: 1 }),
      h.animal('giraffe', { at: [-4, -17], mode: 'roam', r: 8 }), h.animal('giraffe', { at: [1, -20], mode: 'roam', r: 8, scale: .88 }),
      h.animal('lion', { at: [-17, -14.6], yaw: .8, lie: 1, rest: 1, on: 1, voice: 1 }), h.animal('lioness', { at: [-12, -9], mode: 'roam', r: 4, rest: .5 }), h.animal('lioness', { at: [-20, -8.5], lie: 1, rest: .9 }),
      h.animal('cheetah', { at: [-24, -20], sits: .6, sit: 1 }), h.animal('rhino', { at: [25, 18], mode: 'roam', r: 6, graze: .6 }),
      h.animal('hippo', { at: [13, -4], y: -1.05, yaw: 2.2 }), h.animal('hippo', { at: [16.4, -7], y: -1.18, yaw: -.6, scale: .92 }), h.animal('crocodile', { at: [6.9, -11.2], yaw: -.5, look: .4 }),
      h.herd('ostrich', { n: 3, at: [-22, 22], r: 7, graze: .4 }), h.herd('meerkat', { n: 5, at: [7, 26], r: 1.7, mode: 'idle', scale: [1.05, 1.25] }),
      h.animal('vulture', { at: [-15.6, -17.4], on: 1 }), h.animal('vulture', { at: [-21.5, 23.5] }),
      h.herd('flamingo', { n: 7, at: [13, -.6], r: 2.2, mode: 'idle', graze: .7 }),
      (async () => { const t = await h.tex('dirt'); const m = surfMat(t, { color: '#ffd0a0' }); for (const [x, z, s] of [[-31, -8, 1.0], [22, 27, 1.2], [6, -33, .8]]) { h.scatter(spireGeo(x + 40, { h: 2.8, r: .62, seg: 16, rows: 20, pow: .75, rough: .75, tip: .10, base: 1.7 }), m, [[x, z, s]], { solid: .8, poi: 'geo_termite', ph: 2.6 }); } })(),
    ]);
    h.water(-.42, { shallow: '#8a7a50', deep: '#3a4a38', clarity: 1.6, wave: .5, foam: .25, R: 16, cx: 13, cz: -6 });
    h.flock(12, [0, 34, 0], 42, 5, { size: 1.1, speed: 6, rate: 2.2 }); h.fx('dust'); h.butterflies(['white', 'yellow'], 10, [6, 14], 14, { id: 'butterfly_mead' });
    h.seed(-19.4, -18.6);
  },
};
