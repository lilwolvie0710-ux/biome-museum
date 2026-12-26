"""Процедурные бесшовные текстуры: python3 textures.py [имена...]  ->  public/assets/tex/<имя>_a.webp, <имя>_n.webp
_a — цвет, _n — нормаль XY + шероховатость (B)."""
import os
import sys
import time
import numpy as np
from numba import njit, prange
from PIL import Image

N = 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "public", "assets", "tex")


@njit(cache=True)
def _h(x, y, s):
    n = (x * 374761393 + y * 668265263 + s * 974711) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFFFF) / 16777216.0


@njit(parallel=True, cache=True)
def pnoise(n, per, seed, sx, sy, W):
    """Градиентный шум с периодом per*sx × per*sy. W — смещения (n,n,2) в долях плитки."""
    out = np.empty((n, n), np.float32)
    px, py = per * sx, per * sy
    for j in prange(n):
        for i in range(n):
            x = (i / n + W[j, i, 0]) * px
            y = (j / n + W[j, i, 1]) * py
            xi, yi = int(np.floor(x)), int(np.floor(y))
            fx, fy = x - xi, y - yi
            u = fx * fx * fx * (fx * (fx * 6 - 15) + 10)
            v = fy * fy * fy * (fy * (fy * 6 - 15) + 10)
            r = 0.0
            for b in range(2):
                for a in range(2):
                    g = _h((xi + a) % px, (yi + b) % py, seed) * 6.2831853
                    d = np.cos(g) * (fx - a) + np.sin(g) * (fy - b)
                    r += d * (u if a else 1 - u) * (v if b else 1 - v)
            out[j, i] = r * 1.5
    return out


ZW = np.zeros((N, N, 2), np.float32)


def noise(per, seed=0, sx=1, sy=1, W=None):
    return pnoise(N, per, seed, sx, sy, ZW if W is None else W)


def fbm(per, octv=5, gain=.5, seed=0, sx=1, sy=1, W=None):
    a, s, r = 1.0, 0.0, 0
    for o in range(octv):
        r = r + a * noise(per * 2 ** o, seed + o * 17, sx, sy, W)
        s += a
        a *= gain
    return r / s


@njit(parallel=True, cache=True)
def _worley(n, per, seed, jit, W):
    A = np.empty((n, n), np.float32)
    B = np.empty((n, n), np.float32)
    C = np.empty((n, n), np.float32)
    for j in prange(n):
        for i in range(n):
            x = (i / n + W[j, i, 0]) * per
            y = (j / n + W[j, i, 1]) * per
            xi, yi = int(np.floor(x)), int(np.floor(y))
            d1, d2, id_ = 9.0, 9.0, 0.0
            for b in range(-1, 2):
                for a in range(-1, 2):
                    cx, cy = (xi + a) % per, (yi + b) % per
                    ox = xi + a + .5 + (_h(cx, cy, seed) - .5) * jit
                    oy = yi + b + .5 + (_h(cx, cy, seed + 91) - .5) * jit
                    d = (ox - x) ** 2 + (oy - y) ** 2
                    if d < d1:
                        d2, d1 = d1, d
                        id_ = _h(cx, cy, seed + 7)
                    elif d < d2:
                        d2 = d
            A[j, i], B[j, i], C[j, i] = d1 ** .5, d2 ** .5, id_
    return A, B, C


def worley(per, seed=0, jit=.95, W=None):
    return _worley(N, per, seed, jit, ZW if W is None else W)


def warp(amp, per=4, seed=50, octv=3):
    return np.stack([fbm(per, octv, .5, seed), fbm(per, octv, .5, seed + 33)], -1).astype(np.float32) * amp


def ss(a, b, x):
    t = np.clip((x - a) / (b - a + 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


def hx(s):
    s = s.lstrip("#")
    c = np.array([int(s[i:i + 2], 16) for i in (0, 2, 4)]) / 255.
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


def ramp(x, stops):
    xs = [s[0] for s in stops]
    cs = np.array([hx(s[1]) for s in stops])
    return np.stack([np.interp(x, xs, cs[:, k]) for k in range(3)], -1).astype(np.float32)


def mixc(a, b, m):
    if isinstance(b, str):
        b = hx(b)
    return a * (1 - m[..., None]) + np.asarray(b) * m[..., None]


# ---------- штампы: травинки, листья, иголки, камешки ----------
@njit(cache=True)
def stamp(H, C, P, cols, kind, hrough, R):
    """P: x,y,угол,длина,ширина,высота,изгиб,наклон  (в долях плитки); рисуем с учётом высоты."""
    n = H.shape[0]
    for q in range(P.shape[0]):
        x0, y0, an, L, Wd, h0, bend, tilt = P[q]
        c, s = np.cos(an), np.sin(an)
        r = int((L + Wd * 2 + abs(bend) * L) * n * .75) + 2
        cx, cy = int(x0 * n), int(y0 * n)
        for dj in range(-r, r + 1):
            for di in range(-r, r + 1):
                u = (di * c + dj * s) / n / L  # вдоль -0.5..0.5
                if u < -.5 or u > .5:
                    continue
                v = (-di * s + dj * c) / n - bend * L * (u * u * 4 - 1) * .5
                t = u + .5
                if kind == 0:  # травинка
                    w = Wd * (1 - t) ** .6 * min(1.0, .55 + t * 2)
                elif kind == 1:  # лист (овал с острым концом)
                    w = Wd * (np.sin(np.pi * t ** .8)) ** .8
                elif kind == 2:  # иголка
                    w = Wd
                elif kind == 3:  # камешек
                    w = Wd * (max(0.0, 1 - (2 * u) ** 2)) ** .5
                else:  # лопастной лист
                    w = Wd * (np.sin(np.pi * t ** .8)) ** .7 * (.72 + .28 * np.cos(t * 26))
                if w <= 1e-6 or abs(v) > w:
                    continue
                e = v / w
                if kind == 3:
                    hh = h0 * (max(0.0, 1 - e * e * .999 * 1.0)) ** .5 * (max(0.0, 1 - (2 * u) ** 2)) ** .25
                elif kind == 1 or kind == 4:
                    hh = h0 * (1 + .25 * (abs(e) ** 1.5) - (.35 if abs(e) < .06 else 0.0)) + tilt * u
                else:
                    hh = h0 * (.55 + .45 * (1 - e * e)) * (.55 + .75 * t) + tilt * u
                j, i = (cy + dj) % n, (cx + di) % n
                if hh > H[j, i]:
                    H[j, i] = hh
                    sh = 1.0
                    if kind == 0:
                        sh = .55 + .60 * t
                    elif kind == 1 or kind == 4:
                        sh = .92 + .10 * abs(e) - (.16 if abs(e) < .05 else 0.0) - .10 * (abs(np.sin((t * 9 + abs(e) * 1.4) * 3.14159)) > .93)
                    elif kind == 3:
                        sh = .80 + .25 * hh / h0
                    C[j, i, 0] = cols[q, 0] * sh
                    C[j, i, 1] = cols[q, 1] * sh
                    C[j, i, 2] = cols[q, 2] * sh
                    R[j, i] = hrough


def scatter(rg, n, L, W, h, bend=.0, tilt=0.0, an=None):
    r = lambda a: rg.uniform(a[0], a[1], n) if isinstance(a, tuple) else np.full(n, a)
    ang = rg.uniform(0, 2 * np.pi, n) if an is None else rg.normal(an[0], an[1], n)
    return np.stack([rg.random(n), rg.random(n), ang, r(L), r(W), r(h), rg.normal(0, 1, n) * bend, rg.normal(0, 1, n) * tilt], 1)


def pal(rg, n, cols, var=.12):
    c = np.array([hx(x) for x in cols])
    k = c[rg.integers(0, len(c), n)] * (1 + rg.normal(0, var, (n, 1)))
    return np.clip(k * (1 + rg.normal(0, var * .25, (n, 3))), 0, 1)


def ao_from(H, k=6.0):
    from scipy.ndimage import gaussian_filter
    a = np.ones_like(H)
    for s, w in ((3, .5), (9, .35), (27, .25)):
        a -= w * np.clip((gaussian_filter(H, s, mode="wrap") - H) * k, 0, 1)
    return np.clip(a, .25, 1)


HEAVY = dict(grass=58, grass_dry=58, meadow=58, needles=60, leaves=64, moss=66, jungle=70, gravel=70, dirt=74)


def save(name, col, H, rough, bump, ao=1.0, aok=6.0, q=80):
    q = HEAVY.get(name, q)
    col = np.clip(col, 0, 1)
    if ao:
        col = col * (1 - ao + ao * ao_from(H, aok))[..., None]
    gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) * .5 * N * bump
    gy = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) * .5 * N * bump
    l = np.sqrt(gx * gx + gy * gy + 1)
    nm = np.stack([-gx / l * .5 + .5, gy / l * .5 + .5, np.broadcast_to(np.clip(rough, 0, 1), H.shape)], -1)
    s = np.where(col <= .0031308, col * 12.92, 1.055 * np.power(np.maximum(col, 1e-9), 1 / 2.4) - .055)
    rg = np.random.default_rng(1)
    s = s + (rg.random(s.shape) - .5) / 255
    os.makedirs(OUT, exist_ok=True)
    Image.fromarray((np.clip(s, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{OUT}/{name}_a.webp", quality=q, method=5)
    Image.fromarray((np.clip(nm, 0, 1) * 255 + .5).astype(np.uint8)).save(f"{OUT}/{name}_n.webp", quality=max(q - 2, 60), method=5)


REG = {}


def tex(f):
    REG[f.__name__] = f
    return f


# ================================================================ земля
def base_soil(a, b, c, seed=1, per=5):
    n = fbm(per, 7, .58, seed)
    C = ramp(n * .5 + .5, [(.25, a), (.5, b), (.78, c)])
    H = n * .012 + fbm(40, 4, .6, seed + 5) * .006
    return C, H.astype(np.float32)


def blades(cols, n=26000, L=(.035, .075), W=(.0011, .0022), soil=("#2a2114", "#3a2f1c", "#4a3d26"), seed=1, extra=None, h=(.010, .034)):
    rg = np.random.default_rng(seed)
    C, H = base_soil(*soil, seed=seed)
    R = np.full((N, N), .92, np.float32)
    P = scatter(rg, n, L, W, h, bend=.18, tilt=.004)
    m = fbm(4, 4, .5, seed + 9)
    k = pal(rg, n, cols)
    lum = 1 + .55 * m[(P[:, 1] * N).astype(int) % N, (P[:, 0] * N).astype(int) % N]
    k = np.clip(k * lum[:, None], 0, 1)
    o = np.argsort(P[:, 5])
    stamp(H, C, P[o], k[o], 0, .82, R)
    if extra:
        extra(rg, H, C, R)
    return C, H, R


@tex
def grass():
    C, H, R = blades(["#4f7a2a", "#5f8c33", "#6d9a3c", "#43691f", "#7f9f45"], seed=2)
    save("grass", C, H, R, .85, aok=22)


@tex
def grass_dry():
    C, H, R = blades(["#b39a5c", "#c9b073", "#a08848", "#8c7a40", "#d3bf86"], seed=3, soil=("#5a452c", "#6e563a", "#7d6444"), n=22000)
    save("grass_dry", C, H, R, .8, aok=20)


@tex
def meadow():
    def fl(rg, H, C, R):
        for cols, n in ((["#6f9a3c", "#86a94a"], 1500), (["#547d2c"], 1500)):
            P = scatter(rg, n, (.012, .026), (.004, .008), (.022, .040), .05, .006)
            stamp(H, C, P, pal(rg, n, cols), 1, .75, R)
    C, H, R = blades(["#5b8730", "#6d9a3c", "#4b7426", "#85a24a", "#98a85a"], seed=4, extra=fl)
    save("meadow", C, H, R, .8, aok=20)


def litter(name, cols, soil, n=2600, L=(.030, .062), W=(.009, .017), kind=1, seed=5, twigs=260, extra=None, bump=.75, aok=16):
    rg = np.random.default_rng(seed)
    C, H = base_soil(*soil, seed=seed)
    R = np.full((N, N), .95, np.float32)
    P = scatter(rg, n, L, W, (.006, .036), .10, .012)
    o = np.argsort(P[:, 5])
    k = pal(rg, n, cols, .16) * (.55 + .5 * (P[:, 5:6] / .036))
    stamp(H, C, P[o], np.clip(k[o], 0, 1), kind, .80, R)
    if twigs:
        P = scatter(rg, twigs, (.05, .14), (.0014, .0032), (.026, .042), .10, .004)
        stamp(H, C, P, pal(rg, twigs, ["#4a3826", "#5f4a32", "#3a2c1e"]), 2, .9, R)
    if extra:
        extra(rg, H, C, R)
    save(name, C, H, R, bump, aok=aok)


@tex
def leaves():
    litter("leaves", ["#8a5a2a", "#a06a30", "#6f4622", "#b5813c", "#7d5128", "#94703a"], ("#2a1d12", "#38281a", "#483422"), kind=4)


@tex
def jungle():
    litter("jungle", ["#5a4a26", "#6d5529", "#3f4a22", "#4c5f2a", "#7a5a2c", "#38451f"], ("#1f1810", "#2c2216", "#3a2d1c"), L=(.045, .095), W=(.014, .026), n=1500, seed=6)


@tex
def needles():
    def ex(rg, H, C, R):
        P = scatter(rg, 14000, (.014, .026), (.0007, .0011), (.012, .034), .10, .004)
        stamp(H, C, P, pal(rg, 14000, ["#8a5f35", "#a0713f", "#6b4827", "#7a6238"]), 2, .88, R)
        P = scatter(rg, 60, (.030, .050), (.010, .015), (.040, .055), 0, 0)
        stamp(H, C, P, pal(rg, 60, ["#6d4a2a", "#5a3c22"]), 3, .9, R)
    litter("needles", ["#5a4326", "#4a3720", "#6a4f2c"], ("#2a1e13", "#3a2a1a", "#4a3621"), n=400, L=(.018, .032), W=(.006, .010), seed=7, twigs=240, extra=ex, aok=18)


@tex
def moss():
    rg = np.random.default_rng(8)
    n = fbm(6, 6, .55, 8)
    w1, w2, wid = worley(38, 3, 1.0, warp(.012, 8))
    cl = ss(.75, .0, w1)
    H = (cl * .030 + n * .016 + np.abs(noise(110, 5)) * .010 + np.abs(noise(230, 6)) * .006).astype(np.float32)
    C = ramp(cl * .55 + n * .35 + .25 + wid * .12, [(.0, "#26301a"), (.35, "#465c26"), (.65, "#66803a"), (1.0, "#8fa254")])
    R = np.full((N, N), .95, np.float32)
    P = scatter(rg, 300, (.02, .05), (.005, .010), (.030, .046), .1, .01)
    stamp(H, C, P, pal(rg, 300, ["#7a5a2c", "#5f4824"]), 1, .85, R)
    save("moss", C, H, R, .75, aok=14)


@tex
def dirt():
    rg = np.random.default_rng(9)
    n = fbm(5, 8, .6, 9)
    C = ramp(n * .5 + .5, [(.2, "#4a3724"), (.5, "#6a5036"), (.8, "#8a6c4a")])
    H = (n * .022 + fbm(50, 4, .6, 3) * .010).astype(np.float32)
    R = np.full((N, N), .94, np.float32)
    P = scatter(rg, 900, (.008, .028), (.004, .012), (.012, .030))
    P[:, 4] = P[:, 3] * rg.uniform(.32, .48, len(P))
    stamp(H, C, P, pal(rg, 900, ["#8a7458", "#6f5c46", "#9a8468", "#5c4a38"]), 3, .85, R)
    save("dirt", C, H, R, .7, aok=14)


@tex
def mud():
    n = fbm(4, 7, .55, 10, W=warp(.05))
    m = fbm(14, 5, .5, 12)
    wet = ss(.10, -.18, n)
    C = ramp(n * .5 + .5 + m * .12, [(.2, "#2c2318"), (.5, "#463827"), (.8, "#5f4d36")])
    H = (np.maximum(n, -.12) * .035 + m * .008 * (1 - wet)).astype(np.float32)
    save("mud", mixc(C, "#1f1a12", wet * .5), H, .85 - .62 * wet, .55, aok=8)


@tex
def sand():
    W = warp(.035, 3, 51)
    r = np.sin(2 * np.pi * (np.linspace(0, 1, N, endpoint=False)[:, None] + W[..., 0]) * 18)
    rip = np.where(r > 0, r ** .8, -np.abs(r) ** 1.4) * (0.55 + .8 * fbm(4, 3, .5, 7))
    n = fbm(6, 6, .55, 11)
    g = noise(300, 3) * .5 + noise(512, 4) * .5
    C = ramp(n * .30 + .5 + rip * .10 + g * .16, [(.1, "#b88a52"), (.45, "#d3a86c"), (.75, "#e6c48c"), (1, "#f3dcae")])
    save("sand", C, (rip * .0075 + n * .006 + g * .0010).astype(np.float32), .92 + g * .05, 1.0, aok=16, ao=.6)


@tex
def sand_sea():
    n = fbm(5, 7, .55, 13)
    W = warp(.05, 3, 52)
    r = np.sin(2 * np.pi * (np.linspace(0, 1, N, endpoint=False)[:, None] * 14 + W[..., 0] * 14))
    g = noise(300, 3)
    rg = np.random.default_rng(3)
    C = ramp(n * .35 + .5 + r * .07 + g * .12, [(.1, "#b7a682"), (.5, "#d8c9a3"), (.9, "#efe5c8")])
    H = (r * .008 + n * .010).astype(np.float32)
    R = np.full((N, N), .9, np.float32)
    P = scatter(rg, 260, (.006, .020), (.003, .009), (.012, .022))
    P[:, 4] = P[:, 3] * rg.uniform(.3, .5, len(P))
    stamp(H, C, P, pal(rg, 260, ["#f0ead8", "#cbb99a", "#e8d6c0", "#a89a84"]), 3, .6, R)
    save("sand_sea", C, H, R, .8, aok=14, ao=.7)


@tex
def gravel():
    rg = np.random.default_rng(12)
    C, H = base_soil("#4a4238", "#5f564a", "#746a5c", 12)
    R = np.full((N, N), .93, np.float32)
    for n, a, b, h in ((9000, .006, .014, (.004, .012)), (2200, .016, .034, (.010, .024)), (260, .036, .066, (.022, .040))):
        P = scatter(rg, n, (a, b), .01, h)
        P[:, 4] = P[:, 3] * rg.uniform(.30, .48, n)
        stamp(H, C, P, pal(rg, n, ["#8b8378", "#a39a8c", "#6e675e", "#b8ae9e", "#7f6f60", "#59554f"], .14), 3, .82, R)
    C *= (1 + .25 * noise(180, 5))[..., None]
    save("gravel", C, H + noise(200, 6) * .0012, R, .8, aok=16)


@tex
def clay():
    W = warp(.02, 6, 53)
    a, b, i = worley(9, 4, .9, W)
    e = b - a
    n = fbm(8, 6, .55, 14)
    crack = ss(.075, .015, e)
    a2, b2, _ = worley(27, 9, .9, warp(.01, 10, 60))
    cr2 = ss(.05, .0, b2 - a2) * .5
    C = ramp(n * .3 + .5 + (i - .5) * .22, [(.1, "#9a7550"), (.5, "#bd9569"), (.9, "#d9b78a")])
    C = mixc(C, "#4a3322", np.clip(crack + cr2 * .35, 0, 1) * .85)
    H = (ss(.0, .22, e) * .030 + n * .006 - cr2 * .005).astype(np.float32)
    save("clay", C, H, .92, .55, aok=10)


@tex
def snow():
    n = fbm(3, 6, .48, 15)
    g = noise(260, 3) * .5 + noise(500, 4) * .5
    C = ramp(n * .4 + .55 + g * .05, [(.1, "#cddbe8"), (.5, "#e6eef5"), (.9, "#fbfdff")])
    save("snow", C, (n * .020 + g * .0012 + fbm(18, 3, .5, 2) * .003).astype(np.float32), .72 + g * .12, .7, aok=5, ao=.5)


@tex
def ice():
    W = warp(.05, 4, 54)
    a, b, _ = worley(6, 5, .95, W)
    a2, b2, _ = worley(15, 8, .95, warp(.04, 6, 61))
    n = fbm(4, 7, .55, 16)
    cr = ss(.035, .0, b - a) + ss(.03, .0, b2 - a2) * .5
    C = ramp(n * .5 + .5, [(.15, "#5f9ab8"), (.5, "#93c3d8"), (.85, "#d3eaf3")])
    C = mixc(C, "#f3fbff", np.clip(cr, 0, 1) * .75)
    save("ice", C, (n * .008 + cr * .004 + noise(60, 3) * .0008).astype(np.float32), .10 + .35 * ss(.0, .5, n) + cr * .3, .5, ao=.2)


def rocky(name, cols, seed, per=4, strata=0.0, lichen=None, rough=.9, bump=.62, cracks=1.0):
    W = warp(.06, 3, seed + 50)
    n = fbm(per, 8, .55, seed, W=W)
    rd = 1 - np.abs(fbm(per + 1, 6, .52, seed + 3, W=W)) * 2.2
    a, b, i = worley(7, seed, .95, warp(.07, 4, seed + 70))
    cr = ss(.05, .0, b - a) * cracks * ss(-.1, .35, fbm(5, 4, .5, seed + 31))
    yy = np.linspace(0, 1, N, endpoint=False)[:, None]
    st = np.sin(2 * np.pi * (yy + W[..., 0] * .8) * 9 + n * 1.5) * strata
    h = n * .62 + rd * .40 + (i - .5) * .16 + st * .35
    C = ramp(h * .45 + .45 + noise(140, seed + 8) * .07, [(k / (len(cols) - 1), c) for k, c in enumerate(cols)])
    H = (h * .055 - cr * .025 + fbm(40, 4, .6, seed + 9) * .010).astype(np.float32)
    C = mixc(C, np.array(hx(cols[0])) * .5, cr * .55)
    if lichen:
        l = ss(.12, .30, fbm(9, 5, .6, seed + 20))
        C = mixc(C, lichen, l * .65)
    save(name, C, H, rough, bump, aok=7)


@tex
def rock():
    rocky("rock", ["#4a4743", "#6d6963", "#8d887f", "#b0aaa0"], 21, lichen="#8f9464")


@tex
def rock_dark():
    rocky("rock_dark", ["#1f2022", "#33353a", "#4b4f56", "#6b7078"], 22)


@tex
def rock_red():
    rocky("rock_red", ["#7a3a1f", "#a8552c", "#c97844", "#e3a26a"], 23, strata=.8, cracks=.5)


@tex
def limestone():
    rocky("limestone", ["#8a7d66", "#aa9b80", "#c7b99c", "#e0d5bd"], 24, strata=.35, rough=.6)


@tex
def coral_rock():
    a, b, i = worley(18, 6, .95, warp(.03, 6, 55))
    n = fbm(5, 7, .55, 25)
    pit = ss(.30, .10, a)
    C = ramp(n * .5 + .5 + (i - .5) * .3, [(.1, "#6d5a6a"), (.4, "#a5869a"), (.6, "#c9a58c"), (.85, "#e6cfae")])
    C = mixc(C, "#6f8a4a", ss(.1, .4, fbm(7, 5, .5, 31)) * .5)
    save("coral_rock", C, (n * .04 - pit * .02).astype(np.float32), .9, .6, aok=10)


# ================================================================ кора
def bark(name, cols, seed, plates=1.0, sx=5, sy=1, deep=.05, moss=0.0, horiz=False, rough=.93):
    W = warp(.03, 4, seed + 40)
    r = 1 - np.abs(fbm(3, 5, .55, seed, sx=sx, sy=sy, W=W)) * 3.0
    r2 = 1 - np.abs(fbm(6, 4, .55, seed + 5, sx=sx, sy=sy, W=W)) * 2.6
    n = fbm(12, 5, .6, seed + 9, sx=2, sy=1)
    v = np.clip(r * .65 + r2 * .35, -1, 1)
    crack = ss(.45, .95, v)
    h = (1 - crack) * plates * deep + n * .012
    C = ramp(np.clip((1 - crack) * .62 + n * .4 + .18, 0, 1), [(k / (len(cols) - 1), c) for k, c in enumerate(cols)])
    if moss:
        m = ss(.0, .3, fbm(5, 5, .55, seed + 21)) * moss
        C = mixc(C, "#5a6b2c", m)
    save(name, C, h.astype(np.float32), rough, .42, aok=8)


@tex
def bark_oak():
    bark("bark_oak", ["#2a2119", "#4a3c2e", "#6e5b47", "#8f7a61"], 31)


@tex
def bark_pine():
    W = warp(.03, 5, 71)
    a, b, i = worley(8, 32, .8, np.stack([W[..., 0], W[..., 1]], -1))
    e = ss(.02, .20, b - a)
    n = fbm(10, 6, .6, 33, sx=1, sy=2)
    C = ramp(e * .5 + n * .35 + i * .25 + .05, [(0, "#2a1a12"), (.35, "#6a4028"), (.65, "#a5663a"), (1, "#c98f5c")])
    save("bark_pine", C, (e * .045 + i * .02 + n * .012).astype(np.float32), .92, .45, aok=8)


@tex
def bark_birch():
    rg = np.random.default_rng(34)
    n = fbm(5, 6, .55, 34, sx=1, sy=3)
    C = ramp(n * .4 + .55, [(.1, "#c9c1b2"), (.5, "#e6e0d4"), (.9, "#f7f4ec")])
    H = (n * .006).astype(np.float32)
    dark = np.zeros((N, N), np.float32)
    yy, xx = np.mgrid[0:N, 0:N] / N
    for k in range(150):
        x, y, w, h = rg.random(), rg.random(), rg.uniform(.02, .12), rg.uniform(.0014, .0045)
        big = rg.random() < .10
        if big:
            w, h = rg.uniform(.05, .11), rg.uniform(.014, .030)
        dx = np.abs((xx - x + .5) % 1 - .5) / w
        dy = np.abs((yy - y + .5) % 1 - .5) / h
        dark = np.maximum(dark, ss(1.1, .7, dx ** 2 + dy * (1 + dx * 1.5)))
    dark *= ss(-.5, .1, n + .35)
    C = mixc(C, "#1f1b18", dark * .92)
    save("bark_birch", C, H - dark * .010, .75 + dark * .15, .5, ao=.3)


@tex
def bark_smooth():
    n = fbm(4, 7, .55, 35, sx=2, sy=1)
    m = ss(.05, .25, fbm(6, 5, .5, 36))
    C = ramp(n * .5 + .5, [(.1, "#5a5348"), (.5, "#81786a"), (.9, "#a89f8e")])
    C = mixc(C, "#6a7550", m * .45)
    save("bark_smooth", C, (n * .010 + noise(40, 3, 3, 1) * .002).astype(np.float32), .85, .6, ao=.4)


@tex
def bark_palm():
    yy = np.linspace(0, 1, N, endpoint=False)[:, None]
    W = warp(.012, 6, 77)
    v = ((yy + W[..., 0]) * 9) % 1
    n = fbm(8, 6, .6, 37, sx=6, sy=1)
    ring = ss(.0, .10, v) * ss(1.0, .80, v)
    C = ramp(ring * .5 + n * .4 + .15 + v * .15, [(0, "#3a2c1e"), (.4, "#7a6348"), (.7, "#a08866"), (1, "#c4ad86")])
    save("bark_palm", C, (ring * .02 + v * .018 + n * .012).astype(np.float32), .92, .45, aok=8)


@tex
def bark_euca():
    n = fbm(3, 6, .55, 38, sx=3, sy=1, W=warp(.04, 3, 78))
    p = ss(.05, .16, n)
    f = fbm(20, 4, .55, 39, sx=4, sy=1)
    C = ramp(f * .4 + .5, [(.1, "#c4b79f"), (.5, "#ddd3bf"), (.9, "#efe8da")])
    C = mixc(C, ramp(f * .5 + .5, [(.1, "#7d5f45"), (.9, "#b08a68")]), p * .85)
    save("bark_euca", C, (p * .010 + f * .003).astype(np.float32), .78, .6, ao=.5)


# ================================================================ музей
@tex
def marble():
    W = warp(.14, 2, 81, 5)
    v = np.abs(fbm(3, 6, .55, 41, W=W))
    v2 = np.abs(fbm(5, 5, .5, 42, W=W * 1.3))
    vein = ss(.05, .0, v) * .55 + ss(.03, .0, v2) * .35
    n = fbm(3, 5, .5, 43)
    C = ramp(n * .4 + .55, [(.1, "#dcd5c8"), (.5, "#ece7dc"), (.9, "#f8f5ee")])
    C = mixc(C, "#a89a84", np.clip(vein, 0, 1) * .6)
    save("marble", C, (n * .0004).astype(np.float32), .16 + vein * .08, 1.0, ao=0)


@tex
def marble_dark():
    W = warp(.16, 2, 82, 5)
    v = np.abs(fbm(3, 6, .55, 44, W=W))
    v2 = np.abs(fbm(6, 5, .5, 45, W=W * 1.2))
    vein = ss(.030, .0, v) * .8 + ss(.02, .0, v2) * .4
    n = fbm(4, 5, .5, 46)
    C = ramp(n * .5 + .5, [(.1, "#11201f"), (.5, "#1c3230"), (.9, "#2c4a45")])
    C = mixc(C, "#d3cfb8", np.clip(vein, 0, 1) * .7)
    save("marble_dark", C, (n * .0004).astype(np.float32), .14 + vein * .06, 1.0, ao=0)


@tex
def parquet():
    rows, cols_ = 12, 4
    yy, xx = np.mgrid[0:N, 0:N] / N
    r = np.floor(yy * rows).astype(int)
    off = (r % 3) / 3 / cols_ * 1.0
    u = ((xx + off) % 1) * cols_
    c = np.floor(u).astype(int)
    rid = _hv(r * 17 + c * 5 + 3)
    fx, fy = u - c, yy * rows - r
    ed = np.minimum(np.minimum(fx, 1 - fx) * (1 / cols_), np.minimum(fy, 1 - fy) * (1 / rows))
    g = fbm(2, 6, .6, 47, sx=1, sy=14)
    k = np.zeros((N, N), np.float32)
    for z in range(6):
        k = np.where((r * 7 + c * 3) % 6 == z, np.roll(np.roll(g, z * 171, 0), z * 97, 1), k)
    C = ramp(k * .45 + .42 + rid * .28, [(.0, "#5f3a1f"), (.35, "#87562e"), (.7, "#ad7a47"), (1, "#c99a66")])
    gap = ss(.0018, .0006, ed)
    C = mixc(C, "#24150b", gap * .9)
    save("parquet", C, (-gap * .004 + k * .0007).astype(np.float32), .34 + k * .12 + gap * .4, 1.0, ao=0)


def _hv(a):
    a = (a * 2654435761) & 0xFFFFFFFF
    return ((a ^ (a >> 15)) & 0xFFFF) / 65535.


@tex
def plaster():
    n = fbm(4, 7, .55, 48)
    f = fbm(40, 4, .6, 49)
    C = ramp(n * .3 + .5 + f * .10, [(.1, "#d6cdbd"), (.5, "#e4dccd"), (.9, "#efe9dd")])
    save("plaster", C, (n * .004 + f * .0022).astype(np.float32), .9, .8, ao=.4)


def blocks(name, rows, cols_, ramp_, seed, rough, gapc, strata=.6):
    yy, xx = np.mgrid[0:N, 0:N] / N
    r = np.floor(yy * rows).astype(int)
    u = ((xx + (r % 2) * .5 / cols_) % 1) * cols_
    c = np.floor(u).astype(int)
    rid = _hv(r * 31 + c * 7 + seed)
    fx, fy = u - c, yy * rows - r
    ed = np.minimum(np.minimum(fx, 1 - fx) / cols_, np.minimum(fy, 1 - fy) / rows) + fbm(16, 3, .5, seed) * .0022
    n = fbm(5, 7, .56, seed + 1, sx=1, sy=2)
    st = fbm(3, 5, .5, seed + 4, sx=1, sy=8) * strata
    C = ramp(n * .3 + .42 + rid * .25 + st * .3, ramp_)
    gap = ss(.0055, .0020, ed)
    C = mixc(C, gapc, gap * .8)
    save(name, C, (ss(.0, .010, ed) * .014 + n * .008 + rid * .003).astype(np.float32), rough, .6, aok=9)


@tex
def sandstone():
    blocks("sandstone", 6, 3, [(.0, "#a5764a"), (.4, "#c79a68"), (.7, "#dcb786"), (1, "#ecd2a6")], 61, .92, "#6a4a2c")


@tex
def slate():
    blocks("slate", 8, 3, [(.0, "#2f3a40"), (.4, "#4a5860"), (.7, "#647580"), (1, "#8496a0")], 62, .7, "#1c2428", .8)


@tex
def planks():
    cols_ = 6
    yy, xx = np.mgrid[0:N, 0:N] / N
    c = np.floor(xx * cols_).astype(int)
    fx = xx * cols_ - c
    g = fbm(2, 6, .6, 63, sx=16, sy=1, W=warp(.01, 4, 90))
    k = np.zeros((N, N), np.float32)
    for z in range(cols_):
        k = np.where(c == z, np.roll(np.roll(g, z * 171, 0), z * 61, 1), k)
    ed = np.minimum(fx, 1 - fx) / cols_
    gap = ss(.0050, .0018, ed)
    C = ramp(k * .5 + .45 + _hv(c * 13 + 5) * .2, [(0, "#4a3523"), (.4, "#7d6146"), (.7, "#a3866a"), (1, "#c2a98c")])
    C = mixc(C, "#1a120b", gap)
    save("planks", C, (k * .008 - gap * .03).astype(np.float32), .85, .5, aok=8)


@tex
def water_n():
    """Нормаль ряби (бесшовная)."""
    h = fbm(5, 5, .55, 71) * .6 + (1 - np.abs(fbm(7, 4, .5, 72, W=warp(.05, 4, 91)))) * .4
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * N * .035
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5 * N * .035
    l = np.sqrt(gx ** 2 + gy ** 2 + 1)
    im = np.stack([-gx / l * .5 + .5, gy / l * .5 + .5, 1 / l * .5 + .5], -1)
    Image.fromarray((im * 255 + .5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).save(f"{OUT}/water_n.webp", quality=88, method=5)


@tex
def noise_rgba():
    """Общий шум для неба/облаков/каустики: R — fbm, G — хребты, B — ячейки, (512)."""
    a = fbm(4, 7, .55, 73) * .5 + .5
    b = 1 - np.abs(fbm(5, 6, .55, 74)) * 2
    w1, w2, _ = worley(9, 75, .95, warp(.03, 5, 92))
    im = np.stack([(a - a.min()) / (a.max() - a.min()), np.clip(b, 0, 1), np.clip(w2 - w1, 0, 1)], -1)
    Image.fromarray((im * 255 + .5).astype(np.uint8)).resize((512, 512), Image.LANCZOS).save(f"{OUT}/noise.webp", quality=90, method=5)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    names = sys.argv[1:] or list(REG)
    for nm in names:
        t = time.time()
        REG[nm]()
        print(nm, f"{time.time() - t:.1f}s", flush=True)
