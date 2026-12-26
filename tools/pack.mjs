// Упаковка моделей: raw/animals/*.glb -> public/assets/animals/*.glb (meshopt + сжатые текстуры) + index.json
import fs from 'fs';
import path from 'path';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { meshopt, reorder } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer';
import sharp from 'sharp';
sharp.concurrency(1);
await MeshoptEncoder.ready; await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
const IN = 'raw/animals', OUT = 'public/assets/animals';
fs.mkdirSync(OUT, { recursive: true });
const only = process.argv.slice(2);
const names = fs.readdirSync(IN).filter(f => f.endsWith('.glb')).map(f => f.slice(0, -4)).filter(n => !only.length || only.includes(n));
const BIG = new Set(['elephant', 'rhino', 'lion', 'tiger', 'trex', 'oliphaunt', 'dragon', 'humpback', 'mammoth', 'giraffe', 'ikran', 'brachiosaurus', 'sperm_whale', 'ent', 'direhorse', 'stegosaurus', 'triceratops']);
let a0 = 0, a1 = 0;
async function one(n) {
  const doc = await io.read(path.join(IN, n + '.glb'));
  for (const t of doc.getRoot().listTextures()) {
    const src = Buffer.from(t.getImage()), m = await sharp(src).metadata();
    const isN = doc.getRoot().listMaterials().some(mt => mt.getNormalTexture() === t);
    if (m.width < 256) continue;
    const lim = BIG.has(n) ? 1024 : 768;
    const w = isN ? Math.min(m.width, lim) : m.width;
    const im = sharp(src).resize(w, w, { kernel: 'lanczos3' }).webp({ quality: isN ? 68 : 80, effort: 5, smartSubsample: isN });
    t.setImage(new Uint8Array(await im.toBuffer())).setMimeType('image/webp');
  }
  await doc.transform(reorder({ encoder: MeshoptEncoder }), meshopt({ encoder: MeshoptEncoder, level: 'medium', quantizePosition: 14, quantizeNormal: 8, quantizeTexcoord: 12, quantizeWeight: 8 }));
  const f = path.join(OUT, n + '.glb');
  await io.write(f, doc);
  a0 += fs.statSync(path.join(IN, n + '.glb')).size; a1 += fs.statSync(f).size;
}
const q = names.slice();
await Promise.all([0, 1, 2, 3].map(async () => { while (q.length) { const n = q.shift(); try { await one(n); } catch (e) { console.log('FAIL', n, e.message); } } }));
const idx = {};
for (const f of fs.readdirSync(IN).filter(f => f.endsWith('.glb')).sort()) {
  const b = fs.readFileSync(path.join(IN, f)), j = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)).toString());
  const e = j.scenes[0].extras; const r = v => Math.round(v * 1000) / 1000;
  idx[f.slice(0, -4)] = { k: e.kind, s: e.size.map(r), lo: e.lo.map(r), hi: e.hi.map(r), hr: r(e.headr || 0), hz: r(e.headz || 0) };
}
fs.mkdirSync('src/data', { recursive: true });
fs.writeFileSync('src/data/animals.json', JSON.stringify(idx));
console.log(names.length, (a0 / 1e6).toFixed(1), '->', (a1 / 1e6).toFixed(1), 'MB');
