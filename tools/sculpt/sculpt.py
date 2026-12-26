"""Запуск: python sculpt.py preview lion zebra ... | build lion ... | list
Модели описаны в файлах zoo_*.py функциями с декоратором @animal."""
import glob
import importlib
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from registry import ZOO  # noqa: E402

for fn in sorted(glob.glob(os.path.join(HERE, "zoo_*.py"))):
    importlib.import_module(os.path.basename(fn)[:-3])

OUT = os.path.join(HERE, "..", "..", "raw", "animals")
PRE = os.environ.get("SCULPT_PREVIEW", os.path.join(HERE, "..", "..", "raw", "preview"))


def main():
    cmd, names = sys.argv[1], sys.argv[2:]
    if cmd == "list":
        print(len(ZOO), " ".join(ZOO))
        return
    if names == ["all"]:
        names = list(ZOO)
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(PRE, exist_ok=True)
    if cmd == "preview":
        from PIL import Image
        ims = []
        opt = {}
        if "@" in names[-1]:  # вид: @yaw,pitch,zoom
            y, p, z = (float(x) for x in names.pop()[1:].split(","))
            opt = dict(views=((y, p),), zoom=z, W=900, H=760)
        if not opt:
            opt = dict(views=((90, 0), (35, 8)), W=330, H=270)
        for n in names:
            t = time.time()
            try:
                S = ZOO[n]()
                o = dict(opt)
                if opt.get("zoom", 1) > 1.4 and "head" in S.bidx:  # крупный план головы
                    h = S.bones[S.bidx["head"]]["head"]
                    o["focus"] = ([0, h[1], h[2] + S.meta.get("headz", .12)], S.meta.get("headr", .9))
                    o["zoom"] = opt["zoom"] / 1.5
                ims.append(S.preview(**o))
            except Exception as e:
                import traceback
                print("FAIL", n, "|", traceback.format_exc().strip().splitlines()[-3:], flush=True)
        if not ims:
            return
        cols = 2 if len(ims) > 1 else 1
        W = max(i.width for i in ims)
        H = ims[0].height
        rows = (len(ims) + cols - 1) // cols
        sheet = Image.new("RGB", (W * cols, H * rows), (107, 128, 148))
        for k, i in enumerate(ims):
            sheet.paste(i, ((k % cols) * W, (k // cols) * H))
        p = os.path.join(PRE, os.environ.get("SHEET", "sheet") + ".png")
        sheet.save(p)
        print(len(ims), "ok", sheet.size)
    elif cmd == "build":
        for n in names:
            try:
                ZOO[n]().build(os.path.join(OUT, n + ".glb"), log=lambda s: print(s, flush=True))
            except Exception as e:  # одна неудача не должна ронять всю сборку
                import traceback
                traceback.print_exc()
                print("FAIL", n, e, flush=True)


main()
