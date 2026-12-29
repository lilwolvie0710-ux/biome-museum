// Перевод без правок в тексте программы: каждая русская строка в коде при сборке становится обращением к словарю.
// 'Текст' → __t('Текст'); `${a} из ${b}` → __f('{0} из {1}', a, b). Строка режется по переводам строк, «|» и тегам,
// поэтому карточки вида id|имя|факт и куски разметки переводятся по частям. Русский остаётся запасным вариантом.
import fs from 'fs'; import crypto from 'crypto'; import { parseSync } from 'vite';
const CYR = /[А-Яа-яЁё]/, CUT = /(\n|\||<[^<>]*>)/;
const js = s => JSON.stringify(s).replace(/\u2028|\u2029/g, '');
/** Разрезать шаблон (текст с метками \u0001N\u0002 на месте выражений) на куски и ключи. */
export function split(s) {
  const out = []; for (const part of s.split(CUT)) {
    if (!part) continue; if (!CYR.test(part)) { out.push({ raw: part }); continue; }
    if (part[0] === '<') { let i = 0; for (const m of part.matchAll(/=("|')([^"']*[А-Яа-яЁё][^"']*)\1/g)) { const a = m.index + 2; out.push({ raw: part.slice(i, a) }, ...text(m[2])); i = a + m[2].length; } out.push({ raw: part.slice(i) }); continue; }
    out.push(...text(part));
  } return out;
}
function text(p) { const [, a, b, c] = p.match(/^(\s*)([^]*?)(\s*)$/), v = []; let n = 0; const key = b.replace(/\u0001(\d+)\u0002/g, (_, i) => { v.push(+i); return `{${n++}}`; }); return [a && { raw: a }, { key, v }, c && { raw: c }].filter(Boolean); }
/** Все литералы с кириллицей: [начало, конец, части, выражения]. */
export function scan(code, onKey) {
  const ast = parseSync('m.js', code, { sourceType: 'module', lang: 'js' }).program, find = (n, parent, k, list) => {
    if (!n || typeof n !== 'object') return; if (Array.isArray(n)) { for (const x of n) find(x, parent, k, list); return; } if (typeof n.type !== 'string') return;
    if (n.type === 'Literal' && typeof n.value === 'string' && CYR.test(n.value)) { if (parent?.type === 'ImportDeclaration') return; list.push({ n, prop: parent?.type === 'Property' && k === 'key' && !parent.computed, member: parent }); return; }
    if (n.type === 'TemplateLiteral' && n.quasis.some(q => CYR.test(q.value.cooked))) { if (parent?.type === 'TaggedTemplateExpression') return; list.push({ n, t: 1 }); return; }
    for (const q in n) if (q !== 'type' && q !== 'start' && q !== 'end') find(n[q], n, q, list);
  };
  const gen = (a, b, root) => { const L = []; find(root, null, '', L); L.sort((x, y) => x.n.start - y.n.start); let o = '', i = a; for (const { n, t, prop } of L) { o += code.slice(i, n.start); const s = t ? tpl(n) : lit(n.value); o += prop ? `[${s}]` : s; i = n.end; } return o + code.slice(i, b); };
  const one = p => { onKey?.(p.key); return `__t(${js(p.key)})`; }, lit = v => { const P = split(v); return P.length === 1 && P[0].key !== undefined ? one(P[0]) : '(' + P.map(p => p.raw !== undefined ? js(p.raw) : one(p)).join('+') + ')'; };
  const tpl = n => { const E = n.expressions.map(e => '(' + gen(e.start, e.end, e) + ')'), s = n.quasis.map((q, i) => q.value.cooked + (i < E.length ? `\u0001${i}\u0002` : '')).join('');
    const raw = r => r.split(/\u0001(\d+)\u0002/).map((x, i) => i % 2 ? '${' + E[x] + '}' : x.replace(/[\\`]|\$\{/g, '\\$&')).join(''); return '`' + split(s).map(p => p.raw !== undefined ? raw(p.raw) : (onKey?.(p.key), p.v.length ? '${__f(' + js(p.key) + ',' + p.v.map(i => E[i]).join(',') + ')}' : '${__t(' + js(p.key) + ')}')).join('') + '`'; };
  return gen(0, code.length, ast.body);
}
/** Подписи к звукам: лежат в данных, поэтому в коде обёрнуты в __t() вручную. */
export const soundKeys = s => { const d = JSON.parse(s); return [...Object.values(d.clips).map(c => c.w), ...d.src.map(x => x[4])].filter(v => v && CYR.test(v)); };
export const LANGS = ['ru', 'uz', 'en'];
export const dict = l => { const f = `src/i18n/${l}.json`; return `__D=${fs.existsSync(f) ? JSON.stringify(JSON.parse(fs.readFileSync(f, 'utf8'))).replace(/<\//g, '<\\/') : '{}'};`; };
const ver = () => crypto.createHash('md5').update(dict('uz') + dict('en')).digest('hex').slice(0, 8);
/** Выбор языка: ?lang=…, потом сохранённый, потом язык браузера. Словарь грузится до программы. */
export const head = (dir = './i18n/') => `<script>(function(){var W=window,K='museum-lang',L=(/[?&]lang=(ru|uz|en)/.exec(location.search)||[])[1];try{if(L)localStorage.setItem(K,L);else L=localStorage.getItem(K)}catch(e){}
if(!/^(ru|uz|en)$/.test(L||'')){var n=String((navigator.languages||[])[0]||navigator.language||'ru').toLowerCase();L=/^uz/.test(n)?'uz':/^(ru|be|uk|kk|ky|tg|tt|hy|az|ka|tk)/.test(n)?'ru':'en'}
W.__L=L;W.__D=null;W.__t=function(s){var d=W.__D;return d&&d[s]!==undefined?d[s]:s};W.__f=function(s){var a=arguments;return W.__t(s).replace(/\\{(\\d)\\}/g,function(_,i){return a[+i+1]})};
document.documentElement.lang=L;if(L!=='ru')document.write('<script src="${dir}'+L+'.js?v=${ver()}"><\\/script>')})()</script>`.replace(/\\\\/g, '\\');
export default function i18n() {
  return {
    name: 'i18n', enforce: 'pre',
    transform(code, id) { const f = id.split('?')[0]; if (f.endsWith('.js') && f.includes('/src/') && !f.includes('/node_modules/') && CYR.test(code)) return { code: scan(code), map: null }; },
    transformIndexHtml: { order: 'pre', handler: h => h.replace('</head>', () => head() + '\n</head>') },
    configureServer(s) { s.middlewares.use((q, r, next) => { const m = /\/i18n\/(uz|en)\.js/.exec(q.url); if (!m) return next(); r.setHeader('content-type', 'text/javascript; charset=utf-8'); r.setHeader('cache-control', 'no-store'); r.end(dict(m[1])); }); },
    generateBundle() { for (const l of ['uz', 'en']) this.emitFile({ type: 'asset', fileName: `i18n/${l}.js`, source: dict(l) }); },
  };
}
