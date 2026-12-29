// Габариты готовых моделей: node tools/dims.mjs файл.glb …
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { MeshoptDecoder } from 'meshoptimizer'; import { getBounds } from '@gltf-transform/functions';
await MeshoptDecoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
for (const f of process.argv.slice(2)) { const d = await io.read(f), b = getBounds(d.getRoot().listScenes()[0]); console.log(f.split('/').pop(), b.min.map(v => +v.toFixed(2)).join(' '), '|', b.max.map(v => +v.toFixed(2)).join(' ')); }
