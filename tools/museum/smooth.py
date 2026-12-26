# Сглаживает шум запечённого света на откосах у стеклянной двери (там лампа-окно вплотную к стене). После bake.py, перед pack.py.
import numpy as np, math, pickle, re, sys
from numba import njit, prange
src = open('tools/museum/bake.py').read(); pick = lambda n: re.search(r'@njit[^\n]*\ndef ' + n + r'\(.*?(?=\n(?:@|#|def |[A-Za-z]))', src, re.S).group(0).replace(', cache=True', '').replace('cache=True', ''); exec(pick('raster')); exec(pick('blur'))
B = pickle.load(open('raw/museum/geo.pkl', 'rb')); Z = dict(np.load('raw/museum/bake.npz')); E = Z['lm0']; H, W = E.shape[:2]
pos = np.zeros((H, W, 3), np.float32); nor = np.zeros((H, W, 3), np.float32); gn = np.zeros((H, W, 3), np.float32); best = np.full((H, W), 9., np.float32); pid = np.full((H, W), -1); names = [n for n, o in B.items() if o['lm'] == 0]
for q, n in enumerate(names): o = B[n]; b0 = best.copy(); raster(o['L'] * np.array([W, H], np.float32), o['I'], o['P'], o['N'], W, H, pos, nor, gn, best); pid[best < b0] = q
a = math.pi / 4; x = pos[..., 0] * math.cos(a) - pos[..., 2] * math.sin(a); z = pos[..., 0] * math.sin(a) + pos[..., 2] * math.cos(a); m = (best < 5) & (np.abs(x) < 3.0) & (z > 14.7) & (z < 16.6) & np.isin(pid, [names.index('niche'), names.index('floor')]); print('текселей у двери', m.sum())
for k in range(3): E = np.where(m[..., None], blur(E.astype(np.float32), m, pos, nor, 16, .34, 9.), E)
Z['lm0'] = E.astype(np.float32); np.savez('raw/museum/bake.npz', **Z)
