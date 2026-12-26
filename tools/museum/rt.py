# Трассировщик: BVH + перенос света (numba).
import numpy as np, json, math
from numba import njit, prange
def load(d='raw/museum'):
    J = json.load(open(f'{d}/geo.json')); raw = open(f'{d}/geo.bin', 'rb').read(); B = {}
    for n, o in J['b'].items():
        g = lambda k, t: np.frombuffer(raw, t, o[k][1], o[k][0]).copy()
        P = g('p', np.float32).reshape(-1, 3); N = g('n', np.float32).reshape(-1, 3); U = g('u', np.float32).reshape(-1, 2); C = g('c', np.float32).reshape(-1, 3); I = g('i', np.uint32).reshape(-1, 3).astype(np.int64)
        a, b, c = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]; ng = np.cross(b - a, c - a); ar = np.linalg.norm(ng, axis=1); ok = ar > 1e-9; I = I[ok]; ng = ng[ok]; m = N[I].sum(1); f = (ng * m).sum(1) < 0; I[f] = I[f][:, ::-1]
        B[n] = dict(o, P=P, N=N, U=U, C=C, I=I, flipped=int(f.sum()))
    return J, B
@njit(cache=True)
def build(lo, hi, cen):
    n = len(cen); idx = np.arange(n); M = 2 * n; nlo = np.zeros((M, 3), np.float32); nhi = np.zeros((M, 3), np.float32); L = np.full(M, -1, np.int32); R = np.zeros(M, np.int32); S = np.zeros(M, np.int32); E = np.zeros(M, np.int32); cnt = 1; st = [0]; S[0] = 0; E[0] = n; NB = 16
    while len(st):
        k = st.pop(); s = S[k]; e = E[k]
        for a in range(3):
            l = 1e30; h = -1e30
            for i in range(s, e):
                q = idx[i]; l = min(l, lo[q, a]); h = max(h, hi[q, a])
            nlo[k, a] = l; nhi[k, a] = h
        if e - s <= 4: continue
        best = 1e30; ba = -1; bb = 0; cl = np.zeros(3); ch = np.zeros(3)
        for a in range(3):
            l = 1e30; h = -1e30
            for i in range(s, e):
                v = cen[idx[i], a]; l = min(l, v); h = max(h, v)
            cl[a] = l; ch[a] = h
            if h - l < 1e-6: continue
            bl = np.full((NB, 3), 1e30); bh = np.full((NB, 3), -1e30); bc = np.zeros(NB)
            for i in range(s, e):
                q = idx[i]; b = min(NB - 1, int((cen[q, a] - l) / (h - l) * NB)); bc[b] += 1
                for d in range(3):
                    bl[b, d] = min(bl[b, d], lo[q, d]); bh[b, d] = max(bh[b, d], hi[q, d])
            ra = np.zeros(NB); rc = np.zeros(NB); x = np.full(3, 1e30); y = np.full(3, -1e30); c = 0.
            for b in range(NB - 1, 0, -1):
                for d in range(3): x[d] = min(x[d], bl[b, d]); y[d] = max(y[d], bh[b, d])
                c += bc[b]; w = y - x; ra[b] = 0 if c == 0 else w[0] * w[1] + w[1] * w[2] + w[2] * w[0]; rc[b] = c
            x[:] = 1e30; y[:] = -1e30; c = 0.
            for b in range(NB - 1):
                for d in range(3): x[d] = min(x[d], bl[b, d]); y[d] = max(y[d], bh[b, d])
                c += bc[b]
                if c == 0 or rc[b + 1] == 0: continue
                w = y - x; v = (w[0] * w[1] + w[1] * w[2] + w[2] * w[0]) * c + ra[b + 1] * rc[b + 1]
                if v < best: best = v; ba = a; bb = b
        if ba < 0: continue
        i = s; j = e - 1
        while i <= j:
            if min(NB - 1, int((cen[idx[i], ba] - cl[ba]) / (ch[ba] - cl[ba]) * NB)) <= bb: i += 1
            else: t = idx[i]; idx[i] = idx[j]; idx[j] = t; j -= 1
        if i == s or i == e: i = (s + e) // 2
        L[k] = cnt; R[k] = cnt + 1; S[cnt] = s; E[cnt] = i; S[cnt + 1] = i; E[cnt + 1] = e; st.append(cnt); st.append(cnt + 1); cnt += 2
    return nlo[:cnt], nhi[:cnt], L[:cnt], R[:cnt], S[:cnt], E[:cnt], idx
class Scene:
    def __init__(s, V, alb):  # V: [n,3,3]
        lo = V.min(1); hi = V.max(1); nlo, nhi, L, R, S, E, idx = build(lo, hi, (lo + hi) / 2); V = V[idx].astype(np.float32); s.v0 = V[:, 0]; s.e1 = V[:, 1] - V[:, 0]; s.e2 = V[:, 2] - V[:, 0]; n = np.cross(s.e1, s.e2); s.ng = (n / np.maximum(1e-20, np.linalg.norm(n, axis=1, keepdims=True))).astype(np.float32); s.alb = alb[idx].astype(np.float32); s.idx = idx
        s.t = (nlo, nhi, L, R, S, E, s.v0.copy(), s.e1.copy(), s.e2.copy())
@njit(fastmath=True, cache=True)
def trace(T, ox, oy, oz, dx, dy, dz, tmax, anyh, stack):
    nlo, nhi, L, R, S, E, v0, e1, e2 = T
    ix = 1 / dx if abs(dx) > 1e-12 else 1e12; iy = 1 / dy if abs(dy) > 1e-12 else 1e12; iz = 1 / dz if abs(dz) > 1e-12 else 1e12; best = -1; sp = 0; stack[0] = 0; sp = 1
    while sp > 0:
        sp -= 1; k = stack[sp]
        a = (nlo[k, 0] - ox) * ix; b = (nhi[k, 0] - ox) * ix; t0 = min(a, b); t1 = max(a, b); a = (nlo[k, 1] - oy) * iy; b = (nhi[k, 1] - oy) * iy; t0 = max(t0, min(a, b)); t1 = min(t1, max(a, b)); a = (nlo[k, 2] - oz) * iz; b = (nhi[k, 2] - oz) * iz; t0 = max(t0, min(a, b)); t1 = min(t1, max(a, b))
        if t1 < max(t0, 0.) or t0 > tmax: continue
        if L[k] < 0:
            for i in range(S[k], E[k]):
                px = dy * e2[i, 2] - dz * e2[i, 1]; py = dz * e2[i, 0] - dx * e2[i, 2]; pz = dx * e2[i, 1] - dy * e2[i, 0]; det = e1[i, 0] * px + e1[i, 1] * py + e1[i, 2] * pz
                if abs(det) < 1e-12: continue
                inv = 1 / det; tx = ox - v0[i, 0]; ty = oy - v0[i, 1]; tz = oz - v0[i, 2]; u = (tx * px + ty * py + tz * pz) * inv
                if u < -1e-6 or u > 1.000001: continue
                qx = ty * e1[i, 2] - tz * e1[i, 1]; qy = tz * e1[i, 0] - tx * e1[i, 2]; qz = tx * e1[i, 1] - ty * e1[i, 0]; v = (dx * qx + dy * qy + dz * qz) * inv
                if v < -1e-6 or u + v > 1.000001: continue
                t = (e2[i, 0] * qx + e2[i, 1] * qy + e2[i, 2] * qz) * inv
                if t > 1e-4 and t < tmax:
                    tmax = t; best = i
                    if anyh: return best, tmax
        else:
            l = L[k]; r = R[k]; c = (nlo[l, 0] + nhi[l, 0] - nlo[r, 0] - nhi[r, 0]) * dx + (nlo[l, 1] + nhi[l, 1] - nlo[r, 1] - nhi[r, 1]) * dy + (nlo[l, 2] + nhi[l, 2] - nlo[r, 2] - nhi[r, 2]) * dz
            if c < 0: stack[sp] = r; stack[sp + 1] = l
            else: stack[sp] = l; stack[sp + 1] = r
            sp += 2
    return best, tmax
@njit(parallel=True, fastmath=True, cache=True)
def render(T, ng, alb, eye, F, R, U, fov, W, H):
    im = np.zeros((H, W, 3), np.float32); k = math.tan(fov / 2)
    for y in prange(H):
        st = np.zeros(96, np.int32)
        for x in range(W):
            a = (x + .5 - W / 2) / (H / 2) * k; b = (H / 2 - y - .5) / (H / 2) * k; d = F + R * a + U * b; d = d / math.sqrt((d ** 2).sum()); h, t = trace(T, eye[0], eye[1], eye[2], d[0], d[1], d[2], 1e9, False, st)
            if h < 0: im[y, x] = (.3, .5, .9); continue
            c = -(ng[h, 0] * d[0] + ng[h, 1] * d[1] + ng[h, 2] * d[2])
            if c < 0: im[y, x] = (1., 0., 1.); continue
            s = .25 + .6 * c + .15 * (ng[h, 1] * .5 + .5)
            for q in range(3): im[y, x, q] = math.sqrt(alb[h, q]) * s
    return im
def cam(yaw, pitch):
    y, p = math.radians(yaw), math.radians(pitch); F = np.array([-math.sin(y) * math.cos(p), math.sin(p), -math.cos(y) * math.cos(p)]); R = np.array([math.cos(y), 0, -math.sin(y)]); return F, R, np.cross(R, F)
def occluders(B):
    V, A = [], []
    for n, o in B.items():
        if o['light']: continue
        I = o['I']; V.append(o['P'][I]); A.append(np.asarray(o['alb'], np.float32) * o['C'][I].mean(1))
    return np.concatenate(V), np.concatenate(A)
