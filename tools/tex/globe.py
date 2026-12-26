# Глобус биомов: контуры материков Natural Earth (общественное достояние, пакет world-atlas) + упрощённая карта биомов.
# python3 -I tools/tex/globe.py <land-50m.json> <шрифт.ttf> public/assets/museum/globe.webp
import json, sys, numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter; from scipy import ndimage as nd
J = json.load(open(sys.argv[1])); S = J['transform']['scale']; T = J['transform']['translate']; arcs = []
for a in J['arcs']: p = np.cumsum(np.array(a, float), 0); arcs.append(p * S + T)
def ring(ids):
    o = []
    for i in ids: a = arcs[i] if i >= 0 else arcs[~i][::-1]; o.extend(a if not o else a[1:])
    return np.array(o)
W, H = 4096, 2048; m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m); xy = lambda r: [((x + 180) / 360 * W, (90 - y) / 180 * H) for x, y in r]
for g in J['objects']['land']['geometries']:
    for poly in (g['arcs'] if g['type'] == 'MultiPolygon' else [g['arcs']]):
        for k, r in enumerate(poly):  # кольца могут пересекать 180-й меридиан: разворачиваем долготу
            p = ring(r); j = np.diff(p[:, 0]); s = np.concatenate([[0], np.cumsum(np.where(j > 180, -360, np.where(j < -180, 360, 0)))]); p = np.column_stack([p[:, 0] + s, p[:, 1]])
            if abs(s[-1]) > 1: p = np.concatenate([p, [[p[-1, 0], -90], [p[0, 0], -90]]])
            for o in (-360, 0, 360): d.polygon(xy(p + [o, 0]), fill=0 if k else 255)
d.rectangle([0, H * (90 + 84) / 180, W, H], fill=255)
land = np.asarray(m.resize((W // 2, H // 2), Image.LANCZOS)).astype(float) / 255; W //= 2; H //= 2; rng = np.random.default_rng(4)
def noise(s): n = rng.random((max(2, H // s), max(3, W // s))); n[:, -1] = n[:, 0]; z = nd.zoom(n, (H / n.shape[0], W / n.shape[1]), order=3, mode='nearest')[:H, :W]; return (z - z.mean()) / z.std()
N = noise(64) * .5 + noise(24) * .3 + noise(9) * .2; F = noise(5) * .5 + noise(3) * .5; lat = 90 - (np.arange(H)[:, None] + .5) / H * 180 + np.zeros((1, W)); lon = (np.arange(W)[None] + .5) / W * 360 - 180 + np.zeros((H, 1)); L = lat + N * 2.6
C = dict(rain='#2c7a3c', sav='#cfa94a', des='#ecca86', ste='#b9b45c', tem='#6d9f48', tai='#2d6350', tun='#a89a84', ice='#f4f8fa', mou='#8f8474', swa='#5b9070', scr='#a5a255'); hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
B = np.zeros((H, W), 'U4'); B[:] = 'sav'; B[(L > 22) & (L <= 36)] = 'scr'; B[(L > 36) & (L <= 53)] = 'tem'; B[(L > 53) & (L <= 66.5)] = 'tai'; B[(L > 66.5)] = 'tun'; B[(L > 78)] = 'ice'; B[(L < -23) & (L >= -34)] = 'scr'; B[(L < -34)] = 'tem'; B[(lat < -60)] = 'ice'
def blob(k, *L_):
    for x, y, rx, ry in L_: q = np.hypot((lon - x) / rx, (lat - y) / ry) + N * .16 + F * .03; B[q < 1] = k
blob('tai', (-68, 53, 12, 6), (-85, 52, 12, 5)); blob('ste', (55, 49.5, 32, 3.8), (105, 47, 12, 3), (-101, 41, 7, 10), (-62, -35.5, 5, 5.5), (27, -29, 4.5, 3.5), (33, 39, 4, 1.6)); blob('rain', (-62, -4, 15, 10), (-57, 4, 7, 4.5), (-84, 12, 7, 7), (-42, -17, 3.6, 9), (21, 0, 10.5, 6), (-5, 6.5, 11, 3), (49, -18, 2, 7), (110, 1, 16, 7.5), (141, -5, 11, 5), (123, 12, 5, 8), (104, 14, 6.5, 6.5), (75, 13, 2, 6), (81, 7, 2, 2.5), (145.5, -16.5, 2, 5), (94, 24, 4.5, 4)); blob('sav', (-48, -12, 6, 7), (78, 20, 6, 8), (133, -15, 11, 3.5))
blob('des', (10, 23.5, 29, 8.5), (46, 23, 11.5, 9), (57, 31, 7.5, 5), (71, 27, 3.6, 3.6), (60, 41.5, 8.5, 4), (83, 39, 7.5, 2.6), (104, 42.5, 9.5, 3.4), (15, -22, 2.6, 8), (21, -24.5, 4.5, 4), (47, 7, 4.5, 5), (130, -25.5, 14.5, 7.5), (-70, -23, 2.2, 8), (-68, -44, 3.6, 7), (-113, 31.5, 4.6, 4.6), (-104, 28, 3.6, 4), (-116.5, 39.5, 4, 3.2)); blob('swa', (-57, -18, 2.6, 2.6), (22.5, -19.3, 2, 1.4), (89.3, 22.2, 2, 1), (-81, 26, 1.4, 1.6), (73, 61, 7, 3), (30.5, 8, 2, 2.2))
MT = [(87, 32.5, 12.5, 4.4), (97, 30, 4, 3), (73, 36.5, 4, 2.2), (-78, -2, 1.8, 7), (-73.5, -13, 3, 4.5), (-67.5, -20, 2.6, 5), (-70, -33, 1.5, 8), (-113, 47.5, 4, 7), (-107, 38, 3, 3.6), (-125, 55, 4, 6), (-150, 63, 7, 1.8), (9.5, 46.4, 4.4, 1.1), (44, 42.7, 4.4, .9), (77, 42, 6.5, 1.4), (88, 49.6, 4.4, 1.8), (9, 62, 2.4, 4), (59.5, 60, 1.1, 8), (38.5, 9.5, 2.8, 3.8), (-4, 32, 4.4, 1.3), (138, 36, 1.6, 2), (170.5, -43.5, 1.4, 2), (147.5, -36.5, 1.5, 1.4), (130, 67, 6, 2.5), (150, 64, 7, 2)]
blob('mou', *MT); blob('ice', (-41, 73, 14, 12)); rgb = np.zeros((H, W, 3))
for k, v in C.items(): rgb[B == k] = hexc(v)
rgb = np.stack([nd.gaussian_filter(rgb[..., i], 1.3) for i in range(3)], -1); h = np.zeros((H, W))
for x, y, rx, ry in MT: h = np.maximum(h, np.clip(1.15 - np.hypot((lon - x) / (rx * 1.2), (lat - y) / (ry * 1.25)), 0, 1))
h = h * (1.2 - np.abs(noise(7)) * .8 - np.abs(noise(4)) * .3) * 2.2 + N * .22 + F * .06; gy, gx = np.gradient(nd.gaussian_filter(h, .8)); sh = np.clip(1 + (gx * -1.5 + gy * -1.5) * 1.6, .55, 1.4); rgb *= (sh * (1 + F * .025))[..., None]; sn = np.clip((h - 1.15) * 1.6, 0, 1)[..., None]; rgb = rgb * (1 - sn) + sn * np.array([.95, .96, .97])
dist = nd.distance_transform_edt(np.tile(land < .5, (1, 1))); sea = np.exp(-dist / 9)[..., None] * .55 + np.exp(-dist / 40)[..., None] * .3; o = hexc('#123f66') * (1 - sea) + hexc('#4fa3b8') * sea; o = o * (1 + N[..., None] * .035); ic = np.clip((np.abs(lat) - 74) / 8 + N * .12, 0, 1)[..., None] * (lat > 0)[..., None]; o = o * (1 - ic) + ic * np.array([.86, .92, .95]); a = land[..., None]; im = rgb * a + o * (1 - a); ed = np.clip(1 - np.abs(land - .5) * 2.2, 0, 1)[..., None] * .35; im = im * (1 - ed) + ed * np.array([.16, .15, .10])
I = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)); ov = Image.new('RGBA', I.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov); X = lambda x: (x + 180) / 360 * W; Y = lambda y: (90 - y) / 180 * H
for x in range(-180, 181, 30): d.line([(X(x), Y(80)), (X(x), Y(-80))], fill=(240, 214, 150, 60), width=2)
for y in (-60, -30, 0, 30, 60): d.line([(0, Y(y)), (W, Y(y))], fill=(240, 214, 150, 120 if y == 0 else 60), width=3 if y == 0 else 2)
for y in (23.44, -23.44, 66.56, -66.56):
    for x in range(0, W, 28): d.line([(x, Y(y)), (x + 14, Y(y))], fill=(240, 214, 150, 90), width=2)
def tx(s, x, y, z, c=(255, 246, 222, 235), sp=0):
    f = ImageFont.truetype(sys.argv[2], z); w = sum(d.textlength(q, font=f) + sp for q in s) - sp; px = X(x) - w / 2
    for q in s: d.text((px, Y(y)), q, font=f, fill=c, anchor='lm', stroke_width=1, stroke_fill=(20, 30, 30, 90)); px += d.textlength(q, font=f) + sp
for s, x, y, z, sp in [('ТИХИЙ ОКЕАН', -140, -8, 40, 10), ('АТЛАНТИЧЕСКИЙ', -40, 32, 26, 3), ('ОКЕАН', -38, 26, 28, 8), ('ИНДИЙСКИЙ', 76, -17, 28, 5), ('ОКЕАН', 76, -24, 28, 8), ('ЮЖНЫЙ ОКЕАН', 20, -57, 26, 10), ('ТИХИЙ', 160, 20, 30, 6), ('ОКЕАН', 160, 12, 30, 6)]: tx(s, x, y, z, (222, 238, 244, 225), sp)
for s, x, y, z, sp in [('ЕВРАЗИЯ', 88, 57, 44, 26), ('АФРИКА', 20, 14, 40, 14), ('СЕВЕРНАЯ АМЕРИКА', -101, 50, 27, 4), ('ЮЖНАЯ', -58, -9, 27, 5), ('АМЕРИКА', -57, -15, 27, 5), ('АВСТРАЛИЯ', 134, -25, 25, 3), ('АНТАРКТИДА', 60, -76, 34, 24)]: tx(s, x, y, z, (255, 250, 232, 240) if 'АНТ' not in s else (60, 90, 110, 235), sp)
Image.alpha_composite(I.convert('RGBA'), ov).convert('RGB').save(sys.argv[3], quality=86, method=6); print('ok')
