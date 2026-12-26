"""Копытные."""
import numpy as np
from core import Sculpt, mix, ss, hexc, solid
from quad import tune, quad, ear, horn, mouth, nostril, world2head
from zoo_cats import band, body_u
from registry import animal

HEAD = ("head", "muzzle", "chin", "cheek", "ear", "lid", "nose")


def head_long(S, o, s, pitch=35, wide=1.0, deep=1.0, nosew=1.0, nosed=1.0, iris="#2a1a10", pupil="flat", eye=1.0, earb=(.115, .125, .03), eart=(.34, .24, -.06), earw=.070,
              roman=0.0, lip=0.0, nose=True, jawd=1.0, brow=1.0, eyep=(.128, .060, .32), noser=1.0, ear_=True, eyelook=(1, .08, .30), earth=.24):
    """Длинная голова копытного, s — длина (затылок–нос)."""
    with S.at(o, pitch=pitch, scale=s):
        w, d = wide, deep
        S.bone("jaw", "head", (0, -.10 * d, .12))
        S.bone("ear", "head", (earb[0] * w, earb[1], earb[2]), mirror=True)
        S.ell("skull", (0, .015, .15), (.140 * w, .150 * d, .23), bone="head", k=.08, tag="head")
        S.tube("muzzle", [(0, -.015, .26, .128 * w, .115 * d, .150 * d * jawd), (0, -.035 + roman * .04, .55, .088 * w * (.5 + .5 * nosew), (.082 + roman * .05) * d, .105 * d), (0, -.050 + roman * .02, .84, .074 * w * nosew, (.066 + roman * .03) * d * nosed, .078 * d * nosed)],
               bone="head", k=.07, tag="muzzle", cap=.75)
        S.tube("jaw", [(0, -.125 * d, .13, .105 * w, .075 * jawd), (0, -.140 * d, .48, .062 * w * nosew, .050 * jawd), (0, -.120 * d - lip * .02, .82, .050 * w * nosew, .036)], bone="jaw", k=.03, tag="chin")
        S.ell("cheek", (.075 * w, -.055 * d, .18), (.062 * w, .125 * d * jawd, .15), bone="head", k=.06, mirror=True, tag="cheek")
        S.ell("brow", (.100 * w, .098, .30), (.045, .030 * brow, .085), bone="head", k=.04, mirror=True, tag="head")
        S.ell("lip", (0, -.055 - lip * .05, .905), (.066 * w * nosew, (.060 + lip * .03) * nosed, .062), bone="head", k=.03, tag="muzzle")
        if nose:
            S.ell("nose", (0, -.022, .950), (.052 * w * nosew * noser, .036 * nosed * noser, .026 * noser), bone="head", k=.014, tag="nose")
        nostril(S, (.034 * w * nosew, -.022, .962), (.014, .017, .024))
        mouth(S, [(0, -.095 - lip * .05, .955), (.040 * w * nosew, -.103 - lip * .05, .905), (.064 * w * nosew, -.100, .80), (.078 * w, -.085, .62)], .008)
        S.eye(eyep if wide == 1 else (eyep[0] * w, eyep[1], eyep[2]), .036 * eye, look=eyelook, iris=iris, pupil=pupil, lid=.2)
        if ear_:
            ear(S, (earb[0] * w, earb[1], earb[2]), (eart[0] * w, eart[1], eart[2]), earw, face=(.4, .1, 1), th=earth, back=.03)


def ungulate(name, H, fam, pal, vox=None, tris=9000, tex=1024, s=.36, mods=None, bump=1.0, head=None, fur=.12, headr=None, quadk=None, dy=.02, dz=.0, **meta):
    S = Sculpt(name, voxel=vox or .0095 * H / 1.1, tris=tris, tex=tex)
    f = tune(fam, H, **(mods or {}))
    o = quad(S, f, **(quadk or {}))
    p = (0, o[1] + dy * H, o[2] + dz * H)
    s = s * H
    head_long(S, p, s, **(head or {}))
    S.detail = lambda c: c.furn(190 / H, 20 / H, 2) * .0014 * H * bump
    S.fur = fur
    S.meta = dict(kind="hoof", headr=headr or s * 2.1, headz=s * .35, **meta)
    S.p, S.s, S.H = p, s, H
    return S


# ---------------------------------------------------------------- лошадиные
@animal
def zebra():
    H = 1.32
    S = ungulate("zebra", H, "horse", None, s=.42, tris=10000, mods=dict(leg=.96, fat=1.02),
                 head=dict(pitch=48, wide=.98, deep=1.12, nosew=1.12, eart=(.17, .36, -.03), earw=.062, earb=(.085, .135, .02), nose=False, jawd=1.15))
    p, s = S.p, S.s
    S.tube("mane", [(0, 1.025 * H, .38 * H, .018, .045, .04), (0, 1.165 * H, .505 * H, .017, .055, .04), (0, 1.292 * H, .612 * H, .016, .050, .04), (0, 1.300 * H, .675 * H, .012, .018, .03)], bone=["neck1", "neck2", "head", "head"], k=.02, tag="mane")

    def paint(c):
        neck = c.tag("neck", "mane")
        fz = 9.0
        u = body_u(c, H, fz, 15.5, warp=.30, wf=2.2, seed=3, y0=.86, y1=.52, zh=-.42, ym=.60)
        un = .36 * fz + (c.s("neck") / H) * 9.5 + c.noise(3, 2, 5) * .3
        un = np.where(c.tag("mane") > c.tag("neck"), .36 * fz + (c.t("mane") * .30 + .10) * 9.5, un)
        u = u * (1 - neck) + un * neck
        th = .25 + .04 * c.noise(4, 2, 9)
        th = th - .20 * c.belly(-.55, -.95) * (1 - c.tag("leg"))
        st = band(u, th, .035)
        head = c.tag(*HEAD)
        hz, hy, hx = (c.z - p[2]) / s, (c.y - p[1]) / s, np.abs(c.x) / s
        ca, sa = np.cos(np.radians(48)), np.sin(np.radians(48))
        lz, ly = hz * ca - hy * sa, hz * sa + hy * ca
        uh = lz * 10.5 + np.where(ly > .02, -hx * 9, hx * 4) + c.noise(9, 2, 5) * .3
        sh = band(uh, .23, .05)
        st = st * (1 - head) + sh * head
        col = mix(solid(c, "#eee9dd"), "#16130f", st * .96)
        col = mix(col, "#1b1613", c.tag("muzzle", "chin") * ss(.74, .86, lz))
        col = mix(col, "#1b1613", c.tag("hoof"))
        col = mix(col, "#16130f", c.tag("tail") * ss(.55, .75, c.t("tail")))
        return col
    S.paint = paint
    return S


@animal
def przewalski():
    H = 1.30
    S = ungulate("przewalski", H, "horse", None, s=.44, tris=9500, mods=dict(leg=.93, fat=1.06, legfat=1.08),
                 head=dict(pitch=46, wide=1.02, deep=1.18, nosew=1.15, eart=(.15, .30, -.03), earw=.052, earb=(.085, .135, .02), nose=False, jawd=1.2))
    S.tube("mane", [(0, 1.02 * H, .38 * H, .022, .050, .04), (0, 1.160 * H, .505 * H, .020, .062, .04), (0, 1.288 * H, .612 * H, .018, .056, .04), (0, 1.296 * H, .675 * H, .012, .020, .03)], bone=["neck1", "neck2", "head", "head"], k=.02, tag="mane")
    p, s = S.p, S.s

    def paint(c):
        col = solid(c, "#c39a63")
        col = mix(col, "#a97b45", ss(.2, .95, c.n[:, 1]) * .5)
        col = mix(col, "#ecdcbd", c.belly(.0, -.7) * .9)
        col = mix(col, "#33241a", c.tag("leg") * ss(.42, .30, c.y / H))
        col = mix(col, "#2b1e16", np.clip(c.tag("mane") + c.tag("tail") * ss(.2, .5, c.t("tail")) + c.tag("hoof"), 0, 1))
        col = mix(col, "#2b1e16", ss(.018, .008, np.abs(c.x)) * c.tag("torso") * ss(.6, .9, c.n[:, 1]) * .8)
        hz, hy = (c.z - p[2]) / s, (c.y - p[1]) / s
        lz = hz * .69 - hy * .72
        col = mix(col, "#efe4cd", c.tag("muzzle", "chin") * ss(.60, .78, lz) * .9)
        col = mix(col, "#5a4a3c", c.tag("muzzle") * ss(.93, .99, lz) * .6)
        return col
    S.paint = paint
    return S


# ---------------------------------------------------------------- жираф
@animal
def giraffe():
    H = 3.05
    G = dict(torso=[(-.355, .80, .045, .04, .06), (-.29, .81, .085, .070, .15), (-.08, .805, .112, .075, .185), (.10, .835, .116, .090, .215), (.215, .885, .092, .100, .225), (.285, .885, .060, .070, .15)],
             neck=[(.205, .92, .066, .080, .15), (.315, 1.10, .050, .062, .090), (.43, 1.36, .039, .046, .058), (.515, 1.63, .032, .036, .042)],
             fl=[(.070, .74, .235), (.078, .585, .185), (.068, .325, .210), (.068, .085, .205), (.068, .020, .230)],
             flr=[(.042, .090), (.033, .048), (.0215, .024), (.0155, .0175), (.019, .021)],
             hl=[(.070, .76, -.255), (.082, .555, -.165), (.068, .315, -.300), (.068, .085, -.262), (.068, .020, -.242)],
             hlr=[(.050, .108), (.040, .058), (.0185, .027), (.0155, .018), (.019, .021)],
             tail=[(-.362, .82), (-.392, .70), (-.392, .54), (-.388, .42)], tailr=[.016, .0095, .008, .020], foot="hoof2", hoof=(.026, .026, .035))
    S = ungulate("giraffe", H, G, None, vox=.0165, tris=12000, s=.215, quadk=dict(neckk=.09),
                 head=dict(pitch=28, wide=.92, deep=.95, nosew=.95, eart=(.34, .20, -.05), earw=.062, eye=1.05, roman=.4, nose=False, eyep=(.122, .06, .33)), headr=1.3, dy=.0, dz=.0)
    p, s = S.p, S.s
    with S.at(p, pitch=28, scale=s):
        S.tube("ossi", [(.055, .13, .13, .026, .028), (.075, .27, .095, .019, .020), (.082, .33, .080, .030, .030)], bone="head", k=.02, mirror=True, tag="ossi")
        S.ell("bump", (0, .125, .30), (.045, .050, .06), bone="head", k=.05, tag="head")
    S.tube("mane", [(0, 1.005 * H, .20 * H, .014, .045, .03), (0, 1.40 * H, .385 * H, .014, .045, .03), (0, 1.655 * H, .478 * H, .013, .040, .03)], bone=["neck1", "neck2", "head"], k=.02, tag="mane", sub=14)

    def rad(P):
        y = P[:, 1] / H
        r = np.full(len(P), .25)
        r = np.where(y > 1.0, .20, r)
        r = np.where(y > 1.45, .13, r)
        r = np.where(y < .55, .17, r)
        r = np.where(y < .38, .11, r)
        r = np.where(y > 1.60, .07, r)
        return r

    def paint(c):
        d, d2, ID, _ = c.spots("g", rad, 4, warp=.05, wf=4)
        e = d2 - d
        patch = ss(.09, .15, e)
        y = c.y / H
        head = c.tag(*HEAD, "ossi")
        patch = patch * ss(.20, .34, y) * (1 - head * .9) * (1 - c.belly(-.6, -.9) * .7)
        col = solid(c, "#e9d5a6")
        br = mix(solid(c, "#a8672f"), "#7d4520", np.clip(ID * .8 + c.noise(3, 2, 2) * .3, 0, 1))
        br = mix(br, "#5f3318", ss(.35, .0, d) * .4)
        col = mix(col, br, patch)
        col = mix(col, "#cfa86d", head * .5)
        col = mix(col, "#eadcbd", ss(.32, .10, y))
        hz, hy = (c.z - p[2]) / s, (c.y - p[1]) / s
        lz = hz * .88 - hy * .47
        col = mix(col, "#8f7253", c.tag("muzzle", "chin") * ss(.62, .90, lz) * .6)
        col = mix(col, "#2b1e16", np.clip(c.tag("ossi") * ss(.62, .8, c.t("ossi")) + c.tag("tail") * ss(.6, .75, c.t("tail")) + c.tag("hoof"), 0, 1))
        col = mix(col, "#7a4b28", c.tag("mane"))
        return col
    S.paint = paint
    return S


# ---------------------------------------------------------------- антилопы
@animal
def oryx():
    H = 1.18
    S = ungulate("oryx", H, "deer", None, s=.34, tris=9000, mods=dict(fat=1.18, legfat=1.12, leg=.95),
                 head=dict(pitch=46, wide=1.05, deep=1.02, eart=(.36, .20, -.05), earw=.075, nosew=1.1))
    p, s = S.p, S.s
    with S.at(p, pitch=46, scale=s):
        horn(S, [(.055, .12, .13, .042, .042), (.075, .19, -.70, .034, .034), (.090, .21, -1.50, .025, .025), (.105, .15, -2.25, .010, .010)], k=.02)
    S.ell("tuft", (0, .70 * H, -.575 * H), (.03, .10, .035), bone="tail2", k=.02, tag="tuft")

    def paint(c):
        col = solid(c, "#cbbca6")
        col = mix(col, "#b9a78e", ss(.3, .9, c.n[:, 1]) * .5)
        y, z = c.y / H, c.z / H
        body = c.tag("torso", "leg") * (1 - c.tag(*HEAD))
        line = ss(.030, .015, np.abs(y - (.665 + .03 * np.sin(z * 4)))) * ss(-.42, -.34, z) * ss(.36, .28, z)
        dark = np.clip(line * body, 0, 1)
        dark = np.maximum(dark, c.tag("leg") * ss(.64, .54, y) * ss(.36, .44, y) * ss(-.30, .10, c.n[:, 2] * np.sign(z) + .2))
        col = mix(col, "#f1ebdf", c.belly(-.3, -.8) * c.tag("torso"))
        col = mix(col, "#f1ebdf", c.tag("leg") * ss(.42, .32, y))
        dark = np.maximum(dark, c.tag("leg") * ss(.02, .01, np.abs(y - .20) - .025) * ss(-.2, .5, c.n[:, 2]) * .9)
        hz, hy, hx = (c.z - p[2]) / s, (c.y - p[1]) / s, np.abs(c.x) / s
        lz, ly = hz * .69 - hy * .72, hz * .72 + hy * .69
        head = c.tag(*HEAD)
        col = mix(col, "#f4efe4", head)
        mask = ss(.075, .055, hx) * ss(.12, .2, lz) * ss(.86, .78, lz) * (ly > -.02)
        mask = np.maximum(mask, ss(.045, .028, np.abs(ly - .055 + (lz - .32) * .62)) * ss(.10, .16, lz) * ss(.66, .58, lz) * (hx > .05))
        dark = np.maximum(dark * (1 - head), mask * head)
        dark = np.maximum(dark, np.clip(c.tag("tuft") + c.tag("hoof"), 0, 1))
        col = mix(col, "#1d1815", dark * .95)
        hh = c.tag("horn")
        col = mix(col, "#2b2521", hh)
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(190 / H, 20 / H, 2) * .0014 + c.tag("horn") * np.sin(c.s("horn") * 260) * .0016 * ss(.75, .4, c.t("horn"))
    return S


@animal
def saiga():
    H = .76
    S = ungulate("saiga", H, "deer", None, s=.38, tris=8500, tex=768, mods=dict(fat=1.24, legfat=1.02, leg=.94, neck=.88),
                 head=dict(pitch=40, wide=1.10, deep=1.05, nose=False, eart=(.33, .17, -.05), earw=.075, eye=1.25, eyep=(.128, .075, .27)))
    p, s = S.p, S.s
    with S.at(p, pitch=40, scale=s):
        # знаменитый хоботок
        S.tube("snout", [(0, .040, .44, .095, .070), (0, .035, .64, .110, .092), (0, -.020, .82, .102, .088), (0, -.105, .900, .082, .052)], bone="head", k=.05, tag="snout", cap=.6)
        S.cut("nos", (.038, -.160, .925), (.030, .030, .034), bone="head", k=.012, mirror=True)
        horn(S, world2head([(.070, -.01, .20, .046, .046), (.115, .28, .17, .040, .040), (.090, .60, .06, .030, .030), (.115, .84, .10, .010, .010)], 40), k=.02)

    def paint(c):
        col = solid(c, "#c79f69")
        col = mix(col, "#ad8450", ss(.25, .9, c.n[:, 1]) * .5)
        col = mix(col, "#f2e9d8", np.clip(c.belly(.05, -.6) + c.tag("leg") * .5, 0, 1))
        col = mix(col, "#e8d9bd", c.tag("snout") * .55)
        col = mix(col, "#8d7355", c.tag("snout") * ss(.80, 1, c.t("snout")) * .8)
        h = c.tag("horn")
        col = mix(col, mix(solid(c, "#d9a862"), "#8b6135", c.t("horn")), h)
        col = mix(col, "#2a201a", c.tag("hoof"))
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(190 / H, 20 / H, 2) * .0011 + c.tag("horn") * np.sin(c.s("horn") * 420) * .0016 * ss(.9, .6, c.t("horn"))
    return S


@animal
def wildebeest():
    H = 1.32
    S = ungulate("wildebeest", H, "bull", None, s=.42, tris=9500, mods=dict(fat=.84, legfat=.78, leg=1.06, neck=1.0),
                 head=dict(pitch=52, wide=.90, deep=1.05, nosew=1.35, nosed=1.1, eart=(.42, .10, -.08), earw=.070, nose=False, roman=.4))
    p, s = S.p, S.s
    with S.at(p, pitch=52, scale=s):
        horn(S, world2head([(.045, .00, .19, .062, .056), (.22, -.03, .20, .052, .050), (.38, .02, .22, .042, .042), (.40, .24, .20, .030, .030), (.29, .38, .14, .010, .010)], 52), k=.03)
        S.tube("beard", [(0, -.18, .12, .030, .05), (0, -.24, .40, .026, .07), (0, -.20, .62, .012, .03)], bone="jaw", k=.03, tag="beard")
    S.tube("mane", [(0, .99 * H, .30 * H, .020, .045, .05), (0, 1.00 * H, .44 * H, .020, .055, .05), (0, 1.02 * H, .60 * H, .018, .055, .05)], bone=["chest", "neck1", "head"], k=.02, tag="mane")
    S.tube("beard", [(0, .70 * H, .50 * H, .022, .05), (0, .72 * H, .60 * H, .022, .07), (0, .80 * H, .68 * H, .016, .05)], bone=["neck1", "neck2", "head"], k=.03, tag="beard")

    def paint(c):
        col = solid(c, "#7d7268")
        col = mix(col, "#5c5149", ss(.2, .9, c.n[:, 1]) * .6)
        z = c.z / H
        st = band(z * 11 + c.noise(4, 2, 2) * .5, .16, .08) * ss(-.02, .12, z) * c.tag("torso", "neck") * ss(-.4, .2, c.n[:, 1] + .3)
        col = mix(col, "#2c2521", st * .75)
        head = c.tag(*HEAD)
        col = mix(col, "#2c2623", head * .85)
        col = mix(col, "#1f1a18", np.clip(c.tag("mane", "beard") + c.tag("tail") * ss(.2, .5, c.t("tail")) + c.tag("hoof"), 0, 1))
        col = mix(col, "#8d6f52", c.tag("leg") * ss(.5, .3, c.y / H) * .5)
        col = mix(col, "#4b443e", c.tag("horn") * .9)
        return col
    S.paint = paint
    return S


# ---------------------------------------------------------------- олени
def antler_red(S, sc=1.0, tines=((.18, .30), (.34, .26), (.62, .24)), spread=1.0, palm=0.0, up=1.0, r=1.0):
    """Рога благородного оленя в координатах головы (s=1)."""
    main = [(.060, .13, .08), (.16 * spread, .42 * up, -.06), (.40 * spread, .85 * up, -.22), (.50 * spread, 1.32 * up, -.14), (.42 * spread, 1.72 * up, .06)]
    rr = [.036 * r, .032 * r, .027 * r, .021 * r, .007]
    horn(S, [(x * sc, .13 + (y - .13) * sc, z * sc, q, q) for (x, y, z), q in zip(main, rr)], k=.02, sub=18)

    def pt(t):
        q = t * (len(main) - 1)
        i = min(int(q), len(main) - 2)
        u = q - i
        return np.array([main[i][k] * (1 - u) + main[i + 1][k] * u for k in range(3)])
    dirs = [np.array([.10 * spread, .25, .55]), np.array([.10 * spread, .30, .50]), np.array([.16 * spread, .35, .40]), np.array([.26 * spread, .42, -.05]), np.array([-.05, .45, .30])]
    for (t, L), d in zip(tines, dirs):
        a = pt(t)
        d = d / np.linalg.norm(d)
        m = a + d * L * .55 + np.array([0, -.03, .02])
        b = a + d * L + np.array([0, .10, .02])
        F = lambda v: (v[0] * sc, .13 + (v[1] - .13) * sc, v[2] * sc)
        horn(S, [(*F(a), .021 * r, .021 * r), (*F(m), .016 * r, .016 * r), (*F(b), .005, .005)], k=.02, sub=6)


def deer_paint(S, base, back, belly, legs, rump=None, nose="#1c1614", antler="#b79a72", neckc=None, hoofc="#1f1814", muzzle=None):
    p, s, H = S.p, S.s, S.H

    def paint(c):
        n = c.noise(6 / H, 3, 3)
        col = solid(c, base)
        col = mix(col, back, ss(.1, .9, c.n[:, 1] + n * .3) * .7)
        col = mix(col, belly, c.belly(-.1, -.75) * .85)
        if neckc:
            col = mix(col, neckc, c.tag("neck") * .9)
        col = mix(col, legs, c.tag("leg") * ss(.66, .40, c.y / H))
        if rump:
            col = mix(col, rump, ss(-.40, -.47, c.z / H + n * .02) * ss(.60, .70, c.y / H) * (1 - ss(.5, .9, c.n[:, 1])) * ss(.2, -.3, c.n[:, 2]))
        if muzzle:
            col = mix(col, muzzle, c.tag("muzzle", "chin") * .8)
        col = mix(col, nose, ss(.4, .7, c.tag("nose")))
        t = c.t("horn")
        col = mix(col, mix(solid(c, antler), "#efe2c6", ss(.6, 1, t)), c.tag("horn"))
        col = mix(col, hoofc, c.tag("hoof"))
        return col
    return paint


@animal
def red_deer():
    H = 1.24
    S = ungulate("red_deer", H, "deer", None, s=.34, tris=10500, mods=dict(fat=1.12, legfat=1.05),
                 head=dict(pitch=32, wide=1.0, eart=(.40, .18, -.08), earw=.082, noser=1.1))
    with S.at(S.p, pitch=32, scale=S.s):
        antler_red(S, sc=1.10, tines=((.04, .50), (.18, .46), (.44, .50), (.72, .46), (.88, .36)), r=1.55)
    S.tube("neck", [(0, .86 * H, .40 * H, .070 * H, .05 * H, .10 * H), (0, 1.02 * H, .50 * H, .060 * H, .05 * H, .10 * H), (0, 1.16 * H, .56 * H, .040 * H, .04 * H, .055 * H)], bone=["chest", "neck1", "neck2"], k=.06, tag="neck")
    S.paint = deer_paint(S, "#9a5f35", "#7d4824", "#c9a77c", "#7a5537", rump="#e2c79a", neckc="#6f452a", muzzle="#8a6a4c")
    S.detail = lambda c: c.furn(170 / H, 16 / H, 2) * (.0016 + .004 * c.tag("neck")) + c.tag("horn") * c.furn(500, 40, 5) * .0012
    return S


@animal
def reindeer():
    H = 1.10
    S = ungulate("reindeer", H, "deer", None, s=.37, tris=10500, mods=dict(fat=1.22, legfat=1.16, leg=.93, neck=.86, hoof=(.036, .034, .050)),
                 head=dict(pitch=36, wide=1.02, deep=1.08, nosew=1.28, nosed=1.12, eart=(.30, .17, -.06), earw=.062, nose=False))
    with S.at(S.p, pitch=36, scale=S.s):
        m = [(.055, .12, .10), (.20, .38, -.22), (.42, .80, -.42), (.46, 1.30, -.30), (.34, 1.66, .02)]
        horn(S, [(*a, r, r) for a, r in zip(m, (.050, .045, .040, .034, .012))], k=.02, sub=18)
        for a, b, c_, r in (((.10, .18, .04), (.10, .26, .42), (.04, .30, .66), .034), ((.17, .32, -.16), (.24, .42, .18), (.20, .62, .42), .032),
                            ((.44, 1.22, -.34), (.56, 1.42, -.44), (.60, 1.62, -.40), .028), ((.45, 1.42, -.20), (.50, 1.66, -.14), (.48, 1.84, -.02), .027), ((.41, .78, -.42), (.46, .86, -.60), (.46, .98, -.70), .027)):
            horn(S, [(*a, r, r), (*b, r * .9, r * .9), (*c_, r * .32, r * .32)], k=.02, sub=6)
        S.ell("horn", (.03, .32, .68), (.028, .12, .08), bone="head", k=.02, mirror=True, tag="horn")
    S.tube("beard", [(0, .72 * H, .42 * H, .045 * H, .07 * H), (0, .82 * H, .50 * H, .045 * H, .09 * H), (0, .98 * H, .56 * H, .035 * H, .05 * H)], bone=["chest", "neck1", "neck2"], k=.05, tag="neck")
    S.paint = deer_paint(S, "#857362", "#5f4d3f", "#cfc4b4", "#55453a", rump="#f0ece3", neckc="#ddd5c8", antler="#8a6d4d", muzzle="#5b4a3f")
    S.detail = lambda c: c.furn(150 / H, 14 / H, 2) * (.0022 + .005 * c.tag("neck")) + c.tag("horn") * c.furn(500, 40, 5) * .001
    return S


@animal
def moose():
    H = 1.95
    S = ungulate("moose", H, "deer", None, vox=.0145, s=.345, tris=11500, mods=dict(hump=.075, fat=1.30, legfat=1.12, leg=1.04, neck=.62, hoof=(.032, .036, .046)),
                 head=dict(pitch=40, wide=.90, deep=1.0, nosew=1.42, nosed=1.42, roman=1.2, lip=1.3, eart=(.34, .22, -.08), earw=.075, nose=False, eye=.8, eyep=(.118, .075, .27)), headr=1.35)
    p, s = S.p, S.s
    with S.at(p, pitch=40, scale=s):
        # лопаты
        horn(S, [(.060, .12, .12, .036, .036), (.26, .17, .06, .032, .032), (.44, .26, .02, .030, .030)], k=.02)
        with S.at((.44, .26, .02)):
            pass
        S.tube("horn", [(.40, .24, .04, .035, .03), (.62, .42, -.04, .15, .024), (.82, .62, -.12, .20, .022), (.98, .80, -.18, .15, .016)], bone="head", k=.03, mirror=True, tag="horn", ref=(.1, -.35, 1), cap=.4)
        for a, b in (((.50, .32, .16), (.52, .62, .46)), ((.62, .42, .12), (.70, .80, .34)), ((.92, .66, .04), (1.08, .98, .10)), ((1.0, .80, -.08), (1.18, 1.06, -.08)), ((1.02, .82, -.26), (1.20, 1.04, -.32)), ((.86, .66, -.30), (.98, .90, -.50)), ((.40, .24, .08), (.30, .40, .50))):
            m = tuple((a[i] + b[i]) / 2 + (0.02 if i == 0 else 0) for i in range(3))
            horn(S, [(*a, .026, .026), (*m, .021, .021), (*b, .007, .007)], k=.03, sub=6)
        S.tube("bell", [(0, -.20, .16, .030, .05), (0, -.38, .20, .030, .045), (0, -.55, .20, .008, .012)], bone="jaw", k=.04, tag="neck")
    S.paint = deer_paint(S, "#4e382a", "#3a281d", "#6a5140", "#9d8c78", antler="#a88b62", neckc="#3f2c20", muzzle="#5b4738")
    S.detail = lambda c: c.furn(150 / H, 14 / H, 2) * .0036 + c.tag("horn") * c.furn(300, 30, 5) * .002
    return S


@animal
def megaloceros():
    H = 1.95
    S = ungulate("megaloceros", H, "deer", None, vox=.0150, s=.30, tris=12000, mods=dict(hump=.075, fat=1.18, legfat=1.10),
                 head=dict(pitch=34, wide=1.02, eart=(.38, .16, -.08), earw=.078, noser=1.1), headr=1.7)
    p, s = S.p, S.s
    with S.at(p, pitch=34, scale=s):
        horn(S, [(.060, .12, .10, .050, .050), (.32, .30, .02, .044, .044), (.62, .42, -.04, .046, .042)], k=.02)
        S.tube("horn", [(.56, .40, -.02, .05, .04), (.95, .60, -.12, .24, .030), (1.40, .92, -.26, .33, .026), (1.85, 1.34, -.36, .26, .020), (2.10, 1.62, -.36, .10, .014)], bone="head", k=.03, mirror=True, tag="horn", ref=(.1, -.35, 1), cap=.4, sub=20)
        for a, b in (((.32, .30, .06), (.42, .30, .60)), ((.90, .50, .14), (.98, .74, .62)), ((1.25, .76, .08), (1.36, 1.16, .52)), ((1.66, 1.12, -.06), (1.86, 1.62, .26)), ((2.02, 1.52, -.26), (2.36, 2.06, -.14)), ((2.06, 1.56, -.44), (2.40, 1.94, -.66)), ((1.80, 1.26, -.60), (2.06, 1.60, -1.0)), ((1.36, .92, -.56), (1.52, 1.18, -1.0))):
            m = tuple((a[i] + b[i]) / 2 + (0.03 if i == 0 else 0) for i in range(3))
            horn(S, [(*a, .040, .040), (*m, .030, .030), (*b, .008, .008)], k=.04, sub=6)
    S.paint = deer_paint(S, "#8b6a48", "#5c4028", "#d8c5a3", "#77593c", rump="#efe3c8", neckc="#cbb48f", antler="#9c7f58", muzzle="#6d5138")
    S.detail = lambda c: c.furn(150 / H, 14 / H, 2) * .0036 + c.tag("horn") * c.furn(300, 30, 5) * .002
    return S


# ---------------------------------------------------------------- полорогие
def shag(H, amp, tags, f1=7, f2=16, st=(1, .35, 1)):
    def d(c):
        m = c.tag(*tags)
        return (c.noise(f1 / H, 3, 1, stretch=st) * amp + np.abs(c.noise(f2 / H, 2, 7, stretch=st)) * amp * .8) * m
    return d


@animal
def bison():
    H = 1.75
    f = dict(torso=[(-.54, .66, .075, .06, .09), (-.42, .68, .150, .11, .23), (-.14, .68, .190, .14, .27), (.12, .74, .200, .22, .32), (.31, .74, .170, .25, .32), (.46, .68, .115, .15, .22)],
             neck=[(.40, .68, .130, .20, .22), (.54, .66, .115, .15, .19), (.66, .64, .095, .11, .12)], leg=.90)
    leg = f.pop("leg")
    S = ungulate("bison", H, "bull", None, vox=.0130, s=.33, tris=11000, mods=dict(legfat=.88, leg=leg, **f),
                 head=dict(pitch=58, wide=1.42, deep=1.15, nosew=1.0, eart=(.30, .06, -.02), earw=.055, noser=1.1, eye=.85), headr=1.35, bump=2.0, quadk=dict(shoulder=.95), dy=.02)
    p, s = S.p, S.s
    with S.at(p, pitch=58, scale=s):
        S.ell("wool", (0, .10, .10), (.20, .15, .20), bone="head", k=.06, tag="wool")
        S.tube("wool", [(0, -.16, .10, .10, .10), (0, -.42, .30, .085, .13), (0, -.62, .46, .022, .04)], bone="jaw", k=.05, tag="wool")
        horn(S, world2head([(.18, .02, .12, .075, .075), (.40, .02, .12, .066, .066), (.50, .22, .12, .046, .046), (.45, .42, .10, .012, .012)], 58), k=.02)
    S.tube("wool", [(0, .74 * H, .22 * H, .185 * H, .20 * H, .30 * H), (0, .72 * H, .40 * H, .165 * H, .20 * H, .30 * H), (0, .67 * H, .56 * H, .13 * H, .15 * H, .22 * H)], bone=["chest", "neck1", "neck2"], k=.05, tag="wool", cap=.6)
    S.tube("wool", [(.120 * H, .56 * H, .33 * H, .085 * H, .10 * H), (.122 * H, .38 * H, .30 * H, .070 * H, .080 * H), (.118 * H, .25 * H, .32 * H, .020 * H, .025 * H)], bone=["fleg1", "fleg2", "fleg2"], k=.05, mirror=True, tag="wool")
    S.disp = shag(H, .024, ("wool",))

    def paint(c):
        n = c.noise(8 / H, 3, 3, stretch=(1, .4, 1))
        col = solid(c, "#6f4c2f")
        col = mix(col, "#523621", ss(.1, .9, c.n[:, 1] + n * .4) * .5)
        w = c.tag("wool")
        wc = mix(solid(c, "#432a1a"), "#1d120c", np.clip(ss(.72, .40, c.y / H) + n * .4, 0, 1))
        wc = mix(wc, "#7a5232", ss(.86, 1.04, c.y / H) * ss(.45, .1, c.z / H) * .7)
        col = mix(col, wc, w)
        col = mix(col, "#2c1d15", c.tag("head", "muzzle", "cheek", "chin", "ear") * .85)
        col = mix(col, "#2c1d15", c.tag("leg") * ss(.40, .25, c.y / H) * .8)
        col = mix(col, "#15100e", ss(.4, .7, c.tag("nose")))
        col = mix(col, "#2e2824", np.clip(c.tag("horn") + c.tag("hoof"), 0, 1))
        col = mix(col, "#2c1d15", c.tag("tail") * ss(.6, .8, c.t("tail")))
        return col
    S.paint = paint
    return S


@animal
def yak():
    H = 1.62
    S = ungulate("yak", H, "bull", None, vox=.0125, s=.33, tris=11000, mods=dict(hump=.10, leg=.86, legfat=.95, fat=1.0, neck=.92),
                 head=dict(pitch=48, wide=1.25, deep=1.05, nosew=1.3, eart=(.36, .05, -.05), earw=.06), headr=1.3, bump=2.0)
    p, s = S.p, S.s
    S.tube("skirt", [(0, .60 * H, -.44 * H, .13 * H, .10 * H, .26 * H), (0, .58 * H, -.10 * H, .175 * H, .12 * H, .33 * H), (0, .58 * H, .22 * H, .17 * H, .12 * H, .34 * H), (0, .64 * H, .46 * H, .115 * H, .10 * H, .25 * H)], bone=["hips", "spine", "chest", "neck1"], k=.05, tag="skirt", cap=.6)
    S.tube("skirt", [(0, .80 * H, -.60 * H, .035 * H, .035 * H), (0, .58 * H, -.66 * H, .060 * H, .060 * H), (0, .34 * H, -.65 * H, .055 * H, .055 * H), (0, .20 * H, -.63 * H, .015 * H, .015 * H)], bone=["tail1", "tail2", "tail3", "tail3"], k=.03, tag="skirt")
    with S.at(p, pitch=48, scale=s):
        horn(S, world2head([(.13, .06, .10, .062, .062), (.38, .06, .10, .056, .056), (.58, .26, .16, .044, .044), (.56, .58, .10, .030, .030), (.46, .80, -.02, .010, .010)], 48), k=.02, sub=18)
        S.ell("wool", (0, .10, .12), (.13, .09, .16), bone="head", k=.05, tag="wool")
    S.disp = shag(H, .026, ("skirt",), st=(1, .22, 1))

    def paint(c):
        n = c.noise(9 / H, 3, 3, stretch=(1, .3, 1))
        col = solid(c, "#2f241e")
        col = mix(col, "#4a372a", ss(.0, .9, n + .3 * c.n[:, 1]) * .8)
        col = mix(col, "#15100e", c.tag("skirt") * ss(.55, .25, c.y / H) * .6)
        col = mix(col, "#a89a8a", c.tag("muzzle", "chin") * ss(.35, .75, ((c.z - p[2]) * .67 - (c.y - p[1]) * .74) / s) * .75)
        col = mix(col, "#15100e", ss(.4, .7, c.tag("nose")))
        col = mix(col, mix(solid(c, "#4b443c"), "#1d1916", c.t("horn")), c.tag("horn"))
        col = mix(col, "#15100e", c.tag("hoof"))
        return col
    S.paint = paint
    return S


@animal
def musk_ox():
    H = 1.38
    S = ungulate("musk_ox", H, "bull", None, vox=.0115, s=.35, tris=11000, mods=dict(hump=.10, leg=.82, legfat=.95, fat=1.02, neck=.80),
                 head=dict(pitch=52, wide=1.35, deep=1.10, nosew=1.2, eart=(.28, .02, -.05), earw=.05, nose=False), headr=1.2, bump=2.0, dy=-.02)
    p, s = S.p, S.s
    S.tube("skirt", [(0, .62 * H, -.52 * H, .13 * H, .18 * H, .32 * H), (0, .58 * H, -.14 * H, .205 * H, .20 * H, .42 * H), (0, .58 * H, .22 * H, .20 * H, .22 * H, .42 * H), (0, .62 * H, .50 * H, .135 * H, .20 * H, .32 * H)], bone=["hips", "spine", "chest", "neck1"], k=.05, tag="skirt", cap=.6)
    with S.at(p, pitch=52, scale=s):
        horn(S, [(.015, .165, .10, .070, .055), (.17, .13, .10, .075, .050), (.27, -.06, .13, .045, .040), (.32, -.20, .25, .030, .030), (.38, -.12, .40, .007, .007)], k=.012, sub=18)
    S.disp = shag(H, .026, ("skirt",), st=(1, .20, 1))

    def paint(c):
        n = c.noise(9 / H, 3, 3, stretch=(1, .25, 1))
        col = solid(c, "#46301f")
        col = mix(col, "#2a1b12", np.clip(ss(.7, .3, c.y / H) * .7 + n * .4, 0, 1))
        col = mix(col, "#a58a66", ss(.88, .98, c.y / H) * ss(.05, -.15, np.abs(c.z / H - .0) - .12) * .8)
        col = mix(col, "#cbb799", c.tag("leg") * ss(.24, .12, c.y / H))
        col = mix(col, "#d9cdb8", c.tag("muzzle", "chin") * ss(.6, .85, ((c.z - p[2]) * .62 - (c.y - p[1]) * .79) / s) * .8)
        t = c.t("horn")
        col = mix(col, mix(solid(c, "#d8c8a8"), "#3a3029", ss(.65, .95, t)), c.tag("horn"))
        col = mix(col, "#1c1512", c.tag("hoof"))
        return col
    S.paint = paint
    return S


@animal
def ibex():
    H = .90
    S = ungulate("ibex", H, "deer", None, s=.33, tris=10000, mods=dict(fat=1.30, legfat=1.34, leg=.86, neck=.78, hoof=(.036, .040, .050)),
                 head=dict(pitch=38, wide=1.12, deep=1.08, eart=(.36, .14, -.05), earw=.06, nose=False, iris="#b98a3a"), headr=1.2)
    p, s = S.p, S.s
    with S.at(p, pitch=38, scale=s):
        m = [(.060, .01, .19, .062, .078), (.10, .52, .15, .058, .074), (.18, .98, -.16, .052, .066), (.28, 1.20, -.66, .042, .052), (.36, 1.06, -1.16, .028, .034), (.40, .78, -1.42, .010, .012)]
        horn(S, world2head(m, 38), k=.02, sub=30)
        S.tube("beard", [(0, -.15, .74, .026, .03), (0, -.30, .74, .020, .026), (0, -.42, .70, .005, .007)], bone="jaw", k=.02, tag="beard")

    def paint(c):
        col = solid(c, "#9a8468")
        col = mix(col, "#7a654d", ss(.2, .9, c.n[:, 1]) * .6)
        col = mix(col, "#e3d8c4", c.belly(-.2, -.8) * .9)
        col = mix(col, "#4a3a2c", c.tag("leg") * ss(.62, .42, c.y / H) * .85)
        col = mix(col, "#5a4636", c.tag("beard"))
        col = mix(col, "#5b4a3b", c.tag("horn"))
        col = mix(col, "#261d18", c.tag("hoof"))
        return col
    S.paint = paint

    def det(c):
        t = c.s("horn") / s
        k = np.abs(((t * 7.5) % 1) - .5) * 2
        return c.furn(190 / H, 20 / H, 2) * .0013 + c.tag("horn") * ss(.55, .95, k) * .008 * ss(.98, .7, c.t("horn")) * ss(-.2, .7, c.ly("horn") / .02)
    S.detail = det
    return S


# ---------------------------------------------------------------- свиньи
@animal
def boar():
    H = .92
    S = Sculpt("boar", voxel=.0085, tris=9000, tex=1024)
    f = tune("pig", H, fat=.98, legfat=.92, leg=1.04)
    o = quad(S, f)
    p, s = (0, o[1] + .02, o[2] - .04), .50
    with S.at(p, pitch=26, scale=s):
        S.bone("jaw", "head", (0, -.10, .12))
        S.bone("ear", "head", (.14, .20, .02), mirror=True)
        S.ell("skull", (0, .02, .10), (.20, .23, .27), bone="head", k=.12, tag="head")
        S.tube("muzzle", [(0, -.01, .22, .155, .16, .17), (0, -.045, .52, .098, .095, .105), (0, -.055, .78, .072, .070, .070)], bone="head", k=.08, tag="muzzle", cap=.5)
        S.ell("nose", (0, -.050, .830), (.078, .078, .030), bone="head", k=.012, tag="nose")
        nostril(S, (.028, -.050, .862), (.015, .020, .020))
        S.tube("jaw", [(0, -.17, .16, .11, .07), (0, -.155, .50, .070, .05), (0, -.135, .70, .046, .034)], bone="jaw", k=.035, tag="chin")
        mouth(S, [(0, -.125, .80), (.05, -.13, .73), (.082, -.125, .56), (.10, -.10, .42)], .008)
        S.tube("tusk", [(.062, -.135, .60, .021, .021), (.104, -.10, .63, .019, .019), (.118, -.01, .60, .006, .006)], bone="jaw", k=.004, mirror=True, tag="tusk")
        S.eye((.118, .085, .335), .026, look=(.8, .1, .55), iris="#3a2414", lid=.2)
        ear(S, (.125, .19, .02), (.235, .42, .00), .095, face=(.4, .1, 1), th=.26)
    S.tube("crest", [(0, .90 * H, -.36 * H, .020, .035, .03), (0, .92 * H, .10 * H, .026, .060, .03), (0, .95 * H, .40 * H, .024, .070, .03), (0, .88 * H, .62 * H, .018, .045, .03)], bone=["hips", "chest", "neck1", "head"], k=.03, tag="crest")

    def dsp(c):
        return np.abs(c.noise(38, 2, 3, stretch=(1, .5, .3))) * .012 * c.tag("crest")
    S.disp = dsp

    def paint(c):
        n = c.noise(10, 3, 3, stretch=(1, 1, .4))
        col = solid(c, "#54453a")
        col = mix(col, "#7c6a58", ss(-.1, .5, n) * .55)
        col = mix(col, "#2a211b", np.clip(c.tag("crest") + c.tag("leg") * ss(.42, .2, c.y / H) + ss(.5, 1, c.n[:, 1]) * .4, 0, 1) * .85)
        col = mix(col, "#3b2f28", c.tag("muzzle", "chin") * .6)
        col = mix(col, "#6b5148", ss(.4, .7, c.tag("nose")))
        col = mix(col, "#efe6cf", c.tag("tusk"))
        col = mix(col, "#1d1613", c.tag("hoof"))
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(140 / H, 10 / H, 2) * .0032
    S.fur = .2
    S.meta = dict(kind="hoof", headr=.9, headz=.12)
    return S


@animal
def tapir():
    H = 1.0
    S = Sculpt("tapir", voxel=.0095, tris=8500, tex=768)
    f = tune("pig", H, fat=.98, legfat=1.15, leg=1.06, hoof=(.042, .034, .05))
    o = quad(S, f, neckk=.2)
    p, s = (0, o[1] + .04, o[2] - .02), .46
    with S.at(p, pitch=22, scale=s):
        S.bone("jaw", "head", (0, -.10, .12))
        S.bone("ear", "head", (.14, .18, .02), mirror=True)
        S.ell("skull", (0, .03, .10), (.17, .20, .26), bone="head", k=.12, tag="head")
        S.tube("muzzle", [(0, -.01, .22, .14, .15, .16), (0, -.04, .50, .095, .10, .105), (0, -.05, .74, .072, .078, .07), (0, -.105, .88, .056, .056, .056), (0, -.185, .925, .044, .042, .042)], bone="head", k=.08, tag="muzzle", cap=.6)
        S.tube("jaw", [(0, -.17, .16, .10, .06), (0, -.165, .48, .065, .045), (0, -.155, .72, .040, .030)], bone="jaw", k=.035, tag="chin")
        nostril(S, (.020, -.215, .945), (.012, .012, .014))
        S.eye((.112, .070, .33), .026, look=(.9, .1, .45), iris="#2a1a10", lid=.2)
        ear(S, (.125, .16, .02), (.215, .34, .00), .085, face=(.4, .1, 1), th=.28, round_=True)

    def paint(c):
        col = solid(c, "#5d4a3d")
        col = mix(col, "#46362c", ss(.1, .9, c.n[:, 1]) * .6)
        col = mix(col, "#7c6656", c.tag("cheek", "chin", "neck") * c.belly(.2, -.5) * .8)
        col = mix(col, "#e9e2d6", c.tag("ear") * ss(.32, .37, (c.y - p[1]) / s))
        col = mix(col, "#1d1613", c.tag("hoof"))
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(190, 20, 2) * .0010
    S.fur = .08
    S.meta = dict(kind="hoof", headr=.9, headz=.12)
    return S
