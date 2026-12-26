"""Рептилии, амфибии, членистоногие."""
import numpy as np
from core import Sculpt, mix, ss, hexc, solid
from registry import animal


def limb(S, nm, parent, J, R, foot, toes=4, toeL=1.0, claws=0.0, k=.02, fan=.5, out=.35, tag="leg", toer=.26):
    """Лапа вразвалку: три сустава, стопа и веер пальцев. Радиусы — (вбок, вперёд)."""
    p = parent
    for i in range(3):
        S.bone(nm + str(i + 1), p, J[i], mirror=True)
        p = nm + str(i + 1)
    a, b, c = (np.array(j, float) for j in J)
    S.tube(nm + "_a", [(*a, *R[0]), (*(a * .45 + b * .55), R[0][0] * .5 + R[1][0] * .45, R[0][1] * .5 + R[1][1] * .45), (*b, *R[1])], bone=[nm + "1", nm + "1", nm + "2"], k=k * 1.6, mirror=True, tag=tag, ref=(0, 0, 1))
    S.tube(nm + "_b", [(*b, *R[1]), (*(b * .5 + c * .5), R[1][0] * .55 + R[2][0] * .4, R[1][1] * .55 + R[2][1] * .4), (*c, *R[2])], bone=[nm + "2", nm + "2", nm + "3"], k=k * .7, mirror=True, tag=tag, ref=(0, 0, 1))
    fx, fy, fz = foot
    S.ell(nm + "_f", (c[0] + fx * .15, fy, c[2] + fz * .45), (fx, fy, fz), bone=nm + "3", k=k * .6, mirror=True, tag="paw", yaw=np.degrees(out) * .6)
    for i in range(toes):
        an = out + (i - (toes - 1) / 2) * fan
        d = np.array([np.sin(an), 0, np.cos(an)])
        l = fz * 1.5 * toeL * (1 - .10 * abs(i - (toes - 1) / 2))
        r = fx * toer
        q = np.array([c[0] + fx * .15, 0, c[2] + fz * .45]) + d * fz * .45
        S.tube("toe", [(*(q + [0, fy * .9, 0]), r, r), (*(q + d * l * .55 + [0, fy * .95, 0]), r * .9, r * .9), (*(q + d * l + [0, fy * .5, 0]), r * .55, r * .6)], bone=nm + "3", k=k * .3, mirror=True, tag="paw", sub=5)
        if claws:
            S.tube("claw", [(*(q + d * l * .96 + [0, fy * .55, 0]), r * .5, r * .5), (*(q + d * (l + r * 2.6 * claws) + [0, fy * .12, 0]), r * .14, r * .14)], bone=nm + "3", k=.001, mirror=True, tag="claw", sub=3)


def spine(S, pts, tailn, k=.03, tag="torso", cap=.7):
    """Кости вдоль тела: root в середине, tail1..n назад, chest/neck1/head вперёд. pts: (z,y,бок,верх,низ) хвост->шея."""
    zs = [p[0] for p in pts]
    S.tube("torso", [(p[5] if len(p) > 5 else 0, p[1], p[0], p[2], p[3], p[4]) for p in pts], bone=["tail%d" % i for i in range(tailn, 0, -1)] + ["root", "chest", "neck1"], bt=S._bt, k=k, tag=tag, cap=cap)


def scales(c, step, amp, key="sc", seed=4):
    a, b, _, _ = c.spots(key, lambda P: step, seed)
    return -ss(.35, .75, a) * amp


@animal
def crocodile():
    S = Sculpt("crocodile", voxel=.0165, tris=11000, tex=1024)
    S.size = 1.0
    S.bone("root", None, (0, .29, -.10))
    S.bone("chest", "root", (0, .30, .35))
    S.bone("neck1", "chest", (0, .29, .72))
    S.bone("head", "neck1", (0, .29, .96))
    S.bone("jaw", "head", (0, .22, 1.00))
    T = [(-.62, .27), (-1.00, .23), (-1.40, .19), (-1.80, .16), (-2.15, .13)]
    p = "root"
    for i, (z, y) in enumerate(T):
        S.bone(f"tail{i+1}", p, (0, y, z))
        p = f"tail{i+1}"
    S.tube("tail", [(0, .28, -.55, .19, .15, .17), (0, .24, -.95, .125, .135, .13), (0, .19, -1.40, .075, .12, .10), (0, .15, -1.90, .035, .085, .065), (0, .12, -2.40, .010, .03, .025)], bone=["root", "tail1", "tail2", "tail3", "tail4", "tail5"], bt=[0, .15, .35, .55, .75, .92], k=.06, tag="tail")
    S.tube("torso", [(0, .27, -.62, .17, .14, .16), (0, .29, -.38, .215, .15, .18), (0, .305, .02, .270, .16, .21), (0, .30, .38, .245, .15, .20), (0, .29, .64, .175, .13, .16), (0, .285, .90, .150, .115, .13)], bone=["root", "root", "root", "chest", "neck1", "head"], k=.05, tag="torso")
    S.tube("skull", [(0, .290, .86, .140, .10, .06), (0, .298, 1.00, .168, .095, .055), (0, .285, 1.15, .135, .070, .045), (0, .262, 1.36, .095, .045, .035), (0, .252, 1.56, .088, .040, .032), (0, .252, 1.68, .066, .040, .030)], bone="head", k=.03, tag="head", cap=.7)
    S.tube("jawb", [(0, .200, .92, .125, .045, .05), (0, .198, 1.10, .125, .030, .045), (0, .200, 1.36, .078, .020, .032), (0, .202, 1.64, .050, .016, .022)], bone="jaw", k=.012, tag="jaw", cap=.7)
    S.ell("brow", (.082, .378, 1.045), (.045, .036, .062), bone="head", k=.03, mirror=True, tag="head")
    S.ell("nos", (.030, .292, 1.665), (.026, .020, .032), bone="head", k=.02, mirror=True, tag="head")
    S.eye((.108, .388, 1.062), .026, look=(.9, .25, .5), iris="#a8963a", pupil="slit", seat=.35)
    for i in range(9):
        u = i / 8
        z = 1.17 + .49 * u
        x = np.interp(z, [1.15, 1.36, 1.56, 1.68], [.118, .083, .078, .052])
        L = .040 * (1.25 if i in (3, 6) else .9)
        S.tube("tooth", [(x, .240, z, .0135, .0135), (x * 1.03, .240 - L, z, .005, .005)], bone="head", k=.003, mirror=True, tag="tooth", sub=3)
    for i in range(12):
        z = -.55 - i * .085
        y = np.interp(-z, [.55, .95, 1.4], [.42, .365, .305])
        S.tube("crest", [(.055 * (1 - i / 16), y - .02, z + .02, .012, .034), (.060 * (1 - i / 16), y + .045, z - .02, .006, .008)], bone="tail1" if z > -1.0 else "tail2", k=.012, mirror=True, tag="crest", sub=3)
    for i in range(9):
        z = -1.56 - i * .085
        y = np.interp(-z, [1.4, 1.9, 2.4], [.305, .235, .15])
        S.tube("crest", [(0, y - .02, z + .02, .012, .036), (0, y + .055 * (1 - i / 14), z - .025, .006, .008)], bone="tail3" if z > -1.8 else ("tail4" if z > -2.1 else "tail5"), k=.012, tag="crest", sub=3)
    limb(S, "fleg", "chest", [(.18, .25, .46), (.37, .24, .36), (.42, .06, .46)], [(.085, .085), (.052, .052), (.040, .040)], (.055, .030, .070), toes=5, claws=1, k=.03, out=.5)
    limb(S, "hleg", "root", [(.17, .26, -.44), (.40, .28, -.30), (.44, .07, -.46)], [(.120, .110), (.070, .064), (.044, .044)], (.062, .032, .085), toes=4, claws=1, k=.035, out=.6)

    def dsp(c):
        top = ss(.25, .75, c.n0[:, 1]) if hasattr(c, "n0") else ss(.30, .42, c.y)
        u = np.abs(np.sin(np.pi * c.x / .085 + np.pi / 2)) * np.abs(np.sin(np.pi * c.z / .095))
        return ss(.25, .9, u) * .020 * top * np.clip(c.tag("torso") + .6 * c.tag("tail"), 0, 1)
    S.disp = dsp

    def paint(c):
        col = mix(solid(c, "#5d5d3f"), "#3a3b28", ss(-.2, .5, c.noise(7, 3, 2)))
        band = ss(.1, .5, np.sin(c.z * 9 + c.noise(4, 2, 3) * 2)) * ss(-.2, .5, c.n[:, 1])
        col = mix(col, "#2c2d1f", band * .6)
        col = mix(col, "#cfc79a", c.belly(.15, -.55) * .9)
        a, b, _, _ = c.spots("sc", lambda P: .038, 4)
        col = mix(col, "#23241a", ss(.55, .85, a) * .45)
        col = mix(col, "#efe9d3", c.tag("tooth"))
        col = mix(col, "#c98f7e", c.tag("jaw") * ss(.3, .8, c.n[:, 1]) * .8)
        col = mix(col, "#1d1c18", c.tag("claw"))
        return col
    S.paint = paint
    S.detail = lambda c: scales(c, .038, .005) + c.noise(40, 2, 5) * .0015
    S.meta = dict(kind="croc", headr=.8, headz=.3)
    return S


def shell_cells(c, key, step, seed):
    d, d2, i, _ = c.spots(key, lambda P: step, seed)
    return d, ss(.02, .16, d2 - d), i


@animal
def tortoise():
    S = Sculpt("tortoise", voxel=.0072, tris=9000, tex=1024)
    S.size = .75
    S.bone("root", None, (0, .36, 0))
    S.bone("neck1", "root", (0, .33, .40))
    S.bone("neck2", "neck1", (0, .40, .55))
    S.bone("head", "neck2", (0, .47, .66))
    S.bone("jaw", "head", (0, .455, .70))
    S.bone("tail1", "root", (0, .24, -.46))
    S.tube("shell", [(0, .30, -.50, .16, .10, .07), (0, .32, -.38, .30, .24, .12), (0, .33, -.08, .385, .345, .14), (0, .33, .22, .355, .285, .13), (0, .32, .42, .24, .14, .08)], bone="root", k=.02, tag="shell", cap=.5)
    S.ell("rim", (0, .295, -.03), (.415, .045, .510), bone="root", k=.03, tag="shell")
    S.ell("plast", (0, .245, .0), (.30, .07, .42), bone="root", k=.03, tag="plast")
    S.tube("neck", [(0, .30, .32, .085, .08), (0, .35, .50, .070, .068), (0, .43, .62, .062, .062), (0, .475, .67, .06, .058)], bone=["root", "neck1", "neck2", "head"], k=.02, tag="skin")
    S.ell("skull", (0, .492, .735), (.064, .060, .095), bone="head", k=.03, tag="head", pitch=8)
    S.tube("beak", [(0, .488, .79, .046, .042), (0, .472, .842, .022, .026)], bone="head", k=.02, tag="beak")
    S.tube("jawb", [(0, .446, .72, .046, .020), (0, .440, .820, .022, .012)], bone="jaw", k=.005, tag="head")
    S.eye((.056, .508, .775), .0155, look=(1, .1, .5), iris="#2a1a10", pupil="big", seat=.5)
    S.tube("tail", [(0, .25, -.46, .05, .045), (0, .17, -.58, .018, .018)], bone="tail1", k=.02, tag="skin")
    for nm, par, J, R in (("fleg", "root", [(.22, .27, .31), (.31, .17, .37), (.31, .05, .38)], [(.105, .095), (.092, .084), (.084, .078)]), ("hleg", "root", [(.22, .26, -.30), (.30, .16, -.34), (.30, .05, -.34)], [(.115, .105), (.095, .090), (.088, .084)])):
        limb(S, nm, par, J, R, (.090, .045, .092), toes=0, k=.02)
        for i in range(5):
            an = -.9 + i * .45 + .25
            S.ell("nail", (J[2][0] + .02 + np.sin(an) * .085, .024, J[2][2] + .045 + np.cos(an) * .085), (.018, .022, .020), bone=nm + "3", k=.006, mirror=True, tag="claw", yaw=np.degrees(an))
    S.disp = lambda c: (1 - shell_cells(c, "sc", .165, 7)[1]) * -.012 * c.tag("shell")

    def paint(c):
        d, e, i = shell_cells(c, "sc", .165, 7)
        sh = mix(solid(c, "#6d5636"), "#a98a55", ss(.42, .10, d))
        rings = .5 + .5 * np.sin(d * 46)
        sh = mix(sh, "#3f3020", rings * .28 * ss(.1, .25, d))
        sh = mix(sh, "#2a2017", (1 - e) * .85)
        col = mix(solid(c, "#8b7a5c"), "#5f523e", ss(-.2, .5, c.noise(22, 3, 2)))
        a, b, _, _ = c.spots("sk", lambda P: .026, 4)
        col = mix(col, "#453a2c", ss(.5, .85, a) * .6)
        col = mix(col, sh, c.tag("shell"))
        col = mix(col, "#c2a871", c.tag("plast") * .8)
        col = mix(col, "#3f372c", np.clip(c.tag("beak") + c.tag("claw"), 0, 1) * .8)
        return col
    S.paint = paint

    def det(c):
        d, e, i = shell_cells(c, "sc", .165, 7)
        a, b, _, _ = c.spots("sk", lambda P: .026, 4)
        return c.tag("shell") * np.sin(d * 46) * .0012 * ss(.1, .25, d) - (1 - c.tag("shell")) * ss(.4, .8, a) * .004
    S.detail = det
    S.meta = dict(kind="tortoise", headr=.32, headz=.05)
    return S


@animal
def sea_turtle():
    S = Sculpt("sea_turtle", voxel=.0085, tris=8000, tex=1024)
    S.size = 1.0
    S.bone("root", None, (0, 0, 0))
    S.bone("neck1", "root", (0, .0, .44))
    S.bone("head", "neck1", (0, .03, .58))
    S.bone("fleg1", "root", (.26, -.02, .30), mirror=True)
    S.bone("fleg2", "fleg1", (.56, -.03, .27), mirror=True)
    S.bone("fleg3", "fleg2", (.82, -.04, .06), mirror=True)
    S.bone("hleg1", "root", (.16, -.02, -.40), mirror=True)
    S.tube("shell", [(0, -.01, -.56, .05, .03, .025), (0, .0, -.42, .19, .085, .05), (0, .01, -.08, .355, .150, .07), (0, .01, .20, .365, .145, .07), (0, .0, .42, .22, .085, .05), (0, .0, .50, .10, .04, .03)], bone="root", k=.02, tag="shell", cap=.5)
    S.ell("plast", (0, -.045, -.0), (.27, .055, .42), bone="root", k=.03, tag="plast")
    S.tube("neck", [(0, -.01, .38, .10, .07), (0, .015, .52, .072, .062), (0, .035, .60, .068, .060)], bone=["root", "neck1", "head"], k=.02, tag="skin")
    S.ell("skull", (0, .045, .665), (.074, .070, .112), bone="head", k=.03, tag="head", pitch=6)
    S.tube("beak", [(0, .035, .74, .050, .046), (0, .012, .800, .018, .024)], bone="head", k=.02, tag="beak")
    S.eye((.062, .060, .71), .018, look=(1, .05, .5), iris="#1c130c", pupil="big", seat=.5)
    S.tube("flip", [(.20, -.02, .28, .10, .038), (.42, -.03, .31, .095, .030), (.62, -.035, .24, .105, .024), (.84, -.045, .02, .085, .018), (.98, -.055, -.22, .045, .013), (1.02, -.06, -.34, .012, .009)], bone=["fleg1", "fleg1", "fleg2", "fleg3", "fleg3", "fleg3"], k=.02, mirror=True, tag="skin", ref=(0, 0, 1), sub=24)
    S.tube("flipb", [(.13, -.02, -.38, .07, .032), (.26, -.03, -.52, .085, .022), (.36, -.035, -.66, .070, .016), (.41, -.04, -.76, .02, .010)], bone="hleg1", k=.02, mirror=True, tag="skin", ref=(1, 0, 0))

    def paint(c):
        d, e, i = shell_cells(c, "sc", .185, 9)
        ray = .5 + .5 * np.sin(c.noise(14, 2, 5) * 9 + d * 8)
        sh = mix(solid(c, "#5c4a2a"), "#8a6f3c", ray)
        sh = mix(sh, "#2e2616", ss(.3, .55, d) * .5)
        sh = mix(sh, "#c9b98a", (1 - e) * .75)
        a, b, _, _ = c.spots("sk", lambda P: .046, 4)
        sk = mix(solid(c, "#4e4a34"), "#d9cfa4", ss(.42, .75, a) * .9)
        sk = mix(sk, "#e6dcb6", c.belly(.0, -.6) * .8)
        col = mix(sk, sh, c.tag("shell"))
        col = mix(col, "#ecdfae", c.tag("plast") * .9)
        col = mix(col, "#5a5238", c.tag("beak") * .8)
        return col
    S.paint = paint
    S.detail = lambda c: -(1 - shell_cells(c, "sc", .185, 9)[1]) * .004 * c.tag("shell") + (1 - c.tag("shell")) * scales(c, .046, .003, "sk", 4)
    S.meta = dict(kind="turtle", headr=.30, headz=.08)
    return S


def lizard(name, q, pal, body, head, crest=None, legs=1.0, tex=1024, tris=9000, vox=.0068, extra=None, paint=None, step=.020, headr=.24, tongue=False):
    """Ящерица длиной ~1 (в долях q). body: [(z,y,бок,верх,низ)] от крестца к шее; хвост отдельно."""
    S = Sculpt(name, voxel=vox * q, tris=tris, tex=tex)
    S.size = q
    m = lambda *v: tuple(x * q for x in v)
    S.bone("root", None, m(0, .13, -.06))
    S.bone("chest", "root", m(0, .14, .10))
    S.bone("neck1", "chest", m(0, .15, .20))
    hz, hy, hw, hh, hl = head
    S.bone("head", "neck1", m(0, hy, hz))
    S.bone("jaw", "head", m(0, hy - hh * .5, hz + .01))
    T = [(-.17, .125, 0), (-.32, .085, .02), (-.48, .055, .07), (-.62, .035, .15), (-.72, .024, .25)]
    p = "root"
    for i, (z, y, x) in enumerate(T):
        S.bone(f"tail{i+1}", p, m(x, y, z))
        p = f"tail{i+1}"
    S.tube("tail", [m(0, .128, -.13, .042, .040, .042), m(.0, .105, -.24, .034, .034, .034), m(.03, .065, -.42, .023, .025, .024), m(.10, .038, -.58, .015, .016, .015), m(.21, .022, -.70, .009, .010, .009), m(.33, .012, -.74, .003, .004, .003)], bone=["root", "tail1", "tail2", "tail3", "tail4", "tail5"], k=.02 * q, tag="tail")
    S.tube("torso", [m(0, y, z, a, b, c) for z, y, a, b, c in body], bone=["root", "root", "root", "chest", "neck1", "head"][:len(body)] if len(body) <= 6 else "root", k=.02 * q, tag="torso")
    S.tube("skull", [m(0, hy, hz - .02, hw * .92, hh * .95, hh * .7), m(0, hy + .004, hz + hl * .30, hw, hh, hh * .55), m(0, hy - .002, hz + hl * .68, hw * .66, hh * .66, hh * .40), m(0, hy - .008, hz + hl, hw * .34, hh * .36, hh * .26)], bone="head", k=.014 * q, tag="head", cap=.7)
    S.tube("jawb", [m(0, hy - hh * .72, hz + .0, hw * .80, hh * .26, hh * .36), m(0, hy - hh * .62, hz + hl * .5, hw * .62, hh * .18, hh * .30), m(0, hy - hh * .52, hz + hl * .95, hw * .26, hh * .12, hh * .18)], bone="jaw", k=.004 * q, tag="jaw", cap=.7)
    S.eye(m(hw * .9, hy + hh * .42, hz + hl * .42), hh * .27 * q, look=(1, .15, .35), iris=pal.get("eye", "#c98a2a"), pupil=pal.get("pupil", "round"), seat=.42)
    L = legs
    limb(S, "fleg", "chest", [m(.045, .125, .135), m(.105 * L, .115, .100), m(.120 * L, .020, .150)], [m(.026, .026), m(.017, .017), m(.012, .012)], m(.015, .008, .020), toes=5, toeL=1.7, claws=1, k=.012 * q, fan=.36, out=.5, toer=.32)
    limb(S, "hleg", "root", [m(.040, .120, -.105), m(.125 * L, .130, -.060), m(.125 * L, .022, -.115)], [m(.036, .034), m(.022, .021), m(.013, .013)], m(.016, .008, .026), toes=5, toeL=2.0, claws=1, k=.012 * q, fan=.34, out=.5, toer=.32)
    if crest:
        n, h0, z0, z1 = crest
        for i in range(n):
            u = i / (n - 1)
            z = z0 + (z1 - z0) * u
            y = np.interp(z, [-.60, -.42, -.24, -.10, .02, .14, .24, .32], [.052, .090, .139, .178, .195, .190, .200, hy + hh])
            x = np.interp(-z, [.24, .42, .58], [0, .03, .10])
            h = h0 * (.35 + .65 * np.sin(np.pi * min(1, .15 + .85 * u)) ** .6) * (1.0 if u > .3 else .3 + u * 2.3)
            b = "head" if z > hz else "neck1" if z > .2 else "chest" if z > .08 else "root" if z > -.17 else "tail1" if z > -.32 else "tail2"
            S.tube("crest", [m(x, y - .006, z, .0072, .0105), m(x, y + h, z - h * .45, .0046, .0050)], bone=b, k=.003 * q, tag="crest", sub=3)
    if tongue:
        S.tube("tongue", [m(0, hy - .012, hz + hl * .8, .006, .004), m(0, hy - .016, hz + hl + .05, .005, .0035), m(0, hy - .030, hz + hl + .085, .004, .003)], bone="jaw", k=.001, tag="tongue")
    if extra:
        extra(S, m, q)
    S.paint = paint
    S.detail = lambda c: scales(c, step * q, .0028 * q) + c.noise(60 / q, 2, 5) * .0006 * q
    S.meta = dict(kind="lizard", headr=headr * q, headz=.04 * q)
    return S


@animal
def iguana():
    q = 1.35

    def ext(S, m, q):
        S.tube("dewlap", [m(0, .150, .245, .006, .030), m(0, .140, .285, .006, .038), m(0, .150, .320, .005, .022)], bone="neck1", k=.012 * q, tag="dewlap")
        S.ell("jowl", m(.028, .170, .300), m(.010, .014, .014), bone="head", k=.004 * q, mirror=True, tag="jowl")

    def paint(c):
        n = c.noise(9, 3, 2)
        col = mix(solid(c, "#6f9a45"), "#4d7436", ss(-.3, .4, n))
        col = mix(col, "#93b55c", c.belly(.1, -.6) * .7)
        band = ss(.35, .75, np.sin(c.s("tail") / q * 62)) * c.tag("tail") * ss(.05, .2, c.t("tail"))
        col = mix(col, "#2d3222", band * .85)
        col = mix(col, "#b9a86a", c.tag("tail") * (1 - band) * ss(.4, 1, c.t("tail")) * .5)
        st = ss(.3, .7, np.sin(c.z / q * 60 + c.y / q * 14 + n * 1.5)) * c.tag("torso") * ss(.5, -.2, np.abs(c.n[:, 1]))
        col = mix(col, "#38502a", st * .6)
        a, b, _, _ = c.spots("sc", lambda P: .020 * q, 4)
        col = mix(col, "#31452a", ss(.5, .85, a) * .35)
        col = mix(col, "#a9b98a", np.clip(c.tag("head") * .5 + c.tag("jowl"), 0, 1))
        col = mix(col, "#c98f52", np.clip(c.tag("crest") * .75 + c.tag("dewlap") * .5, 0, 1))
        col = mix(col, "#2a2418", c.tag("claw"))
        return col
    return lizard("iguana", q, {}, [(-.17, .125, .040, .040, .042), (-.10, .133, .056, .048, .056), (.02, .143, .066, .054, .066), (.13, .150, .054, .048, .056), (.21, .165, .036, .036, .042), (.27, .185, .032, .032, .034)], (.285, .196, .036, .032, .092), crest=(30, .042, -.44, .31), extra=ext, paint=paint)


@animal
def monitor():
    q = 1.7

    def paint(c):
        n = c.noise(9, 3, 2)
        col = mix(solid(c, "#6b5b40"), "#46402f", ss(-.3, .4, n))
        d, d2, i, _ = c.spots("ro", lambda P: .046 * q, 6)
        top = np.clip(c.tag("torso", "tail", "leg"), 0, 1)
        col = mix(col, "#cdb26c", ss(.36, .22, d) * top * .85)
        col = mix(col, "#2f2a1e", ss(.12, .06, d) * top * .7)
        band = ss(.35, .75, np.sin(c.s("tail") / q * 44)) * c.tag("tail") * ss(.25, .4, c.t("tail"))
        col = mix(col, "#2b261b", band * .8)
        col = mix(col, "#d8c89a", c.belly(.0, -.6) * .85)
        a, b, _, _ = c.spots("sc", lambda P: .020 * q, 4)
        col = mix(col, "#2b261b", ss(.5, .85, a) * .3)
        col = mix(col, "#3a3f5c", c.tag("tongue"))
        col = mix(col, "#1d1912", c.tag("claw"))
        return col
    return lizard("monitor", q, dict(eye="#8a5a22"), [(-.17, .125, .042, .038, .042), (-.10, .130, .058, .042, .054), (.02, .138, .064, .044, .060), (.13, .148, .054, .042, .052), (.23, .185, .036, .036, .038), (.32, .232, .029, .030, .031)], (.340, .243, .028, .026, .105), paint=paint, tongue=True, legs=1.08)


@animal
def frill_lizard():
    q = .85

    def ext(S, m, q):
        S.ell("frill", m(0, .205, .272), m(.155, .160, .0120), bone="neck1", k=.004 * q, tag="frill", pitch=-16)
        S.cut("frilltop", m(0, .37, .245), m(.040, .055, .05), bone="neck1", k=.01 * q)

    def paint(c):
        n = c.noise(9 / q, 3, 2)
        col = mix(solid(c, "#a07a4c"), "#6f5030", ss(-.3, .4, n))
        col = mix(col, "#d9c396", c.belly(.0, -.6) * .7)
        d = np.hypot(c.x / q, (c.y / q - .205))
        fr = mix(solid(c, "#c2542a"), "#e79a3c", ss(.03, .10, d))
        fr = mix(fr, "#7a3a22", ss(.12, .155, d) * .7)
        ang = np.arctan2(c.x, c.y / q - .205)
        fr = mix(fr, "#f0d6a0", ss(.5, .9, np.sin(ang * 26 + n * 2)) * ss(.05, .12, d) * .6)
        fr = mix(fr, "#8f6f4a", ss(.0, -.3, c.n[:, 2]) * .9)
        col = mix(col, fr, c.tag("frill"))
        band = ss(.35, .75, np.sin(c.s("tail") / q * 50)) * c.tag("tail")
        col = mix(col, "#4d3621", band * .6)
        col = mix(col, "#e6b0a0", c.tag("jaw") * ss(.2, .7, c.n[:, 1]))
        col = mix(col, "#241c12", c.tag("claw"))
        return col
    return lizard("frill_lizard", q, dict(eye="#7a4a1c"), [(-.17, .125, .036, .034, .036), (-.10, .130, .046, .040, .044), (.02, .142, .052, .044, .050), (.13, .160, .046, .042, .048), (.21, .188, .032, .034, .036), (.27, .212, .028, .030, .030)], (.285, .222, .032, .030, .092), paint=paint, extra=ext, headr=.30)


# ---------------------------------------------------------------- змеи и саламандры
def path_body(name, P, R, vox, tris, tex, size, nb, headtag=True, flat=1.0, k=.004):
    """Длинное тело по траектории P (N×3, от хвоста к голове), кости s1..nb от головы к хвосту."""
    S = Sculpt(name, voxel=vox, tris=tris, tex=tex)
    S.size = size
    P = np.asarray(P, float)
    R = np.asarray(R, float)
    n = len(P)
    S.bone("root", None, P[-1] * 0 + P.mean(0))
    idx = np.linspace(0, n - 1, nb + 1).round().astype(int)
    p = "root"
    names = []
    for j in range(nb):  # от хвоста к голове: каждая кость держит свой участок
        S.bone(f"s{j+1}", "root", P[idx[j]])
        names.append(f"s{j+1}")
    S.bone("head", names[-1], P[-1])
    S.tube("body", [(*a, r, r * flat) for a, r in zip(P, R)], bone=names + ["head"], bt=list((idx) / (n - 1)), k=k, sub=min(150, n * 3), tag="body", ref="up")
    return S


def snake_head(S, o, s, pitch=0, yaw=0, eye="#c9a83a", tongue=True, wide=1.0):
    with S.at(o, pitch=pitch, yaw=yaw, scale=s):
        S.bone("jaw", "head", (0, -.10, .1))
        S.tube("skull", [(0, 0, -.25, .30, .26, .22), (0, .03, .10, .46 * wide, .27, .20), (0, .02, .55, .33 * wide, .21, .15), (0, -.01, .95, .17, .13, .11)], bone="head", k=.10, tag="head", cap=.8)
        S.tube("jawb", [(0, -.17, .0, .36 * wide, .10, .12), (0, -.17, .5, .27 * wide, .07, .09), (0, -.13, .92, .12, .05, .06)], bone="jaw", k=.03, tag="jaw", cap=.8)
        S.eye((.33 * wide, .12, .45), .085, look=(1, .15, .4), iris=eye, pupil="slit", seat=.4)
        if tongue:
            S.tube("tongue", [(0, -.09, .8, .03, .022), (0, -.12, 1.25, .024, .018)], bone="jaw", k=.005, tag="tongue")
            S.tube("tongue", [(.01, -.12, 1.22, .018, .015), (.06, -.18, 1.5, .012, .012)], bone="jaw", k=.005, mirror=True, tag="tongue")


@animal
def anaconda():
    n = 60
    u = np.linspace(0, 1, n)
    L = 4.2
    x = .42 * np.sin(u * np.pi * 3.4) * (.55 + .45 * u) * (1 - .55 * ss(.85, 1, u))
    z = (u - .55) * L * .80
    r = .115 * np.clip(np.minimum((u / .42) ** .62, 1) * (1 - .42 * ss(.70, 1.0, u)), .10, 1)
    y = r + .20 * ss(.88, 1.0, u)
    S = path_body("anaconda", np.stack([x, y, z], 1), r, .014, 9000, 1024, 1.0, 12, k=.02)
    snake_head(S, (x[-1], y[-1] + .01, z[-1] + .05), .15, pitch=8, eye="#b98a2a")

    def paint(c):
        t, s = c.t("body"), c.s("body")
        lx, ly = c.lx("body"), c.ly("body")
        r = np.hypot(lx, ly) + 1e-6
        top = ly / r
        col = mix(solid(c, "#6a6a35"), "#4c4f28", ss(-.2, .5, c.noise(6, 3, 2)))
        ph = s / .27
        d = np.hypot((ph % 1 - .5) * .27 / .085, np.arccos(np.clip(top, -1, 1)) * r / .085 * .75 - .0)
        col = mix(col, "#16170f", ss(1.12, .92, d))
        for sg in (1, -1):
            d2 = np.hypot(((ph + .5) % 1 - .5) * .27 / .05, (np.arctan2(lx, ly) * sg - 1.45) * r / .05)
            col = mix(col, "#16170f", ss(1.2, 1.0, d2))
            col = mix(col, "#c9a83f", ss(.75, .55, d2))
        col = mix(col, "#cdbb6d", ss(-.55, -.85, top) * c.tag("body") * .9)
        col = mix(col, "#1a1b12", c.tag("head") * ss(.35, .1, np.abs(c.n[:, 1])) * .4)
        a, b, _, _ = c.spots("sc", lambda P: .026, 4)
        col = mix(col, "#22241a", ss(.55, .9, a) * .35)
        col = mix(col, "#2b2030", c.tag("tongue"))
        return col
    S.paint = paint
    S.detail = lambda c: scales(c, .026, .004)
    S.meta = dict(kind="snake", headr=.45, headz=.1)
    return S


@animal
def rattlesnake():
    turns = 2.55
    n = 90
    u = np.linspace(0, 1, n)
    a = u * turns * 2 * np.pi
    R0 = .30 - .20 * u
    x, z = R0 * np.sin(a + 1.9), R0 * np.cos(a + 1.9)
    r = .046 * np.clip((u / .25) ** .6, .20, 1)
    y = r + .115 * u ** 1.2 + .0
    # подъём головы буквой S
    m = 14
    p0 = np.array([x[-1], y[-1], z[-1]])
    v = np.linspace(0, 1, m + 1)[1:]
    H = np.stack([p0[0] * (1 - v) + .02 * np.sin(v * 5), p0[1] + .26 * ss(0, .9, v) + .0 * v, p0[2] * (1 - v) + (.10 * np.sin(v * 4.6 + .2) + .10 * v)], 1)
    P = np.concatenate([np.stack([x, y, z], 1), H])
    R = np.concatenate([r, .046 - .014 * v])
    S = path_body("rattlesnake", P, R, .0072, 9000, 1024, .5, 12, k=.004)
    S.min_part = .02
    snake_head(S, tuple(P[-1] + [0, .012, .02]), .062, pitch=6, eye="#c9a83a", wide=1.15)
    t0 = P[0]
    d = P[0] - P[3]
    d /= np.linalg.norm(d)
    for i in range(6):
        S.ell("rattle", tuple(t0 + d * (.012 + i * .017) + np.array([0, .012 + i * .013, 0])), (.0145 - i * .0012, .0145 - i * .0012, .0105), bone="s1", k=.002, tag="rattle")

    def paint(c):
        s, lx, ly = c.s("body"), c.lx("body"), c.ly("body")
        r = np.hypot(lx, ly) + 1e-6
        top = ly / r
        col = mix(solid(c, "#b08f5e"), "#94744a", ss(-.2, .5, c.noise(20, 3, 2)))
        ph = s / .098
        d = np.abs(ph % 1 - .5) * .098 / .042 + np.arccos(np.clip(top, -1, 1)) * r / .050
        body = c.tag("body")
        col = mix(col, "#e6d3a4", ss(1.22, 1.08, d) * body)
        col = mix(col, "#4a3421", ss(1.0, .9, d) * body)
        col = mix(col, "#8f6c42", ss(.45, .3, d) * body)
        col = mix(col, "#e3d3aa", ss(-.45, -.8, top) * body * .9)
        tl = ss(.10, .05, c.t("body")) * body
        col = mix(col, "#efe8d8", tl)
        col = mix(col, "#1c1814", tl * (np.sin(s * 210) > 0))
        col = mix(col, "#c9ae78", c.tag("rattle"))
        a, b, _, _ = c.spots("sc", lambda P: .013, 4)
        col = mix(col, "#33261a", ss(.55, .9, a) * .35)
        col = mix(col, "#2b1a1c", c.tag("tongue"))
        return col
    S.paint = paint
    S.detail = lambda c: scales(c, .013, .002)
    S.meta = dict(kind="coil", headr=.20, headz=.03)
    return S


@animal
def olm():
    n = 40
    u = np.linspace(0, 1, n)
    q = .55
    x = .085 * np.sin(u * 7.2) * (1 - .6 * u) * q
    z = (u - .5) * 1.0 * q
    r = q * np.interp(u, [0, .12, .35, .8, 1], [.006, .018, .030, .031, .028])
    y = r + .012 * q
    S = path_body("olm", np.stack([x, y, z], 1), r, .0036, 6000, 512, .3, 8, k=.004, flat=1.05)
    m = lambda *v: tuple(a * q for a in v)
    S.tube("fin", [(*(np.array([x[i], y[i], z[i]])), .004 * q, .034 * q * f) for i, f in ((0, .4), (4, .9), (8, .9), (12, .6))], bone=["s1", "s1", "s2", "s3"], k=.004, tag="fin")
    hx, hz = x[-1], z[-1]
    S.tube("skull", [(hx, y[-1], hz - .01, .032 * q, .028 * q), (hx, y[-1], hz + .045 * q, .036 * q, .024 * q), (hx, y[-1] - .002, hz + .115 * q, .024 * q, .014 * q), (hx, y[-1] - .002, hz + .150 * q, .015 * q, .009 * q)], bone="head", k=.008, tag="head")
    for i in range(3):
        for sx in (-1, 1):
            b = np.array([hx + sx * .030 * q, y[-1] + .012 * q, hz + (.012 - i * .018) * q])
            t = b + np.array([sx * .042, .030 - i * .012, -.020]) * q
            S.tube("gill", [(*b, .0065 * q, .0065 * q), (*((b + t) / 2 + [0, .008 * q, 0]), .0095 * q, .0075 * q), (*t, .004 * q, .004 * q)], bone="head", k=.003, tag="gill", sub=5)
    for (iu, nm) in ((33, "f"), (12, "h")):
        for sx in (-1, 1):
            b = np.array([x[iu], y[iu], z[iu]]) + np.array([sx * .024 * q, -.006 * q, 0])
            e = b + np.array([sx * .040 * q, 0, .018 * q])
            e[1] = .010 * q
            S.tube("leg", [(*b, .0085 * q, .0085 * q), (*((b + e) / 2 + [0, .010 * q, 0]), .0070 * q, .0070 * q), (*e, .0065 * q, .0060 * q)], bone="s8" if nm == "f" else "s3", k=.004, tag="leg", sub=5)
            for j in (-1, 0, 1):
                S.tube("toe", [(*e, .0055 * q, .005 * q), (*(e + np.array([sx * (.018 - abs(j) * .004), -.004, .012 + j * .012]) * q), .0038 * q, .0036 * q)], bone="s8" if nm == "f" else "s3", k=.001, tag="leg", sub=2)

    def paint(c):
        col = mix(solid(c, "#efcfc0"), "#e6b5a6", ss(-.2, .5, c.noise(30, 3, 2)))
        col = mix(col, "#f6e4da", c.top(.2, .8) * .5)
        col = mix(col, "#c8362e", c.tag("gill"))
        col = mix(col, "#e9a79a", c.tag("fin") * .6)
        return col
    S.paint = paint
    S.detail = lambda c: np.sin(c.s("body") / q * 190) * .0008 * q * c.tag("body")
    S.meta = dict(kind="snake", headr=.14, headz=.03)
    return S


def _frog(name, pal):
    q = .16
    S = Sculpt(name, voxel=.0088 * q, tris=6500, tex=512)
    S.size = q
    m = lambda *v: tuple(a * q for a in v)
    S.bone("root", None, m(0, .30, -.10))
    S.bone("chest", "root", m(0, .38, .08))
    S.bone("head", "chest", m(0, .46, .22))
    S.bone("jaw", "head", m(0, .40, .28))
    S.tube("torso", [m(0, .20, -.42, .10, .09), m(0, .27, -.28, .22, .16, .15), m(0, .36, -.04, .29, .19, .20), m(0, .43, .18, .27, .17, .19), m(0, .47, .36, .245, .15, .15)], bone=["root", "root", "chest", "chest", "head"], k=.04 * q, tag="torso")
    S.tube("skull", [m(0, .50, .30, .245, .125, .12), m(0, .49, .46, .215, .105, .10), m(0, .465, .62, .115, .065, .065)], bone="head", k=.03 * q, tag="head", cap=.8)
    S.ell("bulge", m(.150, .600, .400), m(.085, .082, .092), bone="head", k=.03 * q, mirror=True, tag="head")
    S.eye(m(.195, .625, .430), .078 * q, look=(.85, .15, .6), iris=pal["eye"], pupil=pal.get("pupil", "flat"), seat=.35)
    S.cut_tube("mouth", [m(0, .440, .70, .010, .010), m(.13, .440, .58, .010, .010), m(.235, .455, .36, .010, .010)], bone="head", k=.006 * q, mirror=True, sub=10)
    for i in range(3):
        S.bone(["fleg1", "fleg2", "fleg3"][i], ["chest", "fleg1", "fleg2"][i], [m(.22, .36, .14), m(.33, .22, .08), m(.30, .06, .22)][i], mirror=True)
        S.bone(["hleg1", "hleg2", "hleg3"][i], ["root", "hleg1", "hleg2"][i], [m(.16, .24, -.30), m(.40, .30, .04), m(.36, .07, -.34)][i], mirror=True)
    S.tube("farm", [m(.20, .37, .14, .075, .075), m(.33, .22, .07, .055, .055), m(.30, .07, .22, .040, .040)], bone=["fleg1", "fleg2", "fleg3"], k=.03 * q, mirror=True, tag="leg")
    S.tube("thigh", [m(.14, .24, -.32, .095, .10), m(.28, .29, -.14, .098, .10), m(.40, .29, .06, .062, .065)], bone=["hleg1", "hleg1", "hleg2"], k=.03 * q, mirror=True, tag="leg")
    S.tube("shin", [m(.40, .28, .06, .062, .062), m(.41, .18, -.14, .060, .060), m(.36, .075, -.34, .038, .038)], bone=["hleg2", "hleg2", "hleg3"], k=.012 * q, mirror=True, tag="leg")
    S.tube("foot", [m(.36, .06, -.34, .038, .036), m(.44, .04, -.14, .036, .028), m(.50, .03, .02, .030, .022)], bone="hleg3", k=.012 * q, mirror=True, tag="leg")
    for (bx, bz, bn, L, r0, n, out) in ((.30, .24, "fleg3", .17, .024, 4, .15), (.50, .02, "hleg3", .22, .026, 4, .45)):
        for i in range(n):
            an = out + (i - 1.5) * .48
            dx, dz = np.sin(an) * L, np.cos(an) * L
            S.tube("toe", [m(bx, .03, bz, r0, r0 * .8), m(bx + dx * .6, .026, bz + dz * .6, r0 * .72, r0 * .7), m(bx + dx, .024, bz + dz, r0 * .8, r0 * .7)], bone=bn, k=.004 * q, mirror=True, tag="toe", sub=5)
            S.ell("pad", m(bx + dx, .022, bz + dz), m(r0 * 1.45, r0 * .8, r0 * 1.45), bone=bn, k=.004 * q, mirror=True, tag="toe")
    S.paint = pal["paint"](q)
    S.detail = lambda c: c.noise(90 / q * .25, 3, 5) * .0030 * q
    S.meta = dict(kind="frog", headr=.55 * q, headz=.15 * q)
    return S


@animal
def frog_blue():
    def P(q):
        def paint(c):
            col = mix(solid(c, "#1f6fd6"), "#2f8fee", c.top(-.2, .8) * .7)
            leg = np.clip(c.tag("leg") + c.tag("toe"), 0, 1)
            col = mix(col, "#143f9a", leg * .85)
            d, d2, i, _ = c.spots("sp", lambda P: .135 * q, 3)
            r = .16 + .22 * i
            col = mix(col, "#0a0d18", ss(r + .06, r, d) * (1 - leg * .6))
            return col
        return paint
    return _frog("frog_blue", dict(eye="#14100c", pupil="big", paint=P))


@animal
def frog_green():
    def P(q):
        def paint(c):
            col = mix(solid(c, "#5fb02c"), "#3f8a22", ss(-.2, .5, c.noise(30, 3, 2)))
            col = mix(col, "#f0ecc8", c.belly(-.05, -.5))
            leg = c.tag("leg") * ss(.35, .7, np.abs(c.n[:, 0]))
            col = mix(col, "#2f62c0", leg * .35)
            col = mix(col, "#e8742a", c.tag("toe"))
            return col
        return paint
    return _frog("frog_green", dict(eye="#c8261c", pupil="slit", paint=P))


# ---------------------------------------------------------------- членистоногие
def bug_leg(S, nm, parent, J, R, k=.004, tag="leg", tip=None):
    """Нога из нескольких члеников, 2 кости: nm+a, nm+b."""
    S.bone(nm + "a", parent, J[0], mirror=True)
    S.bone(nm + "b", nm + "a", J[len(J) // 2], mirror=True)
    for i in range(len(J) - 1):
        a, b = J[i], J[i + 1]
        bn = nm + ("a" if i < len(J) // 2 else "b")
        S.tube(nm + str(i), [(*a, R[i] * .85, R[i] * .85), (*(np.array(a) * .6 + np.array(b) * .4), R[i] * 1.12, R[i] * 1.12), (*b, R[i + 1] * .9, R[i + 1] * .9)], bone=bn, k=k, mirror=True, tag=tag, sub=5)


@animal
def spider():
    S = Sculpt("spider", voxel=.0068, tris=11000, tex=1024)
    S.size = .55
    S.bone("root", None, (0, .17, .0))
    S.bone("abd", "root", (0, .18, -.06))
    S.bone("head", "root", (0, .17, .12))
    S.tube("ceph", [(0, .165, -.06, .055, .04), (0, .172, .02, .092, .058, .05), (0, .176, .10, .078, .056, .05), (0, .172, .155, .045, .042, .04)], bone="root", k=.01, tag="ceph")
    S.tube("abd", [(0, .178, -.075, .030, .028), (0, .200, -.14, .092, .082, .08), (0, .205, -.24, .115, .100, .095), (0, .190, -.33, .080, .070, .066), (0, .172, -.39, .025, .025, .02)], bone="abd", k=.008, tag="abd")
    S.tube("fang", [(.026, .165, .155, .026, .030), (.030, .140, .190, .024, .026), (.026, .100, .195, .012, .013), (.018, .078, .180, .005, .005)], bone="head", k=.008, mirror=True, tag="fang")
    legs = [(.60, .30, .62), (.95, .33, .55), (1.62, .33, .52), (2.35, .33, .62)]
    for i, (an, kn, L) in enumerate(legs):
        d = np.array([np.sin(an), 0, np.cos(an)])
        b = np.array([.055, .165, .075 - i * .040])
        J = [b, b + d * .075 + [0, .02, 0], b + d * .24 + [0, kn * .52, 0], b + d * .36 + [0, kn * .42, 0], b + d * .52 + [0, -.09, 0], b + d * L + [0, -.158, 0]]
        bug_leg(S, "l%d" % (i + 1), "root", [tuple(j) for j in J], [.020, .021, .019, .016, .012, .009], k=.006)
    bug_leg(S, "palp", "head", [(.045, .165, .135), (.075, .195, .20), (.085, .165, .27), (.080, .100, .30)], [.014, .014, .012, .010], k=.004)
    for (x, y, z, r) in ((.014, .219, .148, .0085), (.034, .216, .138, .0070), (.016, .208, .163, .0075), (.036, .204, .150, .0060)):
        S.eye((x, y, z), r, look=(.35, .5, 1), iris="#160f0c", pupil="big", seat=.35)

    def paint(c):
        n = c.noise(14, 3, 2)
        col = mix(solid(c, "#3a2a1f"), "#221812", ss(-.3, .4, n))
        t = np.maximum.reduce([ss(.80, .95, c.t(f"l{i}2")) * c.tag("leg") for i in (1, 2, 3, 4)])
        band = ss(.45, .8, np.sin(c.y * 70 + c.x * 6)) * c.tag("leg")
        col = mix(col, "#b8703a", band * .55 + 0 * t)
        col = mix(col, "#6b4a30", c.tag("ceph") * .6)
        a = c.tag("abd")
        w = ss(.030, .012, np.abs(np.abs(c.x) - .03 - .018 * np.sin(c.z * 60)))
        col = mix(col, "#a8683a", a * w * ss(.1, .5, c.n[:, 1]) * .6)
        col = mix(col, "#120d0b", c.tag("fang") * ss(.115, .095, c.y))
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(150, 30, 2) * .0030
    S.fur = .25
    S.meta = dict(kind="spider", headr=.18, headz=.02)
    return S


@animal
def scorpion():
    S = Sculpt("scorpion", voxel=.0060, tris=9500, tex=1024)
    S.size = .5
    S.bone("root", None, (0, .07, 0))
    S.bone("head", "root", (0, .075, .12))
    S.tube("body", [(0, .070, -.20, .045, .026), (0, .078, -.08, .085, .040, .035), (0, .080, .06, .088, .042, .036), (0, .076, .16, .070, .036, .032), (0, .070, .205, .040, .024, .022)], bone="root", k=.01, tag="body")
    T = [(0, .072, -.20), (0, .085, -.29), (0, .135, -.375), (0, .220, -.415), (0, .310, -.395), (0, .380, -.320), (0, .405, -.235)]
    p = "root"
    for i in range(6):
        S.bone(f"tail{i+1}", p, T[i])
        p = f"tail{i+1}"
        a, b = np.array(T[i]), np.array(T[i + 1])
        r = .036 - .0015 * i
        S.tube(f"seg{i}", [(*a, r * .72, r * .72), (*(a * .5 + b * .5), r * 1.02, r * 1.02), (*(a * .06 + b * .94), r * .74, r * .74)], bone=p, k=.003, tag="tail", sub=6)
    S.bone("sting", p, T[-1])
    S.tube("sting", [(0, .405, -.225, .030, .030), (0, .400, -.180, .034, .034), (0, .375, -.140, .016, .016), (0, .335, -.122, .005, .005)], bone="sting", k=.006, tag="sting")
    for i, an in enumerate((.95, 1.35, 1.80, 2.25)):
        d = np.array([np.sin(an), 0, np.cos(an)])
        b = np.array([.070, .070, .115 - i * .060])
        J = [b, b + d * .07 + [0, .035, 0], b + d * .17 + [0, .055, 0], b + d * .25 + [0, -.015, 0], b + d * .315 + [0, -.062, 0]]
        bug_leg(S, "l%d" % (i + 1), "root", [tuple(j) for j in J], [.015, .0155, .013, .010, .0072], k=.004)
    S.bone("arm1", "head", (.055, .075, .175), mirror=True)
    S.bone("arm2", "arm1", (.185, .085, .235), mirror=True)
    S.bone("claw", "arm2", (.170, .080, .360), mirror=True)
    S.tube("arma", [(.050, .072, .175, .018, .018), (.125, .085, .200, .023, .023), (.185, .085, .235, .019, .019)], bone="arm1", k=.006, mirror=True, tag="arm")
    S.tube("armb", [(.185, .085, .235, .019, .019), (.195, .088, .300, .026, .026), (.172, .080, .360, .018, .018)], bone="arm2", k=.004, mirror=True, tag="arm")
    S.tube("palm", [(.172, .080, .355, .022, .020), (.160, .080, .410, .042, .032), (.142, .080, .465, .030, .024)], bone="claw", k=.006, mirror=True, tag="claw")
    S.tube("fing", [(.165, .080, .455, .017, .017), (.168, .080, .510, .013, .013), (.135, .080, .575, .005, .006)], bone="claw", k=.004, mirror=True, tag="claw")
    S.tube("finb", [(.122, .080, .450, .016, .016), (.098, .080, .500, .012, .012), (.118, .080, .565, .005, .006)], bone="claw", k=.004, mirror=True, tag="claw")
    S.eye((.012, .113, .150), .0075, look=(.4, 1, .4), iris="#14100c", pupil="big", seat=.35)

    def paint(c):
        n = c.noise(16, 3, 2)
        col = mix(solid(c, "#5a3d1c"), "#8a6228", ss(-.3, .4, n))
        col = mix(col, "#c99a48", np.clip(c.tag("leg") * .8 + c.tag("tail") * .35, 0, 1))
        seg = ss(.75, .95, np.sin(c.s("body") * 190)) * c.tag("body") * ss(.27, .20, c.s("body"))
        col = mix(col, "#2c1c0c", seg * .8)
        col = mix(col, "#3a2410", np.clip(c.tag("sting") * ss(.39, .36, c.y) + c.tag("claw") * ss(.45, .56, c.z) * .8, 0, 1))
        return col
    S.paint = paint
    S.detail = lambda c: c.noise(70, 3, 5) * .0016 - ss(.75, .95, np.sin(c.s("body") * 190)) * .003 * c.tag("body") * ss(.27, .20, c.s("body"))
    S.meta = dict(kind="scorpion", headr=.22, headz=.12)
    return S


@animal
def crab():
    S = Sculpt("crab", voxel=.0060, tris=9000, tex=1024)
    S.size = .4
    S.bone("root", None, (0, .13, 0))
    S.bone("head", "root", (0, .16, .10))
    S.tube("shell", [(0, .130, -.105, .085, .035, .03), (0, .142, -.03, .170, .062, .05), (0, .145, .045, .185, .062, .05), (0, .140, .105, .120, .040, .04)], bone="root", k=.01, tag="shell", cap=.6)
    for i, an in enumerate((1.05, 1.45, 1.85, 2.25)):
        d = np.array([np.sin(an), 0, np.cos(an)])
        b = np.array([.130 - .012 * i, .115, .055 - i * .042])
        J = [b, b + d * .05 + [0, .010, 0], b + d * .175 + [0, .065, 0], b + d * .265 + [0, -.015, 0], b + d * .335 + [0, -.108, 0]]
        bug_leg(S, "l%d" % (i + 1), "root", [tuple(j) for j in J], [.017, .019, .017, .013, .0062], k=.004)
    S.bone("arm1", "root", (.120, .125, .090), mirror=True)
    S.bone("arm2", "arm1", (.225, .145, .150), mirror=True)
    S.bone("claw", "arm2", (.185, .125, .235), mirror=True)
    S.tube("arma", [(.115, .122, .085, .024, .024), (.180, .145, .110, .030, .030), (.228, .145, .150, .024, .024)], bone="arm1", k=.006, mirror=True, tag="arm")
    S.tube("palm", [(.228, .143, .155, .026, .026), (.205, .130, .215, .046, .040), (.160, .120, .275, .038, .034)], bone=["arm2", "claw", "claw"], k=.006, mirror=True, tag="claw")
    S.tube("fing", [(.165, .135, .270, .020, .022), (.120, .142, .310, .015, .017), (.070, .128, .318, .005, .006)], bone="claw", k=.004, mirror=True, tag="tip")
    S.tube("finb", [(.150, .100, .275, .017, .018), (.110, .096, .305, .012, .014), (.074, .110, .312, .005, .005)], bone="claw", k=.004, mirror=True, tag="tip")
    S.tube("stalk", [(.045, .165, .110, .010, .010), (.052, .200, .125, .0085, .0085)], bone="head", k=.004, mirror=True, tag="arm")
    S.eye((.053, .212, .128), .0135, look=(.4, .5, .8), iris="#120c0a", pupil="big", lid=None)

    def paint(c):
        n = c.noise(14, 3, 2)
        col = mix(solid(c, "#d2491f"), "#a12c14", ss(-.3, .4, n))
        col = mix(col, "#f2cfa0", c.belly(-.1, -.6) * .9)
        d, d2, i, _ = c.spots("sp", lambda P: .034, 3)
        col = mix(col, "#f0a060", ss(.24, .14, d) * c.tag("shell") * .7)
        col = mix(col, "#efe2cc", c.tag("tip") * .85)
        col = mix(col, "#2a1712", c.tag("leg") * ss(.045, .02, c.y) * .8)
        return col
    S.paint = paint
    S.detail = lambda c: c.noise(46, 3, 5) * .0030
    S.meta = dict(kind="crab", headr=.22, headz=.05)
    return S


@animal
def ant():
    S = Sculpt("ant", voxel=.0085, tris=2200, tex=256)
    S.size = .5
    S.bone("root", None, (0, .20, 0))
    S.bone("head", "root", (0, .22, .14))
    S.bone("abd", "root", (0, .20, -.12))
    S.tube("thorax", [(0, .20, -.12, .026, .026), (0, .215, -.03, .048, .046), (0, .225, .08, .052, .052), (0, .222, .14, .028, .028)], bone="root", k=.01, tag="body")
    S.tube("abd", [(0, .21, -.13, .030, .034), (0, .215, -.24, .100, .090), (0, .195, -.34, .070, .062), (0, .18, -.39, .02, .02)], bone="abd", k=.01, tag="abd")
    S.tube("skull", [(0, .220, .145, .055, .040), (0, .225, .21, .102, .068), (0, .205, .30, .070, .048)], bone="head", k=.01, tag="head")
    S.ell("lobe", (.052, .238, .175), (.050, .042, .050), bone="head", k=.02, mirror=True, tag="head")
    S.tube("mand", [(.045, .185, .30, .020, .018), (.060, .175, .355, .016, .014), (.018, .170, .390, .007, .008)], bone="head", k=.006, mirror=True, tag="head")
    S.tube("ant1", [(.045, .235, .275, .011, .011), (.100, .300, .330, .010, .010), (.110, .265, .440, .009, .009)], bone="head", k=.004, mirror=True, tag="leg")
    S.eye((.092, .225, .225), .014, look=(1, .1, .4), iris="#120c0a", pupil="big", seat=.4)
    for i, an in enumerate((.75, 1.55, 2.30)):
        d = np.array([np.sin(an), 0, np.cos(an)])
        b = np.array([.036, .20, .085 - i * .065])
        J = [b, b + d * .13 + [0, .10, 0], b + d * .24 + [0, -.05, 0], b + d * .36 + [0, -.190, 0]]
        bug_leg(S, "l%d" % (i + 1), "root", [tuple(j) for j in J], [.015, .014, .012, .010], k=.004)

    def paint(c):
        col = mix(solid(c, "#8a3a18"), "#5f2410", ss(-.3, .4, c.noise(14, 2, 2)))
        return mix(col, "#4a1a0c", c.tag("abd") * .6)
    S.paint = paint
    S.detail = lambda c: c.noise(50, 2, 5) * .002
    S.meta = dict(kind="ant", headr=.2, headz=.05)
    return S


@animal
def scarab():
    S = Sculpt("scarab", voxel=.0095, tris=3500, tex=512)
    S.size = .5
    S.bone("root", None, (0, .13, 0))
    S.bone("head", "root", (0, .12, .20))
    S.tube("shell", [(0, .12, -.27, .10, .06, .05), (0, .14, -.12, .205, .13, .07), (0, .14, .06, .215, .13, .07), (0, .13, .13, .19, .10, .06)], bone="root", k=.01, tag="shell")
    S.tube("pron", [(0, .13, .12, .185, .10, .06), (0, .13, .20, .165, .085, .05), (0, .115, .25, .10, .05, .04)], bone="root", k=.006, tag="pron")
    S.tube("skull", [(0, .11, .24, .085, .045), (0, .095, .32, .095, .028), (0, .085, .36, .06, .015)], bone="head", k=.008, tag="head")
    for i in range(4):
        x = -.066 + i * .044
        S.tube("tooth", [(x, .088, .35, .016, .012), (x * 1.15, .085, .395 - abs(x) * .3, .006, .006)], bone="head", k=.004, tag="head", sub=3)
    for i, an in enumerate((.70, 1.55, 2.40)):
        d = np.array([np.sin(an), 0, np.cos(an)])
        b = np.array([.13, .10, .17 - i * .15])
        J = [b, b + d * .11 + [0, .03, 0], b + d * .24 + [0, -.04, 0], b + d * .32 + [0, -.088, 0]]
        bug_leg(S, "l%d" % (i + 1), "root", [tuple(j) for j in J], [.024, .026, .018, .010], k=.006)
    S.eye((.070, .125, .270), .013, look=(1, .3, .3), iris="#120c0a", pupil="big", seat=.4)

    def paint(c):
        col = mix(solid(c, "#1f2a2c"), "#0f1416", ss(-.3, .4, c.noise(8, 2, 2)))
        col = mix(col, "#2f5a4a", c.top(.1, .9) * .5)
        return col
    S.paint = paint
    S.detail = lambda c: (-ss(.92, 1.0, np.cos(c.x * 2 * np.pi / .046)) * .004 * c.tag("shell")) - ss(.006, .002, np.abs(c.x)) * .006 * c.tag("shell")
    S.meta = dict(kind="ant", headr=.25, headz=.05)
    return S


@animal
def bat():
    """Летучая мышь с раскрытыми крыльями; спящая поза — складывание костей."""
    q = .40
    S = Sculpt("bat", voxel=.0078 * q, tris=6500, tex=512)
    S.size = q
    m = lambda *v: tuple(a * q for a in v)
    S.bone("root", None, m(0, 0, 0))
    S.bone("head", "root", m(0, .02, .16))
    S.tube("torso", [m(0, -.01, -.22, .035, .03), m(0, .0, -.12, .075, .065), m(0, .0, .04, .100, .085), m(0, .01, .14, .080, .07)], bone="root", k=.02 * q, tag="torso")
    S.ell("skull", m(0, .03, .215), m(.075, .070, .080), bone="head", k=.03 * q, tag="head")
    S.tube("muzzle", [m(0, .015, .265, .042, .034), m(0, .012, .315, .026, .022)], bone="head", k=.014 * q, tag="muzzle")
    S.tube("ear", [m(.040, .080, .200, .032, .012), m(.062, .140, .195, .038, .011), m(.085, .205, .185, .010, .008)], bone="head", k=.01 * q, mirror=True, tag="ear", ref=(1, 0, .4))
    S.eye(m(.046, .048, .272), .014 * q, look=(.8, .2, .8), iris="#140d0a", pupil="big", seat=.35)
    S.bone("wing1", "root", m(.08, .02, .10), mirror=True)
    S.bone("wing2", "wing1", m(.30, .03, .16), mirror=True)
    S.bone("wing3", "wing2", m(.58, .03, .14), mirror=True)
    S.tube("mem", [m(.04, .01, -.04, .18, .0095), m(.24, .02, .0, .19, .0090), m(.45, .025, -.02, .185, .0085), m(.70, .02, -.06, .14, .0080), m(.92, .01, -.10, .07, .0075), m(1.02, .0, -.13, .02, .0065)], bone=["wing1", "wing1", "wing2", "wing2", "wing3", "wing3"], k=.01 * q, mirror=True, tag="wing", ref=(0, 0, 1), sub=26, cap=.4)
    S.tube("armw", [m(.06, .02, .10, .022, .022), m(.30, .035, .17, .015, .015), m(.58, .035, .155, .012, .012), m(.84, .025, .0, .009, .009), m(1.02, .0, -.13, .006, .006)], bone=["wing1", "wing2", "wing3", "wing3", "wing3"], k=.006 * q, mirror=True, tag="arm")
    for e in ((.46, -.24), (.70, -.22), (.88, -.18)):
        S.tube("fing", [m(.58, .035, .15, .008, .009), m((.58 + e[0]) / 2 + .04, .032, (.15 + e[1]) / 2, .007, .008), m(e[0], .02, e[1], .005, .006)], bone="wing3" if e[0] > .6 else "wing2", k=.004 * q, mirror=True, tag="arm")

    def paint(c):
        col = mix(solid(c, "#5a3d2a"), "#3a271b", ss(-.3, .4, c.noise(20, 3, 2)))
        col = mix(col, "#a5784e", c.belly(.1, -.6) * .4 + c.tag("head") * .35)
        w = np.clip(c.tag("wing", "arm", "ear"), 0, 1)
        col = mix(col, "#2a1d18", w * .92)
        col = mix(col, "#5b3a2c", c.tag("arm") * .5)
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(150 / .4, 40, 2) * .0014 * c.tag("torso", "head") + c.noise(60, 2, 3) * .0006
    S.fur = .16
    S.meta = dict(kind="bat", headr=.34 * q, headz=.04 * q)
    return S
