"""Мелкие и водные млекопитающие."""
import numpy as np
from core import Sculpt, mix, ss, hexc, solid
from quad import tune, quad, ear, horn, mouth, nostril
from zoo_cats import band
from registry import animal

HEAD = ("head", "muzzle", "chin", "cheek", "ear", "lid", "nose")


def head_rodent(S, o, s, pitch=12, wide=1.0, muzzle=1.0, snout=1.0, ears=1.0, earpos=(.20, .20, -.02), eart=(.26, .34, -.05), eye=1.0, iris="#1c110a", teeth=False, nosec=1.0, deep=1.0, eyep=(.175, .085, .30), lid=.2):
    with S.at(o, pitch=pitch, scale=s):
        w, m, q = wide, muzzle, snout
        S.bone("jaw", "head", (0, -.14, .12))
        S.bone("ear", "head", (earpos[0] * w, earpos[1], earpos[2]), mirror=True)
        S.ell("skull", (0, .02, .10), (.255 * w, .245 * deep, .31), bone="head", k=.12, tag="head")
        S.tube("muzzle", [(0, -.02, .24, .185 * w, .165 * deep, .17), (0, -.05, .24 + .28 * m, .130 * w * q, .115 * q, .125 * q), (0, -.065, .24 + .48 * m, .098 * w * q, .080 * q, .095 * q)], bone="head", k=.10, tag="muzzle", cap=.8)
        S.ell("cheek", (.135 * w, -.075, .20), (.125, .135, .19), bone="head", k=.10, mirror=True, tag="cheek")
        S.tube("jaw", [(0, -.17, .12, .14 * w, .08), (0, -.195, .24 + .20 * m, .085 * w * q, .055), (0, -.185, .24 + .36 * m, .050 * w * q, .038)], bone="jaw", k=.04, tag="chin")
        S.ell("nose", (0, -.045 * q, .24 + .57 * m), (.050 * nosec, .038 * nosec, .032 * nosec), bone="head", k=.016, tag="nose")
        nostril(S, (.024 * nosec, -.048 * q, .24 + .57 * m + .028 * nosec), (.012, .010, .014))
        mouth(S, [(0, -.125 * q, .24 + .56 * m), (.05 * w, -.135 * q, .24 + .48 * m), (.10 * w, -.125 * q, .24 + .28 * m)], .009)
        if teeth:
            S.tube("teeth", [(.018, -.10 * q, .24 + .53 * m, .017, .010), (.018, -.185 * q, .24 + .52 * m, .015, .008)], bone="head", k=.004, mirror=True, tag="teeth")
        S.eye((eyep[0] * w, eyep[1], eyep[2]), .042 * eye, look=(1, .15, .55), iris=iris, pupil="big", **(dict(lid=lid) if lid is not None else dict(seat=.3)))
        if ears:
            ear(S, (earpos[0] * w, earpos[1] - .03, earpos[2]), (eart[0] * w, earpos[1] - .03 + (eart[1] - earpos[1] + .03) * ears, eart[2]), .085 * (.5 + .5 * ears), face=(.5, 0, 1), th=.30, round_=True)


def small(name, H, mods, s, head, paint, vox=None, tris=7000, tex=512, bump=1.0, fam="rodent", kind="small", quadk=None, dy=.02, dz=0.0, fur=.16, extra=None, disp=None):
    S = Sculpt(name, voxel=vox or H * .0135, tris=tris, tex=tex)
    o = quad(S, tune(fam, H, **mods), **(quadk or {}))
    p, s = (0, o[1] + dy * H, o[2] + dz * H), s * H
    head_rodent(S, p, s, **head)
    S.p, S.s, S.H = p, s, H
    if extra:
        extra(S, p, s, H)
    if disp:
        S.disp = disp
    S.paint = lambda c: paint(c, S, p, s, H)
    S.detail = lambda c: c.furn(120 / H, 12 / H, 2) * .0045 * H * bump * (1 - .6 * c.tag("muzzle", "nose", "paw"))
    S.fur = fur
    S.meta = dict(kind=kind, headr=s * 2.2, headz=s * .3)
    return S


@animal
def capybara():
    def paint(c, S, p, s, H):
        col = solid(c, "#8f6844")
        col = mix(col, "#735033", ss(-.2, .6, c.noise(12, 3, 2)) * .5)
        col = mix(col, "#a98560", c.belly(.0, -.8) * .6)
        col = mix(col, "#4b3628", np.clip(c.tag("nose") + c.tag("muzzle") * ss(.60, .8, (c.z - p[2]) / s) * .6 + c.tag("paw", "toe") * .8, 0, 1))
        return col
    return small("capybara", .56, dict(legfat=.92, tail=[(-.82, .50), (-.86, .47)], tailr=[.05, .03], paw=(.050, .034, .085)), .56, dict(pitch=8, wide=.86, muzzle=.92, snout=1.42, ears=.8, earpos=(.19, .22, -.04), eart=(.25, .33, -.08), eyep=(.20, .125, .22), eye=.85, nosec=1.35, deep=1.0), paint, bump=1.2)


@animal
def beaver():
    def ext(S, p, s, H):
        S.tube("flat", [(0, .36 * H, -.86 * H, .11 * H, .07 * H), (0, .22 * H, -1.10 * H, .19 * H, .035 * H), (0, .13 * H, -1.42 * H, .21 * H, .026 * H), (0, .09 * H, -1.66 * H, .11 * H, .018 * H)], bone=["tail1", "tail1", "tail2", "tail2"], k=.03, tag="flat")

    def paint(c, S, p, s, H):
        col = solid(c, "#6a4529")
        col = mix(col, "#4a2f1c", ss(-.2, .6, c.noise(16, 3, 2)) * .5)
        col = mix(col, "#7f5a3a", c.belly(.0, -.8) * .5)
        col = mix(col, "#2c2420", np.clip(c.tag("flat") + c.tag("nose") + c.tag("paw", "toe") * .8, 0, 1))
        col = mix(col, "#d08a36", c.tag("teeth"))
        return col
    S = small("beaver", .36, dict(legfat=.9, leg=.86, tail=[(-.80, .42), (-1.12, .22), (-1.55, .11)], tailr=[.09, .05, .03]), .62, dict(pitch=10, wide=1.0, muzzle=.72, snout=1.15, ears=.55, teeth=True, eye=.75, nosec=1.35), paint, extra=ext, bump=1.4)
    d0 = S.detail

    def det(c):
        f = c.tag("flat")
        a, b, _, _ = c.spots("sc", lambda P: .017, 2)
        return d0(c) * (1 - f) - f * ss(.12, .0, b - a) * .0018
    S.detail = det
    return S


@animal
def marmot():
    """Байбак стоит столбиком."""
    S = Sculpt("marmot", voxel=.0052, tris=7500, tex=512)
    S.size = .52
    _stand(S, H=.56, fat=1.22)
    head_rodent(S, (0, .455, .018), .185, pitch=4, wide=1.12, muzzle=.62, snout=1.05, ears=.5, eye=.95, teeth=True, nosec=1.2)

    def paint(c):
        col = solid(c, "#c49a62")
        col = mix(col, "#9a7443", ss(.2, -.8, c.n[:, 2]) * .6 + ss(0, .6, c.noise(20, 3, 2)) * .3)
        col = mix(col, "#d9b682", ss(.2, .9, c.n[:, 2]) * c.tag("torso") * .7)
        hy = (c.y - .455) / .185
        col = mix(col, "#5a4027", c.tag("head") * ss(.10, .22, hy) * .8)
        col = mix(col, "#efe2c8", c.tag("chin", "muzzle") * ss(-.04, -.12, hy) * .8)
        col = mix(col, "#2a1f19", np.clip(c.tag("nose") + c.tag("claw"), 0, 1))
        col = mix(col, "#4a3423", c.tag("tail") * ss(.3, .9, c.t("tail")))
        col = mix(col, "#efdfb8", c.tag("teeth"))
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(260, 28, 2) * .0014
    S.fur = .18
    S.meta = dict(kind="stand", headr=.36, headz=.04)
    return S


def _stand(S, H=.3, fat=1.0, slim=1.0, tail=None):
    """Стоячая поза столбиком: байбак, сурикат."""
    S.bone("root", None, (0, .12 * H, 0))
    S.bone("hips", "root", (0, .20 * H, -.02 * H))
    S.bone("spine", "root", (0, .34 * H, -.02 * H))
    S.bone("chest", "spine", (0, .56 * H, -.005 * H))
    S.bone("neck1", "chest", (0, .68 * H, .0))
    S.bone("neck2", "neck1", (0, .74 * H, .01 * H))
    S.bone("head", "neck2", (0, .79 * H, .02 * H))
    S.bone("fleg1", "chest", (.085 * H * fat, .62 * H, .03 * H), mirror=True)
    S.bone("fleg2", "fleg1", (.115 * H * fat, .49 * H, .07 * H), mirror=True)
    S.bone("fleg3", "fleg2", (.060 * H, .45 * H, .165 * H), mirror=True)
    S.bone("hleg1", "hips", (.085 * H * fat, .20 * H, .0), mirror=True)
    S.bone("hleg2", "hleg1", (.110 * H * fat, .13 * H, .10 * H), mirror=True)
    S.bone("hleg3", "hleg2", (.090 * H * fat, .03 * H, .02 * H), mirror=True)
    f = fat
    S.tube("torso", [(0, .10 * H, -.03 * H, .105 * H * f, .09 * H * f, .09 * H * f), (0, .24 * H, -.03 * H, .135 * H * f, .125 * H * f, .11 * H * f), (0, .44 * H, -.015 * H, .118 * H * f, .105 * H * f, .10 * H * f), (0, .60 * H, .0, .098 * H * f, .085 * H * f, .085 * H * f), (0, .70 * H, .005 * H, .068 * H * f, .062 * H * f, .062 * H * f)],
           bone=["hips", "hips", "spine", "chest", "neck1"], k=.05 * H, tag="torso")
    S.tube("neck", [(0, .64 * H, .0, .072 * H * f, .066 * H * f, .066 * H * f), (0, .79 * H, .02 * H, .062 * H * f, .06 * H * f, .06 * H * f)], bone=["chest", "head"], k=.05 * H)
    S.tube("arm", [(.080 * H * f, .625 * H, .03 * H, .036 * H, .042 * H), (.112 * H * f, .50 * H, .065 * H, .028 * H, .030 * H), (.085 * H * f, .465 * H, .125 * H, .021 * H, .022 * H), (.055 * H, .455 * H, .170 * H, .018 * H, .016 * H)], bone=["fleg1", "fleg2", "fleg2", "fleg3"], k=.02 * H, mirror=True, tag="leg")
    S.tube("thigh", [(.080 * H * f, .22 * H, -.01 * H, .060 * H * f, .085 * H * f), (.108 * H * f, .13 * H, .07 * H, .046 * H * f, .055 * H * f), (.095 * H * f, .045 * H, .01 * H, .030 * H, .034 * H)], bone=["hleg1", "hleg2", "hleg3"], k=.03 * H, mirror=True, tag="leg")
    S.tube("foot", [(.090 * H * f, .026 * H, -.03 * H, .024 * H, .024 * H), (.092 * H * f, .022 * H, .08 * H, .030 * H, .020 * H), (.094 * H * f, .014 * H, .135 * H, .024 * H, .012 * H)], bone="hleg3", k=.014 * H, mirror=True, tag="paw")
    for b, x, y, z in (("fleg3", .052 * H, .440 * H, .185 * H), ("hleg3", .094 * H * f, .012 * H, .155 * H)):
        for i in range(4):
            S.tube("claw", [(x + (i - 1.5) * .011 * H, y, z, .0045 * H, .0045 * H), (x + (i - 1.5) * .012 * H, y - .012 * H, z + .022 * H, .0015 * H, .0015 * H)], bone=b, k=.002 * H, mirror=True, tag="claw")
    t = tail or [(0, .10, -.10, .035), (0, .04, -.20, .040), (0, .03, -.34, .034), (0, .03, -.42, .010)]
    for i, (x, y, z, r) in enumerate(t[:-1]):
        S.bone(f"tail{i+1}", "hips" if i == 0 else f"tail{i}", (x * H, y * H, z * H))
    S.tube("tail", [(x * H, y * H, z * H, r * H, r * H) for x, y, z, r in t], bone=[f"tail{i+1}" for i in range(len(t) - 1)] + [f"tail{len(t)-1}"], k=.03 * H)


@animal
def meerkat():
    S = Sculpt("meerkat", voxel=.0034, tris=7000, tex=512)
    S.size = .31
    H = .33
    _stand(S, H=H, fat=.86, tail=[(0, .10, -.08, .024), (0, .05, -.20, .020), (0, .03, -.42, .014), (0, .03, -.62, .009), (0, .03, -.72, .005)])
    p, s = (0, .80 * H, .015), .098
    with S.at(p, pitch=4, scale=s):
        S.bone("jaw", "head", (0, -.12, .12))
        S.bone("ear", "head", (.24, .03, .0), mirror=True)
        S.ell("skull", (0, .04, .08), (.255, .235, .29), bone="head", k=.10, tag="head")
        S.tube("muzzle", [(0, -.02, .24, .155, .13, .13), (0, -.06, .46, .085, .075, .08), (0, -.07, .66, .058, .050, .05)], bone="head", k=.09, tag="muzzle", cap=.8)
        S.tube("jaw", [(0, -.14, .14, .12, .06), (0, -.145, .42, .060, .036)], bone="jaw", k=.03, tag="chin")
        S.ell("nose", (0, -.040, .705), (.046, .036, .032), bone="head", k=.012, tag="nose")
        mouth(S, [(0, -.110, .69), (.04, -.112, .60), (.08, -.10, .42)], .008)
        S.eye((.140, .070, .335), .050, look=(.45, .08, .88), iris="#3a2010", pupil="big", lid=.15)
        ear(S, (.23, .02, .0), (.31, .12, -.03), .075, face=(.7, 0, .7), th=.35, round_=True)

    def paint(c):
        col = solid(c, "#bfa27c")
        z = c.y / H
        bk = ss(.1, -.7, c.n[:, 2])
        col = mix(col, "#8a6e4e", bk * .5)
        col = mix(col, "#6e5539", band(z * 15 + c.noise(20, 2, 2) * .4, .15, .1) * bk * c.tag("torso") * .7)
        col = mix(col, "#e2d2b6", ss(.2, .8, c.n[:, 2]) * c.tag("torso", "neck") * .8)
        ex = np.array([.140 * s, p[1] + .070 * s, p[2] + .335 * s])
        d = np.linalg.norm((np.stack([np.abs(c.x), c.y, c.z], 1) - ex) / np.array([1.1, 1.0, 1.2]), axis=1) / s
        col = mix(col, "#2a1d14", ss(.125, .085, d) * .95)
        col = mix(col, "#2a1d14", np.clip(c.tag("nose") + c.tag("claw") + c.tag("ear") * .9 + c.tag("tail") * ss(.75, .92, c.t("tail")), 0, 1))
        col = mix(col, "#efe5d2", c.tag("chin", "muzzle") * ss(.0, -.4, c.n[:, 1]) * .8)
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(420, 40, 2) * .0007
    S.fur = .16
    S.meta = dict(kind="stand", headr=.20, headz=.02)
    return S


@animal
def squirrel():
    S = Sculpt("squirrel", voxel=.0030, tris=7000, tex=512)
    H = .26
    S.size = H
    _stand(S, H=H, fat=1.02, tail=[(0, .09, -.12, .040), (0, .12, -.30, .085), (0, .34, -.40, .115), (0, .62, -.38, .120), (0, .84, -.34, .090), (0, .93, -.44, .045), (0, .90, -.52, .010)])
    p, s = (0, .775 * H, .012), .098
    head_rodent(S, p, s, pitch=6, wide=.95, muzzle=.62, snout=.80, ears=0, eye=1.35, nosec=.9)
    with S.at(p, pitch=6, scale=s):
        ear(S, (.15, .18, -.02), (.21, .46, -.04), .080, face=(.5, 0, 1), th=.30)
        S.tube("tuft", [(.20, .42, -.04, .030, .030), (.235, .64, -.07, .006, .006)], bone="ear", k=.03, mirror=True, tag="tuft")
    S.disp = lambda c: np.abs(c.noise(150, 2, 3, stretch=(1, .5, 1))) * .008 * c.tag("tail")

    def paint(c):
        col = solid(c, "#b1532a")
        col = mix(col, "#8a3c1c", ss(-.2, .7, c.noise(60, 3, 2)) * .4)
        col = mix(col, "#f3ece0", c.tag("torso", "neck", "chin") * ss(.25, .7, c.n[:, 2] - .2 * c.n[:, 1]))
        col = mix(col, "#7d3418", c.tag("tail") * .35)
        col = mix(col, "#5a2a18", c.tag("tuft"))
        col = mix(col, "#241a16", np.clip(c.tag("nose") + c.tag("claw"), 0, 1))
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(420, 40, 2) * .0009 * (1 + 2 * c.tag("tail"))
    S.fur = .2
    S.meta = dict(kind="stand", headr=.20, headz=.02)
    return S


@animal
def hedgehog():
    S = Sculpt("hedgehog", voxel=.0028, tris=8000, tex=768)
    H = .15
    f = dict(torso=[(-.72, .42, .22, .18, .18), (-.50, .52, .46, .40, .28), (-.10, .58, .56, .50, .34), (.30, .54, .50, .44, .30), (.56, .46, .34, .30, .22)],
             neck=[(.44, .46, .30, .26, .20), (.62, .42, .22, .20, .17), (.74, .40, .18, .17, .15)], legfat=.72, leg=.72,
             tail=[(-.74, .36), (-.80, .32)], tailr=[.04, .02])
    o = quad(S, tune("rodent", H, **f), neckk=.2)
    p, s = (0, o[1], o[2]), .078
    head_rodent(S, p, s, pitch=10, wide=.86, muzzle=.86, snout=.68, ears=.55, eye=1.45, nosec=1.35, lid=None)
    S.tube("coat", [(0, .46 * H, -.70 * H, .30 * H, .28 * H, .10 * H), (0, .56 * H, -.40 * H, .54 * H, .47 * H, .16 * H), (0, .60 * H, -.05 * H, .60 * H, .55 * H, .18 * H), (0, .58 * H, .32 * H, .54 * H, .50 * H, .16 * H), (0, .60 * H, .60 * H, .34 * H, .30 * H, .06 * H)], bone=["hips", "hips", "spine", "chest", "neck1"], k=.012, tag="coat", cap=.6)

    def dsp(c):
        d, d2, _, _ = c.spots("sp", lambda P: .0062, 2)
        return c.tag("coat") * ss(.55, .0, d) * .0085 * ss(-.35, .1, c.n[:, 1] + 1.0 * (c.y / H - .3))
    S.disp = lambda c: c.tag("coat") * (ss(.55, .0, c.spots("sp", lambda P: .0066, 2)[0]) * .0080) * ss(.18, .42, c.y / H)

    def paint(c):
        d, _, _, _ = c.spots("sp", lambda P: .0066, 2)
        co = c.tag("coat") * ss(.18, .36, c.y / H)
        col = solid(c, "#b59b7a")
        col = mix(col, "#7d6650", c.tag("head", "ear") * .5)
        q = mix(solid(c, "#3b2d22"), "#e2d3b4", ss(.42, .16, d))
        q = mix(q, "#4a3a2c", ss(.10, .02, d) * .7)
        col = mix(col, q, co)
        col = mix(col, "#1a1412", c.tag("nose"))
        return col
    S.paint = paint
    S.fur = .10
    S.meta = dict(kind="small", headr=.20, headz=.03)
    return S


@animal
def badger():
    from zoo_dogs import head_dog
    S = Sculpt("badger", voxel=.0050, tris=8000, tex=768)
    H = .34
    f = dict(torso=[(-.82, .56, .10, .09, .12), (-.66, .64, .26, .20, .28), (-.22, .68, .33, .23, .34), (.22, .68, .31, .22, .34), (.52, .66, .24, .19, .28), (.70, .64, .16, .15, .20)],
             neck=[(.60, .66, .20, .18, .22), (.80, .68, .17, .155, .17), (.94, .70, .15, .14, .15)], legfat=1.05, tail=[(-.84, .60), (-1.0, .52), (-1.16, .44)], tailr=[.08, .09, .03])
    o = quad(S, tune("rodent", H, **f), claws=1.6, neckk=.2, toes=4)
    p, s = (0, o[1] + .005, o[2]), .175
    head_dog(S, p, s, pitch=12, iris="#1c110a", muzzle=.92, wide=1.0, snout=1.0, earh=.42, earw=.62, round_ear=True, eye=.72, nosec=1.25)

    def paint(c):
        col = solid(c, "#8d8a86")
        col = mix(col, "#5f5b57", ss(-.2, .5, c.noise(30, 3, 2, stretch=(1, 1, .4))) * .6)
        col = mix(col, "#1d1a19", np.clip(c.tag("leg", "paw", "toe") * ss(.62, .48, c.y / H) + c.belly(-.1, -.6) * c.tag("torso", "neck"), 0, 1))
        head = c.tag(*HEAD)
        hx, hy, hz = np.abs(c.x) / s, (c.y - p[1]) / s, (c.z - p[2]) / s
        hc = solid(c, "#f1ede6")
        st = ss(.035, .055, hx) * ss(.155, .125, hx) * ss(-.16, -.05, hy + .18 * hz + .02) * ss(.78, .62, hz)
        hc = mix(hc, "#1b1817", st)
        hc = mix(hc, "#1b1817", c.tag("ear") * ss(.33, .28, hy))
        hc = mix(hc, "#1a1412", ss(.45, .7, c.tag("nose")))
        col = mix(col, hc, head)
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(260, 26, 2) * .0020
    S.fur = .2
    S.meta = dict(kind="small", headr=.42, headz=.06)
    return S


@animal
def sable():
    from zoo_dogs import head_dog
    S = Sculpt("sable", voxel=.0038, tris=7500, tex=512)
    H = .20
    f = dict(torso=[(-.95, .66, .10, .09, .12), (-.76, .72, .19, .17, .24), (-.25, .74, .20, .18, .24), (.30, .74, .20, .18, .25), (.62, .74, .17, .16, .22), (.78, .76, .13, .12, .15)],
             neck=[(.66, .78, .15, .14, .17), (.84, .92, .13, .125, .13), (.96, 1.04, .12, .115, .115)],
             fl=[(.15, .62, .60), (.17, .44, .50), (.15, .22, .58), (.15, .07, .57), (.15, .04, .66)], flr=[(.075, .12), (.062, .072), (.05, .05), (.05, .05), (.05, .04)],
             hl=[(.15, .64, -.68), (.18, .44, -.52), (.15, .24, -.78), (.15, .07, -.72), (.15, .04, -.60)], hlr=[(.10, .17), (.08, .10), (.045, .055), (.05, .055), (.05, .04)],
             tail=[(-.96, .70), (-1.28, .62), (-1.62, .46), (-1.92, .36), (-2.05, .36)], tailr=[.07, .125, .145, .115, .03], paw=(.075, .05, .11))
    o = quad(S, tune("rodent", H, **f), toes=4, neckk=.14)
    p, s = (0, o[1] + .008, o[2] + .0), .112
    head_dog(S, p, s, pitch=8, iris="#1c110a", muzzle=.70, wide=1.12, snout=1.0, earh=.78, earw=1.35, round_ear=True, eye=1.12, nosec=1.1)

    def paint(c):
        col = solid(c, "#4a2f1e")
        col = mix(col, "#2c1b12", ss(-.2, .5, c.noise(40, 3, 2, stretch=(1, 1, .4))) * .5)
        col = mix(col, "#a98a68", c.tag(*HEAD) * .55)
        col = mix(col, "#dca45a", c.tag("neck") * ss(.1, .7, c.n[:, 2] - .3 * c.n[:, 1]) * .9)
        col = mix(col, "#20140e", np.clip(c.tag("leg", "paw", "toe") * ss(.5, .3, c.y / H) + c.tag("tail") * ss(.5, .9, c.t("tail")) * .8, 0, 1) * .9)
        col = mix(col, "#17100d", ss(.45, .7, c.tag("nose")))
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(380, 38, 2) * .0014
    S.fur = .2
    S.meta = dict(kind="small", headr=.28, headz=.04)
    return S


@animal
def platypus():
    S = Sculpt("platypus", voxel=.0042, tris=7500, tex=512)
    H = .15
    f = dict(torso=[(-1.05, .44, .22, .16, .18), (-.80, .50, .48, .34, .30), (-.20, .54, .58, .40, .36), (.42, .54, .52, .36, .34), (.82, .52, .36, .28, .26), (1.02, .50, .26, .22, .20)],
             neck=[(.85, .52, .32, .26, .24), (1.08, .52, .28, .24, .22), (1.25, .52, .26, .23, .21)],
             fl=[(.40, .44, .62), (.62, .32, .60), (.74, .16, .70), (.78, .08, .78), (.80, .05, .95)], flr=[(.16, .20), (.13, .13), (.10, .10), (.10, .10), (.1, .1)],
             hl=[(.40, .44, -.62), (.62, .32, -.62), (.72, .16, -.74), (.76, .08, -.76), (.78, .05, -.92)], hlr=[(.18, .22), (.13, .14), (.10, .10), (.10, .10), (.1, .1)],
             tail=[(-1.05, .46), (-1.45, .34), (-1.95, .24), (-2.25, .22)], tailr=[.05, .05, .04, .03], paw=(.20, .05, .22))
    o = quad(S, tune("rodent", H, **f), toes=5, claws=.8, neckk=.25)
    S.tube("flat", [(0, .46 * H, -1.0 * H, .30 * H, .20 * H), (0, .36 * H, -1.45 * H, .38 * H, .13 * H), (0, .27 * H, -1.95 * H, .36 * H, .10 * H), (0, .24 * H, -2.25 * H, .20 * H, .07 * H)], bone=["hips", "tail1", "tail2", "tail3"], k=.03, tag="flat")
    y, z = o[1], o[2]
    S.bone("jaw", "head", (0, y - .02, z + .03))
    S.ell("skull", (0, y + .012, z + .012), (.040, .034, .050), bone="head", k=.03, tag="head")
    S.tube("bill", [(0, y - .002, z + .045, .030, .014), (0, y - .008, z + .080, .034, .010), (0, y - .012, z + .118, .040, .0075), (0, y - .013, z + .140, .030, .006)], bone="head", k=.012, tag="bill", cap=.6)
    S.tube("billb", [(0, y - .022, z + .045, .024, .009), (0, y - .026, z + .118, .032, .006)], bone="jaw", k=.004, tag="bill", cap=.6)
    nostril(S, (.007, y - .004, z + .126), (.004, .004, .004))
    S.eye((.031, y + .022, z + .036), .0062, look=(.75, .45, .5), iris="#1c110a", pupil="big", lid=.2)

    def paint(c):
        col = solid(c, "#5b3d28")
        col = mix(col, "#3d281a", ss(-.2, .5, c.noise(50, 3, 2)) * .5)
        col = mix(col, "#b08b62", c.belly(-.05, -.7) * .8)
        col = mix(col, "#49454b", c.tag("bill"))
        col = mix(col, "#6d6260", c.tag("bill") * c.belly(-.2, -.8))
        col = mix(col, "#2f2622", c.tag("paw", "toe") * .85)
        col = mix(col, "#d7c4a4", c.near((.026, y + .024, z + .060), .009, .5) * .8 * (1 - c.tag("bill")))
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(420, 45, 2) * .0010 * (1 - c.tag("bill"))
    S.fur = .16
    S.meta = dict(kind="small", headr=.30, headz=.05)
    return S


@animal
def echidna():
    S = Sculpt("echidna", voxel=.0042, tris=8500, tex=768)
    H = .22
    f = dict(torso=[(-.72, .42, .22, .18, .18), (-.50, .52, .44, .38, .28), (-.10, .56, .52, .46, .34), (.30, .52, .46, .40, .30), (.54, .44, .30, .26, .22)],
             neck=[(.46, .44, .26, .22, .20), (.62, .40, .18, .16, .15), (.72, .38, .14, .13, .13)], leg=.80, legfat=1.05, tail=[(-.74, .36), (-.80, .32)], tailr=[.05, .02])
    o = quad(S, tune("rodent", H, **f), claws=2.4, toes=4, neckk=.2)
    y, z = o[1], o[2]
    S.bone("jaw", "head", (0, y - .01, z + .02))
    S.ell("skull", (0, y + .005, z + .012), (.036, .034, .045), bone="head", k=.02, tag="head")
    S.tube("beak", [(0, y - .002, z + .040, .020, .018), (0, y - .012, z + .085, .010, .0095), (0, y - .020, z + .135, .0070, .0065)], bone="head", k=.02, tag="beak")
    S.eye((.026, y + .012, z + .042), .0050, look=(.9, .2, .5), iris="#1c110a", pupil="big", lid=.2)
    # иглы
    rg = np.random.default_rng(4)
    n = 0
    while n < 260:
        a = rg.uniform(-1.45, 1.45)
        t = rg.uniform(-.70, .50)
        r = np.array([np.sin(a) * .50, np.cos(a) * .44 + .56]) * (1 - .55 * max(0, abs(t + .1) - .28) / .6)
        b = np.array([r[0] * H, (r[1] if r[1] > .3 else .3) * H - .02 * H, t * H])
        d = np.array([np.sin(a) * .9, np.cos(a) * .9 + .15, -.75 + rg.uniform(-.2, .2)])
        d /= np.linalg.norm(d)
        L = rg.uniform(.20, .30) * H
        S.tube("spine", [(*b, .0044, .0044), (*(b + d * L * .6), .0036, .0036), (*(b + d * L), .0014, .0014)], bone="spine" if t < .1 else "chest", k=.002, tag="spine", sub=3)
        n += 1

    def paint(c):
        col = solid(c, "#3e2c20")
        col = mix(col, "#6b5038", ss(-.2, .5, c.noise(40, 3, 2)) * .5)
        t = c.t("spine")
        sp = mix(mix(solid(c, "#4a3422"), "#ecd9ae", ss(.15, .45, t)), "#2b1e16", ss(.72, .92, t))
        col = mix(col, sp, c.tag("spine"))
        col = mix(col, "#2a2221", c.tag("beak"))
        col = mix(col, "#cbb894", c.tag("claw"))
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(300, 30, 2) * .0014 * (1 - c.tag("spine", "beak"))
    S.fur = .16
    S.meta = dict(kind="small", headr=.32, headz=.05)
    return S


@animal
def lemming():
    def paint(c, S, p, s, H):
        col = solid(c, "#a8733f")
        col = mix(col, "#2a1d15", np.clip(ss(.35, .9, c.n[:, 1]) * ss(.4, .1, c.z / H) * .9 + c.tag("head") * ss(.05, .15, (c.y - p[1]) / s), 0, 1) * .85)
        col = mix(col, "#e4cfa6", c.belly(.1, -.6))
        col = mix(col, "#2a1d16", c.tag("nose"))
        return col
    return small("lemming", .085, dict(fat=1.18, leg=.72, legfat=.8, tail=[(-.84, .40), (-.96, .34)], tailr=[.04, .02]), .66, dict(pitch=6, wide=1.05, muzzle=.52, snout=.9, ears=.45, eye=1.3), paint, bump=1.2, tris=5000)


@animal
def jerboa():
    """Тушканчик."""
    S = Sculpt("jerboa", voxel=.0017, tris=6500, tex=512)
    H = .13
    S.size = H
    f = dict(torso=[(-.32, .42, .11, .10, .12), (-.20, .50, .22, .20, .22), (.02, .58, .24, .21, .22), (.22, .66, .20, .18, .18), (.34, .72, .14, .13, .13)],
             neck=[(.24, .70, .16, .15, .15), (.34, .78, .14, .14, .14), (.40, .84, .13, .13, .13)],
             fl=[(.12, .62, .28), (.15, .52, .34), (.11, .46, .44), (.09, .44, .48), (.08, .43, .51)], flr=[(.045, .06), (.030, .035), (.020, .022), (.018, .02), (.018, .018)],
             hl=[(.15, .46, -.14), (.21, .34, .14), (.16, .20, -.26), (.16, .05, .00), (.16, .03, .14)], hlr=[(.10, .18), (.07, .09), (.028, .032), (.026, .028), (.03, .025)],
             tail=[(-.34, .40), (-.70, .20), (-1.05, .10), (-1.45, .14), (-1.75, .22)], tailr=[.035, .022, .018, .020, .055], paw=(.030, .02, .045), foot="paw", hands=True)
    o = quad(S, tune(f, H), toes=3, neckk=.12)
    p, s = (0, o[1] + .02 * H, o[2]), .066
    head_rodent(S, p, s, pitch=10, wide=.95, muzzle=.62, snout=.80, ears=0, eye=1.9, nosec=.9, eyep=(.18, .07, .28))
    with S.at(p, pitch=10, scale=s):
        ear(S, (.14, .16, -.04), (.27, .92, -.22), .125, face=(.5, 0, 1), th=.22)
    S.tube("foot", [(.16 * H, .045 * H, -.10 * H, .022 * H, .022 * H), (.16 * H, .035 * H, .16 * H, .030 * H, .020 * H), (.16 * H, .02 * H, .30 * H, .018 * H, .012 * H)], bone="hleg4", k=.01 * H, mirror=True, tag="paw")

    def paint(c):
        col = solid(c, "#c9a06c")
        col = mix(col, "#a47c4c", ss(.2, .9, c.n[:, 1]) * .5)
        col = mix(col, "#f6eedd", np.clip(c.belly(.1, -.5) + c.tag("leg", "paw", "toe") * .6, 0, 1))
        t = c.t("tail")
        col = mix(col, "#231a15", c.tag("tail") * ss(.80, .84, t) * ss(.95, .92, t))
        col = mix(col, "#f6eedd", c.tag("tail") * ss(.92, .95, t))
        col = mix(col, "#6b4a3a", c.tag("nose"))
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(900, 90, 2) * .0004
    S.fur = .14
    S.meta = dict(kind="small", headr=.13, headz=.02)
    return S


# ---------------------------------------------------------------- ластоногие
def pinniped(name, L, paint, tusk=0, fat=1.0, headup=.0, vox=None, tris=9000, tex=1024, wrink=0.0, eye=1.0, whisk=0, headsc=1.0, up=1.0):
    """L — длина. Лежит на льду, передняя часть приподнята."""
    S = Sculpt(name, voxel=vox or L * .0052, tris=tris, tex=tex)
    S.size = L * .38
    q = L * fat
    S.bone("root", None, (0, .13 * q, 0))
    S.bone("spine", "root", (0, .13 * q, 0))
    S.bone("chest", "spine", (0, .16 * q, .16 * L))
    S.bone("neck1", "chest", (0, .22 * q * up, .28 * L))
    S.bone("neck2", "neck1", (0, .28 * q * up, .335 * L))
    S.bone("head", "neck2", (0, .325 * q * up, .37 * L))
    S.bone("hips", "root", (0, .10 * q, -.18 * L))
    S.bone("tail1", "hips", (0, .065 * q, -.34 * L))
    S.bone("tail2", "tail1", (0, .04 * q, -.44 * L))
    S.bone("fleg1", "chest", (.105 * q, .11 * q, .20 * L), mirror=True)
    S.bone("fleg2", "fleg1", (.165 * q, .035 * q, .20 * L), mirror=True)
    S.tube("torso", [(0, .040 * q, -.44 * L, .030 * q, .022 * q, .022 * q), (0, .068 * q, -.33 * L, .070 * q, .055 * q, .055 * q), (0, .105 * q, -.17 * L, .118 * q, .098 * q, .098 * q), (0, .130 * q, .02 * L, .142 * q, .120 * q, .122 * q), (0, .165 * q * (.5 + .5 * up), .17 * L, .128 * q, .112 * q, .135 * q), (0, .235 * q * up, .285 * L, .090 * q, .080 * q, .100 * q), (0, .310 * q * up, .355 * L, .062 * q, .060 * q, .064 * q)],
           bone=["tail1", "tail1", "hips", "spine", "chest", "neck1", "neck2"], k=.03 * q, tag="torso", sub=36)
    # ласты
    S.tube("flip", [(.100 * q, .100 * q, .20 * L, .030 * q, .045 * q), (.150 * q, .045 * q, .195 * L, .020 * q, .046 * q), (.195 * q, .016 * q, .170 * L, .013 * q, .044 * q), (.225 * q, .010 * q, .130 * L, .007 * q, .026 * q)], bone=["fleg1", "fleg1", "fleg2", "fleg2"], k=.03 * q, mirror=True, tag="flip", ref=(0, 1, 0))
    S.tube("flip", [(.012 * q, .038 * q, -.44 * L, .020 * q, .016 * q), (.038 * q, .026 * q, -.505 * L, .032 * q, .010 * q), (.060 * q, .018 * q, -.565 * L, .034 * q, .007 * q), (.066 * q, .014 * q, -.600 * L, .014 * q, .005 * q)], bone=["tail2"] * 4, k=.02 * q, mirror=True, tag="flip")
    p, s = (0, .325 * q * up, .365 * L), .155 * q * headsc
    with S.at(p, pitch=6, scale=s):
        S.bone("jaw", "head", (0, -.14, .12))
        S.ell("skull", (0, .06, .12), (.36, .34, .40), bone="head", k=.14, tag="head")
        S.ell("muzzle", (0, -.06, .46), (.23, .17, .20), bone="head", k=.12, tag="muzzle")
        S.ell("pad", (.095, -.105, .60), (.120 + .06 * bool(tusk), .100 + .04 * bool(tusk), .100 + .03 * bool(tusk)), bone="head", k=.04, mirror=True, tag="pad")
        S.tube("jaw", [(0, -.21, .22, .19, .10), (0, -.215, .52, .11, .07)], bone="jaw", k=.05, tag="chin")
        S.ell("nose", (0, .005, .665), (.070, .045, .040), bone="head", k=.02, tag="nose")
        nostril(S, (.034, .010, .70), (.016, .024, .02))
        mouth(S, [(0, -.19, .70), (.10, -.205, .64), (.19, -.18, .46)], .011)
        S.eye((.200, .115, .40), .062 * eye, look=(.55, .15, .85), iris="#1c110a", pupil="big", lid=.12)
        if tusk:
            S.tube("tusk", [(.120, -.15, .62, .042, .046), (.140, -.62, .70, .034, .038), (.120, -1.10 * tusk, .64, .012, .014)], bone="head", k=.008, mirror=True, sub=12)
        if whisk:
            rg = np.random.default_rng(1)
            for i in range(16):
                a = rg.uniform(-.9, .9)
                b = np.array([.13 + .05 * np.cos(a), -.11 + .07 * np.sin(a), .66])
                d = np.array([.10, -.10 + .06 * np.sin(a), .12])
                S.tube("whisk", [(*b, .0075, .0075), (*(b + d), .0045, .0045)], bone="head", k=.004, mirror=True, tag="whisk", sub=2)

    def det(c):
        h = c.noise(26 / L * 2, 3, 2) * .0010 * L * .5
        if wrink:
            h = h - np.abs(c.noise(16 / L * 2, 3, 5, stretch=(1, 1, 1.6))) * wrink
        return h
    S.detail = det
    S.paint = lambda c: paint(c, S, p, s, L)
    S.meta = dict(kind="seal", headr=s * 3.2, headz=s * .3)
    return S


@animal
def walrus():
    def paint(c, S, p, s, L):
        n = c.noise(4, 3, 2)
        col = solid(c, "#a9775a")
        col = mix(col, "#7f5642", ss(-.2, .5, n) * .6)
        col = mix(col, "#c79a80", c.tag("torso") * ss(.0, .5, c.noise(2.2, 2, 7)) * .5)
        col = mix(col, "#8a6250", c.tag("flip") * .7)
        col = mix(col, "#b58d74", c.tag("pad") * .8)
        col = mix(col, "#4a342a", c.tag("nose") * .8)
        col = mix(col, "#f0e6cf", c.tag("tusk"))
        col = mix(col, "#e6d8bd", c.tag("whisk"))
        return col
    return pinniped("walrus", 3.1, paint, tusk=1.0, fat=1.08, vox=.0150, wrink=.010, eye=.55, whisk=1, headsc=1.05, tris=11000)


@animal
def seal():
    def paint(c, S, p, s, L):
        col = solid(c, "#8f9498")
        col = mix(col, "#c9c8c2", c.belly(.2, -.5))
        d, d2, ID, _ = c.spots("a", lambda P: .085, 2, warp=.03, wf=14)
        col = mix(col, "#55595d", ss(.42, .30, d) * (ID > .35) * .75 * (1 - c.belly(0, -.7)))
        col = mix(col, "#5b5f63", c.tag("flip") * .5)
        col = mix(col, "#1c1716", c.tag("nose"))
        return col
    return pinniped("seal", 1.6, paint, fat=.95, whisk=0, eye=1.05, up=.74)


@animal
def seal_pup():
    """Белёк."""
    def paint(c, S, p, s, L):
        col = solid(c, "#f4f3ee")
        col = mix(col, "#dcdad0", ss(-.1, .5, c.noise(12, 3, 2)) * .5)
        col = mix(col, "#1c1716", c.tag("nose"))
        return col
    S = pinniped("seal_pup", .82, paint, fat=1.22, eye=1.35, up=.72, headsc=1.12, tris=6500, tex=512)
    S.detail = lambda c: c.furn(230, 24, 2) * .0024
    S.fur = .12
    return S
