// node tools/shot.mjs "<query>" out.png [w h] ["query2" out2.png ...]
import { createRequire } from 'module';
const { chromium } = createRequire('/')('playwright');
const a = process.argv.slice(2), W = +(process.env.W || 1280), H = +(process.env.H || 720), base = process.env.URL || 'http://127.0.0.1:5173/';
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const jobs = []; for (let i = 0; i < a.length; i += 2) jobs.push([a[i], a[i + 1]]);
const P = +(process.env.P || 2);
await Promise.all([...Array(P)].map(async () => { while (jobs.length) { const [q, out] = jobs.shift(); const p = await b.newPage({ viewport: { width: W, height: H } }); const L = []; p.on('pageerror', e => L.push('ERR ' + (e.stack || e.message).slice(0, 400))); p.on('console', m => { if (['error', 'warning'].includes(m.type()) && !/GPU stall|GL Driver/.test(m.text())) L.push(m.type() + ' ' + m.text().slice(0, 900)); }); const t0 = Date.now(); try { await p.goto(base + (q.startsWith('?') ? q : '?' + q)); await p.waitForFunction('window.ready', null, { timeout: +(process.env.T || 110) * 1000 }); await p.screenshot({ path: out }); const i = await p.evaluate(() => { const g = window.dbg?.gfx.r.info; return g ? { calls: g.render.calls, tris: g.render.triangles, tex: g.memory.textures, prog: g.programs.length } : null; }); console.log(out, ((Date.now() - t0) / 1000).toFixed(1) + 's', JSON.stringify(i)); } catch (e) { console.log(out, 'FAIL', e.message.slice(0, 200)); } [...new Set(L)].slice(0, 8).forEach(x => console.log('  ', x)); await p.close(); } }));
await b.close();
