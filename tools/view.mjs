// node view.mjs "n=lion,zebra&yaw=40" out.png [w h]
import { createRequire } from 'module';
const require = createRequire('/opt/node22/lib/node_modules/');
const { chromium } = require('playwright');
const [,, q, out, w='1280', h='900'] = process.argv;
const b = await chromium.launch({ args: ['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: +w, height: +h } });
p.on('console', m => { if (['error','warning'].includes(m.type())) console.log(m.type(), m.text().slice(0,300)); });
p.on('pageerror', e => console.log('ERR', e.message));
await p.goto('http://127.0.0.1:8099/tools/viewer.html?' + q);
await p.waitForFunction(() => document.title === 'ready', null, { timeout: 120000 }).catch(e => console.log('timeout'));
await p.screenshot({ path: out });
await b.close();
