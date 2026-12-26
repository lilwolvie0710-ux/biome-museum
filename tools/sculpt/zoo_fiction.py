"""Динозавры и существа вымышленных миров (собственная лепка «по мотивам»)."""
import numpy as np
from core import Sculpt, mix, ss, hexc, solid
from quad import tune, quad, ear, horn, mouth, nostril, world2head
from zoo_hoofed import head_long, shag
from zoo_giants import wrinkles, elephant_base
from zoo_marine import vfin, hfin
from zoo_reptiles import scales
from zoo_birds import plume, spread_wing, fingers
from registry import animal


def spikes(S, pts, h, r, bone, k=.004, lean=.5, tag="crest"):
    for i, (x, y, z) in enumerate(pts):
        b = bone(z) if callable(bone) else bone
        S.tube("crest", [(x, y - h[i] * .15, z, r[i] * .55, r[i]), (x, y + h[i], z - h[i] * lean, r[i] * .22, r[i] * .25)], bone=b, k=k, tag=tag, sub=3)


# ---------------------------------------------------------------- тероподы
def theropod(name, L, torso, neck, tail, skull, jaw, eye, legs, legr, arms, armr, paint, teeth=(10, .012, .0042), brow=None, toes=(.050, .0125), sickle=False, vox=.0058, tris=13000, tex=1024, step=.012, iris="#d9952a", crest=None, handL=.03):
    q = L
    S = Sculpt(name, voxel=vox * q, tris=tris, tex=tex)
    S.size = .35 * q
    m = lambda *v: tuple(a * q for a in v)
    hy = torso[2][1]
    S.bone("root", None, m(0, hy, 0))
    S.bone("chest", "root", m(0, torso[4][1], torso[4][0]))
    S.bone("neck1", "chest", m(0, neck[0][1], neck[0][0]))
    S.bone("neck2", "neck1", m(0, neck[1][1], neck[1][0]))
    S.bone("head", "neck2", m(0, skull[0][1], skull[0][0]))
    S.bone("jaw", "head", m(0, jaw[0][1], jaw[0][0]))
    p = "root"
    tb = []
    for i, t in enumerate(tail[:-1]):
        S.bone(f"tail{i+1}", p, m(0, t[1], t[0]))
        p = f"tail{i+1}"
        tb.append(p)
    S.tube("tail", [m(0, y, z, a, b, c) for z, y, a, b, c in tail], bone=["root"] + tb, bt=[0] + [(i + .55) / len(tail) for i in range(len(tb))], k=.03 * q, tag="tail")
    S.tube("torso", [m(0, y, z, a, b, c) for z, y, a, b, c in torso], bone=["root", "root", "root", "root", "chest", "chest"][:len(torso)], k=.03 * q, tag="torso", cap=.7)
    S.tube("neck", [m(0, y, z, a, b, c) for z, y, a, b, c in neck], bone=["chest", "neck1", "neck2", "head"][:len(neck)], k=.030 * q, tag="neck")
    S.tube("skull", [m(0, y, z, a, b, c) for z, y, a, b, c in skull], bone="head", k=.012 * q, tag="head", cap=.6)
    S.tube("jawb", [m(0, y, z, a, b, c) for z, y, a, b, c in jaw], bone="jaw", k=.004 * q, tag="jaw", cap=.6)
    if brow:
        S.ell("brow", m(*brow[0]), m(*brow[1]), bone="head", k=.006 * q, mirror=True, tag="head", pitch=-12)
    ex, ey, ez, er = eye
    S.eye(m(ex, ey, ez), er * q, look=(1, .1, .55), iris=iris, pupil="slit", seat=.45)
    n, tl, tr = teeth
    z0, z1 = skull[1][0], skull[-1][0]
    rg = np.random.default_rng(3)
    for i in range(n):
        u = i / (n - 1)
        z = z0 + (z1 - z0) * (.12 + .84 * u)
        sx = np.interp(z, [s[0] for s in skull], [s[2] for s in skull]) * (.86 if u < .9 else .55)
        sy = np.interp(z, [s[0] for s in skull], [s[1] - s[4] for s in skull])
        l = tl * (.65 + .55 * rg.random()) * (1.0 if 0.2 < u < .9 else .7)
        S.tube("tooth", [m(sx, sy + tr * 1.6, z, tr, tr * 1.1), m(sx * .98, sy - l, z - l * .25, tr * .28, tr * .28)], bone="head", k=.0008 * q, mirror=True, tag="tooth", sub=3)
        if i % 2 == 0 and u < .95:
            jx = np.interp(z, [s[0] for s in jaw], [s[2] for s in jaw]) * .82
            jy = np.interp(z, [s[0] for s in jaw], [s[1] + s[3] for s in jaw])
            S.tube("tooth", [m(jx, jy - tr, z, tr * .85, tr * .9), m(jx, jy + l * .7, z - l * .15, tr * .25, tr * .25)], bone="jaw", k=.0008 * q, mirror=True, tag="tooth", sub=3)
    # ноги
    for i in range(4):
        S.bone(f"hleg{i+1}", "root" if i == 0 else f"hleg{i}", m(*legs[i]), mirror=True)
    a, b, c, d = (np.array(j) for j in legs)
    ra, rb, rc, rd = legr
    S.tube("thigh", [m(*(a * [.75, 1, 1]), *ra), m(*(a * .5 + b * .5), ra[0] * .55 + rb[0] * .42, ra[1] * .55 + rb[1] * .42), m(*b, *rb)], bone=["hleg1", "hleg1", "hleg2"], k=.03 * q, mirror=True, tag="leg")
    S.tube("shin", [m(*b, *rb), m(*(b * .7 + c * .3), rb[0] * .92, rb[1] * .98), m(*(b * .25 + c * .75), rc[0] * 1.05, rc[1] * 1.05), m(*c, rc[0] * 1.12, rc[1] * 1.12)], bone=["hleg2", "hleg2", "hleg2", "hleg3"], k=.012 * q, mirror=True, tag="leg")
    S.tube("meta", [m(*c, rc[0] * 1.12, rc[1] * 1.12), m(*(c * .5 + d * .5), rd[0] * .88, rd[1] * .88), m(*d, *rd)], bone=["hleg3", "hleg3", "hleg4"], k=.006 * q, mirror=True, tag="leg")
    tL, tR = toes
    for i, an in enumerate((-.42, 0.02, .46)):
        if sickle and i == 0:
            x, y, z = d + [-.6 * tR, tR * .6, tR * .8]
            S.tube("toe", [m(x, y, z, tR * .7, tR * .7), m(x - .1 * tL, y + .30 * tL, z + .32 * tL, tR * .55, tR * .6)], bone="hleg4", k=.003 * q, mirror=True, tag="paw", sub=4)
            S.tube("claw", [m(x - .1 * tL, y + .30 * tL, z + .32 * tL, tR * .45, tR * .55), m(x - .12 * tL, y + .46 * tL, z + .58 * tL, tR * .33, tR * .42), m(x - .12 * tL, y + .22 * tL, z + .80 * tL, tR * .10, tR * .12)], bone="hleg4", k=.001 * q, mirror=True, tag="claw", sub=8)
            continue
        dx, dz = np.sin(an), np.cos(an)
        l = tL * (1.08 if i == 1 else .92)
        S.tube("toe", [m(d[0], d[1] * .9, d[2], tR, tR), m(d[0] + dx * l * .5, tR * .95, d[2] + dz * l * .5, tR * .84, tR * .84), m(d[0] + dx * l, tR * .75, d[2] + dz * l, tR * .70, tR * .70)], bone="hleg4", k=.004 * q, mirror=True, tag="paw", sub=8)
        S.tube("claw", [m(d[0] + dx * l * .97, tR * .8, d[2] + dz * l * .97, tR * .48, tR * .50), m(d[0] + dx * (l + tR * 2.1), tR * .22, d[2] + dz * (l + tR * 2.1), tR * .14, tR * .14)], bone="hleg4", k=.001 * q, mirror=True, tag="claw", sub=4)
    # лапки
    a, b, c = (np.array(j) for j in arms)
    S.bone("arm1", "chest", m(*a), mirror=True)
    S.bone("arm2", "arm1", m(*b), mirror=True)
    S.bone("hand", "arm2", m(*c), mirror=True)
    S.tube("arm", [m(*a, armr[0], armr[0] * 1.2), m(*b, armr[1], armr[1])], bone="arm1", k=.010 * q, mirror=True, tag="leg")
    S.tube("arm", [m(*b, armr[1], armr[1]), m(*c, armr[2], armr[2])], bone="arm2", k=.004 * q, mirror=True, tag="leg")
    for i in range(3 if sickle else 2):
        o = (i - 1) * .35 if sickle else (i - .5) * .5
        e = c + np.array([np.sin(o) * handL * .5, -handL * .55, handL * .75])
        S.tube("fing", [m(*c, armr[2] * .7, armr[2] * .7), m(*(c * .45 + e * .55 + [0, handL * .12, 0]), armr[2] * .55, armr[2] * .55), m(*e, armr[2] * .42, armr[2] * .42)], bone="hand", k=.002 * q, mirror=True, tag="paw", sub=6)
        S.tube("claw", [m(*e, armr[2] * .36, armr[2] * .36), m(*(e + [0, -handL * .32, handL * .02]), armr[2] * .11, armr[2] * .11)], bone="hand", k=.001 * q, mirror=True, tag="claw", sub=3)
    if crest:
        crest(S, m, q)
    S.q = q
    S.paint = lambda c: paint(c, np.abs(c.x) / q, c.y / q, c.z / q)
    S.detail = lambda c: (scales(c, step * q, .0022 * q) + c.noise(26 / q * 2, 3, 5) * .0022 * q) * (1 - c.tag("tooth", "claw"))
    S.meta = dict(kind="theropod", headr=.17 * q, headz=.05 * q)
    return S


@animal
def trex():
    def paint(c, x, y, z):
        n = c.noise(.9, 4, 2)
        col = mix(solid(c, "#6e5a3e"), "#4a3c29", ss(-.25, .35, n))
        st = ss(.15, .55, np.sin(z * 62 + c.noise(.8, 2, 7) * 3.2)) * ss(-.35, .35, c.n[:, 1] + .25)
        col = mix(col, "#2f261b", st * .62 * (1 - .5 * c.tag("head")))
        col = mix(col, "#b39c70", c.belly(.15, -.6) * .75)
        col = mix(col, "#7a5a38", c.tag("head") * ss(.44, .47, y) * .5)
        a, b, _, _ = c.spots("sc", lambda P: .012 * 11.5, 4)
        col = mix(col, "#241d14", ss(.55, .9, a) * .30)
        col = mix(col, "#efe6cc", c.tag("tooth"))
        col = mix(col, "#8a4a44", np.clip(c.tag("jaw") * ss(.45, .8, c.n[:, 1]) + c.tag("head") * ss(-.75, -.95, c.n[:, 1]) * ss(.30, .33, z), 0, 1) * .9)
        return mix(col, "#1f1a16", c.tag("claw"))
    return theropod("trex", 11.5, torso=[(-.10, .295, .055, .050, .070), (-.03, .298, .072, .060, .092), (.05, .292, .080, .062, .102), (.13, .290, .076, .060, .096), (.20, .305, .060, .056, .078), (.245, .335, .045, .048, .055)],
                    neck=[(.19, .318, .054, .055, .072), (.250, .358, .044, .050, .058), (.285, .405, .041, .046, .050), (.302, .432, .040, .040, .046)],
                    tail=[(-.06, .296, .060, .052, .076), (-.16, .300, .046, .042, .056), (-.28, .306, .030, .031, .038), (-.40, .312, .018, .020, .023), (-.50, .318, .010, .011, .012), (-.58, .325, .003, .004, .004)],
                    skull=[(.285, .440, .040, .036, .030), (.330, .447, .046, .036, .030), (.375, .444, .034, .032, .024), (.420, .436, .026, .026, .020), (.452, .430, .017, .016, .013)],
                    jaw=[(.300, .396, .034, .014, .022), (.345, .388, .030, .010, .020), (.400, .386, .022, .008, .016), (.440, .390, .012, .006, .010)],
                    eye=(.038, .466, .345, .0058), brow=((.031, .480, .350), (.014, .008, .022)),
                    legs=[(.062, .275, .000), (.082, .180, .062), (.070, .090, -.032), (.070, .020, .012)], legr=[(.046, .078), (.032, .042), (.0155, .0190), (.0155, .0160)],
                    arms=[(.058, .268, .205), (.066, .240, .212), (.060, .228, .236)], armr=(.0125, .0088, .0066), paint=paint, teeth=(11, .0112, .0044), handL=.018)


@animal
def raptor():
    def paint(c, x, y, z):
        n = c.noise(4.5, 4, 2)
        col = mix(solid(c, "#7a6a44"), "#55502f", ss(-.25, .35, n))
        st = ss(.0, .5, np.sin(z * 74 + c.noise(4, 2, 7) * 3.0)) * ss(-.25, .35, c.n[:, 1] + .2)
        col = mix(col, "#2a2a1e", st * .80 * (1 - .6 * c.tag("head")))
        col = mix(col, "#d8cba0", c.belly(.10, -.6) * .85)
        col = mix(col, "#a8452a", np.clip(c.tag("head") * ss(.505, .52, y) + c.tag("crest"), 0, 1) * .8)
        a, b, _, _ = c.spots("sc", lambda P: .012 * 2.9, 4)
        col = mix(col, "#241f14", ss(.55, .9, a) * .28)
        col = mix(col, "#efe6cc", c.tag("tooth"))
        col = mix(col, "#8a4a44", c.tag("jaw") * ss(.45, .8, c.n[:, 1]) * .9)
        return mix(col, "#1b1815", c.tag("claw"))

    def crest(S, m, q):
        for i in range(7):
            u = i / 6
            z, y = .255 - .075 * u, .535 - .085 * u
            S.tube("crest", [m(0, y - .004, z, .0040, .0080), m(0, y + .020 * (1 - .5 * u), z - .034, .0028, .0036)], bone="head" if i < 3 else "neck2", k=.003 * q, tag="crest", sub=4)
    return theropod("raptor", 2.9, torso=[(-.09, .315, .032, .032, .042), (-.03, .320, .043, .038, .056), (.05, .322, .050, .040, .064), (.11, .335, .048, .040, .060), (.165, .362, .038, .036, .048), (.195, .392, .028, .030, .036)],
                    neck=[(.150, .372, .034, .035, .048), (.198, .418, .026, .029, .034), (.222, .468, .023, .026, .028), (.232, .500, .022, .023, .024)],
                    tail=[(-.06, .318, .036, .034, .046), (-.17, .326, .024, .024, .029), (-.30, .336, .0145, .015, .017), (-.42, .344, .0095, .010, .010), (-.52, .350, .0060, .0065, .0065), (-.60, .354, .0030, .0032, .0032)],
                    skull=[(.222, .508, .024, .022, .020), (.258, .513, .0265, .020, .018), (.295, .506, .0180, .016, .013), (.332, .498, .0125, .012, .010), (.358, .494, .0080, .0075, .0065)],
                    jaw=[(.234, .480, .019, .008, .013), (.270, .475, .016, .006, .011), (.312, .475, .011, .005, .008), (.346, .478, .006, .004, .005)],
                    eye=(.021, .524, .270, .0062), brow=((.0175, .534, .274), (.0085, .0050, .0150)), iris="#e8c02a",
                    legs=[(.040, .295, .000), (.056, .205, .058), (.050, .105, -.036), (.050, .020, .012)], legr=[(.029, .052), (.0205, .027), (.0100, .0125), (.0105, .0110)],
                    arms=[(.040, .325, .160), (.054, .275, .150), (.050, .262, .215)], armr=(.0125, .0088, .0068), paint=paint, teeth=(9, .0075, .0032), sickle=True, toes=(.058, .0082), vox=.0050, tris=12000, step=.011, handL=.055, crest=crest)


# ---------------------------------------------------------------- четвероногие динозавры
def dino_paint(H, a, b, belly, stripe=None, sf=20, step=.05, extra=None):
    def paint(c):
        n = c.noise(3.2 / H, 4, 2)
        col = mix(solid(c, a), b, ss(-.25, .35, n))
        if stripe:
            st = ss(.1, .55, np.sin(c.z / H * sf + c.noise(2.2 / H, 2, 7) * 3)) * ss(-.3, .4, c.n[:, 1] + .2)
            col = mix(col, stripe, st * .55)
        col = mix(col, belly, c.belly(.0, -.7) * .7)
        p, _, _, _ = c.spots("sc", lambda P: step * H, 4)
        col = mix(col, "#1f1a14", ss(.55, .9, p) * .28)
        return extra(c, col) if extra else col
    return paint


@animal
def triceratops():
    H = 2.7
    S = Sculpt("triceratops", voxel=.0068 * H, tris=13000, tex=1024)
    f = tune("bull", H, fat=1.18, leg=.90, legfat=1.35, foot="col", pad=(.082, .050, .090), tail=[(-.52, .74), (-.74, .60), (-.98, .46), (-1.22, .38), (-1.46, .36)], tailr=[.15, .10, .060, .032, .010], neck=[(.40, .76, .15, .15, .19), (.56, .76, .13, .13, .15), (.66, .76, .12, .12, .13)],
             torso=[(-.62, .72, .13, .10, .13), (-.44, .78, .20, .16, .25), (-.12, .80, .245, .175, .34), (.16, .78, .235, .165, .34), (.36, .77, .19, .16, .28), (.52, .76, .14, .14, .20)])
    o = quad(S, f, toes=4, neckk=.16, tailk=1.6)
    p, s = (0, o[1] - .02 * H, o[2]), .86 * H
    with S.at(p, pitch=26, scale=s):
        S.bone("jaw", "head", (0, -.13, .10))
        S.ell("frill", (0, .200, -.235), (.310, .345, .042), bone="head", k=.05, tag="frill", pitch=-72)
        S.tube("skull", [(0, .02, -.05, .155, .13, .13), (0, .02, .12, .165, .125, .12), (0, -.02, .28, .115, .105, .10), (0, -.055, .41, .060, .085, .075), (0, -.095, .505, .022, .055, .045)], bone="head", k=.04, tag="head", cap=.5)
        S.tube("jawb", [(0, -.13, .06, .10, .055), (0, -.155, .22, .080, .045), (0, -.165, .37, .045, .035), (0, -.150, .455, .018, .022)], bone="jaw", k=.016, tag="jaw")
        S.ell("cheekh", (.170, -.06, .06), (.045, .035, .05), bone="head", k=.03, mirror=True, tag="horn")
        S.tube("horn", [(.080, .10, .13, .052, .052), (.108, .235, .235, .038, .038), (.118, .335, .400, .022, .022), (.112, .375, .555, .006, .006)], bone="head", k=.02, mirror=True, tag="horn", cap=.7)
        S.tube("hornn", [(0, .055, .335, .040, .046), (0, .135, .385, .024, .028), (0, .200, .440, .006, .007)], bone="head", k=.02, tag="horn")
        for i in range(8):
            a = -1.45 + i * .414 if i else -1.45
            c_, s_ = np.cos(np.radians(-72)), np.sin(np.radians(-72))
            ex, ey = np.sin(a) * .310, np.cos(a) * .345
            S.ell("epo", (ex, .200 + ey * c_, -.235 + ey * s_), (.036, .036, .030), bone="head", k=.012, tag="horn")
        S.eye((.150, .055, .165), .021, look=(1, .1, .3), iris="#8a5a2a", pupil="round", seat=.5)
        S.tube("lidr", [(.128, .100, .115, .020, .018), (.146, .102, .165, .022, .018), (.130, .082, .215, .018, .016)], bone="head", k=.012, mirror=True, tag="head")
        nostril(S, (.050, -.03, .430), (.022, .026, .034))
        mouth(S, [(0, -.150, .50), (.045, -.125, .40), (.10, -.105, .22)], .010)
    hy, hz = p[1], p[2]

    def ext(c, col):
        fr = c.tag("frill")
        d = np.hypot(c.x / s, np.hypot((c.y - hy) / s - .32, (c.z - hz) / s + .16) - .0)
        fc = mix(solid(c, "#8a6a42"), "#b8603a", ss(.12, .20, d) * ss(.36, .28, d))
        fc = mix(fc, "#3a2a1c", ss(.35, .7, np.sin(np.arctan2(c.x, c.y - hy - .30 * s - (c.z - hz)) * 11)) * ss(.16, .26, d) * .6)
        col = mix(col, fc, fr * ss(-.2, .3, c.n[:, 2]))
        col = mix(col, "#dcd0b0", c.tag("horn"))
        col = mix(col, "#4a3c2e", c.tag("horn") * np.clip(ss(.75, 1.0, c.t("horn")) + ss(.7, 1, c.t("hornn")), 0, 1) * .7)
        col = mix(col, "#4d4334", np.clip(c.tag("head") * ss(.40, .48, (c.z - hz) / s), 0, 1))
        return col
    S.paint = dino_paint(H, "#6f6448", "#4d4a36", "#b0a27c", "#39382a", 17, .050, ext)
    S.detail = lambda c: (scales(c, .050 * H, .009) + wrinkles(c, 5 / H, .008)) * (1 - c.tag("horn"))
    S.meta = dict(kind="elephant", headr=.62 * H, headz=.10 * H)
    return S


@animal
def stegosaurus():
    H = 2.9
    S = Sculpt("stegosaurus", voxel=.0068 * H, tris=12500, tex=1024)
    f = tune("bull", H, foot="col", pad=(.070, .045, .078), legfat=1.2,
             torso=[(-.66, .72, .12, .10, .12), (-.44, .80, .20, .17, .25), (-.14, .80, .235, .19, .32), (.14, .66, .205, .16, .27), (.36, .52, .145, .12, .18), (.50, .45, .10, .09, .12)],
             neck=[(.44, .47, .105, .10, .13), (.62, .42, .075, .075, .085), (.76, .39, .058, .058, .062)],
             fl=[(.130, .46, .30), (.150, .30, .23), (.135, .16, .28), (.135, .065, .28), (.135, .035, .30)], hl=[(.130, .74, -.42), (.150, .48, -.30), (.135, .22, -.44), (.135, .070, -.42), (.135, .035, -.39)],
             flr=[(.080, .110), (.066, .072), (.050, .052), (.050, .054), (.05, .06)], hlr=[(.095, .175), (.075, .098), (.052, .060), (.052, .058), (.05, .06)],
             tail=[(-.60, .72), (-.86, .68), (-1.12, .66), (-1.36, .66), (-1.58, .68)], tailr=[.13, .085, .052, .034, .016])
    o = quad(S, f, toes=3, neckk=.12, tailk=1.4)
    p, s = (0, o[1], o[2]), .30 * H
    with S.at(p, pitch=20, scale=s):
        S.bone("jaw", "head", (0, -.12, .10))
        S.tube("skull", [(0, .0, -.05, .17, .15), (0, .02, .20, .16, .14), (0, -.02, .52, .10, .10), (0, -.05, .80, .055, .06)], bone="head", k=.06, tag="head")
        S.tube("jawb", [(0, -.14, .05, .12, .06), (0, -.155, .40, .075, .045), (0, -.14, .72, .040, .03)], bone="jaw", k=.02, tag="jaw")
        S.eye((.14, .07, .32), .036, look=(1, .1, .3), iris="#a8762a", seat=.45)
    P = [(.60, .465, .10), (.46, .555, .16), (.30, .705, .23), (.12, .86, .31), (-.08, .97, .38), (-.28, .985, .40), (-.48, .945, .35), (-.68, .815, .26), (-.88, .745, .18), (-1.06, .705, .12)]
    for i, (z, y, h) in enumerate(P):
        sx = .055 if i % 2 else -.055
        bn = "neck1" if z > .5 else "chest" if z > .1 else "spine" if z > -.2 else "hips" if z > -.55 else "tail1" if z > -.8 else "tail2"
        w = h * .40
        S.tube("plate", [(sx * H, (y - .05) * H, z * H, .016 * H, w * .55 * H), ((sx * 1.4) * H, (y + h * .42) * H, (z - .02) * H, .016 * H, w * H), ((sx * 1.6) * H, (y + h * .92) * H, (z - .05) * H, .011 * H, w * .18 * H)], bone=bn, k=.012 * H, tag="plate", ref=(1, 0, 0), cap=.3)
    for j, z in enumerate((-1.38, -1.50)):
        S.tube("thag", [(.02 * H, .675 * H, z * H, .024 * H, .024 * H), (.15 * H, .78 * H, (z - .07) * H, .016 * H, .016 * H), (.25 * H, .86 * H, (z - .17) * H, .004 * H, .004 * H)], bone="tail4", k=.012 * H, mirror=True, tag="horn")

    def ext(c, col):
        t = c.t("plate")
        pc = mix(solid(c, "#a5542c"), "#e0a04a", ss(.25, .8, t))
        pc = mix(pc, "#5a2f1c", ss(.1, .4, np.abs(np.sin(c.y / H * 26 + c.noise(3 / H, 2, 3) * 4))) * .25)
        col = mix(col, pc, c.tag("plate"))
        return mix(col, "#d9ccaa", c.tag("horn"))
    S.paint = dino_paint(H, "#66704a", "#465036", "#a9ac80", "#2f3826", 16, .045, ext)
    S.detail = lambda c: scales(c, .045 * H, .008) * (1 - c.tag("horn", "plate")) + np.sin(c.y / H * 160) * .002 * c.tag("plate")
    S.meta = dict(kind="elephant", headr=.32 * H, headz=.08 * H)
    return S


@animal
def brachiosaurus():
    H = 1.0  # в долях; масштаб q
    q = 6.0  # высота плеч
    S = Sculpt("brachiosaurus", voxel=.0092 * q, tris=13000, tex=1024)
    S.size = q
    m = lambda *v: tuple(a * q for a in v)
    S.bone("root", None, m(0, .78, -.05))
    S.bone("hips", "root", m(0, .72, -.35))
    S.bone("spine", "root", m(0, .78, -.05))
    S.bone("chest", "spine", m(0, .84, .22))
    N = [(.42, .98, .125, .15, .17), (.58, 1.20, .090, .105, .115), (.72, 1.48, .070, .082, .085), (.83, 1.78, .057, .066, .066), (.92, 2.06, .050, .054, .054), (.99, 2.22, .046, .046, .050)]
    p = "chest"
    for i in range(5):
        S.bone(f"neck{i+1}", p, m(0, N[i][1], N[i][0]))
        p = f"neck{i+1}"
    S.bone("head", p, m(0, N[-1][1], N[-1][0]))
    S.bone("jaw", "head", m(0, 2.215, 1.02))
    T = [(-.62, .66, .125), (-.88, .54, .085), (-1.14, .44, .052), (-1.40, .38, .030), (-1.66, .35, .014), (-1.86, .34, .004)]
    p = "hips"
    for i in range(5):
        S.bone(f"tail{i+1}", p, m(0, T[i][1], T[i][0]))
        p = f"tail{i+1}"
    S.tube("tail", [m(0, y, z, r, r, r * 1.1) for z, y, r in T], bone=["hips"] + [f"tail{i+1}" for i in range(5)], bt=[0, .1, .28, .46, .64, .82], k=.09 * q, tag="tail")
    S.tube("torso", [m(0, .67, -.58, .13, .12, .14), m(0, .73, -.36, .215, .17, .25), m(0, .77, -.04, .260, .185, .32), m(0, .84, .22, .245, .18, .31), m(0, .92, .40, .170, .16, .22)], bone=["hips", "hips", "spine", "chest", "chest"], k=.06 * q, tag="torso", cap=.7)
    S.tube("neck", [m(0, y, z, a, b, c) for z, y, a, b, c in N], bone=["chest"] + [f"neck{i+1}" for i in range(5)], bt=[0, .12, .32, .52, .72, .9], k=.10 * q, tag="neck")
    S.tube("skull", [m(0, 2.225, .985, .048, .044), m(0, 2.262, 1.030, .050, .052, .040), m(0, 2.232, 1.095, .040, .030), m(0, 2.212, 1.165, .036, .022), m(0, 2.206, 1.195, .022, .014)], bone="head", k=.02 * q, tag="head")
    S.tube("jawb", [m(0, 2.190, 1.02, .034, .016), m(0, 2.180, 1.10, .030, .012), m(0, 2.182, 1.180, .022, .009)], bone="jaw", k=.004 * q, tag="jaw")
    S.eye(m(.042, 2.250, 1.055), .0105 * q, look=(1, .05, .3), iris="#6a4a22", pupil="big", seat=.45)
    for nm, par, J, R in (("fleg", "chest", [(.165, .70, .26), (.180, .46, .22), (.170, .23, .25), (.170, .055, .25)], [(.105, .150), (.080, .092), (.062, .066), (.070, .074)]),
                          ("hleg", "hips", [(.150, .62, -.40), (.170, .40, -.33), (.160, .20, -.42), (.160, .055, -.40)], [(.120, .175), (.086, .108), (.064, .072), (.072, .078)])):
        pb = par
        for i in range(4):
            S.bone(nm + str(i + 1), pb, m(*J[i]), mirror=True)
            pb = nm + str(i + 1)
        S.tube(nm, [m(*a, *r) for a, r in zip(J, R)], bone=[nm + "1", nm + "2", nm + "3", nm + "4"], k=.05 * q, mirror=True, tag="leg")
        x, _, z = J[3]
        S.tube(nm + "f", [m(x, .06, z, .072, .078), m(x, .012, z + .012, .080, .088)], bone=nm + "4", k=.012 * q, mirror=True, tag="leg", cap=.1)
        for i in range(4):
            a = -.8 + i * .53
            S.ell("nail", m(x + np.sin(a) * .074, .022, z + .012 + np.cos(a) * .082), m(.018, .020, .014), bone=nm + "4", k=.004 * q, mirror=True, tag="hoof", yaw=np.degrees(a))

    def ext(c, col):
        col = mix(col, "#3f4a48", ss(.35, .7, c.noise(.5, 3, 9, stretch=(1, .6, 1)) + .35) * ss(-.1, .5, c.n[:, 1]) * .5)
        return mix(col, "#4b463c", c.tag("hoof"))
    S.paint = dino_paint(q, "#7f8478", "#5f665e", "#b9b8a4", "#4b534e", 13, .030, ext)
    S.detail = lambda c: wrinkles(c, 1.6, .016) + scales(c, .030 * q, .010)
    S.meta = dict(kind="sauropod", headr=.26 * q, headz=.08 * q)
    return S


# ---------------------------------------------------------------- летающие
def flyer(name, q, body, neck, skull, jaw, tail, wings, eye, paint, vox=.0062, tris=12000, tex=1024, iris="#e8c02a", extra=None, legs=None, wingk=.016, kind="flyer", spars=None, wing2=None, pupil="slit", detail=None, headr=.2, th=1.35):
    """Летун: тело вдоль z, перепончатые крылья из точек (x,y,z,полухорда,толщина)."""
    S = Sculpt(name, voxel=vox * q, tris=tris, tex=tex)
    S.size = q * .3
    m = lambda *v: tuple(a * q for a in v)
    S.bone("root", None, m(0, body[len(body) // 2][1], 0))
    S.bone("chest", "root", m(0, body[-2][1], body[-2][0]))
    p = "chest"
    nb = []
    for i in range(len(neck) - 1):
        S.bone(f"neck{i+1}", p, m(0, neck[i][1], neck[i][0]))
        p = f"neck{i+1}"
        nb.append(p)
    S.bone("head", p, m(0, neck[-1][1], neck[-1][0]))
    S.bone("jaw", "head", m(0, jaw[0][1], jaw[0][0]))
    p = "root"
    tb = []
    for i in range(len(tail) - 1):
        S.bone(f"tail{i+1}", p, m(0, tail[i][1], tail[i][0]))
        p = f"tail{i+1}"
        tb.append(p)
    S.tube("tail", [m(0, y, z, a, b) for z, y, a, b in tail], bone=["root"] + tb, k=.02 * q, tag="tail")
    S.tube("body", [m(0, y, z, a, b, c) for z, y, a, b, c in body], bone=["root"] * (len(body) - 2) + ["chest", "chest"], k=.02 * q, tag="body", cap=.7)
    S.tube("neck", [m(0, y, z, a, b) for z, y, a, b in neck], bone=nb + ["head"], k=.03 * q, tag="neck")
    S.tube("skull", [m(0, y, z, a, b, c) for z, y, a, b, c in skull], bone="head", k=.010 * q, tag="head", cap=.6)
    S.tube("jawb", [m(0, y, z, a, b, c) for z, y, a, b, c in jaw], bone="jaw", k=.003 * q, tag="jaw", cap=.6)
    tmin = vox * th

    def wing(nm, W):
        j = [0, len(W) // 3, 2 * len(W) // 3]
        for i, jj in enumerate(j):
            S.bone(f"{nm}{i+1}", "chest" if i == 0 and nm == "wing" else "root" if i == 0 else f"{nm}{i}", m(*W[jj][:2], W[jj][2] + W[jj][3] * .8), mirror=True)
        bn = [f"{nm}1"] * j[1] + [f"{nm}2"] * (j[2] - j[1]) + [f"{nm}3"] * (len(W) - j[2])
        S.tube(nm, [m(x, y, z, ch, max(t, tmin)) for x, y, z, ch, t in W], bone=bn, k=wingk * q, mirror=True, tag="wing", ref=(0, 0, 1), cap=.3, sub=34)
        return bn
    wing("wing", wings)
    if wing2:
        wing("rwing", wing2)
    for nm, bn, pts in spars or ():
        S.tube("spar", [m(*p) for p in pts], bone=bn, k=.006 * q, mirror=True, tag="spar", sub=len(pts) * 5)
    if legs:
        a, b, c, r = legs
        S.bone("leg1", "root", m(*a), mirror=True)
        S.bone("leg2", "leg1", m(*b), mirror=True)
        S.tube("leg", [m(*a, r * 1.9, r * 2.4), m(*b, r * 1.1, r * 1.2), m(*c, r * .8, r * .8)], bone=["leg1", "leg2", "leg2"], k=.02 * q, mirror=True, tag="leg")
        for i in range(3):
            o = (i - 1) * .45
            e = np.array(c) + np.array([np.sin(o) * r * 5, -r * 1.2, -np.cos(o) * r * 3 + r * 1.5])
            S.tube("claw", [m(*c, r * .6, r * .6), m(*(np.array(c) * .5 + e * .5 + [0, r * .6, 0]), r * .5, r * .5), m(*e, r * .14, r * .14)], bone="leg2", k=.003 * q, mirror=True, tag="claw", sub=6)
    if extra:
        extra(S, m, q)
    ex, ey, ez, er = eye
    S.eye(m(ex, ey, ez), er * q, look=(1, .15, .5), iris=iris, pupil=pupil, seat=.42)
    S.q = q
    S.paint = lambda c: paint(c, np.abs(c.x) / q, c.y / q, c.z / q)
    S.detail = detail or (lambda c: scales(c, .013 * q, .0016 * q) * (1 - c.tag("wing")) + c.noise(20 / q, 3, 5) * .0010 * q)
    S.meta = dict(kind=kind, headr=headr * q, headz=.06 * q)
    return S


@animal
def pteranodon():
    q = 6.0  # размах

    def paint(c, x, y, z):
        col = mix(solid(c, "#8a6a4a"), "#6a4e36", ss(-.3, .4, c.noise(1.6, 3, 2)))
        w = c.tag("wing")
        ve = ss(.72, .95, np.abs(np.sin(c.s("wing") * 5.5 + z * 26 + c.noise(1, 2, 5) * 2)))
        wc = mix(solid(c, "#a8784c"), "#6f4630", ss(.05, .42, x))
        wc = mix(wc, "#5a3524", ve * .35)
        col = mix(col, wc, w)
        col = mix(col, "#cbb488", c.belly(.0, -.7) * .45)
        col = mix(col, "#d8b878", np.clip(c.tag("head") * ss(.16, .20, z) + c.tag("jaw"), 0, 1) * .8)
        col = mix(col, "#c8432a", c.tag("crest") * .95)
        return mix(col, "#2a1f18", c.tag("claw"))

    def ext(S, m, q):
        vfin(S, "crest", [m(0, .030, .128, .018, .008), m(0, .055, .070, .016, .0070), m(0, .078, .010, .009, .0062)], "head", k=.006 * q, tag="crest")
    W = [(.018, .004, -.030, .078, .006), (.07, .010, -.010, .070, .005), (.14, .016, .012, .060, .0046), (.21, .016, .012, .052, .0044), (.29, .012, -.010, .042, .0042), (.38, .004, -.045, .026, .0040), (.46, -.004, -.080, .010, .0038), (.50, -.008, -.100, .004, .0036)]
    return flyer("pteranodon", q, [(-.105, .0, .012, .011, .011), (-.06, .0, .024, .022, .022), (.0, .0, .034, .030, .034), (.045, .002, .032, .028, .032), (.075, .006, .022, .020, .022)],
                 [(.060, .006, .021, .021), (.090, .014, .0145, .0155), (.115, .018, .0135, .0140)], [(.112, .024, .016, .017, .013), (.142, .023, .0165, .0160, .0110), (.190, .010, .0110, .0115, .0075), (.250, -.010, .0075, .0078, .0056), (.300, -.026, .0040, .0042, .0036)],
                 [(.125, .004, .0115, .005, .0080), (.180, -.006, .0085, .004, .0062), (.245, -.026, .0060, .0035, .0048), (.285, -.038, .0036, .003, .0034)], [(-.095, .0, .010, .009), (-.120, -.001, .006, .005), (-.145, -.002, .002, .002)], W,
                 (.0145, .030, .146, .0042), paint, vox=.0040, tris=9000, extra=ext, spars=[("s", ["wing1", "wing2", "wing2", "wing3", "wing3"], [(.02, .010, .040, .0105, .0105), (.11, .024, .068, .0085, .0085), (.20, .022, .062, .0072, .0072), (.33, .010, .012, .0052, .0052), (.50, -.008, -.098, .0030, .0030)])],
                 legs=((.018, -.010, -.075), (.028, -.016, -.125), (.030, -.014, -.170), .0050), headr=.16)


@animal
def dragon():
    q = 14.0

    def paint(c, x, y, z):
        n = c.noise(.7, 4, 2)
        col = mix(solid(c, "#6b1f16"), "#3a0f0e", ss(-.3, .35, n))
        a, b, _, _ = c.spots("sc", lambda P: .0085 * q, 4)
        col = mix(col, "#b5452a", ss(.45, .1, a) * .45 * ss(-.2, .5, c.n[:, 1]))
        col = mix(col, "#1a0909", ss(.6, .95, a) * .5)
        col = mix(col, "#d9a04a", ss(-.35, -.75, c.n[:, 1]) * np.clip(c.tag("body", "neck", "tail"), 0, 1) * .85)
        w = c.tag("wing")
        wc = mix(solid(c, "#8a2f1c"), "#4a1410", ss(.05, .45, x))
        wc = mix(wc, "#c9682f", ss(.35, .75, c.noise(.8, 3, 8, stretch=(.5, 1, 1.4))) * .5)
        col = mix(col, wc, w)
        col = mix(col, "#2a0f0d", c.tag("spar") * .8)
        return mix(col, "#e6d6b0", np.clip(c.tag("horn", "claw", "tooth"), 0, 1) * .95)

    def ext(S, m, q):
        for a in (((.012, .108, .243), (.024, .128, .212), (.030, .132, .170)), ((.016, .096, .236), (.032, .100, .206), (.042, .094, .178))):
            S.tube("horn", [m(*a[0], .0075, .0075), m(*a[1], .0052, .0052), m(*a[2], .0016, .0016)], bone="head", k=.004 * q, mirror=True, tag="horn")
        for i in range(26):
            u = i / 25
            z = .215 - .74 * u
            y = np.interp(z, [-.53, -.40, -.28, -.12, 0, .09, .15, .20, .22], [.012, .015, .020, .034, .042, .044, .064, .094, .108])
            h = .020 * (np.sin(np.pi * (.1 + .85 * u)) ** .7)
            bn = "head" if z > .20 else "neck3" if z > .17 else "neck2" if z > .14 else "neck1" if z > .10 else "chest" if z > .03 else "root" if z > -.12 else "tail1" if z > -.22 else "tail2" if z > -.32 else "tail3" if z > -.42 else "tail4"
            S.tube("spk", [m(0, y - .004, z, .0042, .0078), m(0, y + h, z - .016, .0024, .0026)], bone=bn, k=.003 * q, tag="horn", sub=3)
        for i in range(7):
            u = i / 6
            z = .262 + .058 * u
            sx = np.interp(z, [.25, .29, .325], [.0135, .0100, .0060])
            S.tube("tooth", [m(sx, .083, z, .0023, .0023), m(sx, .074, z - .001, .0008, .0008)], bone="head", k=.0008 * q, mirror=True, tag="tooth", sub=2)
        hfin(S, "spade", [m(.0, .012, -.565, .040, .0065), m(.018, .012, -.575, .020, .0062), m(.034, .012, -.590, .006, .006)], "tail5", k=.006 * q, tag="tail")
    W = [(.020, .020, .000, .085, .006), (.075, .040, .010, .092, .0050), (.15, .062, .018, .098, .0046), (.23, .070, .010, .098, .0044), (.31, .064, -.020, .088, .0042), (.39, .050, -.062, .062, .0040), (.46, .034, -.105, .030, .0038), (.50, .024, -.135, .006, .0036)]
    sp = [("a", ["wing1", "wing1", "wing2"], [(.020, .024, .070, .0125, .0125), (.085, .050, .095, .0095, .0095), (.165, .074, .115, .0082, .0082)]),
          ("b", ["wing2", "wing3", "wing3"], [(.165, .074, .115, .0080, .0080), (.33, .070, .066, .0058, .0058), (.50, .024, -.130, .0028, .0028)]),
          ("c", ["wing2", "wing2", "wing3"], [(.165, .074, .115, .0068, .0068), (.27, .070, .020, .0050, .0050), (.36, .052, -.118, .0026, .0026)]),
          ("d", ["wing2", "wing2", "wing2"], [(.165, .074, .115, .0064, .0064), (.205, .070, .015, .0046, .0046), (.235, .060, -.088, .0026, .0026)])]
    return flyer("dragon", q, [(-.16, .012, .018, .017, .018), (-.10, .012, .032, .028, .030), (-.02, .012, .044, .034, .046), (.05, .014, .046, .034, .050), (.095, .022, .034, .028, .034)],
                 [(.080, .024, .030, .032), (.135, .044, .0210, .0230), (.175, .072, .0180, .0195), (.212, .092, .0165, .0175)], [(.205, .096, .0165, .0170, .0130), (.240, .098, .0195, .0155, .0120), (.275, .092, .0130, .0115, .0085), (.310, .086, .0092, .0090, .0065), (.330, .084, .0062, .0062, .0045)],
                 [(.222, .078, .0135, .005, .0085), (.262, .069, .0100, .004, .0065), (.300, .067, .0068, .003, .0050), (.322, .069, .0040, .0025, .0035)],
                 [(-.12, .012, .030, .028), (-.21, .010, .0200, .0195), (-.31, .008, .0130, .0130), (-.41, .008, .0085, .0085), (-.50, .010, .0055, .0055), (-.57, .012, .0030, .0030)], W, (.0150, .106, .252, .0040), paint, extra=ext, spars=sp,
                 legs=((.030, -.010, -.085), (.050, -.034, -.120), (.046, -.050, -.185), .0088), vox=.0046, tris=16000, iris="#f0b01c", headr=.16)


@animal
def ikran():
    """Крылатый охотник летающих гор."""
    q = 9.0

    def paint(c, x, y, z):
        n = c.noise(1.1, 4, 2)
        col = mix(solid(c, "#1f6f9a"), "#123f6a", ss(-.3, .35, n))
        a = c.noise(1.9, 3, 9, stretch=(1, 1, .35))
        col = mix(col, "#2fd0b0", ss(.08, .30, a) * .85)
        col = mix(col, "#f0c83a", ss(.26, .42, a) * .8)
        w = c.tag("wing")
        r = c.lx("wing") / q
        wc = mix(solid(c, "#1b86b0"), "#5fe0d0", ss(.0, .06, r))
        bars = ss(.1, .5, np.sin(x * 70 + c.noise(.8, 2, 5) * 3 + z * 20))
        wc = mix(wc, "#0f2f5a", bars * .7)
        wc = mix(wc, "#e85a8a", ss(.02, -.04, r) * ss(.5, .9, np.sin(x * 46 + 1)) * .55)
        col = mix(col, wc, w)
        col = mix(col, "#e8d9a0", c.belly(.0, -.7) * .35 * (1 - w))
        return mix(col, "#f2ecd6", np.clip(c.tag("tooth", "claw"), 0, 1))

    def ext(S, m, q):
        for i in range(8):
            u = i / 7
            z = .232 + .068 * u
            S.tube("tooth", [m(.0105 - .006 * u, .040 - .012 * u, z, .0026, .0026), m(.0112 - .006 * u, .0335 - .012 * u, z + .002, .0009, .0009)], bone="head", k=.0008 * q, mirror=True, tag="tooth", sub=2)
            S.tube("tooth", [m(.0095 - .005 * u, .018 - .012 * u, z, .0024, .0024), m(.0104 - .005 * u, .0245 - .012 * u, z + .002, .0009, .0009)], bone="jaw", k=.0008 * q, mirror=True, tag="tooth", sub=2)
        vfin(S, "crest", [m(0, .066, .215, .030, .0075), m(0, .088, .180, .020, .0066)], "head", k=.008 * q, tag="head")
        vfin(S, "keel", [m(0, .010, .262, .022, .0072), m(0, -.012, .245, .012, .0064)], "jaw", k=.006 * q, tag="jaw")
        S.tube("ant", [m(.010, .062, .190, .0045, .0045), m(.030, .060, .110, .0036, .0036), m(.036, .045, .030, .0028, .0028)], bone="head", k=.003 * q, mirror=True, tag="neck")
        hfin(S, "tf", [m(.0, .0, -.340, .030, .006), m(.026, .0, -.352, .018, .0062), m(.044, .0, -.368, .006, .006)], "tail4", k=.006 * q, tag="wing")
    W = [(.018, .016, .035, .052, .006), (.08, .034, .045, .052, .0050), (.16, .046, .050, .050, .0046), (.24, .044, .036, .046, .0044), (.32, .034, .006, .038, .0042), (.40, .020, -.036, .026, .0040), (.47, .008, -.078, .010, .0038), (.50, .002, -.098, .004, .0036)]
    W2 = [(.014, .004, -.080, .036, .006), (.06, .012, -.086, .036, .0050), (.12, .016, -.100, .030, .0046), (.18, .012, -.122, .018, .0042), (.215, .006, -.142, .006, .0040)]
    sp = [("a", ["wing1", "wing1", "wing2"], [(.016, .020, .078, .0095, .0095), (.09, .042, .092, .0072, .0072), (.18, .050, .094, .0062, .0062)]), ("b", ["wing2", "wing3", "wing3"], [(.18, .050, .094, .0062, .0062), (.34, .034, .038, .0046, .0046), (.50, .002, -.094, .0026, .0026)])]
    return flyer("ikran", q, [(-.13, .0, .010, .010, .010), (-.08, .002, .020, .018, .018), (.0, .004, .030, .024, .028), (.06, .008, .030, .024, .030), (.10, .014, .022, .019, .021)],
                 [(.090, .015, .0195, .0195), (.135, .030, .0130, .0150), (.175, .046, .0110, .0130), (.200, .054, .0110, .0120)], [(.195, .058, .0115, .0125, .0095), (.225, .057, .0125, .0110, .0090), (.262, .045, .0085, .0085, .0060), (.300, .032, .0052, .0056, .0040), (.318, .026, .0030, .0034, .0028)],
                 [(.205, .036, .0095, .004, .0085), (.245, .020, .0075, .003, .0075), (.285, .010, .0050, .003, .0055), (.308, .008, .0028, .0025, .0032)],
                 [(-.10, .0, .012, .012), (-.17, -.002, .0085, .0085), (-.24, -.003, .0062, .0062), (-.31, -.002, .0046, .0046), (-.385, .0, .0024, .0024)], W, (.0098, .064, .232, .0042), paint, wing2=W2, spars=sp, extra=ext, vox=.0040, tris=14000, iris="#f0e04a", headr=.18,
                 legs=((.016, -.012, -.055), (.026, -.026, -.090), (.026, -.026, -.130), .0046))


# ---------------------------------------------------------------- четвероногие иных миров
@animal
def direhorse():
    H = 2.35
    S = Sculpt("direhorse", voxel=.0082 * H, tris=13000, tex=1024)
    HJ = tune("horse", 1.0)
    f = tune("horse", H, leg=1.06, fat=.88, legfat=.86, long=1.16, neck=[(.44, .98, .075, .100, .165), (.62, 1.20, .052, .080, .105), (.76, 1.44, .042, .058, .066)],
             tail=[(-.64, .92), (-.80, .74), (-.88, .52), (-.92, .34), (-.98, .22)], tailr=[.026, .020, .015, .013, .024])
    f["extra"] = [("mleg", [(x, y, z - .345 * H) for x, y, z in f["fl"]], [(a * .92, b * .92) for a, b in f["flr"]], .95)]
    o = quad(S, f)
    p, s = (0, o[1] + .01 * H, o[2]), .44 * H
    with S.at(p, pitch=42, scale=s):
        S.bone("jaw", "head", (0, -.12, .10))
        S.tube("skull", [(0, .02, -.05, .110, .115), (0, .02, .16, .115, .115, .11), (0, -.01, .42, .072, .078), (0, -.02, .70, .056, .060), (0, -.03, .90, .058, .050), (0, -.04, .98, .040, .034)], bone="head", k=.05, tag="head")
        S.tube("jawb", [(0, -.115, .04, .075, .060), (0, -.135, .30, .048, .036), (0, -.105, .70, .034, .024)], bone="jaw", k=.03, tag="jaw")
        S.ell("eyeb", (.095, .055, .26), (.045, .050, .070), bone="head", k=.04, mirror=True, tag="head")
        S.eye((.122, .058, .275), .040, look=(1, .05, .3), iris="#1f3a4a", pupil="big", seat=.45)
        S.tube("ant", [(.055, .095, .00, .026, .026), (.10, .30, -.14, .017, .017), (.14, .62, -.22, .013, .013), (.13, .86, -.12, .024, .024)], bone="head", k=.02, mirror=True, tag="ant")
        nostril(S, (.034, .010, .945), (.012, .016, .026))
    S.tube("mane", [(0, 1.03 * H, .50 * H, .016 * H, .040 * H), (0, 1.24 * H, .62 * H, .015 * H, .042 * H), (0, 1.46 * H, .74 * H, .014 * H, .030 * H)], bone=["neck1", "neck2", "head"], k=.012 * H, tag="mane")

    def paint(c):
        n = c.noise(2.2, 3, 2)
        col = mix(solid(c, "#4a6a84"), "#2c4560", ss(-.3, .4, n))
        st = ss(.35, .7, np.sin(c.z / H * 24 + c.noise(1.8, 2, 7) * 3 + c.y / H * 9)) * ss(-.5, .1, c.n[:, 1] + .3)
        col = mix(col, "#a9c6d2", st * .55)
        col = mix(col, "#16263a", np.clip(c.tag("mane") + c.tag("tail") * ss(.8, .95, c.t("tail")) + c.tag("hoof"), 0, 1) * .9)
        d, _, i, _ = c.spots("bio", lambda P: .060 * H, 5)
        col = mix(col, "#8ff5e8", ss(.16, .08, d) * (i > .35))
        col = mix(col, "#e87ab8", c.tag("ant") * ss(.75, .95, c.t("ant")))
        return mix(col, "#c9d8dc", c.belly(.0, -.8) * .45)
    S.paint = paint
    S.detail = lambda c: c.noise(24, 3, 5) * .0024
    S.meta = dict(kind="hoof", headr=.9, headz=.2)
    return S


@animal
def bantha():
    H = 2.45
    S = Sculpt("bantha", voxel=.0082 * H, tris=13500, tex=1024)
    f = tune("bull", H, fat=1.22, leg=.84, legfat=1.30, hump=.05, foot="col", pad=(.072, .045, .080), neck=[(.42, .80, .16, .17, .23), (.56, .80, .14, .15, .18), (.68, .80, .125, .13, .15)],
             tail=[(-.56, .78), (-.70, .60), (-.80, .36), (-.86, .14)], tailr=[.050, .055, .060, .050])
    o = quad(S, f, toes=3, neckk=.18)
    p, s = (0, o[1] + .02 * H, o[2] + .02 * H), .52 * H
    S.tube("coat", [(0, .60 * H, -.62 * H, .20 * H, .24 * H, .28 * H), (0, .62 * H, -.30 * H, .265 * H, .30 * H, .36 * H), (0, .62 * H, .05 * H, .275 * H, .31 * H, .38 * H), (0, .64 * H, .38 * H, .235 * H, .29 * H, .36 * H), (0, .70 * H, .56 * H, .17 * H, .20 * H, .28 * H)], bone=["hips", "hips", "spine", "chest", "neck1"], k=.03 * H, tag="coat", cap=.5)
    with S.at(p, pitch=30, scale=s):
        S.bone("jaw", "head", (0, -.18, .12))
        S.tube("skull", [(0, .04, -.10, .26, .23), (0, .04, .16, .245, .205), (0, -.02, .42, .175, .150), (0, -.06, .62, .145, .115), (0, -.075, .70, .10, .08)], bone="head", k=.08, tag="head")
        S.tube("beard", [(0, -.14, .20, .16, .12), (0, -.30, .30, .13, .12), (0, -.50, .30, .07, .08), (0, -.66, .26, .02, .03)], bone="jaw", k=.06, tag="beard")
        S.eye((.175, .070, .40), .034, look=(.9, .05, .5), iris="#5a3418", pupil="big", seat=.45)
        nostril(S, (.050, -.02, .705), (.026, .020, .030))
        pts = []
        for i, a in enumerate(np.linspace(0, 1, 9)):
            t = a * 5.4
            r = .36 - .20 * a
            pts.append((.24 + .20 * a ** .7, .06 + r * np.sin(t + .7) - .22 * (1 - a) * 0, -.12 + r * -np.cos(t + .7) * 1.0 + .24, .105 * (1 - .80 * a), .105 * (1 - .80 * a)))
        S.tube("horn", pts, bone="head", k=.05, mirror=True, tag="horn", sub=44, ref=(1, 0, 0))
        S.tube("fringe", [(0, .23, .10, .20, .05), (0, .19, .30, .17, .05), (0, .10, .42, .12, .04)], bone="head", k=.05, tag="beard")
    S.disp = shag(H, .020, ("coat", "torso", "neck", "beard", "tail", "leg"), 6, 14, (1, .28, 1))

    def paint(c):
        n = c.noise(9 / H, 4, 2, stretch=(1, .25, 1))
        col = mix(solid(c, "#6a4526"), "#3f2715", ss(-.3, .35, n))
        col = mix(col, "#9a6d40", ss(.15, .5, n) * .55)
        col = mix(col, "#33200f", ss(.30, .10, c.y / H) * .5)
        col = mix(col, "#8a6a4c", c.tag("head") * ss(.30, .55, (c.z - p[2]) / s) * .8)
        hr = mix(solid(c, "#8a7a62"), "#4a4034", ss(.3, 1.0, c.t("horn")))
        hr = mix(hr, "#38302a", ss(.5, .95, np.abs(np.sin(c.s("horn") / H * 62))) * .5)
        return mix(col, hr, c.tag("horn"))
    S.paint = paint
    S.detail = lambda c: c.furn(70 / H, 9 / H, 2) * .0055 * H * (1 - c.tag("horn")) - c.tag("horn") * ss(.5, .95, np.abs(np.sin(c.s("horn") / H * 62))) * .010
    S.fur = .22
    S.meta = dict(kind="elephant", headr=.62 * H, headz=.12 * H)
    return S


@animal
def oliphaunt():
    S = elephant_base("oliphaunt", 9.0, ears="african", tusk=1.55, hair=0.0, hump=.04, vox=.064, tris=15000, tusks4=True, headup=.02, legfat=1.05)
    return S


@animal
def hippogriff():
    H = 1.62
    S = Sculpt("hippogriff", voxel=.0088 * H, tris=14000, tex=1024)
    f = tune("horse", H, neck=[(.38, .96, .095, .115, .19), (.54, 1.14, .072, .090, .125), (.66, 1.32, .062, .072, .080)])
    o = quad(S, f)
    q = H
    m = lambda *v: tuple(a * q for a in v)
    hy, hz = o[1] / q + .035, o[2] / q + .03
    S.bone("jaw", "head", m(0, hy - .03, hz + .09))
    S.ell("skull", m(0, hy, hz + .02), m(.078, .074, .100), bone="head", k=.04 * q, tag="head")
    S.tube("beak", [m(0, hy + .005, hz + .090, .036, .038), m(0, hy + .000, hz + .155, .029, .035), m(0, hy - .030, hz + .200, .016, .022), m(0, hy - .068, hz + .203, .005, .008)], bone="head", k=.012 * q, tag="beak")
    S.tube("beakb", [m(0, hy - .038, hz + .085, .028, .015), m(0, hy - .044, hz + .155, .016, .010)], bone="jaw", k=.003 * q, tag="beak")
    S.eye(m(.060, hy + .020, hz + .055), .0165 * q, look=(1, .05, .5), iris="#f0a01c", seat=.45)
    S.ell("brow", m(.056, hy + .047, hz + .062), m(.020, .011, .036), bone="head", k=.010 * q, mirror=True, tag="head", roll=-14, yaw=12)
    for i in range(6):
        u = i / 5
        S.tube("crest", [m(.012 * (-1) ** i, hy + .060 - .05 * u, hz - .01 - .05 * u, .012, .018), m(.030 * (-1) ** i, hy + .095 - .09 * u, hz - .10 - .07 * u, .005, .007)], bone="head", k=.008 * q, tag="plume", sub=5)
    S.tube("ruff", [m(0, .92, .40, .135, .150, .215), m(0, 1.08, .52, .098, .110, .140), m(0, 1.26, .63, .076, .080, .090)], bone=["chest", "neck1", "neck2"], k=.03 * q, tag="plume")
    # сложенные крылья
    S.bone("wing1", "chest", m(.12, .98, .30), mirror=True)
    S.bone("wing2", "wing1", m(.21, 1.10, .10), mirror=True)
    S.bone("wing3", "wing2", m(.23, .98, -.30), mirror=True)
    S.tube("wing", [m(.12, .92, .30, .040, .10), m(.195, 1.02, .16, .046, .17), m(.215, .99, -.08, .042, .19), m(.205, .92, -.34, .032, .15), m(.175, .84, -.62, .020, .09), m(.135, .77, -.88, .010, .025)], bone=["wing1", "wing1", "wing2", "wing2", "wing3", "wing3"], k=.02 * q, mirror=True, tag="wing", ref=(1, 0, 0), cap=.5, sub=30)
    for i in range(3):
        o_ = (i - 1) * .5
        S.tube("tal", [m(.105, .035, .325, .020, .022), m(.105 + np.sin(o_) * .045, .032, .385, .015, .016), m(.105 + np.sin(o_) * .070, .006, .425, .005, .005)], bone="fleg4", k=.006 * q, mirror=True, tag="tal", sub=7)

    def paint(c):
        x, y, z = np.abs(c.x) / q, c.y / q, c.z / q
        n = c.noise(4, 3, 2)
        horse = mix(solid(c, "#8d8f94"), "#6b6d74", ss(-.3, .4, n))
        horse = mix(horse, "#c4c5c6", c.belly(.0, -.7) * .5)
        d, _, _, _ = c.spots("dap", lambda P: .075 * q, 6)
        horse = mix(horse, "#b7b9bc", ss(.4, .15, d) * .35 * c.tag("torso", "leg"))
        a, b, _, _ = c.spots("pl", lambda P: .036 * q, 3)
        fe = mix(solid(c, "#a9abae"), "#5d5f66", ss(.35, .8, a) * .8)
        fe = mix(fe, "#e9e7e2", ss(1.18, 1.34, y) * .6)
        bird = np.clip(c.tag("plume", "head") + ss(.18, .32, z) * c.tag("torso", "neck") * ss(.62, .74, y), 0, 1)
        col = mix(horse, fe, bird)
        w = c.tag("wing")
        wc = mix(fe, "#3d3f47", ss(.45, .8, c.t("wing")) * .85)
        col = mix(col, wc, w)
        col = mix(col, "#3a3c42", np.clip(c.tag("tail") + c.tag("hoof"), 0, 1) * .85)
        col = mix(col, "#e0a93a", np.clip(c.tag("beak", "tal"), 0, 1))
        return mix(col, "#c9a052", c.tag("leg") * ss(.30, .18, y) * ss(.0, .1, z))
    S.paint = paint

    def det(c):
        bird = np.clip(c.tag("plume", "head") + ss(.18, .32, c.z / q) * c.tag("torso", "neck") * ss(.62, .74, c.y / q), 0, 1)
        return plume(c, q, .036, .0030, 22, 20) * np.clip(bird + c.tag("wing"), 0, 1) + c.furn(140, 16, 2) * .0014 * (1 - bird) * (1 - c.tag("wing", "beak"))
    S.detail = det
    S.fur = .08
    S.meta = dict(kind="hoof", headr=.42 * q, headz=.08 * q)
    return S


# ---------------------------------------------------------------- прочие
@animal
def ent():
    """Древний пастырь деревьев."""
    q = 5.2
    S = Sculpt("ent", voxel=.0072 * q, tris=16000, tex=1024)
    S.size = q
    m = lambda *v: tuple(a * q for a in v)
    S.bone("root", None, m(0, .44, 0))
    S.bone("spine", "root", m(0, .52, 0))
    S.bone("chest", "spine", m(0, .66, 0))
    S.bone("head", "chest", m(0, .80, .02))
    S.bone("jaw", "head", m(0, .80, .06))
    S.bone("arm1", "chest", m(.115, .745, 0), mirror=True)
    S.bone("arm2", "arm1", m(.225, .600, .01), mirror=True)
    S.bone("hand", "arm2", m(.255, .415, .06), mirror=True)
    S.bone("leg1", "root", m(.060, .44, 0), mirror=True)
    S.bone("leg2", "leg1", m(.085, .25, .02), mirror=True)
    S.bone("leg3", "leg2", m(.090, .06, .0), mirror=True)
    S.tube("trunk", [m(0, .38, .0, .085, .075), m(0, .50, .0, .095, .082), m(0, .62, .005, .108, .090), m(0, .73, .005, .120, .090), m(0, .81, .01, .092, .078), m(0, .90, .015, .082, .076), m(0, .965, .01, .070, .066), m(0, .995, .0, .045, .045)], bone=["root", "root", "spine", "chest", "head", "head", "head", "head"], k=.03 * q, tag="bark")
    S.tube("arma", [m(.095, .745, .0, .050, .050), m(.170, .690, .0, .040, .040), m(.228, .600, .010, .034, .034)], bone=["arm1", "arm1", "arm2"], k=.03 * q, mirror=True, tag="bark")
    S.tube("armb", [m(.228, .600, .010, .034, .034), m(.250, .505, .030, .029, .029), m(.258, .415, .060, .024, .024)], bone=["arm2", "arm2", "hand"], k=.012 * q, mirror=True, tag="bark")
    for i in range(4):
        o = (i - 1.5) * .34
        S.tube("fing", [m(.258, .415, .060, .014, .014), m(.258 + .035 * np.sin(o), .355, .078 + .02 * i * 0, .0095, .0095), m(.258 + .062 * np.sin(o), .285, .100 + .012 * np.cos(o * 2), .0042, .0042)], bone="hand", k=.008 * q, mirror=True, tag="bark", sub=8)
    S.tube("lega", [m(.052, .43, .0, .060, .062), m(.078, .34, .012, .050, .052), m(.086, .25, .020, .042, .044)], bone=["leg1", "leg1", "leg2"], k=.03 * q, mirror=True, tag="bark")
    S.tube("legb", [m(.086, .25, .020, .042, .044), m(.092, .15, .008, .036, .038), m(.092, .05, .0, .044, .046)], bone=["leg2", "leg2", "leg3"], k=.012 * q, mirror=True, tag="bark")
    for i in range(6):
        an = -1.0 + i * .62
        S.tube("rootl", [m(.092, .045, .0, .026, .026), m(.092 + np.sin(an) * .050, .022, np.cos(an) * .050, .017, .016), m(.092 + np.sin(an) * .100, .008, np.cos(an) * .105, .006, .006)], bone="leg3", k=.016 * q, mirror=True, tag="bark", sub=8)
    # лицо
    S.tube("nose", [m(0, .915, .080, .015, .016), m(0, .880, .108, .019, .021), m(0, .857, .102, .021, .015)], bone="head", k=.014 * q, tag="bark")
    S.tube("browr", [m(.010, .925, .088, .012, .011), m(.036, .932, .080, .013, .012), m(.066, .918, .055, .010, .009)], bone="head", k=.010 * q, mirror=True, tag="bark")
    S.ell("sock", m(.037, .906, .088), m(.023, .017, .018), bone="head", k=.008 * q, op=1, mirror=True)
    S.eye(m(.036, .906, .070), .0165 * q, look=(.25, .0, 1), iris="#c98f1e", pupil="round", seat=None, lid=None)
    S.cut_tube("mouth", [m(0, .838, .100, .009, .006), m(.030, .836, .088, .008, .005), m(.050, .842, .068, .005, .004)], bone="head", k=.004 * q, mirror=True, sub=8)
    for (x, z, l, w) in ((0, .092, .16, .026), (.026, .084, .13, .020), (.048, .066, .10, .016)):
        S.tube("beard", [m(x, .825, z, w * .7, .016), m(x * 1.2, .825 - l * .5, z + .024, w * .75, .015), m(x * 1.0, .825 - l, z + .010, .006, .006)], bone="jaw", k=.010 * q, mirror=x > 0, tag="moss", sub=9)
    # ветви-крона
    for (a, b, c, bn) in (((.040, .97, .0), (.085, 1.05, -.02), (.110, 1.15, .02), "head"), ((.010, .985, -.03), (.030, 1.08, -.07), (.020, 1.19, -.08), "head"), ((.110, .765, -.02), (.165, .85, -.06), (.200, .96, -.05), "chest"), ((.060, .955, -.02), (.125, 1.00, -.06), (.180, 1.07, -.09), "head"), ((.080, .775, -.05), (.110, .86, -.13), (.105, .95, -.18), "chest")):
        S.tube("branch", [m(*a, .018, .018), m(*b, .011, .011), m(*c, .0045, .0045)], bone=bn, k=.012 * q, mirror=True, tag="bark", sub=8)
    S.disp = lambda c: (np.abs(c.noise(15 / q, 3, 3, stretch=(1, .14, 1))) - .22) * .030 * q * c.tag("bark") * (1 - .7 * c.near((0, .90 * q, .09 * q), .06 * q)) + c.noise(14 / q, 3, 5) * .014 * q * c.tag("moss")

    def paint(c):
        n = c.noise(15 / q, 3, 3, stretch=(1, .14, 1))
        col = mix(solid(c, "#6b553c"), "#33271a", ss(.26, .06, np.abs(n)))
        col = mix(col, "#8d7657", ss(.35, .6, np.abs(n)) * .6)
        ms = np.clip(ss(.05, .35, c.noise(5 / q, 3, 9)) * ss(-.1, .6, c.n[:, 1] + .3) * .9, 0, 1)
        col = mix(col, "#5c7030", ms * .8)
        col = mix(col, "#7d8f4a", c.tag("moss"))
        return mix(col, "#9aa884", c.tag("moss") * ss(.0, .5, c.noise(30 / q, 3, 4)) * .6)
    S.paint = paint
    S.detail = lambda c: c.noise(60 / q, 3, 8, stretch=(1, .22, 1)) * .0035 * q
    S.meta = dict(kind="ent", headr=.26 * q, headz=.05 * q)
    return S


@animal
def shroom():
    """Ходячий гриб."""
    q = .85
    S = Sculpt("shroom", voxel=.0115 * q, tris=6500, tex=512)
    S.size = q
    m = lambda *v: tuple(a * q for a in v)
    S.bone("root", None, m(0, .22, 0))
    S.bone("head", "root", m(0, .42, 0))
    S.bone("leg1", "root", m(.13, .16, 0), mirror=True)
    S.tube("stem", [m(0, .13, .0, .20, .19), m(0, .28, .0, .235, .22), m(0, .45, .0, .215, .20), m(0, .58, .0, .20, .19)], bone=["root", "root", "head", "head"], k=.04 * q, tag="stem")
    S.tube("cap", [m(0, .505, .0, .33, .32), m(0, .58, .0, .490, .475), m(0, .74, .0, .440, .43), m(0, .90, .0, .275, .27), m(0, .985, .0, .09, .09)], bone="head", k=.03 * q, tag="cap", cap=.25, ref=(1, 0, 0))
    S.ell("foot", m(.150, .075, .045), m(.115, .078, .165), bone="leg1", k=.02 * q, mirror=True, tag="foot")
    S.eye(m(.090, .395, .200), .066 * q, look=(.12, .05, 1), iris="#20140c", pupil="big", white="#fbf8f0", seat=.45)
    S.tube("browr", [m(.030, .468, .205, .018, .016), m(.095, .492, .200, .022, .019), m(.155, .485, .165, .014, .013)], bone="head", k=.012 * q, mirror=True, tag="brow")
    S.tube("mouthr", [m(0, .285, .222, .010, .009), m(.055, .296, .214, .010, .009), m(.085, .315, .200, .007, .007)], bone="head", k=.006 * q, mirror=True, op=1)

    def paint(c):
        y = c.y / q
        col = mix(solid(c, "#f3dfba"), "#e2c394", ss(-.2, .5, c.noise(9, 3, 2)) * .5)
        cap = mix(solid(c, "#9a4a26"), "#6f2f1a", ss(-.3, .4, c.noise(4, 3, 2)))
        d, _, i, _ = c.spots("dot", lambda P: .34 * q, 8)
        cap = mix(cap, "#f6e7c8", ss(.36, .30, d) * ss(.58, .62, y))
        cap = mix(cap, "#ecd2a4", ss(.0, -.5, c.n[:, 1]) * .95)
        col = mix(col, cap, c.tag("cap"))
        col = mix(col, "#3a2417", np.clip(c.tag("foot") + c.tag("brow"), 0, 1))
        return mix(col, "#e89a80", c.near((.165 * q, .33 * q, .16 * q), .045 * q) * .6)
    S.paint = paint
    S.detail = lambda c: (np.sin(np.arctan2(c.x, c.z) * 46) * .003 * c.tag("cap") * ss(-.2, -.6, c.n[:, 1])) + c.noise(24, 2, 5) * .0016
    S.meta = dict(kind="shroom", headr=.75 * q, headz=.1 * q)
    return S
