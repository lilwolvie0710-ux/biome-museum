"""Гиганты и особенные звери: слоны, носороги, бегемот, верблюд, кенгуру, коала, приматы, ленивец."""
import numpy as np
from core import Sculpt, mix, ss, hexc, solid
from quad import tune, quad, ear, horn, mouth, nostril, world2head
from registry import animal

HEAD = ("head", "muzzle", "chin", "cheek", "ear", "lid", "nose")


def wrinkles(c, f=9, amp=.006, seed=3, stretch=(1, 1, 1)):
    """Сетка трещин на коже (слон, носорог)."""
    a, b, _ = c.vor(f, seed, .95, warp=.05, wf=f * .4, stretch=stretch)
    a2, b2, _ = c.vor(f * 2.6, seed + 3, .95, stretch=stretch)
    return -(ss(.13, .0, b - a) * amp + ss(.16, .0, b2 - a2) * amp * .45)


# ---------------------------------------------------------------- слоны
def elephant_base(name, H, ears="african", tusk=1.0, hair=0.0, hump=0.0, vox=.0185, tris=13000, tusks4=False, headup=0.0, legfat=1.0):
    S = Sculpt(name, voxel=vox, tris=tris, tex=1024)
    E = dict(torso=[(-.54, .70, .09, .08, .12), (-.43, .74, .185, .155, .26), (-.16, .745, .235, .175, .32), (.12, .745, .240, .185, .33), (.33, .76, .195, .19, .30), (.45, .76, .13, .14, .20)],
             neck=[(.36, .80, .165, .17, .22), (.48, .835, .140, .145, .17), (.58, .86, .125, .13, .14)],
             fl=[(.150, .62, .32), (.158, .42, .29), (.152, .20, .315), (.150, .075, .315), (.150, .04, .335)],
             flr=[(.090, .150), (.086, .098), (.068, .072), (.066, .072), (.07, .08)],
             hl=[(.140, .62, -.40), (.160, .40, -.30), (.146, .19, -.42), (.146, .075, -.40), (.146, .04, -.38)],
             hlr=[(.105, .185), (.090, .112), (.066, .076), (.066, .074), (.07, .08)],
             tail=[(-.545, .80), (-.60, .66), (-.61, .48), (-.60, .36)], tailr=[.024, .015, .011, .016], foot="col", pad=(.076, .050, .086))
    f = tune(E, H, hump=hump, legfat=legfat)
    o = quad(S, f, toes=4, neckk=.14, shoulder=1.0)
    hy, hz = o[1] + headup * H, o[2]
    S.bone("jaw", "head", (0, hy - .10 * H, hz + .06 * H))
    S.bone("ear", "head", (.125 * H, hy + .03 * H, hz - .01 * H), mirror=True)
    tr = [(-.045, .130), (-.170, .205), (-.330, .245), (-.490, .245), (-.625, .235), (-.725, .262), (-.775, .325)]
    pr = "head"
    tb = []
    for i, (y, z) in enumerate(tr[:-1]):
        S.bone(f"trunk{i+1}", pr, (0, hy + y * H, hz + z * H))
        pr = f"trunk{i+1}"
        tb.append(pr)
    with S.at((0, hy, hz), scale=H):
        dome = 1.25 if hair else 1.0
        S.ell("skull", (0, .055, .035), (.122, .150 * dome, .135), bone="head", k=.08, tag="head")
        S.ell("skull", (.050, .125 * dome, .045), (.072, .075, .080), bone="head", k=.05, mirror=True, tag="head")
        S.ell("cheek", (.082, -.045, .055), (.060, .105, .085), bone="head", k=.06, mirror=True, tag="cheek")
        S.tube("trunk", [(0, .030, .095, .088, .075), (0, -.045, .140, .072, .068), (0, -.170, .205, .054, .056), (0, -.330, .245, .044, .045), (0, -.490, .245, .036, .037), (0, -.625, .235, .030, .031), (0, -.725, .262, .026, .026), (0, -.775, .325, .025, .022)],
               bone=["head", "head", "trunk1", "trunk2", "trunk3", "trunk4", "trunk5", "trunk6"], k=.05, tag="trunk", sub=36, cap=.5)
        S.cut("tip", (.009, -.783, .345), (.007, .010, .012), bone="trunk6", k=.004, mirror=True)
        S.tube("jaw", [(0, -.110, .045, .055, .045), (0, -.165, .120, .032, .030), (0, -.195, .165, .010, .012)], bone="jaw", k=.03, tag="chin")
        S.ell("tuskbase", (.066, -.085, .135), (.034, .045, .050), bone="head", k=.03, mirror=True, tag="cheek")
        if tusk:
            if hair:
                S.tube("tusk", [(.066, -.09, .145, .023, .023), (.098, -.24, .235, .022, .022), (.150, -.37, .400, .019, .019), (.158, -.37, .590, .015, .015), (.100, -.26, .710, .010, .010), (.035, -.16, .720, .003, .003)], bone="head", k=.006, mirror=True, sub=26)
            else:
                S.tube("tusk", [(.066, -.09, .145, .0175, .0175), (.084, -.175, .215, .0165, .0165), (.090, -.225, .310, .013, .013), (.078, -.225, .310 + .11 * tusk, .004, .004)], bone="head", k=.006, mirror=True, sub=16)
            if tusks4:
                S.tube("tusk", [(.090, -.06, .120, .022, .022), (.170, -.12, .240, .021, .021), (.235, -.12, .420, .017, .017), (.230, -.04, .600, .004, .004)], bone="head", k=.006, mirror=True, sub=16)
        S.eye((.106, .035, .098), .0115, look=(1, .05, .45), iris="#4a2f18", lid=.35, lidk=.5)
        # уши
        if ears == "african":
            pts = [(.115, .165, .005, .060, .010), (.185, .120, -.035, .125, .0095), (.215, .010, -.050, .150, .0090), (.195, -.105, -.040, .125, .0085), (.150, -.225, -.010, .050, .0080)]
            S.tube("ear", pts, bone=["ear"] * 5, k=.022, mirror=True, tag="ear", ref=(.62, .0, -.60), cap=.3, sub=22)
        else:
            q = .62 if hair else .9
            pts = [(.115, .110, .005, .040 * q, .011), (.150, .060, -.020, .080 * q, .010), (.160, -.030, -.025, .085 * q, .010), (.140, -.115, -.010, .035 * q, .009)]
            S.tube("ear", pts, bone=["ear"] * 4, k=.022, mirror=True, tag="ear", ref=(.62, .0, -.60), cap=.3, sub=18)
    S.o = (hy, hz)
    S.meta = dict(kind="elephant", headr=1.6 * H / 3, headz=.10 * H)
    return S


@animal
def elephant():
    H = 3.05
    S = elephant_base("elephant", H)

    def paint(c):
        n = c.noise(1.3, 3, 2)
        col = solid(c, "#857c74")
        col = mix(col, "#6b635c", ss(-.1, .5, n) * .6)
        col = mix(col, "#a39788", ss(.3, .95, c.n[:, 1]) * .35)
        col = mix(col, "#8f7663", ss(.30, .05, c.y / H) * .45)
        col = mix(col, "#b09584", c.tag("ear") * ss(.0, .6, c.n[:, 2]) * .35)
        col = mix(col, "#efe4cb", c.tag("tusk"))
        col = mix(col, "#c4b6a2", c.tag("hoof") * .8)
        col = mix(col, "#2e2824", c.tag("tail") * ss(.82, .92, c.t("tail")))
        cr = wrinkles(c, 15, 1.0, stretch=(1, 1.5, 1))
        return col * (1 + cr * .13 + .10 * c.noise(9, 3, 6))[:, None]
    S.paint = paint

    def det(c):
        h = (wrinkles(c, 15, .0045, stretch=(1, 1.5, 1)) - .012 * np.abs(c.noise(3.2, 3, 12, stretch=(1, .5, 1))) ** .8) * (1 - c.tag("tusk", "hoof"))
        t = c.tag("trunk")
        return h - t * np.abs(np.sin(c.s("trunk") * 34)) ** 6 * .008
    S.detail = det
    return S


@animal
def mammoth():
    H = 3.0
    S = elephant_base("mammoth", H, ears="small", hair=1, hump=.085, headup=.045, legfat=1.12, vox=.0195, tris=14000)
    hy, hz = S.o
    S.tube("skirt", [(0, .60 * H, -.50 * H, .12 * H, .14 * H, .24 * H), (0, .58 * H, -.16 * H, .245 * H, .14 * H, .35 * H), (0, .58 * H, .16 * H, .245 * H, .14 * H, .36 * H), (0, .62 * H, .42 * H, .16 * H, .14 * H, .28 * H)], bone=["hips", "spine", "chest", "neck1"], k=.06, tag="skirt", cap=.5)
    S.ell("skirt", (0, hy + .175 * H, hz + .03 * H), (.085 * H, .075 * H, .09 * H), bone="head", k=.05, tag="skirt")
    for nm, z in (("fleg", .32), ("hleg", -.40)):
        S.tube("skirt", [(.152 * H, .46 * H, z * H, .100 * H, .115 * H), (.152 * H, .28 * H, z * H, .092 * H, .098 * H), (.150 * H, .14 * H, z * H, .070 * H, .075 * H)], bone=[nm + "1", nm + "2", nm + "3"], k=.05, mirror=True, tag="skirt")

    def dsp(c):
        m = c.tag("skirt")
        return (c.noise(2.6, 3, 1, stretch=(1, .22, 1)) * .055 + np.abs(c.noise(6.5, 2, 7, stretch=(1, .18, 1))) * .05) * m
    S.disp = dsp

    def paint(c):
        n = c.noise(4, 3, 2, stretch=(1, .25, 1))
        col = solid(c, "#5e3f28")
        col = mix(col, "#3a2417", np.clip(ss(.75, .25, c.y / H) * .6 + n * .5, 0, 1))
        col = mix(col, "#84603f", ss(.95, 1.2, c.y / H) * .6)
        col = mix(col, "#52392a", c.tag("trunk") * .7)
        col = mix(col, "#ecdfc2", c.tag("tusk"))
        col = mix(col, "#8a7a66", c.tag("hoof") * .8)
        return col
    S.paint = paint

    def det(c):
        return (c.furn(26, 3.2, 2) * .016) * (1 - c.tag("tusk", "hoof")) * (.4 + .6 * c.tag("skirt", "torso")) - c.tag("trunk") * np.abs(np.sin(c.s("trunk") * 34)) ** 6 * .006
    S.detail = det
    S.fur = .22
    S.fur_hi, S.fur_lo = 90, 9
    return S


# ---------------------------------------------------------------- носороги
def rhino_base(name, H, woolly=False):
    S = Sculpt(name, voxel=.0125, tris=11000, tex=1024)
    R = dict(torso=[(-.72, .66, .09, .08, .12), (-.58, .70, .195, .155, .30), (-.22, .69, .255, .165, .38), (.14, .70, .260, .180, .39), (.42, .72, .215, .20, .35), (.58, .70, .15, .15, .24)],
             neck=[(.48, .72, .185, .19, .26), (.66, .71, .155, .165, .21), (.82, .68, .130, .14, .155)],
             fl=[(.165, .56, .42), (.175, .37, .36), (.165, .20, .39), (.165, .075, .39), (.165, .04, .42)],
             flr=[(.095, .165), (.080, .098), (.062, .066), (.062, .066), (.06, .06)],
             hl=[(.155, .60, -.54), (.180, .38, -.42), (.162, .21, -.58), (.162, .075, -.55), (.162, .04, -.52)],
             hlr=[(.115, .220), (.085, .115), (.056, .068), (.060, .066), (.06, .06)],
             tail=[(-.735, .74), (-.79, .62), (-.79, .46)], tailr=[.022, .014, .022], foot="col", pad=(.075, .042, .085))
    f = tune(R, H, hump=.05 if not woolly else .13)
    o = quad(S, f, toes=3, neckk=.15)
    p, s = (0, o[1] + .02 * H, o[2] - .02 * H), .62 * H
    with S.at(p, pitch=30, scale=s):
        S.bone("jaw", "head", (0, -.14, .10))
        S.bone("ear", "head", (.13, .20, -.02), mirror=True)
        S.ell("skull", (0, .03, .06), (.190, .195, .24), bone="head", k=.12, tag="head")
        S.tube("muzzle", [(0, .00, .22, .170, .125, .18), (0, -.02, .46, .142, .100, .175), (0, -.05, .72, .152, .100, .180), (0, -.085, .86, .135, .075, .125)], bone="head", k=.09, tag="muzzle", cap=.5)
        S.tube("jaw", [(0, -.20, .14, .14, .09), (0, -.225, .46, .110, .062), (0, -.215, .76, .110, .042)], bone="jaw", k=.04, tag="chin")
        nostril(S, (.108, -.055, .880), (.018, .026, .030))
        mouth(S, [(0, -.200, .95), (.10, -.200, .87), (.140, -.195, .70), (.145, -.165, .50)], .009)
        S.eye((.150, .030, .42), .021, look=(1, .1, .35), iris="#3a2516", lid=.3, lidk=.5)
        ear(S, (.125, .17, -.02), (.205, .40, -.05), .090, face=(.5, 0, 1), th=.22)
        if woolly:
            horn(S, [(0, .02, .72, .062, .115), (0, .26, .84, .052, .100), (0, .58, .87, .036, .075), (0, .92, .76, .009, .018)], k=.03, mirror=False, sub=18)
            horn(S, [(0, .06, .44, .052, .080), (0, .22, .47, .036, .052), (0, .36, .47, .008, .012)], k=.03, mirror=False)
        else:
            horn(S, [(0, .02, .72, .070, .085), (0, .20, .81, .052, .062), (0, .44, .85, .032, .040), (0, .66, .80, .007, .009)], k=.03, mirror=False, sub=18)
            horn(S, [(0, .06, .50, .058, .072), (0, .18, .54, .040, .048), (0, .32, .55, .008, .010)], k=.03, mirror=False)
    S.p, S.s, S.H = p, s, H
    S.meta = dict(kind="elephant", headr=1.35, headz=.2)
    return S


@animal
def rhino():
    H = 1.72
    S = rhino_base("rhino", H)

    def paint(c):
        n = c.noise(2.2, 3, 2)
        col = solid(c, "#8c847b")
        col = mix(col, "#716a62", ss(-.1, .5, n) * .6)
        col = mix(col, "#a4988a", ss(.35, .95, c.n[:, 1]) * .4)
        col = mix(col, "#8c7460", ss(.3, .04, c.y / H) * .5)
        col = mix(col, "#5b524a", c.tag("horn") * .85)
        col = mix(col, "#c0b19d", c.tag("hoof") * .7)
        return col * (1 + wrinkles(c, 24, 1.0) * .12 + .10 * c.noise(9, 3, 6))[:, None]
    S.paint = paint
    S.detail = lambda c: (wrinkles(c, 24, .0028) + c.noise(24, 2, 5) * .002) * (1 - c.tag("horn")) - .010 * ss(.035, .0, np.abs(c.z - (.30 * H + .05 * np.sin(c.y * 5)))) * c.tag("torso", "neck", "leg") * ss(.4, .6, c.y / H)
    return S


@animal
def woolly_rhino():
    H = 1.70
    S = rhino_base("woolly_rhino", H, True)
    S.tube("skirt", [(0, .60 * H, -.60 * H, .13 * H, .14 * H, .26 * H), (0, .58 * H, -.18 * H, .265 * H, .15 * H, .36 * H), (0, .58 * H, .20 * H, .265 * H, .16 * H, .38 * H), (0, .60 * H, .50 * H, .18 * H, .15 * H, .28 * H)], bone=["hips", "spine", "chest", "neck1"], k=.05, tag="skirt", cap=.5)

    def dsp(c):
        return (c.noise(4.5, 3, 1, stretch=(1, .25, 1)) * .035 + np.abs(c.noise(10, 2, 7, stretch=(1, .2, 1))) * .03) * c.tag("skirt")
    S.disp = dsp

    def paint(c):
        n = c.noise(6, 3, 2, stretch=(1, .3, 1))
        col = solid(c, "#6a4b30")
        col = mix(col, "#42291a", np.clip(ss(.75, .25, c.y / H) * .6 + n * .5, 0, 1))
        col = mix(col, "#8d6a48", ss(.9, 1.1, c.y / H) * .6)
        col = mix(col, "#4c443c", c.tag("horn") * .9)
        col = mix(col, "#8a7a66", c.tag("hoof") * .8)
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(42, 5, 2) * .009 * (1 - c.tag("horn", "hoof"))
    S.fur = .22
    S.fur_hi, S.fur_lo = 90, 9
    return S


# ---------------------------------------------------------------- бегемот
@animal
def hippo():
    H = 1.46
    S = Sculpt("hippo", voxel=.0125, tris=10500, tex=1024)
    f = dict(torso=[(-.88, .60, .10, .10, .16), (-.72, .64, .235, .20, .36), (-.28, .64, .315, .24, .44), (.16, .64, .315, .24, .44), (.48, .66, .26, .22, .38), (.66, .66, .18, .17, .26)],
             neck=[(.56, .68, .235, .21, .30), (.76, .69, .205, .19, .24), (.92, .70, .17, .17, .19)],
             fl=[(.20, .44, .44), (.21, .30, .39), (.20, .17, .42), (.20, .07, .42), (.20, .04, .46)],
             flr=[(.11, .17), (.088, .10), (.072, .078), (.070, .075), (.07, .07)],
             hl=[(.19, .46, -.62), (.21, .31, -.50), (.195, .17, -.66), (.195, .07, -.63), (.195, .04, -.59)],
             hlr=[(.13, .22), (.095, .12), (.068, .078), (.070, .075), (.07, .07)],
             tail=[(-.90, .72), (-.96, .60), (-.96, .48)], tailr=[.03, .02, .016], foot="col", pad=(.082, .042, .095))
    o = quad(S, tune(f, H), toes=4, neckk=.16)
    p, s = (0, o[1] + .02 * H, o[2] - .02 * H), .68 * H
    with S.at(p, pitch=20, scale=s):
        S.bone("jaw", "head", (0, -.14, .06))
        S.bone("ear", "head", (.17, .20, -.02), mirror=True)
        S.ell("skull", (0, .03, .06), (.215, .200, .24), bone="head", k=.12, tag="head")
        S.tube("muzzle", [(0, .00, .20, .195, .145, .19), (0, -.02, .44, .182, .125, .205), (0, -.035, .68, .228, .140, .215), (0, -.055, .83, .212, .115, .165)], bone="head", k=.09, tag="muzzle", cap=.6)
        S.ell("lip", (.118, -.105, .75), (.110, .140, .130), bone="head", k=.06, mirror=True, tag="muzzle")
        S.tube("jaw", [(0, -.22, .08, .18, .10), (0, -.275, .42, .165, .080), (0, -.270, .72, .180, .068)], bone="jaw", k=.05, tag="chin")
        S.ell("nosb", (.080, .085, .80), (.050, .040, .055), bone="head", k=.04, mirror=True, tag="muzzle")
        nostril(S, (.082, .112, .825), (.026, .016, .020))
        mouth(S, [(0, -.245, .97), (.13, -.245, .89), (.215, -.225, .72), (.200, -.205, .50), (.205, -.13, .28)], .010)
        S.ell("eyeb", (.122, .128, .29), (.056, .056, .080), bone="head", k=.05, mirror=True, tag="head")
        S.eye((.156, .148, .325), .019, look=(.9, .25, .45), iris="#5a3a20", lid=.35, lidk=.5)
        ear(S, (.155, .18, -.02), (.240, .30, -.04), .060, face=(.5, .2, 1), th=.30, round_=True)

    def paint(c):
        n = c.noise(2.0, 3, 2)
        col = solid(c, "#75646a")
        col = mix(col, "#5d4f56", ss(.0, .95, c.n[:, 1]) * .6)
        pk = c.belly(.2, -.6)
        col = mix(col, "#c19a92", pk * .75)
        hz, hy = (c.z - p[2]) / s, (c.y - p[1]) / s
        col = mix(col, "#c39c93", c.tag("muzzle", "chin") * ss(.02, -.18, hy + .15 * hz) * .7)
        col = mix(col, "#c39c93", c.near((.165 * s, p[1] + .06 * s, p[2] + .37 * s), .07 * s, .8) * .5)
        col = mix(col, "#8c7a7c", ss(-.05, .45, n) * .3)
        col = mix(col, "#b9a393", c.tag("hoof") * .6)
        return col
    S.paint = paint
    S.detail = lambda c: wrinkles(c, 11, .0025) + c.noise(40, 2, 3) * .0008
    S.meta = dict(kind="elephant", headr=1.3, headz=.35)
    return S


# ---------------------------------------------------------------- верблюд
@animal
def camel():
    H = 1.85
    S = Sculpt("camel", voxel=.0125, tris=11000, tex=1024)
    f = dict(torso=[(-.44, .78, .045, .04, .06), (-.36, .80, .095, .075, .14), (-.14, .79, .135, .085, .17), (.08, .78, .145, .095, .22), (.26, .78, .120, .095, .24), (.37, .77, .075, .07, .15)],
             neck=[(.30, .76, .078, .09, .15), (.46, .70, .058, .066, .085), (.60, .76, .050, .055, .068), (.70, .92, .044, .050, .055), (.74, 1.06, .042, .046, .046)],
             fl=[(.092, .70, .28), (.098, .53, .23), (.088, .295, .26), (.088, .085, .255), (.088, .03, .275)],
             flr=[(.050, .100), (.044, .058), (.036, .037), (.025, .028), (.03, .03)],
             hl=[(.088, .74, -.32), (.105, .53, -.22), (.088, .315, -.40), (.088, .085, -.36), (.088, .03, -.34)],
             hlr=[(.060, .125), (.048, .066), (.029, .040), (.025, .029), (.03, .03)],
             tail=[(-.45, .82), (-.50, .70), (-.50, .56)], tailr=[.016, .012, .020], foot="hoof2", hoof=(.052, .026, .060))
    o = quad(S, tune(f, H), neckk=.10)
    S.ell("hump", (0, .925 * H, -.05 * H), (.098 * H, .165 * H, .205 * H), bone="spine", k=.20 * H, tag="hump")
    p, s = (0, o[1] + .015 * H, o[2] - .0 * H), .27 * H
    with S.at(p, pitch=12, scale=s):
        S.bone("jaw", "head", (0, -.12, .12))
        S.bone("ear", "head", (.11, .14, .02), mirror=True)
        S.ell("skull", (0, .02, .13), (.150, .160, .22), bone="head", k=.09, tag="head")
        S.tube("muzzle", [(0, -.01, .26, .125, .11, .15), (0, -.03, .54, .085, .075, .10), (0, -.045, .80, .082, .070, .085)], bone="head", k=.07, tag="muzzle", cap=.7)
        S.ell("lip", (.032, -.095, .875), (.052, .075, .062), bone="head", k=.03, mirror=True, tag="muzzle")
        S.tube("jaw", [(0, -.14, .14, .105, .07), (0, -.155, .50, .064, .045), (0, -.165, .80, .060, .045)], bone="jaw", k=.03, tag="chin")
        nostril(S, (.040, -.018, .905), (.012, .008, .030))
        mouth(S, [(0, -.145, .94), (.05, -.140, .88), (.078, -.125, .74), (.085, -.10, .55)], .009)
        S.ell("brow", (.105, .100, .30), (.048, .034, .09), bone="head", k=.04, mirror=True, tag="head")
        S.eye((.128, .055, .32), .038, look=(1, .05, .35), iris="#2a1810", pupil="flat", lid=.45)
        ear(S, (.10, .13, .02), (.17, .25, -.04), .050, face=(.4, .1, 1), th=.34, round_=True)

    def paint(c):
        n = c.noise(5, 3, 3)
        col = solid(c, "#c79f6b")
        col = mix(col, "#a87f4d", ss(.2, 1, c.n[:, 1] + n * .3) * .4)
        col = mix(col, "#95693d", np.clip(c.tag("hump") * ss(.95, 1.06, c.y / H) + n * .1, 0, 1) * .8)
        col = mix(col, "#a67a49", c.tag("neck") * c.belly(.2, -.5) * .6)
        col = mix(col, "#dcc196", c.belly(-.3, -.9) * .5)
        col = mix(col, "#8a6a48", c.tag("tail") * ss(.7, .9, c.t("tail")))
        col = mix(col, "#7c6650", c.tag("hoof") * .7)
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(80, 8, 2) * .004 * (.4 + c.tag("hump", "neck")) - c.tag("leg") * 0
    S.fur = .12
    S.meta = dict(kind="hoof", headr=1.0, headz=.18)
    return S


# ---------------------------------------------------------------- сумчатые
@animal
def kangaroo():
    H = 1.45
    S = Sculpt("kangaroo", voxel=.0095, tris=9500, tex=1024)
    f = dict(torso=[(-.20, .36, .07, .07, .08), (-.13, .44, .130, .115, .13), (-.03, .56, .125, .115, .13), (.07, .69, .098, .085, .10), (.14, .79, .078, .065, .08), (.18, .84, .050, .045, .055)],
             neck=[(.13, .80, .058, .055, .062), (.19, .89, .046, .046, .048), (.22, .965, .042, .042, .042)],
             fl=[(.080, .795, .155), (.098, .690, .150), (.082, .585, .235), (.074, .530, .285), (.070, .510, .305)],
             flr=[(.032, .046), (.022, .026), (.014, .016), (.012, .013), (.012, .012)],
             hl=[(.100, .420, -.09), (.135, .330, .130), (.105, .175, -.145), (.105, .045, .010), (.105, .025, .080)],
             hlr=[(.075, .135), (.052, .068), (.024, .030), (.022, .022), (.024, .018)],
             tail=[(-.22, .36), (-.36, .19), (-.52, .085), (-.72, .045), (-.92, .035)], tailr=[.080, .064, .050, .036, .016], paw=(.018, .012, .026), foot="paw", hands=True)
    f = tune(f, H)
    o = quad(S, f, toes=3, neckk=.08, tailk=1.4)
    # длинная стопа
    S.tube("foot", [(.105 * H, .030 * H, -.13 * H, .022 * H, .024 * H), (.105 * H, .026 * H, .05 * H, .028 * H, .022 * H), (.105 * H, .020 * H, .20 * H, .024 * H, .016 * H), (.105 * H, .012 * H, .265 * H, .006 * H, .008 * H)], bone=["hleg3", "hleg4", "hleg4", "hleg4"], k=.02 * H, mirror=True, tag="paw")
    S.ell("pouch", (0, .50 * H, .085 * H), (.075 * H, .085 * H, .06 * H), bone="spine", k=.06, tag="torso")
    p, s = (0, o[1] + .012 * H, o[2] + .0 * H), .185 * H
    with S.at(p, pitch=20, scale=s):
        S.bone("jaw", "head", (0, -.12, .12))
        S.bone("ear", "head", (.12, .16, -.02), mirror=True)
        S.ell("skull", (0, .03, .13), (.205, .205, .27), bone="head", k=.10, tag="head")
        S.tube("muzzle", [(0, -.03, .30, .155, .13, .15), (0, -.07, .58, .105, .095, .10), (0, -.085, .82, .088, .078, .075)], bone="head", k=.08, tag="muzzle", cap=.8)
        S.tube("jaw", [(0, -.16, .16, .12, .07), (0, -.185, .52, .068, .045), (0, -.170, .74, .05, .036)], bone="jaw", k=.03, tag="chin")
        S.ell("nose", (0, -.055, .905), (.060, .042, .036), bone="head", k=.014, tag="nose")
        nostril(S, (.030, -.055, .935), (.014, .011, .016))
        mouth(S, [(0, -.14, .90), (.05, -.145, .82), (.08, -.13, .62)], .008)
        S.eye((.158, .065, .36), .050, look=(1, .1, .45), iris="#2a1810", pupil="big", lid=.2)
        ear(S, (.12, .17, -.01), (.27, .70, -.05), .115, face=(.45, 0, 1), th=.22)

    def paint(c):
        col = solid(c, "#b0774d")
        col = mix(col, "#935c37", ss(-.1, -.9, c.n[:, 2]) * .4 + 0 * c.x)
        fr = np.clip(c.tag("torso", "neck") * ss(.15, .75, c.n[:, 2] - .25 * c.n[:, 1]), 0, 1)
        col = mix(col, "#e9d9bd", fr)
        col = mix(col, "#e2cfae", c.tag("chin", "muzzle") * ss(.0, -.4, c.n[:, 1]) * .9)
        col = mix(col, "#d9c09c", c.tag("leg") * .35)
        col = mix(col, "#4a3428", np.clip(c.tag("paw", "toe") * .85 + c.tag("tail") * ss(.7, 1, c.t("tail")) * .6, 0, 1))
        col = mix(col, "#201815", ss(.4, .7, c.tag("nose")))
        col = mix(col, "#e6c8b0", c.tag("ear") * ss(.2, .8, c.n[:, 2]) * .5)
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(150, 14, 2) * .0014
    S.fur = .12
    S.meta = dict(kind="roo", headr=.6, headz=.10)
    return S


@animal
def koala():
    """Сидит, обхватив ветку (ветка — при z≈.2)."""
    S = Sculpt("koala", voxel=.0062, tris=8000, tex=768)
    S.size = .62
    S.bone("root", None, (0, .17, 0))
    S.bone("hips", "root", (0, .15, -.02))
    S.bone("spine", "root", (0, .26, -.02))
    S.bone("chest", "spine", (0, .36, 0))
    S.bone("neck1", "chest", (0, .43, .02))
    S.bone("neck2", "neck1", (0, .46, .03))
    S.bone("head", "neck2", (0, .49, .04))
    S.bone("jaw", "head", (0, .47, .10))
    S.bone("ear", "head", (.085, .60, .03), mirror=True)
    S.bone("fleg1", "chest", (.09, .38, .04), mirror=True)
    S.bone("fleg2", "fleg1", (.13, .30, .10), mirror=True)
    S.bone("fleg3", "fleg2", (.06, .34, .20), mirror=True)
    S.bone("hleg1", "hips", (.09, .16, .02), mirror=True)
    S.bone("hleg2", "hleg1", (.14, .17, .13), mirror=True)
    S.bone("hleg3", "hleg2", (.07, .10, .20), mirror=True)
    S.tube("torso", [(0, .10, -.03, .115, .11, .10), (0, .20, -.035, .135, .12, .12), (0, .32, -.015, .118, .105, .10), (0, .41, .01, .085, .075, .07)], bone=["hips", "spine", "chest", "neck1"], k=.05, tag="torso", ref=(1, 0, 0))
    S.tube("neck", [(0, .39, .01, .075, .07, .07), (0, .48, .035, .075, .07, .07)], bone=["chest", "head"], k=.05)
    S.tube("arm", [(.085, .385, .03, .045, .050), (.130, .300, .100, .038, .040), (.095, .315, .165, .031, .031), (.050, .345, .215, .027, .025)], bone=["fleg1", "fleg2", "fleg2", "fleg3"], k=.03, mirror=True, tag="leg")
    S.tube("thigh", [(.085, .150, .01, .060, .070), (.140, .165, .120, .050, .052), (.105, .120, .175, .036, .036), (.055, .090, .215, .030, .026)], bone=["hleg1", "hleg2", "hleg2", "hleg3"], k=.035, mirror=True, tag="leg")
    for (x, y, z, b) in ((.040, .345, .225, "fleg3"), (.045, .088, .225, "hleg3")):
        for i in range(3):
            S.tube("claw", [(x - .004, y + .014 - i * .014, z + .014, .0065, .0065), (x - .026, y + .010 - i * .014, z + .024, .002, .002)], bone=b, k=.004, mirror=True, tag="claw")
    with S.at((0, .505, .045), pitch=6, scale=.225):
        S.ell("skull", (0, .10, .08), (.40, .36, .36), bone="head", k=.10, tag="head")
        S.ell("cheek", (.18, -.08, .16), (.20, .18, .20), bone="head", k=.12, mirror=True, tag="cheek")
        S.ell("muzzle", (0, -.10, .30), (.20, .15, .16), bone="head", k=.10, tag="muzzle")
        S.tube("jaw", [(0, -.21, .14, .16, .08), (0, -.225, .32, .09, .05)], bone="jaw", k=.05, tag="chin")
        S.tube("nose", [(0, .115, .405, .070, .055), (0, .00, .465, .095, .055), (0, -.085, .465, .075, .045)], bone="head", k=.03, tag="nose", cap=.6)
        nostril(S, (.045, -.075, .505), (.022, .015, .02))
        mouth(S, [(0, -.175, .46), (.07, -.185, .43), (.13, -.17, .36)], .010)
        S.eye((.175, .11, .375), .050, look=(.45, .05, .9), iris="#6b4522", lid=.25)
        ear(S, (.30, .24, .02), (.52, .50, .00), .20, face=(.25, 0, 1), th=.30, round_=True)
    S.disp = lambda c: np.abs(c.noise(70, 2, 3)) * .012 * c.tag("ear")

    def paint(c):
        col = solid(c, "#8d8c8c")
        col = mix(col, "#a5a2a0", ss(-.2, .8, c.noise(12, 3, 2)) * .5)
        col = mix(col, "#efece6", np.clip(c.tag("torso", "neck") * ss(.2, .8, c.n[:, 2]) + c.tag("chin") * .9, 0, 1))
        col = mix(col, "#efeae4", c.tag("ear") * ss(.0, .7, c.n[:, 2]) * .9)
        col = mix(col, "#221d1c", ss(.4, .65, c.tag("nose")))
        col = mix(col, "#2a2422", c.tag("claw"))
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(260, 30, 2) * .0014
    S.fur = .16
    S.meta = dict(kind="sit", headr=.42, headz=.05)
    return S


# ---------------------------------------------------------------- приматы и ленивец
@animal
def gorilla():
    H = 1.35
    S = Sculpt("gorilla", voxel=.0100, tris=10500, tex=1024)
    f = dict(torso=[(-.44, .40, .10, .10, .13), (-.34, .47, .185, .15, .20), (-.12, .60, .215, .17, .24), (.10, .73, .245, .17, .24), (.24, .82, .215, .15, .19), (.33, .87, .13, .11, .13)],
             neck=[(.24, .85, .145, .13, .14), (.34, .92, .115, .11, .11), (.40, .97, .10, .10, .10)],
             fl=[(.215, .80, .20), (.270, .52, .165), (.250, .23, .255), (.245, .075, .275), (.245, .035, .32)],
             flr=[(.105, .125), (.074, .082), (.054, .056), (.050, .050), (.05, .04)],
             hl=[(.145, .46, -.36), (.205, .30, -.16), (.165, .13, -.34), (.165, .045, -.27), (.165, .03, -.20)],
             hlr=[(.115, .160), (.080, .092), (.048, .055), (.045, .050), (.045, .035)],
             tail=[(-.45, .42), (-.47, .40)], tailr=[.05, .04], paw=(.055, .038, .072), foot="paw")
    o = quad(S, tune(f, H), toes=4, neckk=.10)
    p, s = (0, o[1] + .03 * H, o[2] + .01 * H), .34
    with S.at(p, pitch=10, scale=s):
        S.bone("jaw", "head", (0, -.16, .10))
        S.bone("ear", "head", (.27, .05, .05), mirror=True)
        S.ell("skull", (0, .08, .06), (.30, .30, .34), bone="head", k=.12, tag="head")
        S.tube("crest", [(0, .30, .22, .10, .06), (0, .46, .02, .11, .10), (0, .36, -.20, .12, .12)], bone="head", k=.14, tag="head")
        S.ell("face", (0, -.03, .28), (.215, .23, .14), bone="head", k=.09, tag="face")
        S.tube("brow", [(.02, .125, .385, .06, .055), (.13, .125, .365, .06, .058), (.21, .085, .28, .035, .045)], bone="head", k=.04, mirror=True, tag="face")
        S.ell("muzzle", (0, -.17, .34), (.175, .150, .165), bone="head", k=.09, tag="face")
        S.tube("jaw", [(0, -.29, .16, .17, .08), (0, -.30, .36, .115, .055)], bone="jaw", k=.05, tag="face")
        S.ell("nose", (.045, -.065, .465), (.062, .045, .045), bone="head", k=.03, mirror=True, tag="face")
        nostril(S, (.040, -.075, .505), (.026, .018, .02))
        mouth(S, [(0, -.235, .505), (.08, -.24, .475), (.15, -.225, .38)], .010)
        S.eye((.105, .050, .395), .036, look=(.25, .0, 1), iris="#4a2814", lid=.35)
        ear(S, (.27, .03, .04), (.345, .09, .01), .055, face=(.9, 0, .6), th=.35, round_=True)
    S.ell("pec", (.09 * H, .74 * H, .25 * H), (.11 * H, .10 * H, .07 * H), bone="chest", k=.05, mirror=True, tag="pec")

    def paint(c):
        n = c.noise(9, 3, 2, stretch=(1, .5, 1))
        col = solid(c, "#2c2a2b")
        col = mix(col, "#454142", ss(-.1, .6, n) * .5)
        sil = c.tag("torso") * ss(.12, -.05, c.z / H) * ss(.05, .7, c.n[:, 1] + .2)
        col = mix(col, "#a3a19e", sil * .85)
        col = mix(col, "#27211f", np.clip(c.tag("face") + c.tag("pec") * .7 + c.tag("paw", "toe") * .9 + c.tag("ear"), 0, 1))
        col = mix(col, "#5a3a2a", c.tag("head") * ss(.2, .36, (c.y - p[1]) / s) * .5)
        return col
    S.paint = paint
    S.detail = lambda c: (c.furn(95, 9, 2) * .0045) * (1 - c.tag("face", "paw", "toe", "ear")) + c.noise(90, 2, 4) * .0006
    S.fur = .22
    S.meta = dict(kind="ape", headr=.85, headz=.10)
    return S


@animal
def sloth():
    """Висит под веткой: ветка проходит вдоль z на высоте y≈0; тело ниже нуля."""
    S = Sculpt("sloth", voxel=.0062, tris=8000, tex=768)
    S.size = .60
    S.bone("root", None, (0, -.36, 0))
    S.bone("hips", "root", (0, -.36, -.16))
    S.bone("spine", "root", (0, -.38, 0))
    S.bone("chest", "spine", (0, -.37, .14))
    S.bone("neck1", "chest", (0, -.33, .24))
    S.bone("neck2", "neck1", (0, -.31, .29))
    S.bone("head", "neck2", (0, -.29, .33))
    S.bone("jaw", "head", (0, -.27, .38))
    S.bone("fleg1", "chest", (.085, -.33, .17), mirror=True)
    S.bone("fleg2", "fleg1", (.105, -.17, .20), mirror=True)
    S.bone("fleg3", "fleg2", (.035, -.03, .20), mirror=True)
    S.bone("hleg1", "hips", (.080, -.33, -.17), mirror=True)
    S.bone("hleg2", "hleg1", (.100, -.18, -.20), mirror=True)
    S.bone("hleg3", "hleg2", (.035, -.03, -.20), mirror=True)
    S.tube("torso", [(0, -.355, -.24, .085, .07, .08), (0, -.385, -.12, .115, .10, .10), (0, -.395, .03, .115, .10, .10), (0, -.375, .16, .098, .085, .085), (0, -.345, .23, .068, .06, .06)], bone=["hips", "hips", "spine", "chest", "neck1"], k=.04, tag="torso")
    S.tube("neck", [(0, -.35, .20, .062, .06, .06), (0, -.295, .32, .056, .055, .055)], bone=["chest", "head"], k=.04)
    for nm, z in (("fleg", .18), ("hleg", -.18)):
        S.tube(nm, [(.080, -.335, z, .046, .050), (.105, -.180, z + .015, .036, .036), (.062, -.060, z + .01, .029, .029), (.030, -.012, z, .024, .024)], bone=[nm + "1", nm + "2", nm + "2", nm + "3"], k=.03, mirror=True, tag="leg")
        for i in range(3):
            zz = z + (i - 1) * .017
            S.tube("claw", [(.028, .002, zz, .0065, .0065), (.012, .030, zz, .006, .006), (-.014, .032, zz, .005, .005), (-.028, .010, zz, .002, .002)], bone=nm + "3", k=.004, mirror=True, tag="claw", sub=8)
    # голова «улыбается», повёрнута к зрителю (лицо вбок-вниз)
    with S.at((0, -.285, .345), pitch=35, scale=.19):
        S.ell("skull", (0, .02, .10), (.36, .34, .34), bone="head", k=.10, tag="head")
        S.ell("face", (0, -.03, .28), (.27, .24, .20), bone="head", k=.08, tag="face")
        S.ell("muzzle", (0, -.10, .42), (.16, .12, .12), bone="head", k=.07, tag="muzzle")
        S.ell("nose", (0, -.045, .52), (.075, .052, .045), bone="head", k=.025, tag="nose")
        nostril(S, (.032, -.05, .56), (.016, .012, .02))
        mouth(S, [(0, -.165, .535), (.09, -.165, .50), (.18, -.115, .38)], .011)
        S.eye((.140, .045, .425), .042, look=(.35, .05, .95), iris="#2a1810", pupil="big", lid=.35)

    def paint(c):
        n = c.noise(20, 3, 2, stretch=(1, 1, .4))
        col = solid(c, "#8b7a5f")
        col = mix(col, "#6b5b43", ss(-.2, .5, n) * .6)
        col = mix(col, "#7f8a55", c.belly(.0, -.8) * ss(-.1, .4, c.noise(9, 3, 8)) * .65)
        f = c.tag("face", "muzzle")
        col = mix(col, "#d9c7a3", f)
        with_ = c.near((.165 * .19, -.285 + .0, .345 + .0), .0, .5) * 0
        ex = S.eyes[0]["c"] if S.eyes else np.zeros(3)
        d = np.linalg.norm((np.stack([np.abs(c.x), c.y, c.z], 1) - ex) / np.array([1.9, .9, 1.2]), axis=1) / .19
        col = mix(col, "#4a3a2a", ss(.115, .075, d) * .9)
        col = mix(col, "#2a211d", ss(.4, .65, c.tag("nose")))
        col = mix(col, "#cbbd9d", c.tag("claw"))
        return col
    S.paint = paint
    S.detail = lambda c: c.furn(190, 14, 2) * .0028 * (1 - .7 * c.tag("face", "muzzle", "nose"))
    S.fur = .24
    S.meta = dict(kind="hang", headr=.40, headz=.04)
    return S
