// Лист моделей: node tools/ph/sheet.mjs out.png "url url …" [колонок] — подписи: имя, размер в метрах, треугольники
import { createRequire } from 'module'; import fs from 'fs'; import { execFileSync } from 'child_process'; const { chromium } = createRequire('/')('playwright'), [out, list, C = '9', yaw = '.6', el = '.25'] = process.argv.slice(2), U = list.trim().split(/\s+/), dir = fs.mkdtempSync('/tmp/ph-'), P = +(process.env.P || 4), R = [];
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }); const Q = U.map((u, i) => [u, i]);
await Promise.all([...Array(P)].map(async () => { const p = await b.newPage({ viewport: { width: 320, height: 320 } }); p.setDefaultTimeout(90000); await p.goto('http://127.0.0.1:5173/tools/ph/view.html'); await p.waitForFunction(() => window.ready); while (Q.length) { const [u, i] = Q.shift(); try { const r = await p.evaluate(([u, y, e]) => window.shot(u, y, e), ['/' + u, +yaw, +el]); fs.writeFileSync(`${dir}/${String(i).padStart(3, '0')}.jpg`, Buffer.from(r.u.split(',')[1], 'base64')); R[i] = [u.split('/').pop().replace(/\.\w+$/, ''), r.size.join('×'), r.names]; } catch (e) { console.log(u, 'СБОЙ', e.message.slice(0, 160)); R[i] = [u, 'сбой', []]; } } })); await b.close();
fs.writeFileSync(dir + '/l.json', JSON.stringify(R.map(r => [r[0], r[1] + ' ' + Math.round(r[2].reduce((a, n) => a + n[2], 0) / 1000) + 'k'])));
execFileSync('python3', ['-I', '-c', `
import sys,json,os
from PIL import Image,ImageDraw
d,out,C=sys.argv[1],sys.argv[2],int(sys.argv[3]); L=json.load(open(d+'/l.json')); S=210; im=Image.new('RGB',(C*S,((len(L)+C-1)//C)*(S+26)),(16,16,16)); g=ImageDraw.Draw(im)
for i,(n,t) in enumerate(L):
    x,y=(i%C)*S,(i//C)*(S+26); f=f'{d}/{i:03d}.jpg'
    if os.path.exists(f): im.paste(Image.open(f).resize((S,S)),(x,y))
    g.text((x+3,y+S+1),n[:34],fill=(240,240,240)); g.text((x+3,y+S+13),t,fill=(170,190,170))
im.save(out); print(im.size)`, dir, out, C], { stdio: 'inherit' }); if (process.env.V) for (const r of R) console.log(r[0], r[1], r[2].map(n => n.join(':')).join(' | '));
