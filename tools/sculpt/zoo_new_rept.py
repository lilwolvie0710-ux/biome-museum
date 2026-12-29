"""Второе заселение музея: ящерицы, лягушка, динозавры, пещерный сверчок."""
import numpy as np
from core import Sculpt, mix, ss, hexc, solid
from quad import tune, quad, ear, horn, mouth, nostril
from zoo_reptiles import lizard, _frog, bug_leg, scales, limb
from zoo_fiction import theropod, dino_paint, spikes
from zoo_giants import wrinkles
from registry import animal


@animal
def marine_iguana():
    q = 1.15

    def ext(S, m, q):
        S.ell("jowl", m(.030, .172, .295), m(.010, .014, .014), bone="head", k=.004 * q, mirror=True, tag="jowl")
        for i in range(9):
            a = -1 + i * .25
            S.ell("bump", m(.018 * a, .222 - .006 * abs(a), .315 + .012 * (i % 2)), m(.008, .009, .009), bone="head", k=.003 * q, tag="bump")

    def paint(c):
        n = c.noise(7, 3, 2)
        col = mix(solid(c, "#33312f"), "#1b1b1d", ss(-.3, .4, n))
        col = mix(col, "#8e3328", ss(.02, .22, c.noise(4, 3, 8)) * c.tag("torso", "leg") * .75)
        col = mix(col, "#4a7a5e", ss(.12, .30, c.noise(4, 3, 13)) * np.clip(c.tag("torso", "crest"), 0, 1) * .55)
        col = mix(col, "#e6e2d8", np.clip(c.tag("bump") + c.tag("head") * ss(.12, .30, c.noise(16, 2, 4)), 0, 1) * .75)
        a, b, _, _ = c.spots("sc", lambda P: .020 * q, 4)
        return mix(col, "#141416", ss(.5, .85, a) * .35)
    return lizard("marine_iguana", q, {}, [(-.17, .125, .042, .042, .044), (-.10, .133, .062, .054, .060), (.02, .143, .074, .060, .070), (.13, .150, .060, .054, .060), (.21, .165, .044, .042, .046), (.27, .185, .038, .036, .038)], (.285, .196, .042, .040, .070), crest=(32, .048, -.48, .31), extra=ext, paint=paint, legs=.96)


@animal
def chameleon():
    """Хамелеон на ветке: хвост кольцом, глаза-башенки."""
    q = .46
    S = Sculpt("chameleon", voxel=.0078 * q, tris=9500, tex=1024)
    S.size = q
    m = lambda *v: tuple(a * q for a in v)
    S.bone("root", None, m(0, .40, -.10))
    S.bone("chest", "root", m(0, .42, .12))
    S.bone("neck1", "chest", m(0, .46, .28))
    S.bone("head", "neck1", m(0, .50, .36))
    S.bone("jaw", "head", m(0, .46, .40))
    S.tube("torso", [m(0, .33, -.36, .042, .055, .050), m(0, .38, -.22, .072, .115, .105), m(0, .40, .0, .088, .150, .150), m(0, .41, .18, .078, .125, .125), m(0, .45, .30, .058, .085, .080)], bone=["root", "root", "chest", "chest", "neck1"], k=.02 * q, tag="torso")
    pts = [(.33, -.36), (.27, -.52), (.17, -.62), (.06, -.62), (-.01, -.54), (.00, -.45), (.07, -.42), (.12, -.47), (.10, -.53), (.06, -.52)]
    rr = [.046, .038, .031, .026, .022, .018, .015, .012, .009, .006]
    p = "root"
    for i in range(5):
        S.bone(f"tail{i+1}", p, m(0, *pts[i * 2 if i else 0]))
        p = f"tail{i+1}"
    S.tube("tail", [m(0, y, z, r, r) for (y, z), r in zip(pts, rr)], bone=["root", "tail1", "tail2", "tail2", "tail3", "tail3", "tail4", "tail4", "tail5", "tail5"], k=.006 * q, tag="tail", sub=44)
    S.tube("skull", [m(0, .50, .33, .062, .070, .060), m(0, .51, .43, .070, .066, .050), m(0, .49, .54, .046, .042, .034), m(0, .475, .605, .024, .024, .020)], bone="head", k=.016 * q, tag="head", cap=.7)
    S.tube("casque", [m(0, .55, .42, .018, .030), m(0, .625, .34, .014, .040), m(0, .665, .26, .006, .012)], bone="head", k=.030 * q, tag="head")
    S.tube("jawb", [m(0, .440, .36, .050, .016, .026), m(0, .438, .48, .038, .012, .020), m(0, .444, .585, .018, .008, .012)], bone="jaw", k=.006 * q, tag="jaw", cap=.7)
    S.tube("turret", [m(.050, .525, .455, .042, .042), m(.082, .528, .468, .028, .028), m(.096, .529, .474, .014, .014)], bone="head", k=.010 * q, mirror=True, tag="turret", cap=.7)
    S.eye(m(.102, .530, .477), .0125 * q, look=(1, .1, .4), iris="#c9a22a", pupil="big", lid=None)
    for i in range(16):
        u = i / 15
        z = .30 - u * .62
        y = np.interp(z, [-.36, -.22, .0, .18, .30], [.385, .495, .55, .535, .535])
        S.tube("crest", [m(0, y - .006, z, .008, .013), m(0, y + .026, z - .014, .003, .004)], bone="chest" if z > .05 else "root", k=.003 * q, tag="crest", sub=3)
    for nm, par, z, zz in (("fleg", "chest", .20, .26), ("hleg", "root", -.20, -.26)):
        J = [m(.060, .37, z), m(.150, .27, zz), m(.085, .055, zz + .02)]
        for i in range(3):
            S.bone(nm + str(i + 1), par if i == 0 else nm + str(i), J[i], mirror=True)
        S.tube(nm + "_a", [m(.050, .37, z, .034, .040), m(.110, .32, (z + zz) / 2, .028, .030), m(.150, .27, zz, .021, .022)], bone=[nm + "1", nm + "1", nm + "2"], k=.02 * q, mirror=True, tag="leg")
        S.tube(nm + "_b", [m(.150, .27, zz, .021, .022), m(.128, .16, zz + .012, .018, .019), m(.085, .055, zz + .02, .017, .018)], bone=[nm + "2", nm + "2", nm + "3"], k=.008 * q, mirror=True, tag="leg")
        for dz in (-1, 1):
            S.tube("mitt", [m(.080, .045, zz + .02, .017, .020), m(.066, .022, zz + .02 + dz * .040, .016, .016), m(.050, .006, zz + .02 + dz * .062, .008, .008)], bone=nm + "3", k=.006 * q, mirror=True, tag="leg")

    def paint(c):
        x, y, z = np.abs(c.x) / q, c.y / q, c.z / q
        n = c.noise(4 / q, 3, 2)
        col = mix(solid(c, "#1fa06a"), "#1674a0", ss(-.15, .35, n))
        bar = ss(.25, .60, np.sin(z * 30 + n * 3)) * c.tag("torso")
        col = mix(col, "#c9322a", bar * .80)
        col = mix(col, "#f0d23c", ss(.6, .9, np.sin(z * 30 + n * 3 + 1.6)) * c.tag("torso") * .7)
        col = mix(col, "#f2efe2", ss(.020, .012, np.abs(y - .42 - .08 * z)) * c.tag("torso") * .8)
        col = mix(col, mix(solid(c, "#2ab07a"), "#c9322a", ss(.2, .6, np.sin(c.t("tail") * 46))), c.tag("tail") * .8)
        col = mix(col, "#e8b83a", ss(.4, .8, np.sin(np.arctan2(y - .528, z - .468) * 8)) * c.tag("turret") * .8)
        a, b, _, _ = c.spots("sc", lambda P: .018 * q, 4)
        return mix(col, "#123a30", ss(.5, .85, a) * .35)
    S.paint = paint
    S.detail = lambda c: scales(c, .018 * q, .0030 * q)
    S.meta = dict(kind="lizard", headr=.42 * q, headz=.12 * q)
    return S


@animal
def frog_red():
    """Красноглазая квакша."""
    def P(q):
        def paint(c):
            col = mix(solid(c, "#4fc02a"), "#2f9a20", ss(-.2, .5, c.noise(30, 3, 2)))
            col = mix(col, "#f4f0dc", c.belly(-.1, -.5))
            side = ss(.45, .8, np.abs(c.n[:, 0])) * ss(.45, .30, c.y / q) * c.tag("torso")
            col = mix(col, mix(solid(c, "#2a4fd0"), "#f2d43a", ss(.3, .7, np.sin(c.z / q * 44))), side)
            col = mix(col, "#2a4fd0", c.tag("leg") * ss(.3, -.4, c.n[:, 1]) * .8)
            return mix(col, "#f2701a", c.tag("toe"))
        return paint
    return _frog("frog_red", dict(eye="#e01814", pupil="slit", paint=P))


@animal
def dewback():
    """Верховая ящерица планеты двух солнц."""
    q = 4.4

    def ext(S, m, q):
        S.tube("dewlap", [m(0, .135, .245, .010, .030), m(0, .125, .285, .009, .034), m(0, .145, .320, .006, .018)], bone="neck1", k=.012 * q, tag="torso")
        S.tube("saddle", [m(0, .205, -.03, .058, .016), m(0, .206, .03, .060, .014), m(0, .212, .08, .052, .018)], bone="chest", k=.004 * q, tag="saddle", cap=.4)
        for sx in (1,):
            S.ell("bag", m(.082, .145, -.02), m(.014, .034, .040), bone="root", k=.004 * q, mirror=True, tag="saddle")

    def paint(c):
        n = c.noise(1.1, 4, 2)
        col = mix(solid(c, "#7d7a5e"), "#55574a", ss(-.3, .4, n))
        col = mix(col, "#a89c78", c.belly(.1, -.6) * .8)
        st = ss(.4, .75, np.sin(c.z / q * 48 + n * 3)) * c.tag("torso", "tail") * ss(-.1, .5, c.n[:, 1])
        col = mix(col, "#3c4238", st * .6)
        a, b, _, _ = c.spots("sc", lambda P: .024 * q, 4)
        col = mix(col, "#2c2c22", ss(.5, .85, a) * .4)
        col = mix(col, "#6b3a20", c.tag("saddle"))
        return mix(col, "#2a2418", c.tag("claw"))
    return lizard("dewback", q, dict(eye="#d9a02a", pupil="slit"), [(-.17, .125, .048, .046, .048), (-.10, .135, .076, .062, .072), (.02, .145, .088, .064, .082), (.13, .150, .074, .058, .070), (.21, .160, .054, .048, .054), (.27, .176, .044, .042, .044)], (.285, .186, .048, .046, .084), paint=paint, extra=ext, legs=.92, tris=11000, step=.024, headr=.26)


@animal
def ankylosaurus():
    H = 1.75
    S = Sculpt("ankylosaurus", voxel=.0100 * H, tris=13000, tex=1024)
    f = tune("bull", H, fat=1.55, leg=.72, legfat=1.35, foot="col", pad=(.095, .055, .100), tail=[(-.56, .58), (-.90, .50), (-1.26, .44), (-1.62, .42), (-1.92, .42)], tailr=[.17, .115, .078, .056, .050], neck=[(.44, .56, .17, .15, .17), (.60, .53, .15, .13, .14), (.72, .52, .13, .12, .12)],
             torso=[(-.70, .56, .15, .10, .13), (-.50, .60, .30, .17, .24), (-.12, .62, .40, .20, .30), (.18, .60, .37, .19, .29), (.40, .57, .27, .16, .23), (.56, .55, .17, .13, .17)])
    o = quad(S, f, toes=4, neckk=.14, tailk=1.4)
    S.ell("club", (0, .42 * H, -2.02 * H), (.21 * H, .11 * H, .17 * H), bone="tail4", k=.03 * H, tag="club")
    S.ell("club", (.13 * H, .42 * H, -1.97 * H), (.12 * H, .10 * H, .13 * H), bone="tail4", k=.04 * H, mirror=True, tag="club")
    for zi, z in enumerate((-.62, -.44, -.26, -.08, .10, .28, .44)):
        w = float(np.interp(z, [-.7, -.5, -.12, .18, .40, .56], [.15, .30, .40, .37, .27, .17]))
        yt = float(np.interp(z, [-.7, -.5, -.12, .18, .40, .56], [.66, .77, .82, .79, .73, .68]))
        b = "hips" if z < -.3 else "spine" if z < .15 else "chest"
        for k, u in enumerate((.18, .50, .80)):
            x = w * u
            y = .60 + (yt - .60) * np.sqrt(max(0, 1 - u * u))
            S.tube("scute", [(x * H, (y - .02) * H, z * H, .046 * H, .052 * H), ((x * 1.10) * H, (y + .045) * H, (z - .03) * H, .012 * H, .016 * H)], bone=b, k=.012 * H, mirror=True, tag="scute", sub=4)
        S.tube("side", [(w * .95 * H, .60 * H, z * H, .055 * H, .035 * H), ((w + .085) * H, .60 * H, (z - .04) * H, .030 * H, .020 * H), ((w + .155) * H, .61 * H, (z - .08) * H, .006 * H, .006 * H)], bone=b, k=.012 * H, mirror=True, tag="scute", sub=5)
    p, s = (0, o[1] - .01 * H, o[2]), .48 * H
    with S.at(p, pitch=16, scale=s):
        S.bone("jaw", "head", (0, -.13, .10))
        S.tube("skull", [(0, .02, -.08, .24, .17), (0, .03, .18, .27, .17), (0, -.02, .44, .19, .145), (0, -.07, .62, .11, .10)], bone="head", k=.05, tag="head", cap=.6)
        S.tube("jawb", [(0, -.17, .02, .18, .07), (0, -.19, .30, .15, .055), (0, -.18, .54, .08, .045)], bone="jaw", k=.02, tag="jaw")
        S.tube("hornb", [(.21, .11, -.10, .075, .060), (.32, .16, -.20, .040, .034), (.40, .18, -.28, .006, .006)], bone="head", k=.02, mirror=True, tag="scute")
        S.tube("hornb", [(.22, -.05, .0, .060, .050), (.32, -.12, -.06, .030, .026), (.39, -.17, -.10, .006, .006)], bone="head", k=.02, mirror=True, tag="scute")
        S.eye((.235, .08, .26), .032, look=(1, .1, .4), iris="#b8842a", pupil="slit", seat=.45)
        nostril(S, (.07, -.03, .70), (.026, .024, .03))
        mouth(S, [(0, -.155, .70), (.10, -.150, .56), (.20, -.13, .25)], .012)

    def ext(c, col):
        col = mix(col, "#a8946a", np.clip(c.tag("scute") + c.tag("club") * .8, 0, 1) * .85)
        return mix(col, "#c9b88c", c.tag("scute") * ss(.5, 1, np.maximum(c.t("scute"), c.t("side"))) * .8)
    S.paint = dino_paint(H, "#7a5a3a", "#54402c", "#b8a47c", "#3a2c20", 13, .055, ext)
    S.detail = lambda c: scales(c, .055 * H, .008) + wrinkles(c, 5 / H, .006)
    S.meta = dict(kind="elephant", headr=.52 * H, headz=.10 * H)
    return S


@animal
def parasaurolophus():
    H = 2.7
    S = Sculpt("parasaurolophus", voxel=.0074 * H, tris=12500, tex=1024)
    f = tune("bull", H, foot="col", pad=(.062, .040, .074), legfat=1.05,
             torso=[(-.60, .84, .10, .11, .13), (-.42, .90, .165, .15, .24), (-.12, .88, .185, .16, .30), (.16, .78, .165, .14, .26), (.36, .72, .120, .11, .18), (.48, .72, .08, .085, .12)],
             neck=[(.40, .74, .085, .09, .13), (.60, .84, .062, .070, .085), (.72, .98, .052, .058, .062)],
             fl=[(.100, .66, .34), (.115, .46, .26), (.105, .24, .32), (.105, .065, .32), (.105, .035, .34)], hl=[(.115, .84, -.36), (.140, .54, -.22), (.120, .26, -.42), (.120, .070, -.36), (.120, .035, -.33)],
             flr=[(.056, .082), (.044, .052), (.032, .036), (.032, .034), (.04, .05)], hlr=[(.092, .180), (.068, .096), (.044, .054), (.044, .050), (.05, .06)],
             tail=[(-.56, .84), (-.86, .78), (-1.18, .74), (-1.50, .72), (-1.80, .72)], tailr=[.14, .100, .066, .040, .012])
    o = quad(S, f, toes=3, neckk=.13, tailk=1.5)
    p, s = (0, o[1] + .01 * H, o[2]), .34 * H
    with S.at(p, pitch=26, scale=s):
        S.bone("jaw", "head", (0, -.12, .10))
        S.tube("skull", [(0, .02, -.05, .13, .15), (0, .02, .22, .125, .125), (0, -.03, .54, .085, .085), (0, -.07, .78, .105, .045), (0, -.085, .90, .070, .024)], bone="head", k=.05, tag="head", cap=.6)
        S.tube("jawb", [(0, -.15, .02, .10, .06), (0, -.165, .40, .065, .045), (0, -.150, .82, .075, .022)], bone="jaw", k=.02, tag="jaw")
        S.tube("crestb", [(0, .10, .34, .050, .060), (0, .24, .08, .054, .080), (0, .38, -.28, .048, .075), (0, .44, -.66, .036, .055), (0, .42, -.94, .014, .024)], bone="head", k=.05, tag="crestb")
        S.eye((.115, .06, .26), .034, look=(1, .1, .3), iris="#c98a2a", pupil="round", seat=.45)
        nostril(S, (.045, -.02, .74), (.022, .018, .035))
        mouth(S, [(0, -.120, .90), (.07, -.120, .66), (.10, -.105, .30)], .010)

    def ext(c, col):
        cr = c.tag("crestb")
        col = mix(col, mix(solid(c, "#c9502a"), "#f0b04a", ss(.2, .7, np.sin(c.t("crestb") * 17))), cr * .9)
        return mix(col, "#3a3a34", c.tag("hoof"))
    S.paint = dino_paint(H, "#5f7a4e", "#3f5a3c", "#c9c08e", "#2c3a26", 15, .042, ext)
    S.detail = lambda c: scales(c, .042 * H, .006) + wrinkles(c, 5 / H, .006)
    S.meta = dict(kind="elephant", headr=.42 * H, headz=.08 * H)
    return S


@animal
def spinosaurus():
    def paint(c, x, y, z):
        n = c.noise(.9, 4, 2)
        col = mix(solid(c, "#4f5f5a"), "#33413f", ss(-.25, .35, n))
        st = ss(.15, .55, np.sin(z * 58 + c.noise(.8, 2, 7) * 3.0)) * ss(-.35, .35, c.n[:, 1] + .25)
        col = mix(col, "#1f2a2a", st * .6)
        col = mix(col, "#c9bc94", c.belly(.10, -.6) * .85)
        sl = c.tag("sail")
        sc = mix(solid(c, "#a8432a"), "#e0913a", ss(.0, .6, np.sin(z * 90)))
        sc = mix(sc, "#2c2320", ss(.52, .44, y) * .6)
        col = mix(col, sc, sl * .92)
        a, b, _, _ = c.spots("sc", lambda P: .012 * 12.5, 4)
        col = mix(col, "#1c2020", ss(.55, .9, a) * .30)
        col = mix(col, "#efe6cc", c.tag("tooth"))
        col = mix(col, "#8a4a44", c.tag("jaw") * ss(.45, .8, c.n[:, 1]) * .9)
        return mix(col, "#1f1a16", c.tag("claw"))

    def crest(S, m, q):
        for i in range(15):
            u = i / 14
            z = .165 - u * .29
            h = .150 * np.sin(np.pi * min(1, .10 + u * .90)) ** .7 + .01
            y = float(np.interp(z, [-.13, -.03, .05, .13, .20], [.335, .350, .348, .345, .355]))
            S.tube("sail", [m(0, y - .02, z, .0080, .0150), m(0, y + h * .55, z - .004, .0062, .0150), m(0, y + h, z - .012, .0040, .0110)], bone="chest" if z > .05 else "root", k=.012 * q, tag="sail", sub=6)
        S.tube("nasal", [m(0, .470, .350, .006, .012), m(0, .486, .335, .004, .008)], bone="head", k=.004 * q, tag="head")
    return theropod("spinosaurus", 12.5, torso=[(-.10, .300, .050, .045, .060), (-.03, .302, .064, .054, .082), (.05, .300, .070, .056, .090), (.13, .300, .066, .054, .084), (.20, .315, .052, .050, .066), (.245, .342, .040, .042, .048)],
                    neck=[(.19, .328, .048, .050, .062), (.255, .372, .036, .042, .048), (.292, .420, .032, .036, .040), (.306, .444, .031, .031, .036)],
                    tail=[(-.06, .300, .056, .048, .066), (-.16, .302, .042, .044, .052), (-.28, .306, .027, .040, .040), (-.40, .310, .016, .032, .030), (-.50, .314, .009, .020, .018), (-.58, .318, .003, .006, .006)],
                    skull=[(.290, .450, .030, .028, .024), (.330, .452, .032, .026, .022), (.385, .442, .0200, .017, .015), (.440, .432, .0135, .012, .011), (.500, .424, .0130, .011, .010)],
                    jaw=[(.302, .418, .026, .010, .016), (.350, .412, .021, .008, .014), (.420, .408, .013, .006, .010), (.486, .406, .011, .005, .008)],
                    eye=(.027, .466, .335, .0046), brow=((.022, .476, .338), (.009, .005, .016)),
                    legs=[(.058, .270, .000), (.074, .180, .055), (.064, .090, -.030), (.064, .020, .010)], legr=[(.042, .070), (.028, .037), (.0140, .0170), (.0145, .0150)],
                    arms=[(.054, .290, .205), (.074, .228, .205), (.070, .195, .258)], armr=(.0190, .0135, .0105), paint=paint, teeth=(14, .0080, .0032), handL=.045, crest=crest, tris=14000)


@animal
def cave_cricket():
    S = Sculpt("cave_cricket", voxel=.0080, tris=7500, tex=512)
    S.size = .4
    S.bone("root", None, (0, .20, 0))
    S.bone("head", "root", (0, .19, .16))
    S.tube("shell", [(0, .13, -.24, .030, .030), (0, .18, -.15, .070, .070), (0, .215, -.02, .088, .090), (0, .215, .09, .076, .074), (0, .195, .15, .058, .056)], bone="root", k=.01, tag="shell")
    S.ell("skull", (0, .170, .190), (.050, .062, .048), bone="head", k=.012, tag="head")
    S.eye((.042, .188, .212), .013, look=(.8, .2, .5), iris="#120c0a", pupil="big", lid=None)
    S.tube("ant", [(.020, .200, .230, .006, .006), (.120, .300, .420, .0042, .0042), (.280, .260, .620, .0034, .0034), (.420, .140, .680, .0022, .0022)], bone="head", k=.004, mirror=True, tag="leg")
    legs = [([.055, .17, .12], [.150, .215, .200], [.215, .09, .265], [.245, .010, .300]), ([.065, .17, .04], [.185, .230, .040], [.270, .09, .035], [.305, .010, .030]), ([.070, .19, -.06], [.170, .345, -.200], [.220, .16, -.330], [.240, .010, -.430])]
    for i, J in enumerate(legs):
        bug_leg(S, "l%d" % (i + 1), "root", [tuple(j) for j in J], [.016, .012, .009, .005] if i < 2 else [.030, .014, .010, .005], k=.005)

    def paint(c):
        col = mix(solid(c, "#c08a4c"), "#8a5a2c", ss(-.3, .4, c.noise(9, 3, 2)))
        col = mix(col, "#5a3a1c", c.tag("shell") * ss(.5, .9, np.sin(c.z * 70)) * .6)
        return mix(col, "#d9b47c", c.tag("leg") * .5)
    S.paint = paint
    S.detail = lambda c: c.noise(40, 3, 5) * .0020
    S.meta = dict(kind="ant", headr=.30, headz=.05)
    return S
