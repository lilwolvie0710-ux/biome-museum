"""Псовые, медведи, куньи и другие хищники."""
import numpy as np
from core import Sculpt, mix, ss, hexc, solid
from quad import tune, quad, ear, horn, mouth, nostril
from registry import animal

HEAD = ("head", "muzzle", "chin", "cheek", "ear", "lid", "nose", "ruff")


def head_dog(S, o, s, pitch=12, iris="#a9762a", muzzle=1.0, wide=1.0, earh=1.0, earw=1.0, eye=1.0, snout=1.0, earang=.0, round_ear=False, eary=0.0, nosec=1.0, stop=1.0):
    with S.at(o, pitch=pitch, scale=s):
        w, m = wide, muzzle
        S.bone("jaw", "head", (0, -.12, .12))
        S.bone("ear", "head", (.15 * w, .20, -.02), mirror=True)
        S.ell("skull", (0, .015, .07), (.225 * w, .215, .30), bone="head", k=.12, tag="head")
        S.tube("muzzle", [(0, -.03, .24, .150 * w, .135 * stop, .14), (0, -.065, .28 + .24 * m, .088 * w * snout, .080, .085), (0, -.075, .28 + .50 * m, .070 * w * snout, .062, .066)], bone="head", k=.09, tag="muzzle", cap=.8)
        S.tube("jaw", [(0, -.15, .14, .130 * w, .065), (0, -.165, .28 + .20 * m, .068 * w * snout, .044), (0, -.155, .28 + .42 * m, .046 * w * snout, .034)], bone="jaw", k=.035, tag="chin")
        S.ell("cheek", (.140 * w, -.055, .10), (.095, .125, .17), bone="head", k=.09, mirror=True, tag="cheek")
        S.ell("brow", (.085 * w, .125, .25), (.070, .045, .10), bone="head", k=.05, mirror=True, tag="head", pitch=20)
        S.ell("nose", (0, -.028, .28 + .565 * m), (.044 * nosec, .038 * nosec, .038 * nosec), bone="head", k=.012, tag="nose")
        nostril(S, (.022 * nosec, -.030, .28 + .565 * m + .034 * nosec), (.012 * nosec, .009 * nosec, .014))
        mouth(S, [(0, -.118, .28 + .56 * m), (.046 * w * snout, -.128, .28 + .48 * m), (.082 * w * snout, -.118, .28 + .22 * m), (.125 * w, -.075, .24)], .009)
        S.eye((.105 * w, .068, .285), .042 * eye, look=(.62, .10, .78), iris=iris, lid=.2)
        S_ear = dict(face=(.35, 0, 1), th=.24, back=.05)
        b = (.135 * w, .155 + eary, -.03)
        t = ((.20 + earang) * w, .155 + eary + .30 * earh, -.06)
        ear(S, b, t, .098 * earw, round_=round_ear, **S_ear)


@animal
def wolf():
    S = Sculpt("wolf", voxel=.0075, tris=9000, tex=1024)
    H = .82
    f = tune("dog", H, fat=1.12, legfat=1.10)
    o = quad(S, f)
    s = .37
    p = (0, o[1] + .02, o[2] - .01)
    head_dog(S, p, s, pitch=10, iris="#c79a3a", muzzle=.96, wide=1.05, earw=.95, earh=.92)
    S.tube("ruff", [(0, p[1] - .02, p[2] - .10, .10, .09, .15), (0, p[1] - .05, p[2] + .02, .115, .10, .13)], bone=["neck2", "head"], k=.05, tag="ruff", cap=.5)

    def paint(c):
        n = c.noise(9 / H, 3, 2, stretch=(1, 1, .5))
        col = solid(c, "#968d80")
        back = ss(.05, .85, c.n[:, 1] + n * .25)
        col = mix(col, "#3f3a36", back * .80)
        col = mix(col, "#b79e7a", ss(.3, .7, c.tag("leg")) * .55)
        col = mix(col, "#e4dccd", c.belly(.1, -.6))
        head = c.tag(*HEAD)
        hy = (c.y - p[1]) / s
        hz = (c.z - p[2]) / s
        col = mix(col, "#eee8dc", c.tag("chin", "muzzle", "cheek") * ss(.02, -.12, hy) * .95)
        col = mix(col, "#eee8dc", c.near((.085 * s, p[1] + .125 * s, p[2] + .26 * s), .055 * s, .5) * .8)
        col = mix(col, "#8a7458", c.tag("muzzle") * ss(-.02, .05, hy) * .6)
        col = mix(col, "#1c1816", ss(.45, .7, c.tag("nose")))
        col = mix(col, "#2e2824", c.tag("tail") * ss(.80, .95, c.t("tail")))
        col = mix(col, "#a08362", c.tag("ear") * ss(.1, -.5, c.n[:, 2]) * .8)
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(150 / H, 16 / H, 2) * .0026 * (1 - .6 * c.tag("muzzle", "leg"))
    S.fur = .16
    S.meta = dict(kind="dog", headr=.62, headz=.10)
    return S


def _fox(name, H, base, dark, belly, leg, tailtip, ear_h=1.0, ear_w=1.0, eye=1.05, iris="#b5762a", fat=1.0, back=None, muzzle=1.0, wide=1.0, tail=1.0, legfat=1.0):
    S = Sculpt(name, voxel=.0052 * H / .40, tris=8000, tex=768)
    f = tune("dog", H, fat=1.08 * fat, legfat=1.02 * legfat, leg=.92, long=1.12,
             tail=[(-.60, .84), (-.82, .66), (-1.04, .46), (-1.26, .34), (-1.42, .32)], tailr=[.045 * tail, .095 * tail, .125 * tail, .115 * tail, .035 * tail])
    o = quad(S, f)
    s = .55 * H
    p = (0, o[1] + .02 * H, o[2] - .02 * H)
    head_dog(S, p, s, pitch=12, iris=iris, muzzle=.92 * muzzle, wide=1.06 * wide, snout=.82, earh=1.22 * ear_h, earw=1.12 * ear_w, eye=eye, nosec=.85, earang=.03 * ear_h)

    def paint(c):
        col = solid(c, base)
        col = mix(col, dark, ss(.3, .95, c.n[:, 1]) * .45)
        hy = (c.y - p[1]) / s
        col = mix(col, belly, c.belly(.1, -.6))
        col = mix(col, belly, c.tag("neck") * ss(.1, -.4, c.n[:, 1]) * .9)
        col = mix(col, belly, c.tag("chin", "muzzle", "cheek") * ss(.0, -.09, hy))
        if leg:
            col = mix(col, leg, c.tag("leg", "paw", "toe") * ss(.46, .26, c.y / H))
        col = mix(col, tailtip, c.tag("tail") * ss(.80, .90, c.t("tail")))
        col = mix(col, "#17120f", ss(.45, .7, c.tag("nose")))
        if leg:
            col = mix(col, "#17120f", c.tag("ear") * ss(.1, -.5, c.n[:, 2]) * .85)
        col = mix(col, belly, c.tag("ear") * ss(.2, .8, c.n[:, 2]) * .5)
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(130 / H, 14 / H, 2) * .0042 * H * (1 - .6 * c.tag("muzzle", "leg"))
    S.fur = .14
    S.meta = dict(kind="dog", headr=.85 * H, headz=.10 * H)
    return S


@animal
def fox():
    return _fox("fox", .42, "#c4672a", "#a14c1a", "#f1e9dd", "#1d1613", "#f5f0e8")


@animal
def arctic_fox():
    return _fox("arctic_fox", .34, "#eef1f3", "#e2e8ec", "#ffffff", None, "#ffffff", ear_h=.62, ear_w=.95, iris="#6b4a22", fat=1.18, muzzle=.82, wide=1.12, tail=1.12, legfat=1.25)


@animal
def fennec():
    return _fox("fennec", .24, "#dfbd8a", "#c99f66", "#fbf3e2", None, "#3a2a1e", ear_h=2.05, ear_w=1.75, eye=1.45, iris="#2f1c10", fat=.95, muzzle=.78, wide=1.05)


def head_bear(S, o, s, pitch=14, muzzle=1.0, wide=1.0, eye=1.0, earw=1.0, iris="#3a2414", snout=1.0, dome=1.0):
    with S.at(o, pitch=pitch, scale=s):
        w, m = wide, muzzle
        S.bone("jaw", "head", (0, -.14, .12))
        S.bone("ear", "head", (.24 * w, .22, -.02), mirror=True)
        S.ell("skull", (0, .025 * dome, .07), (.29 * w, .255 * dome, .33), bone="head", k=.12, tag="head")
        S.tube("muzzle", [(0, -.05, .25, .175 * w * snout, .15, .15), (0, -.095, .25 + .24 * m, .120 * w * snout, .105, .105), (0, -.105, .25 + .43 * m, .100 * w * snout, .080, .085)], bone="head", k=.10, tag="muzzle", cap=.8)
        S.tube("jaw", [(0, -.19, .12, .155 * w, .08), (0, -.215, .25 + .16 * m, .095 * w * snout, .058), (0, -.205, .25 + .36 * m, .068 * w * snout, .046)], bone="jaw", k=.045, tag="chin")
        S.ell("cheek", (.185 * w, -.07, .08), (.130, .165, .19), bone="head", k=.10, mirror=True, tag="cheek")
        S.ell("brow", (.105 * w, .130, .27), (.085, .050, .10), bone="head", k=.06, mirror=True, tag="head", pitch=20)
        S.ell("nose", (0, -.045, .25 + .505 * m), (.066, .050, .042), bone="head", k=.015, tag="nose")
        nostril(S, (.032, -.050, .25 + .505 * m + .036), (.017, .013, .018))
        mouth(S, [(0, -.158, .25 + .50 * m), (.060 * w * snout, -.168, .25 + .42 * m), (.110 * w * snout, -.155, .25 + .18 * m), (.150 * w, -.12, .22)], .010)
        S.eye((.112 * w, .062, .315), .032 * eye, look=(.50, .08, .86), iris=iris, lid=.15)
        ear(S, (.205 * w, .175, -.03), (.300 * w, .345, -.05), .098 * earw, face=(.4, 0, 1), th=.34, round_=True)


def _bear(name, H, paint, head=.44, vox=.0115, fam=None, bump=1.0, hump=0.0, tris=9500, **hk):
    S = Sculpt(name, voxel=vox, tris=tris, tex=1024)
    f = tune("bear", H, **(fam or {}))
    o = quad(S, f, toes=5, claws=1.0)
    if hump:
        S.ell("torso", (0, .93 * H, .32 * H), (.17 * H, .13 * H * hump, .24 * H), bone="chest", k=.10 * H, tag="torso")
    s = head * H
    p = (0, o[1] + .02 * H, o[2] + .01 * H)
    head_bear(S, p, s, **hk)
    S.paint = lambda c: paint(c, S, p, s, H)
    S.detail = lambda c: c.furn(110 / H, 12 / H, 2) * .0034 * bump * (1 - .65 * c.tag("muzzle", "nose", "paw"))
    S.fur = .15
    S.meta = dict(kind="bear", headr=.95 * H, headz=.10 * H)
    return S


@animal
def brown_bear():
    def paint(c, S, p, s, H):
        col = solid(c, "#6b4526")
        col = mix(col, "#8f6538", ss(-.1, .9, c.n[:, 1] + c.noise(5, 3, 1) * .4) * .55)
        col = mix(col, "#3f2716", ss(.55, .15, c.y / H) * .7)
        col = mix(col, "#a07c50", c.tag("muzzle") * .65)
        col = mix(col, "#1a1412", ss(.45, .7, c.tag("nose")))
        col = mix(col, "#2a211b", c.tag("claw"))
        return col
    return _bear("brown_bear", 1.12, paint, hump=1.0, head=.44, pitch=16)


@animal
def polar_bear():
    def paint(c, S, p, s, H):
        col = solid(c, "#efe9da")
        col = mix(col, "#ddcfae", c.belly(.2, -.7) * .6 + 0 * c.x)
        col = mix(col, "#fbf8f0", ss(.2, .9, c.n[:, 1]) * .8)
        col = mix(col, "#e6dcc4", np.clip(c.noise(4, 3, 3) + .1, 0, 1) * .5)
        col = mix(col, "#17120f", ss(.45, .7, c.tag("nose")))
        col = mix(col, "#2a211b", c.tag("claw"))
        return col
    return _bear("polar_bear", 1.28, paint, vox=.0125, fam=dict(neck=[(.40, .84, .160, .14, .19), (.64, .90, .125, .115, .145), (.88, .94, .098, .092, .10)]), head=.36, muzzle=1.12, wide=.86, dome=.90, earw=.78, pitch=14)


@animal
def panda():
    def paint(c, S, p, s, H):
        col = solid(c, "#f1eee6")
        hz = (c.z / H)
        blk = np.clip(c.tag("leg", "paw", "toe") * ss(.72, .58, c.y / H + .0), 0, 1)
        blk = np.maximum(blk, ss(.165, .135, np.abs(hz - .34 + (c.y / H - .8) * .10)) * (1 - c.tag(*HEAD)) * ss(-.9, -.7, -np.abs(c.n[:, 2])))
        fl = c.tag("leg") * (c.z > 0)
        blk = np.maximum(blk, fl)
        head = c.tag(*HEAD)
        blk = blk * (1 - head)
        blk = np.maximum(blk, c.tag("ear"))
        with_e = c.near((.128 * s, p[1] - .055 * s, p[2] + .325 * s), .078 * s, .30, sc=(1, 1.25, 1.1))
        blk = np.maximum(blk, with_e)
        col = mix(col, "#17151a", blk * .97)
        col = mix(col, "#17120f", ss(.45, .7, c.tag("nose")))
        col = mix(col, "#e4dcc6", c.belly(0, -.8) * (1 - blk) * .5)
        return col
    return _bear("panda", .78, paint, vox=.0085, fam=dict(fat=1.10, legfat=1.05, long=.92), head=.58, muzzle=.72, wide=1.16, dome=1.08, earw=1.08, eye=.95, pitch=14, bump=.8)
