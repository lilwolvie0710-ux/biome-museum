// Снимки интерфейса: node tools/ui.mjs out.png "map,journal,ach,photos,set,keys,about,quiz,title,info:lion" [desk|port|land] — экран за экраном на одном листе
import { createRequire } from 'module'; import fs from 'fs'; import { execFileSync } from 'child_process';
const { chromium, devices } = createRequire('/')('playwright'), [out = 'tools/shots/ui.png', list = 'map', dev = 'desk'] = process.argv.slice(2);
const V = { desk: { viewport: { width: 1280, height: 720 } }, port: { ...devices['iPhone 13'], deviceScaleFactor: 2 }, land: { ...devices['iPhone 13 landscape'], deviceScaleFactor: 2 } }[dev], hall = process.env.HALL || 'museum', cen = JSON.parse(fs.readFileSync('src/data/census.json'));
const save = { seen: Object.fromEntries([...new Set(Object.values(cen).flat())].filter((_, i) => i % 3 !== 1).map(i => [i, 1])), seeds: { savanna: 1, reef: 1, shire: 1, taiga: 1, swamp: 1 }, visited: { savanna: 1, reef: 1, shire: 1, taiga: 1, museum: 1, swamp: 1 }, photos: [], ach: { first: 1, n25: 1 }, flags: {}, quiz: 6 };
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), c = await b.newContext(V), p = await c.newPage(), E = []; p.setDefaultTimeout(60000);
p.on('pageerror', e => E.push('ERR ' + (e.stack || e.message).slice(0, 400))); p.on('response', r => { if (r.status() >= 400) E.push(r.status() + ' ' + r.url().slice(-50)); });
await p.addInitScript(s => { if (!localStorage.getItem('museum-of-biomes-1')) localStorage.setItem('museum-of-biomes-1', s); }, JSON.stringify(save));
await p.goto((process.env.URL || 'http://127.0.0.1:5174/') + (list.startsWith('title') ? '?q=low' : `?hall=${hall}&q=low&ui&lang=${process.env.L || 'ru'}`)); const F = [], dir = fs.mkdtempSync('/tmp/ui-'); let n = 0;
const shot = async () => { const f = `${dir}/${n++}.png`; await p.screenshot({ path: f }); F.push(f); };
if (list.startsWith('title')) { await p.waitForFunction(() => window.__museum?.state === 'title', null, { timeout: 60000 }); await p.waitForTimeout(1500); await shot(); } else {
  await p.waitForFunction(() => window.ready, null, { timeout: 60000 }); await p.evaluate(() => { document.querySelector('#dev')?.remove(); });
  for (const s of list.split(',')) {
    try {
      const [k, a] = s.split(':'); await p.evaluate(([k, a]) => { const g = window.__museum; if (g.state !== 'play') g.act('back'); g.state = 'play'; g.ui.hud(true);
        if (k === 'map') g.act('map'); else if (['journal', 'ach', 'photos'].includes(k)) g.act('journal'); else if (['set', 'keys', 'about', 'quiz'].includes(k)) g.act('menu'); else if (k === 'info') { const q = g.world.poi.find(p => p.id === a) || { id: a }, P = g.player, w = g.world; if (q.pos) { q.track?.(); const an = q.animal, d = an ? Math.max(...an.meta.s) * an.scale * 1.5 + 2 : q.r + 2.5, A = an ? an.yaw + .7 : 0, x = q.pos.x + Math.sin(A) * d, z = q.pos.z + Math.cos(A) * d; P.set(x, w.h(x, z), z, Math.atan2(x - q.pos.x, z - q.pos.z), 0); } g.use(q); if (q.pos) { for (let i = 0; i < 50; i++) g.step(.04, 1); g.shot(); } } else if (k === 'js') (0, eval)(a); }, [k, a]); await p.waitForTimeout(350);
      const click = async s => { await p.$eval(s, e => e.click()); await p.waitForTimeout(350); }; if (k === 'ach') await click('[data-t=ac]'); if (k === 'photos') await click('[data-t=ph]'); if (['keys', 'about', 'quiz'].includes(k)) await click(`[data-m=${k}]`); await p.waitForTimeout(500); await shot(); if (k === 'quiz') { await click('.op button'); await shot(); }
    } catch (e) { E.push(s + ': ' + e.message.slice(0, 200)); }
  }
}
await b.close(); [...new Set(E)].forEach(e => console.log(e)); const W = V.viewport.width, H = V.viewport.height, k = dev === 'desk' ? 1 : 1.6; execFileSync('python3', ['tools/sheet.py', out, process.env.C || (dev === 'port' ? '4' : '2'), String(W * k | 0), String(H * k | 0), ...F]); console.log('снимков', F.length);
