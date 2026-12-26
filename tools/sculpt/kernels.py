"""Быстрые ядра (numba): расстояния до примитивов, шум, растеризация.

Каждая фигура (shape) — либо трубка из сегментов с эллиптическим сечением,
либо эллипсоид. Все параметры лежат в плоских массивах, чтобы numba работала быстро.
"""
import numpy as np
from numba import njit, prange

INF = 1e9


@njit(fastmath=True, inline="always", cache=True)
def _ell(x, y, z, rx, ry, rz):
    # приближённое расстояние до эллипсоида (И. Килез)
    ax = x / rx
    ay = y / ry
    az = z / rz
    k0 = (ax * ax + ay * ay + az * az) ** 0.5
    bx = ax / rx
    by = ay / ry
    bz = az / rz
    k1 = (bx * bx + by * by + bz * bz) ** 0.5
    if k1 < 1e-9:
        return -min(rx, min(ry, rz))
    return k0 * (k0 - 1.0) / k1


@njit(fastmath=True, inline="always", cache=True)
def _smin(a, b, k):
    if k <= 0:
        return min(a, b)
    h = k - abs(a - b)
    if h < 0:
        h = 0.0
    return min(a, b) - h * h / (4.0 * k)


@njit(fastmath=True, inline="always", cache=True)
def _seg(px, py, pz, G, i):
    """G[i]: 0 тип | 1:4 a | 4:7 b | 7:10 sa | 10:13 sb | 13:16 ua | 16:19 ub |
    19:22 (rs,ru,rd)a | 22:25 (..)b | 25 cap | 26 t0 | 27 t1 | 28 s0 | 29 длина"""
    g = G[i]
    if g[0] == 1.0:
        dx = px - g[1]
        dy = py - g[2]
        dz = pz - g[3]
        x = dx * g[7] + dy * g[8] + dz * g[9]
        y = dx * g[13] + dy * g[14] + dz * g[15]
        z = dx * g[10] + dy * g[11] + dz * g[12]
        d = _ell(x, y, z, g[19], g[20], g[21])
        t = 0.5 + 0.5 * z / g[21]
        return d, min(1.0, max(0.0, t)), x, y, z
    abx = g[4] - g[1]
    aby = g[5] - g[2]
    abz = g[6] - g[3]
    L2 = abx * abx + aby * aby + abz * abz + 1e-12
    h = ((px - g[1]) * abx + (py - g[2]) * aby + (pz - g[3]) * abz) / L2
    h = min(1.0, max(0.0, h))
    k = 1.0 - h
    qx = px - (g[1] + abx * h)
    qy = py - (g[2] + aby * h)
    qz = pz - (g[3] + abz * h)
    sx = g[7] * k + g[10] * h
    sy = g[8] * k + g[11] * h
    sz = g[9] * k + g[12] * h
    ux = g[13] * k + g[16] * h
    uy = g[14] * k + g[17] * h
    uz = g[15] * k + g[18] * h
    il = 1.0 / (L2 ** 0.5)
    x = qx * sx + qy * sy + qz * sz
    y = qx * ux + qy * uy + qz * uz
    z = (qx * abx + qy * aby + qz * abz) * il
    rs = g[19] * k + g[22] * h
    ru = g[20] * k + g[23] * h if y > 0 else g[21] * k + g[24] * h
    rw = 0.5 * (rs + 0.5 * ((g[20] + g[21]) * k + (g[23] + g[24]) * h)) * g[25]
    d = _ell(x, y, z, rs, ru, rw)
    t = g[26] * k + g[27] * h
    return d, t, x, y, g[28] + g[29] * h + z


@njit(fastmath=True, cache=True)
def _shape(px, py, pz, G, i0, i1):
    best = INF
    bt = 0.0
    bx = 0.0
    by = 0.0
    bs = 0.0
    for i in range(i0, i1):
        d, t, x, y, s = _seg(px, py, pz, G, i)
        if d < best:
            best = d
            bt = t
            bx = x
            by = y
            bs = s
    return best, bt, bx, by, bs


@njit(fastmath=True, cache=True)
def sdf_point(px, py, pz, G, S0, S1, OP, K, BC, BR):
    res = INF
    for j in range(S0.shape[0]):
        # отсечение по ограничивающей сфере фигуры
        dx = px - BC[j, 0]
        dy = py - BC[j, 1]
        dz = pz - BC[j, 2]
        far = (dx * dx + dy * dy + dz * dz) ** 0.5 - BR[j]
        if OP[j] == 0:
            if far > 1.6 * (abs(res) + K[j]) and far > 0:
                continue
        else:
            if far > 1.6 * (K[j] + abs(res)) + 0.01 and far > 0:
                continue
        d, _, _, _, _ = _shape(px, py, pz, G, S0[j], S1[j])
        if OP[j] == 0:
            res = _smin(res, d, K[j])
        else:
            res = -_smin(-res, d, K[j])
    return res


@njit(parallel=True, fastmath=True, cache=True)
def sdf_many(P, G, S0, S1, OP, K, BC, BR):
    n = P.shape[0]
    out = np.empty(n, np.float32)
    for i in prange(n):
        out[i] = sdf_point(P[i, 0], P[i, 1], P[i, 2], G, S0, S1, OP, K, BC, BR)
    return out


@njit(parallel=True, fastmath=True, cache=True)
def sdf_grid(org, vox, nx, ny, nz, G, S0, S1, OP, K, BC, BR):
    D = np.empty((nx, ny, nz), np.float32)
    B = 8
    bx = (nx + B - 1) // B
    by = (ny + B - 1) // B
    bz = (nz + B - 1) // B
    rad = vox * B * 0.5 * 1.7320508
    for ib in prange(bx * by * bz):
        i = ib // (by * bz)
        r = ib - i * by * bz
        j = r // bz
        k = r - j * bz
        cx = org[0] + (i * B + (B - 1) * 0.5) * vox
        cy = org[1] + (j * B + (B - 1) * 0.5) * vox
        cz = org[2] + (k * B + (B - 1) * 0.5) * vox
        d = sdf_point(cx, cy, cz, G, S0, S1, OP, K, BC, BR)
        x1 = min(nx, (i + 1) * B)
        y1 = min(ny, (j + 1) * B)
        z1 = min(nz, (k + 1) * B)
        if abs(d) > rad * 2.6:
            for a in range(i * B, x1):
                for b in range(j * B, y1):
                    for c in range(k * B, z1):
                        D[a, b, c] = d
        else:
            for a in range(i * B, x1):
                for b in range(j * B, y1):
                    for c in range(k * B, z1):
                        D[a, b, c] = sdf_point(org[0] + a * vox, org[1] + b * vox, org[2] + c * vox,
                                               G, S0, S1, OP, K, BC, BR)
    return D


@njit(parallel=True, fastmath=True, cache=True)
def sdf_grad(P, eps, G, S0, S1, OP, K, BC, BR):
    n = P.shape[0]
    N = np.empty((n, 3), np.float32)
    d0 = np.empty(n, np.float32)
    for i in prange(n):
        x, y, z = P[i, 0], P[i, 1], P[i, 2]
        gx = sdf_point(x + eps, y, z, G, S0, S1, OP, K, BC, BR) - sdf_point(x - eps, y, z, G, S0, S1, OP, K, BC, BR)
        gy = sdf_point(x, y + eps, z, G, S0, S1, OP, K, BC, BR) - sdf_point(x, y - eps, z, G, S0, S1, OP, K, BC, BR)
        gz = sdf_point(x, y, z + eps, G, S0, S1, OP, K, BC, BR) - sdf_point(x, y, z - eps, G, S0, S1, OP, K, BC, BR)
        l = (gx * gx + gy * gy + gz * gz) ** 0.5 + 1e-12
        N[i, 0] = gx / l
        N[i, 1] = gy / l
        N[i, 2] = gz / l
        d0[i] = sdf_point(x, y, z, G, S0, S1, OP, K, BC, BR) / max(0.35, l / (2 * eps))
    return d0, N


@njit(parallel=True, fastmath=True, cache=True)
def analyze(P, h, G, S0, S1, OP, K, BC, BR):
    """Для каждой точки — 4 самые близкие фигуры: индекс, влияние, t, локальные x,y,s."""
    n = P.shape[0]
    KK = 4
    idx = np.zeros((n, KK), np.int32)
    w = np.zeros((n, KK), np.float32)
    T = np.zeros((n, KK), np.float32)
    X = np.zeros((n, KK), np.float32)
    Y = np.zeros((n, KK), np.float32)
    S = np.zeros((n, KK), np.float32)
    m = S0.shape[0]
    for i in prange(n):
        bd = np.full(KK, INF)
        for j in range(m):
            if OP[j] != 0:
                continue
            dx = P[i, 0] - BC[j, 0]
            dy = P[i, 1] - BC[j, 1]
            dz = P[i, 2] - BC[j, 2]
            far = (dx * dx + dy * dy + dz * dz) ** 0.5 - BR[j]
            if far > bd[KK - 1]:
                continue
            d, t, x, y, s = _shape(P[i, 0], P[i, 1], P[i, 2], G, S0[j], S1[j])
            if d < bd[KK - 1]:
                q = KK - 1
                while q > 0 and bd[q - 1] > d:
                    bd[q] = bd[q - 1]
                    idx[i, q] = idx[i, q - 1]
                    T[i, q] = T[i, q - 1]
                    X[i, q] = X[i, q - 1]
                    Y[i, q] = Y[i, q - 1]
                    S[i, q] = S[i, q - 1]
                    q -= 1
                bd[q] = d
                idx[i, q] = j
                T[i, q] = t
                X[i, q] = x
                Y[i, q] = y
                S[i, q] = s
        tot = 0.0
        for q in range(KK):
            e = np.exp(-(bd[q] - bd[0]) / h) if bd[q] < INF * 0.5 else 0.0
            w[i, q] = e
            tot += e
        for q in range(KK):
            w[i, q] /= tot
    return idx, w, T, X, Y, S


@njit(parallel=True, fastmath=True, cache=True)
def ao_many(P, N, dist, G, S0, S1, OP, K, BC, BR):
    n = P.shape[0]
    out = np.empty(n, np.float32)
    for i in prange(n):
        occ = 0.0
        sca = 1.0
        for q in range(1, 6):
            h = dist * q / 5.0
            d = sdf_point(P[i, 0] + N[i, 0] * h, P[i, 1] + N[i, 1] * h, P[i, 2] + N[i, 2] * h, G, S0, S1, OP, K, BC, BR)
            occ += max(0.0, (h - d)) * sca / dist
            sca *= 0.75
        out[i] = min(1.0, max(0.0, 1.0 - 0.75 * occ))
    return out


# ---------- шум ----------
@njit(fastmath=True, inline="always", cache=True)
def _h3(ix, iy, iz, seed):
    n = (ix * 374761393 + iy * 668265263 + iz * 2147483647 + seed * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    n = (n ^ (n >> 16)) & 0xFFFFFFFF
    n = (n * 2246822519) & 0xFFFFFFFF
    n = n ^ (n >> 13)
    return (n & 0xFFFFFF) / 16777215.0


@njit(fastmath=True, cache=True)
def vnoise(x, y, z, seed):
    ix = int(np.floor(x))
    iy = int(np.floor(y))
    iz = int(np.floor(z))
    fx = x - ix
    fy = y - iy
    fz = z - iz
    ux = fx * fx * fx * (fx * (fx * 6 - 15) + 10)
    uy = fy * fy * fy * (fy * (fy * 6 - 15) + 10)
    uz = fz * fz * fz * (fz * (fz * 6 - 15) + 10)
    r = 0.0
    for a in range(2):
        wa = ux if a else 1 - ux
        for b in range(2):
            wb = uy if b else 1 - uy
            for c in range(2):
                wc = uz if c else 1 - uz
                r += wa * wb * wc * _h3(ix + a, iy + b, iz + c, seed)
    return r * 2.0 - 1.0


@njit(parallel=True, fastmath=True, cache=True)
def fbm(P, freq, octaves, seed, gain):
    n = P.shape[0]
    out = np.empty(n, np.float32)
    for i in prange(n):
        a = 1.0
        f = freq
        s = 0.0
        nrm = 0.0
        for o in range(octaves):
            s += a * vnoise(P[i, 0] * f + 17.3 * o, P[i, 1] * f - 9.1 * o, P[i, 2] * f + 4.7 * o, seed + o)
            nrm += a
            a *= gain
            f *= 2.03
        out[i] = s / nrm
    return out


@njit(parallel=True, fastmath=True, cache=True)
def worley(P, freq, seed, jitter):
    """F1, F2, id ближайшей ячейки (0..1)."""
    n = P.shape[0]
    F1 = np.empty(n, np.float32)
    F2 = np.empty(n, np.float32)
    ID = np.empty(n, np.float32)
    for i in prange(n):
        x = P[i, 0] * freq
        y = P[i, 1] * freq
        z = P[i, 2] * freq
        ix = int(np.floor(x))
        iy = int(np.floor(y))
        iz = int(np.floor(z))
        a = 1e9
        b = 1e9
        cid = 0.0
        for dx in range(-1, 2):
            for dy in range(-1, 2):
                for dz in range(-1, 2):
                    cx = ix + dx
                    cy = iy + dy
                    cz = iz + dz
                    qx = cx + 0.5 + (_h3(cx, cy, cz, seed) - 0.5) * jitter - x
                    qy = cy + 0.5 + (_h3(cx, cy, cz, seed + 7) - 0.5) * jitter - y
                    qz = cz + 0.5 + (_h3(cx, cy, cz, seed + 13) - 0.5) * jitter - z
                    d = (qx * qx + qy * qy + qz * qz) ** 0.5
                    if d < a:
                        b = a
                        a = d
                        cid = _h3(cx, cy, cz, seed + 29)
                    elif d < b:
                        b = d
        F1[i] = a
        F2[i] = b
        ID[i] = cid
    return F1, F2, ID


@njit(parallel=True, fastmath=True, cache=True)
def fur_noise(idx, w, X, Y, S, fhi, flo, seed):
    """Анизотропный шум «шерсти»: вытянут вдоль оси ближайших фигур."""
    n = idx.shape[0]
    out = np.empty(n, np.float32)
    for i in prange(n):
        r = 0.0
        for q in range(4):
            if w[i, q] < 0.02:
                continue
            o = idx[i, q] * 3.17
            a = vnoise(X[i, q] * fhi + o, Y[i, q] * fhi, S[i, q] * flo, seed)
            b = vnoise(X[i, q] * fhi * 2.1 + o, Y[i, q] * fhi * 2.1, S[i, q] * flo * 2.3, seed + 5)
            r += w[i, q] * (0.65 * a + 0.35 * b)
        out[i] = r
    return out


# ---------- растеризация ----------
@njit(fastmath=True, cache=True)
def raster_uv(UV, F, W, H):
    """Для каждого текселя — номер треугольника и барицентрики."""
    tri = np.full((H, W), -1, np.int32)
    bar = np.zeros((H, W, 3), np.float32)
    best = np.full((H, W), 1e9, np.float32)
    for f in range(F.shape[0]):
        x0 = UV[F[f, 0], 0] * W
        y0 = UV[F[f, 0], 1] * H
        x1 = UV[F[f, 1], 0] * W
        y1 = UV[F[f, 1], 1] * H
        x2 = UV[F[f, 2], 0] * W
        y2 = UV[F[f, 2], 1] * H
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-12:
            continue
        a0 = max(0, int(min(x0, x1, x2) - 1.5))
        a1 = min(W - 1, int(max(x0, x1, x2) + 1.5))
        b0 = max(0, int(min(y0, y1, y2) - 1.5))
        b1 = min(H - 1, int(max(y0, y1, y2) + 1.5))
        for yy in range(b0, b1 + 1):
            for xx in range(a0, a1 + 1):
                px = xx + 0.5
                py = yy + 0.5
                l0 = ((y1 - y2) * (px - x2) + (x2 - x1) * (py - y2)) / den
                l1 = ((y2 - y0) * (px - x2) + (x0 - x2) * (py - y2)) / den
                l2 = 1 - l0 - l1
                m = min(l0, l1, l2)
                if m >= -1e-4:
                    pen = 0.0
                else:
                    # расстояние до треугольника в текселях (приблизительно) — для отступа
                    c0 = min(1.0, max(0.0, l0))
                    c1 = min(1.0, max(0.0, l1))
                    c2 = min(1.0, max(0.0, l2))
                    s = c0 + c1 + c2
                    c0 /= s
                    c1 /= s
                    c2 /= s
                    ex = c0 * x0 + c1 * x1 + c2 * x2 - px
                    ey = c0 * y0 + c1 * y1 + c2 * y2 - py
                    pen = (ex * ex + ey * ey) ** 0.5
                    if pen > 1.5:
                        continue
                if pen < best[yy, xx]:
                    best[yy, xx] = pen
                    tri[yy, xx] = f
                    if pen == 0.0:
                        bar[yy, xx, 0] = l0
                        bar[yy, xx, 1] = l1
                        bar[yy, xx, 2] = l2
                    else:
                        bar[yy, xx, 0] = c0
                        bar[yy, xx, 1] = c1
                        bar[yy, xx, 2] = c2
    return tri, bar


@njit(fastmath=True, cache=True)
def raster_view(V, F, C, N, W, H, cx, cy, scale, R, light, bg):
    """Простой z-buffer рендер для превью. V,N — мир; R — поворот камеры."""
    img = np.empty((H, W, 3), np.float32)
    img[:, :, 0] = bg[0]
    img[:, :, 1] = bg[1]
    img[:, :, 2] = bg[2]
    zb = np.full((H, W), 1e9, np.float32)
    n = V.shape[0]
    Q = np.empty((n, 3), np.float32)
    for i in range(n):
        x, y, z = V[i, 0], V[i, 1], V[i, 2]
        Q[i, 0] = W * 0.5 + (R[0, 0] * x + R[0, 1] * y + R[0, 2] * z - cx) * scale
        Q[i, 1] = H * 0.5 - (R[1, 0] * x + R[1, 1] * y + R[1, 2] * z - cy) * scale
        Q[i, 2] = -(R[2, 0] * x + R[2, 1] * y + R[2, 2] * z)
    for f in range(F.shape[0]):
        a, b, c = F[f, 0], F[f, 1], F[f, 2]
        x0, y0 = Q[a, 0], Q[a, 1]
        x1, y1 = Q[b, 0], Q[b, 1]
        x2, y2 = Q[c, 0], Q[c, 1]
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-9:
            continue
        a0 = max(0, int(min(x0, x1, x2)))
        a1 = min(W - 1, int(max(x0, x1, x2)) + 1)
        b0 = max(0, int(min(y0, y1, y2)))
        b1 = min(H - 1, int(max(y0, y1, y2)) + 1)
        for yy in range(b0, b1 + 1):
            for xx in range(a0, a1 + 1):
                px = xx + 0.5
                py = yy + 0.5
                l0 = ((y1 - y2) * (px - x2) + (x2 - x1) * (py - y2)) / den
                l1 = ((y2 - y0) * (px - x2) + (x0 - x2) * (py - y2)) / den
                l2 = 1 - l0 - l1
                if l0 < 0 or l1 < 0 or l2 < 0:
                    continue
                z = l0 * Q[a, 2] + l1 * Q[b, 2] + l2 * Q[c, 2]
                if z >= zb[yy, xx]:
                    continue
                zb[yy, xx] = z
                nx = l0 * N[a, 0] + l1 * N[b, 0] + l2 * N[c, 0]
                ny = l0 * N[a, 1] + l1 * N[b, 1] + l2 * N[c, 1]
                nz = l0 * N[a, 2] + l1 * N[b, 2] + l2 * N[c, 2]
                ln = (nx * nx + ny * ny + nz * nz) ** 0.5 + 1e-9
                nx /= ln
                ny /= ln
                nz /= ln
                dl = max(0.0, nx * light[0] + ny * light[1] + nz * light[2])
                # направление на камеру
                vz = R[2, 0] * nx + R[2, 1] * ny + R[2, 2] * nz
                rim = (1 - max(0.0, vz)) ** 3 * 0.05
                hemi = 0.36 + 0.22 * ny
                for q in range(3):
                    cc = l0 * C[a, q] + l1 * C[b, q] + l2 * C[c, q]
                    img[yy, xx, q] = cc * (hemi + 0.78 * dl) + rim * 0.5
    return img


@njit(fastmath=True, cache=True)
def poisson(V, R, order):
    """Равномерно рассыпает точки по вершинам: расстояние между i и j >= (Ri+Rj)/2."""
    acc = np.empty(V.shape[0], np.int64)
    n = 0
    for q in range(order.shape[0]):
        i = order[q]
        ok = True
        for m in range(n):
            j = acc[m]
            dx = V[i, 0] - V[j, 0]
            dy = V[i, 1] - V[j, 1]
            dz = V[i, 2] - V[j, 2]
            r = 0.5 * (R[i] + R[j])
            if dx * dx + dy * dy + dz * dz < r * r:
                ok = False
                break
        if ok:
            acc[n] = i
            n += 1
            if n > 6000:
                break
    return acc[:n].copy()
