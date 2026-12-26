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
  p_lily: { el: .95, k: 1 },  p_kapok: { k: 1.8 }, p_banana: { k: 2.6, cy: 1 }, p_treefern: { hall: 'rainforest', k: 2.6, cy: 1 }, tapir: { el: .3 }, anaconda: { el: .7, k: .9, ang: 100, exp: 1.5 }, gorilla: { exp: 1.5 }, iguana: { el: .4, k: 1.05, exp: 1.3 }, frog_blue: { n: 1 },
  oryx: { n: 2, k: 1.2 }, camel: { n: 3, k: 1.3 }, crocodile: { hall: 'savanna', el: .3 }, cockatoo: { k: 1.4 }, beaver: { el: .3, exp: 1.6 }, crab: { exp: 1.7 }, p_reed: { exp: 1.4 }, firefly: { hall: 'darkwood', view: [[4, 1.5, 8], [-3, 1.0, -6], 2.2] }, p_tulip: { n: 3, k: 1.3 }, crane: { hall: 'steppe', k: 1.35 },
  boar: { n: 0, k: 1.2 }, squirrel: { n: 0, ang: 42 }, badger: { el: .4 }, red_deer: { n: 0 }, p_berry: { hall: 'tundra', k: 1.2 }, musk_ox: { n: 0, k: 1.25 }, p_moss: { n: 5 }, p_edelweiss: { cy: .3, k: .8 }, narwhal: { y: -.3, sim: 200, el: .55, ang: 80, k: 1.05 }, orca: { y: -.35, el: .3 },
  geo_stalactite: { n: 3, exp: .6 }, olm: { exp: .2 }, gulper: { exp: 2.5 }, giant_squid: { exp: 2.6 }, megaloceros: { n: 1, ang: 42 }, fic_sheep: { k: 1.5, ang: 40 }, fic_pig: { k: 1.5, el: .55 }, fic_cow: { k: 1.5, el: .55 }, fic_worm: { view: [[-9, 3, 24], [-18, 6, -4.6], 2.3] },
  ikran: { k: .75, exp: 3, el: .2, ang: 20 }, direhorse: { exp: 1.4, el: .3 }, triceratops: { exp: 1.35 }, stegosaurus: { exp: 1.35, k: 1.2 }, dragon: { k: .8, exp: 1.3 }, ent: { exp: 1.3 }, fic_sarlacc: { w: 2, el: .7, k: 1.3 }, fic_spider: { exp: 4, el: .4, ang: 20, fog: .1 }, fic_plant: { sim: 45 },
};
