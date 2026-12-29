"""Второе заселение музея: птицы."""
import numpy as np
from core import Sculpt, mix, ss, hexc, solid
from zoo_birds import bird, plume, spread_wing, _flight, _eagle, eagle_paint, fingers
from registry import animal


@animal
def quetzal():
    q = .36
    S = bird("quetzal", q, [(-.24, .20, .05, .05, .05), (-.14, .30, .115, .105, .115), (.0, .46, .150, .135, .150), (.11, .60, .122, .110, .130), (.15, .69, .09, .08, .09)],
             [(.10, .62, .112), (.14, .74, .096), (.16, .81, .092)], (.180, .840, .092, .092, .108), [(.262, .842, .030, .030), (.310, .834, .020, .022), (.345, .812, .006, .008)],
             leg=(.065, .02, .26, .16, .03, .018, .03, .02), wing=[(.125, .60, .08, .034, .08), (.158, .47, -.01, .036, .115), (.125, .32, -.13, .028, .085), (.050, .16, -.26, .014, .032)],
             tail=[(-.22, .20, .055, .032), (-.40, .0, .060, .018), (-.52, -.16, .045, .010)], eye=((.078, .858, .228, .024), dict(iris="#1a120c", pupil="big")), vox=.0068, tris=8500, tex=768, headr=.30)
    m = lambda *v: tuple(a * q for a in v)
    for i, (x, l) in enumerate(((.022, 1.0), (.045, .86))):
        S.tube("plumes", [m(x, .24, -.20, .030, .014), m(x * 1.4, .02, -.40, .034, .010), m(x * 1.9, -.40 * l, -.58, .032, .009), m(x * 2.2, -.95 * l, -.66, .026, .008), m(x * 2.1, -1.45 * l, -.72, .008, .006)], bone=["tail1"] * 5, k=.01 * q, mirror=True, tag="plumes")
    for i in range(6):
        S.tube("crest", [m(0, .915, .235 - i * .034, .016, .020), m(0, .975, .215 - i * .040, .010, .014), m(0, .985 - i * .004, .185 - i * .046, .003, .005)], bone="head", k=.014 * q, tag="crest", sub=4)

    def paint(c):
        y = c.y / q
        gl = c.noise(9 / q, 3, 2)
        col = mix(solid(c, "#0f8f5f"), "#0a5f77", ss(-.2, .5, gl))
        col = mix(col, "#2fd08a", ss(.2, .9, c.n[:, 1]) * .45)
        col = mix(col, "#c5162a", c.tag("torso") * ss(.55, .48, y) * ss(-.05, .3, c.n[:, 2] - .3 * c.n[:, 1]))
        col = mix(col, "#14161c", c.tag("wing") * ss(.55, .75, c.t("wing")))
        col = mix(col, "#f4f2ec", c.tag("tail") * ss(.1, -.5, c.n[:, 1]))
        col = mix(col, "#e9b92c", c.tag("beak"))
        return mix(col, "#5a5a50", c.tag("foot"))
    S.paint = paint
    S.detail = lambda c: plume(c, q, .046, .0024, 26, 24)
    return S


@animal
def hummingbird():
    """Колибри висит в воздухе; в музее крупнее настоящей."""
    q = .16
    S = bird("hummingbird", q, [(-.34, .44, .05, .045, .045), (-.20, .48, .100, .085, .085), (.02, .54, .140, .120, .125), (.18, .62, .115, .100, .110), (.25, .68, .085, .080, .085)],
             [(.18, .64, .100), (.26, .72, .088), (.30, .77, .088)], (.325, .795, .095, .095, .108), [(.415, .800, .018, .018), (.56, .806, .013, .013), (.74, .800, .009, .009), (.90, .785, .004, .004)],
             spread=spread_wing(.78, .22, y=.64, z=.08, tip=.30, sweep=.20, drop=.06, th=.022), tail=[(-.30, .44, .06, .030), (-.52, .34, .10, .014), (-.72, .26, .11, .008)], eye=((.080, .812, .375, .026), dict(iris="#120c0a", pupil="big")),
             vox=.0085, tris=7000, tex=512, headr=.34)

    def paint(c):
        n = c.noise(8 / q, 3, 2)
        col = mix(solid(c, "#1f9a62"), "#0f6a86", ss(-.2, .5, n))
        col = mix(col, "#efeade", c.tag("torso") * c.belly(.1, -.5) * .9)
        a, _, _, _ = c.spots("pl", lambda P: .030 * q, 3)
        col = mix(col, "#e0245e", np.clip(c.tag("neck", "head") * ss(.05, .5, c.n[:, 2] - .5 * c.n[:, 1]), 0, 1) * ss(.60, .72, c.y / q) * ss(.83, .77, c.y / q))
        col = mix(col, "#4a3f52", c.tag("wing") * ss(.10, .25, c.t("wing")))
        col = mix(col, "#133a4a", c.tag("tail"))
        return mix(col, "#17161a", c.tag("beak"))
    S.paint = paint
    S.detail = _flight(S, q)
    S.meta["kind"] = "fly"
    return S


@animal
def booby():
    """Голубоногая олуша."""
    q = .82
    S = bird("booby", q, [(-.30, .30, .05, .05, .05), (-.18, .38, .125, .115, .120), (.0, .50, .155, .140, .155), (.12, .62, .125, .112, .130), (.17, .71, .085, .08, .09)],
             [(.12, .64, .110), (.18, .78, .075), (.205, .89, .068)], (.225, .930, .066, .066, .088), [(.300, .932, .030, .034), (.380, .922, .020, .024), (.470, .900, .005, .007)], beakb=[(.300, .908, .024, .014), (.380, .902, .015, .010), (.455, .894, .005, .004)],
             leg=(.070, .02, .30, .16, .03, .020, .03, .02), web=True, toes=1.35, wing=[(.130, .62, .09, .034, .08), (.160, .50, -.01, .036, .110), (.125, .38, -.18, .028, .080), (.050, .28, -.40, .012, .026)],
             tail=[(-.28, .30, .055, .030), (-.44, .20, .050, .014), (-.58, .12, .018, .006)], eye=((.052, .948, .275, .016), dict(iris="#ecd93c")), vox=.0066, tris=7500, tex=768, headr=.32)

    def paint(c):
        y = c.y / q
        n = c.noise(16 / q, 3, 2, stretch=(1, .5, 1))
        col = solid(c, "#f4f1ea")
        col = mix(col, mix(solid(c, "#6f5a48"), "#ece6da", ss(.05, .45, n)), np.clip(c.tag("head") + c.tag("neck") * ss(.70, .82, y), 0, 1))
        back = np.clip(c.tag("wing") + c.tag("tail") + c.tag("torso") * ss(-.1, -.5, c.n[:, 2]) * ss(-.3, .1, c.n[:, 1]), 0, 1)
        col = mix(col, mix(solid(c, "#5a4637"), "#8a7058", ss(-.1, .5, n)), back)
        col = mix(col, "#6f8a9a", c.tag("beak"))
        return mix(col, "#2f9fd8", c.tag("foot"))
    S.paint = paint
    S.detail = lambda c: plume(c, q, .042, .0022, 26, 24)
    return S


@animal
def frigatebird():
    q = .95
    sw = spread_wing(1.18, .24, y=.52, z=.06, tip=.16, sweep=.42, drop=.05, bend=.14, th=.022)
    S = _eagle("frigatebird", q, spread=sw, hook=.9, tex=768)
    m = lambda *v: tuple(a * q for a in v)
    S.ell("pouch", m(0, .445, .330), m(.082, .100, .100), bone="neck2", k=.03 * q, tag="pouch")
    S.tube("beakl", [m(0, .558, .50, .016, .018), m(0, .556, .60, .011, .012), m(0, .535, .655, .005, .010)], bone="head", k=.012 * q, tag="beak")
    S.tube("fork", [m(.03, .49, -.50, .040, .014), m(.075, .485, -.72, .030, .010), m(.115, .48, -.94, .008, .006)], bone="tail1", k=.02 * q, mirror=True, tag="tail")

    def paint(c):
        col = mix(solid(c, "#1a191d"), "#2c3a3a", ss(-.2, .6, c.noise(10 / q, 3, 2)) * .6)
        col = mix(col, "#d2202a", c.tag("pouch"))
        return mix(col, "#9aa0a0", c.tag("beak"))
    S.paint = paint
    return S


def _duck(name, q, paint, sails=False, puff=1.0):
    S = bird(name, q, [(-.36, .36, .06, .05, .05), (-.24, .36, .150, .105, .120), (-.02, .36, .205, .150, .180), (.18, .40, .165, .130, .165), (.26, .46, .110, .10, .12)],
             [(.18, .46, .120), (.26, .60, .078 * puff), (.275, .71, .078 * puff)], (.300, .755, .080 * puff, .078 * puff, .100), [(.380, .752, .036, .028), (.450, .738, .038, .018), (.520, .730, .038, .012), (.548, .730, .024, .008)],
             beakb=[(.385, .730, .028, .010), (.500, .718, .030, .007)], leg=(.075, .0, .24, .15, .03, .018, .02, .0), web=True, toes=1.2,
             wing=[(.170, .46, .12, .034, .07), (.205, .42, -.02, .038, .095), (.150, .42, -.22, .030, .070), (.055, .42, -.42, .012, .026)], tail=[(-.34, .38, .07, .035), (-.48, .42, .075, .018), (-.58, .46, .03, .008)],
             eye=((.064, .778, .335, .018), dict(iris="#24160e", pupil="big")), vox=.0070, tris=7500, tex=768, headr=.32)
    m = lambda *v: tuple(a * q for a in v)
    if sails:
        S.tube("sail", [m(.155, .46, -.06, .014, .050), m(.165, .58, -.09, .012, .085), m(.160, .69, -.13, .009, .040), m(.155, .735, -.15, .006, .012)], bone="chest", k=.012 * q, mirror=True, tag="sail")
        S.tube("whisk", [m(.070, .745, .33, .022, .050), m(.088, .665, .275, .016, .055), m(.090, .585, .235, .006, .020)], bone="head", k=.02 * q, mirror=True, tag="whisk")
        S.tube("crest", [m(0, .845, .32, .036, .024), m(0, .840, .19, .040, .036), m(0, .740, .11, .024, .040), m(0, .655, .075, .006, .012)], bone="head", k=.03 * q, tag="crest")
    S.paint = lambda c: paint(c, q)
    S.detail = lambda c: plume(c, q, .042, .0020, 26, 24)
    return S


@animal
def mallard():
    def paint(c, q):
        y, z = c.y / q, c.z / q
        col = mix(solid(c, "#b3aca2"), "#968d82", ss(-.1, .5, c.noise(30 / q, 2, 2)))
        col = mix(col, "#5c3522", c.tag("torso", "neck") * ss(.13, .20, z) * ss(.62, .56, y))
        hd = np.clip(c.tag("head") + c.tag("neck") * ss(.57, .60, y), 0, 1)
        col = mix(col, "#f3efe6", c.tag("neck") * ss(.02, .012, np.abs(y - .575)))
        col = mix(col, mix(solid(c, "#0f6a45"), "#0c3f4c", ss(-.2, .5, c.noise(8 / q, 2, 2))), hd)
        w, t = c.tag("wing"), c.t("wing")
        col = mix(col, "#7a6a58", w * .8)
        col = mix(col, "#2a48b8", w * ss(.44, .50, t) * ss(.68, .62, t))
        col = mix(col, "#1a1a1c", c.tag("tail") * .7 + c.tag("torso") * ss(-.27, -.32, z) * .9)
        col = mix(col, "#d6b431", c.tag("beak"))
        return mix(col, "#e2701e", c.tag("foot"))
    return _duck("mallard", .52, paint)


@animal
def mandarin():
    def paint(c, q):
        y, z = c.y / q, c.z / q
        col = mix(solid(c, "#d9a45e"), "#f3ead8", c.belly(.0, -.5))
        col = mix(col, "#4a1f4e", c.tag("torso", "neck") * ss(.12, .19, z) * ss(.60, .54, y))
        col = mix(col, "#f5f1e8", c.tag("torso") * ss(.018, .010, np.abs(z - .125)) + c.tag("torso") * ss(.018, .010, np.abs(z - .075)) * .9)
        hd = np.clip(c.tag("head") + c.tag("neck") * ss(.60, .64, y), 0, 1)
        col = mix(col, "#f7f0e0", hd * ss(.72, .75, y))
        col = mix(col, "#d8772a", np.clip(c.tag("whisk") + hd * ss(.74, .70, y) * .7, 0, 1))
        cr = c.tag("crest")
        col = mix(col, mix(solid(c, "#b8431f"), "#1c5a52", ss(.45, .7, c.t("crest"))), cr)
        col = mix(col, "#e58a2c", c.tag("sail"))
        col = mix(col, "#f5efe0", c.tag("sail") * ss(.78, .9, c.t("sail")))
        w, t = c.tag("wing"), c.t("wing")
        col = mix(col, mix(solid(c, "#3a4a3c"), "#1f5a86", ss(.5, .7, t)), w * .92)
        col = mix(col, "#c8372e", c.tag("beak"))
        return mix(col, "#e2701e", c.tag("foot"))
    return _duck("mandarin", .44, paint, sails=True, puff=1.08)


@animal
def goose():
    """Белый гусь."""
    q = .80
    S = bird("goose", q, [(-.36, .40, .05, .045, .045), (-.24, .42, .135, .105, .120), (-.02, .44, .185, .145, .175), (.16, .50, .140, .120, .150), (.23, .56, .085, .085, .10)],
             [(.16, .54, .105), (.23, .68, .056), (.235, .82, .048), (.245, .92, .050)], (.270, .950, .056, .056, .078), [(.330, .950, .030, .034), (.380, .940, .024, .022), (.420, .930, .012, .012)], beakb=[(.335, .925, .024, .012), (.410, .920, .010, .007)],
             leg=(.075, .0, .30, .18, .03, .018, .02, .0), web=True, toes=1.25, wing=[(.150, .54, .11, .034, .07), (.182, .50, -.02, .038, .100), (.140, .48, -.22, .030, .074), (.050, .45, -.44, .012, .028)],
             tail=[(-.34, .41, .06, .03), (-.50, .40, .06, .014), (-.58, .39, .02, .006)], eye=((.044, .966, .300, .0125), dict(iris="#24160e", pupil="big")), vox=.0064, tris=7500, tex=768, headr=.32)

    def paint(c):
        col = mix(solid(c, "#f7f6f2"), "#e6e4de", ss(-.1, .5, c.noise(10 / q, 3, 2)) * .5)
        col = mix(col, "#1e1f24", c.tag("wing") * ss(.70, .80, c.t("wing")))
        col = mix(col, "#e08a72", c.tag("beak"))
        return mix(col, "#d9705a", c.tag("foot"))
    S.paint = paint
    S.detail = lambda c: plume(c, q, .042, .0022, 26, 24)
    return S


@animal
def pigeon():
    q = .30
    S = bird("pigeon", q, [(-.32, .36, .05, .045, .045), (-.20, .40, .120, .100, .110), (.0, .48, .165, .140, .165), (.13, .57, .135, .120, .145), (.19, .66, .09, .085, .095)],
             [(.13, .60, .112), (.19, .74, .080), (.21, .84, .074)], (.225, .875, .076, .076, .090), [(.300, .874, .020, .020), (.345, .866, .013, .013), (.378, .854, .004, .005)],
             leg=(.065, .0, .28, .17, .03, .016, .03, .01), wing=[(.135, .58, .09, .034, .08), (.170, .50, -.02, .038, .105), (.130, .42, -.20, .030, .078), (.050, .34, -.42, .012, .028)],
             tail=[(-.30, .37, .06, .032), (-.48, .29, .075, .016), (-.64, .22, .065, .009)], eye=((.060, .888, .260, .018), dict(iris="#e0641e")), vox=.0074, tris=6500, tex=512, headr=.30)

    def paint(c):
        y = c.y / q
        col = mix(solid(c, "#98a0ac"), "#7f8794", ss(-.2, .5, c.noise(10 / q, 2, 2)))
        nk = np.clip(c.tag("neck") + c.tag("torso") * ss(.58, .66, y), 0, 1) * ss(.84, .78, y)
        col = mix(col, mix(solid(c, "#2f7a5a"), "#7a3f86", ss(-.2, .3, c.noise(7 / q, 2, 5))), nk * .85)
        col = mix(col, "#565d69", c.tag("head") * .7)
        w, t = c.tag("wing"), c.t("wing")
        col = mix(col, "#23262c", w * np.clip(ss(.05, .03, np.abs(t - .52)) + ss(.05, .03, np.abs(t - .68)) + ss(.86, .92, t), 0, 1))
        col = mix(col, "#2b2e35", c.tag("tail") * ss(.75, .85, c.t("tail")))
        col = mix(col, "#3a3a40", c.tag("beak"))
        return mix(col, "#cf4a52", c.tag("foot"))
    S.paint = paint
    S.detail = lambda c: plume(c, q, .046, .0022, 26, 24)
    return S


@animal
def crow():
    """Серая ворона."""
    q = .46
    S = bird("crow", q, [(-.32, .34, .05, .045, .045), (-.20, .39, .115, .100, .110), (.0, .48, .155, .135, .155), (.13, .58, .128, .112, .135), (.19, .67, .09, .085, .095)],
             [(.13, .61, .108), (.19, .74, .088), (.21, .82, .086)], (.235, .855, .084, .080, .105), [(.320, .852, .032, .040), (.400, .846, .022, .030), (.470, .820, .006, .010)], beakb=[(.325, .822, .024, .014), (.440, .816, .006, .006)],
             leg=(.065, .0, .30, .17, .03, .018, .04, .01), wing=[(.130, .60, .09, .034, .08), (.162, .51, -.02, .038, .110), (.125, .42, -.20, .030, .082), (.050, .33, -.42, .012, .030)],
             tail=[(-.30, .35, .06, .032), (-.48, .27, .075, .016), (-.66, .20, .065, .009)], eye=((.068, .872, .285, .018), dict(iris="#17110d", pupil="big")), vox=.0070, tris=7000, tex=512, headr=.30)

    def paint(c):
        y = c.y / q
        gr = mix(solid(c, "#96938f"), "#7f7c79", ss(-.2, .5, c.noise(12 / q, 3, 2)))
        bl = mix(solid(c, "#16171c"), "#2a3040", ss(.2, .9, c.n[:, 1]) * .6)
        k = np.clip(c.tag("head", "beak", "foot", "wing", "tail", "thigh") + c.tag("neck") * ss(.70, .76, y) + c.tag("neck", "torso") * ss(.10, .05, np.abs(c.x) / q) * ss(.3, .7, c.n[:, 2]) * ss(.52, .60, y), 0, 1)
        return mix(gr, bl, k)
    S.paint = paint
    S.detail = lambda c: plume(c, q, .046, .0022, 26, 24)
    return S


@animal
def falcon():
    """Сапсан."""
    q = .48
    S = _eagle("falcon", q, hook=.8, tex=768)

    def paint(c):
        y = c.y / q
        back = np.clip(c.tag("wing", "tail") + c.tag("torso", "neck") * ss(.15, -.25, c.n[:, 2]), 0, 1)
        col = mix(solid(c, "#efe6d4"), "#3f4a58", back)
        bar = ss(.35, .75, np.sin(y * 95 + c.noise(8 / q, 2, 3) * 1.2)) * c.tag("torso", "thigh") * (1 - back) * ss(.64, .56, y)
        col = mix(col, "#2f3036", bar * .85)
        h = c.tag("head") + c.tag("neck") * ss(.74, .80, y)
        col = mix(col, "#22262e", np.clip(h, 0, 1) * np.clip(ss(.845, .86, y) + ss(.03, .018, np.abs(np.abs(c.x) / q - .062)) * ss(.24, .21, c.z / q) * ss(.76, .80, y), 0, 1))
        col = mix(col, "#2f3036", c.tag("tail") * ss(.4, .8, np.sin(c.t("tail") * 40)) * .6)
        col = mix(col, "#e9c24a", c.tag("beak") * ss(.35, .15, c.t("beak")) + c.tag("foot"))
        return mix(col, "#2c2f36", c.tag("beak") * ss(.2, .4, c.t("beak")))
    S.paint = paint
    return S


@animal
def harpy():
    """Гарпия."""
    q = 1.0
    S = _eagle("harpy", q, hook=1.15, tex=1024)
    m = lambda *v: tuple(a * q for a in v)
    for i in range(-3, 4):
        a = i * .30
        S.tube("crest", [m(np.sin(a) * .055, .870, .16, .022, .014), m(np.sin(a) * .115, .955 - abs(i) * .008, .11, .018, .010), m(np.sin(a) * .165, 1.015 - abs(i) * .022, .06, .006, .005)], bone="head", k=.014 * q, tag="crest", sub=5)

    def paint(c):
        y = c.y / q
        col = solid(c, "#efeeea")
        back = np.clip(c.tag("wing", "tail") + c.tag("torso") * ss(.0, -.35, c.n[:, 2]), 0, 1)
        col = mix(col, mix(solid(c, "#363a42"), "#23262c", ss(-.2, .5, c.noise(8 / q, 3, 2))), back)
        col = mix(col, "#23262c", np.clip(c.tag("torso", "neck") * ss(.055, .04, np.abs(y - .665)), 0, 1))
        col = mix(col, "#8f949c", np.clip(c.tag("head") + c.tag("neck") * ss(.70, .74, y), 0, 1))
        col = mix(col, "#4a4e57", c.tag("crest"))
        col = mix(col, "#2f3036", c.tag("thigh") * ss(.3, .7, np.sin(y * 85)) * .7)
        col = mix(col, "#a9aeb4", c.tag("tail") * ss(.5, .8, np.sin(c.t("tail") * 17)) * .8)
        col = mix(col, "#e2c03c", c.tag("foot"))
        return mix(col, "#26282d", c.tag("beak"))
    S.paint = paint
    return S


@animal
def steller_eagle():
    """Белоплечий орлан."""
    q = 1.05
    S = _eagle("steller_eagle", q, hook=1.35, tex=1024)
    m = lambda *v: tuple(a * q for a in v)
    S.tube("bigb", [m(0, .842, .262, .036, .042), m(0, .848, .325, .032, .046), m(0, .812, .372, .020, .032), m(0, .762, .376, .006, .010)], bone="head", k=.01 * q, tag="beak")

    def paint(c):
        col = mix(solid(c, "#33261f"), "#1f1713", ss(-.2, .5, c.noise(8 / q, 3, 2)))
        a, _, _, _ = c.spots("pl", lambda P: .044 * q, 3)
        col = mix(col, "#5a4638", ss(.5, .2, a) * .4)
        wt = np.clip(c.tag("wing") * ss(.30, .20, c.t("wing")) + c.tag("tail") + c.tag("thigh") + c.near(m(0, .885, .27), .05 * q, .5), 0, 1)
        col = mix(col, "#f4f2ec", wt)
        return mix(col, "#f0a81c", np.clip(c.tag("beak") + c.tag("foot"), 0, 1))
    S.paint = paint
    return S


@animal
def phoenix():
    q = 1.05
    sw = spread_wing(1.22, .46, y=.52, z=.06, tip=.55, sweep=.16, drop=.12)
    S = _eagle("phoenix", q, spread=sw, hook=.7, tex=1024)
    fingers(S, q, sw, n=6, L=.30, w=.034)
    m = lambda *v: tuple(a * q for a in v)
    for i, (x, l) in enumerate(((.0, 1.0), (.07, .92), (.14, .74))):
        S.tube("train", [m(x, .49, -.46, .050, .016), m(x * 1.8, .46, -.82 * (.6 + .4 * l), .040, .011), m(x * 2.6, .43, -1.25 * l, .046, .009), m(x * 3.0, .42, -1.55 * l, .012, .006)], bone="tail1", k=.02 * q, mirror=x > 0, tag="train")
    for i in range(4):
        S.tube("crest", [m(0, .600, .40 - i * .025, .012, .016), m(0, .680 - i * .01, .32 - i * .03, .010, .014), m(0, .700 - i * .02, .24 - i * .03, .003, .004)], bone="head", k=.012 * q, tag="crest", sub=5)

    def paint(c):
        n = c.noise(7 / q, 3, 2)
        col = mix(solid(c, "#c92412"), "#8c1010", ss(-.2, .5, n))
        col = mix(col, "#ff9a1e", ss(.1, .8, n + .4) * .35 + c.belly(.0, -.7) * .7)
        w, t = c.tag("wing"), c.t("wing")
        col = mix(col, "#ffb52a", w * ss(.45, .95, t))
        tr = c.tag("train")
        col = mix(col, mix(solid(c, "#ff8a18"), "#ffe06a", ss(.55, .95, c.t("train"))), tr)
        col = mix(col, "#ffcf4a", np.clip(c.tag("finger") + c.tag("crest"), 0, 1))
        return mix(col, "#e8b23a", c.tag("beak"))
    S.paint = paint
    return S


@animal
def roadrunner():
    q = .46
    S = bird("roadrunner", q, [(-.34, .40, .045, .045, .045), (-.22, .43, .100, .090, .100), (-.02, .48, .130, .115, .130), (.12, .54, .105, .098, .112), (.19, .62, .072, .070, .080)],
             [(.13, .57, .090), (.21, .71, .060), (.24, .82, .060)], (.268, .850, .064, .062, .088), [(.335, .850, .024, .026), (.430, .842, .015, .017), (.515, .815, .005, .008)], beakb=[(.340, .826, .018, .012), (.480, .816, .006, .005)],
             leg=(.060, .0, .36, .24, .03, .017, .07, .0), toes=1.15, wing=[(.105, .57, .08, .030, .07), (.135, .50, -.02, .032, .090), (.105, .45, -.18, .026, .066), (.040, .42, -.34, .012, .026)],
             tail=[(-.32, .42, .055, .030), (-.58, .50, .060, .016), (-.92, .62, .050, .010), (-1.08, .68, .02, .006)], eye=((.052, .866, .310, .017), dict(iris="#e8b83a")), vox=.0072, tris=7500, tex=768, headr=.32)
    m = lambda *v: tuple(a * q for a in v)
    for i in range(6):
        S.tube("crest", [m(0, .895, .300 - i * .026, .014, .018), m(0, .955 - i * .006, .245 - i * .034, .010, .014), m(0, .975 - i * .014, .195 - i * .038, .003, .005)], bone="head", k=.014 * q, tag="crest", sub=4)

    def paint(c):
        n = c.noise(26 / q, 2, 3, stretch=(1, .45, 1))
        col = mix(solid(c, "#4a3d30"), "#d9cbb0", ss(.08, .3, n))
        col = mix(col, "#efe6d4", c.belly(.0, -.5) * c.tag("torso") * .9)
        col = mix(col, "#2a2420", np.clip(c.tag("crest") + c.tag("tail") * .8, 0, 1))
        col = mix(col, "#2f86c4", c.near(m(.056, .868, .270), .026 * q, .4) * .9)
        col = mix(col, "#d9642a", c.near(m(.056, .866, .235), .018 * q, .4) * .9)
        return mix(col, "#5a5448", np.clip(c.tag("beak") + c.tag("foot"), 0, 1))
    S.paint = paint
    S.detail = lambda c: plume(c, q, .044, .0026, 24, 22)
    return S


@animal
def pelican():
    q = 1.35
    S = bird("pelican", q, [(-.30, .32, .05, .045, .045), (-.20, .36, .125, .105, .115), (-.01, .42, .165, .135, .155), (.12, .48, .125, .110, .130), (.18, .54, .075, .075, .085)],
             [(.12, .50, .098), (.19, .62, .046), (.15, .74, .036), (.17, .85, .036), (.21, .90, .040)], (.235, .905, .046, .046, .066), [(.290, .900, .026, .022), (.40, .872, .022, .014), (.54, .828, .024, .010), (.585, .808, .014, .012)],
             beakb=[(.290, .878, .022, .012), (.44, .838, .020, .008), (.575, .800, .008, .006)], leg=(.075, .0, .24, .15, .03, .019, .02, .0), web=True, toes=1.25,
             wing=[(.135, .52, .09, .030, .065), (.166, .47, -.03, .034, .092), (.125, .43, -.20, .028, .068), (.045, .39, -.38, .012, .026)], tail=[(-.28, .33, .06, .028), (-.40, .30, .06, .012), (-.46, .28, .02, .006)],
             eye=((.034, .914, .262, .0095), dict(iris="#24160e", pupil="big")), vox=.0056, tris=8000, tex=1024, headr=.30)
    m = lambda *v: tuple(a * q for a in v)
    S.tube("pouch", [m(0, .860, .275, .020, .018), m(0, .820, .36, .021, .040), m(0, .800, .46, .015, .026), m(0, .800, .55, .007, .008)], bone="jaw", k=.012 * q, tag="pouch")

    def paint(c):
        col = mix(solid(c, "#f6f3ec"), "#efd9cf", ss(-.1, .6, c.noise(5 / q, 3, 2)) * .6)
        col = mix(col, "#26262a", c.tag("wing") * ss(.66, .78, c.t("wing")))
        col = mix(col, "#e9b04a", c.tag("pouch"))
        col = mix(col, "#b9a08a", c.tag("beak"))
        col = mix(col, "#e8b8a4", c.near(m(.036, .912, .262), .030 * q, .5) * .8)
        return mix(col, "#e08a5a", c.tag("foot"))
    S.paint = paint
    S.detail = lambda c: plume(c, q, .036, .0018, 26, 24)
    return S


@animal
def bustard():
    """Дрофа."""
    q = 1.0
    S = bird("bustard", q, [(-.34, .52, .05, .05, .05), (-.22, .55, .130, .110, .125), (-.01, .59, .180, .145, .175), (.14, .64, .140, .120, .150), (.21, .71, .085, .085, .10)],
             [(.14, .66, .110), (.23, .78, .062), (.24, .90, .046), (.245, .98, .045)], (.265, 1.005, .046, .046, .064), [(.315, 1.003, .018, .018), (.350, .996, .011, .012), (.376, .986, .003, .004)],
             leg=(.075, -.01, .46, .26, .03, .018, .03, -.01), toes=.85, wing=[(.145, .66, .11, .032, .07), (.180, .60, -.03, .036, .105), (.140, .55, -.22, .030, .080), (.050, .51, -.42, .012, .028)],
             tail=[(-.32, .54, .07, .035), (-.48, .58, .10, .018), (-.60, .62, .09, .009)], eye=((.036, 1.016, .285, .0105), dict(iris="#4a2f18", pupil="big")), vox=.0062, tris=7500, tex=768, headr=.32)
    m = lambda *v: tuple(a * q for a in v)
    S.tube("whisk", [m(.022, .985, .300, .008, .010), m(.055, .985, .225, .006, .008), m(.080, .960, .150, .002, .003)], bone="head", k=.006 * q, mirror=True, tag="whisk")

    def paint(c):
        y = c.y / q
        n = c.noise(16 / q, 3, 2, stretch=(1, 1, .3))
        col = mix(solid(c, "#c2814a"), "#2f241c", ss(.10, .35, n))
        col = mix(col, "#f2ede2", np.clip(c.belly(.0, -.5) * c.tag("torso") + c.tag("thigh") + c.tag("wing") * ss(-.02, -.07, c.ly("wing") / q) * .8, 0, 1))
        col = mix(col, "#a8adb4", np.clip(c.tag("head", "whisk") + c.tag("neck") * ss(.76, .84, y), 0, 1))
        col = mix(col, "#b8683a", c.tag("neck") * ss(.78, .72, y) * .8)
        return mix(col, "#7a7668", np.clip(c.tag("foot") + c.tag("beak"), 0, 1))
    S.paint = paint
    S.detail = lambda c: plume(c, q, .038, .0024, 24, 22)
    return S


@animal
def puffin():
    q = .34
    S = Sculpt("puffin", voxel=.0072 * q, tris=7500, tex=768)
    S = bird("puffin", q, [(-.20, .14, .08, .07, .07), (-.12, .26, .170, .150, .155), (.0, .44, .205, .180, .195), (.05, .60, .175, .155, .170), (.07, .70, .13, .115, .125)],
             [(.05, .64, .150), (.075, .75, .130), (.09, .81, .128)], (.105, .845, .125, .120, .130), [(.205, .835, .032, .090), (.270, .825, .026, .076), (.330, .800, .016, .044), (.360, .780, .006, .012)],
             leg=(.080, .03, .16, .10, .03, .026, .04, .03), web=True, toes=.95, wing=[(.165, .62, .04, .034, .07), (.205, .48, -.02, .034, .090), (.170, .34, -.09, .026, .064), (.090, .20, -.17, .012, .022)],
             tail=[(-.18, .15, .08, .035), (-.28, .08, .06, .016), (-.33, .05, .02, .008)], eye=((.092, .872, .185, .019), dict(iris="#3a2212", pupil="big")), vox=.0076, tris=7000, tex=768, headr=.36)
    m = lambda *v: tuple(a * q for a in v)

    def paint(c):
        x, y, z = np.abs(c.x) / q, c.y / q, c.z / q
        col = solid(c, "#1c1d22")
        col = mix(col, "#f6f4ee", c.tag("torso", "thigh") * ss(-.05, .20, c.n[:, 2] - .15 * c.n[:, 1]) * ss(.655, .635, y))
        h = c.tag("head")
        e = np.hypot((y - .845) / 1.0, (z - .150) / 1.15)
        col = mix(col, "#eceae4", h * ss(.105, .090, e) * ss(.05, .075, x))
        d = np.hypot(y - .872, z - .185)
        col = mix(col, "#c23a22", h * ss(.036, .030, d) * ss(.06, .08, x))
        b = c.tag("beak")
        col = mix(col, mix(mix(solid(c, "#5a6a78"), "#f0c63c", ss(.248, .252, z)), "#e4501e", ss(.262, .266, z)), b)
        return mix(col, "#ee7a22", c.tag("foot"))
    S.paint = paint
    S.detail = lambda c: plume(c, q, .042, .0020, 26, 24)
    return S
