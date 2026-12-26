# Запечённый музей → lm0/lm1.webp и промежуточные массивы для GLB.
import numpy as np, json, pickle, os
from PIL import Image
K, MX = 16., 14.; SC = np.log2(1 + MX * K); enc = lambda E: np.log2(1 + np.clip(E, 0, MX) * K) / SC
B = pickle.load(open('raw/museum/geo.pkl', 'rb')); Z = np.load('raw/museum/bake.npz'); os.makedirs('public/assets/museum', exist_ok=True); rng = np.random.default_rng(1)
for g in (0, 1):
    e = enc(Z[f'lm{g}']) * 255; Image.fromarray(np.clip(e + rng.random(e.shape), 0, 255).astype(np.uint8)).save(f'public/assets/museum/lm{g}.webp', quality=90, method=6); print('lm', g, e.shape, os.path.getsize(f'public/assets/museum/lm{g}.webp') // 1024, 'КБ')
SKIP = {'glow', 'block', 'glass'}; J = []; parts = []; off = 0
def put(a):
    global off
    b = a.tobytes(); parts.append(b); o = off; off += len(b); return o
for n, o in B.items():
    if n in SKIP: continue
    P, N, U, C, I = o['P'], o['N'], o['U'], o['C'], o['I']; c = P[I].mean(1); r = np.hypot(c[:, 0], c[:, 2]); ax, az = np.abs(c[:, 0]), np.abs(c[:, 2]); zone = np.where((r < 16.05) | (np.minimum(ax, az) > 5.6), 0, np.where(ax > az, np.where(c[:, 0] > 0, 1, 2), np.where(c[:, 2] > 0, 3, 4)))
    for z, zn in enumerate('REWSN'):
        T = I[zone == z]
        if not len(T): continue
        v, inv = np.unique(T.ravel(), return_inverse=True); col = np.ones((len(v), 4), np.float32)
        if o['vx']: col[:, :3] = enc(o['E'][v])
        elif o['light']: col[:, :3] = np.clip(C[v] / 24, 0, 1)
        else: col[:, :3] = C[v]
        d = dict(name=f'{n}_{zn}', nv=len(v), ni=T.size, p=put(P[v].astype('<f4')), n=put(N[v].astype('<f4')), u=put((U[v] / 128 + .5).astype('<f4')), c=put((np.clip(col, 0, 1) * 255 + .5).astype(np.uint8)), i=put(inv.astype('<u4')))
        if o['lm'] >= 0: d['l'] = put(o['L'][v].astype('<f4'))
        J.append(d)
open('raw/museum/out.bin', 'wb').write(b''.join(parts)); json.dump(J, open('raw/museum/out.json', 'w')); print(len(J), 'сеток', sum(d['nv'] for d in J), 'вершин', sum(d['ni'] for d in J) // 3, 'треугольников')
