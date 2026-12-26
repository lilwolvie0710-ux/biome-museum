// Силуэты животных сбоку → raw/silh/*.png (для tools/tex/painting.py)
import fs from 'fs';
import { createRequire } from 'module';
const { chromium } = createRequire('/opt/node22/lib/node_modules/')('playwright');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const p = await b.newPage(); p.on('pageerror', e => console.log('ERR', e.message)); await p.goto('http://127.0.0.1:8099/tools/silh.html'); await p.waitForFunction(() => document.title === 'ready');
const run = { fleg1L: [-.55, 0, 0], fleg1R: [-.25, 0, 0], hleg1L: [.5, 0, 0], hleg1R: [.25, 0, 0] };
for (const [n, w, pose] of [['bison', 560, run], ['przewalski', 520, run], ['red_deer', 460, run], ['megaloceros', 560], ['mammoth', 600], ['woolly_rhino', 560], ['ibex', 380, run], ['lioness', 480, run], ['wolf', 380, run], ['moose', 460]]) { const u = await p.evaluate(([n, w, q]) => window.silh(n, w, q), [n, w, pose || null]); fs.writeFileSync(`raw/silh/${n}.png`, Buffer.from(u.split(',')[1], 'base64')); }
await b.close(); console.log('ok');
