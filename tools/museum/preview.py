import sys, numpy as np, time; sys.path.insert(0, 'tools/museum'); from rt import *; from PIL import Image
J, B = load(); print({n: o['flipped'] for n, o in B.items() if o['flipped']}); t = time.time(); V, A = occluders(B); S = Scene(V, A); print('bvh', len(V), round(time.time() - t, 1))
W, H = 640, 360; ims = []
for e, y, p, f in [((0, 1.7, 11), 0, 8, 75), ((0, 1.7, 5), 0, 62, 38), ((14.5, 1.7, 0), -90, 4, 75), ((0, 1.7, 15.5), 180, 4, 75), ((9.5, 1.7, -2), 60, 3, 70), ((-8, 1.7, 2), 130, 5, 75), ((3, 1.7, 3), 218, 6, 70), ((0,2,-20), 0, 6, 70)]:
    im = render(S.t, S.ng, S.alb, np.array(e, float), *cam(y, p), math.radians(f), W, H); ims.append((np.clip(im, 0, 1) * 255).astype(np.uint8))
out = np.concatenate([np.concatenate(ims[i:i + 2], 1) for i in (0, 2, 4, 6)], 0); Image.fromarray(out).save('tools/shots/arch.png'); print(round(time.time() - t, 1), 's')
