"""Птицы: стоящие, сидящие, летящие."""
import numpy as np
from core import Sculpt, mix, ss, hexc, solid
from registry import animal


def bird(name, sc, body, neck, head, beak, leg=None, wing=None, tail=None, vox=None, tris=7000, tex=512, spread=None, eye=None,
         toes=1.0, headpitch=0, k=1.0, web=False, thighk=1.0, beakb=None, kind="bird", up=(0, 0, 0), headr=None, wattle=None, cap=.8):
    """Все размеры в долях sc (метры).
    body: (z,y,бок,верх,низ) от хвоста к груди; neck: (z,y,r); head: (z,y,rx,ry,rz);
    beak: [(z,y,rx,ry)...]; leg: (x, z, y_бедра, y_колена, y_пятки, r, z_колена, z_пятки); wing: [(x,y,z,толщина,высота)];
    tail: [(z,y,ширина,толщина)]; spread: полуразмах с точками [(x,y,z,хорда,толщина)]."""
    S = Sculpt(name, voxel=(vox or .0062) * sc, tris=tris, tex=tex)
    S.size = sc
    q = sc
    bz, by = body[len(body) // 2][:2]
    S.bone("root", None, (0, by * q, bz * q))
    S.bone("chest", "root", (0, by * q, bz * q))
    n = neck
    m = len(n)
    S.bone("neck1", "chest", (0, n[0][1] * q, n[0][0] * q))
    S.bone("neck2", "neck1", (0, n[m // 2][1] * q, n[m // 2][0] * q))
    S.bone("head", "neck2", (0, n[-1][1] * q, n[-1][0] * q))
    S.bone("jaw", "head", (0, (beakb or beak)[0][1] * q, (beakb or beak)[0][0] * q))
    S.tube("torso", [(0, y * q, z * q, a * q, b * q, c * q) for z, y, a, b, c in body], bone="chest", k=.03 * q * k, tag="torso", cap=cap)
    S.tube("neck", [(0, y * q, z * q, r * q, r * q) for z, y, r in n], bone=["chest"] + ["neck1"] * (m // 2 - 1) + ["neck2"] * (m - m // 2 - 1) + ["head"], k=.09 * q * k, tag="neck")
    hz, hy, rx, ry, rz = head
    S.ell("skull", (0, hy * q, hz * q), (rx * q, ry * q, rz * q), bone="head", k=.04 * q * k, tag="head", pitch=headpitch)
    S.tube("beak", [(0, y * q, z * q, a * q, b * q) for z, y, a, b in beak], bone="head", k=.012 * q, tag="beak", cap=.6, sub=max(8, len(beak) * 5))
    if beakb:
        S.tube("beakb", [(0, y * q, z * q, a * q, b * q) for z, y, a, b in beakb], bone="jaw", k=.003 * q, tag="beak", cap=.6)
    if eye:
        (ex, ey, ez, er), kw = eye
        kw = {k: v for k, v in kw.items() if k not in ("lid", "lidk")}
        S.eye((ex * q, ey * q, ez * q), er * q, **{**dict(look=(1, .08, .45), iris="#c98a22", seat=.52), **kw})
    if wing:
        S.bone("wing1", "chest", (wing[0][0] * q, wing[0][1] * q, wing[0][2] * q), mirror=True)
        S.tube("wing", [tuple(v * q for v in w) for w in wing], bone="wing1", k=.018 * q, mirror=True, tag="wing", cap=.7)
    if spread:
        p = spread
        j = [0, len(p) // 3, 2 * len(p) // 3]
        S.bone("wing1", "chest", tuple(v * q for v in p[j[0]][:3]), mirror=True)
        S.bone("wing2", "wing1", tuple(v * q for v in p[j[1]][:3]), mirror=True)
        S.bone("wing3", "wing2", tuple(v * q for v in p[j[2]][:3]), mirror=True)
        bn = ["wing1"] * j[1] + ["wing2"] * (j[2] - j[1]) + ["wing3"] * (len(p) - j[2])
        S.tube("wing", [(x * q, y * q, z * q, ch * q, th * q) for x, y, z, ch, th in p], bone=bn, k=.02 * q, mirror=True, tag="wing", ref=(0, 0, 1), cap=.4, sub=30)
    if tail:
        S.bone("tail1", "chest", (0, tail[0][1] * q, tail[0][0] * q))
        S.tube("tail", [(0, y * q, z * q, a * q, b * q) for z, y, a, b in tail], bone="tail1", k=.02 * q, tag="tail", cap=.3)
    if leg:
        x, z, y1, y2, y3, r, z2, z3 = leg
        S.bone("leg1", "chest", (x * q, y1 * q, z * q), mirror=True)
        S.bone("leg2", "leg1", (x * q, y2 * q, z2 * q), mirror=True)
        S.bone("leg3", "leg2", (x * q, y3 * q, z3 * q), mirror=True)
        S.tube("thigh", [(x * .9 * q, y1 * q, z * q, r * 3.4 * thighk * q, r * 4.4 * thighk * q), (x * q, (y1 * .4 + y2 * .6) * q, (z * .4 + z2 * .6) * q, r * 1.9 * thighk * q, r * 2.2 * thighk * q), (x * q, y2 * q, z2 * q, r * 1.05 * q, r * 1.1 * q)], bone=["leg1", "leg1", "leg2"], k=.03 * q, mirror=True, tag="thigh")
        S.tube("shank", [(x * q, y2 * q, z2 * q, r * 1.12 * q, r * 1.2 * q), (x * q, (y2 + y3) / 2 * q, (z2 + z3) / 2 * q, r * .85 * q, r * .92 * q), (x * q, y3 * q, z3 * q, r * 1.1 * q, r * 1.15 * q)], bone=["leg2", "leg2", "leg3"], k=.006 * q, mirror=True, tag="foot")
        g = r * .62 * toes
        L = r * 7.5 * toes
        for a, l in ((-.42, .92), (0, 1.05), (.42, .92), (3.14, .55)):
            dx, dz = np.sin(a) * L * l, np.cos(a) * L * l
            S.tube("toe", [(x * q, (y3 * .72) * q, z3 * q, g * 1.05 * q, g * 1.05 * q), ((x + dx * .5) * q, g * 1.2 * q, (z3 + dz * .5) * q, g * q, g * q), ((x + dx) * q, g * .8 * q, (z3 + dz) * q, g * .45 * q, g * .5 * q)], bone="leg3", k=.004 * q, mirror=True, tag="foot", sub=5)
        if web:
            S.ell("web", (x * q, g * .8 * q, (z3 + L * .45) * q), (L * .40 * q, g * .7 * q, L * .5 * q), bone="leg3", k=.006 * q, mirror=True, tag="foot")
    S.meta = dict(kind=kind, headr=headr or .5 * sc, headz=.04 * sc)
    S.q = q
    return S


def plume(c, q, step=.03, amp=.002, wingf=34, tailf=26, key="pl"):
    """Рельеф пера: чешуйки на теле, длинные перья на крыльях и хвосте."""
    a, b, _, _ = c.spots(key, lambda P: step * q, 3)
    h = -ss(.0, .9, a) * amp * q
    w = c.tag("wing")
    t = c.tag("tail")
    big = np.abs(((c.ly("wing") / q * wingf + c.t("wing") * 3) % 1) - .5) * 2
    bt = np.abs(((c.lx("tail") / q * tailf) % 1) - .5) * 2
    h = h * (1 - w * ss(.35, .6, c.t("wing"))) + w * ss(.35, .6, c.t("wing")) * (-ss(.75, 1, big) * amp * 1.6 * q)
    h = h * (1 - t) + t * (-ss(.75, 1, bt) * amp * 1.6 * q)
    return h * (1 - c.tag("beak", "foot"))


def edge(c, q, step=.03, key="pl"):
    a, b, i, _ = c.spots(key, lambda P: step * q, 3)
    return ss(.45, .75, a), i


# ---------------------------------------------------------------- бескилевые
@animal
def ostrich():
    q = 1.0
    S = bird("ostrich", 1.0, [(-.42, 1.16, .10, .09, .10), (-.26, 1.20, .235, .20, .20), (.02, 1.18, .270, .22, .25), (.26, 1.20, .190, .16, .21), (.38, 1.24, .09, .09, .11)],
             [(.24, 1.24, .115), (.42, 1.36, .058), (.50, 1.58, .042), (.50, 1.84, .036), (.52, 2.06, .034)], (.545, 2.10, .056, .052, .075),
             [(.585, 2.095, .036, .022), (.640, 2.080, .034, .014), (.690, 2.068, .018, .008)], beakb=[(.580, 2.070, .032, .012), (.675, 2.060, .016, .006)],
             leg=(.125, -.02, 1.02, .60, .09, .034, .10, -.06), tail=[(-.40, 1.22, .07, .06), (-.54, 1.26, .12, .07), (-.68, 1.20, .09, .05)],
             wing=[(.20, 1.24, .22, .05, .12), (.265, 1.22, .0, .06, .17), (.235, 1.16, -.22, .06, .15), (.16, 1.10, -.40, .04, .07)],
             eye=((.046, 2.112, .560, .021), dict(iris="#3a2212", pupil="big", lid=.1)), vox=.0112, tris=9500, tex=1024, headr=.55, thighk=1.35, k=1.6)
    S.tube("toeb", [(.125, .035, -.05, .034, .03), (.125, .026, .08, .034, .024), (.125, .012, .17, .014, .010)], bone="leg3", k=.02, mirror=True, tag="foot")
    S.disp = lambda c: np.abs(c.noise(16, 3, 3, stretch=(1, .8, .5))) * .035 * c.tag("torso", "wing", "tail") * ss(.98, 1.10, c.y)

    def paint(c):
        col = solid(c, "#d9b9a2")
        body = c.tag("torso", "wing", "tail")
        b = mix(solid(c, "#1b1918"), "#35312f", ss(-.2, .5, c.noise(18, 3, 2, stretch=(1, .6, .5))))
        b = mix(b, "#f1ece2", np.clip(c.tag("wing") * ss(.70, .85, c.t("wing")) + c.tag("tail") * ss(.35, .6, c.t("tail")), 0, 1))
        col = mix(col, b, body * ss(1.0, 1.06, c.y + .05 * c.noise(8, 2, 3)))
        nk = c.tag("neck") * ss(1.36, 1.46, c.y)
        col = mix(col, "#cfae98", nk)
        col = mix(col, "#e9e2d6", c.tag("neck") * ss(.05, .0, np.abs(c.y - 1.42)) * .9)
        col = mix(col, "#5a4a40", c.tag("head") * ss(2.10, 2.14, c.y) * .7)
        col = mix(col, "#c9a08a", c.tag("beak"))
        col = mix(col, "#a98f80", c.tag("foot"))
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(60, 6, 2) * .004 * c.tag("torso", "wing", "tail") + c.noise(60, 2, 4) * .0015
    S.fur = .10
    return S


@animal
def emu():
    S = bird("emu", 1.0, [(-.42, .92, .09, .10, .12), (-.26, 1.00, .215, .19, .24), (.02, 1.02, .245, .19, .26), (.24, 1.03, .165, .15, .20), (.36, 1.08, .085, .085, .11)],
             [(.24, 1.08, .105), (.39, 1.20, .062), (.45, 1.38, .046), (.45, 1.56, .038), (.47, 1.70, .036)], (.495, 1.735, .050, .046, .068),
             [(.530, 1.730, .032, .020), (.585, 1.715, .026, .013), (.625, 1.703, .013, .007)], beakb=[(.525, 1.708, .026, .010), (.612, 1.698, .012, .005)],
             leg=(.105, -.02, .86, .50, .08, .029, .09, -.05), tail=[(-.38, .92, .08, .10), (-.50, .82, .06, .09)],
             eye=((.041, 1.747, .508, .015), dict(iris="#8a4a1c", lid=.2)), vox=.0110, tris=8500, tex=1024, headr=.5, thighk=1.5, k=1.6)
    S.disp = lambda c: np.abs(c.noise(15, 3, 3, stretch=(1, .35, 1))) * .045 * c.tag("torso", "tail") * ss(.7, .8, c.y)

    def paint(c):
        n = c.noise(20, 3, 2, stretch=(1, .3, 1))
        col = mix(solid(c, "#5c4a3a"), "#33281f", ss(-.3, .4, n))
        col = mix(col, "#836b52", ss(.2, .6, n) * .5)
        col = mix(col, "#2a2321", c.tag("neck", "head") * ss(1.25, 1.45, c.y))
        col = mix(col, "#5f86a3", c.tag("neck") * ss(1.42, 1.54, c.y) * ss(-.2, .4, np.abs(c.n[:, 0])) * .8)
        col = mix(col, "#2a2523", c.tag("beak"))
        col = mix(col, "#4a403a", c.tag("foot"))
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(60, 6, 2) * .007 * c.tag("torso", "neck", "tail", "thigh")
    S.fur = .16
    return S


# ---------------------------------------------------------------- пингвины
@animal
def penguin():
    q = 1.12
    S = Sculpt("penguin", voxel=.0068, tris=7500, tex=768)
    S.size = q
    S.bone("root", None, (0, .42 * q, 0))
    S.bone("chest", "root", (0, .50 * q, 0))
    S.bone("neck1", "chest", (0, .72 * q, .0))
    S.bone("neck2", "neck1", (0, .79 * q, .01 * q))
    S.bone("head", "neck2", (0, .85 * q, .02 * q))
    S.bone("jaw", "head", (0, .885 * q, .07 * q))
    S.bone("wing1", "chest", (.135 * q, .68 * q, .0), mirror=True)
    S.bone("leg1", "root", (.07 * q, .10 * q, .0), mirror=True)
    S.bone("tail1", "root", (0, .09 * q, -.11 * q))
    S.tube("torso", [(0, .075 * q, -.02 * q, .100 * q, .090 * q), (0, .20 * q, .0, .158 * q, .150 * q), (0, .40 * q, .01 * q, .170 * q, .162 * q), (0, .58 * q, .01 * q, .146 * q, .136 * q), (0, .71 * q, .0, .096 * q, .092 * q), (0, .80 * q, .012 * q, .068 * q, .068 * q)], bone=["root", "root", "chest", "chest", "neck1", "neck2"], k=.03, tag="torso", ref=(1, 0, 0))
    S.ell("skull", (0, .885 * q, .024 * q), (.060 * q, .062 * q, .076 * q), bone="head", k=.05, tag="head")
    S.tube("beak", [(0, .895 * q, .085 * q, .017 * q, .015 * q), (0, .893 * q, .130 * q, .010 * q, .009 * q), (0, .876 * q, .182 * q, .004 * q, .004 * q)], bone="head", k=.010, tag="beak")
    S.tube("beakb", [(0, .883 * q, .085 * q, .014 * q, .009 * q), (0, .871 * q, .168 * q, .0035 * q, .0035 * q)], bone="jaw", k=.002, tag="beakb")
    S.tube("wing", [(.128 * q, .685 * q, .0, .016 * q, .042 * q), (.180 * q, .560 * q, -.005 * q, .013 * q, .048 * q), (.205 * q, .420 * q, -.015 * q, .010 * q, .042 * q), (.205 * q, .300 * q, -.03 * q, .006 * q, .018 * q)], bone="wing1", k=.02, mirror=True, tag="wing")
    S.tube("tail", [(0, .10 * q, -.10 * q, .05 * q, .03 * q), (0, .025 * q, -.19 * q, .035 * q, .014 * q)], bone="tail1", k=.03, tag="tail")
    S.ell("foot", (.070 * q, .024 * q, .055 * q), (.050 * q, .024 * q, .078 * q), bone="leg1", k=.02, mirror=True, tag="foot")
    for i in range(3):
        S.ell("toe", ((.070 + (i - 1) * .030) * q, .018 * q, (.130 - .008 * (i != 1)) * q), (.013 * q, .016 * q, .028 * q), bone="leg1", k=.008, mirror=True, tag="foot")
    S.eye((.043 * q, .902 * q, .062 * q), .0095 * q, look=(.85, .1, .6), iris="#3a2212", pupil="big", seat=.2)

    def paint(c):
        x, y, z = c.x / q, c.y / q, c.z / q
        n = c.noise(16, 2, 2) * .02
        front = ss(-.22, .02, c.n[:, 2] + n) * c.tag("torso")
        col = solid(c, "#2c3138")
        col = mix(col, "#f3f1ea", front * ss(.80, .74, y))
        col = mix(col, "#f2d27a", front * ss(.56, .74, y) * ss(.82, .78, y) * .85)
        blk = ss(.76, .80, y + .35 * np.maximum(0, z)) * np.clip(c.tag("head") + c.tag("torso"), 0, 1)
        col = mix(col, "#14151a", blk)
        d = np.linalg.norm((np.stack([np.abs(x), y, z], 1) - np.array([.062, .835, .005])) / np.array([1.2, 1.5, .9]), axis=1)
        col = mix(col, "#f0a52a", ss(.042, .028, d))
        col = mix(col, "#f7cf5c", ss(.05, .03, np.linalg.norm((np.stack([np.abs(x), y, z], 1) - np.array([.058, .775, .035])) / np.array([1.3, 1.4, 1.1]), axis=1)) * .8)
        wi = c.tag("wing")
        col = mix(col, "#262b33", wi)
        col = mix(col, "#e9e6de", wi * ss(.2, -.4, c.n[:, 0] * np.sign(c.x)))
        col = mix(col, "#1b1c20", np.clip(c.tag("beak", "foot", "tail"), 0, 1))
        col = mix(col, "#d9794a", c.tag("beakb") * .9)
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(260, 40, 2) * .0008 * (1 - c.tag("beak", "beakb", "foot"))
    S.fur = .05
    S.meta = dict(kind="penguin", headr=.42, headz=.05)
    return S


@animal
def penguin_chick():
    q = .52
    S = Sculpt("penguin_chick", voxel=.0042, tris=5500, tex=512)
    S.size = q
    S.bone("root", None, (0, .36 * q, 0))
    S.bone("chest", "root", (0, .46 * q, 0))
    S.bone("neck1", "chest", (0, .66 * q, .0))
    S.bone("neck2", "neck1", (0, .72 * q, .01 * q))
    S.bone("head", "neck2", (0, .76 * q, .02 * q))
    S.bone("jaw", "head", (0, .82 * q, .10 * q))
    S.bone("wing1", "chest", (.19 * q, .60 * q, .0), mirror=True)
    S.bone("leg1", "root", (.09 * q, .10 * q, .0), mirror=True)
    S.tube("torso", [(0, .10 * q, -.02 * q, .17 * q, .155 * q), (0, .28 * q, .0, .235 * q, .222 * q), (0, .48 * q, .0, .215 * q, .20 * q), (0, .64 * q, .0, .14 * q, .135 * q), (0, .74 * q, .012 * q, .105 * q, .105 * q)], bone=["root", "root", "chest", "neck1", "neck2"], k=.02, tag="torso")
    S.ell("skull", (0, .835 * q, .026 * q), (.118 * q, .118 * q, .126 * q), bone="head", k=.03, tag="head")
    S.tube("beak", [(0, .835 * q, .130 * q, .028 * q, .026 * q), (0, .822 * q, .205 * q, .007 * q, .007 * q)], bone="head", k=.006, tag="beak")
    S.tube("wing", [(.185 * q, .60 * q, .0, .028 * q, .06 * q), (.255 * q, .42 * q, .0, .024 * q, .07 * q), (.265 * q, .26 * q, -.02 * q, .012 * q, .03 * q)], bone="wing1", k=.012, mirror=True, tag="wing")
    S.ell("foot", (.090 * q, .030 * q, .10 * q), (.062 * q, .030 * q, .10 * q), bone="leg1", k=.01, mirror=True, tag="foot")
    S.eye((.072 * q, .862 * q, .108 * q), .020 * q, look=(.65, .1, .8), iris="#1c110a", pupil="big", seat=.25)

    def paint(c):
        y, z = c.y / q, c.z / q
        col = mix(solid(c, "#a9acb0"), "#8d9196", ss(-.2, .5, c.noise(40, 3, 2)))
        col = mix(col, "#c9cbcc", c.belly(.2, -.5) * .5 + 0 * y)
        h = c.tag("head")
        blk = ss(.865, .885, y - .25 * np.maximum(0, z - .06)) + ss(.77, .74, y) * ss(.70, .73, y)
        col = mix(col, "#17181c", np.clip(h * ss(.80, .84, y + .3 * ss(.0, -.1, z)) * ss(.055, .03, z) + h * ss(.91, .93, y), 0, 1))
        col = mix(col, "#f2f1ec", h * ss(.02, .06, z) * ss(.94, .90, y))
        col = mix(col, "#1b1c20", c.tag("beak", "foot"))
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(260, 60, 2) * .0018 * (1 - c.tag("beak", "foot"))
    S.fur = .10
    S.meta = dict(kind="penguin", headr=.28, headz=.03)
    return S


# ---------------------------------------------------------------- длинноногие
@animal
def flamingo():
    S = bird("flamingo", 1.0, [(-.34, .82, .035, .035, .035), (-.22, .85, .092, .085, .085), (-.02, .86, .122, .105, .115), (.12, .86, .085, .080, .090), (.18, .87, .045, .045, .05)],
             [(.12, .88, .050), (.27, .84, .029), (.35, .95, .024), (.28, 1.10, .021), (.22, 1.24, .020), (.27, 1.335, .021), (.33, 1.35, .024)], (.355, 1.345, .034, .033, .046),
             [(.385, 1.342, .024, .024), (.430, 1.325, .022, .021), (.462, 1.280, .017, .017), (.462, 1.240, .007, .008)], leg=(.045, -.02, .76, .40, .03, .0115, .02, -.02),
             wing=[(.10, .885, .10, .03, .07), (.128, .87, -.04, .032, .088), (.105, .84, -.20, .028, .062), (.045, .80, -.36, .014, .022)],
             eye=((.0265, 1.352, .368, .0085), dict(iris="#f0d860", lid=.05)), web=True, vox=.0070, tris=7000, tex=512, headr=.34)

    def paint(c):
        col = mix(solid(c, "#f08f8a"), "#f7b8ae", ss(-.2, .5, c.noise(14, 3, 2)))
        col = mix(col, "#e8564f", c.tag("wing") * ss(.1, .5, c.t("wing")) * .7)
        col = mix(col, "#1e1a1c", c.tag("wing") * ss(.82, .9, c.t("wing")))
        b = c.t("beak")
        col = mix(col, "#f3cfc2", c.tag("beak"))
        col = mix(col, "#17151a", c.tag("beak") * ss(.62, .68, b))
        col = mix(col, "#e87a78", c.tag("foot"))
        return col
    S.paint = paint
    S.detail = lambda c: plume(c, 1.0, .026, .0014)
    return S


@animal
def heron():
    S = bird("heron", 1.0, [(-.34, .58, .035, .035, .04), (-.20, .62, .080, .075, .085), (-.02, .67, .098, .090, .105), (.12, .73, .072, .070, .085), (.18, .77, .042, .042, .05)],
             [(.12, .76, .050), (.24, .77, .028), (.29, .87, .023), (.22, .98, .020), (.20, 1.08, .020), (.24, 1.15, .021)], (.265, 1.165, .027, .027, .048),
             [(.300, 1.162, .015, .015), (.380, 1.152, .010, .010), (.470, 1.142, .003, .003)], leg=(.040, -.02, .56, .30, .03, .0105, .02, -.02),
             wing=[(.075, .74, .10, .025, .06), (.102, .69, -.04, .028, .078), (.088, .62, -.20, .024, .060), (.035, .54, -.36, .012, .022)],
             tail=[(-.32, .57, .03, .02), (-.44, .51, .035, .010)], eye=((.0215, 1.170, .282, .0078), dict(iris="#f2d23c", lid=.05)), vox=.0064, tris=7000, tex=512, headr=.34)
    S.tube("crest", [(.008, 1.185, .245, .008, .007), (.012, 1.170, .165, .006, .005), (.014, 1.120, .085, .002, .002)], bone="head", k=.008, mirror=True, tag="crest")

    def paint(c):
        col = mix(solid(c, "#8d98a4"), "#a6b0ba", ss(-.2, .5, c.noise(14, 3, 2)))
        col = mix(col, "#f1efe9", np.clip(c.tag("neck") * ss(.70, .85, c.y) + c.tag("head") + c.belly(-.1, -.7) * .6, 0, 1))
        col = mix(col, "#2a3038", c.tag("wing") * ss(.78, .9, c.t("wing")))
        col = mix(col, "#1d2229", np.clip(c.tag("crest") + c.tag("head") * ss(1.168, 1.178, c.y) * ss(.30, .27, c.z), 0, 1))
        col = mix(col, "#2a3038", c.tag("neck") * ss(.012, .006, np.abs(c.x)) * ss(.3, .8, c.n[:, 2]) * (np.sin(c.y * 190) > 0))
        col = mix(col, "#e0a23a", c.tag("beak"))
        col = mix(col, "#8a7a55", c.tag("foot"))
        return col
    S.paint = paint
    S.detail = lambda c: plume(c, 1.0, .024, .0014)
    return S


@animal
def crane():
    """Журавль-красавка."""
    S = bird("crane", 1.0, [(-.30, .60, .035, .035, .04), (-.18, .62, .082, .078, .085), (-.01, .64, .100, .092, .105), (.12, .68, .074, .072, .085), (.18, .72, .042, .042, .05)],
             [(.12, .71, .050), (.21, .79, .030), (.24, .90, .022), (.23, 1.00, .020)], (.250, 1.022, .028, .028, .042),
             [(.283, 1.018, .013, .013), (.325, 1.010, .008, .008), (.365, 1.002, .003, .003)], leg=(.038, -.01, .54, .30, .03, .0100, .02, -.02),
             wing=[(.075, .70, .10, .025, .06), (.104, .66, -.04, .028, .080), (.090, .60, -.20, .024, .060), (.035, .52, -.38, .012, .022)],
             tail=[(-.28, .59, .04, .02), (-.44, .49, .045, .012), (-.54, .40, .02, .006)], eye=((.0225, 1.028, .264, .0080), dict(iris="#c03a22", lid=.05)), vox=.0062, tris=7000, tex=512, headr=.32)
    S.tube("crest", [(.018, 1.030, .235, .008, .010), (.030, 1.020, .180, .007, .010), (.034, .985, .120, .002, .003)], bone="head", k=.008, mirror=True, tag="crest")
    S.tube("tie", [(0, .84, .255, .014, .018), (0, .72, .245, .018, .020), (0, .60, .225, .008, .010)], bone=["neck2", "neck1", "chest"], k=.012, tag="tie")

    def paint(c):
        col = mix(solid(c, "#a5adb6"), "#bcc3ca", ss(-.2, .5, c.noise(14, 3, 2)))
        col = mix(col, "#23272d", np.clip(c.tag("neck") * ss(.76, .82, c.y) + c.tag("head", "tie") + c.tag("wing") * ss(.80, .9, c.t("wing")), 0, 1))
        col = mix(col, "#c9ced3", c.tag("head") * ss(1.030, 1.042, c.y) * .9)
        col = mix(col, "#f7f6f2", c.tag("crest"))
        col = mix(col, "#b9a25a", c.tag("beak"))
        col = mix(col, "#c8603c", c.tag("beak") * ss(.7, .95, c.t("beak")))
        col = mix(col, "#2d2b2c", c.tag("foot"))
        return col
    S.paint = paint
    S.detail = lambda c: plume(c, 1.0, .024, .0014)
    return S


# ---------------------------------------------------------------- тропические
@animal
def toucan():
    q = .52
    S = bird("toucan", q, [(-.28, .20, .05, .05, .05), (-.16, .30, .125, .115, .120), (.02, .46, .165, .150, .165), (.14, .60, .125, .115, .135), (.18, .68, .08, .075, .09)],
             [(.12, .62, .115), (.17, .74, .098), (.19, .82, .092)], (.210, .845, .092, .092, .108),
             [(.285, .855, .058, .072), (.40, .872, .052, .072), (.55, .855, .042, .058), (.68, .800, .026, .034), (.725, .755, .010, .014)], beakb=[(.285, .800, .046, .026), (.45, .800, .038, .024), (.62, .772, .022, .014), (.68, .752, .008, .006)],
             leg=(.075, .02, .26, .16, .03, .017, .03, .02), wing=[(.135, .60, .10, .035, .08), (.168, .48, .00, .038, .115), (.135, .34, -.13, .030, .085), (.055, .20, -.27, .014, .03)],
             tail=[(-.26, .21, .055, .035), (-.42, .08, .075, .020), (-.60, -.06, .070, .014)], eye=((.080, .868, .250, .024), dict(iris="#3a2212", pupil="big", lid=None)), vox=.0066, tris=7000, tex=512, headr=.30)

    def paint(c):
        x, y, z = np.abs(c.x) / q, c.y / q, c.z / q
        col = solid(c, "#17171b")
        w = np.clip(c.tag("neck", "torso", "head") * ss(.60, .68, y) * ss(.05, .5, c.n[:, 2] - .15 * c.n[:, 1]), 0, 1)
        col = mix(col, "#f5f1e6", w)
        col = mix(col, "#f3e3a0", w * ss(.80, .70, y) * .5)
        d = np.linalg.norm(np.stack([x, y, z], 1) - np.array([.080, .868, .250]), axis=1)
        col = mix(col, "#e8902a", ss(.066, .056, d))
        col = mix(col, "#2f63b5", ss(.040, .034, d))
        t = c.t("beak")
        bk = mix(solid(c, "#f2a01f"), "#e0561c", ss(.2, .9, c.ly("beak") / q / .05 * -1 + .3))
        bk = mix(bk, "#f6c832", ss(.4, 1, c.ly("beak") / q / .06) * .8)
        bk = mix(bk, "#141216", ss(.292, .300, z) * ss(.314, .305, z) * 0 + ss(.302, .292, z))
        bk = mix(bk, "#141216", ss(.60, .66, z) * ss(.835, .80, y))
        col = mix(col, bk, c.tag("beak"))
        col = mix(col, "#c23222", c.tag("torso") * ss(.24, .18, y) * ss(-.2, -.7, c.n[:, 1]))
        col = mix(col, "#5f7fa0", c.tag("foot"))
        return col
    S.paint = paint
    S.detail = lambda c: plume(c, q, .05, .0022, 26, 20)
    return S


def _parrot(name, q, pal, tail_long=1.0, crest=None, spread=None, vox=.0066, tex=512):
    wing = None if spread else [(.130, .60, .09, .035, .08), (.160, .48, .00, .036, .115), (.130, .32, -.13, .028, .085), (.050, .14, -.28, .014, .035)]
    S = bird(name, q, [(-.24, .22, .05, .05, .05), (-.14, .32, .115, .110, .115), (.02, .47, .155, .140, .155), (.13, .61, .125, .110, .130), (.17, .70, .085, .08, .09)],
             [(.12, .63, .115), (.165, .75, .104), (.19, .82, .100)], (.205, .845, .102, .105, .118),
             [(.285, .895, .040, .034), (.345, .890, .040, .046), (.390, .830, .030, .044), (.385, .765, .008, .014)], beakb=[(.290, .800, .036, .022), (.345, .785, .030, .022), (.360, .800, .010, .012)],
             leg=(.065, .02, .28, .17, .03, .019, .03, .02), wing=wing, spread=spread,
             tail=[(-.22, .22, .055, .035), (-.24 - .20 * tail_long, .22 - .24 * tail_long, .060, .020), (-.24 - .44 * tail_long, .22 - .52 * tail_long, .040, .012), (-.24 - .62 * tail_long, .22 - .72 * tail_long, .016, .006)],
             eye=((.090, .880, .250, .021), dict(iris=pal.get("eye", "#e8d98a"), lid=.1)), vox=vox, tris=7500, tex=tex, headr=.30)
    if crest:
        for i, (a, b, c_) in enumerate(crest):
            S.tube("crest", [(0, .935, .20 - i * .03, .020, .024), (0, .935 + b * .6, .20 - i * .03 - a * .5, .020, .022), (0, .935 + b, .20 - i * .03 - a, .005, .008)], bone="head", k=.02 * q, tag="crest") if False else \
                S.tube("crest", [(0, .935 * q, (.20 - i * .03) * q, .018 * q, .024 * q), (0, (.935 + b * .6) * q, (.20 - i * .03 - a * .4) * q, .017 * q, .022 * q), (0, (.935 + b) * q, (.20 - i * .03 - a + c_) * q, .006 * q, .008 * q)], bone="head", k=.02 * q, tag="crest")
    S.detail = lambda c: plume(c, q, .046, .0022, 26, 26)
    return S


def macaw_paint(q, spread=False):
    hy, hz = (.585, .415) if spread else (.865, .275)

    def paint(c):
        x, y, z = np.abs(c.x) / q, c.y / q, c.z / q
        col = mix(solid(c, "#d3281c"), "#b01c16", ss(-.2, .5, c.noise(12 / q, 3, 2)))
        w = c.tag("wing")
        if spread:
            t = c.t("wing")
            v = c.lx("wing") / q  # вдоль хорды: + вперёд
            r = v + .10
            wc = mix(solid(c, "#d3281c"), "#f2c21e", ss(.10, .06, r + .05 * ss(.4, .9, t)))
            wc = mix(wc, "#1f56b8", ss(.045, .0, r + .10 * ss(.35, .9, t) * 0 - .12 * ss(.45, .9, t)))
        else:
            t = c.t("wing")
            wc = mix(solid(c, "#d3281c"), "#f2c21e", ss(.26, .36, t))
            wc = mix(wc, "#3f9a3a", ss(.50, .56, t) * ss(.66, .58, t))
            wc = mix(wc, "#1f56b8", ss(.58, .68, t))
        col = mix(col, wc, w)
        tl = c.tag("tail")
        col = mix(col, "#1f56b8", tl * ss(.03, .05, x) * .8)
        d = np.linalg.norm((np.stack([x, y, z], 1) - np.array([.095, hy, hz])) / np.array([1.2, 1, 1]), axis=1)
        col = mix(col, "#f4efe6", c.tag("head") * ss(.080, .066, d))
        col = mix(col, "#f0e4cc", c.tag("beak"))
        col = mix(col, "#17151a", np.clip(c.tag("beak") * ss(hy - .03, hy - .065, y), 0, 1))
        col = mix(col, "#4a4446", c.tag("foot"))
        return col
    return paint


@animal
def macaw():
    S = _parrot("macaw", .60, {})
    S.paint = macaw_paint(.60)
    return S


def spread_wing(span, chord, y=.60, z=.05, sweep=.18, drop=.0, tip=.35, th=.028, bend=.06):
    """Точки распахнутого крыла: x наружу, хорда — вдоль z."""
    P = []
    for u in (0, .12, .28, .46, .64, .80, .92, 1.0):
        x = .08 + (span - .08) * u
        ch = chord * (1.0 if u < .5 else 1 - (1 - tip) * ((u - .5) / .5) ** 1.6) * (.86 + .14 * min(1, u / .3))
        zz = z + bend * np.sin(min(1, u / .42) * np.pi) - sweep * max(0, u - .35) ** 1.3 - (chord - ch) * .15
        P.append((x, y + drop * u * u + .03 * np.sin(u * np.pi), zz, ch / 2, th * (1 - .72 * u)))
    return P


def _flight(S, q, step=.046):
    def d(c):
        w = c.tag("wing")
        t = c.t("wing")
        v = c.lx("wing") / q
        sp = c.s("wing") / q
        back = ss(.02, -.03, v)
        rib = np.abs(((sp * 17) % 1) - .5) * 2
        return plume(c, q, step, .0020, 26, 26) * (1 - w * back) - w * back * ss(.72, 1, rib) * .0036 * q
    return d


@animal
def macaw_fly():
    q = .60
    S = bird("macaw_fly", q, [(-.34, .50, .05, .045, .045), (-.20, .50, .100, .085, .085), (.02, .50, .135, .110, .115), (.18, .52, .110, .095, .105), (.26, .53, .082, .075, .08)],
             [(.18, .53, .100), (.27, .55, .094), (.32, .56, .092)], (.345, .565, .098, .098, .112), [(.420, .610, .040, .034), (.480, .605, .040, .046), (.525, .545, .030, .044), (.520, .480, .008, .014)],
             beakb=[(.425, .515, .036, .022), (.480, .500, .030, .022), (.495, .515, .010, .012)], spread=spread_wing(.95, .34, y=.52, z=.06, tip=.30),
             tail=[(-.30, .50, .06, .030), (-.52, .50, .075, .016), (-.80, .49, .050, .010), (-1.05, .48, .016, .005)], eye=((.090, .600, .390, .021), dict(iris="#e8d98a")), vox=.0075, tris=8000, tex=768, headr=.30)
    S.paint = macaw_paint(q, True)
    S.detail = _flight(S, q)
    S.meta["kind"] = "fly"
    return S


@animal
def cockatoo():
    q = .44
    S = _parrot("cockatoo", q, dict(eye="#2a1810"), tail_long=.62, crest=((.06, .16, -.02), (.10, .22, -.03), (.13, .24, -.05), (.15, .20, -.07)))

    def paint(c):
        col = mix(solid(c, "#f6f5f0"), "#e4e2da", ss(-.1, .5, c.noise(12 / q, 3, 2)) * .5)
        col = mix(col, "#f3d13a", c.tag("crest") * ss(.05, .3, c.t("crest")))
        col = mix(col, "#f5e9a8", c.near((.10 * q, .85 * q, .23 * q), .05 * q) * .6)
        col = mix(col, "#2b2a2c", np.clip(c.tag("beak") + c.tag("foot"), 0, 1))
        return col
    S.paint = paint
    return S


# ---------------------------------------------------------------- совы
def _owl(name, q, tufts=False, disc=1.0):
    S = bird(name, q, [(-.20, .16, .08, .07, .07), (-.12, .28, .19, .165, .17), (.0, .46, .225, .20, .205), (.05, .62, .195, .17, .18), (.06, .72, .15, .135, .14)],
             [(.05, .66, .16), (.055, .76, .165), (.06, .82, .17)], (.060, .850, .185, .160, .160),
             [(.195, .850, .022, .022), (.225, .825, .017, .020), (.222, .790, .006, .009)], leg=(.085, .03, .24, .13, .03, .026, .04, .04), thighk=.85, toes=.72,
             wing=[(.175, .62, .04, .045, .09), (.222, .48, -.02, .046, .135), (.185, .32, -.09, .036, .10), (.085, .14, -.20, .016, .035)],
             tail=[(-.18, .16, .09, .035), (-.26, .02, .10, .022), (-.32, -.08, .07, .014)], eye=None, vox=.0070, tris=7500, tex=768, headr=.42)
    S.ell("disc", (.075 * q, .855 * q, .150 * q), (.085 * q, .100 * q, .058 * q), bone="head", k=.02 * q, mirror=True, tag="disc")
    S.eye((.074 * q, .872 * q, .195 * q), .037 * q, look=(.20, .0, 1), iris="#f0a81c", seat=.42)
    S.ell("brow", (.082 * q, .925 * q, .178 * q), (.064 * q, .016 * q, .040 * q), bone="head", k=.014 * q, mirror=True, tag="disc", roll=22)
    if tufts:
        S.tube("tuft", [(.110 * q, .96 * q, .06 * q, .030 * q, .034 * q), (.165 * q, 1.06 * q, .04 * q, .024 * q, .026 * q), (.205 * q, 1.15 * q, .02 * q, .006 * q, .008 * q)], bone="head", k=.02 * q, mirror=True, tag="tuft")
    S.detail = lambda c: plume(c, q, .045, .0032, 22, 20) * (1 - c.tag("disc"))
    return S


@animal
def snowy_owl():
    q = .62
    S = _owl("snowy_owl", q)

    def paint(c):
        y = c.y / q
        col = mix(solid(c, "#f6f6f3"), "#e3e4e4", ss(-.1, .5, c.noise(12 / q, 3, 2)) * .5)
        bar = ss(.16, .26, c.noise(17 / q, 2, 8, stretch=(.55, 2.6, .55))) * np.clip(c.tag("wing", "tail", "torso"), 0, 1) * ss(.25, -.35, c.n[:, 2] - .4) * ss(.82, .70, y)
        col = mix(col, "#4c4a4a", bar * .8)
        col = mix(col, "#1b1a1c", c.tag("beak"))
        return col
    S.paint = paint
    return S


@animal
def eagle_owl():
    q = .68
    S = _owl("eagle_owl", q, True)

    def paint(c):
        x, y, z = np.abs(c.x) / q, c.y / q, c.z / q
        n = c.noise(16 / q, 3, 2, stretch=(1, .45, 1))
        col = mix(solid(c, "#b98a55"), "#8d6238", ss(-.2, .5, c.noise(8 / q, 3, 5)))
        st = ss(.06, .22, c.noise(26 / q, 2, 8, stretch=(1, .28, 1)))
        col = mix(col, "#2f2118", st * .85)
        a, b, i, _ = c.spots("pl", lambda P: .045 * q, 3)
        col = mix(col, "#3a291c", ss(.30, .55, a) * c.tag("wing", "tail") * .7)
        col = mix(col, "#d8b98a", c.tag("disc") * .75)
        col = mix(col, "#efe6d4", c.near((.0, .775 * q, .17 * q), .055 * q) * .8)
        col = mix(col, "#2f2118", c.tag("tuft") * .8)
        col = mix(col, "#1b1a1c", c.tag("beak"))
        col = mix(col, "#cda878", c.tag("foot") * .8)
        return col
    S.paint = paint
    return S


# ---------------------------------------------------------------- хищники
def _eagle(name, q, spread=None, perched=True, tex=768, hook=1.0):
    wing = None if spread else [(.150, .62, .09, .042, .09), (.195, .48, .01, .044, .135), (.160, .30, -.12, .034, .10), (.070, .08, -.28, .016, .04)]
    if spread:  # корпус горизонтально
        body = [(-.34, .50, .05, .04, .04), (-.20, .50, .100, .075, .075), (.02, .50, .135, .095, .110), (.20, .51, .108, .088, .098), (.28, .52, .075, .066, .072)]
        neck = [(.20, .52, .105), (.30, .54, .078), (.36, .55, .070)]
        head, dy, dz = (.385, .555, .066, .062, .086), -.30, .185
        tail = [(-.30, .50, .06, .035), (-.48, .49, .12, .018), (-.66, .48, .16, .012)]
        leg = None
    else:
        body = [(-.24, .20, .06, .06, .06), (-.14, .30, .145, .135, .14), (.02, .46, .185, .165, .185), (.12, .60, .150, .13, .155), (.16, .69, .10, .09, .10)]
        neck = [(.11, .62, .125), (.16, .74, .086), (.185, .81, .078)]
        head, dy, dz = (.205, .835, .070, .068, .092), 0, 0
        tail = [(-.22, .20, .07, .035), (-.34, .04, .095, .020), (-.44, -.12, .085, .012)]
        leg = (.085, .03, .28, .15, .03, .024, .05, .04)
    hy, hz = head[1], head[0]
    S = bird(name, q, body, neck, head, [(hz + .065, hy + .005, .030, .030), (hz + .115, hy + .004, .026, .030), (hz + .150, hy - .028 * hook, .015, .020), (hz + .148, hy - .064 * hook, .005, .008)],
             beakb=[(hz + .060, hy - .030, .024, .012), (hz + .120, hy - .032, .014, .008)], leg=leg, wing=wing, spread=spread, tail=tail, thighk=1.2,
             eye=((.054, hy + .018, hz + .034, .0165), dict(iris="#d9a02a", lid=.45, lidk=.5)), vox=.0070 if not spread else .0085, tris=8000, tex=tex, headr=.32)
    S.ell("brow", (.050 * q, (hy + .046) * q, (hz + .048) * q), (.020 * q, .011 * q, .036 * q), bone="head", k=.010 * q, mirror=True, tag="head", roll=-14, yaw=12)
    S.detail = _flight(S, q) if spread else (lambda c: plume(c, q, .044, .0030, 22, 20))
    if spread:
        S.meta["kind"] = "fly"
    return S


def eagle_paint(q, spread, head="#c9974e", body="#5a3e28", dark="#38261a", tailc="#6b5038", beak="#3a3a3e", neckc=None):
    def paint(c):
        col = mix(solid(c, body), dark, ss(-.2, .5, c.noise(10 / q, 3, 2)))
        a, b, i, _ = c.spots("pl", lambda P: .044 * q, 3)
        col = mix(col, "#7d5c3c", ss(.5, .2, a) * .35)
        col = mix(col, neckc or head, np.clip(c.tag("neck") * ss(.15, .55, c.t("neck")) + c.tag("head"), 0, 1) * .9)
        if head != (neckc or head):
            col = mix(col, head, c.tag("head"))
        w, t = c.tag("wing"), c.t("wing")
        col = mix(col, dark, w * ss(.55, .85, t) * .8)
        if spread:
            v = c.lx("wing") / q
            col = mix(col, "#a08a70", w * ss(.03, -.02, v) * ss(-.12, -.06, v) * ss(.8, .5, t) * .45)
        col = mix(col, tailc, c.tag("tail"))
        col = mix(col, dark, c.tag("tail") * ss(.72, .85, c.t("tail")))
        col = mix(col, "#e9c24a", c.tag("beak") * ss(.35, .15, c.t("beak")))
        col = mix(col, beak, c.tag("beak") * ss(.2, .4, c.t("beak")))
        col = mix(col, "#e2b63c", c.tag("foot"))
        return col
    return paint


@animal
def golden_eagle():
    S = _eagle("golden_eagle", .84)
    S.paint = eagle_paint(.84, False)
    return S


def fingers(S, q, sw, n=6, L=.22, w=.030, spread_=.9):
    """Растопыренные маховые перья на конце крыла."""
    tip = sw[-1]
    for i in range(n):
        u = i / (n - 1)
        a = -.15 + u * spread_
        b = np.array([tip[0] - .10 - .05 * u, tip[1], tip[2] + tip[3] * .7 - u * tip[3] * 2.0])
        d = np.array([np.cos(a), .10, -np.sin(a)])
        l = L * (1.0 - .35 * abs(u - .35))
        S.tube("wing_f", [(*(b * q), w * q, .011 * q), (*((b + d * l * .5) * q), w * 1.05 * q, .009 * q), (*((b + d * l) * q), w * .5 * q, .007 * q)], bone="wing3", k=.012 * q, mirror=True, tag="finger", ref=(np.sin(a), 0, np.cos(a)), cap=.5)


@animal
def eagle_fly():
    q = .84
    sw = spread_wing(1.02, .42, y=.52, z=.06, tip=.62, sweep=.05, drop=.10)
    S = _eagle("eagle_fly", q, spread=sw)
    fingers(S, q, sw)
    p = eagle_paint(q, True)
    S.paint = lambda c: mix(p(c), "#2c1e15", c.tag("finger"))
    return S


@animal
def condor_fly():
    q = 1.15
    sw = spread_wing(1.22, .44, y=.52, z=.06, tip=.70, sweep=.02, drop=.08)
    S = _eagle("condor_fly", q, spread=sw, hook=.8, tex=1024)
    fingers(S, q, sw, n=7, L=.30, w=.032)
    S.ell("ruff", (0, .53 * q, .30 * q), (.10 * q, .095 * q, .045 * q), bone="neck1", k=.02 * q, tag="ruff")

    def paint(c):
        col = mix(solid(c, "#1f1d1f"), "#35312f", ss(-.2, .5, c.noise(8, 3, 2)))
        w, t, v = c.tag("wing"), c.t("wing"), c.lx("wing") / q
        col = mix(col, "#e9e6de", w * ss(.06, .0, v) * ss(.10, .2, t) * ss(.78, .66, t) * ss(-.1, .3, c.n[:, 1]))
        col = mix(col, "#f3f1ec", c.tag("ruff"))
        col = mix(col, "#b9786a", np.clip(c.tag("neck") * ss(.45, .7, c.t("neck")) + c.tag("head"), 0, 1) * (1 - c.tag("ruff")))
        col = mix(col, "#17161a", c.tag("finger"))
        col = mix(col, "#e8dcc0", c.tag("beak"))
        return col
    S.paint = paint
    return S


@animal
def gull_fly():
    q = .52
    sw = spread_wing(1.10, .24, y=.51, z=.07, tip=.22, sweep=.22, drop=.03, th=.024)
    S = _eagle("gull_fly", q, spread=sw, hook=.35, tex=512)

    def paint(c):
        col = solid(c, "#f6f5f1")
        w, t = c.tag("wing"), c.t("wing")
        col = mix(col, "#a9b3bd", w * ss(-.1, .4, c.n[:, 1]))
        col = mix(col, "#1e1f23", w * ss(.84, .90, t))
        col = mix(col, "#efb62e", c.tag("beak"))
        return col
    S.paint = paint
    return S


@animal
def vulture():
    q = .95
    S = _eagle("vulture", q)

    def paint(c):
        y = c.y / q
        col = mix(solid(c, "#6d5844"), "#4b3b2e", ss(-.2, .5, c.noise(8, 3, 2)))
        col = mix(col, "#c9b699", np.clip(c.tag("neck") * ss(.05, .3, c.t("neck")) * ss(.62, .45, c.t("neck")), 0, 1))
        col = mix(col, "#d8b3a2", np.clip(c.tag("neck") * ss(.5, .7, c.t("neck")) + c.tag("head"), 0, 1))
        col = mix(col, "#2a211c", c.tag("wing") * ss(.6, .85, c.t("wing")))
        col = mix(col, "#2a211c", c.tag("tail"))
        col = mix(col, "#5b564f", c.tag("beak"))
        col = mix(col, "#8a8478", c.tag("foot"))
        return col
    S.paint = paint
    return S


# ---------------------------------------------------------------- лесные
@animal
def capercaillie():
    q = .78
    S = bird("capercaillie", q, [(-.34, .40, .07, .07, .07), (-.20, .42, .165, .145, .15), (.02, .43, .205, .175, .19), (.18, .47, .155, .14, .16), (.25, .53, .10, .095, .11)],
             [(.18, .52, .12), (.26, .68, .085), (.28, .80, .074)], (.300, .825, .072, .068, .090), [(.365, .830, .030, .030), (.410, .822, .022, .024), (.436, .800, .007, .010)],
             leg=(.075, .0, .30, .17, .03, .021, .04, .01), thighk=1.3, wing=[(.155, .52, .14, .035, .08), (.200, .46, .0, .040, .115), (.165, .41, -.18, .032, .085), (.07, .38, -.34, .014, .03)],
             tail=[(-.30, .46, .08, .04), (-.40, .62, .16, .022), (-.44, .80, .26, .016), (-.45, .90, .28, .010)], eye=((.056, .840, .325, .0135), dict(iris="#5a3418", lid=.1)), vox=.0072, tris=8000, tex=768, headr=.36)
    S.tube("beard", [(0, .775, .335, .020, .025), (0, .735, .335, .016, .020), (0, .705, .325, .005, .006)], bone="head", k=.02 * q, tag="beard") if False else None

    def paint(c):
        x, y, z = np.abs(c.x) / q, c.y / q, c.z / q
        col = mix(solid(c, "#2b2e33"), "#3d4147", ss(-.2, .5, c.noise(14, 3, 2)))
        col = mix(col, "#1f4a40", c.tag("torso", "neck") * ss(.1, .6, c.n[:, 2]) * ss(.40, .50, y) * ss(.72, .62, y) * .85)
        col = mix(col, "#5b4230", c.tag("wing") * .85)
        col = mix(col, "#efece4", c.near((.17 * q, .50 * q, .13 * q), .030 * q))
        t = c.tag("tail")
        sp, _, i, _ = c.spots("tl", lambda P: .07 * q, 5)
        col = mix(col, "#e6e2d8", t * ss(.26, .18, sp) * ss(.45, .6, c.t("tail")) * .8)
        d = np.linalg.norm(np.stack([x, y, z], 1) - np.array([.058, .862, .322]), axis=1)
        col = mix(col, "#c8261e", c.tag("head") * ss(.032, .024, d))
        col = mix(col, "#e9dfc4", c.tag("beak"))
        col = mix(col, "#6d6259", c.tag("foot"))
        return col
    S.paint = paint
    S.detail = lambda c: plume(c, q, .040, .0026, 22, 12)
    return S


@animal
def woodpecker():
    q = .28
    S = bird("woodpecker", q, [(-.22, .16, .05, .05, .05), (-.12, .28, .125, .115, .12), (.0, .46, .155, .14, .15), (.09, .62, .125, .115, .13), (.13, .72, .09, .085, .09)],
             [(.08, .64, .115), (.13, .76, .092), (.16, .83, .088)], (.185, .850, .086, .084, .110), [(.275, .860, .026, .026), (.345, .855, .017, .017), (.415, .850, .004, .005)],
             leg=(.075, .03, .26, .16, .03, .022, .06, .05), wing=[(.120, .62, .07, .032, .07), (.155, .48, -.01, .036, .11), (.125, .32, -.12, .028, .085), (.045, .16, -.25, .012, .03)],
             tail=[(-.20, .17, .055, .030), (-.32, .02, .060, .016), (-.42, -.10, .030, .008)], eye=((.076, .872, .215, .020), dict(iris="#7a2a18", pupil="big", lid=.1)), vox=.0072, tris=6500, tex=512, headr=.30)

    def paint(c):
        x, y, z = np.abs(c.x) / q, c.y / q, c.z / q
        col = solid(c, "#1b1b1f")
        fr = np.clip(c.tag("torso", "neck") * ss(.05, .5, c.n[:, 2] - .2 * c.n[:, 1]), 0, 1)
        col = mix(col, "#efe4cf", fr)
        col = mix(col, "#cf2a22", c.tag("torso") * ss(.34, .24, y) * ss(.2, -.4, c.n[:, 1]))
        h = c.tag("head")
        col = mix(col, "#efe4cf", h * ss(.905, .885, y) * ss(.81, .83, y))
        col = mix(col, "#cf2a22", h * ss(.895, .915, y) * ss(.20, .10, z))
        col = mix(col, "#1b1b1f", h * ss(.900, .915, y) * ss(.10, .20, z))
        w, t = c.tag("wing"), c.t("wing")
        col = mix(col, "#f3efe6", w * ss(.18, .26, t) * ss(.48, .40, t) * ss(.0, .035, c.ly("wing") / q + .02))
        col = mix(col, "#f3efe6", w * ss(.55, .6, t) * (np.sin(c.s("wing") / q * 60) > .55))
        col = mix(col, "#4a4a50", np.clip(c.tag("beak", "foot"), 0, 1))
        return col
    S.paint = paint
    S.detail = lambda c: plume(c, q, .050, .0024)
    return S


@animal
def kookaburra():
    q = .42
    S = bird("kookaburra", q, [(-.22, .18, .06, .06, .06), (-.12, .28, .150, .135, .14), (.0, .44, .185, .165, .175), (.09, .60, .160, .14, .155), (.12, .70, .12, .11, .115)],
             [(.09, .64, .14), (.12, .75, .125), (.14, .81, .12)], (.160, .835, .130, .115, .140), [(.280, .845, .046, .036), (.38, .840, .036, .030), (.50, .828, .010, .012)],
             beakb=[(.275, .800, .042, .024), (.37, .800, .032, .018), (.485, .815, .008, .007)], leg=(.075, .03, .24, .14, .03, .020, .05, .04),
             wing=[(.150, .60, .06, .036, .08), (.188, .46, -.01, .040, .12), (.150, .30, -.12, .030, .09), (.055, .14, -.24, .012, .03)],
             tail=[(-.20, .19, .06, .030), (-.32, .04, .075, .016), (-.42, -.08, .06, .010)], eye=((.112, .860, .225, .022), dict(iris="#4a2c14", pupil="big", lid=.1)), vox=.0072, tris=6500, tex=512, headr=.34)

    def paint(c):
        x, y, z = np.abs(c.x) / q, c.y / q, c.z / q
        col = mix(solid(c, "#f0ebe0"), "#d9d0c0", ss(-.1, .5, c.noise(12 / q, 3, 2)) * .5)
        col = mix(col, "#5a4433", np.clip(c.tag("wing") + c.tag("torso") * ss(.0, -.5, c.n[:, 2]), 0, 1))
        col = mix(col, "#6fb0c9", c.tag("wing") * ss(.22, .32, c.t("wing")) * ss(.50, .42, c.t("wing")) * ss(-.02, .03, c.ly("wing") / q) * .8)
        h = c.tag("head")
        col = mix(col, "#4a372a", h * ss(.035, .02, np.abs(y - .862 + (z - .22) * .10)) * ss(.0, .06, z + .05) * ss(.3, .26, z) * .95)
        col = mix(col, "#6b5442", h * ss(.915, .935, y) * .6)
        t = c.tag("tail")
        col = mix(col, "#a8582e", t * .8)
        col = mix(col, "#2a201a", t * (np.sin(c.s("tail") / q * 46) > .4) * .9)
        col = mix(col, "#2a2624", c.tag("beak") * ss(.0, .3, c.n[:, 1] + .3))
        col = mix(col, "#7d7063", c.tag("foot"))
        return col
    S.paint = paint
    S.detail = lambda c: plume(c, q, .046, .0026)
    return S


@animal
def dodo():
    q = .82
    S = bird("dodo", q, [(-.34, .56, .08, .08, .10), (-.20, .54, .225, .19, .24), (.02, .52, .270, .21, .27), (.20, .56, .200, .17, .22), (.28, .64, .12, .12, .14)],
             [(.18, .66, .13), (.29, .80, .088), (.31, .93, .080), (.31, 1.01, .082)], (.335, 1.035, .092, .092, .115),
             [(.420, 1.035, .062, .062), (.520, 1.020, .042, .046), (.620, 1.015, .046, .056), (.690, .965, .024, .036), (.690, .915, .007, .012)], beakb=[(.42, .985, .046, .028), (.60, .955, .032, .026), (.655, .945, .012, .012)],
             leg=(.105, .0, .34, .20, .04, .036, .05, .01), wing=[(.20, .62, .14, .030, .06), (.262, .56, .04, .034, .08), (.262, .48, -.08, .026, .06), (.23, .43, -.16, .010, .02)],
             tail=[(-.32, .62, .06, .05), (-.40, .76, .10, .07), (-.48, .80, .09, .06), (-.54, .72, .03, .03)], eye=((.076, 1.060, .385, .017), dict(iris="#d9b23c", lid=.2)), vox=.0076, tris=8000, tex=768, headr=.42)
    S.disp = lambda c: np.abs(c.noise(22, 2, 3)) * .03 * c.tag("tail")

    def paint(c):
        x, y, z = np.abs(c.x) / q, c.y / q, c.z / q
        col = mix(solid(c, "#8a8782"), "#6d6a66", ss(-.2, .5, c.noise(10, 3, 2)))
        col = mix(col, "#b3afa7", c.belly(.0, -.7) * .7)
        col = mix(col, "#e6e2d8", np.clip(c.tag("tail") + c.tag("wing") * ss(.5, .8, c.t("wing")), 0, 1))
        col = mix(col, "#b9a08a", np.clip(c.tag("head") * ss(.33, .40, z) + c.tag("beak"), 0, 1))
        col = mix(col, "#3b332c", c.tag("beak") * ss(.55, .75, c.t("beak")))
        col = mix(col, "#c9a24a", c.tag("foot"))
        return col
    S.paint = paint
    S.detail = lambda c: plume(c, q, .036, .0026)
    return S
