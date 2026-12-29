"""Фотофактуры Poly Haven (CC0) → наши пары «цвет + нормаль/шероховатость».
Цвет приводится к среднему тону прежней, нарисованной фактуры: подкраска слоёв в залах остаётся верной,
а крупные пятна сглаживаются, чтобы не бросался в глаза повтор плитки.
python3 -I tools/tex/photo.py [--hd] [папка вывода] [имена…]
--hd — набор «Ультра»: 2048 точек из textures2k."""
import sys, pathlib
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent; SRC = ROOT / 'raw/ph/textures'; OWN = ROOT / 'public/assets/tex'; N = 1024
HD = '--hd' in sys.argv; sys.argv = [a for a in sys.argv if a != '--hd']
if HD: SRC = ROOT / 'raw/ph/textures2k'; OWN = ROOT / 'public/assets/hd/tex'; N = 2048
lin = lambda s: np.where(s <= .04045, s / 12.92, ((s + .055) / 1.055) ** 2.4)
srgb = lambda l: np.where(l <= .0031308, l * 12.92, 1.055 * np.power(np.maximum(l, 1e-9), 1 / 2.4) - .055)
# имя: источник, средний цвет (sRGB), k — контраст, s — сохранить оттенки, lf — сила сглаживания пятен, n — рельеф, r — средняя шероховатость, rot — повернуть на 90°, q — качество
T = dict(
    bark_oak=('bark_willow_02', (.401, .334, .26), dict(k=1.0, s=.6, lf=.6, n=1.0, r=.92)),
    bark_pine=('pine_bark', (.53, .355, .235), dict(k=1.1, s=1.0, lf=.5, n=1.0, r=.92)),
    bark_smooth=('chinese_hackberry_bark', (.5, .473, .409), dict(k=.8, s=.8, lf=.75, n=1.0, r=.86)),
    bark_euca=('japanese_sycamore', (.80, .745, .66), dict(k=.75, s=1.1, lf=.5, n=1.0, r=.8)),
    bark_palm=('palm_tree_bark', (.603, .511, .383), dict(k=.8, s=.6, lf=.7, n=1.0, r=.92)),
    clay=('mud_cracked_dry_03', (.701, .557, .394), dict(k=1.25, s=1.0, lf=.6, n=1.2, r=.93)),
    dirt=('brown_mud_dry', (.425, .331, .228), dict(k=1.1, s=1.0, lf=.6, n=1.1, r=.93)),
    gravel=('rocks_ground_01', (.493, .459, .413), dict(k=1.0, s=.9, lf=.6, n=1.1, r=.86)),
    mud=('brown_mud_03', (.255, .206, .142), dict(k=.8, s=.7, lf=.7, n=.9, r=.62)),
    rock=('marble_cliff_05', (.522, .506, .461), dict(k=1.0, s=.9, lf=.6, n=1.1, r=.88)),
    rock_dark=('dark_rock_02', (.268, .282, .306), dict(k=1.0, s=.6, lf=.6, n=1.1, r=.86)),
    rock_red=('cliff_side', (.72, .43, .255), dict(k=.9, s=.8, lf=.5, n=1.1, r=.9)),
    limestone=('rock_2', (.741, .687, .577), dict(k=.7, s=.7, lf=.7, n=1.0, r=.72)),
    sand=('aerial_beach_01', (.839, .68, .448), dict(k=1.2, s=.5, lf=.6, n=1.6, r=.92)),
    sand_sea=('coast_sand_01', (.84, .785, .641), dict(k=.7, s=.8, lf=.7, n=1.3, r=.9)),
    snow=('snow_02', (.913, .941, .966), dict(k=.35, s=.2, lf=.6, n=.9, r=.72, fl=.90, nc=1.6)),
    leaves=('leaves_forest_ground', (.46, .33, .17), dict(k=1.0, s=.9, lf=.6, n=1.0, r=.82)),
    jungle=('forest_leaves_03', (.302, .281, .15), dict(k=1.1, s=1.2, lf=.5, n=1.0, r=.8)),
    moss=('rocky_terrain_02', (.36, .425, .2), dict(k=.9, s=1.0, lf=.6, n=1.1, r=.93)),
    needles=('forest_leaves_04', (.35, .25, .15), dict(k=1.1, s=.8, lf=.6, n=1.0, r=.9)),
    planks=('old_planks_02', (.54, .445, .35), dict(k=1.0, s=.9, lf=.35, n=1.0, r=.84)),
    plaster=('plastered_wall', (.895, .863, .803), dict(k=.8, s=.5, lf=.7, n=1.0, r=.9)),
    asphalt=('asphalt_02', 'src', dict(k=1.0, s=.8, lf=.6, n=1.0, r=.86)),
    brick=('red_brick_03', 'src', dict(k=1.0, s=1.0, lf=.5, n=1.1, r=.88)),
    cobble=('cobblestone_floor_04', 'src', dict(k=1.0, s=.9, lf=.6, n=1.1, r=.8)),
    concrete=('concrete_floor_worn_001', 'src', dict(k=1.0, s=.8, lf=.6, n=1.0, r=.8)),
    concrete2=('brushed_concrete', 'src', dict(k=1.0, s=.8, lf=.6, n=1.0, r=.7)),
    plate=('metal_plate', 'src', dict(k=1.0, s=.8, lf=.5, n=1.0, r=.5)),
    rust=('rusty_metal_02', 'src', dict(k=1.0, s=1.0, lf=.5, n=1.0, r=.75)),
    corrugated=('corrugated_iron', 'src', dict(k=1.0, s=.9, lf=.5, n=1.0, r=.6)),
    rooftile=('clay_roof_tiles_02', 'src', dict(k=1.0, s=1.0, lf=.5, n=1.1, r=.85)),
    castle=('castle_brick_07', 'src', dict(k=1.0, s=1.0, lf=.5, n=1.1, r=.9)),
    hessian=('hessian_230', 'src', dict(k=1.0, s=1.0, lf=.5, n=1.0, r=.95)),
    tiles=('long_white_tiles', 'src', dict(k=1.0, s=1.0, lf=.5, n=1.0, r=.3)),
    ashlar=('sandstone_blocks_05', (.80, .725, .615), dict(k=.9, s=.7, lf=.6, n=1.0, r=.88)),
    sbrick=('yellow_brick', (.78, .655, .49), dict(k=.75, s=.8, lf=.6, n=.9, r=.88)),
    pavers=('patterned_brick_floor_02', (.78, .70, .59), dict(k=.9, s=.8, lf=.6, n=1.1, r=.86)),
    terrazzo=('terrazzo_tiles', 'src', dict(k=1.0, s=1.0, lf=.3, n=1.0, r=.35)),
    coral_rock=('coral_mud_01', 'own', dict(k=.8, s=.5, lf=.7, n=1.1, r=.9)),
)
HEAVY = dict(gravel=66, leaves=64, jungle=64, needles=62, dirt=70, clay=72, coral_rock=68)
def im(p, mode='RGB'): return np.asarray(Image.open(p).convert(mode).resize((N, N), Image.LANCZOS), np.float32) / 255
def make(name, out):
    src, mean, o = T[name]; d = SRC / src; c = lin(im(d / 'color.jpg')); np_ = d / 'nor.jpg'; np_ = np_ if np_.exists() else d / 'nor.png'
    n = im(np_)[..., :2] * 2 - 1; r = im(d / 'rough.jpg', 'L') if (d / 'rough.jpg').exists() else np.full((N, N), .85, np.float32)
    if o.get('rot'): c, r = np.rot90(c), np.rot90(r); n = np.rot90(n); n = np.stack([-n[..., 1], n[..., 0]], -1)
    m = c.mean((0, 1)); low = np.stack([gaussian_filter(c[..., i], N * .09, mode='wrap') for i in range(3)], -1); c = c / (low ** o['lf'] * m ** (1 - o['lf']))
    L = np.maximum(c @ np.array([.3, .59, .11], np.float32), 1e-3)[..., None]
    if 'fl' in o: L = np.maximum(L, o['fl']); c = np.repeat(L, 3, -1)     # чистый снег: без тёмных следов и веточек
    c = L ** o['k'] * np.maximum(c / L, 1e-3) ** o['s']
    if mean == 'own': f = lin(np.asarray(Image.open(ROOT / 'raw/tex_own' / f'{name}_a.webp').convert('RGB').resize((N, N)), np.float32) / 255); t = np.stack([gaussian_filter(f[..., i], N / 73, mode='wrap') for i in range(3)], -1); want = f.mean((0, 1))
    elif mean == 'src': want = m; t = want
    else: want = lin(np.array(mean, np.float32)); t = want
    c = c * t
    for _ in range(3): c = np.clip(c * (want / c.mean((0, 1))), 0, 1)     # после обрезки тон держим точно
    n = n * o['n']
    if 'nc' in o: n = n / (1 + np.sqrt((n ** 2).sum(-1, keepdims=True)) * o['nc'])     # пологий рельеф вместо рваных следов
    l = np.sqrt((n ** 2).sum(-1)); n = n / np.maximum(1, l / .95)[..., None]; r = np.clip((r - r.mean()) * .9 + o['r'], .05, 1)
    q = HEAVY.get(name, 76); out.mkdir(parents=True, exist_ok=True)
    Image.fromarray((np.clip(srgb(c), 0, 1) * 255 + .5).astype(np.uint8)).save(out / f'{name}_a.webp', quality=q, method=5)
    Image.fromarray((np.clip(np.dstack([n * .5 + .5, r]), 0, 1) * 255 + .5).astype(np.uint8)).save(out / f'{name}_n.webp', quality=max(62, q - 4), method=5)
    print(name, src, 'тон', np.round(srgb(c.mean((0, 1))), 2), 'рельеф', np.round(n.std((0, 1)), 2), sum((out / f'{name}_{x}.webp').stat().st_size for x in 'an') // 1024, 'КБ', flush=True)
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor as P
    out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else OWN; L = sys.argv[2:] or list(T)
    with P(4) as ex: list(ex.map(make, L, [out] * len(L)))
