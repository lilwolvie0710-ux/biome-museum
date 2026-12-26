import { createRequire } from 'module';
import fs from 'fs';
import path from 'path';
const require = createRequire('/home/user/biome-museum/');
const sharp = require('sharp');
const { chromium } = createRequire('/')('playwright');
const here = path.dirname(new URL(import.meta.url).pathname);
const out = path.join(here, '../../public/assets/cards');
fs.mkdirSync(out, { recursive: true });
const b = await chromium.launch();
const p = await b.newPage();
p.on('pageerror', e => console.log('ERR', e.message));
await p.setContent(fs.readFileSync(path.join(here, 'cards.html'), 'utf8'));
await p.waitForFunction('window.ready');
const names = process.argv.length > 2 ? process.argv.slice(2) : await p.evaluate('names');
let tot = 0;
const tiles = [];
for (const n of names) {
  const r = await p.evaluate(n => window.card(n), n);
  const raw = Buffer.from(r.b, 'base64');
  const f = path.join(out, n + '.webp');
  await sharp(raw, { raw: { width: r.w, height: r.h, channels: 4 } }).webp({ quality: 80, alphaQuality: 90, exact: true, effort: 5 }).toFile(f);
  tot += fs.statSync(f).size;
  tiles.push({ input: await sharp(raw, { raw: { width: r.w, height: r.h, channels: 4 } }).resize(200, 200, { fit: 'contain', background: { r: 0, g: 0, b: 0, alpha: 0 } }).png().toBuffer(), n });
}
await b.close();
const cols = 9, rows = Math.ceil(tiles.length / cols);
await sharp({ create: { width: cols * 200, height: rows * 200, channels: 3, background: '#9fb4c4' } }).composite(tiles.map((t, i) => ({ input: t.input, left: (i % cols) * 200, top: Math.floor(i / cols) * 200 }))).png().toFile(path.join(here, '../../raw/preview/cards.png'));
console.log(names.length, (tot / 1e6).toFixed(2) + ' MB', names.join(' '));
