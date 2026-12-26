"""Шерсть для «Ультра», шаг 2: длина шерсти в каждой вершине готовой модели.
Скульптура помнит, где у зверя грива, копыто или нос, поэтому маска получается точной, без рисования вручную."""
import glob
import importlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
for f in glob.glob(HERE + "/zoo_*.py"):
    importlib.import_module(os.path.basename(f)[:-3])
from core import Ctx, ss  # noqa: E402
from registry import ZOO  # noqa: E402

BARE = ("horn", "hoof", "claw", "tooth", "teeth", "fang", "tusk", "beak", "beakb", "bill", "billb", "nose", "nos", "nostril", "tongue", "mouth", "lid", "lidb", "earin", "nail", "dew", "flat", "tip", "mem", "fing", "tal", "eye", "toe", "pad")
LONG = ("mane", "wool", "skirt", "ruff", "beard", "bell", "tuft", "coat", "fringe", "plume", "eartuft", "hump", "crest")
# во сколько раз шерсть короче, чем на боках
SHORT = {"muzzle": .22, "chin": .45, "jaw": .45, "face": .10, "lip": .15, "bridge": .30, "brow": .45, "head": .55, "skull": .60, "cheek": .85, "ear": .40, "leg": .60, "arm": .65, "paw": .35, "foot": .15, "trunk": .30, "flip": .25, "wing": .55}


def one(n, L, body):
    a = np.fromfile(f"{ROOT}/raw/fur/{n}.f32", np.float32).reshape(-1, 6).astype(np.float64)
    S = ZOO[n]()
    S.freeze()
    c = Ctx(S, a[:, :3], a[:, 3:], False)
    k = np.ones(len(a))
    for t, v in SHORT.items():
        k *= 1 - (1 - v) * np.clip(c.tag(t), 0, 1)
    # к лапам и копытам шерсть сходит на нет
    y = (a[:, 1] - a[:, 1].min()) / np.ptp(a[:, 1])
    k *= .30 + .70 * np.maximum(ss(.05, .22, y), 1 - np.clip(c.tag("leg", "arm"), 0, 1))
    m = np.clip(c.tag(*LONG), 0, 1)
    k = k * body * (1 - m) + np.maximum(k, .8) * m
    if "tail" in S.tags:
        T = np.clip(c.tag("tail"), 0, 1)
        k = k * (1 - T) + T * max(body, min(1, body * 1.5))
    k *= 1 - np.clip(c.tag(*BARE) * 1.6, 0, 1)
    for e in S.eyes:
        d = np.linalg.norm(a[:, :3] - e["c"], axis=1) / e["r"]
        k *= ss(1.35, 3.2, d)
    return np.concatenate([k, m])


if __name__ == "__main__":
    T = json.load(open(ROOT + "/tools/fur.json"))
    out, idx, o = [], {}, 0
    for n, L, body in T:
        # сначала длина всех вершин, потом «свисает ли» (грива, юбка, борода)
        b = np.clip(one(n, L, body) * 255 + .5, 0, 255).astype(np.uint8)
        out.append(b)
        idx[n] = [o, len(b) // 2, L]
        o += len(b)
        b = b[:len(b) // 2]
        print(f"{n:14s} вершин {len(b):6d}  средняя {b.mean()/255*L*1000:5.1f} мм  голых {(b < 12).mean()*100:4.0f}%  макс {b.max()/255*L*1000:5.1f}")
    np.concatenate(out).tofile(ROOT + "/public/assets/fur.bin")
    json.dump(idx, open(ROOT + "/src/data/fur.json", "w"), separators=(",", ":"))
    print(o, "байт")
