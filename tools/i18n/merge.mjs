// Собрать словари из tools/i18n/tr/*.txt (строка: номер¦английский¦узбекский). node tools/i18n/merge.mjs
import fs from 'fs'; const K = JSON.parse(fs.readFileSync('tools/i18n/order.json')), en = {}, uz = {}, bad = [], ph = s => (s.match(/\{\d\}/g) || []).sort().join();
// апостроф после o и g — буква oʻ, gʻ (знак ‘); в остальных узбекских словах — tutuq belgisi (знак ’): оба есть во всех шрифтах музея
const U = s => s.replace(/([oOgG])['’‘](?=\p{L}|[^\p{L}]|$)/gu, '$1‘').replace(/(?<=\p{L})['’‘](?=\p{L})/gu, (m, i, t) => /[oOgG]/.test(t[i - 1]) ? '‘' : '’');
const E = s => s.replace(/(?<=[\p{L}\d])'(?=[\p{L}\s.,;:!?)]|$)/gu, '’');
for (const f of fs.readdirSync('tools/i18n/tr').sort()) fs.readFileSync('tools/i18n/tr/' + f, 'utf8').split('\n').forEach((l, i) => { if (!l.trim()) return; const p = l.split('¦'), k = K[+p[0]]; if (p.length !== 3 || k === undefined) { bad.push(`${f}:${i + 1} ${l.slice(0, 60)}`); return; } const [, e, u] = p; if (ph(k) !== ph(e) || ph(k) !== ph(u)) bad.push(`метки ${f}:${i + 1} ${l.slice(0, 80)}`); if (/[А-Яа-яЁё]/.test(e + u)) bad.push(`кириллица ${f}:${i + 1} ${l.slice(0, 90)}`); en[k] = E(e.trim()); uz[k] = U(u.trim()); });
// новые фразы без номера: tools/i18n/extra.txt, строка: русский¦английский¦узбекский
for (const l of fs.readFileSync('tools/i18n/extra.txt', 'utf8').split('\n')) { const p = l.split('¦'); if (p.length === 3) { en[p[0]] = E(p[1]); uz[p[0]] = U(p[2]); } else if (l.trim()) bad.push('extra ' + l); }
const no = K.filter(k => !(k in en)); fs.writeFileSync('src/i18n/en.json', JSON.stringify(en, null, 0).replace(/","/g, '",\n"')); fs.writeFileSync('src/i18n/uz.json', JSON.stringify(uz, null, 0).replace(/","/g, '",\n"')); console.log('переведено', K.length - no.length, 'из', K.length, 'ошибок', bad.length, bad.slice(0, 20));
