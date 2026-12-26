# Запекание света музея: прямой свет от окон, ламп и солнца + переотражения. python3 tools/museum/bake.py [разрешение] [качество]
import sys, time, os, json, math; sys.path.insert(0, 'tools/museum')
import numpy as np, xatlas
from numba import njit, prange
from rt import *
RES = int(sys.argv[1]) if len(sys.argv) > 1 else 512; Q = float(sys.argv[2]) if len(sys.argv) > 2 else .25
PW = dict(glass=5.2, cove=2.6, neon=1.9, lampw=1.5, glow=1.0); SUN = np.array([9.5, 8.3, 6.6]); SDIR = np.array([-.16, .955, .25]); SDIR /= np.linalg.norm(SDIR)
t0 = time.time(); say = lambda *a: print(f'{time.time() - t0:6.1f}s', *a, flush=True)
J, B = load()
# ---- развёртки
LM = {}
for g in (0, 1):
    at = xatlas.Atlas(); names = [n for n, o in B.items() if o['lm'] == g]
    for n in names: at.add_mesh(B[n]['P'], B[n]['I'].astype(np.uint32), B[n]['N'])
    co = xatlas.ChartOptions(); co.max_iterations = 2; co.normal_deviation_weight = 1.2; co.max_cost = 4.0; po = xatlas.PackOptions(); po.resolution = RES; po.padding = 2; po.bilinear = True; po.bruteForce = False; po.rotate_charts = True
    at.generate(co, po); W, H = at.width, at.height
    for i, n in enumerate(names):
        vm, I, uv = at[i]; o = B[n]
        for k in 'PNUC': o[k] = o[k][vm]
        o['I'] = I.astype(np.int64); o['L'] = uv.astype(np.float32)
    LM[g] = (W, H, names); say('атлас', g, W, H, 'карт', at.chart_count, 'заполнение %.2f' % at.utilization)
@njit(cache=True)
def raster(uv, tri, P, N, W, H, pos, nor, gn, best):
    for t in range(len(tri)):
        a, b, c = tri[t]; ax, ay = uv[a]; bx, by = uv[b]; cx, cy = uv[c]; ar = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay)
        if abs(ar) < 1e-9: continue
        g = np.cross(P[b] - P[a], P[c] - P[a]); g = g / max(1e-12, math.sqrt((g ** 2).sum()))
        for y in range(max(0, int(min(ay, by, cy) - 1.5)), min(H, int(max(ay, by, cy) + 2.5))):
            for x in range(max(0, int(min(ax, bx, cx) - 1.5)), min(W, int(max(ax, bx, cx) + 2.5))):
                px = x + .5; py = y + .5; bd = 1e9; w0 = w1 = w2 = 0.
                u = ((bx - px) * (cy - py) - (cx - px) * (by - py)) / ar; v = ((cx - px) * (ay - py) - (ax - px) * (cy - py)) / ar; w = 1 - u - v
                if u >= 0 and v >= 0 and w >= 0: bd = 0.; w0 = u; w1 = v; w2 = w
                else:
                    for e in range(3):
                        if e == 0: x0, y0, x1, y1 = ax, ay, bx, by
                        elif e == 1: x0, y0, x1, y1 = bx, by, cx, cy
                        else: x0, y0, x1, y1 = cx, cy, ax, ay
                        dx = x1 - x0; dy = y1 - y0; q = ((px - x0) * dx + (py - y0) * dy) / max(1e-12, dx * dx + dy * dy); q = min(1., max(0., q)); d = math.hypot(x0 + dx * q - px, y0 + dy * q - py)
                        if d < bd:
                            bd = d; w0 = w1 = w2 = 0.
                            if e == 0: w0 = 1 - q; w1 = q
                            elif e == 1: w1 = 1 - q; w2 = q
                            else: w2 = 1 - q; w0 = q
                if bd < 1.45 and bd < best[y, x]:
                    best[y, x] = bd; pos[y, x] = P[a] * w0 + P[b] * w1 + P[c] * w2; n = N[a] * w0 + N[b] * w1 + N[c] * w2; nor[y, x] = n / max(1e-9, math.sqrt((n ** 2).sum())); gn[y, x] = g
# ---- сцена
V = []; A = []; KD = []; TC = []; VI = []; nv = 0
for n, o in B.items():
    if o['light']: continue
    I = o['I']; m = len(I); V.append(o['P'][I]); A.append(np.asarray(o['alb'], np.float32) * o['C'][I].mean(1)); 
    if o['lm'] >= 0: KD.append(np.full(m, o['lm'], np.int8)); TC.append(o['L'][I] * [LM[o['lm']][0], LM[o['lm']][1]]); VI.append(np.zeros((m, 3), np.int32))
    elif o['vx']: o['v0'] = nv; KD.append(np.full(m, 2, np.int8)); TC.append(np.zeros((m, 3, 2))); VI.append((I + nv).astype(np.int32)); nv += len(o['P'])
    else: KD.append(np.full(m, 3, np.int8)); TC.append(np.zeros((m, 3, 2))); VI.append(np.zeros((m, 3), np.int32))
S = Scene(np.concatenate(V), np.concatenate(A)); KD = np.concatenate(KD)[S.idx]; TC = np.concatenate(TC)[S.idx].astype(np.float32); VI = np.concatenate(VI)[S.idx]; T = S.t; say('сцена', len(KD), 'вершин', nv)
# ---- лампы
lv = []; lr = []
for n, o in B.items():
    if o['light']: I = o['I']; lv.append(o['P'][I]); lr.append(o['C'][I].mean(1) * PW[n])
lv = np.concatenate(lv).astype(np.float64); lr = np.concatenate(lr).astype(np.float64); ln = np.cross(lv[:, 1] - lv[:, 0], lv[:, 2] - lv[:, 0]); la = np.linalg.norm(ln, axis=1) / 2; ln /= 2 * la[:, None] + 1e-20; k = la > 1e-6; lv, lr, ln, la = lv[k], lr[k], ln[k], la[k]; lc = lv.mean(1); say('ламп', len(la))
# ---- точки
pts = []
for g in (0, 1):
    W, H, names = LM[g]; pos = np.zeros((H, W, 3), np.float32); nor = np.zeros((H, W, 3), np.float32); gn = np.zeros((H, W, 3), np.float32); best = np.full((H, W), 9., np.float32)
    pid = np.full((H, W), -1)
    for q, n in enumerate(names): o = B[n]; b0_ = best.copy(); raster(o['L'] * np.array([W, H], np.float32), o['I'], o['P'], o['N'], W, H, pos, nor, gn, best); pid[best < b0_] = q
    ok = best < 5; LM[g] = (W, H, names, ok, pos, nor, best); PID = globals().setdefault('PID', {}); PID[g] = pid; pts.append((pos[ok], nor[ok], gn[ok])); say('текселей', g, ok.sum())
VP = []; VN = []
for n, o in B.items():
    if o['vx']:
        I = o['I']; P = o['P'].astype(np.float64); cen = P[I].mean(1); s = np.zeros_like(P); c = np.zeros(len(P))
        for q in range(3): np.add.at(s, I[:, q], cen); np.add.at(c, I[:, q], 1)
        s = np.where(c[:, None] > 0, s / np.maximum(c, 1)[:, None], P); VP.append(P + (s - P) * .16); VN.append(o['N'])
VP = np.concatenate(VP).astype(np.float32); VN = np.concatenate(VN).astype(np.float32); pts.append((VP, VN, VN)); PP = np.concatenate([p[0] for p in pts]); PN = np.concatenate([p[1] for p in pts]); PG = np.concatenate([p[2] for p in pts]); cut = np.cumsum([0] + [len(p[0]) for p in pts])
@njit(parallel=True, fastmath=True, cache=True)
def direct(T, P, N, G, lv, lr, ln, la, lc, ns, nsun, sd, sc, sr):
    n = len(P); out = np.zeros((n, 3), np.float32); L = len(la); lum = lr[:, 0] * .3 + lr[:, 1] * .59 + lr[:, 2] * .11
    for i in prange(n):
        st = np.zeros(96, np.int32); w = np.empty(L); ox = P[i, 0] + G[i, 0] * .003; oy = P[i, 1] + G[i, 1] * .003; oz = P[i, 2] + G[i, 2] * .003; nx = N[i, 0]; ny = N[i, 1]; nz = N[i, 2]; tot = 0.
        for k in range(L):
            x = lc[k, 0] - ox; y = lc[k, 1] - oy; z = lc[k, 2] - oz; d2 = x * x + y * y + z * z; d = math.sqrt(d2) + 1e-9; cp = (x * nx + y * ny + z * nz) / d; cl = abs(x * ln[k, 0] + y * ln[k, 1] + z * ln[k, 2]) / d; r = math.sqrt(la[k])
            if cp * d < -r: w[k] = 0; continue
            w[k] = lum[k] * la[k] * (max(cp, .06) * max(cl, .05)) / (d2 + la[k] * .3 + .01); tot += w[k]
        a = 0.; b = 0.; c = 0.
        if tot > 0:
            k = 0; cum = w[0]; h = (i * 2654435761) & 0xffffffff
            for s in range(ns):
                h = (h * 1664525 + 1013904223) & 0xffffffff; r0 = h / 4294967296.; h = (h * 1664525 + 1013904223) & 0xffffffff; r1 = h / 4294967296.; h = (h * 1664525 + 1013904223) & 0xffffffff; r2 = h / 4294967296.; tg = (s + r0) / ns * tot
                while cum < tg and k < L - 1: k += 1; cum += w[k]
                if w[k] <= 0: continue
                q = math.sqrt(r1); u = 1 - q; v = r2 * q; x = lv[k, 0, 0] * u + lv[k, 1, 0] * v + lv[k, 2, 0] * (1 - u - v) - ox; y = lv[k, 0, 1] * u + lv[k, 1, 1] * v + lv[k, 2, 1] * (1 - u - v) - oy; z = lv[k, 0, 2] * u + lv[k, 1, 2] * v + lv[k, 2, 2] * (1 - u - v) - oz
                d2 = x * x + y * y + z * z; d = math.sqrt(d2) + 1e-9; x /= d; y /= d; z /= d; cp = x * nx + y * ny + z * nz
                if cp <= 0: continue
                cl = abs(x * ln[k, 0] + y * ln[k, 1] + z * ln[k, 2]); f = cp * cl / max(d2, .015 + la[k] * .07) * la[k] * tot / w[k] / ns
                if f * lum[k] < 1e-7: continue
                hit, tt = trace(T, ox, oy, oz, x, y, z, d - .012, True, st)
                if hit < 0: a += f * lr[k, 0]; b += f * lr[k, 1]; c += f * lr[k, 2]
        cs = sd[0] * nx + sd[1] * ny + sd[2] * nz
        if cs > 0 and nsun > 0:
            vis = 0; h = (i * 40503 + 77) & 0xffffffff
            for s in range(nsun):
                h = (h * 1664525 + 1013904223) & 0xffffffff; r0 = h / 4294967296.; an = (s + r0) * 2.39996; rr = math.sqrt((s + .5) / nsun) * sr; x = sd[0] + math.cos(an) * rr; z = sd[2] + math.sin(an) * rr; y = sd[1]; d = math.sqrt(x * x + y * y + z * z); hit, tt = trace(T, ox, oy, oz, x / d, y / d, z / d, 1e9, True, st)
                if hit < 0: vis += 1
            f = vis / nsun * cs; a += f * sc[0]; b += f * sc[1]; c += f * sc[2]
        out[i, 0] = a; out[i, 1] = b; out[i, 2] = c
    return out
@njit(parallel=True, fastmath=True, cache=True)
def gather(T, ng, alb, KD, TC, VI, P, N, G, E0, E1, EV, ns, seed):
    n = len(P); out = np.zeros((n, 3), np.float32); bad = np.zeros(n, np.float32); v0 = T[6]; e1 = T[7]; e2 = T[8]
    for i in prange(n):
        st = np.zeros(96, np.int32); h = ((i + seed * 7919) * 2654435761) & 0xffffffff; h = (h ^ (h >> 15)) * 2246822519 & 0xffffffff; o1 = h / 4294967296.; h = (h ^ (h >> 13)) * 3266489917 & 0xffffffff; o2 = h / 4294967296.; nx = N[i, 0]; ny = N[i, 1]; nz = N[i, 2]; ox = P[i, 0] + G[i, 0] * .003; oy = P[i, 1] + G[i, 1] * .003; oz = P[i, 2] + G[i, 2] * .003
        sg = 1. if nz >= 0 else -1.; aa = -1 / (sg + nz); bb = nx * ny * aa; tx = 1 + sg * nx * nx * aa; ty = sg * bb; tz = -sg * nx; bx = bb; by = sg + ny * ny * aa; bz = -ny; a = b = c = 0.; nb = 0
        for s in range(ns):
            u = (s + o1) / ns; v = (s * .6180339887498949 + o2) % 1.; r = math.sqrt(u); f = v * 6.283185307; x = r * math.cos(f); y = r * math.sin(f); z = math.sqrt(max(0., 1 - u)); dx = tx * x + bx * y + nx * z; dy = ty * x + by * y + ny * z; dz = tz * x + bz * y + nz * z
            hit, t = trace(T, ox, oy, oz, dx, dy, dz, 1e9, False, st)
            if hit < 0: continue
            if ng[hit, 0] * dx + ng[hit, 1] * dy + ng[hit, 2] * dz > 0: nb += 1; continue
            k = KD[hit]
            if k == 3: continue
            px = ox + dx * t - v0[hit, 0]; py = oy + dy * t - v0[hit, 1]; pz = oz + dz * t - v0[hit, 2]; d00 = d01 = d11 = d20 = d21 = 0.
            for q in range(3):
                ee = e1[hit, q]; ff = e2[hit, q]; pp = px if q == 0 else py if q == 1 else pz; d00 += ee * ee; d01 += ee * ff; d11 += ff * ff; d20 += pp * ee; d21 += pp * ff
            de = d00 * d11 - d01 * d01
            if abs(de) < 1e-18: continue
            w1 = min(1., max(0., (d11 * d20 - d01 * d21) / de)); w2 = min(1., max(0., (d00 * d21 - d01 * d20) / de)); w0 = 1 - w1 - w2
            if k == 2:
                i0 = VI[hit, 0]; i1 = VI[hit, 1]; i2 = VI[hit, 2]; a += alb[hit, 0] * (EV[i0, 0] * w0 + EV[i1, 0] * w1 + EV[i2, 0] * w2); b += alb[hit, 1] * (EV[i0, 1] * w0 + EV[i1, 1] * w1 + EV[i2, 1] * w2); c += alb[hit, 2] * (EV[i0, 2] * w0 + EV[i1, 2] * w1 + EV[i2, 2] * w2)
            else:
                E = E0 if k == 0 else E1; X = int(TC[hit, 0, 0] * w0 + TC[hit, 1, 0] * w1 + TC[hit, 2, 0] * w2); Y = int(TC[hit, 0, 1] * w0 + TC[hit, 1, 1] * w1 + TC[hit, 2, 1] * w2); X = min(E.shape[1] - 1, max(0, X)); Y = min(E.shape[0] - 1, max(0, Y)); a += alb[hit, 0] * E[Y, X, 0]; b += alb[hit, 1] * E[Y, X, 1]; c += alb[hit, 2] * E[Y, X, 2]
        out[i, 0] = a / ns; out[i, 1] = b / ns; out[i, 2] = c / ns; bad[i] = nb / ns
    return out, bad
@njit(parallel=True, fastmath=True, cache=True)
def blur(E, ok, pos, nor, R, sp, sl):
    H, W = ok.shape; O = E.copy()
    for y in prange(H):
        for x in range(W):
            if not ok[y, x]: continue
            l = math.log(1e-3 + E[y, x, 0] + E[y, x, 1] + E[y, x, 2]); s0 = s1 = s2 = 0.; sw = 0.
            for j in range(max(0, y - R), min(H, y + R + 1)):
                for i in range(max(0, x - R), min(W, x + R + 1)):
                    if not ok[j, i]: continue
                    d = (pos[y, x, 0] - pos[j, i, 0]) ** 2 + (pos[y, x, 1] - pos[j, i, 1]) ** 2 + (pos[y, x, 2] - pos[j, i, 2]) ** 2; c = nor[y, x, 0] * nor[j, i, 0] + nor[y, x, 1] * nor[j, i, 1] + nor[y, x, 2] * nor[j, i, 2]
                    if c < .8 or d > 9 * sp * sp: continue
                    q = math.log(1e-3 + E[j, i, 0] + E[j, i, 1] + E[j, i, 2]) - l; w = math.exp(-d / (2 * sp * sp) - q * q / (2 * sl * sl)) * c ** 8; sw += w; s0 += w * E[j, i, 0]; s1 += w * E[j, i, 1]; s2 += w * E[j, i, 2]
            if sw > 0: O[y, x, 0] = s0 / sw; O[y, x, 1] = s1 / sw; O[y, x, 2] = s2 / sw
    return O
def fill(E, ok, it=64):
    E = E.copy(); ok = ok.copy()
    for _ in range(it):
        if ok.all(): break
        s = np.zeros_like(E); c = np.zeros(ok.shape, np.float32)
        for dy, dx in ((0, 1), (1, 0), (0, -1), (-1, 0), (1, 1), (-1, 1), (1, -1), (-1, -1)): r = np.roll(ok, (dy, dx), (0, 1)); c += r; s += np.roll(E, (dy, dx), (0, 1)) * r[..., None]
        m = ~ok & (c > 0); E[m] = s[m] / c[m][:, None]; ok |= m
    return E
def split(E):
    out = []
    for g in (0, 1): W, H = LM[g][:2]; im = np.zeros((H, W, 3), np.float32); im[LM[g][3]] = E[cut[g]:cut[g + 1]]; out.append(im)
    return out[0], out[1], E[cut[2]:].astype(np.float32)
D = direct(T, PP, PN, PG, lv, lr, ln, la, lc, max(16, int(96 * Q)), max(4, int(32 * Q)), SDIR, SUN, .011); say('прямой свет')
def sweepE(X):  # подчистка шума между отскоками
    a, b, v = split(X); return blur(a, LM[0][3], LM[0][4], LM[0][5], 2, .16, .7), blur(b, LM[1][3], LM[1][4], LM[1][5], 2, .16, .7), v
IND = np.zeros_like(D); bad = None
for p, ns in enumerate([max(12, int(40 * Q)), max(12, int(40 * Q)), max(12, int(48 * Q)), max(24, int(256 * Q))]): IND, bad = gather(T, S.ng, S.alb, KD, TC, VI, PP, PN, PG, *sweepE(D + IND), ns, p + 1); say('отскок', p + 1, 'среднее', IND.mean(0).round(3))
bd = bad > .3; say('скрытых точек', bd.sum(), [int(bd[cut[i]:cut[i + 1]].sum()) for i in range(3)], {n: round(float(bd[cut[2] + o['v0']:cut[2] + o['v0'] + len(o['P'])].mean()), 2) for n, o in B.items() if o['vx']}); d0, d1, dv = split(D); i0, i1, iv = split(IND); b0, b1, bv = split(np.repeat(bd[:, None], 3, 1).astype(np.float32)); OUT = []
for g, (d, i, b) in enumerate(((d0, i0, b0), (d1, i1, b1))): W, H, names, ok, pos, nor, best = LM[g]; k = ok & (b[..., 0] < .5); say('скрыто', g, {names[q]: (round(float((b[..., 0] > .5)[PID[g] == q].mean()), 2), round(float(((b[..., 0] > .5) & (best == 0))[PID[g] == q].mean()), 2)) for q in range(len(names))}); d = blur(d, k, pos, nor, 2, .10, .35); i = blur(i, k, pos, nor, 4, .30, .6); OUT.append(fill(d + i, k))
EV = dv + iv
for n, o in B.items():  # вершины внутри других тел берут свет у соседей по треугольникам
    if o['vx']:
        e = EV[o['v0']:o['v0'] + len(o['P'])]; b = bv[o['v0']:o['v0'] + len(o['P']), 0] > .5
        for _ in range(3):
            if not b.any(): break
            s = np.zeros_like(e); c = np.zeros(len(e)); I = o['I']
            for q in range(3):
                for r in (1, 2): g = ~b[I[:, (q + r) % 3]]; np.add.at(s, I[g, q], e[I[g, (q + r) % 3]]); np.add.at(c, I[g, q], 1)
            m = b & (c > 0); e[m] = (s[m] / c[m][:, None]) * .8; b = b & ~m
        o['E'] = e
np.savez('raw/museum/bake.npz', lm0=OUT[0], lm1=OUT[1], EV=EV)
import pickle; pickle.dump({n: {k: o[k] for k in ('P', 'N', 'U', 'C', 'I', 'lm', 'vx', 'light', 'show', 'hide', 'alb', 'L', 'E') if k in o} for n, o in B.items()}, open('raw/museum/geo.pkl', 'wb'))
for g in (0, 1): e = OUT[g][LM[g][3]]; say('карта', g, 'перцентили', np.percentile(e, [1, 10, 50, 90, 99, 100]).round(3))
say('вершины', np.percentile(EV, [1, 10, 50, 90, 99, 100]).round(3))
# ---- предпросмотр
@njit(parallel=True, fastmath=True, cache=True)
def view(T, ng, alb, KD, TC, VI, E0, E1, EV, lt, lrr, eye, F, R, U, k, W, H):
    im = np.zeros((H, W, 3), np.float32); v0, e1, e2 = T[6], T[7], T[8]
    for y in prange(H):
        st = np.zeros(96, np.int32)
        for x in range(W):
            a = (x + .5 - W / 2) / (H / 2) * k; b = (H / 2 - y - .5) / (H / 2) * k; d = F + R * a + U * b; d = d / math.sqrt((d ** 2).sum()); h, t = trace(T, eye[0], eye[1], eye[2], d[0], d[1], d[2], 1e9, False, st); l, tl = trace(lt, eye[0], eye[1], eye[2], d[0], d[1], d[2], t if h >= 0 else 1e9, False, st)
            if l >= 0: im[y, x] = lrr[l]; continue
            if h < 0: continue
            if ng[h, 0] * d[0] + ng[h, 1] * d[1] + ng[h, 2] * d[2] > 0: im[y, x] = (3., 0., 3.); continue
            p = eye + d * t - v0[h]; A = e1[h]; C = e2[h]; d00 = (A * A).sum(); d01 = (A * C).sum(); d11 = (C * C).sum(); d20 = (p * A).sum(); d21 = (p * C).sum(); de = d00 * d11 - d01 * d01; w1 = (d11 * d20 - d01 * d21) / de; w2 = (d00 * d21 - d01 * d20) / de; w0 = 1 - w1 - w2; q = KD[h]
            if q == 2: E = (EV[VI[h, 0]] * w0 + EV[VI[h, 1]] * w1 + EV[VI[h, 2]] * w2).astype(np.float32)
            elif q < 2: M = E0 if q == 0 else E1; X = int(TC[h, 0, 0] * w0 + TC[h, 1, 0] * w1 + TC[h, 2, 0] * w2); Y = int(TC[h, 0, 1] * w0 + TC[h, 1, 1] * w1 + TC[h, 2, 1] * w2); E = M[min(M.shape[0] - 1, max(0, Y)), min(M.shape[1] - 1, max(0, X))].astype(np.float32)
            else: continue
            im[y, x] = E * alb[h] / 3.14159
    return im
from PIL import Image
lt = Scene(np.concatenate([o['P'][o['I']] for o in B.values() if o['light']]), np.concatenate([o['C'][o['I']].mean(1) for o in B.values() if o['light']]))
W, H = 640, 360; ims = []; EV = EV.astype(np.float32); ex = float(os.environ.get('EX', 3.2)); OUT = [o.astype(np.float32) for o in OUT]
for e, y, p, f in [((2, 1.7, 13), 4, 12, 75), ((0, 1.7, 5), 0, 55, 80), ((13.5, 1.7, 0), -90, 4, 75), ((0, 1.7, 15.5), 180, 4, 75), ((-14.5, 1.7, 0), 90, 5, 75), ((0, 1.7, -15), 0, 4, 75), ((9.5, 1.7, -2), 60, 3, 75), ((-7, 1.7, 0), 135, 5, 75)]:
    im = view(S.t, S.ng, S.alb, KD, TC, VI, OUT[0], OUT[1], EV, lt.t, lt.alb, np.array(e, float), *cam(y, p), math.tan(math.radians(f) / 2), W, H) * ex; im = im * (2.51 * im + .03) / (im * (2.43 * im + .59) + .14); ims.append((np.clip(im, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8))
Image.fromarray(np.concatenate([np.concatenate(ims[i:i + 2], 1) for i in (0, 2, 4, 6)], 0)).save('tools/shots/bake.png'); say('готово')
