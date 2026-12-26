"""Скульптор: описываем животное трубками и эллипсоидами -> меш, скелет, текстуры, GLB."""
import io
import json
import math
import struct
import numpy as np
from PIL import Image, ImageDraw
from skimage import measure
import fast_simplification
import kernels as K


def hexc(c):
    if isinstance(c, str):
        c = c.lstrip("#")
        return np.array([int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
    return np.asarray(c, np.float32)


def rot(pitch=0, yaw=0, roll=0):
    """Градусы. pitch>0 — нос вниз, yaw>0 — поворот к +X, roll — вокруг Z."""
    a, b, c = (math.radians(v) for v in (pitch, yaw, roll))
    Rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Ry @ Rx @ Rz


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _pchip(ts, ys, tq):
    from scipy.interpolate import PchipInterpolator
    if len(ts) == 2:
        k = ((tq - ts[0]) / (ts[1] - ts[0]))[:, None]
        return ys[0] * (1 - k) + ys[1] * k
    return PchipInterpolator(ts, ys, axis=0)(tq)


def _catmull(ts, P, tq):
    from scipy.interpolate import CubicSpline
    if len(ts) == 2:
        k = ((tq - ts[0]) / (ts[1] - ts[0]))[:, None]
        return P[0] * (1 - k) + P[1] * k
    # смесь: кубический сплайн даёт плавность, pchip — без выбросов
    return 0.5 * CubicSpline(ts, P, axis=0, bc_type="natural")(tq) + 0.5 * _pchip(ts, P, tq)


class _At:
    def __init__(self, S, M):
        self.S, self.M = S, M

    def __enter__(self):
        self.S._xf.append(self.S._xf[-1] @ self.M)
        return self

    def __exit__(self, *a):
        self.S._xf.pop()


class Sculpt:
    def __init__(self, name, voxel=0.01, tris=9000, tex=1024, size=None):
        self.name = name
        self.voxel = voxel
        self.tris = tris
        self.tex = tex
        self.size = size
        self.bones = []
        self.bidx = {}
        self.shapes = []  # dict
        self.rows = []
        self.eyes = []
        self._xf = [np.eye(4)]
        self.paint = None  # f(ctx) -> rgb
        self.disp = None  # f(ctx) -> метры наружу (геометрия)
        self.detail = None  # f(ctx) -> метры (только карта нормалей)
        self.paint_h = None
        self.skin_h = None
        self.fur = 0.0  # сила «шерсти» в цвете
        self.fur_hi = 260.0
        self.fur_lo = 22.0
        self.fur_bump = 0.0
        self.meta = {}
        self.min_part = 0.004
        self.ao_dist = None

    # ---------- трансформации ----------
    def at(self, origin=(0, 0, 0), pitch=0, yaw=0, roll=0, scale=1.0):
        M = np.eye(4)
        M[:3, :3] = rot(pitch, yaw, roll) * scale
        M[:3, 3] = origin
        return _At(self, M)

    def _pt(self, p):
        M = self._xf[-1]
        return M[:3, :3] @ np.asarray(p, float) + M[:3, 3]

    def _sc(self):
        return abs(np.linalg.det(self._xf[-1][:3, :3])) ** (1 / 3)

    def _dir(self, v):
        d = self._xf[-1][:3, :3] @ np.asarray(v, float)
        return d / (np.linalg.norm(d) + 1e-12)

    # ---------- кости ----------
    def bone(self, name, parent, head, mirror=False):
        def add(nm, pr, h):
            self.bidx[nm] = len(self.bones)
            self.bones.append(dict(name=nm, parent=pr, head=np.asarray(h, float)))
        h = self._pt(head)
        if mirror:
            pl = parent + ".L" if parent + ".L" in self.bidx else parent
            pr = parent + ".R" if parent + ".R" in self.bidx else parent
            add(name + ".L", pl, h)
            add(name + ".R", pr, h * [-1, 1, 1])
        else:
            add(name, parent, h)

    def _bn(self, b, side):
        if side and (b + side) in self.bidx:
            return self.bidx[b + side]
        return self.bidx[b]

    # ---------- фигуры ----------
    def _add_shape(self, rows, name, k, op, tag, bones, bt, mirror):
        for side, fl in ((".L" if mirror else "", 1), (".R", -1)) if mirror else (("", 1),):
            rr = []
            for r in rows:
                r = r.copy()
                if fl < 0:
                    for c in (1, 4, 13, 16):
                        r[c] *= -1
                    if r[0] == 1.0:  # эллипсоид: отражаем все три оси
                        for c in (7, 10):
                            r[c] *= -1
                    else:  # у трубки «бок» отражаем и разворачиваем, чтобы x рос наружу
                        for c in (7, 10):
                            r[c] *= -1
                rr.append(r)
            i0 = len(self.rows)
            self.rows += rr
            self.shapes.append(dict(name=name, i0=i0, i1=len(self.rows), k=k, op=op, tag=tag or name, side=side,
                                    bones=[self._bn(b, side) for b in bones], bt=list(bt)))

    def tube(self, name, pts, bone="root", k=0.03, sub=None, mirror=False, op=0, tag=None, ref=(1, 0, 0), cap=1.0,
             bt=None, straight=False):
        """pts: (x,y,z, rs, ru[, rd]) — радиусы вбок, «вверх» и «вниз» (по осям сечения)."""
        sc = self._sc()
        A = np.array([list(p) + ([p[4]] if len(p) == 5 else ([p[3], p[3]] if len(p) == 4 else [])) for p in pts], float)
        P = np.array([self._pt(a[:3]) for a in A])
        R = A[:, 3:6] * sc
        seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
        ts = np.concatenate([[0], np.cumsum(seg + 1e-9)])
        L = ts[-1]
        ts /= L
        n = sub or max(2, min(40, int(len(pts) * 5)))
        if len(pts) == 2:
            n = sub or 2
        tq = np.linspace(0, 1, n + 1)
        Q = _pchip(ts, P, tq) if straight else _catmull(ts, P, tq)
        RQ = np.maximum(_pchip(ts, R, tq), 1e-5)
        T = np.gradient(Q, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12
        if isinstance(ref, str):  # "up": бок всегда горизонтален (змеи, щупальца)
            Sv = np.cross(np.array([0, 1.0, 0])[None], T)
        else:
            ref = self._dir(ref)
            Sv = ref[None] - T * (T @ ref)[:, None]
        nr = np.linalg.norm(Sv, axis=1)
        good = nr > 0.32
        Sv = Sv / (nr[:, None] + 1e-12)
        if not good.any():
            alt = np.array([0, 0, 1.0]) if abs(T[0][2]) < 0.9 else np.array([0, 1.0, 0])
            Sv[0] = alt - T[0] * (T[0] @ alt)
            Sv[0] /= np.linalg.norm(Sv[0])
            good[0] = True
        if not good.all():  # плохо обусловленные участки: переносим рамку параллельно от соседей
            i0 = int(np.argmax(np.where(good, nr, 0)))
            for rng in (range(i0 + 1, len(T)), range(i0 - 1, -1, -1)):
                stp = 1 if rng.step > 0 else -1
                for i in rng:
                    q = Sv[i - stp] - T[i] * (Sv[i - stp] @ T[i])
                    q /= np.linalg.norm(q) + 1e-12
                    if good[i]:
                        w = min(1.0, (nr[i] - 0.32) / 0.3)
                        c = Sv[i] if Sv[i] @ q >= 0 else -Sv[i]
                        q = q * (1 - w) + c * w
                        q /= np.linalg.norm(q) + 1e-12
                    Sv[i] = q
        U = np.cross(T, Sv)
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
        rows = []
        for i in range(n):
            g = np.zeros(30)
            g[0] = 0
            g[1:4] = Q[i]
            g[4:7] = Q[i + 1]
            g[7:10] = Sv[i]
            g[10:13] = Sv[i + 1]
            g[13:16] = U[i]
            g[16:19] = U[i + 1]
            g[19:22] = RQ[i]
            g[22:25] = RQ[i + 1]
            g[25] = cap
            g[26] = tq[i]
            g[27] = tq[i + 1]
            g[28] = s[i]
            g[29] = s[i + 1] - s[i]
            rows.append(g)
        bones = [bone] if isinstance(bone, str) else list(bone)
        if bt is None:
            bt = [0.0] if len(bones) == 1 else (list(ts) if len(bones) == len(pts) else list(np.linspace(0, 1, len(bones))))
        self._add_shape(rows, name, k * sc, op, tag, bones, bt, mirror)

    def ell(self, name, c, r, bone="root", k=0.03, pitch=0, yaw=0, roll=0, mirror=False, op=0, tag=None):
        sc = self._sc()
        if np.isscalar(r):
            r = (r, r, r)
        M = self._xf[-1][:3, :3] / sc @ rot(pitch, yaw, roll)
        g = np.zeros(30)
        g[0] = 1.0
        g[1:4] = self._pt(c)
        g[4:7] = g[1:4]
        g[7:10] = M[:, 0]
        g[13:16] = M[:, 1]
        g[10:13] = M[:, 2]
        g[19:22] = np.asarray(r, float) * sc
        g[25] = 1
        g[29] = 1
        self._add_shape([g], name, k * sc, op, tag, [bone], [0.0], mirror)

    def cut(self, name, c, r, **kw):
        self.ell(name, c, r, op=1, **kw)

    def cut_tube(self, name, pts, **kw):
        self.tube(name, pts, op=1, **kw)

    def eye(self, c, r, look=(1, 0.05, 0.35), iris="#6b3f14", pupil="round", bone="head", lid=0.0, lidk=0.25,
            mirror=True, ring=True, gloss=1.0, white=None, lower=True, seat=None):
        """Глаз: полусфера-глянец + веки. lid 0..1 — насколько прикрыт."""
        if seat is not None:  # посадить глаз по поверхности: seat — доля радиуса, утопленная внутрь
            lid = None
        if lid is not None:
            u = 0.42 - 0.30 * lid
            self.ell("lid", (c[0] - 0.12 * r, c[1] + u * r, c[2] - 0.05 * r), (1.08 * r, 1.0 * r, 1.12 * r), bone=bone,
                     k=lidk * r, mirror=mirror, tag="lid")
            if lower:
                self.ell("lidb", (c[0] - 0.16 * r, c[1] - 0.52 * r, c[2]), (1.05 * r, 0.92 * r, 1.10 * r), bone=bone,
                         k=lidk * r, mirror=mirror, tag="lid")
        cc = self._pt(c)
        d = self._dir(look)
        rr = r * self._sc()
        for fl, side in ((1, ".L"), (-1, ".R")) if mirror else ((1, ""),):
            self.eyes.append(dict(c=cc * [fl, 1, 1], d=d * [fl, 1, 1], r=rr, iris=hexc(iris), pupil=pupil,
                                  bone=self._bn(bone, side), white=None if white is None else hexc(white), seat=seat))

    # ---------- вычисления ----------
    def freeze(self):
        G = np.array(self.rows, np.float64)
        n = len(self.shapes)
        self.G = G
        self.S0 = np.array([s["i0"] for s in self.shapes], np.int64)
        self.S1 = np.array([s["i1"] for s in self.shapes], np.int64)
        self.OP = np.array([s["op"] for s in self.shapes], np.int64)
        self.KK = np.array([s["k"] for s in self.shapes], np.float64)
        BC = np.zeros((n, 3))
        BR = np.zeros(n)
        lo = np.full(3, 1e9)
        hi = np.full(3, -1e9)
        for j, s in enumerate(self.shapes):
            g = G[s["i0"]:s["i1"]]
            pts = np.concatenate([g[:, 1:4], g[:, 4:7]])
            rad = np.concatenate([g[:, 19:22].max(1), np.where(g[:, 0] == 1, g[:, 19:22].max(1), g[:, 22:25].max(1))])
            mn = (pts - rad[:, None]).min(0)
            mx = (pts + rad[:, None]).max(0)
            BC[j] = (mn + mx) / 2
            BR[j] = (np.linalg.norm(pts - BC[j], axis=1) + rad).max()
            if s["op"] == 0:
                lo = np.minimum(lo, mn)
                hi = np.maximum(hi, mx)
        self.BC, self.BR = BC, BR
        self.lo, self.hi = lo, hi
        self.dim = float(np.max(hi - lo))
        if self.size is None:
            self.size = float(hi[1] - lo[1])
        self.args = (self.G, self.S0, self.S1, self.OP, self.KK, self.BC, self.BR)
        for e in self.eyes:
            if e.get("seat") is not None:
                c = e["c"].copy()
                for _ in range(8):
                    d0, N0 = K.sdf_grad(c[None], 0.15 * e["r"], *self.args)
                    g = N0[0].astype(np.float64)
                    c = c - g * (d0[0] + e["seat"] * e["r"])
                e["c"] = c
                d = e["d"] * 0.35 + g * 0.65
                e["d"] = d / np.linalg.norm(d)
                e["seat"] = None
        self.ph = self.paint_h or self.size * 0.012
        self.sh = self.skin_h or self.size * 0.03
        self.tags = {}
        for j, s in enumerate(self.shapes):
            self.tags.setdefault(s["tag"], []).append(j)
            if s["name"] != s["tag"]:
                self.tags.setdefault(s["name"], []).append(j)

    def ctx(self, P, N=None, ao=True):
        return Ctx(self, P, N, ao)

    def mesh(self, voxel=None):
        vox = voxel or self.voxel
        pad = vox * 3 + (0.0 if self.disp is None else self.size * 0.03)
        org = self.lo - pad
        dims = np.ceil((self.hi + pad - org) / vox).astype(int) + 1
        D = K.sdf_grid(org, vox, int(dims[0]), int(dims[1]), int(dims[2]), *self.args)
        if self.disp is not None:
            vb, _, _, _ = measure.marching_cubes(D, 0.0, spacing=(vox, vox, vox))
            self.hv = vb + org  # точки для рассыпания узоров — на гладкой поверхности
            self._scat = {}
            band = self.size * 0.05
            ii = np.argwhere(np.abs(D) < band)
            P = (org + ii * vox).astype(np.float64)
            out = np.zeros(len(P), np.float32)
            for a in range(0, len(P), 200000):
                c = Ctx(self, P[a:a + 200000], None, False)
                out[a:a + 200000] = self.disp(c)
            D[ii[:, 0], ii[:, 1], ii[:, 2]] -= out
        v, f, _, _ = measure.marching_cubes(D, 0.0, spacing=(vox, vox, vox))
        v = v + org
        # ориентация граней наружу
        f = f[:, ::-1] if _signed_volume(v, f) < 0 else f
        v, f = _drop_small(v, f, self.min_part)
        if self.disp is None:
            self.hv = v
            self._scat = {}
        return v, f

    def scatter(self, key, rfn, seed=0):
        """Точки, равномерно рассыпанные по поверхности; rfn(P) — локальный шаг."""
        if key not in self._scat:
            from scipy.spatial import cKDTree
            V = self.hv
            rg = np.random.default_rng(seed)
            if len(V) > 60000:
                V = V[np.sort(rg.permutation(len(V))[:60000])]
            R = np.asarray(rfn(V), np.float64) * np.ones(len(V))
            ok = R > 0
            V, R = V[ok], R[ok]
            a = K.poisson(V.astype(np.float64), R, rg.permutation(len(V)))
            self._scat[key] = (cKDTree(V[a]), R[a], rg.random(len(a)))
        return self._scat[key]

    def field_normals(self, P, eps):
        if self.disp is None:
            return K.sdf_grad(P, eps, *self.args)
        n = np.zeros((len(P), 3))

        def F(Q):
            c = Ctx(self, Q, None, False)
            return K.sdf_many(Q, *self.args) - self.disp(c)
        for a in range(3):
            e = np.zeros(3)
            e[a] = eps
            n[:, a] = F(P + e) - F(P - e)
        l = np.linalg.norm(n, axis=1)[:, None] + 1e-12
        return F(P), n / l

    def skin(self, P, h=None):
        idx, w, T, X, Y, S = K.analyze(np.asarray(P, np.float64), h or self.sh, *self.args)
        W = np.zeros((len(P), len(self.bones)), np.float64)
        ar = np.arange(len(P))
        for q in range(4):
            for j in np.unique(idx[:, q]):
                m = idx[:, q] == j
                s = self.shapes[j]
                b, bt = s["bones"], s["bt"]
                if len(b) == 1:
                    W[ar[m], b[0]] += w[m, q]
                else:
                    t = T[m, q]
                    seg = np.clip(np.searchsorted(bt, t, side="right") - 1, 0, len(bt) - 2)
                    bt_ = np.array(bt)
                    f = ss(0, 1, np.clip((t - bt_[seg]) / (bt_[seg + 1] - bt_[seg] + 1e-9), 0, 1))
                    ba = np.array(b)
                    np.add.at(W, (ar[m], ba[seg]), w[m, q] * (1 - f))
                    np.add.at(W, (ar[m], ba[seg + 1]), w[m, q] * f)
        return W / (W.sum(1, keepdims=True) + 1e-12)

    # ---------- превью ----------
    def preview(self, W=420, H=360, views=((90, 0), (35, 8), (0, 0)), voxel=None, zoom=1.0, focus=None):
        self.freeze()
        v, f = self.mesh(voxel or self.voxel * 1.25)
        _, n = self.field_normals(v, self.voxel * 0.8)
        c = Ctx(self, v, n, True)
        col = np.clip(self._color(c), 0, 1) ** 2.2
        if self.detail is not None or self.fur_bump:
            n = self._detail_normal(v, n, self.voxel * 0.8)
        ev, ef, en, ec = self._eye_mesh(detail=14)
        if len(ev):
            f = np.concatenate([f, ef + len(v)])
            v = np.concatenate([v, ev])
            n = np.concatenate([n, en])
            col = np.concatenate([col, ec ** 2.2])
        out = Image.new("RGB", (W * len(views), H))
        lo, hi = v.min(0), v.max(0)
        ctr = (lo + hi) / 2 if focus is None else np.array(focus[0], float)
        ext = np.linalg.norm(hi - lo) if focus is None else focus[1]
        for i, (yaw, pitch) in enumerate(views):
            R = np.linalg.inv(rot(0, yaw, 0) @ rot(-pitch, 0, 0) @ np.eye(3))
            L = np.linalg.inv(R) @ np.array([-0.45, 0.65, 0.62])
            L /= np.linalg.norm(L)
            Q = v @ R.T
            if focus is None:
                a, b = Q.min(0), Q.max(0)
                cc = (a + b) / 2
                scale = min(W / (b[0] - a[0]), H / (b[1] - a[1])) * .92 * zoom
            else:
                cc = R @ ctr
                scale = min(W, H) / ext * zoom
            img = K.raster_view(v.astype(np.float64), f.astype(np.int64), col.astype(np.float64), n.astype(np.float64), W, H,
                                cc[0], cc[1], scale, R, L, (0.42, 0.50, 0.58))
            img = np.clip(img, 0, 1) ** (1 / 2.2)
            out.paste(Image.fromarray((img * 255).astype(np.uint8)), (i * W, 0))
        d = ImageDraw.Draw(out)
        d.text((6, 4), f"{self.name}  {hi[0]-lo[0]:.2f}x{hi[1]-lo[1]:.2f}x{hi[2]-lo[2]:.2f}m  v{len(v)//1000}k", fill=(20, 20, 20))
        return out

    def _color(self, c):
        col = self.paint(c) if self.paint else np.tile(hexc("#b0a090"), (len(c.p), 1))
        if self.fur > 0:
            fn = c.furn(self.fur_hi / self.size, self.fur_lo / self.size, 3)
            col = col * (1 + self.fur * fn[:, None])
        # тёмная обводка глаз
        for e in self.eyes:
            d = np.linalg.norm(c.p - e["c"], axis=1) / e["r"]
            m = (1 - ss(1.05, 1.42, d)) * 0.82
            col = col * (1 - m[:, None]) + hexc("#1a1310")[None] * m[:, None]
        return col * (0.42 + 0.58 * c.ao)[:, None]

    def _height(self, c):
        h = np.zeros(len(c.p), np.float32)
        if self.disp is not None:
            h = h + self.disp(c)
        if self.detail is not None:
            h = h + self.detail(c)
        if self.fur_bump:
            h = h + c.furn(self.fur_hi / self.size, self.fur_lo / self.size, 3) * self.fur_bump
        return h

    def _detail_normal(self, P, N, eps):
        a = np.where(np.abs(N[:, 1:2]) < 0.9, np.array([[0, 1.0, 0]]), np.array([[1.0, 0, 0]]))
        t1 = np.cross(a, N)
        t1 /= np.linalg.norm(t1, axis=1)[:, None] + 1e-9
        t2 = np.cross(N, t1)
        h0 = self._height(Ctx(self, P, N, False))
        h1 = self._height(Ctx(self, P + t1 * eps, N, False))
        h2 = self._height(Ctx(self, P + t2 * eps, N, False))
        n = N - t1 * ((h1 - h0) / eps)[:, None] - t2 * ((h2 - h0) / eps)[:, None]
        return n / (np.linalg.norm(n, axis=1)[:, None] + 1e-9)

    def _eye_mesh(self, detail=10):
        V, F, N, C = [], [], [], []
        self._eye_uv, self._eye_b = [], []
        off = 0
        for e in self.eyes:
            d = e["d"]
            a = np.array([0, 1.0, 0]) if abs(d[1]) < 0.9 else np.array([1.0, 0, 0])
            u = np.cross(a, d)
            u /= np.linalg.norm(u)
            w = np.cross(d, u)
            nr, ns = detail, detail * 2
            vs, uv = [d], [(0.0, 0.0)]
            for i in range(1, nr + 1):
                th = i / nr * math.radians(100)
                for j in range(ns):
                    ph = j / ns * 2 * math.pi
                    dv = d * math.cos(th) + (u * math.cos(ph) + w * math.sin(ph)) * math.sin(th)
                    vs.append(dv)
                    rr = th / math.radians(100)
                    uv.append((rr * math.cos(ph), rr * math.sin(ph)))
            vs = np.array(vs)
            fs = []
            for j in range(ns):
                fs.append((0, 1 + j, 1 + (j + 1) % ns))
            for i in range(nr - 1):
                for j in range(ns):
                    p0 = 1 + i * ns + j
                    p1 = 1 + i * ns + (j + 1) % ns
                    fs.append((p0, p0 + ns, p1))
                    fs.append((p1, p0 + ns, p1 + ns))
            uv = np.array(uv)
            r = np.linalg.norm(uv, axis=1)
            col = np.tile(e["iris"], (len(vs), 1))
            if e["pupil"] == "round":
                pm = r < 0.22
            elif e["pupil"] == "slit":
                pm = (uv[:, 0] / 0.07) ** 2 + (uv[:, 1] / 0.36) ** 2 < 1
            elif e["pupil"] == "flat":
                pm = (uv[:, 0] / 0.42) ** 2 + (uv[:, 1] / 0.13) ** 2 < 1
            else:
                pm = r < 0.62
            col[pm] = 0.02
            col[(r > 0.55)] = 0.06 if e["white"] is None else e["white"]
            V.append(e["c"] + vs * e["r"])
            N.append(vs)
            F.append(np.array(fs) + off)
            C.append(col)
            self._eye_uv.append(uv)
            self._eye_b += [e["bone"]] * len(vs)
            off += len(vs)
        if not V:
            return np.zeros((0, 3)), np.zeros((0, 3), int), np.zeros((0, 3)), np.zeros((0, 3))
        return np.concatenate(V), np.concatenate(F), np.concatenate(N), np.concatenate(C)

    # ---------- финальная сборка ----------
    def build(self, path, log=print):
        import xatlas
        import time
        t0 = time.time()
        self.freeze()
        v, f = self.mesh()
        nhi = len(f)
        ratio = 1 - self.tris / len(f)
        if ratio > 0:
            v, f = fast_simplification.simplify(v.astype(np.float32), f.astype(np.int32), target_reduction=ratio, agg=4)
        v, f = _clean(np.asarray(v, np.float64), np.asarray(f, np.int64))
        _, vn = self.field_normals(v, self.voxel * 1.6)
        gn = _vertex_normals(v, f)
        bad = (vn * gn).sum(1) < 0.2
        vn[bad] = gn[bad]
        # развёртка
        at = xatlas.Atlas()
        at.add_mesh(v.astype(np.float32), f.astype(np.uint32), vn.astype(np.float32))
        co = xatlas.ChartOptions()
        co.max_iterations = 2
        co.normal_deviation_weight = 1.4
        po = xatlas.PackOptions()
        po.resolution = self.tex
        po.padding = max(2, self.tex // 256)
        po.bilinear = True
        at.generate(chart_options=co, pack_options=po)
        vm, f2, uv = at[0]
        f2 = f2.astype(np.int64)
        V = v[vm]
        N = vn[vm]
        t1 = time.time()
        T = self.tex
        tri, bar = K.raster_uv(uv.astype(np.float64), f2, T, T)
        ys, xs = np.nonzero(tri >= 0)
        ft = tri[ys, xs]
        b = bar[ys, xs].astype(np.float64)
        P = (V[f2[ft]] * b[:, :, None]).sum(1)
        Ni = (N[f2[ft]] * b[:, :, None]).sum(1)
        Ni /= np.linalg.norm(Ni, axis=1)[:, None] + 1e-9
        colT = np.zeros((T, T, 3), np.float32)
        nrmT = np.zeros((T, T, 3), np.float32)
        nrmT[:] = (0.5, 0.5, 1)
        # касательный базис так же, как его строит three.js (по градиентам UV)
        e1 = V[f2[:, 1]] - V[f2[:, 0]]
        e2 = V[f2[:, 2]] - V[f2[:, 0]]
        d1 = uv[f2[:, 1]] - uv[f2[:, 0]]
        d2 = uv[f2[:, 2]] - uv[f2[:, 0]]
        cs = 120000
        for a in range(0, len(P), cs):
            sl = slice(a, a + cs)
            p, ni, fi = P[sl], Ni[sl], ft[sl]
            q = p.copy()
            for _ in range(2):  # проекция на поверхность
                d, g = K.sdf_grad(q, self.voxel * 0.5, *self.args)
                q -= g * np.clip(d, -self.voxel * 2, self.voxel * 2)[:, None]
            _, g = K.sdf_grad(q, self.voxel * 0.6, *self.args)
            c = Ctx(self, q, g, True)
            col = np.clip(self._color(c), 0, 1)
            nd = g
            if self.disp is not None or self.detail is not None or self.fur_bump:
                nd = self._detail_normal(q, g, max(self.voxel * 0.22, self.dim / self.tex * 0.5))
            # защита: если проекция ушла на другую сторону
            flip = (nd * ni).sum(1) < 0.05
            nd = np.where(flip[:, None], ni, nd)
            q0, q1 = e1[fi], e2[fi]
            Nn = ni
            q1p = np.cross(q1, Nn)
            q0p = np.cross(Nn, q0)
            Tt = q1p * d1[fi, 0:1] + q0p * d2[fi, 0:1]
            Bt = q1p * d1[fi, 1:2] + q0p * d2[fi, 1:2]
            det = np.maximum((Tt * Tt).sum(1), (Bt * Bt).sum(1))
            sc = 1 / np.sqrt(det + 1e-20)
            Tt *= sc[:, None]
            Bt *= sc[:, None]
            M = np.stack([Tt, Bt, Nn], axis=2) + np.eye(3)[None] * 1e-9
            try:
                tn = np.linalg.solve(M, nd[:, :, None])[:, :, 0]
            except np.linalg.LinAlgError:
                tn = np.tile([0, 0, 1.0], (len(nd), 1))
            tn /= np.linalg.norm(tn, axis=1)[:, None] + 1e-9
            tn[~np.isfinite(tn).all(1)] = (0, 0, 1)
            neg = tn[:, 2] < 0.12
            tn[neg] = (0, 0, 1)
            colT[ys[sl], xs[sl]] = col
            nrmT[ys[sl], xs[sl]] = tn * 0.5 + 0.5
        mask = tri >= 0
        colT = _dilate(colT, mask, 10)
        nrmT = _dilate(nrmT, mask, 10)
        # скиннинг
        W = self.skin(V)
        W = _smooth_w(W, V, f2, 2)
        J = np.argsort(-W, axis=1)[:, :4]
        WW = np.take_along_axis(W, J, 1)
        WW[WW < 0.01] = 0
        WW /= WW.sum(1, keepdims=True)
        J[WW == 0] = 0
        ev, ef, en, ec = self._eye_mesh(detail=5)
        prims = [dict(v=V, n=N, uv=uv, f=f2, j=J, w=WW, mat=0)]
        mats = [dict(name="skin", img=colT, nrm=nrmT, rough=0.86)]
        if len(ev):
            euv = np.concatenate(self._eye_uv) * 0.5 + 0.5
            j = np.zeros((len(ev), 4), int)
            j[:, 0] = self._eye_b
            w = np.zeros((len(ev), 4))
            w[:, 0] = 1
            prims.append(dict(v=ev, n=en, uv=euv, f=ef, j=j, w=w, mat=1))
            e = self.eyes[0]
            mats.append(dict(name="eye", color=[float(x) for x in e["iris"]], rough=0.05,
                             extras=dict(pupil=e["pupil"], white=None if e["white"] is None else [float(x) for x in e["white"]])))
        meta = dict(self.meta)
        lo, hi = V.min(0), V.max(0)
        meta.update(size=[round(float(x), 3) for x in hi - lo], lo=[round(float(x), 3) for x in lo],
                    hi=[round(float(x), 3) for x in hi])
        write_glb(path, self.name, self.bones, prims, mats, meta)
        log(f"{self.name}: hi {nhi//1000}k -> {len(f2)} tris, {len(V)} v, mesh {t1-t0:.1f}s bake {time.time()-t1:.1f}s")
        return meta


class Ctx:
    """Точки поверхности и всё, что нужно для раскраски."""

    def __init__(self, S, P, N, ao):
        self.S = S
        self.p = np.asarray(P, np.float64)
        self.n = N if N is not None else np.zeros_like(self.p)
        self.x, self.y, self.z = self.p[:, 0], self.p[:, 1], self.p[:, 2]
        self.idx, self.w, self.T, self.X, self.Y, self.Sx = K.analyze(self.p, S.ph, *S.args)
        self.ao = K.ao_many(self.p, np.asarray(self.n, np.float64), S.ao_dist or S.size * 0.09, *S.args) if ao else np.ones(len(P), np.float32)

    def tag(self, *names):
        m = np.zeros(len(self.S.shapes), bool)
        for n in names:
            for j in self.S.tags.get(n, []):
                m[j] = True
        return (self.w * m[self.idx]).sum(1)

    def _sel(self, arr, names):
        m = np.zeros(len(self.S.shapes), bool)
        for n in names:
            for j in self.S.tags.get(n, []):
                m[j] = True
        ww = self.w * m[self.idx]
        return (ww * arr).sum(1) / (ww.sum(1) + 1e-9)

    def t(self, *names):
        return self._sel(self.T, names)

    def s(self, *names):
        return self._sel(self.Sx, names)

    def lx(self, *names):
        return self._sel(self.X, names)

    def ly(self, *names):
        return self._sel(self.Y, names)

    def noise(self, freq, oct=3, seed=0, gain=0.5, stretch=None):
        P = self.p if stretch is None else self.p * np.asarray(stretch)
        return K.fbm(P, freq, oct, seed, gain)

    def vor(self, freq, seed=0, jitter=0.9, stretch=None, warp=0, wf=3):
        P = self.p if stretch is None else self.p * np.asarray(stretch)
        if warp:
            P = P + warp * np.stack([K.fbm(P, wf, 2, 50 + i, 0.5) for i in range(3)], 1)
        return K.worley(P, freq, seed, jitter)

    def spots(self, key, rfn, seed=0, warp=0.0, wf=20):
        """d/шаг до ближайшей точки, то же до второй, случайный id, вектор-номер."""
        tree, R, rid = self.S.scatter(key, rfn, seed)
        P = self.p
        if warp:
            P = P + warp * np.stack([K.fbm(P, wf, 2, 50 + i, 0.5) for i in range(3)], 1)
        d, j = tree.query(P, k=2)
        return d[:, 0] / R[j[:, 0]], d[:, 1] / R[j[:, 0]], rid[j[:, 0]], j[:, 0]

    def furn(self, hi, lo, seed=0):
        return K.fur_noise(self.idx, self.w, self.X, self.Y, self.Sx, hi, lo, seed)

    def near(self, c, r, soft=0.5, mirror=True, sc=(1, 1, 1)):
        p = self.p.copy()
        if mirror:
            p[:, 0] = np.abs(p[:, 0])
        d = np.linalg.norm((p - np.asarray(c)) / np.asarray(sc), axis=1)
        return 1 - ss(r * (1 - soft), r * (1 + soft), d)

    def belly(self, a=-0.2, b=-0.75):
        """1 — снизу (нормаль вниз)."""
        return ss(a, b, self.n[:, 1])

    def top(self, a=0.2, b=0.8):
        return ss(a, b, self.n[:, 1])


def mix(a, b, m):
    a = hexc(a) if isinstance(a, str) else a
    b = hexc(b) if isinstance(b, str) else b
    if a.ndim == 1:
        a = a[None]
    if b.ndim == 1:
        b = b[None]
    m = np.clip(m, 0, 1)[:, None]
    return a * (1 - m) + b * m


def solid(c, col):
    return np.tile(hexc(col), (len(c.p), 1))


# ---------- утилиты меша ----------
def _signed_volume(v, f):
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    return float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum())


def _drop_small(v, f, frac):
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    n = len(v)
    g = coo_matrix((np.ones(len(f) * 2), (np.r_[f[:, 0], f[:, 1]], np.r_[f[:, 1], f[:, 2]])), shape=(n, n))
    k, lab = connected_components(g, directed=False)
    if k == 1:
        return v, f
    cnt = np.bincount(lab[f[:, 0]], minlength=k)
    keep = cnt > max(20, frac * cnt.max())
    m = keep[lab[f[:, 0]]]
    f = f[m]
    used = np.unique(f)
    mp = np.full(n, -1)
    mp[used] = np.arange(len(used))
    return v[used], mp[f]


def _clean(v, f):
    ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])
    f = f[ok]
    a = np.linalg.norm(np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]), axis=1)
    f = f[a > 1e-12]
    used = np.unique(f)
    mp = np.full(len(v), -1)
    mp[used] = np.arange(len(used))
    return v[used], mp[f]


def _vertex_normals(v, f):
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    n = np.zeros_like(v)
    for i in range(3):
        np.add.at(n, f[:, i], fn)
    return n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12)


def _smooth_w(W, V, f, it):
    from scipy.sparse import coo_matrix, diags
    # объединяем вершины на швах развёртки
    key = np.round(V * 1e5).astype(np.int64)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.reshape(-1)
    m = inv.max() + 1
    Wm = np.zeros((m, W.shape[1]))
    cnt = np.bincount(inv, minlength=m)
    np.add.at(Wm, inv, W)
    Wm /= cnt[:, None]
    g = inv[f]
    r = np.r_[g[:, 0], g[:, 1], g[:, 2]]
    c = np.r_[g[:, 1], g[:, 2], g[:, 0]]
    A = coo_matrix((np.ones(len(r)), (r, c)), shape=(m, m)).tocsr()
    A = A + A.T
    A.data[:] = 1
    D = diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1))
    for _ in range(it):
        Wm = 0.5 * Wm + 0.5 * (D @ A @ Wm)
    return Wm[inv]


def _dilate(img, mask, n):
    img = img.copy()
    m = mask.copy()
    for _ in range(n):
        s = np.zeros_like(img)
        c = np.zeros(m.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
            mm = np.roll(m, (dy, dx), (0, 1))
            s += np.roll(img, (dy, dx), (0, 1)) * mm[:, :, None]
            c += mm
        new = (~m) & (c > 0)
        img[new] = s[new] / c[new][:, None]
        m |= new
    if (~m).any():
        img[~m] = img[mask].mean(0)
    return img


# ---------- GLB ----------
def _webp(arr, q):
    b = io.BytesIO()
    Image.fromarray((np.clip(arr, 0, 1) * 255 + 0.5).astype(np.uint8)).save(b, "WEBP", quality=q, method=5)
    return b.getvalue()


def write_glb(path, name, bones, prims, mats, meta):
    bin_ = bytearray()
    views, accs = [], []

    def view(data, target=None):
        while len(bin_) % 4:
            bin_.append(0)
        o = len(bin_)
        bin_.extend(data)
        d = dict(buffer=0, byteOffset=o, byteLength=len(data))
        if target:
            d["target"] = target
        views.append(d)
        return len(views) - 1

    def acc(a, ctype, typ, target=None, norm=False, mm=False):
        a = np.ascontiguousarray(a)
        d = dict(bufferView=view(a.tobytes(), target), componentType=ctype, count=len(a), type=typ)
        if norm:
            d["normalized"] = True
        if mm:
            d["min"] = [float(x) for x in a.min(0)]
            d["max"] = [float(x) for x in a.max(0)]
        accs.append(d)
        return len(accs) - 1

    gp = []
    for p in prims:
        at = dict(POSITION=acc(p["v"].astype(np.float32), 5126, "VEC3", 34962, mm=True),
                  NORMAL=acc(p["n"].astype(np.float32), 5126, "VEC3", 34962))
        if p.get("uv") is not None:
            at["TEXCOORD_0"] = acc(p["uv"].astype(np.float32), 5126, "VEC2", 34962)
        if p.get("col") is not None:
            at["COLOR_0"] = acc(p["col"].astype(np.float32), 5126, "VEC3", 34962)
        if bones:
            at["JOINTS_0"] = acc(p["j"].astype(np.uint8), 5121, "VEC4", 34962)
            at["WEIGHTS_0"] = acc(p["w"].astype(np.float32), 5126, "VEC4", 34962)
        n = len(p["v"])
        idx = p["f"].reshape(-1)
        gp.append(dict(attributes=at, indices=acc(idx.astype(np.uint16 if n < 65535 else np.uint32), 5123 if n < 65535 else 5125, "SCALAR", 34963),
                       material=p["mat"]))
    gm, imgs, texs = [], [], []

    def tex(arr, q):
        imgs.append(dict(bufferView=view(_webp(arr, q)), mimeType="image/webp"))
        texs.append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(imgs) - 1))))
        return len(texs) - 1

    for m in mats:
        g = dict(name=m["name"], pbrMetallicRoughness=dict(metallicFactor=0.0, roughnessFactor=m["rough"]))
        if m.get("img") is not None:
            g["pbrMetallicRoughness"]["baseColorTexture"] = dict(index=tex(m["img"], 84))
        if m.get("nrm") is not None:
            g["normalTexture"] = dict(index=tex(m["nrm"], 86))
        if m.get("color") is not None:
            c = [float(x) ** 2.2 for x in m["color"]]
            g["pbrMetallicRoughness"]["baseColorFactor"] = c + [1.0]
        if m.get("extras"):
            g["extras"] = m["extras"]
        gm.append(g)
    nodes, roots = [], []
    js = dict(asset=dict(version="2.0", generator="biome-museum sculpt"), scene=0)
    if bones:
        ix = {b["name"]: i for i, b in enumerate(bones)}
        for b in bones:
            par = b["parent"]
            h = b["head"] - (bones[ix[par]]["head"] if par in ix else 0)
            nodes.append(dict(name=b["name"], translation=[float(x) for x in h]))
        for i, b in enumerate(bones):
            if b["parent"] in ix:
                nodes[ix[b["parent"]]].setdefault("children", []).append(i)
            else:
                roots.append(i)
        ibm = np.tile(np.eye(4, dtype=np.float32), (len(bones), 1, 1))
        for i, b in enumerate(bones):
            ibm[i, 3, :3] = -b["head"]
        js["skins"] = [dict(joints=list(range(len(bones))), inverseBindMatrices=acc(ibm.reshape(-1, 16), 5126, "MAT4"))]
        nodes.append(dict(name=name, mesh=0, skin=0))
    else:
        nodes.append(dict(name=name, mesh=0))
    roots.append(len(nodes) - 1)
    js.update(scenes=[dict(nodes=roots, extras=meta)], nodes=nodes, meshes=[dict(name=name, primitives=gp)], materials=gm,
              accessors=accs, bufferViews=views, samplers=[dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)])
    if imgs:
        js.update(images=imgs, textures=texs, extensionsUsed=["EXT_texture_webp"], extensionsRequired=["EXT_texture_webp"])
    while len(bin_) % 4:
        bin_.append(0)
    js["buffers"] = [dict(byteLength=len(bin_))]
    j = json.dumps(js, separators=(",", ":")).encode()
    j += b" " * (-len(j) % 4)
    with open(path, "wb") as fo:
        fo.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(j) + 8 + len(bin_)))
        fo.write(struct.pack("<I4s", len(j), b"JSON") + j)
        fo.write(struct.pack("<I4s", len(bin_), b"BIN\x00") + bytes(bin_))
