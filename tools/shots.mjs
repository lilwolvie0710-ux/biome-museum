// Ракурсы для съёмки внутри игры (tools/gen.mjs).
/** Обложки залов: [глаз, цель, приближение, сколько шагов прожить перед съёмкой] или кадр рядом с животным (см. g.near в src/dev.js). */
export const COVER = {
  rainforest: [[12.2, 2.0, -3.7], [9.6, 1.65, -4.3]], savanna: [[7, 3, -18.7], [15.6, 2.4, -15.2]], desert: [[-11.9, 1.4, .4], [-7.3, 1.5, -5.1]], outback: [[-1.8, 1.0, 10.8], [-4.1, 1.1, 5.4]], swamp: [[12.9, 1.9, 7.7], [14.8, .7, 3.5]],
  steppe: [[19.7, 3.4, -10.2], [19.5, 2.5, -4.4]], forest: [[7.5, 2.1, -2], [3, 1.9, -4]], taiga: [[-3.9, 1.1, 4.7], [-1, 1.0, 1]], tundra: [[-.1, 1.9, -1.7], [-3.8, 1.7, .9]], mountains: [[8.6, 5.6, 9.3], [9.4, 5.9, 4]], polar: [[-29.5, 2, -10.8], [-21.5, 1.6, -12]],
  reef: [[-6, -2.6, 12], [-14, -3.0, 7]], ocean: { at: 'humpback', ang: 52, k: 1.1, up: -.1, sh: .16 }, abyss: { at: 'anglerfish', ang: 38, k: 2.1, up: .1, sh: .35 }, cave: [[0, 1.8, 25.6], [0, 2.5, 15.6]], iceage: [[-17.2, 2.2, 4.2], [-9, 2.4, -1.2]],
  cubes: [[-5, 4.2, 23], [-1, 4.4, 10]], pandora: [[8, 2.6, 16], [-2, 4.6, 0]], arrakis: [[-9, 3, 24], [-4, 4.4, 0]], jurassic: [[-1.2, 1.9, 33], [-.3, 3.5, 24]], mushroom: [[0, 2.0, 25], [0, 3, 14]], shire: [[-1, 2.9, 33], [-.4, 3.7, 20]], tatooine: [[16.7, 2.1, -9.4], [9.1, 2.9, -17.6]], darkwood: { at: 'red_deer', ang: 55, k: 1.6, up: .05, sh: .3 },
};
/** Портреты видов: { hall — зал, n — который по счёту, ang — ракурс, k — дальность, el — высота, cy — центр, y — ждать, пока всплывёт, exp — выдержка, fog — дымка, w, dy, fov, sim, clip, fx }. */
export const SHOT = {
  tapir: { el: .3 }, anaconda: { el: .6, k: 1.05, ang: 60 }, iguana: { el: .4, k: 1.05 }, crocodile: { el: .3 }, beaver: { el: .3 }, firefly: { fx: 1, exp: 1.4 }, p_tulip: { n: 3, k: 1.3 }, crane: { k: 1.35 }, badger: { el: .4 },
  narwhal: { y: -.3, el: .3 }, orca: { y: -.35, el: .3 }, geo_stalactite: { n: 3, exp: .6 }, olm: { exp: .35 }, gulper: { exp: 2.5 }, giant_squid: { exp: 2.6 }, p_berry: { k: 1.3 }, p_edelweiss: { cy: .3, k: .8 },
  fic_sheep: { k: 1.5, ang: 40 }, fic_pig: { k: 1.5, el: .55 }, fic_cow: { k: 1.5, el: .55 }, fic_worm: { k: 2.6 }, ikran: { k: .95, exp: 1.5, el: .25 }, direhorse: { exp: 1.4, el: .3 }, dragon: { k: .8 }, fic_sarlacc: { w: 2, el: .7, k: 1.3 }, fic_spider: { exp: 1.8 }, fic_plant: { sim: 45 },
};
