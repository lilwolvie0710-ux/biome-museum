"""Море: рыбы, акулы, киты, головоногие, глубоководные."""
import numpy as np
from core import Sculpt, mix, ss, hexc, solid
from registry import animal


def vfin(S, name, pts, bone, k=.01, mirror=False, tag="fin", sub=None):
    """Плавник в вертикальной плоскости: точки (x,y,z,полухорда,толщина)."""
    S.tube(name, [(x, y, z, th, ch) for x, y, z, ch, th in pts], bone=bone, k=k, mirror=mirror, tag=tag, ref=(1, 0, 0), cap=.4, sub=sub or len(pts) * 5)


def hfin(S, name, pts, bone, k=.01, mirror=True, tag="fin", sub=None):
    """Плавник-крыло: наружу по x, хорда вдоль z."""
    S.tube(name, [(x, y, z, ch, th) for x, y, z, ch, th in pts], bone=bone, k=k, mirror=mirror, tag=tag, ref=(0, 0, 1), cap=.4, sub=sub or len(pts) * 5)


def sw_bones(S, q, zs, head_z, y=0):
    """Позвоночник рыбы: root в центре, s1..n к хвосту, head вперёд."""
    S.bone("root", None, (0, y * q, 0))
    S.bone("head", "root", (0, y * q, head_z * q))
    p = "root"
    for i, z in enumerate(zs):
        S.bone(f"s{i+1}", p, (0, y * q, z * q))
        p = f"s{i+1}"
    return ["root"] + [f"s{i+1}" for i in range(len(zs))]


def fish(name, q, body, eye, paint, caudal, dorsal=(), anal=(), pec=None, pelvic=None, vox=.011, tris=3200, tex=512, mouth=None, zs=(-.10, -.22, -.33), kind="fish", headr=.42, step=.03, amp=.0025, extra=None, iris="#d9b23c", seat=.45, pupil="big"):
    S = Sculpt(name, voxel=vox * q, tris=tris, tex=tex)
    S.size = q
    m = lambda *v: tuple(a * q for a in v)
    sw_bones(S, q, zs, .16)
    Z = [b[0] for b in body]
    span = Z[-1] - Z[0]
    bt = [(zs[2] - Z[0]) / span * .6, (zs[2] - Z[0]) / span, (zs[1] - Z[0]) / span, (zs[0] - Z[0]) / span, (.16 - Z[0]) / span]
    S.tube("body", [m(0, y, z, a, b, c) for z, y, a, b, c in body], bone=["s3", "s3", "s2", "s1", "root"][:0] or ["s3", "s2", "s1", "root", "head"], bt=[max(0, bt[0]), max(.01, bt[1]), bt[2], bt[3], bt[4]], k=.015 * q, tag="body", cap=.6, sub=28)
    for f in caudal:
        vfin(S, "caudal", [m(*p) for p in f], "s3", k=.012 * q, tag="caudal")
    for i, f in enumerate(dorsal):
        vfin(S, "dorsal", [m(*p) for p in f], "root" if f[0][2] > -.12 else "s1", k=.010 * q, tag="dorsal")
    for i, f in enumerate(anal):
        vfin(S, "anal", [m(*p) for p in f], "s1", k=.010 * q, tag="dorsal")
    if pec:
        S.bone("pec", "root", m(*pec[0][:3]), mirror=True)
        S.tube("pec", [m(x, y, z, ch, max(th, vox * 1.45)) for x, y, z, ch, th in pec], bone="pec", k=.006 * q, mirror=True, tag="pec", ref=(0, 1, -.4), cap=.4)
    if pelvic:
        S.tube("pelvic", [m(x, y, z, ch, max(th, vox * 1.45)) for x, y, z, ch, th in pelvic], bone="root", k=.008 * q, mirror=True, tag="pec", ref=(0, .3, 1), cap=.4)
    if mouth:
        S.cut_tube("mouth", [m(*p) for p in mouth], bone="head", k=.004 * q, mirror=True, sub=8)
    if extra:
        extra(S, m, q)
    ex, ey, ez, er = eye
    S.eye(m(ex, ey, ez), er * q, look=(1, .05, .35), iris=iris, pupil=pupil, seat=seat)
    S.q = q
    S.paint = lambda c: paint(c, c.x / q, c.y / q, c.z / q)

    def det(c):
        a, b, _, _ = c.spots("sc", lambda P: step * q, 3)
        f = np.clip(c.tag("caudal", "dorsal", "pec"), 0, 1)
        ray = np.abs(np.sin((c.s("caudal") * 0 + np.hypot(c.x, c.z) + c.y * .35) / q * 150))
        return -ss(.3, .8, a) * amp * q * (1 - f) + ray * .0022 * q * f
    S.detail = det
    S.meta = dict(kind=kind, headr=headr * q, headz=.08 * q)
    return S


def rays(c, a="#000", k=.25, f=150, q=1.0):
    return ss(.5, .95, np.abs(np.sin((np.hypot(c.x, c.z) + c.y * .35) / q * f))) * k


@animal
def clownfish():
    q = .26

    def paint(c, x, y, z):
        col = mix(solid(c, "#f2701a"), "#e04d10", ss(-.2, .5, c.noise(16, 2, 2)))
        for z0, w, b in ((.255, .042, .25), (.03, .050, -.55), (-.285, .030, .0)):
            d = np.abs(z - z0 + b * y * y * 3 + (.05 * np.exp(-(y / .06) ** 2) if z0 == .03 else 0) * -1)
            col = mix(col, "#141216", ss(w + .020, w + .010, d))
            col = mix(col, "#fbf8f2", ss(w, w - .008, d))
        f = np.clip(c.tag("caudal", "dorsal", "pec"), 0, 1)
        e = np.maximum.reduce([ss(.80, .92, c.t("caudal")) * c.tag("caudal"), ss(.75, .9, c.t("dorsal")) * c.tag("dorsal"), ss(.8, .92, c.t("pec")) * c.tag("pec")])
        return mix(col, "#141216", e * f)
    return fish("clownfish", q, [(-.36, 0, .022, .055, .055), (-.26, 0, .045, .095, .095), (-.08, .0, .085, .165, .160), (.10, .0, .100, .185, .175), (.26, -.005, .085, .140, .130), (.36, -.012, .055, .080, .075), (.42, -.02, .024, .035, .032)],
                (.075, .035, .315, .034), paint, [[(0, 0, -.34, .055, .016), (0, .0, -.43, .115, .013), (0, .0, -.52, .125, .011), (0, 0, -.56, .09, .009)]],
                [[(0, .13, .10, .13, .014), (0, .215, .06, .11, .012), (0, .245, .04, .06, .010)], [(0, .10, -.14, .085, .014), (0, .185, -.18, .085, .012), (0, .225, -.21, .045, .010)]],
                [[(0, -.10, -.12, .085, .014), (0, -.185, -.17, .075, .012), (0, -.215, -.19, .04, .010)]], [(.085, -.03, .16, .035, .012), (.150, -.04, .07, .085, .011), (.185, -.045, -.01, .075, .010), (.200, -.05, -.05, .03, .009)],
                [(.04, -.14, .14, .03, .012), (.065, -.23, .06, .045, .011), (.07, -.27, .02, .02, .010)], mouth=[(0, -.030, .425, .006, .006), (.045, -.038, .375, .006, .006)], iris="#e8a23a")


@animal
def tang():
    q = .34

    def paint(c, x, y, z):
        col = mix(solid(c, "#1f4fd0"), "#2f6cf0", ss(-.2, .5, c.noise(12, 2, 2)))
        yy = y - .02
        blk = ss(.14, .11, np.abs(np.hypot((z + .02) / 1.75, yy + .015) - .10)) * ss(.24, .19, z) * ss(-.05, .03, yy + .10 * (z + .3) + .05)
        eyeb = ss(.045, .030, np.hypot(z - .28, (yy - .06) * .9)) * 0
        inn = ss(.055, .035, np.hypot((z - .06) / 2.0, (yy - .005) * 1.25))
        col = mix(col, "#0b0d18", np.clip(ss(.105, .085, np.hypot((z + .03) / 2.4, (yy - .065))) - inn + eyeb, 0, 1) * ss(.25, .19, z))
        col = mix(col, "#0b0d18", c.tag("dorsal") * ss(.65, .85, c.t("dorsal")))
        cd = c.tag("caudal")
        col = mix(col, "#f6cf1e", cd * ss(.10, .2, c.t("caudal")))
        col = mix(col, "#0b0d18", cd * ss(.075, .095, np.abs(y)) * ss(.15, .3, c.t("caudal")))
        col = mix(col, "#f6cf1e", c.tag("pec") * ss(.5, .8, c.t("pec")))
        return col + 0 * blk[:, None]
    return fish("tang", q, [(-.36, 0, .018, .035, .035), (-.28, 0, .032, .075, .075), (-.10, .0, .060, .190, .185), (.08, .0, .070, .215, .205), (.24, -.005, .060, .165, .150), (.34, -.02, .042, .090, .080), (.41, -.035, .020, .040, .035)],
                (.050, .055, .300, .030), paint, [[(0, 0, -.34, .05, .013), (0, .07, -.44, .035, .011), (0, .14, -.54, .022, .010)], [(0, 0, -.34, .05, .013), (0, -.07, -.44, .035, .011), (0, -.14, -.54, .022, .010)], [(0, 0, -.35, .06, .012), (0, 0, -.46, .10, .010)]],
                [[(0, .15, .06, .19, .012), (0, .235, .0, .21, .011), (0, .275, -.05, .16, .010)], [(0, .10, -.20, .08, .012), (0, .20, -.24, .07, .010)]],
                [[(0, -.13, -.06, .16, .012), (0, -.225, -.10, .14, .010), (0, -.255, -.13, .09, .009)]], [(.060, -.02, .17, .03, .010), (.100, -.02, .09, .055, .009), (.120, -.03, .03, .04, .008)], mouth=None, iris="#e8d9a0")


@animal
def butterflyfish():
    q = .30

    def paint(c, x, y, z):
        col = mix(solid(c, "#f7d21c"), "#f3b70f", ss(-.2, .5, c.noise(12, 2, 2)))
        col = mix(col, "#fbf7e8", ss(-.05, .10, z - y * .4) * .85)
        col = mix(col, "#15131a", ss(.034, .024, np.abs(z - .285 - y * .10)))
        d = np.hypot(z + .17, y - .13)
        col = mix(col, "#15131a", ss(.060, .050, d))
        l = np.abs(((z * .75 + y * .66) * 17) % 1 - .5) * 2
        col = mix(col, "#4a4a52", ss(.18, .06, l) * ss(.22, .15, z) * ss(-.22, -.12, z) * .75)
        e = np.maximum(ss(.85, .95, c.t("dorsal")) * c.tag("dorsal"), 0)
        return mix(col, "#15131a", e)
    return fish("butterflyfish", q, [(-.32, 0, .016, .050, .050), (-.24, 0, .030, .120, .120), (-.08, .0, .055, .235, .225), (.08, .0, .062, .245, .225), (.22, -.01, .050, .155, .140), (.31, -.03, .034, .070, .060), (.40, -.05, .018, .028, .026), (.46, -.06, .010, .015, .015)],
                (.043, .010, .285, .032), paint, [[(0, 0, -.30, .06, .012), (0, 0, -.41, .105, .010), (0, 0, -.46, .10, .009)]],
                [[(0, .18, -.02, .17, .012), (0, .275, -.08, .17, .011), (0, .325, -.14, .11, .010)]], [[(0, -.17, -.06, .14, .012), (0, -.265, -.12, .13, .011), (0, -.31, -.16, .08, .010)]],
                [(.055, -.04, .15, .03, .010), (.095, -.05, .08, .055, .009), (.115, -.06, .02, .035, .008)], [(.02, -.20, .13, .03, .011), (.035, -.30, .04, .025, .010)])


@animal
def parrotfish():
    q = .55

    def paint(c, x, y, z):
        a, b, i, _ = c.spots("sc", lambda P: .050 * q, 3)
        col = mix(solid(c, "#1fa89a"), "#2f7fd0", ss(-.1, .2, z + c.noise(5, 2, 2) * .3))
        col = mix(col, "#e8609a", ss(.45, .75, a) * .75)
        col = mix(col, "#f08fb8", c.belly(-.1, -.7) * .7)
        col = mix(col, "#ffb03a", ss(.03, .015, np.abs(y - .02 - .5 * (z - .33))) * ss(.2, .26, z) * .9)
        col = mix(col, "#f3efe0", ss(.415, .43, z))
        f = np.clip(c.tag("caudal", "dorsal", "pec"), 0, 1)
        col = mix(col, "#2f9fd8", f * .8)
        col = mix(col, "#ff8fb0", f * ss(.35, .5, np.sin(c.y / q * 60)) * .5)
        return col
    return fish("parrotfish", q, [(-.38, 0, .025, .060, .060), (-.28, 0, .045, .090, .090), (-.08, .0, .085, .150, .150), (.12, .0, .100, .165, .165), (.28, .005, .085, .135, .130), (.38, -.005, .055, .085, .080), (.44, -.015, .028, .042, .040)],
                (.075, .055, .310, .026), paint, [[(0, 0, -.36, .065, .016), (0, 0, -.47, .12, .013), (0, 0, -.53, .13, .011)]], [[(0, .12, .02, .27, .013), (0, .185, -.02, .27, .011)]], [[(0, -.10, -.17, .13, .013), (0, -.16, -.20, .12, .011)]],
                [(.095, -.02, .19, .035, .011), (.155, -.01, .09, .07, .010), (.185, -.01, .01, .055, .009)], mouth=[(0, -.020, .452, .007, .007), (.035, -.030, .405, .006, .006)])


@animal
def tuna():
    q = 1.6

    def paint(c, x, y, z):
        col = mix(solid(c, "#dfe6ea"), "#1c3a63", ss(.0, .045, y + c.noise(3, 2, 2) * .02))
        col = mix(col, "#8fa6b8", ss(-.02, .02, y) * ss(.05, .03, y) * .7)
        col = mix(col, "#f0c62a", c.tag("finlet") * .95)
        col = mix(col, "#33465c", np.clip(c.tag("caudal") + c.tag("dorsal") * .7, 0, 1) * .8)
        return col

    def ext(S, m, q):
        for i in range(7):
            z = -.15 - i * .036
            h = np.interp(-z, [.15, .40], [.092, .035])
            for sg in (1, -1):
                vfin(S, "finlet", [m(0, sg * h, z, .012, .008), m(0, sg * (h + .030), z - .022, .006, .006)], "s2" if z > -.30 else "s3", k=.002 * q, tag="finlet")
    return fish("tuna", q, [(-.44, 0, .012, .012, .012), (-.36, 0, .026, .028, .028), (-.18, .0, .070, .085, .085), (.04, .0, .100, .128, .128), (.22, .0, .092, .112, .112), (.36, -.005, .058, .068, .068), (.46, -.012, .018, .022, .022)],
                (.060, .018, .365, .018), paint, [[(0, 0, -.42, .030, .012), (0, .085, -.475, .028, .010), (0, .175, -.545, .010, .008)], [(0, 0, -.42, .030, .012), (0, -.085, -.475, .028, .010), (0, -.175, -.545, .010, .008)]],
                [[(0, .10, .13, .050, .011), (0, .165, .08, .022, .009)], [(0, .10, -.07, .040, .011), (0, .175, -.13, .018, .009), (0, .225, -.18, .007, .007)]], [[(0, -.10, -.09, .038, .011), (0, -.175, -.15, .016, .009), (0, -.22, -.19, .007, .007)]],
                [(.092, -.01, .20, .026, .010), (.135, -.02, .09, .026, .009), (.150, -.03, -.02, .008, .008)], mouth=[(0, -.022, .470, .006, .006), (.040, -.034, .395, .005, .005)], vox=.0088, tris=5000, tex=512, kind="fast", step=.022, amp=.001, iris="#cfd6da")


@animal
def sunfish():
    q = 2.4
    S = Sculpt("sunfish", voxel=.0125 * q, tris=6000, tex=512)
    S.size = q
    m = lambda *v: tuple(a * q for a in v)
    sw_bones(S, q, (-.15, -.28), .15)
    S.bone("fintop", "s1", m(0, .20, -.20))
    S.bone("finbot", "s1", m(0, -.20, -.20))
    S.bone("pec", "root", m(.09, .0, .10), mirror=True)
    S.tube("body", [m(0, 0, -.34, .025, .19), m(0, 0, -.24, .055, .235), m(0, 0, -.02, .100, .265), m(0, 0, .18, .085, .205), m(0, -.005, .30, .055, .115), m(0, -.01, .38, .028, .045)], bone=["s2", "s1", "root", "root", "head", "head"], k=.02 * q, tag="body", cap=.6)
    vfin(S, "clav", [m(0, 0, -.33, .20, .018), m(0, 0, -.40, .185, .014)], "s2", k=.02 * q, tag="caudal")
    vfin(S, "top", [m(0, .17, -.20, .085, .022), m(0, .34, -.25, .058, .016), m(0, .52, -.31, .022, .013)], "fintop", k=.02 * q, tag="dorsal")
    vfin(S, "bot", [m(0, -.17, -.20, .085, .022), m(0, -.34, -.25, .058, .016), m(0, -.52, -.31, .022, .013)], "finbot", k=.02 * q, tag="dorsal")
    S.tube("pec", [m(.085, .0, .10, .030, .014), m(.125, .01, .04, .045, .013), m(.140, .01, -.01, .025, .013)], bone="pec", k=.008 * q, mirror=True, tag="pec", ref=(0, 1, 0))
    S.eye(m(.06, .035, .255), .020 * q, look=(1, 0, .3), iris="#c9ced0", pupil="big", seat=.45)

    def paint(c):
        y = c.y / q
        col = mix(solid(c, "#c9d0d4"), "#7d8a94", ss(.0, .25, y + c.noise(2.2, 3, 2) * .18))
        d, _, i, _ = c.spots("sp", lambda P: .10 * q, 3)
        col = mix(col, "#eef1f2", ss(.36, .2, d) * .5)
        return mix(col, "#5e6a74", np.clip(c.tag("dorsal", "caudal", "pec"), 0, 1) * .7)
    S.paint = paint
    S.detail = lambda c: c.noise(24, 3, 5) * .004
    S.meta = dict(kind="sunfish", headr=.4 * q, headz=.05 * q)
    return S


# ---------------------------------------------------------------- акулы
def shark(name, L, pal, head=None, dors=.13, tris=8000, white=.0, vox=.0072, tex=1024, eye=(.047, .012, .355, .0085), pecl=1.0, tips=None, stripes=False):
    q = L
    S = Sculpt(name, voxel=vox * q, tris=tris, tex=tex)
    S.size = q
    m = lambda *v: tuple(a * q for a in v)
    b = sw_bones(S, q, (-.08, -.20, -.32, -.42), .22)
    S.bone("jaw", "head", m(0, -.030, .30))
    S.bone("pec", "root", m(.05, -.035, .18), mirror=True)
    S.tube("body", [m(0, .012, -.46, .012, .013, .012), m(0, .006, -.38, .024, .022, .022), m(0, .002, -.22, .050, .046, .048), m(0, .0, -.02, .074, .072, .074), m(0, .0, .16, .076, .068, .072), m(0, .002, .30, .062, .048, .052), m(0, .004, .42, .034, .026, .022), m(0, .004, .485, .010, .009, .008)],
           bone=["s4", "s3", "s2", "s1", "root", "head", "head", "head"], k=.015 * q, tag="body", cap=.6, sub=34)
    vfin(S, "ct", [m(0, .015, -.445, .026, .010), m(0, .070, -.500, .026, .0085), m(0, .135, -.570, .014, .0075), m(0, .160, -.600, .006, .006)], "s4", k=.012 * q, tag="caudal")
    vfin(S, "cb", [m(0, .010, -.445, .024, .010), m(0, -.035, -.485, .020, .0085), m(0, -.080, -.525, .008, .007)], "s4", k=.012 * q, tag="caudal")
    vfin(S, "d1", [m(0, .055, .045, .058, .014), m(0, .055 + dors * .5, .0, .036, .011), m(0, .055 + dors * .9, -.048, .015, .008), m(0, .055 + dors, -.062, .006, .006)], "root", k=.016 * q, tag="dorsal")
    vfin(S, "d2", [m(0, .030, -.265, .020, .009), m(0, .055, -.290, .008, .007)], "s2", k=.008 * q, tag="dorsal")
    vfin(S, "an", [m(0, -.028, -.285, .018, .009), m(0, -.050, -.308, .008, .007)], "s2", k=.008 * q, tag="dorsal")
    S.tube("pel", [m(.018, -.040, -.165, .024, .009), m(.050, -.062, -.195, .014, .008), m(.066, -.072, -.215, .006, .006)], bone="s1", k=.008 * q, mirror=True, tag="pec", ref=(0, 0, 1))
    P = pecl
    S.tube("pecf", [m(.045, -.035, .175, .046, .016), m(.045 + .075 * P, -.055, .130, .038, .012), m(.045 + .145 * P, -.075, .070, .022, .009), m(.045 + .185 * P, -.085, .025, .008, .007)], bone="pec", k=.014 * q, mirror=True, tag="pec", ref=(0, 0, 1), cap=.4)
    if head:
        head(S, m, q)
    S.cut_tube("mouth", [m(0, -.034, .418, .007, .007), m(.028, -.040, .385, .0075, .0075), m(.050, -.036, .325, .007, .007)], bone="head", k=.004 * q, mirror=True, sub=10)
    for i in range(7):
        u = i / 6
        x, z = .004 + .043 * u, .414 - .078 * u ** 1.5
        S.tube("tooth", [m(x, -.030, z, .0042, .0042), m(x * .98, -.044, z - .003, .0018, .0018)], bone="head", k=.001 * q, mirror=True, tag="tooth", sub=2) if vox <= .0062 else None
    for i in range(5):
        z = .215 - i * .013
        S.cut_tube("gill", [m(.066 - .001 * i, .028, z, .0060, .0035), m(.078, -.004, z - .004, .0060, .0035), m(.066, -.034, z, .0060, .0035)], bone="root", k=.002 * q, mirror=True, sub=6)
    ex, ey, ez, er = eye
    S.eye(m(ex, ey, ez), er * q, look=(1, .05, .3), iris=pal.get("eye", "#1a1c20"), pupil="big", seat=.45)

    def paint(c):
        x, y, z = np.abs(c.x) / q, c.y / q, c.z / q
        n = c.noise(9 / q, 3, 2) * .012 + c.noise(26 / q, 2, 3) * .004
        col = mix(solid(c, pal["top"]), pal.get("top2", pal["top"]), ss(-.3, .4, c.noise(5 / q, 3, 5)))
        if stripes:
            st = ss(.25, .55, np.sin(z * 62 + c.noise(8 / q, 2, 7) * 3)) * ss(-.02, .02, y)
            col = mix(col, pal["dark"], st * .5)
        under = ss(.004, -.010, y + n - white + .012 * ss(.25, .4, z)) * np.clip(c.tag("body") + c.tag("pec") * ss(.1, -.5, c.n[:, 1]) * 2, 0, 1)
        col = mix(col, "#eef0ee", under)
        if tips:
            t = np.maximum.reduce([ss(.70, .84, c.t(k)) * c.tag(g) for k, g in (("d1", "dorsal"), ("pecf", "pec"), ("ct", "caudal"), ("cb", "caudal"))])
            col = mix(col, tips, t)
        col = mix(col, "#f4f1e8", c.tag("tooth"))
        col = mix(col, "#7a3c3a", ss(.004, .0, np.abs(y + .037 - .1 * (.05 - x) * 0)) * ss(.32, .34, z) * ss(.05, .046, x) * ss(-.2, -.6, c.n[:, 1]) * .5)
        return col
    S.paint = paint
    S.detail = lambda c: c.noise(60 / q * 1.5, 2, 5) * .0006 * q
    S.meta = dict(kind="shark", headr=.26 * q, headz=.10 * q)
    return S


@animal
def reef_shark():
    return shark("reef_shark", 1.7, dict(top="#8b8578", top2="#a39c8c"), tips="#1a1a1e", dors=.125, eye=(.048, .012, .355, .0085))


@animal
def great_white():
    return shark("great_white", 4.8, dict(top="#5f6b74", top2="#4b565f"), dors=.120, vox=.0060, tris=11000, white=-.004, eye=(.050, .012, .362, .0080), pecl=1.05)


@animal
def hammerhead():
    def head(S, m, q):
        S.tube("ham", [m(0, .006, .425, .040, .018), m(.055, .006, .432, .034, .016), m(.110, .004, .418, .030, .015), m(.142, .002, .398, .022, .014)], bone="head", k=.012 * q, mirror=True, tag="body", ref=(0, 0, 1), cap=.6)
    return shark("hammerhead", 3.4, dict(top="#7d7a68", top2="#64624f"), head=head, dors=.150, vox=.0066, tris=9500, eye=(.152, .003, .398, .0085))


@animal
def whale_shark():
    def head(S, m, q):
        S.tube("snout", [m(0, .006, .30, .078, .045), m(0, .004, .40, .076, .036), m(0, .0, .47, .062, .024)], bone="head", k=.02 * q, tag="body", cap=.5)
    S = shark("whale_shark", 8.5, dict(top="#4b5a68", top2="#3b4956"), head=head, dors=.085, vox=.0066, tris=9000, eye=(.078, .004, .425, .0055), pecl=1.0)
    p0 = S.paint
    q = 8.5

    def paint(c):
        x, y, z = np.abs(c.x) / q, c.y / q, c.z / q
        col = p0(c)
        up = ss(-.018, .004, y + .01) * np.clip(c.tag("body") + c.tag("pec", "dorsal", "caudal") * .8, 0, 1)
        d, _, i, _ = c.spots("dots", lambda P: np.where(P[:, 2] / q > .20, .015, .026) * q, 5)
        col = mix(col, "#dfe6e6", ss(.32, .22, d) * up * .85)
        ln = ss(.0016, .0006, np.abs(((z + .5) % .052) - .026) * ss(.22, .10, z)) * ss(.24, .16, z) * up
        return mix(col, "#b9c6ca", np.clip(ln, 0, 1) * .5)
    S.paint = paint
    return S


@animal
def manta():
    q = 3.6
    S = Sculpt("manta", voxel=.0080 * q, tris=8000, tex=1024)
    S.size = q
    m = lambda *v: tuple(a * q for a in v)
    S.bone("root", None, m(0, 0, 0))
    S.bone("head", "root", m(0, 0, .18))
    S.bone("wing1", "root", m(.10, 0, .02), mirror=True)
    S.bone("wing2", "wing1", m(.24, 0, .0), mirror=True)
    S.bone("wing3", "wing2", m(.38, 0, -.03), mirror=True)
    S.bone("tail1", "root", m(0, 0, -.20))
    S.bone("tail2", "tail1", m(0, 0, -.42))
    S.tube("body", [m(0, .0, -.24, .035, .018), m(0, .005, -.12, .095, .040, .030), m(0, .008, .04, .130, .054, .040), m(0, .004, .17, .115, .040, .034), m(0, .0, .235, .085, .020, .022)], bone="root", k=.02 * q, tag="body", cap=.6)
    hfin(S, "wing", [m(.05, .004, -.01, .200, .028), m(.18, .008, .0, .165, .019), m(.31, .010, -.015, .110, .013), m(.43, .006, -.055, .055, .0100), m(.52, .0, -.105, .016, .0085)], ["wing1", "wing1", "wing2", "wing3", "wing3"], k=.03 * q, tag="wing", sub=26)
    S.tube("ceph", [m(.072, .0, .215, .022, .014), m(.082, -.006, .285, .024, .010), m(.070, -.018, .340, .012, .008)], bone="head", k=.012 * q, mirror=True, tag="ceph", ref=(0, 1, 0))
    S.cut("mouthc", m(0, -.002, .262), m(.066, .016, .040), bone="head", k=.008 * q)
    S.tube("tail", [m(0, .004, -.22, .012, .012), m(0, .004, -.45, .0068, .0068), m(0, .0, -.72, .0050, .0050)], bone=["root", "tail1", "tail2"], k=.01 * q, tag="tail")
    vfin(S, "dors", [m(0, .015, -.205, .022, .009), m(0, .038, -.225, .009, .007)], "root", k=.006 * q)
    S.eye(m(.100, .008, .215), .0085 * q, look=(1, .05, .4), iris="#1a1a1c", pupil="big", seat=.4)

    def paint(c):
        x, y, z = np.abs(c.x) / q, c.y / q, c.z / q
        top = ss(-.25, .2, c.n[:, 1])
        up = mix(solid(c, "#22262e"), "#323844", ss(-.3, .4, c.noise(2.2, 3, 2)))
        sh = ss(.055, .02, np.abs(z - .105 + .55 * (x - .10) ** 2 * 4)) * ss(.055, .085, x) * ss(.24, .17, x)
        up = mix(up, "#e9edee", sh * .85)
        dn = mix(solid(c, "#f1f3f2"), "#8f979d", ss(.30, .48, x))
        d, _, i, _ = c.spots("sp", lambda P: .055 * q, 3)
        dn = mix(dn, "#2a2e36", ss(.24, .16, d) * (i > .55) * ss(.0, -.08, z))
        return mix(dn, up, top)
    S.paint = paint
    S.detail = lambda c: c.noise(20, 3, 5) * .003
    S.meta = dict(kind="manta", headr=.35 * q, headz=.04 * q)
    return S


@animal
def moray():
    from zoo_reptiles import path_body
    n = 40
    q = 1.5
    u = np.linspace(0, 1, n)
    x = .10 * np.sin(u * 8) * q * (1 - u * .5)
    z = (u - .5) * q
    r = q * np.interp(u, [0, .15, .5, .85, 1], [.008, .028, .046, .050, .044])
    S = path_body("moray", np.stack([x, 0 * x, z], 1), r, .0090 * q, 7000, 1024, .5, 8, k=.01, flat=1.35)
    hx, hz = x[-1], z[-1]
    S.bone("jaw", "head", (hx, -.02 * q, hz + .02 * q))
    vfin(S, "ridge", [(x[i], .052 * q * f, z[i], .030 * q, .0085 * q) for i, f in ((0, .3), (6, .8), (14, 1.0), (24, 1.1), (33, 1.1))][:0] or [(0, 0, 0, .001, .001), (0, .001, 0, .001, .001)], "root", k=.001) if False else None
    S.tube("ridge", [(x[i], (r[i] * 1.35 + .012 * q), z[i], .0080 * q, .026 * q * f) for i, f in ((0, .5), (5, .9), (12, 1.0), (20, 1.0), (28, 1.0), (35, .5))], bone=["s1", "s2", "s3", "s5", "s6", "s7"], k=.012 * q, tag="ridge", ref="up", sub=36)
    S.tube("skull", [(hx, .012 * q, hz - .02 * q, .046 * q, .056 * q), (hx, .018 * q, hz + .045 * q, .044 * q, .046 * q, .03 * q), (hx, .008 * q, hz + .110 * q, .028 * q, .026 * q, .016 * q), (hx, .004 * q, hz + .150 * q, .016 * q, .014 * q, .010 * q)], bone="head", k=.015 * q, tag="head")
    S.tube("jawb", [(hx, -.030 * q, hz + .0 * q, .036 * q, .020 * q), (hx, -.040 * q, hz + .07 * q, .026 * q, .013 * q), (hx, -.036 * q, hz + .135 * q, .014 * q, .009 * q)], bone="jaw", k=.008 * q, tag="jaw")
    for i in range(6):
        zz = hz + (.055 + i * .016) * q
        S.tube("tooth", [(hx + (.026 - i * .0028) * q, -.004 * q, zz, .0040 * q, .0040 * q), (hx + (.025 - i * .0028) * q, -.020 * q, zz, .0018 * q, .0018 * q)], bone="head", k=.001, tag="tooth", sub=2)
        S.tube("tooth", [(hx - (.026 - i * .0028) * q, -.004 * q, zz, .0040 * q, .0040 * q), (hx - (.025 - i * .0028) * q, -.020 * q, zz, .0018 * q, .0018 * q)], bone="head", k=.001, tag="tooth", sub=2)
    for sx in (1, -1):
        S.eye((hx + sx * .030 * q, .030 * q, hz + .085 * q), .0085 * q, look=(sx, .1, .5), iris="#e8c24a", pupil="round", seat=.4, mirror=False)

    def paint(c):
        d, d2, i, _ = c.spots("ly", lambda P: .050 * q, 3)
        col = mix(solid(c, "#e6c23a"), "#d99f22", ss(-.3, .4, c.noise(6, 3, 2)))
        col = mix(col, "#33240f", ss(.50, .36, d) * .9)
        col = mix(col, "#e9d27a", ss(.18, .10, d) * .8)
        col = mix(col, "#f5f0e2", c.tag("tooth"))
        col = mix(col, "#c98a86", c.tag("jaw") * ss(.3, .7, c.n[:, 1]))
        return col
    S.paint = paint
    S.detail = lambda c: c.noise(30, 3, 5) * .003
    S.meta = dict(kind="eel", headr=.22 * q, headz=.05 * q)
    return S


@animal
def seahorse():
    q = .34
    S = Sculpt("seahorse", voxel=.0100 * q, tris=5500, tex=512)
    S.size = q
    m = lambda *v: tuple(a * q for a in v)
    S.bone("root", None, m(0, .52, 0))
    S.bone("chest", "root", m(0, .62, .02))
    S.bone("head", "chest", m(0, .84, -.01))
    P = [(.36, .02), (.24, -.04), (.12, -.06), (.05, .0), (.06, .08)]
    p = "root"
    for i, (y, z) in enumerate(P):
        S.bone(f"tail{i+1}", p, m(0, y, z))
        p = f"tail{i+1}"
    a = np.linspace(0, 1, 26)
    pts = []
    for y, z, rx, rz in ((.86, -.035, .048, .050), (.76, .0, .070, .078), (.64, .035, .098, .118), (.52, .040, .098, .125), (.40, .015, .062, .070), (.28, -.03, .042, .044), (.16, -.062, .032, .033), (.07, -.030, .026, .026), (.050, .045, .021, .021), (.105, .085, .017, .017), (.145, .045, .014, .014), (.115, .010, .012, .012)):
        pts.append(m(0, y, z, rx, rz))
    S.tube("body", pts, bone=["head", "chest", "chest", "root", "tail1", "tail2", "tail3", "tail4", "tail5", "tail5", "tail5", "tail5"], k=.02 * q, tag="body", sub=60)
    S.tube("skull", [m(0, .880, -.045, .046, .052), m(0, .905, .035, .058, .060), m(0, .890, .10, .036, .040)], bone="head", k=.02 * q, tag="head")
    S.tube("snout", [m(0, .885, .10, .026, .028), m(0, .862, .19, .019, .020), m(0, .845, .262, .025, .029)], bone="head", k=.02 * q, tag="snout")
    for i in range(5):
        an = -1.0 + i * .5
        S.tube("crown", [m(0, .955, -.005, .014, .014), m(np.sin(an) * .035, 1.02, -.012 + np.cos(an) * .03 - .02, .008, .008)], bone="head", k=.008 * q, tag="crown", sub=3)
    vfin(S, "dorsal", [m(0, .52, -.055, .060, .010), m(0, .525, -.125, .065, .009), m(0, .53, -.160, .040, .008)], "root", k=.006 * q, tag="fin")
    S.bone("pec", "head", m(.045, .865, -.04), mirror=True)
    S.tube("pec", [m(.045, .865, -.035, .018, .009), m(.075, .868, -.075, .026, .0085), m(.085, .870, -.095, .014, .008)], bone="pec", k=.004 * q, mirror=True, tag="fin", ref=(0, 1, 0))
    S.eye(m(.050, .915, .055), .020 * q, look=(1, .05, .3), iris="#e8c23a", pupil="round", seat=.42)
    S.disp = lambda c: ss(.55, 1, np.cos(c.s("body") / q * 2 * np.pi / .043)) * .010 * q * c.tag("body")

    def paint(c):
        col = mix(solid(c, "#f0a82a"), "#d9701e", ss(-.3, .4, c.noise(16, 3, 2)))
        r = ss(.5, 1, np.cos(c.s("body") / q * 2 * np.pi / .043)) * c.tag("body")
        col = mix(col, "#fbe08a", r * .7)
        d, _, i, _ = c.spots("sp", lambda P: .06 * q, 3)
        col = mix(col, "#8f3c14", ss(.2, .12, d) * .6)
        return mix(col, "#ffd86a", c.tag("fin", "crown") * .6)
    S.paint = paint
    S.detail = lambda c: c.noise(120, 2, 5) * .0006
    S.meta = dict(kind="seahorse", headr=.30 * q, headz=.05 * q)
    return S


@animal
def octopus():
    q = 1.0
    S = Sculpt("octopus", voxel=.0105, tris=13000, tex=1024)
    S.size = .9
    S.bone("root", None, (0, .22, 0))
    S.bone("head", "root", (0, .30, .0))
    S.bone("mantle", "head", (0, .36, -.06))
    S.tube("mantle", [(0, .34, -.02, .11, .10), (0, .45, -.09, .165, .150), (0, .56, -.22, .175, .160), (0, .58, -.36, .120, .110), (0, .57, -.44, .05, .05)], bone=["head", "mantle", "mantle", "mantle", "mantle"], k=.05, tag="mantle")
    S.ell("skull", (0, .31, .02), (.125, .105, .115), bone="head", k=.05, tag="head")
    S.ell("web", (0, .16, .02), (.20, .085, .19), bone="root", k=.05, tag="arm")
    S.ell("brow", (.095, .385, .045), (.050, .046, .055), bone="head", k=.03, mirror=True, tag="head")
    S.eye((.128, .392, .058), .034, look=(1, .15, .5), iris="#e0b83a", pupil="flat", seat=.35)
    S.tube("siph", [(.10, .24, -.02, .030, .030), (.17, .21, .03, .024, .024)], bone="root", k=.02, tag="arm")
    for i in range(4):
        an = .38 + i * .78
        w = [.55, -.5, .6, -.45][i]
        J = []
        for u in np.linspace(0, 1, 9):
            a = an + w * np.sin(u * 3.4) * .55 * u
            r = .10 + .74 * u - .10 * u * u
            cu = max(0, u - .72) / .28
            y = .145 * (1 - u) ** 2 + .035 + .05 * np.sin(u * 6 + i) * u * (1 - u) + .10 * cu ** 2 * (1 if i % 2 else .4)
            J.append((np.sin(a) * r, y, np.cos(a) * r))
        R = np.interp(np.linspace(0, 1, 9), [0, .2, .6, 1], [.066, .052, .028, .0095])
        bn = []
        p = "root"
        for j, k_ in enumerate((0, 2, 4, 6)):
            S.bone(f"a{i+1}{'abcd'[j]}", p, J[k_], mirror=True)
            p = f"a{i+1}{'abcd'[j]}"
            bn.append(p)
        S.tube(f"arm{i}", [(*a, r, r * .9) for a, r in zip(J, R)], bone=bn, bt=[0, .25, .5, .75], k=.030, mirror=True, tag="arm", sub=26, ref="up")

    def paint(c):
        n = c.noise(5, 4, 2)
        col = mix(solid(c, "#b5482a"), "#7f2a1c", ss(-.25, .35, n))
        col = mix(col, "#d98858", ss(.15, .45, c.noise(13, 3, 6)) * .6)
        d, _, i, _ = c.spots("sp", lambda P: .045, 3)
        col = mix(col, "#e8b48a", ss(.22, .12, d) * .5)
        und = c.tag("arm") * ss(-.15, -.6, c.n[:, 1])
        col = mix(col, "#efc8b0", und * .85)
        s2, _, _, _ = c.spots("su", lambda P: .026, 7)
        return mix(col, "#fbe9dc", und * ss(.40, .30, s2) * ss(.12, .2, s2))
    S.paint = paint

    def det(c):
        und = c.tag("arm") * ss(-.15, -.6, c.n[:, 1])
        s2, _, _, _ = c.spots("su", lambda P: .026, 7)
        return c.noise(30, 3, 5) * .005 * (1 - und) + und * ss(.42, .30, s2) * ss(.10, .22, s2) * .005
    S.detail = det
    S.meta = dict(kind="octopus", headr=.45, headz=.05)
    return S


# ---------------------------------------------------------------- киты и дельфины
def whale(name, L, prof, pal, flukes=.115, dorsal=None, pec=None, eye=(.05, 0, .3, .006), vox=.0066, tris=9000, tex=1024, extra=None, mouth=None, headz=.28, hump=None, zs=(-.10, -.22, -.33, -.43)):
    q = L
    S = Sculpt(name, voxel=vox * q, tris=tris, tex=tex)
    S.size = q
    m = lambda *v: tuple(a * q for a in v)
    sw_bones(S, q, zs, headz)
    S.bone("jaw", "head", m(0, -.03, headz + .02))
    S.bone("pec", "root", m(*pec[0][:3]), mirror=True)
    S.tube("body", [m(0, y, z, a, b, c) for z, y, a, b, c in prof], bone=["s4", "s3", "s2", "s1", "root", "head"], bt=[0.02, .12, .25, .38, .55, .78], k=.02 * q, tag="body", cap=.7, sub=36)
    S.bone("fluke", "s4", m(0, prof[0][1], prof[0][0]))
    y0, z0 = prof[0][1], prof[0][0]
    F = flukes
    hfin(S, "fluke", [m(.004, y0, z0 + .012, .030, .010), m(F * .42, y0, z0 - .010, .030, .0085), m(F * .80, y0, z0 - .042, .017, .0070), m(F, y0, z0 - .070, .006, .0060)], "fluke", k=.012 * q, tag="fluke")
    if dorsal:
        vfin(S, "dorsal", [m(0, y, z, ch, th) for y, z, ch, th in dorsal], "s1" if dorsal[0][1] < -.05 else "root", k=.016 * q, tag="dorsal")
    S.tube("pecf", [m(x, y, z, ch, th) for x, y, z, ch, th in pec], bone="pec", k=.014 * q, mirror=True, tag="pec", ref=(0, .2, 1), cap=.5)
    if extra:
        extra(S, m, q)
    if mouth:
        S.cut_tube("mouth", [m(*p) for p in mouth], bone="head", k=.003 * q, mirror=True, sub=12)
    ex, ey, ez, er = eye
    S.eye(m(ex, ey, ez), er * q, look=(1, -.05, .3), iris="#2a1c14", pupil="big", seat=.5)
    S.q = q
    S.paint = lambda c: pal(c, np.abs(c.x) / q, c.y / q, c.z / q)
    S.detail = lambda c: c.noise(30 / q * 2, 3, 5) * .0008 * q
    S.meta = dict(kind="whale", headr=.26 * q, headz=.08 * q)
    return S


@animal
def dolphin():
    def pal(c, x, y, z):
        n = c.noise(4, 2, 2) * .02
        col = mix(solid(c, "#5f7284"), "#4a5b6c", ss(.02, .06, y + n))
        col = mix(col, "#93a5b2", ss(.022, .0, y + n) * .9)
        col = mix(col, "#e6ebec", ss(-.022, -.045, y + n) * c.tag("body"))
        return mix(col, "#465666", np.clip(c.tag("dorsal", "pec", "fluke"), 0, 1) * .8)

    def ext(S, m, q):
        S.tube("beak", [m(0, -.018, .36, .036, .024), m(0, -.026, .43, .020, .014), m(0, -.028, .485, .012, .009)], bone="head", k=.012 * q, tag="body")
    return whale("dolphin", 2.6, [(-.455, 0, .012, .016, .016), (-.36, 0, .022, .036, .034), (-.18, .0, .060, .068, .064), (.04, .0, .085, .085, .088), (.20, .0, .080, .078, .080), (.31, .002, .064, .064, .060), (.385, -.008, .034, .036, .028)], pal,
                 dorsal=[(.070, -.02, .050, .013), (.115, -.055, .030, .010), (.150, -.095, .009, .007)], pec=[(.055, -.050, .17, .026, .012), (.095, -.085, .125, .023, .010), (.130, -.115, .070, .008, .007)], eye=(.058, -.004, .325, .0085),
                 extra=ext, mouth=[(0, -.0275, .492, .004, .004), (.014, -.0285, .45, .004, .004), (.036, -.024, .375, .004, .004), (.048, -.012, .345, .0035, .0035)], vox=.0068, tris=7500)


@animal
def orca():
    def pal(c, x, y, z):
        col = solid(c, "#14161b")
        b = c.tag("body")
        w = ss(-.030, -.042, y - .02 * ss(.1, .3, z) + .012 * np.sin(z * 14)) * ss(-.32, -.26, z)
        w = np.maximum(w, ss(.055, .045, np.hypot((z + .20) / 1.9, (y + .02) * 1.4 - .3 * (z + .20)) + .012) * ss(-.03, .02, .03 - y))
        w = np.maximum(w, ss(.030, .023, np.hypot((z - .285) / 1.7, (y - .028) * 1.7 + .22 * (z - .285))))
        w = np.maximum(w, ss(-.018, -.028, y) * ss(.24, .28, z))
        col = mix(col, "#f3f4f2", np.clip(w, 0, 1) * b)
        sad = ss(.055, .035, np.hypot((z + .075) / 1.3, (y - .085) * 1.1)) * ss(.05, .07, y)
        return mix(col, "#7d858c", sad * b * .8)
    return whale("orca", 6.4, [(-.455, 0, .013, .018, .018), (-.36, 0, .026, .042, .040), (-.18, .0, .076, .082, .080), (.04, .0, .108, .102, .108), (.20, .0, .100, .092, .096), (.33, .0, .072, .068, .070), (.43, -.006, .034, .036, .034)], pal,
                 dorsal=[(.085, .02, .050, .015), (.170, -.005, .032, .012), (.255, -.025, .017, .009), (.290, -.034, .007, .007)], pec=[(.075, -.055, .19, .036, .014), (.130, -.085, .150, .046, .012), (.180, -.105, .100, .030, .009), (.200, -.112, .075, .010, .007)],
                 eye=(.070, .004, .335, .0060), mouth=[(0, -.022, .462, .004, .004), (.034, -.024, .415, .004, .004), (.058, -.018, .365, .004, .004)], flukes=.135, vox=.0068, tris=8500)


@animal
def narwhal():
    def pal(c, x, y, z):
        d, d2, i, _ = c.spots("sp", lambda P: .030 * 4.4, 3)
        col = solid(c, "#dfe3e2")
        up = ss(-.05, .06, y)
        col = mix(col, "#3f474e", np.clip(ss(.30, .42, .42 * up + .30 * up * (1 - d) + .22 * c.noise(5, 3, 2)), 0, 1) * .85)
        col = mix(col, "#444c54", ss(.34, .24, d) * ss(-.09, .0, y) * .85)
        return mix(col, "#ede3cb", c.tag("tusk"))

    def ext(S, m, q):
        S.tube("tusk", [m(.006, -.020, .40, .0092, .0092), m(.008, -.012, .60, .0070, .0070), m(.010, -.004, .86, .0040, .0040)], bone="head", k=.004 * q, tag="tusk", sub=20)
    S = whale("narwhal", 4.4, [(-.455, 0, .013, .018, .018), (-.36, 0, .028, .040, .038), (-.18, .0, .074, .078, .078), (.04, .0, .098, .098, .102), (.22, .0, .086, .086, .086), (.33, .0, .068, .070, .064), (.415, .0, .044, .050, .042)], pal,
              dorsal=[(.060, -.10, .15, .013), (.100, -.10, .11, .009)], pec=[(.065, -.055, .20, .026, .012), (.105, -.080, .165, .030, .010), (.130, -.088, .130, .014, .008)], eye=(.062, .0, .345, .0055), mouth=[(0, -.030, .452, .0035, .0035), (.030, -.030, .415, .0035, .0035)], extra=ext, vox=.0072, tris=8000)
    d0 = S.detail
    S.detail = lambda c: d0(c) + c.tag("tusk") * np.sin(c.s("tusk") * 42 + np.arctan2(c.x, c.y)) * .004
    return S


@animal
def humpback():
    q = 13.0

    def pal(c, x, y, z):
        n = c.noise(.9, 3, 2) * .02
        col = mix(solid(c, "#2a3138"), "#3a434c", ss(-.3, .4, c.noise(.7, 3, 4)))
        col = mix(col, "#cfd6d8", ss(-.040, -.062, y + n) * ss(-.08, .02, z) * c.tag("body") * .9)
        col = mix(col, "#e2e7e8", c.tag("pec") * np.clip(ss(.3, -.4, c.n[:, 1]) + ss(-.1, .3, c.noise(1.6, 2, 9)) * .5, 0, 1))
        col = mix(col, "#dfe4e5", c.tag("fluke") * ss(.1, -.5, c.n[:, 1]) * .8)
        g = ss(.55, .9, np.cos(np.arctan2(x, -y - .0) * 34)) * ss(-.028, -.040, y) * ss(-.05, .02, z) * c.tag("body")
        col = mix(col, "#1c2127", g * .55)
        d, _, i, _ = c.spots("bar", lambda P: .035 * q, 3)
        return mix(col, "#dcd8c8", ss(.20, .10, d) * (i > .72) * .7)

    def ext(S, m, q):
        for i in range(7):
            S.ell("tub", m(.020 + .010 * (i % 2), .040 - .004 * i, .33 + .020 * i), (.0050 * q,) * 3, bone="head", k=.004 * q, mirror=True, tag="body")
    S = whale("humpback", q, [(-.455, 0, .012, .016, .016), (-.36, 0, .022, .036, .034), (-.20, .0, .056, .064, .062), (.0, .0, .088, .080, .094), (.16, -.002, .092, .074, .106), (.30, -.004, .080, .054, .090), (.40, -.008, .056, .030, .058), (.475, -.012, .024, .012, .022)], pal,
              dorsal=[(.062, -.12, .036, .011), (.088, -.145, .012, .008)], pec=[(.078, -.050, .20, .024, .013), (.150, -.085, .150, .026, .011), (.225, -.115, .080, .021, .0095), (.285, -.135, .010, .010, .008)],
              eye=(.082, -.016, .295, .0042), extra=ext, mouth=[(0, -.018, .495, .0035, .0035), (.040, -.022, .44, .0035, .0035), (.075, -.030, .36, .0035, .0035), (.088, -.044, .30, .0035, .0035)], flukes=.150, vox=.0066, tris=11000)
    d0 = S.detail
    S.detail = lambda c: d0(c) - ss(.55, .9, np.cos(np.arctan2(np.abs(c.x), -c.y) * 34)) * ss(-.028, -.040, c.y / q) * ss(-.05, .02, c.z / q) * .05 * c.tag("body")
    return S


@animal
def sperm_whale():
    q = 14.0

    def pal(c, x, y, z):
        col = mix(solid(c, "#4a4d50"), "#36393d", ss(-.3, .4, c.noise(.8, 3, 4)))
        sc = ss(.93, .99, np.abs(np.sin(c.noise(.45, 2, 7) * 26 + z * 14 + y * 30))) * ss(.1, .3, z)
        col = mix(col, "#8a8e90", sc * .35)
        return mix(col, "#cfd1cd", ss(-.055, -.068, y) * ss(.24, .30, z) * .8)

    def ext(S, m, q):
        S.tube("jawb", [m(0, -.068, .20, .030, .018), m(0, -.076, .32, .016, .012), m(0, -.074, .435, .011, .009)], bone="jaw", k=.006 * q, tag="jaw")
        for i in range(4):
            vfin(S, "knob", [m(0, .055 - i * .009, -.16 - i * .045, .016, .010), m(0, .072 - i * .010, -.165 - i * .045, .007, .007)], "s2" if i < 2 else "s3", k=.008 * q)
    S = whale("sperm_whale", q, [(-.455, 0, .013, .018, .018), (-.36, 0, .026, .040, .036), (-.20, .0, .062, .060, .066), (.0, .0, .082, .078, .086), (.18, .0, .082, .084, .080), (.34, .004, .074, .086, .062), (.44, .006, .062, .078, .056), (.49, .008, .042, .056, .042)], pal,
              dorsal=[(.066, -.10, .036, .013), (.084, -.115, .015, .010)], pec=[(.070, -.055, .16, .026, .012), (.110, -.085, .125, .028, .011), (.130, -.100, .095, .014, .009)], eye=(.070, -.042, .185, .0036), extra=ext, flukes=.145, vox=.0070, tris=9500, headz=.16)
    d0 = S.detail
    S.detail = lambda c: d0(c) + ss(.05, .5, np.abs(c.noise(1.1, 3, 11, stretch=(1, .5, .22)))) * .045 * ss(.12, -.02, c.z / q) * c.tag("body")
    return S


# ---------------------------------------------------------------- бездна
@animal
def anglerfish():
    q = .62
    S = Sculpt("anglerfish", voxel=.0098 * q, tris=9000, tex=1024)
    S.size = q
    m = lambda *v: tuple(a * q for a in v)
    sw_bones(S, q, (-.18, -.30), .10)
    S.bone("jaw", "head", m(0, -.10, .10))
    S.bone("lure1", "head", m(0, .27, .16))
    S.bone("lure2", "lure1", m(0, .47, .30))
    S.bone("pec", "root", m(.20, -.02, -.04), mirror=True)
    S.tube("body", [m(0, .0, -.42, .035, .055), m(0, .0, -.30, .085, .11), m(0, .0, -.10, .215, .235), m(0, .02, .08, .255, .255, .24), m(0, .05, .24, .215, .175, .16), m(0, .06, .34, .12, .09, .08)], bone=["s2", "s2", "s1", "root", "head", "head"], k=.03 * q, tag="body")
    S.tube("jawb", [m(0, -.16, .04, .20, .10), m(0, -.155, .22, .195, .085), m(0, -.10, .38, .135, .055), m(0, -.055, .455, .055, .030)], bone="jaw", k=.03 * q, tag="jaw")
    S.cut("maw", m(0, -.030, .32), m(.165, .078, .21), bone="head", k=.02 * q)
    rg = np.random.default_rng(4)
    for i in range(9):
        a = -1.25 + i * .3125
        x, z = np.sin(a) * .155, .235 + np.cos(a) * .175
        h = .060 + .055 * rg.random()
        S.tube("tooth", [m(x, -.105, z, .0125, .0125), m(x * .86, -.105 + h * .6, z - .008, .0085, .0085), m(x * .72, -.105 + h, z - .026, .0035, .0035)], bone="jaw", k=.004 * q, tag="tooth", sub=5)
        x, z = np.sin(a) * .135, .20 + np.cos(a) * .155
        h = .045 + .045 * rg.random()
        S.tube("tooth", [m(x, .050, z, .0115, .0115), m(x * .85, .050 - h, z - .016, .0035, .0035)], bone="head", k=.004 * q, tag="tooth", sub=4)
    S.tube("rod", [m(0, .245, .16, .016, .016), m(0, .38, .20, .0105, .0105), m(0, .47, .31, .0095, .0095), m(0, .455, .45, .0090, .0090)], bone=["head", "lure1", "lure2", "lure2"], k=.012 * q, tag="rod", sub=18)
    S.ell("bulb", m(0, .440, .480), m(.034, .034, .040), bone="lure2", k=.012 * q, tag="bulb")
    S.eye(m(.165, .165, .215), .022 * q, look=(1, .3, .7), iris="#9fc4c0", pupil="big", seat=.35)
    vfin(S, "caud", [m(0, 0, -.40, .06, .018), m(0, 0, -.52, .13, .013), m(0, 0, -.60, .11, .011)], "s2", k=.012 * q, tag="fin")
    vfin(S, "dors", [m(0, .14, -.20, .08, .016), m(0, .235, -.26, .06, .012)], "s1", k=.012 * q, tag="fin")
    vfin(S, "anal", [m(0, -.13, -.22, .07, .016), m(0, -.22, -.27, .05, .012)], "s1", k=.012 * q, tag="fin")
    S.tube("pec", [m(.20, -.02, -.04, .04, .016), m(.285, -.02, -.10, .075, .012), m(.33, -.02, -.15, .06, .011)], bone="pec", k=.012 * q, mirror=True, tag="fin", ref=(0, 1, 0))
    for i in range(26):
        a, b = rg.uniform(.4, 2.6), rg.uniform(-.28, .16)
        p = np.array([np.sin(a) * .235, .02 + np.cos(a) * .235, b]) * (1 - .5 * max(0, -b - .05))
        S.ell("wart", m(*p), (.014 * q,) * 3, bone="root", k=.014 * q, mirror=True, tag="body")

    def paint(c):
        col = mix(solid(c, "#3a2620"), "#1d1412", ss(-.3, .4, c.noise(7, 3, 2)))
        col = mix(col, "#5b3c30", ss(.1, .5, c.noise(16, 3, 5)) * .5)
        col = mix(col, "#e8e6d8", c.tag("tooth"))
        col = mix(col, "#a8fff0", c.tag("bulb"))
        z, y = c.z / q, c.y / q
        ins = ss(.20, .12, np.hypot(np.hypot(c.x / q / .9, (y + .03) * 2.0), (z - .30) * .8)) * (1 - c.tag("tooth"))
        return mix(col, "#4a1218", ins * .85)
    S.paint = paint
    S.detail = lambda c: c.noise(40, 4, 5) * .004 * (1 - c.tag("tooth", "bulb"))
    S.meta = dict(kind="angler", headr=.50 * q, headz=.08 * q)
    return S


@animal
def gulper():
    """Большерот."""
    from zoo_reptiles import path_body
    n = 40
    q = 1.7
    u = np.linspace(0, 1, n)
    x = .06 * np.sin(u * 9) * q * (1 - u)
    z = (u - .62) * q * 1.05
    r = q * np.interp(u, [0, .3, .7, 1], [.0052, .010, .028, .042])
    S = path_body("gulper", np.stack([x, 0 * x, z], 1), r, .0078 * q, 7000, 512, .5, 8, k=.01)
    hz = z[-1]
    m = lambda *v: tuple(a * q for a in v)
    S.bone("jaw", "head", (0, -.03 * q, hz))
    S.tube("skull", [(0, .015 * q, hz, .045 * q, .035 * q), (0, .030 * q, hz + .10 * q, .062 * q, .020 * q), (0, .036 * q, hz + .22 * q, .038 * q, .013 * q), (0, .036 * q, hz + .27 * q, .016 * q, .009 * q)], bone="head", k=.02 * q, tag="head")
    S.tube("pouch", [(0, -.035 * q, hz - .04 * q, .040 * q, .045 * q), (0, -.075 * q, hz + .06 * q, .086 * q, .080 * q), (0, -.085 * q, hz + .18 * q, .076 * q, .066 * q), (0, -.060 * q, hz + .275 * q, .030 * q, .026 * q)], bone="jaw", k=.02 * q, tag="pouch")
    S.cut_tube("cav", [(0, -.030 * q, hz + .02 * q, .030 * q, .020 * q), (0, -.045 * q, hz + .12 * q, .074 * q, .060 * q), (0, -.040 * q, hz + .22 * q, .062 * q, .052 * q), (0, -.030 * q, hz + .32 * q, .030 * q, .034 * q)], bone="jaw", k=.008 * q)
    S.ell("bulb", tuple(np.array([x[0], 0, z[0]])), (.013 * q,) * 3, bone="s1", k=.008 * q, tag="bulb")
    S.eye((.022 * q, .044 * q, hz + .235 * q), .0075 * q, look=(1, .3, .7), iris="#9fc4c0", pupil="big", seat=.35)

    def paint(c):
        col = mix(solid(c, "#1f1a24"), "#120f18", ss(-.3, .4, c.noise(5, 3, 2)))
        col = mix(col, "#5a2b3a", c.tag("pouch") * .45)
        return mix(col, "#ff9ad0", c.tag("bulb"))
    S.paint = paint
    S.detail = lambda c: np.abs(np.sin(c.s("pouch") / q * 130)) * .004 * c.tag("pouch") + c.noise(30, 2, 5) * .002
    S.meta = dict(kind="eel", headr=.25 * q, headz=.12 * q)
    return S


@animal
def giant_squid():
    q = 3.2
    S = Sculpt("giant_squid", voxel=.0078 * q, tris=11000, tex=1024)
    S.size = q
    m = lambda *v: tuple(a * q for a in v)
    S.bone("root", None, m(0, 0, 0))
    S.bone("mantle", "root", m(0, 0, -.06))
    S.bone("head", "root", m(0, 0, .06))
    S.tube("mantle", [m(0, 0, -.60, .010, .010), m(0, 0, -.48, .045, .045), m(0, 0, -.26, .085, .085), m(0, 0, -.06, .092, .092), m(0, 0, .02, .080, .080)], bone="mantle", k=.02 * q, tag="mantle", cap=.6)
    hfin(S, "fin", [m(.02, 0, -.44, .11, .012), m(.10, 0, -.45, .085, .009), m(.155, 0, -.46, .03, .008)], "mantle", k=.012 * q, tag="mantle")
    S.tube("head", [m(0, 0, .02, .062, .060), m(0, 0, .09, .068, .060), m(0, 0, .15, .058, .052)], bone="head", k=.012 * q, tag="head")
    S.eye(m(.066, .004, .085), .028 * q, look=(1, .05, .25), iris="#d9c9a0", pupil="big", seat=.42)
    for i in range(5):
        an = .35 + i * .62
        L = .52 if i != 2 else 1.02
        dx, dy = np.sin(an), np.cos(an)
        J, R = [], []
        for u in np.linspace(0, 1, 8):
            sp = .034 + .070 * u ** .8 + (.03 * np.sin(u * 7 + i))
            J.append(m(dx * sp + .02 * np.sin(u * 5 + i * 2) * u, dy * sp * .9 - .03 * u * u, .14 + L * u))
            r = np.interp(u, [0, .5, 1], [.020, .013, .0055]) if i != 2 else np.interp(u, [0, .1, .8, .88, 1], [.012, .0085, .0080, .018, .0065])
            R.append(r * q)
        p = "head"
        bn = []
        for j, k_ in enumerate((0, 2, 4, 6)):
            S.bone(f"a{i+1}{'abcd'[j]}", p, J[k_], mirror=True)
            p = f"a{i+1}{'abcd'[j]}"
            bn.append(p)
        S.tube(f"arm{i}", [(*a, r, r) for a, r in zip(J, R)], bone=bn, bt=[0, .25, .5, .75], k=.008 * q, mirror=True, tag="arm", sub=22)

    def paint(c):
        col = mix(solid(c, "#a83a2c"), "#6f1f1c", ss(-.3, .4, c.noise(2.2, 4, 2)))
        d, _, i, _ = c.spots("sp", lambda P: .014 * q, 3)
        col = mix(col, "#e8a08a", ss(.3, .15, d) * .35)
        return mix(col, "#dba08a", c.tag("arm") * ss(.2, .8, c.t("arm2")) * .4)
    S.paint = paint
    S.detail = lambda c: c.noise(10, 3, 5) * .008
    S.meta = dict(kind="squid", headr=.26 * q, headz=.05 * q)
    return S


@animal
def dumbo():
    """Осьминог Дамбо."""
    q = .55
    S = Sculpt("dumbo", voxel=.0115 * q, tris=7000, tex=512)
    S.size = q
    m = lambda *v: tuple(a * q for a in v)
    S.bone("root", None, m(0, .55, 0))
    S.bone("head", "root", m(0, .62, 0))
    S.bone("wing1", "head", m(.19, .86, -.04), mirror=True)
    S.bone("wing2", "wing1", m(.36, .90, -.06), mirror=True)
    S.tube("mantle", [m(0, 1.02, -.06, .10, .09), m(0, .90, -.05, .215, .200), m(0, .72, .0, .235, .225), m(0, .56, .02, .20, .20), m(0, .46, .02, .16, .16)], bone="head", k=.03 * q, tag="mantle")
    S.tube("earf", [m(.17, .86, -.05, .080, .026), m(.30, .93, -.07, .105, .022), m(.44, .95, -.09, .085, .018), m(.51, .93, -.10, .035, .015)], bone=["wing1", "wing1", "wing2", "wing2"], k=.03 * q, mirror=True, tag="fin", ref=(0, 1, 0), cap=.5)
    S.eye(m(.165, .665, .165), .052 * q, look=(.75, .0, .8), iris="#2a2f44", pupil="big", seat=.42)
    S.ell("web", m(0, .40, .02), m(.27, .10, .27), bone="root", k=.05 * q, tag="arm")
    for i in range(4):
        an = .39 + i * .785
        dx, dz = np.sin(an), np.cos(an)
        J = [m(dx * .13, .46, dz * .13), m(dx * .27, .37, dz * .27), m(dx * .37, .26, dz * .37), m(dx * .43, .16, dz * .43), m(dx * .50, .12, dz * .50)]
        for j, k_ in enumerate((0, 1, 2)):
            S.bone(f"a{i+1}{'abc'[j]}", "root" if j == 0 else f"a{i+1}{'abc'[j-1]}", J[k_], mirror=True)
        S.tube(f"arm{i}", [(*a, r * q, r * q) for a, r in zip(J, (.075, .062, .044, .028, .012))], bone=[f"a{i+1}a", f"a{i+1}b", f"a{i+1}c", f"a{i+1}c", f"a{i+1}c"], k=.07 * q, mirror=True, tag="arm")

    def paint(c):
        col = mix(solid(c, "#f0a9a0"), "#e07f86", ss(-.3, .4, c.noise(8, 3, 2)))
        col = mix(col, "#fbd9c8", c.near((.10 * q, .60 * q, .20 * q), .16 * q) * .6)
        return mix(col, "#c95c74", c.tag("arm") * ss(.45, .2, c.y / q) * .6)
    S.paint = paint
    S.detail = lambda c: c.noise(40, 2, 5) * .0012
    S.meta = dict(kind="dumbo", headr=.5 * q, headz=.05 * q)
    return S
