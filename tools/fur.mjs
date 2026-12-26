// Шерсть для «Ультра», шаг 1: вершины готовых моделей (public/assets/animals) → raw/fur/<имя>.f32 (x y z nx ny nz в метрах, порядок как в игре).
// Шаг 2: python3 tools/sculpt/fur.py — длина шерсти в каждой вершине по частям тела → public/assets/fur.bin + src/data/fur.json
import fs from 'fs'; import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { MeshoptDecoder } from 'meshoptimizer';
await MeshoptDecoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder }); const META = JSON.parse(fs.readFileSync('src/data/animals.json', 'utf8')); fs.mkdirSync('raw/fur', { recursive: true });
const names = process.argv.slice(2).length ? process.argv.slice(2) : JSON.parse(fs.readFileSync('tools/fur.json', 'utf8')).map(x => x[0]);
for (const n of names) {
  const doc = await io.read(`public/assets/animals/${n}.glb`), pr = doc.getRoot().listMeshes().flatMap(m => m.listPrimitives()).find(p => p.getMaterial().getName() !== 'eye'), P = pr.getAttribute('POSITION'), N = pr.getAttribute('NORMAL'), c = P.getCount(), v = [], lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; const out = new Float32Array(c * 6);
  for (let i = 0; i < c; i++) { P.getElement(i, v); for (let k = 0; k < 3; k++) { out[i * 6 + k] = v[k]; lo[k] = Math.min(lo[k], v[k]); hi[k] = Math.max(hi[k], v[k]); } N.getElement(i, v); for (let k = 0; k < 3; k++) out[i * 6 + 3 + k] = v[k]; }
  // глаза входят в габариты из описания, поэтому масштаб берём по самой длинной оси
  const M = META[n], ax = [0, 1, 2].sort((a, b) => M.s[b] - M.s[a])[0], s = M.s[ax] / (hi[ax] - lo[ax]); for (let i = 0; i < c; i++) for (let k = 0; k < 3; k++) out[i * 6 + k] = (out[i * 6 + k] - (lo[k] + hi[k]) / 2) * s + (M.lo[k] + M.hi[k]) / 2; fs.writeFileSync(`raw/fur/${n}.f32`, Buffer.from(out.buffer)); console.log(n, c, s.toFixed(4));
}
