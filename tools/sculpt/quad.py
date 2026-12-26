"""Четвероногие: общий скелет, торс, ноги, уши, рога. Пропорции — в долях высоты в холке."""
import copy
import numpy as np
from core import Sculpt, mix, ss, hexc, solid

# ---------------------------------------------------------------- семейства
# torso: (z, y, бок, вверх, вниз) от крупа к груди; neck — от груди к затылку (последняя точка — голова)
# ноги: суставы (x, y, z); радиусы (бок, вперёд) для точек цепочки
CAT = dict(
    torso=[(-.56, .80, .075, .060, .08), (-.44, .815, .135, .095, .19), (-.18, .80, .140, .090, .195), (.09, .80, .158, .100, .255),
           (.31, .815, .155, .120, .285), (.44, .80, .115, .095, .20)],
    neck=[(.34, .85, .128, .105, .19), (.52, .93, .105, .095, .13), (.68, 1.00, .092, .085, .095)],
    fl=[(.112, .72, .36), (.128, .52, .27), (.118, .255, .315), (.118, .075, .305), (.118, .04, .37)],
    flr=[(.066, .125), (.064, .084), (.047, .052), (.044, .046), (.044, .036)],
    hl=[(.100, .77, -.42), (.132, .52, -.28), (.114, .275, -.53), (.114, .072, -.485), (.114, .04, -.42)],
    hlr=[(.080, .165), (.066, .092), (.037, .046), (.039, .042), (.042, .036)],
    tail=[(-.56, .83), (-.70, .72), (-.80, .52), (-.88, .36), (-1.00, .32)], tailr=[.042, .032, .026, .022, .020],
    paw=(.060, .042, .080), foot="paw")

DOG = dict(
    torso=[(-.54, .84, .055, .05, .06), (-.42, .85, .100, .085, .15), (-.16, .82, .112, .082, .175), (.10, .80, .128, .095, .23),
           (.31, .81, .120, .115, .25), (.45, .80, .085, .090, .16)],
    neck=[(.35, .86, .095, .09, .14), (.50, .98, .078, .075, .10), (.62, 1.09, .070, .068, .075)],
    fl=[(.090, .72, .34), (.095, .50, .23), (.088, .24, .28), (.088, .065, .27), (.088, .035, .33)],
    flr=[(.050, .095), (.042, .056), (.026, .030), (.026, .028), (.028, .024)],
    hl=[(.080, .79, -.40), (.100, .52, -.26), (.088, .29, -.53), (.088, .065, -.48), (.088, .035, -.42)],
    hlr=[(.062, .125), (.044, .062), (.022, .030), (.024, .027), (.026, .024)],
    tail=[(-.54, .86), (-.68, .78), (-.80, .62), (-.88, .44), (-.92, .30)], tailr=[.035, .050, .060, .055, .020],
    paw=(.036, .030, .054), foot="paw")

BEAR = dict(
    torso=[(-.66, .72, .10, .08, .12), (-.52, .76, .195, .14, .26), (-.22, .77, .215, .15, .29), (.10, .79, .225, .16, .32),
           (.36, .84, .20, .17, .32), (.54, .80, .15, .14, .24)],
    neck=[(.40, .82, .17, .15, .20), (.60, .84, .145, .13, .16), (.78, .86, .115, .105, .115)],
    fl=[(.155, .66, .40), (.165, .44, .32), (.155, .20, .37), (.155, .07, .37), (.155, .045, .46)],
    flr=[(.095, .160), (.085, .105), (.072, .076), (.070, .070), (.070, .050)],
    hl=[(.145, .66, -.48), (.175, .42, -.36), (.150, .20, -.56), (.150, .07, -.56), (.150, .045, -.42)],
    hlr=[(.115, .200), (.095, .115), (.070, .076), (.070, .072), (.070, .050)],
    tail=[(-.68, .74), (-.74, .70)], tailr=[.05, .035], paw=(.082, .050, .125), foot="paw")

DEER = dict(
    torso=[(-.50, .86, .055, .05, .06), (-.39, .87, .105, .085, .16), (-.12, .84, .120, .085, .18), (.13, .84, .125, .095, .22),
           (.31, .87, .100, .110, .24), (.43, .85, .070, .080, .14)],
    neck=[(.34, .92, .075, .080, .14), (.48, 1.09, .058, .062, .095), (.58, 1.25, .050, .055, .062)],
    fl=[(.080, .76, .33), (.085, .58, .23), (.075, .33, .275), (.075, .105, .265), (.075, .035, .30)],
    flr=[(.045, .095), (.036, .055), (.021, .026), (.018, .021), (.021, .024)],
    hl=[(.080, .82, -.36), (.095, .60, -.23), (.078, .36, -.46), (.078, .105, -.40), (.078, .035, -.37)],
    hlr=[(.058, .130), (.045, .072), (.019, .030), (.018, .022), (.021, .024)],
    tail=[(-.50, .88), (-.56, .80), (-.57, .73)], tailr=[.025, .028, .012], foot="hoof2", hoof=(.026, .035, .042))

BULL = dict(
    torso=[(-.56, .80, .080, .07, .09), (-.44, .83, .150, .10, .24), (-.16, .81, .185, .10, .30), (.12, .82, .190, .13, .32),
           (.33, .87, .150, .15, .34), (.48, .82, .105, .11, .22)],
    neck=[(.38, .86, .105, .12, .21), (.54, .90, .085, .095, .16), (.68, .93, .075, .080, .10)],
    fl=[(.120, .66, .36), (.125, .46, .28), (.115, .255, .31), (.115, .085, .30), (.115, .035, .335)],
    flr=[(.065, .125), (.052, .070), (.035, .038), (.030, .033), (.035, .040)],
    hl=[(.115, .74, -.42), (.135, .50, -.29), (.115, .29, -.49), (.115, .085, -.45), (.115, .035, -.42)],
    hlr=[(.080, .165), (.060, .085), (.032, .044), (.030, .034), (.035, .040)],
    tail=[(-.57, .84), (-.63, .70), (-.63, .48), (-.62, .30)], tailr=[.026, .018, .015, .030], foot="hoof2", hoof=(.042, .040, .058))

HORSE = dict(
    torso=[(-.55, .83, .075, .07, .09), (-.43, .86, .150, .105, .20), (-.15, .84, .155, .085, .22), (.12, .84, .160, .100, .25),
           (.32, .88, .125, .120, .27), (.46, .84, .090, .095, .19)],
    neck=[(.36, .92, .085, .105, .19), (.52, 1.08, .062, .085, .125), (.64, 1.24, .052, .065, .075)],
    fl=[(.105, .70, .36), (.110, .52, .26), (.098, .285, .30), (.098, .095, .29), (.098, .035, .33)],
    flr=[(.058, .115), (.048, .066), (.032, .036), (.025, .030), (.033, .038)],
    hl=[(.105, .77, -.40), (.125, .54, -.27), (.100, .325, -.50), (.100, .095, -.45), (.100, .035, -.41)],
    hlr=[(.078, .160), (.058, .085), (.028, .044), (.025, .030), (.033, .038)],
    tail=[(-.56, .88), (-.64, .76), (-.67, .52), (-.66, .28)], tailr=[.030, .040, .048, .022], foot="hoof1", hoof=(.042, .040, .052))

PIG = dict(
    torso=[(-.56, .72, .07, .06, .08), (-.43, .74, .155, .12, .25), (-.14, .73, .180, .13, .30), (.14, .74, .185, .15, .31),
           (.36, .76, .150, .16, .30), (.50, .72, .11, .12, .20)],
    neck=[(.42, .74, .13, .15, .20), (.56, .73, .115, .13, .16), (.70, .70, .095, .10, .115)],
    fl=[(.115, .54, .36), (.120, .38, .29), (.110, .21, .32), (.110, .075, .31), (.110, .035, .345)],
    flr=[(.070, .110), (.050, .060), (.032, .036), (.028, .030), (.030, .034)],
    hl=[(.110, .58, -.42), (.130, .40, -.31), (.112, .24, -.47), (.112, .075, -.43), (.112, .035, -.40)],
    hlr=[(.080, .150), (.055, .075), (.030, .038), (.028, .030), (.030, .034)],
    tail=[(-.58, .76), (-.64, .66), (-.65, .54)], tailr=[.018, .013, .018], foot="hoof2", hoof=(.036, .036, .048))

RODENT = dict(
    torso=[(-.80, .46, .10, .08, .12), (-.62, .54, .24, .20, .30), (-.25, .60, .29, .24, .36), (.15, .60, .27, .22, .35),
           (.45, .60, .20, .18, .28), (.62, .58, .14, .14, .18)],
    neck=[(.45, .62, .18, .17, .22), (.65, .66, .15, .15, .17), (.82, .70, .13, .13, .13)],
    fl=[(.16, .46, .46), (.18, .30, .40), (.17, .16, .46), (.17, .06, .47), (.17, .035, .55)],
    flr=[(.085, .12), (.065, .075), (.045, .050), (.042, .045), (.045, .035)],
    hl=[(.17, .46, -.48), (.24, .32, -.30), (.20, .18, -.52), (.20, .06, -.50), (.20, .035, -.34)],
    hlr=[(.13, .22), (.10, .13), (.045, .06), (.045, .055), (.05, .035)],
    tail=[(-.82, .44), (-.95, .38)], tailr=[.05, .03], paw=(.055, .035, .10), foot="paw")

FAM = dict(cat=CAT, dog=DOG, bear=BEAR, deer=DEER, bull=BULL, horse=HORSE, pig=PIG, rodent=RODENT)


def tune(fam, H=1.0, hump=0.0, leg=1.0, fat=1.0, legfat=1.0, long=1.0, neck=1.0, **over):
    """Копия семейства с поправками пропорций. leg — длина ног, long — длина торса."""
    f = copy.deepcopy(FAM[fam] if isinstance(fam, str) else fam)
    if not np.isscalar(neck):  # передан список точек шеи
        over["neck"], neck = neck, 1.0
    for k, v in over.items():
        f[k] = copy.deepcopy(v)
    dy = (leg - 1) * 0.55
    f["torso"] = [(z * long, y + dy, a * fat, b * (0.5 + 0.5 * fat), c * fat) for z, y, a, b, c in f["torso"]] if "torso" not in over else f["torso"]
    if hump:
        f["torso"] = [(z, y, a, b + hump * np.exp(-((z - .24) / .21) ** 2), c) for z, y, a, b, c in f["torso"]]
    if "neck" not in over:
        z0, y0 = f["neck"][0][:2]
        f["neck"] = [(z0 * long + (z - z0) * neck, y0 + dy + (y - y0) * neck, a, b, c) for z, y, a, b, c in f["neck"]]
    for k in ("fl", "hl"):
        if k not in over:
            f[k] = [(x * (0.6 + 0.4 * fat), y * leg if i > 0 else y + dy, z * long if i == 0 else z + (long - 1) * f[k][0][2]) for i, (x, y, z) in enumerate(f[k])]
        if k + "r" not in over:
            f[k + "r"] = [(a * legfat, b * legfat) for a, b in f[k + "r"]]
    if "tail" not in over:
        f["tail"] = [(z + (long - 1) * f["tail"][0][0], y + dy) for z, y in f["tail"]]
    # масштаб
    s = H
    f["torso"] = [tuple(v * s for v in p) for p in f["torso"]]
    f["neck"] = [tuple(v * s for v in p) for p in f["neck"]]
    for k in ("fl", "hl", "flr", "hlr", "tail"):
        f[k] = [tuple(v * s for v in p) for p in f[k]]
    f["tailr"] = [v * s for v in f["tailr"]]
    for k in ("paw", "hoof"):
        if k in f:
            f[k] = tuple(v * s for v in f[k])
    f["H"] = s
    return f


def quad(S, f, k=1.0, toes=4, claws=None, tailk=.5, belly=None, thigh=1.0, shoulder=1.0, nail=None, tailtag="tail", neckk=.17):
    """Скелет + торс + шея + ноги + хвост. Возвращает точку головы (y, z)."""
    H = f["H"]
    S.size = H
    t = f["torso"]
    n = f["neck"]
    fl, hl = f["fl"], f["hl"]
    # --- кости
    S.bone("root", None, (0, t[2][1], t[2][0]))
    S.bone("hips", "root", (0, t[1][1], t[2][0] * 0.75 + t[1][0] * 0.25))
    S.bone("spine", "root", (0, t[2][1], t[2][0]))
    S.bone("chest", "spine", (0, t[3][1], t[3][0]))
    S.bone("neck1", "chest", (0, n[0][1], n[0][0]))
    nm = n[len(n) // 2]
    S.bone("neck2", "neck1", (0, nm[1], nm[0]))
    S.bone("head", "neck2", (0, n[-1][1], n[-1][0]))
    S.bone("fleg1", "chest", fl[0], mirror=True)
    S.bone("fleg2", "fleg1", fl[1], mirror=True)
    S.bone("fleg3", "fleg2", fl[2], mirror=True)
    S.bone("fleg4", "fleg3", fl[3], mirror=True)
    S.bone("hleg1", "hips", hl[0], mirror=True)
    S.bone("hleg2", "hleg1", hl[1], mirror=True)
    S.bone("hleg3", "hleg2", hl[2], mirror=True)
    S.bone("hleg4", "hleg3", hl[3], mirror=True)
    for nm, J, R, m in f.get("extra", ()):  # дополнительные пары ног
        pb = "spine"
        for i in range(4):
            S.bone(nm + str(i + 1), pb, J[i], mirror=True)
            pb = nm + str(i + 1)
    tl = f["tail"]
    pr = "hips"
    tb = []
    for i, (z, y) in enumerate(tl[:-1]):
        S.bone(f"tail{i+1}", pr, (0, y, z))
        pr = f"tail{i+1}"
        tb.append(pr)
    # --- тело
    S.tube("torso", [(0, y, z, a, b, c) for z, y, a, b, c in t], bone=["hips", "hips", "spine", "chest", "chest", "chest"], k=.05 * H * k, cap=.7)
    S.tube("neck", [(0, y, z, a, b, c) for z, y, a, b, c in n], bone=["chest", "neck1", "neck2"], bt=[0, .45, 1], k=neckk * H * k)
    if belly:
        S.ell("torso", (0, belly[0] * H, belly[1] * H), tuple(v * H for v in belly[2]), bone="spine", k=.08 * H, tag="torso")
    # --- ноги
    kb = {"paw": 1.0, "col": .98}.get(f["foot"], 1.10)
    for nm, J, R, m in (("fleg", fl, f["flr"], shoulder), ("hleg", hl, f["hlr"], thigh), *f.get("extra", ())):
        # верх: мышца плеча/бедра
        a, b, c, d, e = J
        ra, rb, rc, rd, re = R
        mid = lambda p, q, u=.5: tuple(p[i] * (1 - u) + q[i] * u for i in range(3))
        S.tube(nm + "_up", [(a[0] * .92, a[1], a[2], ra[0] * m, ra[1] * m), (*mid(a, b, .5), (ra[0] * .55 + rb[0] * .5) * m, (ra[1] * .52 + rb[1] * .5) * m), (*b, rb[0], rb[1])],
               bone=[nm + "1", nm + "1", nm + "2"], bt=[0, .72, 1], k=.055 * H * k, mirror=True, tag="leg")
        fr = .36
        S.tube(nm + "_mid", [(*b, rb[0], rb[1]), (*mid(b, c, fr), rb[0] * .82 + rc[0] * .12, rb[1] * .84 + rc[1] * .10), (*mid(b, c, .75), rc[0] * 1.02, rc[1] * 1.02), (*c, rc[0] * kb, rc[1] * kb * 1.02)],
               bone=[nm + "2", nm + "2", nm + "2", nm + "3"], k=.022 * H, mirror=True, tag="leg")
        S.tube(nm + "_low", [(*c, rc[0] * kb, rc[1] * kb), (*mid(c, d, .3), rc[0] * .72 + rd[0] * .2, rc[1] * .72 + rd[1] * .2), (*mid(c, d, .75), rd[0] * .92, rd[1] * .95), (*d, rd[0] * 1.14, rd[1] * 1.14)],
               bone=[nm + "3", nm + "3", nm + "3", nm + "4"], bt=[0, .3, .85, 1], k=.014 * H, mirror=True, tag="leg")
        if f["foot"] == "paw":
            pw = f["paw"]
            cz = (d[2] + e[2]) / 2
            gy = e[1] - pw[1] * .92 if (nm == "fleg" and f.get("hands")) else 0.0  # руки, не стоящие на земле
            S.tube(nm + "_ank", [(*d, rd[0] * 1.05, rd[1] * 1.05), (e[0], gy + pw[1] * 1.0, cz, pw[0] * .86, pw[1] * .9)], bone=nm + "4", k=.012 * H, mirror=True, tag="leg")
            S.ell(nm + "_paw", (e[0], gy + pw[1] * .92, cz + pw[2] * .12), pw, bone=nm + "4", k=.018 * H, mirror=True, tag="paw")
            for i in range(toes):
                u = (i - (toes - 1) / 2) / max(1, (toes - 1) / 2)
                x = e[0] + u * pw[0] * .70
                zt = cz + pw[2] * (.98 - .20 * u * u)
                S.ell("toe", (x, gy + pw[1] * .62, zt), (pw[0] * .30, pw[1] * .62, pw[2] * .36), bone=nm + "4", k=.006 * H, mirror=True, tag="paw")
                if claws:
                    S.tube("claw", [(x, gy + pw[1] * .62, zt + pw[2] * .26, pw[0] * .085 * claws, pw[0] * .10 * claws), (x, gy + pw[1] * .30, zt + pw[2] * (.26 + .30 * claws), pw[0] * .03, pw[0] * .03)],
                           bone=nm + "4", k=.001, mirror=True, tag="claw")
        elif f["foot"] == "col":
            r = f["pad"]
            S.tube(nm + "_foot", [(*mid(c, d, .5), rd[0] * .86, rd[1] * .86), (*d, rd[0] * 1.04, rd[1] * 1.04), (e[0], r[1] * .9, d[2] * .4 + e[2] * .6, r[0] * .96, r[2] * .96), (e[0], r[1] * .12, d[2] * .3 + e[2] * .7, r[0], r[2])],
                   bone=nm + "4", k=.02 * H, mirror=True, tag="leg", cap=.10)
            for i in range(toes):
                u = (i - (toes - 1) / 2) / max(1, (toes - 1) / 2)
                an = u * 1.05
                S.ell("nail", (e[0] + np.sin(an) * r[0] * .92, r[1] * .42, d[2] * .3 + e[2] * .7 + np.cos(an) * r[2] * .92), (r[0] * .24, r[1] * .42, r[2] * .16), bone=nm + "4", k=.006 * H, mirror=True, tag="hoof", yaw=np.degrees(an))
        else:
            hf = f["hoof"]
            S.tube(nm + "_past", [(*d, rd[0] * 1.1, rd[1] * 1.12), (e[0], hf[1] * 1.7, (d[2] * .35 + e[2] * .65), rd[0] * .98, rd[1] * .98)], bone=nm + "4", k=.010 * H, mirror=True, tag="leg")
            if f["foot"] == "hoof2":
                for sx in (-1, 1):
                    S.tube("hoof", [(e[0] + sx * hf[0] * .38, hf[1] * 1.55, e[2] - hf[2] * .30, hf[0] * .48, hf[2] * .52), (e[0] + sx * hf[0] * .46, hf[1] * .30, e[2] - hf[2] * .02, hf[0] * .52, hf[2] * .74)],
                           bone=nm + "4", k=.004 * H, mirror=True, cap=.5)
                    S.ell("dew", (e[0] + sx * hf[0] * .55, hf[1] * 2.6, d[2] - rd[1] * 1.05), (hf[0] * .22, hf[1] * .32, hf[2] * .2), bone=nm + "4", k=.006 * H, mirror=True, tag="hoof")
            else:
                S.tube("hoof", [(e[0], hf[1] * 1.55, e[2] - hf[2] * .25, hf[0] * .84, hf[2] * .72), (e[0], hf[1] * .25, e[2] + hf[2] * .10, hf[0] * 1.06, hf[2] * 1.0)],
                       bone=nm + "4", k=.004 * H, mirror=True, cap=.45)
    # --- хвост
    tr = f["tailr"]
    S.tube(tailtag, [(0, y, z, r, r) for (z, y), r in zip(tl, tr)], bone=tb + [tb[-1]], k=.03 * H * tailk * 2)
    return (0, n[-1][1], n[-1][0])


# ---------------------------------------------------------------- уши
def ear(S, base, tip, w, th=.25, face=(0.2, 0, 1), curl=.55, k=.4, round_=False, inner=True, tag="ear", bone="ear", tipw=.16, back=0.0):
    """Ухо-лист: base->tip, ширина w; face — куда смотрит раковина."""
    b, t = np.array(base, float), np.array(tip, float)
    L = np.linalg.norm(t - b)
    ax = (t - b) / L
    f = np.array(face, float)
    f = f - ax * (f @ ax)
    f /= np.linalg.norm(f)
    side = np.cross(ax, f)
    th = max(th, 1.45 * S.voxel / S._sc() / w)  # не тоньше сетки
    prof = [(0, .50), (.25, .92), (.5, 1.0), (.78, .72), (1.0, tipw)] if not round_ else [(0, .62), (.3, 1.0), (.62, 1.02), (.88, .74), (1.0, .42)]
    pts = []
    for u, r in prof:
        p = b + ax * L * u - f * back * L * u * u
        pts.append((*p, w * r, w * th * (1.0 if u < .5 else .7)))
    S.tube("ear", pts, bone=bone, k=w * k, mirror=True, tag=tag, ref=side, cap=.5)
    if inner:
        pts = []
        for u, r in prof[:-1]:
            uu = .08 + u * .92
            p = b + ax * L * uu - f * back * L * uu * uu + f * w * th * 1.62
            pts.append((*p, w * r * .70, w * th * (1.0 + curl * .5)))
        S.tube("earin", pts, bone=bone, k=w * .10, mirror=True, op=1, ref=side, cap=.4)


def horn(S, pts, k=.01, tag="horn", mirror=True, bone="head", sub=None, straight=False):
    S.tube("horn", pts, bone=bone, k=k, mirror=mirror, tag=tag, cap=.6, sub=sub or len(pts) * 5, straight=straight)


def mouth(S, pts, r, bone="head", name="mouth"):
    S.cut_tube(name, [(*p, r, r) for p in pts], bone=bone, k=r * .8, mirror=True, sub=10)


def nostril(S, c, r, bone="head"):
    S.cut("nostril", c, r, bone=bone, k=min(r) * .5, mirror=True)


def world2head(pts, pitch):
    """Точки рогов, заданные в мировых направлениях (y вверх, z вперёд), -> в систему наклонённой головы."""
    c, s = np.cos(np.radians(pitch)), np.sin(np.radians(pitch))
    return [(p[0], p[1] * c + p[2] * s, -p[1] * s + p[2] * c, *p[3:]) for p in pts]
