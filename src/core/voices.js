import CL from '../data/sounds.json';
// Кто каким голосом говорит. s — запись, r — высота, v — громкость, far — с какого расстояния голос начинает стихать, t — пояснение на табличке.
// Кого в списке нет, тот голоса не подаёт: рыбы, черепахи, пауки.
const big = 9, dino = 'Как звучали динозавры, неизвестно', kin = (s, t, o) => ({ s, t, ...o });
export const VOICE = {
  lion: { s: 'lion', far: 7 }, lioness: { s: 'lioness' }, tiger: { s: 'tiger', far: 6 }, jaguar: { s: 'jaguar' }, cheetah: { s: 'cheetah' }, snow_leopard: kin('wildcat', 'Звучит дальний родич барса, онцилла'), lynx: kin('serval', 'Звучит дальний родич рыси, сервал'), smilodon: kin('lion', 'Голос смилодона неизвестен. Вместо него лев, чуть ниже обычного', { r: .84, far: 7 }),
  wolf: { s: 'wolf', far: big }, fox: { s: 'fox' }, arctic_fox: kin('corsac', 'Звучит родич песца, лисица-корсак'), fennec: { s: 'fennec' },
  brown_bear: { s: 'brown_bear', far: 6 }, polar_bear: kin('brown_bear', 'Звучит ближайший родич белого медведя, бурый', { r: .92, far: 6 }),
  zebra: kin('zebra', 'Звучит родич зебры, домашний осёл', { r: 1.12 }), przewalski: kin('horse', 'Звучит ближайший родич, домашняя лошадь'), giraffe: { s: 'giraffe' }, saiga: kin('impala', 'Звучит другая антилопа, импала'), oryx: kin('impala', 'Звучит другая антилопа, импала', { r: .85 }), wildebeest: kin('bull', 'Звучит дальний родич гну, домашний бык', { r: 1.1 }),
  red_deer: { s: 'red_deer', far: 7 }, moose: { s: 'moose', far: 6 }, reindeer: kin('fallow', 'Звучит лань: северный олень хоркает похоже'), megaloceros: kin('fallow', 'Большерогого оленя уже не услышать. Вместо него ближайший живой родич, лань, только басом', { r: .72, far: 7 }),
  bison: kin('bison', 'Автор записи пишет просто «бизон», а зубр из этого же рода'), yak: kin('bison', 'Звучит бизон: як тоже не мычит, а хрюкает', { r: .9 }), musk_ox: kin('sheep', 'Звучит родич овцебыка, ягнёнок, только басом', { r: .5 }), ibex: kin('goat', 'Звучит родич козерога, домашняя коза'), boar: kin('boar', 'Звучит домашняя свинья, потомок кабана'),
  elephant: kin('elephant', 'Звучит азиатский слон', { far: big }), mammoth: kin('elephant', 'Голос мамонта неизвестен. Вместо него ближайший живой родич, азиатский слон, только басом', { r: .82, far: big }), hippo: { s: 'hippo', far: 7 }, camel: kin('camel', 'Звучит двугорбый родич дромадера, бактриан'),
  koala: { s: 'koala' }, gorilla: kin('chimp', 'Свободной записи гориллы не нашлось. Звучит шимпанзе'), capybara: { s: 'capybara' }, marmot: kin('marmot', 'Звучит альпийский сурок'), meerkat: kin('mongoose', 'Звучит родич суриката, полосатый мангуст'), squirrel: kin('squirrel', 'Звучит американская родственница, серая белка'), hedgehog: kin('hedgehog', 'Звучит европейский ёж'), badger: { s: 'badger' },
  walrus: kin('elephant_seal', 'Звучит другой великан среди ластоногих, морской слон', { far: 6 }), seal: kin('seal', 'Звучит ближайший родич ларги, обыкновенный тюлень'), seal_pup: kin('seal_pup', 'Звучит детёныш обыкновенного тюленя'),
  emu: { s: 'emu' }, ostrich: kin('emu', 'Звучит родич страуса, эму', { r: .8 }), penguin: { s: 'penguin' }, penguin_chick: { s: 'penguin_chick' }, flamingo: { s: 'flamingo' }, heron: { s: 'heron' }, crane: { s: 'crane' }, toucan: { s: 'toucan' }, macaw: { s: 'macaw' }, macaw_fly: { s: 'macaw' }, cockatoo: kin('cockatoo', 'Звучит другой белый какаду, малый корелла'),
  snowy_owl: kin('horned_owl', 'Звучит родич полярной совы, виргинский филин'), eagle_owl: { s: 'eagle_owl' }, golden_eagle: { s: 'golden_eagle' }, eagle_fly: { s: 'golden_eagle', far: big }, gull_fly: kin('gull', 'Звучат другие чайки, судя по голосу, озёрные', { far: 6 }), vulture: kin('vulture', 'Звучит родич грифа, белоголовый сип'), capercaillie: { s: 'capercaillie' }, woodpecker: { s: 'woodpecker' }, kookaburra: { s: 'kookaburra' }, dodo: kin('pigeon', 'Додо — вымерший родич голубей. Звучит голубь, только басом', { r: .7 }),
  crocodile: kin('alligator', 'Звучит миссисипский аллигатор', { far: 6 }), rattlesnake: { s: 'rattlesnake' }, anaconda: kin('snake', 'Звучит шумящая гадюка: анаконда шипит похоже'), frog_blue: kin('dartfrog', 'Звучит другой древолаз'), frog_green: { s: 'treefrog' },
  ant: kin('ant', 'Муравьи и правда скрипят: трут сегменты брюшка. Записан африканский муравей-матабеле'), bat: kin('bat', 'Звучит малый подковонос. Его ультразвук понижен до слышимого'), clownfish: kin('clownfish', 'Рыбы-клоуны щёлкают челюстями. Звучит томатный клоун'),
  dolphin: { s: 'dolphin' }, orca: { s: 'orca' }, narwhal: kin('beluga', 'Звучит ближайший родич нарвала, белуха'), humpback: { s: 'humpback', far: 12 }, sperm_whale: { s: 'sperm_whale', far: 12 },
  trex: { s: 'x_trex', far: big, t: dino }, raptor: { s: 'x_raptor', t: dino }, triceratops: { s: 'x_trike', far: 7, t: dino }, stegosaurus: { s: 'x_stego', far: 7, t: dino }, brachiosaurus: { s: 'x_brachio', far: big, t: dino }, pteranodon: { s: 'x_ptera', far: big, t: 'Как звучали птерозавры, неизвестно' },
  dragon: { s: 'x_dragon', far: big }, ikran: { s: 'x_ikran', far: big }, direhorse: { s: 'x_direhorse' }, bantha: { s: 'x_bantha', far: 6 }, oliphaunt: { s: 'x_oliphaunt', far: 12 }, hippogriff: { s: 'x_hippogriff' },
  ent: { s: 'ent', t: 'Голос придуман для музея' }, droid: { s: 'droid', v: 1, t: 'Голос придуман для музея' }, shroom: { s: 'shroom', t: 'Голос придуман для музея' },
};
/** Голоса, которых в природе нет: их делает сам браузер (core/audio.js). */
const MADE = ['ent', 'droid', 'shroom'];
for (const n in VOICE) if (!CL.clips[VOICE[n].s] && !MADE.includes(VOICE[n].s)) delete VOICE[n]; // записи нет — и кнопки «Голос» нет
export const page = f => 'https://commons.wikimedia.org/wiki/File:' + encodeURIComponent(f.replace(/ /g, '_'));
const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
/** Подпись под табличкой: чей это голос и кто его записал. */
export function voiceNote(n) {
  const w = VOICE[n]; if (!w) return ''; const c = CL.clips[w.s]; if (!c) return w.t + '.';
  const S = c.c.map(i => CL.src[i]), mix = c.w ? `Голос ${S.length > 1 ? 'собран из настоящих' : 'сделан из настоящего'}: ${c.w}. ` : '';
  return `${w.t ? w.t + '. ' : ''}${mix}${S.length > 1 ? 'Записали' : 'Записал'}: ${S.map(([f, a, l]) => `<a href="${page(f)}" target="_blank" rel="noopener">${esc(a)}, ${l}</a>`).join('; ')}.`;
}
