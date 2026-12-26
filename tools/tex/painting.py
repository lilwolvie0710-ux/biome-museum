"""Наскальная роспись: силуэты моделей превращаются в охристые рисунки со следами потёртости."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
W, H = 2048, 900; R = np.random.default_rng(7)
col = np.zeros((H, W, 3), np.float32); al = np.zeros((H, W), np.float32)
def noise(h, w, s, seed): r = np.random.default_rng(seed); g = r.random((h // s + 3, w // s + 3)).astype(np.float32); z = ndi.zoom(g, s, order=3)[:h, :w]; return z
N = sum(noise(H, W, s, 3 + i) * a for i, (s, a) in enumerate([(90, .35), (34, .3), (12, .2), (4, .15)])); N = (N - N.min()) / (N.max() - N.min())
FINE = R.random((H, W)).astype(np.float32); FINE = ndi.gaussian_filter(FINE, .8); FINE = (FINE - FINE.min()) / (FINE.max() - FINE.min())
def blend(a, c):
    global col, al
    a = np.clip(a, 0, 1); al2 = a + al * (1 - a); m = al2 > 1e-4; for_c = (np.asarray(c, np.float32)[None, None] if np.ndim(c) == 1 else c)
    col[:] = np.where(m[..., None], (for_c * a[..., None] + col * (al * (1 - a))[..., None]) / np.maximum(al2, 1e-4)[..., None], col); al[:] = al2
DARK, OCH, RED, BRN = [np.array(c, np.float32) / 255 for c in [(38, 24, 18), (188, 112, 44), (150, 58, 30), (108, 58, 32)]]
def beast(name, x, y, s, fill, k=1.0, flip=False, rot=0, only=False):
    im = Image.open(f'raw/silh/{name}.png').convert('RGB')
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    if rot: im = im.rotate(rot, expand=True, fillcolor=(255, 255, 255), resample=Image.BICUBIC)
    a = np.asarray(im).astype(np.float32) / 255; mask = (a[..., 0] < .5).astype(np.float32); f = a[..., 1]; ny = a[..., 2]
    mask = ndi.gaussian_filter(mask, 1.1); h, w = mask.shape; jx = (noise(h, w, 22, 5) - .5) * 5; jy = (noise(h, w, 22, 6) - .5) * 5; yy, xx = np.mgrid[0:h, 0:w]; mask = ndi.map_coordinates(mask, [yy + jy, xx + jx], order=1)
    d = ndi.distance_transform_edt(mask > .5); out = np.exp(-((d - 2.2) / 2.6) ** 2) * (mask > .3)
    inner = np.clip((.62 - f) * 2.2, 0, 1) * (mask > .5) * .55
    body = np.clip(d / 26, 0, 1); grad = (mask > .5) * (.46 + .55 * (1 - body) + .30 * np.clip(ny, 0, 1) * (noise(h, w, 40, 9)))
    x0, y0 = int(x), int(y); X0, Y0 = max(0, x0), max(0, y0); X1, Y1 = min(W, x0 + w), min(H, y0 + h); sl = (slice(Y0, Y1), slice(X0, X1)); q = (slice(Y0 - y0, Y1 - y0), slice(X0 - x0, X1 - x0))
    A = np.zeros((H, W), np.float32); n = N[sl]; fn = FINE[sl]
    if not only: A[sl] = grad[q] * k * np.clip(.35 + n * 1.0, 0, 1) * np.clip(fn * 2.2 - .28, 0, 1); blend(A, fill)
    A[:] = 0; A[sl] = np.maximum(out[q], inner[q]) * k * np.clip(.52 + n * .8, 0, 1) * np.clip(fn * 2.6 - .25, 0, 1); blend(A, DARK if not only else fill)
def hand(x, y, s, c, neg=True, flip=False, rot=0):
    S = int(260 * s); im = Image.new('L', (S, S), 0); d = ImageDraw.Draw(im); q = S / 260
    def cap(a, b, r): d.line([a[0] * q, a[1] * q, b[0] * q, b[1] * q], fill=255, width=int(2 * r * q)); [d.ellipse([(p[0] - r) * q, (p[1] - r) * q, (p[0] + r) * q, (p[1] + r) * q], fill=255) for p in (a, b)]
    d.ellipse([92 * q, 118 * q, 168 * q, 206 * q], fill=255); cap((104, 140), (88, 66), 10.5); cap((122, 130), (116, 46), 11); cap((140, 132), (146, 50), 11); cap((156, 142), (176, 74), 9.5); cap((104, 178), (56, 138), 11.5); cap((130, 196), (130, 250), 24)
    if flip: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = im.rotate(rot, resample=Image.BICUBIC); m = np.asarray(im.filter(ImageFilter.GaussianBlur(1.4))).astype(np.float32) / 255; h, w = m.shape; yy, xx = np.mgrid[0:h, 0:w]; rr = np.hypot(xx - w * .5, yy - h * .5) / (w * .5)
    a = (np.clip(1.5 - rr * 1.62 * (1 + .55 * (noise(h, w, 34, 11) - .5)), 0, 1) ** 1.1 * (1 - m)) if neg else m * .85
    A = np.zeros((H, W), np.float32); x0, y0 = int(x), int(y); X1, Y1 = min(W, x0 + w), min(H, y0 + h); A[y0:Y1, x0:X1] = a[:Y1 - y0, :X1 - x0]; A *= np.clip(.4 + N, 0, 1) * np.clip(FINE * 2.4 - .3, 0, 1); blend(A, c)
beast('mammoth', 70, 60, .86, BRN); beast('woolly_rhino', 620, 60, .72, RED, .9); beast('bison', 1080, 40, 1.0, OCH); beast('bison', 1560, 120, .74, RED, .95, flip=False)
beast('przewalski', 120, 520, .80, OCH); beast('przewalski', 430, 560, .72, BRN, .9); beast('przewalski', 700, 530, .82, RED); beast('red_deer', 1060, 420, .92, OCH); beast('megaloceros', 1440, 400, .74, BRN)
beast('ibex', 930, 330, .56, DARK, .8, only=True); beast('lioness', 1330, 380, .54, RED, .8, only=True, flip=True); beast('wolf', 580, 470, .5, DARK, .7, only=True)
for i, (x, y, s, c, n) in enumerate([(1840, 480, .62, RED, True), (1730, 620, .60, OCH, True), (1870, 690, .58, RED, False), (20, 400, .55, RED, True), (28, 640, .6, OCH, True), (1010, 690, .5, RED, True)]): hand(x, y, s, c, n, i % 2 == 0, [-14, 8, 20, 10, -18, 4][i])
A = np.zeros((H, W), np.float32)
for cx, cy, n in [(470, 470, 9), (1290, 340, 7), (960, 860, 13)]:
    for i in range(n): yy, xx = np.mgrid[-7:8, -7:8]; X, Y = cx + i * 19, cy + int(np.sin(i) * 4); A[Y - 7:Y + 8, X - 7:X + 8] = np.maximum(A[Y - 7:Y + 8, X - 7:X + 8], np.clip(1.3 - np.hypot(xx, yy) / 5.5, 0, 1))
blend(A * np.clip(.5 + N, 0, 1) * .85, RED)
ex = ndi.gaussian_filter(al, 6)[..., None]; bg = np.stack([ndi.gaussian_filter(col[..., i] * al, 6) for i in range(3)], -1) / np.maximum(ex, 1e-3); col = np.where(al[..., None] > .02, col, np.clip(bg, 0, 1)); al = np.clip(al * .94, 0, 1)
im = Image.fromarray((np.dstack([col, al[..., None]]) * 255).astype(np.uint8), 'RGBA'); im.resize((1536, 675), Image.LANCZOS).save('public/assets/tex/painting.webp', quality=80, alpha_quality=80, method=6)
b = Image.new('RGB', im.size, (196, 178, 150)); b.paste(im, (0, 0), im); b.resize((1400, 615)).save('tools/shots/c.png')
