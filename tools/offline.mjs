// Версия для компьютера: папка, которая открывается двойным щелчком, без сервера и интернета.
// node tools/offline.mjs <папка>  — собирает код одним скриптом, а ресурсы кладёт рядом в виде .js с base64.
import fs from 'fs'; import path from 'path'; import { build } from 'vite'; import i18n, { dict, head } from './i18n/plugin.mjs';
const out = path.resolve(process.argv[2]), tmp = path.join(out, '.сборка'), A = path.join(out, 'data', 'assets'); fs.mkdirSync(A, { recursive: true });
await build({ configFile: false, plugins: [i18n()], base: './', logLevel: 'warn', define: { __OFFLINE__: 'true' }, publicDir: false, build: { target: 'es2022', outDir: tmp, emptyOutDir: true, assetsInlineLimit: () => true, cssCodeSplit: false, chunkSizeWarningLimit: 1e5, modulePreload: false, rollupOptions: { output: { format: 'iife', inlineDynamicImports: true, entryFileNames: 'museum.js', assetFileNames: 'museum[extname]' } } } });
let css = fs.readFileSync(path.join(tmp, 'museum.css'), 'utf8'), js = fs.readFileSync(path.join(tmp, 'museum.js'), 'utf8').replaceAll('"./assets/"', '"./data/assets/"').replaceAll('`./assets/`', '`./data/assets/`').replaceAll("'./assets/'", "'./data/assets/'");
if (!js.includes('./data/assets/')) throw new Error('не нашёл путь к ресурсам'); fs.writeFileSync(path.join(out, 'data', 'museum.js'), js); fs.writeFileSync(path.join(out, 'data', 'museum.css'), css); fs.copyFileSync('public/favicon.svg', path.join(out, 'data', 'favicon.svg'));
fs.writeFileSync(path.join(out, 'Музей Земли.html'), `<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Музей Земли имени Ёкубова</title>
<link rel="icon" href="data/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="data/museum.css">
${head('./data/i18n/')}
</head>
<body>
<canvas id="c"></canvas>
<div id="ui"></div>
<script src="data/museum.js"></script>
</body>
</html>
`); fs.rmSync(tmp, { recursive: true }); fs.mkdirSync(path.join(out, 'data', 'i18n'), { recursive: true }); for (const l of ['uz', 'en']) fs.writeFileSync(path.join(out, 'data', 'i18n', l + '.js'), dict(l));
let n = 0, b = 0; const walk = (d, r) => { for (const e of fs.readdirSync(d, { withFileTypes: true })) { const f = path.join(d, e.name), p = r ? r + '/' + e.name : e.name; if (e.isDirectory()) { walk(f, p); continue; } if (/_h\.webp$/.test(p)) continue; const o = path.join(A, p); fs.mkdirSync(path.dirname(o), { recursive: true });
  if (/^(thumbs|cover)\//.test(p)) fs.copyFileSync(f, o); if (!/^thumbs\//.test(p)) fs.writeFileSync(o + '.js', `__pk[${JSON.stringify(p)}]("${fs.readFileSync(f).toString('base64')}")`); n++; b += fs.statSync(f).size; } }; walk('public/assets', '');
console.log('файлов', n, (b / 1e6).toFixed(1), 'МБ исходных');
