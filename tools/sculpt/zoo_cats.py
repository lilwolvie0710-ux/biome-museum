"""Кошачьи."""
import numpy as np
from core import Sculpt, mix, ss, hexc, solid
from quad import tune, quad, ear, horn, mouth, nostril
from registry import animal


def head_cat(S, o, s, pitch=10, iris="#c8962e", pupil="round", muzzle=1.0, earw=1.0, earh=1.0, earpoint=False, wide=1.0, eye=1.0, tuft=False, face_k=1.0):
    """Кошачья голова, s — длина головы (затылок–нос) в метрах."""
    with S.at(o, pitch=pitch, scale=s):
        w = wide
        S.bone("jaw", "head", (0, -.14, .10))
        S.bone("ear", "head", (.20 * w, .24, -.02), mirror=True)
        S.ell("skull", (0, .02, .06), (.285 * w, .265, .36), bone="head", k=.12, tag="head")
        m = muzzle
        S.tube("muzzle", [(0, -.03, .18, .205 * w, .19, .17), (0, -.075, .38 * m, .165 * w, .145, .13), (0, -.095, .535 * m, .140 * w, .105, .115)], bone="head", k=.10, tag="muzzle", cap=.8)
        S.tube("bridge", [(0, .145, .25, .115 * w, .06), (0, .070, .42 * m, .092 * w, .055), (0, .015, .575 * m, .080 * w, .040)], bone="head", k=.07, tag="head", cap=.6)
        S.ell("cheek", (.185 * w, -.10, .10), (.140, .17, .20), bone="head", k=.10, mirror=True, tag="cheek")
        S.ell("pad", (.082 * w, -.140, .535 * m), (.098, .088, .115), bone="head", k=.03, mirror=True, tag="muzzle")
        S.tube("jaw", [(0, -.215, .10, .18 * w, .085), (0, -.250, .36 * m, .130 * w, .072), (0, -.250, .52 * m, .088 * w, .060)], bone="jaw", k=.045, tag="chin")
        S.ell("brow", (.120 * w, .160, .275), (.100, .055, .12), bone="head", k=.06, mirror=True, tag="head", pitch=18)
        S.ell("nose", (0, -.018, .640 * m), (.082 * w, .046, .042), bone="head", k=.018, tag="nose")
        S.ell("nose", (0, -.062, .640 * m), (.026, .045, .028), bone="head", k=.016, tag="nose")
        nostril(S, (.040 * w, -.024, .680 * m), (.019, .012, .022))
        mouth(S, [(0, -.185, .640 * m), (.080 * w, -.212, .575 * m), (.145 * w, -.190, .43 * m), (.175 * w, -.14, .30)], .011)
        S.cut_tube("philtrum", [(0, -.078, .678 * m, .006, .012), (0, -.175, .650 * m, .006, .012)], bone="head", k=.006)
        S.eye((.142 * w, .082, .325), .056 * eye, look=(.50, .05, .86), iris=iris, pupil=pupil, lid=.25)
        if earpoint:
            ear(S, (.165 * w, .19, -.02), (.255 * w, .50 * earh, -.05), .105 * earw, face=(.35, 0, 1), th=.26, back=.05)
        else:
            ear(S, (.195 * w, .18, -.03), (.315 * w, .385 * earh, -.05), .115 * earw, face=(.45, 0, 1), th=.26, round_=True)
        if tuft:
            S.tube("eartuft", [(.255 * w, .49 * earh, -.05, .016, .016), (.275 * w, .66 * earh, -.08, .004, .004)], bone="ear", k=.02, mirror=True)


def face_cat(c, col, S, o, s, pitch, white="#efe6d6", nose="#a06a5c", line="#2a1d16", chin=True, wm=1.0):
    """Общая раскраска морды: белый подбородок, нос, губы, внутренность уха."""
    col = mix(col, white, c.tag("chin") * .9 * wm)
    col = mix(col, white, c.tag("muzzle") * ss(.0, -.35, c.n[:, 1]) * .85 * wm)
    col = mix(col, nose, ss(.45, .7, c.tag("nose")))
    return col


@animal
def lion():
    S = Sculpt("lion", voxel=.0095, tris=11000, tex=1024)
    H = 1.12
    f = tune("cat", H, legfat=1.10, fat=1.02)
    o = quad(S, f, thigh=1.0)
    o = (0, o[1] + .035, o[2] + .02)
    head_cat(S, o, .43, pitch=10, iris="#b98a2c", muzzle=1.06, wide=1.04, earw=.95)
    # грива
    S.tube("mane", [(0, .82 * H, .24 * H, .14, .12, .22), (0, .90 * H, .38 * H, .215, .20, .34), (0, .985 * H, .53 * H, .245, .225, .34), (0, 1.03 * H, .655 * H, .215, .215, .25)],
           bone=["chest", "neck1", "neck2", "head"], k=.05, tag="mane", cap=.45)
    S.ell("mane", (0, .74 * H, .46 * H), (.14, .25, .14), bone="neck1", k=.08, tag="mane")
    S.ell("tuft", (0, .315 * H, -1.03 * H), (.035, .036, .085), bone="tail4", k=.02, pitch=-10)

    def dsp(c):
        m = c.tag("mane")
        a = c.noise(9, 3, 1, stretch=(1, .55, 1)) * .030 + np.abs(c.noise(20, 2, 7, stretch=(1, .4, 1))) * .022
        return a * m
    S.disp = dsp

    def paint(c):
        col = solid(c, "#c4955a")
        col = mix(col, "#b07f45", ss(.2, .9, c.n[:, 1]) * .55)
        col = mix(col, "#e3cda2", c.belly(-.1, -.8) * .8)
        col = mix(col, "#dcc193", ss(.62, .1, c.y / H) * c.tag("leg") * .45)
        col = face_cat(c, col, S, o, .4, 12)
        m = c.tag("mane")
        n = c.noise(14, 3, 3, stretch=(1, .35, 1))
        depth = ss(.70, .48, c.z / H) + ss(.92, .66, c.y / H)
        mc = mix(solid(c, "#b57a38"), "#4a2c17", np.clip(depth * .8 + n * .35, 0, 1))
        mc = mix(mc, "#d3a05a", ss(.66, .80, c.z / H) * .6)
        col = mix(col, mc, m)
        col = mix(col, "#3a2416", c.tag("tuft"))
        col = mix(col, "#4b3423", c.tag("ear") * ss(.1, -.5, c.n[:, 2]) * .7)
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(230 / H, 26 / H, 2) * (.0012 + .0045 * c.tag("mane"))
    S.fur = .10
    S.meta = dict(kind="cat", headr=.95, headz=.10)
    return S


# ---------------------------------------------------------------- узоры
def band(u, th, soft=.08):
    """Полосы: 1 внутри полосы. th — ширина (0..0.5), массив или число."""
    f = np.abs((u % 1.0) - .5)
    return ss(th + soft, th - soft, f)


def body_u(c, H, fz, fl, warp=.6, wf=3.0, seed=0, y0=.62, y1=.44, zf=.34, zh=-.36, ym=.56):
    """Поле для поперечных полос: по торсу — z, на ногах — y (без скачка на плече), на хвосте — ось хвоста."""
    w = c.noise(wf / H, 3, seed) * warp
    z, y = c.z / H, c.y / H
    leg = c.tag("leg", "paw", "toe", "hoof") * ss(y0, y1, y)
    C = np.where(z > 0, zf, zh) * fz - ym * fl
    u = z * fz * (1 - leg) + (y * fl + C) * leg
    tail = c.tag("tail")
    u = u * (1 - tail) + (c.s("tail") / H * fl) * tail
    return u + w


@animal
def lioness():
    S = Sculpt("lioness", voxel=.0095, tris=9000, tex=1024)
    H = 1.02
    o = quad(S, tune("cat", H, fat=.98))
    head_cat(S, (0, o[1] + .03, o[2] + .01), .39, pitch=12, iris="#b98a2c", muzzle=1.04, wide=.98)
    S.ell("tuft", (0, .315 * H, -1.03 * H), (.026, .026, .06), bone="tail4", k=.02, pitch=-10)

    def paint(c):
        col = solid(c, "#c29a63")
        col = mix(col, "#ab8149", ss(.2, .9, c.n[:, 1]) * .5)
        col = mix(col, "#e8d6b2", c.belly(-.1, -.8) * .85)
        col = mix(col, "#dcc59a", ss(.60, .1, c.y / H) * c.tag("leg") * .5)
        col = face_cat(c, col, S, o, .4, 12)
        col = mix(col, "#33231a", c.tag("tuft"))
        col = mix(col, "#4b3423", c.tag("ear") * ss(.1, -.5, c.n[:, 2]) * .7)
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(230 / H, 26 / H, 2) * .0012
    S.fur = .10
    S.meta = dict(kind="cat", headr=.8, headz=.10)
    return S


@animal
def tiger():
    S = Sculpt("tiger", voxel=.0095, tris=10000, tex=1024)
    H = 1.02
    o = quad(S, tune("cat", H, fat=1.06, legfat=1.12, long=1.10))
    s = .43
    p = (0, o[1] + .02, o[2] + .02)
    head_cat(S, p, s, pitch=10, iris="#c9a23a", muzzle=1.02, wide=1.05, earw=.92)
    S.ell("ruff", (.105, p[1] - .055, p[2] + .02), (.075, .12, .085), bone="head", k=.05, mirror=True, tag="ruff")

    def paint(c):
        col = solid(c, "#d0853c")
        col = mix(col, "#b96a26", ss(.2, .9, c.n[:, 1]) * .5)
        wh = np.clip(c.belly(.05, -.6) + ss(.78, .55, c.y / H) * .0 + c.tag("leg", "paw") * ss(.15, -.5, c.n[:, 0] * np.sign(c.x)) * .8, 0, 1)
        hz = (c.z - p[2]) / s
        hy = (c.y - p[1]) / s
        head = c.tag("head", "muzzle", "chin", "cheek", "ruff", "ear", "lid", "nose")
        wh = np.maximum(wh * (1 - head), head * np.clip(c.tag("chin", "muzzle") * ss(.05, -.06, hy + .06) + c.tag("ruff") * ss(.2, -.2, hy + .1) * .9 + .75 * c.near((.150 * s, p[1] + .150 * s, p[2] + .30 * s), .048 * s, .7), 0, 1))
        col = mix(col, "#f3ebdc", wh)
        # полосы
        n = c.noise(5, 3, 4)
        u = body_u(c, H, 11.5, 13, warp=.55, wf=2.6, seed=2)
        th = .13 + .09 * c.noise(4.5, 2, 9) - .10 * ss(.35, .9, c.n[:, 1]) * 0 + .05 * n
        st = band(u, th, .05) * (1 - head) * ss(-.52, -.30, c.noise(7, 2, 21) + .1)
        # полосы на морде
        hu = np.abs(c.x) / s * 3.2 + hz * 5.5 - hy * 4.5 + c.noise(16, 2, 3) * .5
        hs = band(hu, .13, .05) * head * ss(.36, .20, hz) * (1 - c.tag("nose")) * ss(-.05, .1, np.abs(c.x) / s + hy * .4)
        st = np.maximum(st, hs)
        col = mix(col, "#1d1512", st * .95)
        col = mix(col, "#a55d52", ss(.45, .7, c.tag("nose")))
        eb = c.tag("ear") * ss(.1, -.5, c.n[:, 2])
        col = mix(col, "#1d1512", eb * .9)
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(230 / H, 26 / H, 2) * .0014
    S.fur = .10
    S.meta = dict(kind="cat", headr=.8, headz=.10)
    return S


def rosette(c, key, step, seed=0, big=1.0, warp=.0, wf=20):
    """Розетки пятнистых кошек. step(P) — расстояние между пятнами в метрах."""
    d, d2, ID, _ = c.spots(key, step, seed, warp=warp, wf=wf)
    n = c.noise(wf * 1.7, 2, seed + 5)
    r = .335 * big * (.85 + .3 * ID)
    ring = ss(.115, .055, np.abs(d - r)) * ss(-.42, -.12, n + .10)
    inner = ss(r, r - .1, d)
    spot = ss(.33, .25, d + n * .10)
    dot = ss(.085, .045, d) * (ID > .5)
    return ring, inner, spot, dot


@animal
def jaguar():
    S = Sculpt("jaguar", voxel=.0075, tris=9500, tex=1024)
    H = .74
    o = quad(S, tune("cat", H, fat=1.15, legfat=1.22, long=1.05, leg=.93))
    s = .335
    p = (0, o[1] + .02, o[2] + .015)
    head_cat(S, p, s, pitch=12, iris="#c2a03a", muzzle=1.0, wide=1.12, earw=.85)

    def paint(c):
        col = solid(c, "#cf9448")
        col = mix(col, "#bd7f35", ss(.2, .9, c.n[:, 1]) * .5)
        col = mix(col, "#f1e7d2", c.belly(.0, -.7))
        head = c.tag("head", "muzzle", "chin", "cheek", "ear", "lid", "nose")
        col = mix(col, "#efe4cf", head * c.tag("chin", "muzzle") * ss(.0, -.4, c.n[:, 1]))
        ring, inner, spot, dot = rosette(c, "a", lambda P: .098, 3, 1.12, warp=.014, wf=16)
        leg = np.clip(c.tag("leg", "paw", "toe", "tail") * ss(.62, .40, c.y / H) + c.tag("tail"), 0, 1)
        _, _, sp2, _ = rosette(c, "b", lambda P: .055, 5, warp=.008, wf=26)
        _, _, sp3, _ = rosette(c, "c", lambda P: .026, 8)
        bl = c.belly(-.2, -.7)
        pat = np.maximum(ring, dot) * (1 - leg) * (1 - head) * (1 - bl)
        col = mix(col, "#a86e2c", inner * .45 * (1 - leg) * (1 - head) * (1 - bl))
        pat = np.maximum(pat, sp2 * np.clip(leg + bl, 0, 1) * (1 - head))
        pat = np.maximum(pat, sp3 * head * ss(.52, .30, (c.z - p[2]) / s))
        col = mix(col, "#1c1410", pat * .95)
        col = mix(col, "#7d4a42", ss(.45, .7, c.tag("nose")))
        col = mix(col, "#1c1410", c.tag("ear") * ss(.1, -.5, c.n[:, 2]) * .85)
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(230 / H, 26 / H, 2) * .0009
    S.fur = .08
    S.meta = dict(kind="cat", headr=.62, headz=.08)
    return S


@animal
def snow_leopard():
    S = Sculpt("snow_leopard", voxel=.0075, tris=9500, tex=1024)
    H = .62
    f = tune("cat", H, fat=1.22, legfat=1.25, long=1.12, leg=.92)
    f["tail"] = [(-.60 * H, .82 * H), (-.86 * H, .60 * H), (-1.10 * H, .34 * H), (-1.38 * H, .22 * H), (-1.66 * H, .30 * H), (-1.86 * H, .46 * H)]
    f["tailr"] = [v * H for v in (.060, .070, .080, .088, .092, .070)]
    f["paw"] = tuple(v * 1.25 for v in f["paw"])
    o = quad(S, f)
    s = .285
    p = (0, o[1] + .015, o[2] + .01)
    head_cat(S, p, s, pitch=12, iris="#a9b8a0", muzzle=.94, wide=1.08, earw=.9, earh=.92)
    S.ell("ruff", (.07, p[1] - .035, p[2] + .01), (.055, .08, .06), bone="head", k=.04, mirror=True, tag="ruff")

    def paint(c):
        col = solid(c, "#c9c4b8")
        col = mix(col, "#aaa294", ss(.2, .9, c.n[:, 1]) * .6)
        col = mix(col, "#f4f1ea", c.belly(.15, -.6))
        head = c.tag("head", "muzzle", "chin", "cheek", "ear", "lid", "nose", "ruff")
        col = mix(col, "#f2efe8", head * c.tag("chin", "muzzle", "ruff") * ss(.1, -.4, c.n[:, 1]))
        ring, inner, spot, dot = rosette(c, "a", lambda P: .104, 13, 1.10, warp=.018, wf=15)
        tail = c.tag("tail")
        leg = np.clip(c.tag("leg", "paw", "toe") * ss(.62, .40, c.y / H), 0, 1)
        _, _, sp2, _ = rosette(c, "b", lambda P: .055, 5, warp=.008, wf=26)
        _, _, sp3, _ = rosette(c, "c", lambda P: .024, 8)
        bl = c.belly(-.1, -.6)
        pat = ring * (1 - leg) * (1 - head) * (1 - bl) * (1 - tail)
        col = mix(col, "#8f887b", inner * .5 * (1 - leg) * (1 - head) * (1 - bl) * (1 - tail))
        pat = np.maximum(pat, sp2 * leg * (1 - head) * (1 - bl) * .8)
        pat = np.maximum(pat, sp3 * head * ss(.45, .25, (c.z - p[2]) / s))
        pat = np.maximum(pat, tail * band(c.s("tail") / H * 5.5, .13, .06) * ss(-.7, .1, c.n[:, 1]))
        col = mix(col, "#36312c", pat * .82)
        col = mix(col, "#9c7068", ss(.45, .7, c.tag("nose")))
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(150 / H, 18 / H, 2) * .0018
    S.fur = .10
    S.meta = dict(kind="cat", headr=.55, headz=.07)
    return S


@animal
def cheetah():
    S = Sculpt("cheetah", voxel=.0078, tris=9000, tex=1024)
    H = .84
    o = quad(S, tune("cat", H, fat=.84, legfat=.82, leg=1.10))
    s = .27
    p = (0, o[1] + .025, o[2] + .01)
    head_cat(S, p, s, pitch=12, iris="#b07a2a", muzzle=.88, wide=1.05, earw=.85, earh=.88)

    def paint(c):
        col = solid(c, "#d6a45c")
        col = mix(col, "#f3ead6", c.belly(-.05, -.75))
        head = c.tag("head", "muzzle", "chin", "cheek", "ear", "lid", "nose")
        col = mix(col, "#f3ead6", head * c.tag("chin", "muzzle") * ss(.1, -.4, c.n[:, 1]))
        _, _, sp, _ = rosette(c, "a", lambda P: .050 - .016 * (P[:, 1] < .42 * H), 3)
        _, _, sp3, _ = rosette(c, "c", lambda P: .020, 8)
        pat = sp * (1 - head) * (1 - c.belly(-.5, -.85))
        pat = np.maximum(pat, sp3 * head * ss(.30, .12, (c.z - p[2]) / s) * .8)
        pat = np.maximum(pat, c.tag("tail") * ss(.75, .9, c.t("tail")) * band(c.s("tail") * 9, .2))
        col = mix(col, "#1c1410", pat * .95)
        # «слёзы»
        hz, hy = (c.z - p[2]) / s, (c.y - p[1]) / s
        t = ss(.030, .012, np.abs(np.abs(c.x) / s - (.100 - .02 * ss(.33, .5, hz)))) * ss(.33, .38, hz) * ss(.60, .52, hz) * head
        col = mix(col, "#1c1410", t * .9)
        col = mix(col, "#2b1d18", ss(.45, .7, c.tag("nose")))
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(230 / H, 26 / H, 2) * .0009
    S.fur = .08
    S.meta = dict(kind="cat", headr=.55, headz=.07)
    return S


@animal
def lynx():
    S = Sculpt("lynx", voxel=.0068, tris=9000, tex=1024)
    H = .62
    f = tune("cat", H, fat=1.10, legfat=1.10, leg=1.06, long=.92, tail=[(-.52, .84), (-.62, .80), (-.70, .72)], tailr=[.05, .052, .045])
    f["paw"] = tuple(v * 1.25 for v in f["paw"])
    o = quad(S, f)
    s = .255
    p = (0, o[1] + .02, o[2] + .01)
    head_cat(S, p, s, pitch=10, iris="#c3a34a", muzzle=.90, wide=1.08, earw=1.0, earh=1.05, earpoint=True, tuft=True)
    S.tube("ruff", [(.058, p[1] - .005, p[2] + .022, .024, .042), (.070, p[1] - .060, p[2] + .026, .022, .036), (.066, p[1] - .118, p[2] + .034, .006, .010)], bone="head", k=.035, mirror=True)

    def paint(c):
        col = solid(c, "#b59a78")
        col = mix(col, "#9a7a55", ss(.2, .9, c.n[:, 1]) * .55)
        col = mix(col, "#efe6d6", c.belly(.05, -.65))
        head = c.tag("head", "muzzle", "chin", "cheek", "ear", "lid", "nose", "ruff")
        col = mix(col, "#efe6d6", np.clip(head * c.tag("chin", "muzzle") * ss(.2, -.3, c.n[:, 1]) + c.tag("ruff") * .5, 0, 1))
        _, _, sp, _ = rosette(c, "a", lambda P: .052, 3)
        pat = sp * (1 - head) * (1 - c.belly(-.3, -.75)) * .75
        pat = np.maximum(pat, c.tag("tail") * ss(.60, .72, c.t("tail")))
        pat = np.maximum(pat, c.tag("eartuft"))
        pat = np.maximum(pat, c.tag("ruff") * band(c.t("ruff") * 2.2 + .2, .12) * .7)
        col = mix(col, "#2a211b", pat * .9)
        col = mix(col, "#8a5a50", ss(.45, .7, c.tag("nose")))
        col = mix(col, "#2a211b", c.tag("ear") * ss(.1, -.5, c.n[:, 2]) * .7)
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(150 / H, 18 / H, 2) * .0016
    S.fur = .12
    S.meta = dict(kind="cat", headr=.55, headz=.07)
    return S


@animal
def smilodon():
    S = Sculpt("smilodon", voxel=.0095, tris=10000, tex=1024)
    H = 1.08
    o = quad(S, tune("cat", H, fat=1.16, legfat=1.28, long=1.0, leg=.95, tail=[(-.56, .83), (-.66, .74), (-.74, .60)], tailr=[.045, .038, .026]), shoulder=1.1)
    s = .46
    p = (0, o[1] + .02, o[2] + .02)
    head_cat(S, p, s, pitch=8, iris="#b98a2c", muzzle=1.10, wide=1.0, earw=.8)
    with S.at(p, pitch=8, scale=s):
        S.tube("fang", [(.098, -.14, .60, .034, .048), (.104, -.36, .640, .028, .042), (.100, -.64, .570, .007, .011)], bone="head", k=.004, mirror=True, cap=.6)

    def paint(c):
        col = solid(c, "#b98d5a")
        col = mix(col, "#94693c", ss(.2, .9, c.n[:, 1]) * .6)
        col = mix(col, "#e2cfa9", c.belly(-.05, -.75) * .85)
        col = face_cat(c, col, S, o, s, 8)
        _, _, sp, _ = rosette(c, "a", lambda P: .13, 3, warp=.02, wf=12)
        col = mix(col, "#6e4a2a", sp * .42 * (1 - c.tag("head", "muzzle", "chin")))
        col = mix(col, "#f2e6c8", c.tag("fang"))
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(200 / H, 22 / H, 2) * .0018
    S.fur = .12
    S.meta = dict(kind="cat", headr=.95, headz=.10)
    return S
