"""Второе заселение музея: звери."""
import numpy as np
from core import Sculpt, mix, ss, hexc, solid
from quad import tune, quad, ear, horn, mouth, nostril
from zoo_cats import band, head_cat, face_cat, rosette
from zoo_dogs import head_dog, head_bear, _bear, _fox
from zoo_hoofed import head_long, ungulate, deer_paint, antler_red
from zoo_small import head_rodent, _stand, pinniped, small
from registry import animal

HD = ("head", "muzzle", "chin", "cheek", "ear", "lid", "nose")


def beast(name, H, fam, mods, s, headf, head, paint, kind="dog", vox=None, tris=8000, tex=768, bump=1.0, fur=.16, quadk=None, dy=.02, dz=0.0, extra=None, headr=None):
    """Зверь из готового семейства: пропорции, голова, раскраска. paint(c, S, hx, hy, hz) — координаты головы в долях s."""
    S = Sculpt(name, voxel=vox or .0118 * H, tris=tris, tex=tex)
    o = quad(S, tune(fam, H, **mods), **(quadk or {}))
    p, s = (0, o[1] + dy * H, o[2] + dz * H), s * H
    headf(S, p, s, **head)
    S.p, S.s, S.H = p, s, H
    if extra:
        extra(S, p, s, H)
    S.paint = lambda c: paint(c, S, np.abs(c.x) / s, (c.y - p[1]) / s, (c.z - p[2]) / s)
    S.detail = lambda c: c.furn(130 / H, 14 / H, 2) * .0034 * H * bump * (1 - .6 * c.tag("muzzle", "nose", "paw"))
    S.fur = fur
    S.meta = dict(kind=kind, headr=headr or s * 1.7, headz=s * .3)
    return S


LEMT = [(-.56, .84), (-.72, 1.02), (-.80, 1.32), (-.94, 1.62), (-1.16, 1.82), (-1.36, 1.80)]


@animal
def lemur():
    """Кошачий лемур: хвост трубой."""
    def paint(c, S, hx, hy, hz):
        col = mix(solid(c, "#a39c94"), "#7f766c", ss(.1, .9, c.n[:, 1]) * .6)
        col = mix(col, "#efece4", c.belly(.05, -.6))
        h = c.tag(*HD)
        col = mix(col, "#f1eee7", h)
        e = np.hypot((hx - .125) / 1.0, (hy - .075) / 1.05) + np.abs(hz - .28) * .25
        col = mix(col, "#17130f", h * ss(.115, .085, e))
        col = mix(col, "#17130f", c.tag("muzzle") * ss(.36, .46, hz))
        col = mix(col, "#6f675f", h * ss(.16, .22, hy) * (1 - c.tag("ear")) * ss(.16, .10, hz))
        t = c.t("tail")
        r = band(t * 11.5, .25)
        col = mix(col, mix(solid(c, "#efece4"), "#1b1815", r), c.tag("tail"))
        return mix(col, "#17120f", np.clip(ss(.45, .7, c.tag("nose")) + c.tag("paw") * .3, 0, 1))
    return beast("lemur", .40, "dog", dict(fat=1.05, legfat=1.2, leg=.88, long=1.04, tail=LEMT, tailr=[.040, .062, .072, .074, .068, .030], paw=(.050, .030, .075)), .44, head_dog,
                 dict(pitch=8, muzzle=.62, wide=1.02, earh=.80, earw=1.25, round_ear=True, eye=1.55, iris="#e08a1c", snout=.78, nosec=.8), paint)


@animal
def sifaka():
    """Сифака стоит на задних лапах: так она и ходит, вприпрыжку боком."""
    S = Sculpt("sifaka", voxel=.0062, tris=8000, tex=768)
    H = .74
    S.size = H
    _stand(S, H=H, fat=.80, tail=[(0, .09, -.08, .024), (0, .05, -.24, .030), (0, .04, -.48, .032), (0, .05, -.70, .030), (0, .08, -.86, .010)])
    p, s = (0, .80 * H, .02), .175
    head_dog(S, p, s, pitch=6, muzzle=.55, wide=1.02, earh=.35, earw=.8, round_ear=True, eye=1.55, iris="#e9b52e", snout=.80, nosec=.85)

    def paint(c):
        hx, hy, hz = np.abs(c.x) / s, (c.y - p[1]) / s, (c.z - p[2]) / s
        col = mix(solid(c, "#f4f0e6"), "#e2d9c6", ss(-.2, .5, c.noise(16, 3, 2)) * .6)
        h = c.tag(*HD)
        col = mix(col, "#1a1614", h * ss(.20, .27, hz + .1 * hy) * ss(.21, .16, hy))
        col = mix(col, "#4a3527", c.tag("head") * ss(.16, .22, hy) * ss(.12, .02, hz) * .9)
        col = mix(col, "#7a3f22", c.tag("leg") * ss(.55, .8, c.n[:, 2] + .3) * .75)
        return mix(col, "#1a1614", np.clip(c.tag("nose") + c.tag("claw") + c.tag("paw") * .9, 0, 1))
    S.paint = paint
    S.detail = lambda c: c.furn(190, 20, 2) * .0022
    S.fur = .16
    S.meta = dict(kind="stand", headr=.36, headz=.04)
    return S


@animal
def fossa():
    def paint(c, S, hx, hy, hz):
        col = mix(solid(c, "#8a5832"), "#6b4022", ss(.1, .9, c.n[:, 1]) * .6)
        col = mix(col, "#b98a5a", c.belly(.0, -.7) * .8)
        return mix(col, "#2a1812", ss(.45, .7, c.tag("nose")))
    return beast("fossa", .42, "cat", dict(fat=.92, leg=.86, long=1.20, legfat=1.05, tail=[(-.66, .80), (-.92, .62), (-1.20, .42), (-1.52, .34), (-1.86, .42), (-2.05, .52)], tailr=[.050, .045, .040, .036, .032, .022]), .40, head_cat,
                 dict(pitch=10, muzzle=1.05, wide=.92, earw=1.15, earh=1.05, eye=1.05, iris="#a8642a", pupil="slit"), paint, kind="cat", fur=.10, bump=.7)


@animal
def coati():
    def paint(c, S, hx, hy, hz):
        col = mix(solid(c, "#7d4a2c"), "#4f2d1c", ss(.0, .9, c.n[:, 1] + c.noise(20, 2, 2) * .3) * .7)
        col = mix(col, "#c99a68", c.belly(.0, -.7) * .8)
        h = c.tag(*HD)
        col = mix(col, "#3a2a22", h * .55)
        col = mix(col, "#efe4d2", c.tag("chin") * .9 + c.tag("muzzle") * ss(-.05, -.12, hy) * .8)
        col = mix(col, "#efe4d2", h * ss(.05, .03, np.hypot(hx - .125, hy - .135) - .01) + h * ss(.05, .03, np.hypot(hx - .14, hy - .0) - .01) * .8)
        col = mix(col, "#efe4d2", c.tag("ear") * ss(.30, .36, hy) * .6)
        col = mix(col, "#2a1a12", c.tag("tail") * band(c.t("tail") * 6.5, .22) * .85)
        col = mix(col, "#2a1a12", c.tag("leg", "paw") * ss(.34, .16, c.y / S.H) * .8)
        return mix(col, "#17120f", ss(.45, .7, c.tag("nose")))
    return beast("coati", .34, "dog", dict(fat=1.12, legfat=1.35, leg=.80, long=1.22, tail=[(-.62, .84), (-.78, 1.00), (-.86, 1.28), (-.94, 1.56), (-1.08, 1.76)], tailr=[.050, .060, .056, .046, .020], paw=(.050, .032, .078)), .60, head_dog,
                 dict(pitch=16, muzzle=1.22, wide=.86, snout=.70, earh=.42, earw=.72, round_ear=True, eye=.80, nosec=.95, iris="#2a180e"), paint, quadk=dict(claws=1.4))


@animal
def andean_bear():
    def paint(c, S, p, s, H):
        col = mix(solid(c, "#1d1a1b"), "#35302e", ss(-.2, .6, c.noise(12 / H, 3, 2)) * .5)
        hx, hy, hz = np.abs(c.x) / s, (c.y - p[1]) / s, (c.z - p[2]) / s
        h = c.tag(*HD)
        e = np.hypot(hx - .115, hy - .055)
        ring = ss(.095, .115, e) * ss(.175, .150, e) * ss(.12, .2, hz)
        col = mix(col, "#e8cf9a", h * np.clip(ring + c.tag("chin") + c.tag("muzzle") * ss(.36, .44, hz) * .8, 0, 1) * .92)
        col = mix(col, "#e8cf9a", c.tag("neck", "torso") * ss(.55, .85, c.n[:, 2] - .3 * c.n[:, 1]) * ss(.10, .06, np.abs(c.x) / H) * ss(.95, .85, c.y / H) * .85)
        return mix(col, "#17120f", ss(.45, .7, c.tag("nose")))
    return _bear("andean_bear", .84, paint, vox=.0088, fam=dict(fat=1.0, long=.98), head=.46, muzzle=.86, wide=1.02, earw=1.05)


def _macaque(name, H, base, dark, belly, face, sit=True):
    S = Sculpt(name, voxel=.0125 * H, tris=9000, tex=768)
    f = dict(torso=[(-.44, .62, .10, .10, .13), (-.34, .68, .165, .13, .19), (-.10, .74, .185, .14, .22), (.12, .80, .190, .14, .23), (.26, .84, .165, .13, .18), (.35, .87, .11, .10, .12)],
             neck=[(.26, .86, .13, .12, .13), (.34, .93, .11, .10, .10), (.40, .99, .10, .10, .10)],
             fl=[(.150, .78, .24), (.170, .50, .18), (.150, .24, .24), (.150, .07, .24), (.150, .035, .30)], flr=[(.070, .095), (.050, .056), (.036, .038), (.034, .036), (.035, .03)],
             hl=[(.120, .66, -.36), (.160, .42, -.16), (.135, .20, -.38), (.135, .05, -.32), (.135, .03, -.24)], hlr=[(.090, .140), (.060, .072), (.036, .042), (.036, .040), (.036, .03)],
             tail=[(-.45, .68), (-.52, .66), (-.55, .60)], tailr=[.040, .040, .020], paw=(.048, .030, .072), foot="paw")
    o = quad(S, tune(f, H), toes=4, neckk=.12)
    p, s = (0, o[1] + .03 * H, o[2] + .01 * H), .40 * H
    with S.at(p, pitch=8, scale=s):
        S.bone("jaw", "head", (0, -.14, .10))
        S.bone("ear", "head", (.26, .02, .02), mirror=True)
        S.ell("skull", (0, .07, .05), (.31, .30, .32), bone="head", k=.12, tag="head")
        S.ell("ruff", (.20, -.06, .06), (.16, .22, .20), bone="head", k=.12, mirror=True, tag="head")
        S.ell("face", (0, .0, .26), (.190, .225, .13), bone="head", k=.08, tag="face")
        S.tube("brow", [(.02, .115, .370, .05, .035), (.12, .112, .350, .05, .036), (.19, .075, .27, .03, .03)], bone="head", k=.035, mirror=True, tag="face")
        S.ell("muzzle", (0, -.12, .36), (.130, .110, .150), bone="head", k=.07, tag="face")
        S.tube("jaw", [(0, -.21, .20, .13, .06), (0, -.215, .38, .085, .045)], bone="jaw", k=.04, tag="face")
        S.ell("nose", (0, -.045, .475), (.040, .035, .035), bone="head", k=.03, tag="face")
        nostril(S, (.020, -.065, .505), (.012, .012, .014))
        mouth(S, [(0, -.165, .505), (.06, -.168, .47), (.11, -.15, .38)], .009)
        S.eye((.090, .045, .372), .036, look=(.25, .0, 1), iris="#9a5a24", lid=.25)
        ear(S, (.27, .0, .02), (.345, .07, .0), .055, face=(.9, 0, .6), th=.35, round_=True)

    def paint(c):
        col = mix(solid(c, base), dark, ss(.0, .9, c.n[:, 1] + c.noise(14 / H, 3, 2) * .4) * .65)
        col = mix(col, belly, c.belly(.05, -.6) * .8)
        fc = c.tag("face", "ear")
        col = mix(col, face, fc)
        return mix(col, "#7d4a42", c.tag("paw", "toe") * .9)
    S.paint = paint
    S.detail = lambda c: c.furn(120 / H, 13 / H, 2) * .0050 * H * (1 - c.tag("face", "paw", "ear"))
    S.fur = .2
    S.meta = dict(kind="ape", headr=.9 * H, headz=.10 * H)
    return S


@animal
def macaque():
    """Японский макак."""
    return _macaque("macaque", .56, "#a3937e", "#7c6c5a", "#d8cfbf", "#cf6f5e")


@animal
def orangutan():
    H = 1.05
    S = Sculpt("orangutan", voxel=.0092, tris=10500, tex=1024)
    f = dict(torso=[(-.40, .36, .11, .10, .13), (-.30, .44, .195, .15, .20), (-.10, .58, .225, .17, .24), (.10, .72, .235, .17, .24), (.24, .82, .200, .15, .19), (.33, .87, .13, .11, .13)],
             neck=[(.24, .85, .145, .13, .16), (.34, .91, .120, .11, .13), (.40, .95, .10, .10, .10)],
             fl=[(.215, .80, .20), (.300, .50, .180), (.275, .20, .280), (.265, .065, .300), (.265, .035, .35)], flr=[(.090, .110), (.066, .074), (.050, .052), (.044, .044), (.05, .04)],
             hl=[(.140, .42, -.32), (.220, .28, -.10), (.180, .12, -.28), (.180, .045, -.22), (.180, .03, -.14)], hlr=[(.105, .140), (.072, .082), (.046, .052), (.044, .048), (.045, .035)],
             tail=[(-.41, .38), (-.43, .36)], tailr=[.05, .04], paw=(.050, .036, .085), foot="paw")
    o = quad(S, tune(f, H), toes=4, neckk=.10)
    p, s = (0, o[1] + .04 * H, o[2] + .02 * H), .31
    with S.at(p, pitch=6, scale=s):
        S.bone("jaw", "head", (0, -.16, .10))
        S.bone("ear", "head", (.27, .05, .05), mirror=True)
        S.ell("skull", (0, .10, .05), (.29, .31, .32), bone="head", k=.12, tag="head")
        S.ell("disc", (.235, .0, .17), (.165, .270, .062), bone="head", k=.05, mirror=True, tag="face", yaw=28)
        S.ell("face", (0, -.02, .28), (.200, .22, .13), bone="head", k=.08, tag="face")
        S.tube("brow", [(.02, .110, .370, .05, .035), (.12, .108, .350, .05, .036), (.18, .070, .27, .03, .03)], bone="head", k=.04, mirror=True, tag="face")
        S.ell("muzzle", (0, -.17, .37), (.175, .150, .165), bone="head", k=.09, tag="face")
        S.tube("jaw", [(0, -.29, .18, .17, .08), (0, -.305, .40, .115, .055)], bone="jaw", k=.05, tag="face")
        S.tube("beard", [(0, -.32, .30, .11, .07), (0, -.44, .30, .07, .06), (0, -.55, .27, .02, .02)], bone="jaw", k=.05, tag="beard")
        S.ell("nose", (0, -.060, .430), (.060, .035, .035), bone="head", k=.03, tag="face")
        nostril(S, (.026, -.075, .462), (.018, .014, .016))
        mouth(S, [(0, -.235, .535), (.08, -.24, .505), (.15, -.225, .40)], .010)
        S.eye((.085, .045, .375), .032, look=(.25, .0, 1), iris="#4a2814", lid=.3)
        ear(S, (.27, .10, -.02), (.330, .15, -.05), .045, face=(.9, 0, .6), th=.35, round_=True)
    S.disp = lambda c: np.abs(c.noise(26, 3, 3, stretch=(1.6, .35, 1.6))) * .020 * (1 - c.tag("face", "paw", "toe", "ear")) * (.4 + .6 * c.tag("leg", "torso", "beard"))

    def paint(c):
        col = mix(solid(c, "#a4481a"), "#6f2c10", ss(-.2, .5, c.noise(12, 3, 2, stretch=(1, .4, 1))) * .7)
        col = mix(col, "#cf6a24", ss(.2, .9, c.n[:, 1]) * .35)
        return mix(col, "#4a3832", np.clip(c.tag("face") + c.tag("paw", "toe") * .9 + c.tag("ear"), 0, 1))
    S.paint = paint
    S.detail = lambda c: c.furn(95, 9, 2) * .0050 * (1 - c.tag("face", "paw", "toe", "ear")) + c.noise(90, 2, 4) * .0006
    S.fur = .24
    S.meta = dict(kind="ape", headr=.80, headz=.10)
    return S


def _mask(name, H, paint, tail, tailr, **kw):
    return beast(name, H, "dog", dict(fat=kw.pop("fat", 1.32), legfat=kw.pop("legfat", 1.2), leg=kw.pop("leg", .80), long=kw.pop("long", 1.08), tail=tail, tailr=tailr, paw=(.048, .030, .070)), kw.pop("s", .54), head_dog, kw.pop("head"), paint, **kw)


@animal
def raccoon():
    def paint(c, S, hx, hy, hz):
        col = mix(solid(c, "#8c857b"), "#4f4a45", ss(.0, .9, c.n[:, 1] + c.noise(18, 2, 2) * .4) * .7)
        col = mix(col, "#b8b0a2", c.belly(.0, -.7) * .6)
        h = c.tag(*HD)
        col = mix(col, "#ece6da", h * np.clip(c.tag("chin", "cheek") + ss(-.02, -.08, hy) + ss(.10, .14, hy) * ss(.20, .10, hy) * ss(.12, .2, hz), 0, 1) * .9)
        m = ss(.10, .07, np.abs(hy - .045 + .35 * (hx - .1))) * ss(.045, .075, hx) * ss(.08, .16, hz)
        col = mix(col, "#181513", h * np.clip(m + ss(.03, .018, hx) * ss(.0, .05, hy) * .7, 0, 1))
        col = mix(col, "#ece6da", c.tag("ear") * ss(.34, .40, hy) * .9)
        col = mix(col, mix(solid(c, "#a89f92"), "#1e1a18", band(c.t("tail") * 6.2, .24)), c.tag("tail"))
        col = mix(col, "#2a2522", c.tag("paw") * .5)
        return mix(col, "#141110", ss(.45, .7, c.tag("nose")))
    return _mask("raccoon", .32, paint, [(-.60, .78), (-.82, .62), (-1.06, .46), (-1.28, .40), (-1.44, .42)], [.070, .098, .104, .092, .040],
                 head=dict(pitch=10, muzzle=.70, wide=1.14, snout=.78, earh=.62, earw=.95, round_ear=True, eye=1.05, nosec=1.0, iris="#1c110a"))


@animal
def tanuki():
    def paint(c, S, hx, hy, hz):
        col = mix(solid(c, "#a18a68"), "#4c4032", ss(.0, .9, c.n[:, 1] + c.noise(16, 2, 2) * .5) * .75)
        h = c.tag(*HD)
        col = mix(col, "#d9ccb2", h * ss(.03, .10, hy))
        col = mix(col, "#1d1815", h * ss(.13, .09, np.hypot(hx - .150, (hy + .005) * .85)) * ss(.05, .15, hz))
        col = mix(col, "#1d1815", c.tag("leg", "paw") * ss(.62, .44, c.y / S.H) + c.tag("ear") * ss(.33, .40, hy) * .8)
        col = mix(col, "#241d18", c.belly(-.1, -.7) * .8 * (1 - h))
        col = mix(col, "#3a3027", c.tag("tail") * ss(.6, .9, c.t("tail")))
        return mix(col, "#141110", ss(.45, .7, c.tag("nose")))
    return _mask("tanuki", .36, paint, [(-.60, .80), (-.76, .66), (-.92, .50), (-1.06, .42)], [.080, .110, .105, .050], fat=1.42, s=.48,
                 head=dict(pitch=10, muzzle=.72, wide=1.16, snout=.84, earh=.42, earw=.86, round_ear=True, eye=1.0, nosec=1.0, iris="#2a180e"))


@animal
def red_panda():
    def paint(c, S, hx, hy, hz):
        col = mix(solid(c, "#b4501f"), "#8c3610", ss(-.2, .7, c.noise(20, 3, 2)) * .5)
        col = mix(col, "#191210", np.clip(c.belly(.0, -.6) + c.tag("leg", "paw") * ss(.66, .52, c.y / S.H), 0, 1) * .95)
        h = c.tag(*HD)
        col = mix(col, "#f5eee2", h * np.clip(c.tag("chin", "muzzle") + ss(.14, .09, np.hypot(hx - .20, hy + .035)) + ss(.050, .035, np.hypot(hx - .115, hy - .150)), 0, 1))
        col = mix(col, "#9c3d14", h * ss(.045, .025, np.abs(hx - .135 - .30 * np.maximum(0, -hy))) * ss(.02, -.03, hy) * .95)
        col = mix(col, "#f5eee2", c.tag("ear") * ss(-.1, .4, c.n[:, 2]) * .9)
        col = mix(col, mix(solid(c, "#d58a4c"), "#8c3610", band(c.t("tail") * 6.5, .25)), c.tag("tail"))
        return mix(col, "#141110", ss(.45, .7, c.tag("nose")))
    return _mask("red_panda", .32, paint, [(-.60, .80), (-.86, .62), (-1.14, .44), (-1.44, .36), (-1.70, .36)], [.080, .105, .112, .106, .050], s=.50,
                 head=dict(pitch=6, muzzle=.56, wide=1.22, snout=.86, earh=.72, earw=1.20, earang=.05, eye=1.0, nosec=1.05, iris="#1c110a"))


@animal
def wolverine():
    def paint(c, S, hx, hy, hz):
        col = mix(solid(c, "#3b2718"), "#24170f", ss(-.2, .6, c.noise(14, 3, 2)) * .6)
        y, z = c.y / S.H, c.z / S.H
        st = ss(.10, .05, np.abs(y - .74 - .16 * np.cos(z * 2.2) + .1)) * ss(-.62, -.40, z) * ss(.34, .10, z) * c.tag("torso")
        col = mix(col, "#a8814f", st * .85)
        h = c.tag(*HD)
        col = mix(col, "#a08058", h * ss(.10, .16, hy) * ss(.25, .12, hz) * .8)
        return mix(col, "#120e0c", ss(.45, .7, c.tag("nose")))
    return beast("wolverine", .42, "bear", dict(fat=.98, legfat=.92, leg=.86, long=1.08, tail=[(-.72, .74), (-.92, .62), (-1.12, .48), (-1.26, .42)], tailr=[.080, .110, .110, .040], paw=(.085, .048, .125)), .46, head_dog,
                 dict(pitch=14, muzzle=.86, wide=1.10, snout=1.05, earh=.42, earw=.80, round_ear=True, eye=.72, nosec=1.3, iris="#1c110a"), paint, kind="bear", quadk=dict(toes=5, claws=1.3), bump=1.5)


@animal
def tasdevil():
    def paint(c, S, hx, hy, hz):
        col = mix(solid(c, "#1e1a1b"), "#332c2b", ss(-.2, .6, c.noise(22, 3, 2)) * .5)
        z = c.z / S.H
        col = mix(col, "#efe9df", c.tag("neck", "torso") * ss(.05, .03, np.abs(z - .47 + .10 * c.y / S.H)) * ss(.35, -.2, c.n[:, 1]))
        col = mix(col, "#efe9df", c.tag("torso") * ss(.05, .03, np.abs(z + .46)) * ss(.0, .5, c.n[:, 1]) * .9)
        col = mix(col, "#b0776e", np.clip(c.tag("ear") * ss(.0, .5, c.n[:, 2]) + c.tag("muzzle") * ss(.42, .55, hz) * .7, 0, 1))
        return mix(col, "#141010", ss(.45, .7, c.tag("nose")))
    return beast("tasdevil", .29, "dog", dict(fat=1.42, legfat=1.35, leg=.76, long=1.05, tail=[(-.60, .78), (-.86, .60), (-1.14, .46), (-1.36, .42)], tailr=[.060, .056, .044, .014], paw=(.055, .034, .080)), .66, head_dog,
                 dict(pitch=12, muzzle=.72, wide=1.22, snout=1.25, earh=.58, earw=1.0, round_ear=True, eye=.70, nosec=1.35, iris="#1c110a"), paint)


@animal
def wombat():
    def paint(c, S, p, s, H):
        col = mix(solid(c, "#86725c"), "#5c4a3a", ss(-.2, .6, c.noise(14, 3, 2)) * .6)
        col = mix(col, "#a4917a", c.belly(.0, -.7) * .5)
        return mix(col, "#2c2320", c.tag("nose"))
    return small("wombat", .40, dict(fat=1.12, leg=.74, legfat=1.1, tail=[(-.82, .46), (-.88, .42)], tailr=[.05, .03], paw=(.07, .038, .10)), .64,
                 dict(pitch=6, wide=1.08, muzzle=.66, snout=1.30, ears=.72, earpos=(.18, .20, -.02), eart=(.24, .40, -.05), eye=.72, nosec=1.9), paint, bump=1.3, quadk=dict(claws=1.2))


@animal
def dingo():
    S = _fox("dingo", .56, "#c58545", "#a86a30", "#efe3cd", None, "#efe3cd", ear_h=.72, ear_w=.92, eye=.92, fat=1.06, muzzle=.96, wide=1.06, tail=.60, iris="#a8682a")
    return S


@animal
def hyena():
    def paint(c, S, hx, hy, hz):
        col = mix(solid(c, "#b59b73"), "#8e7550", ss(.0, .9, c.n[:, 1]) * .5)
        d, _, ID, _ = c.spots("a", lambda P: .075 * S.H * 1.25, 2, warp=.02, wf=10)
        h = c.tag(*HD)
        col = mix(col, "#352a20", ss(.36, .26, d) * (ID > .22) * .85 * (1 - h) * (1 - c.tag("tail")) * (1 - c.belly(-.2, -.8)))
        col = mix(col, "#2c2420", np.clip(c.tag("muzzle") * ss(.40, .55, hz) + c.tag("tail") * ss(.4, .6, c.t("tail")) + c.tag("paw") * .5, 0, 1) * .85)
        return mix(col, "#141010", ss(.45, .7, c.tag("nose")))
    return beast("hyena", .82, "dog", dict(fat=1.16, legfat=1.22, long=.95, torso=[(-.50, .70, .060, .05, .07), (-.40, .72, .125, .10, .17), (-.16, .76, .140, .10, .20), (.10, .82, .152, .12, .25), (.31, .86, .140, .13, .27), (.45, .85, .100, .10, .18)],
                                           neck=[(.34, .92, .115, .12, .17), (.48, 1.04, .098, .10, .13), (.60, 1.12, .086, .085, .09)], tail=[(-.50, .74), (-.60, .62), (-.66, .46), (-.67, .34)], tailr=[.030, .036, .042, .012]), .46, head_dog,
                 dict(pitch=12, muzzle=.84, wide=1.10, snout=1.18, earh=.82, earw=1.08, round_ear=True, eye=.86, nosec=1.2, iris="#4a2c16"), paint, tris=9000, tex=1024)


@animal
def warthog():
    H = .74
    S = Sculpt("warthog", voxel=.0092, tris=9500, tex=1024)
    o = quad(S, tune("pig", H, fat=.92, leg=1.06, legfat=.92, tail=[(-.58, .78), (-.62, .98), (-.64, 1.16), (-.66, 1.28)], tailr=[.018, .012, .012, .030]))
    p, s = (0, o[1] + .02 * H, o[2]), .56 * H
    head_long(S, p, s, pitch=38, wide=1.28, deep=1.05, nosew=1.35, nosed=.92, eye=.78, earb=(.13, .13, .0), eart=(.24, .36, -.08), earw=.060, eyep=(.150, .135, .20), noser=1.6, pupil="round")
    with S.at(p, pitch=38, scale=s):
        for side in (1,):
            S.ell("wart", (.170, -.02, .34), (.050, .055, .055), bone="head", k=.03, mirror=True, tag="muzzle")
            S.ell("wart", (.130, .02, .58), (.040, .045, .040), bone="head", k=.025, mirror=True, tag="muzzle")
        S.tube("tusk", [(.095, -.07, .74, .028, .030), (.205, -.02, .80, .025, .027), (.255, .14, .78, .018, .019), (.215, .26, .72, .005, .005)], bone="head", k=.008, mirror=True, tag="tusk")
    S.tube("mane", [(0, 1.0 * H * .94, -.10 * H, .012 * H, .03 * H), (0, 1.0 * H * .98, .20 * H, .018 * H, .07 * H), (0, .98 * H * .96, .44 * H, .018 * H, .085 * H), (0, .92 * H, .60 * H, .012 * H, .05 * H)], bone=["spine", "chest", "neck1", "neck2"], k=.02 * H, tag="mane")
    S.disp = lambda c: c.tag("mane") * np.abs(c.noise(44, 2, 3, stretch=(1, .3, 1))) * .022

    def paint(c):
        col = mix(solid(c, "#7e6a58"), "#5a4a3e", ss(-.3, .5, c.noise(9, 3, 2)))
        col = mix(col, "#9a846c", c.belly(.0, -.7) * .4)
        col = mix(col, "#7a4a2a", c.tag("mane") * .85)
        col = mix(col, "#efe6cf", c.tag("tusk"))
        col = mix(col, "#2a211c", np.clip(c.tag("hoof") + c.tag("tail") * ss(.8, .95, c.t("tail")), 0, 1))
        return mix(col, "#5a423c", c.tag("nose") * .8)
    S.paint = paint
    S.detail = lambda c: c.furn(70, 8, 2) * .0018 + c.noise(40, 3, 4) * .0022
    S.fur = .06
    S.meta = dict(kind="hoof", headr=.62, headz=.14)
    return S


@animal
def okapi():
    H = 1.52
    S = ungulate("okapi", H, "deer", None, s=.32, tris=9500, mods=dict(fat=1.12, legfat=1.12, leg=1.0, neck=1.12), head=dict(pitch=34, wide=1.0, deep=.96, eart=(.40, .22, -.06), earw=.105))
    with S.at(S.p, pitch=34, scale=S.s):
        horn(S, [(.055, .13, .10, .032, .034), (.060, .24, .04, .028, .028), (.062, .33, -.02, .022, .022)], k=.02)

    def paint(c):
        y, z = c.y / H, c.z / H
        col = mix(solid(c, "#5a2f1c"), "#3d1d12", ss(-.2, .6, c.noise(4, 3, 2)) * .6)
        leg = c.tag("leg")
        st = band(y * 15 + z * 4.0 + c.noise(5, 2, 3) * .5, .24)
        zone = np.clip(leg * ss(.92, .80, y) * np.where(z < 0, 1, ss(.62, .54, y)), 0, 1) + c.tag("torso") * ss(-.30, -.40, z) * ss(.95, .85, y)
        zone = np.clip(zone, 0, 1) * ss(.30, .36, y)
        col = mix(col, "#f2ebdd", zone * st)
        col = mix(col, "#efe7d8", leg * ss(.34, .30, y))
        col = mix(col, "#2c1712", leg * ss(.035, .02, np.abs(y - .20)) * .8)
        h = c.tag(*HD)
        col = mix(col, "#cfc3b0", h * .8)
        col = mix(col, "#2a1a15", c.tag("muzzle") * ss(.70, .85, (c.z - S.p[2]) / S.s) * .85 + c.tag("ear") * .5)
        return mix(col, "#1f1814", np.clip(c.tag("hoof") + ss(.4, .7, c.tag("nose")), 0, 1))
    S.paint = paint
    return S


@animal
def sika():
    H = .92
    S = ungulate("sika", H, "deer", None, s=.34, tris=9000, mods=dict(fat=1.05), head=dict(pitch=32, eart=(.40, .20, -.08), earw=.085, noser=1.1, eye=1.15))
    with S.at(S.p, pitch=32, scale=S.s):
        antler_red(S, sc=.72, tines=((.10, .42), (.46, .40), (.80, .34)), r=1.5)
    base = deer_paint(S, "#a8622f", "#7e4520", "#efe3cd", "#8c5a34", rump="#f6f0e4", muzzle="#c0a383")

    def paint(c):
        col = base(c)
        d, _, ID, _ = c.spots("s", lambda P: .072, 5, warp=.01, wf=9)
        return mix(col, "#f7efe0", ss(.27, .19, d) * (ID > .18) * c.tag("torso") * ss(.62, .72, c.y / H) * .95)
    S.paint = paint
    return S


@animal
def unicorn():
    H = 1.5
    S = ungulate("unicorn", H, "horse", None, s=.36, tris=11000, tex=1024, mods=dict(fat=.96, leg=1.04, tail=[(-.56, .90), (-.66, .84), (-.74, .56), (-.76, .24), (-.72, .10)], tailr=[.032, .062, .085, .075, .020]),
                 head=dict(pitch=36, eart=(.17, .36, -.02), earw=.055, eye=1.15, iris="#3a4a7a", pupil="big"))
    with S.at(S.p, pitch=36, scale=S.s):
        S.tube("horn", [(0, .150, .32, .034, .034), (0, .52, .50, .024, .024), (0, .98, .70, .004, .004)], bone="head", k=.01, tag="spire")
        S.tube("lock", [(0, .20, .02, .06, .05), (.02, .17, .22, .06, .035), (.03, .06, .40, .02, .014)], bone="head", k=.03, tag="mane")
    n = S.p
    S.tube("mane", [(0, 1.30 * H, .56 * H, .030 * H, .05 * H), (.02 * H, 1.22 * H, .47 * H, .040 * H, .10 * H), (.03 * H, 1.08 * H, .38 * H, .042 * H, .12 * H), (.02 * H, .98 * H, .28 * H, .030 * H, .07 * H)], bone=["head", "neck2", "neck1", "chest"], k=.03 * H, tag="mane")
    S.disp = lambda c: np.clip(c.tag("mane") + c.tag("tail"), 0, 1) * np.abs(c.noise(16, 3, 3, stretch=(1, .25, 1))) * .030

    def paint(c):
        col = mix(solid(c, "#f4f2f4"), "#d7d6e2", ss(-.2, .6, c.noise(4, 3, 2)) * .5)
        col = mix(col, mix(solid(c, "#fbf8f0"), "#c9c4dc", ss(-.2, .5, c.noise(20, 3, 2, stretch=(1, .2, 1)))), np.clip(c.tag("mane") + c.tag("tail"), 0, 1))
        col = mix(col, mix(solid(c, "#f3dfa8"), "#c9a250", ss(-.2, .5, np.sin(c.s("spire") * 150))), c.tag("spire"))
        col = mix(col, "#d9b8b4", c.tag("nose", "muzzle") * ss(.78, .9, (c.z - n[2]) / S.s) * .6)
        return mix(col, "#cfa95a", c.tag("hoof"))
    S.paint = paint
    S.detail = lambda c: c.furn(130, 14, 2) * .0014 + c.tag("spire") * np.sin(c.s("spire") * 150) * .0020
    return S


@animal
def nightwolf():
    """Шестилапый ночной хищник светящегося леса."""
    H = 1.0
    S = Sculpt("nightwolf", voxel=.0092, tris=11000, tex=1024)
    f = tune("dog", H, fat=.96, legfat=1.05, long=1.10, tail=[(-.60, .86), (-.86, .78), (-1.14, .62), (-1.44, .52), (-1.70, .56)], tailr=[.040, .032, .026, .020, .008])
    f["extra"] = [("mleg", [(.098, .72, .12), (.118, .48, .02), (.102, .24, .07), (.102, .065, .06), (.102, .035, .12)], [(.046, .085), (.038, .052), (.025, .028), (.025, .027), (.026, .024)], 1.0)]
    o = quad(S, f, claws=1.4)
    p, s = (0, o[1] + .02, o[2] - .01), .44
    head_dog(S, p, s, pitch=12, iris="#8ff0ff", muzzle=.92, wide=1.12, snout=1.15, earh=1.05, earw=.55, earang=.10, eye=1.15, nosec=.8)
    for i in range(7):
        z = .50 - i * .15
        y = [1.10, .98, .955, .925, .915, .915, .92][i]
        S.tube("crest", [(0, y, z, .010, .022), (0, y + .07, z - .07, .004, .007)], bone="neck1" if i == 0 else "chest" if i < 3 else "spine" if i < 5 else "hips", k=.012, tag="crest", sub=4)

    def paint(c):
        n = c.noise(6, 3, 2)
        col = mix(solid(c, "#16202e"), "#0c1119", ss(-.3, .4, n))
        d, _, ID, _ = c.spots("g", lambda P: .070, 3, warp=.02, wf=9)
        col = mix(col, "#41e6ee", ss(.17, .09, d) * (ID > .45) * ss(-.3, .2, c.n[:, 1] + .4) * .95)
        st = ss(.75, .95, np.sin(c.z * 26 + n * 5)) * ss(.2, -.3, np.abs(c.n[:, 1]) - .3)
        col = mix(col, "#2a5fae", st * .55)
        return mix(col, "#6ff6ff", c.tag("crest") * .8)
    S.paint = paint
    S.detail = lambda c: c.noise(60, 3, 4) * .0014
    S.meta = dict(kind="dog", headr=.75, headz=.12)
    return S


@animal
def cat():
    """Полосатая городская кошка."""
    def paint(c, S, hx, hy, hz):
        H = S.H
        col = mix(solid(c, "#9a8468"), "#7c684f", ss(.1, .9, c.n[:, 1]) * .5)
        w = c.noise(3 / H, 2, 1) * .5
        h = c.tag(*HD)
        st = band(c.z / H * 5.6 + w, .15) * ss(-.7, .1, c.n[:, 1] + .3) * (1 - h)
        st = np.maximum(st * c.tag("torso", "neck"), band(c.y / H * 7 + w, .16) * c.tag("leg"))
        st = np.maximum(st, band(c.t("tail") * 7, .2) * c.tag("tail"))
        st = np.maximum(st, h * band(hx * 7 + .5, .14) * ss(.12, .18, hy) * .8)
        col = mix(col, "#2e2620", st * .85)
        col = mix(col, "#e9dcc6", c.belly(-.1, -.7) * .7)
        col = face_cat(c, col, S, S.p, S.s, 8)
        return col
    return beast("cat", .27, "cat", dict(fat=1.0, leg=.98, tail=[(-.56, .83), (-.72, .92), (-.84, 1.12), (-.90, 1.36), (-.98, 1.52)], tailr=[.050, .046, .044, .042, .024]), .44, head_cat,
                 dict(pitch=8, muzzle=.80, wide=1.02, earpoint=True, earh=.92, earw=1.05, eye=1.35, iris="#a8b43a", pupil="slit"), paint, kind="cat")


@animal
def pallas_cat():
    """Манул."""
    def paint(c, S, hx, hy, hz):
        H = S.H
        col = mix(solid(c, "#a79a84"), "#6f6456", ss(.0, .9, c.n[:, 1] + c.noise(14, 3, 2) * .5) * .65)
        h = c.tag(*HD)
        col = mix(col, "#2c2622", c.tag("tail") * band(c.t("tail") * 5.5 + .2, .18) * .8 + band(c.z / H * 4.5, .08) * c.tag("torso") * ss(-.25, -.45, c.z / H) * .5)
        col = mix(col, "#2c2622", h * ss(.022, .012, np.abs(hy + .03 + .35 * (hx - .2)) ) * ss(.16, .20, hx) * .8)
        d, _, ID, _ = c.spots("f", lambda P: .020, 2)
        col = mix(col, "#2c2622", h * ss(.32, .22, d) * ss(.14, .20, hy) * .8)
        col = mix(col, "#e9e2d4", c.belly(.0, -.7) * .6)
        return face_cat(c, col, S, S.p, S.s, 8)
    return beast("pallas_cat", .29, "cat", dict(fat=1.42, legfat=1.35, leg=.74, tail=[(-.56, .78), (-.72, .56), (-.86, .34), (-1.04, .24), (-1.20, .26)], tailr=[.075, .085, .085, .080, .045]), .56, head_cat,
                 dict(pitch=6, muzzle=.72, wide=1.26, earpoint=False, earh=.60, earw=.72, eye=1.18, iris="#b8b04a", pupil="round"), paint, kind="cat", bump=2.0, fur=.24)


@animal
def rat():
    def paint(c, S, p, s, H):
        col = mix(solid(c, "#6f6154"), "#463b33", ss(.0, .9, c.n[:, 1]) * .6)
        col = mix(col, "#b8aa98", c.belly(.0, -.6))
        return mix(col, "#c08a80", np.clip(c.tag("nose") + c.tag("tail") + c.tag("ear") * .8 + c.tag("paw", "toe"), 0, 1))
    return small("rat", .095, dict(fat=.92, leg=.72, legfat=.62, long=1.10, tail=[(-.88, .44), (-1.30, .20), (-1.80, .10), (-2.30, .08), (-2.70, .10)], tailr=[.050, .036, .028, .020, .010]), .74,
                 dict(pitch=10, wide=.86, muzzle=1.08, snout=.78, ears=1.0, earpos=(.15, .16, -.04), eart=(.28, .38, -.06), eye=1.25), paint, tris=5500)


def _hare(name, base, dark, belly, eartip, tail):
    def ext(S, p, s, H):
        with S.at(p, pitch=10, scale=s):
            ear(S, (.10, .20, -.06), (.17, .98, -.24), .085, face=(.5, 0, 1), th=.26)
        S.ell("scut", (0, .62 * H, -.70 * H), (.09 * H, .10 * H, .09 * H), bone="tail1", k=.04 * H, tag="scut")

    def paint(c, S, p, s, H):
        col = mix(solid(c, base), dark, ss(.0, .9, c.n[:, 1] + c.noise(24, 3, 2) * .4) * .6)
        col = mix(col, belly, c.belly(.0, -.6))
        hy = (c.y - p[1]) / s
        col = mix(col, eartip, c.tag("ear") * ss(.74, .86, hy))
        col = mix(col, tail, c.tag("scut"))
        return mix(col, "#5a4038", c.tag("nose"))
    f = dict(torso=[(-.64, .50, .10, .10, .12), (-.52, .60, .20, .20, .26), (-.20, .68, .21, .20, .27), (.14, .66, .18, .17, .25), (.38, .66, .145, .15, .20), (.50, .68, .10, .11, .13)],
             neck=[(.38, .72, .12, .13, .15), (.48, .86, .10, .11, .11), (.54, .98, .095, .095, .095)],
             fl=[(.10, .56, .36), (.11, .40, .30), (.09, .20, .38), (.09, .06, .37), (.09, .03, .44)], flr=[(.055, .08), (.040, .05), (.030, .032), (.030, .030), (.03, .025)],
             hl=[(.13, .56, -.40), (.20, .36, -.12), (.15, .16, -.52), (.15, .05, -.44), (.15, .03, -.22)], hlr=[(.10, .19), (.075, .10), (.034, .042), (.036, .040), (.036, .03)],
             tail=[(-.64, .58), (-.72, .62)], tailr=[.05, .04], paw=(.040, .026, .10))
    return small(name, .34, f, .62, dict(pitch=10, wide=.90, muzzle=.72, snout=.95, ears=0, eye=1.25, eyep=(.185, .10, .24)), paint, extra=ext, tris=8000)


@animal
def hare():
    return _hare("hare", "#a5835a", "#5f4a34", "#f0e8da", "#1a1512", "#f4efe6")


@animal
def hare_white():
    return _hare("hare_white", "#f3f1ec", "#dfdcd6", "#ffffff", "#1a1512", "#ffffff")


@animal
def otter():
    def paint(c, S, hx, hy, hz):
        col = mix(solid(c, "#6b4c34"), "#4a3222", ss(.0, .9, c.n[:, 1] + c.noise(20, 2, 2) * .3) * .6)
        col = mix(col, "#cbb497", np.clip(c.belly(.05, -.6) + c.tag("chin") + c.tag("cheek", "muzzle") * ss(.0, -.1, hy), 0, 1) * .85)
        return mix(col, "#1c1512", ss(.45, .7, c.tag("nose")))
    return beast("otter", .27, "dog", dict(fat=1.42, legfat=1.35, leg=.62, long=1.46, tail=[(-.80, .56), (-1.10, .40), (-1.46, .24), (-1.80, .14), (-2.10, .10)], tailr=[.105, .085, .062, .042, .014], paw=(.075, .030, .105)), .66, head_dog,
                 dict(pitch=8, muzzle=.52, wide=1.16, snout=1.25, earh=.26, earw=.50, round_ear=True, eye=.82, nosec=1.35, iris="#1c110a"), paint, kind="small", bump=.7)


@animal
def sea_otter():
    """Калан лежит на спине и держит ежа на животе."""
    L = 1.25
    S = Sculpt("sea_otter", voxel=.0064, tris=9500, tex=1024)
    S.size = .5
    S.bone("root", None, (0, .10, 0))
    S.bone("spine", "root", (0, .11, .10))
    S.bone("chest", "spine", (0, .13, .24))
    S.bone("neck1", "chest", (0, .15, .40))
    S.bone("neck2", "neck1", (0, .18, .47))
    S.bone("head", "neck2", (0, .22, .52))
    S.bone("hips", "root", (0, .10, -.18))
    S.bone("tail1", "hips", (0, .08, -.34))
    S.bone("tail2", "tail1", (0, .07, -.48))
    S.bone("fleg1", "chest", (.105, .17, .30), mirror=True)
    S.bone("fleg2", "fleg1", (.125, .245, .22), mirror=True)
    S.bone("hleg1", "hips", (.080, .11, -.26), mirror=True)
    S.bone("hleg2", "hleg1", (.100, .15, -.40), mirror=True)
    S.tube("torso", [(0, .085, -.36, .060, .050, .050), (0, .095, -.22, .120, .090, .090), (0, .105, .0, .140, .105, .105), (0, .125, .22, .130, .105, .110), (0, .150, .38, .095, .085, .095), (0, .200, .49, .080, .078, .080)], bone=["hips", "hips", "root", "chest", "neck1", "neck2"], k=.03, tag="torso", sub=30)
    S.tube("tail", [(0, .082, -.34, .050, .034), (0, .070, -.48, .044, .026), (0, .060, -.64, .020, .014)], bone=["tail1", "tail2", "tail2"], k=.03, tag="tail")
    S.tube("arm", [(.105, .165, .30, .040, .040), (.128, .238, .23, .032, .032), (.070, .262, .245, .026, .026), (.032, .262, .262, .024, .024)], bone=["fleg1", "fleg2", "fleg2", "fleg2"], k=.02, mirror=True, tag="leg")
    S.tube("flip", [(.075, .110, -.28, .042, .040), (.098, .150, -.40, .046, .026), (.112, .185, -.52, .058, .014), (.116, .200, -.60, .030, .008)], bone=["hleg1", "hleg2", "hleg2", "hleg2"], k=.03, mirror=True, tag="flip")
    S.ell("urchin", (0, .300, .262), (.040, .034, .040), bone="chest", k=.002, tag="urchin")
    rg = np.random.default_rng(3)
    for i in range(46):
        a, b = rg.uniform(0, 6.283), rg.uniform(-.15, 1.4)
        d = np.array([np.cos(a) * np.cos(b), np.sin(b), np.sin(a) * np.cos(b)])
        q = np.array([0, .300, .262]) + d * .036
        S.tube("urchin", [(*q, .0042, .0042), (*(q + d * .045), .0014, .0014)], bone="chest", k=.001, tag="urchin", sub=2)
    p, s = (0, .245, .525), .205
    head_dog(S, p, s, pitch=-14, iris="#1c110a", muzzle=.44, wide=1.28, snout=1.45, earh=.22, earw=.42, round_ear=True, eye=.95, nosec=1.7, eary=-.10)

    def paint(c):
        hy, hz = (c.y - p[1]) / s, (c.z - p[2]) / s
        col = mix(solid(c, "#5d3f2a"), "#3a2619", ss(-.3, .5, c.noise(12, 3, 2)) * .6)
        h = c.tag(*HD)
        col = mix(col, "#d9c7ab", np.clip(h + c.tag("torso") * ss(.36, .48, c.z), 0, 1) * .92)
        col = mix(col, "#2f211a", np.clip(c.tag("flip") + c.tag("leg") * ss(.10, .05, np.abs(c.x)), 0, 1) * .8)
        col = mix(col, "#3d1f4c", c.tag("urchin"))
        return mix(col, "#17120f", ss(.45, .7, c.tag("nose")))
    S.paint = paint
    S.detail = lambda c: c.furn(200, 20, 2) * .0018 * (1 - c.tag("urchin"))
    S.fur = .18
    S.meta = dict(kind="stand", headr=.42, headz=.04)
    return S


@animal
def sea_lion():
    """Морской лев: опирается на передние ласты."""
    S = Sculpt("sea_lion", voxel=.0092, tris=9500, tex=1024)
    S.size = .8
    B = [("root", None, (0, .22, -.10)), ("spine", "root", (0, .27, .0)), ("chest", "spine", (0, .42, .24)), ("neck1", "chest", (0, .62, .34)), ("neck2", "neck1", (0, .80, .38)), ("head", "neck2", (0, .93, .41)), ("hips", "root", (0, .17, -.34)), ("tail1", "hips", (0, .10, -.58)), ("tail2", "tail1", (0, .06, -.72))]
    for b in B:
        S.bone(*b)
    S.bone("fleg1", "chest", (.17, .34, .26), mirror=True)
    S.bone("fleg2", "fleg1", (.29, .07, .30), mirror=True)
    S.tube("torso", [(0, .065, -.74, .045, .035, .035), (0, .105, -.56, .115, .080, .080), (0, .180, -.32, .200, .150, .150), (0, .270, -.02, .235, .190, .200), (0, .430, .22, .215, .180, .200), (0, .640, .335, .150, .130, .140), (0, .820, .385, .100, .095, .095), (0, .925, .415, .085, .085, .085)], bone=["tail2", "tail1", "hips", "root", "chest", "neck1", "neck2", "head"], k=.03, tag="torso", sub=36)
    S.tube("flip", [(.165, .33, .25, .060, .090), (.250, .16, .28, .042, .085), (.310, .045, .33, .024, .085), (.400, .022, .29, .014, .080), (.490, .014, .20, .008, .040)], bone=["fleg1", "fleg1", "fleg2", "fleg2", "fleg2"], k=.05, mirror=True, tag="flip", ref=(0, 1, 0))
    S.tube("flip", [(.030, .055, -.72, .040, .028), (.085, .035, -.84, .055, .016), (.140, .020, -.96, .056, .010), (.160, .014, -1.04, .022, .007)], bone="tail2", k=.03, mirror=True, tag="flip")
    p, s = (0, .955, .425), .30
    head_dog(S, p, s, pitch=4, iris="#1c110a", muzzle=.82, wide=.92, snout=1.05, earh=.10, earw=.22, eye=1.25, nosec=1.2, stop=.9)
    S.tube("earf", [(.076, .985, .425, .010, .012), (.092, .965, .400, .006, .008), (.098, .945, .385, .002, .003)], bone="head", k=.008, mirror=True, tag="earf")

    def paint(c):
        col = mix(solid(c, "#6e5038"), "#4a3423", ss(-.3, .5, c.noise(5, 3, 2)))
        col = mix(col, "#9a7a58", c.belly(.1, -.6) * .5)
        col = mix(col, "#2c211b", c.tag("flip") * .85)
        return mix(col, "#17120f", c.tag("nose"))
    S.paint = paint
    S.detail = lambda c: c.furn(110, 10, 2) * .0014
    S.fur = .05
    S.meta = dict(kind="seal", headr=.7, headz=.10)
    return S


@animal
def nerpa():
    def paint(c, S, p, s, L):
        col = mix(solid(c, "#6f7376"), "#4c4f52", ss(.0, .9, c.n[:, 1]) * .7)
        col = mix(col, "#b9b8b0", c.belly(.1, -.6) * .85)
        col = mix(col, "#3c3f42", c.tag("flip") * .5)
        return mix(col, "#1c1716", c.tag("nose"))
    return pinniped("nerpa", 1.3, paint, fat=1.10, whisk=0, eye=1.45, up=.78)


@animal
def manatee():
    q = 3.0
    S = Sculpt("manatee", voxel=.0062 * q, tris=8500, tex=1024)
    S.size = q
    m = lambda *v: tuple(a * q for a in v)
    from zoo_marine import sw_bones, hfin
    sw_bones(S, q, (-.10, -.22, -.33, -.43), .26)
    S.bone("jaw", "head", m(0, -.06, .33))
    S.bone("pec", "root", m(.095, -.06, .17), mirror=True)
    S.bone("fluke", "s4", m(0, 0, -.36))
    S.tube("body", [m(0, .0, -.40, .050, .022, .022), m(0, .0, -.30, .085, .055, .055), m(0, .005, -.14, .140, .115, .115), m(0, .005, .04, .160, .135, .135), m(0, .0, .20, .125, .110, .110), m(0, -.010, .30, .085, .078, .080), m(0, -.025, .36, .070, .060, .066)], bone=["s4", "s3", "s2", "s1", "root", "head", "head"], k=.02 * q, tag="body", cap=.7, sub=34)
    S.ell("muzzle", m(0, -.052, .395), m(.058, .044, .040), bone="head", k=.03 * q, tag="muzzle")
    S.tube("fluke", [m(0, .0, -.36, .070, .020), m(0, .0, -.45, .115, .014), m(0, .0, -.54, .110, .010), m(0, .0, -.595, .045, .007)], bone=["s4", "fluke", "fluke", "fluke"], k=.02 * q, tag="fluke")
    S.tube("pecf", [m(.095, -.065, .175, .032, .020), m(.150, -.115, .165, .032, .014), m(.185, -.170, .140, .030, .011), m(.190, -.205, .120, .014, .008)], bone="pec", k=.014 * q, mirror=True, tag="pec", ref=(0, 0, 1))
    S.cut_tube("mouth", [m(0, -.080, .425, .004, .004), m(.030, -.078, .405, .004, .004), m(.050, -.066, .37, .004, .004)], bone="head", k=.004 * q, mirror=True, sub=8)
    nostril(S, m(.016, -.022, .428), m(.006, .005, .006))
    S.eye(m(.066, .008, .335), .0075 * q, look=(1, .1, .4), iris="#1c1410", pupil="big", seat=.5)

    def paint(c):
        col = mix(solid(c, "#8b8a80"), "#66675f", ss(-.3, .4, c.noise(3, 4, 2)))
        col = mix(col, "#6f7f55", ss(.1, .6, c.noise(2.2, 3, 7)) * ss(.0, .8, c.n[:, 1]) * .45)
        return mix(col, "#a09e92", c.belly(.0, -.8) * .4)
    S.paint = paint
    S.detail = lambda c: c.noise(12, 4, 5) * .010 - ss(.4, .9, np.abs(np.sin(c.z / q * 90))) * .003 * c.tag("body")
    S.meta = dict(kind="whale", headr=.24 * q, headz=.10 * q)
    return S


@animal
def tenrec():
    """Полосатый тенрек."""
    S = Sculpt("tenrec", voxel=.0028, tris=8000, tex=768)
    H = .14
    f = dict(torso=[(-.66, .42, .20, .18, .18), (-.46, .52, .40, .36, .28), (-.08, .56, .48, .42, .32), (.30, .52, .42, .36, .28), (.54, .46, .30, .26, .20)],
             neck=[(.44, .46, .28, .24, .20), (.62, .42, .21, .19, .17), (.74, .40, .17, .16, .15)], legfat=.72, leg=.72, tail=[(-.66, .36), (-.72, .32)], tailr=[.04, .02])
    o = quad(S, tune("rodent", H, **f), neckk=.2)
    p, s = (0, o[1], o[2]), .078
    head_rodent(S, p, s, pitch=10, wide=.80, muzzle=1.42, snout=.55, ears=.55, eye=1.0, nosec=1.0, lid=None)
    rg = np.random.default_rng(6)
    n = 0
    while n < 240:
        a, t = rg.uniform(-1.35, 1.35), rg.uniform(-.62, .74)
        w = 1 - .5 * max(0, abs(t + .05) - .32) / .5
        r = np.array([np.sin(a) * .45 * w, np.cos(a) * .40 * w + .54])
        b = np.array([r[0] * H, max(.30, r[1]) * H - .015 * H, t * H])
        d = np.array([np.sin(a) * .8, np.cos(a) * .9 + .2, -.55 + rg.uniform(-.25, .25)])
        d /= np.linalg.norm(d)
        L = rg.uniform(.22, .36) * H * (1.25 if t > .45 else 1)
        S.tube("quill", [(*b, .0024, .0024), (*(b + d * L), .0007, .0007)], bone="chest" if t > .1 else "root", k=.0012, tag="quill", sub=2)
        n += 1

    def paint(c):
        x = np.abs(c.x) / H
        st = np.clip(ss(.085, .055, x) + ss(.05, .03, np.abs(x - .30)), 0, 1)
        col = mix(solid(c, "#1f1917"), "#e8c548", st * ss(-.4, .1, c.n[:, 1] + c.tag("quill")))
        col = mix(col, "#a86a3a", c.belly(-.05, -.6))
        return mix(col, "#c98f84", c.tag("nose"))
    S.paint = paint
    S.fur = .12
    S.meta = dict(kind="small", headr=.20, headz=.03)
    return S


@animal
def glyptodon():
    """Глиптодон — броненосец размером с машину."""
    H = 1.45
    S = Sculpt("glyptodon", voxel=.0175, tris=11000, tex=1024)
    f = tune("bear", H, fat=.86, leg=.72, legfat=1.05, foot="col", pad=(.095, .050, .100), tail=[(-.62, .52), (-.88, .36), (-1.14, .24), (-1.42, .20)], tailr=[.14, .115, .095, .070],
             neck=[(.40, .60, .15, .14, .17), (.56, .56, .13, .12, .14), (.70, .52, .12, .11, .12)])
    o = quad(S, f, toes=4, neckk=.14, tailk=1.2)
    S.tube("dome", [(0, .52 * H, -.66 * H, .30 * H, .24 * H, .10 * H), (0, .58 * H, -.44 * H, .43 * H, .42 * H, .18 * H), (0, .60 * H, -.10 * H, .47 * H, .50 * H, .20 * H), (0, .58 * H, .22 * H, .42 * H, .42 * H, .18 * H), (0, .55 * H, .46 * H, .27 * H, .22 * H, .08 * H)], bone="spine", k=.02, tag="dome", cap=.5)
    p, s = (0, o[1] + .02 * H, o[2]), .40 * H
    with S.at(p, pitch=20, scale=s):
        S.bone("jaw", "head", (0, -.14, .12))
        S.bone("ear", "head", (.22, .15, .0), mirror=True)
        S.ell("skull", (0, .04, .10), (.26, .27, .32), bone="head", k=.10, tag="head")
        S.ell("cap", (0, .22, .06), (.22, .10, .26), bone="head", k=.03, tag="dome2")
        S.tube("muzzle", [(0, -.04, .30, .19, .19), (0, -.10, .52, .155, .155)], bone="head", k=.08, tag="muzzle", cap=.6)
        S.tube("jaw", [(0, -.22, .16, .15, .09), (0, -.25, .46, .10, .07)], bone="jaw", k=.04, tag="chin")
        nostril(S, (.065, -.04, .60), (.028, .024, .03))
        mouth(S, [(0, -.20, .60), (.10, -.20, .50), (.17, -.17, .30)], .012)
        S.eye((.215, .06, .28), .036, look=(.85, .05, .5), iris="#2a1a10", pupil="big", lid=.3)
        ear(S, (.22, .15, .0), (.30, .27, -.03), .055, face=(.7, 0, .7), th=.35, round_=True)

    def cells(c):
        return c.spots("os", lambda P: .092 * H * .62, 5)

    def paint(c):
        d, d2, ID, _ = cells(c)
        sh = mix(solid(c, "#8d7752"), "#b69e72", ss(.45, .15, d))
        sh = mix(sh, "#4c3d2a", ss(.12, .02, d2 - d) * .85)
        col = mix(solid(c, "#6f5a44"), "#4d3d2e", ss(-.2, .5, c.noise(7, 3, 2)))
        a = np.clip(c.tag("dome", "dome2") + c.tag("tail") * .8, 0, 1)
        col = mix(col, sh, a)
        return mix(col, "#2f2620", c.tag("hoof"))
    S.paint = paint

    def det(c):
        d, d2, _, _ = cells(c)
        a = np.clip(c.tag("dome", "dome2") + c.tag("tail") * .8, 0, 1)
        return -a * ss(.12, .0, d2 - d) * .012 + (1 - a) * c.furn(60, 7, 2) * .004
    S.detail = det
    S.meta = dict(kind="elephant", headr=.9, headz=.12)
    return S
