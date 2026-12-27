"""Голоса музея: записи с Викисклада → public/assets/snd/*.mp3, src/data/sounds.json и CREDITS.md.
python3 -I tools/sounds.py get          скачать исходники в raw/snd: по одному и с паузами, как просит Викисклад
python3 -I tools/sounds.py [id id …]    обработать все записи или только названные
Рецепты лежат в tools/sounds.json: файл, с какой по какую секунду, частоты среза, чистка шума. Авторы, лицензии
и адреса файлов — в tools/sounds.src.json."""
import sys, os, json, time, hashlib, subprocess, pathlib, urllib.request, urllib.error, urllib.parse, tempfile, concurrent.futures as cf
import numpy as np
from scipy import signal, ndimage
ROOT = pathlib.Path(__file__).resolve().parent.parent; RAW = ROOT / 'raw' / 'snd'; OUT = ROOT / 'public' / 'assets' / 'snd'; SR = 44100; UA = 'asset-fetch/1.0'
REC = json.loads((ROOT / 'tools/sounds.json').read_text('utf8')); SRC = json.loads((ROOT / 'tools/sounds.src.json').read_text('utf8'))
path = lambda f: RAW / (hashlib.md5(f.encode()).hexdigest()[:12] + os.path.splitext(SRC[f]['url'])[1].lower())
def get():
    RAW.mkdir(parents=True, exist_ok=True)
    for f in sorted({p[0] for r in REC.values() for p in r['src']}):
        o = path(f)
        while not o.exists():
            try:
                with urllib.request.urlopen(urllib.request.Request(SRC[f]['url'], headers={'User-Agent': UA}), timeout=120) as r: o.write_bytes(r.read())
            except urllib.error.HTTPError as e:
                if e.code not in (429, 503): raise
                w = int(e.headers.get('retry-after') or 60); print('пауза', w, 'с', flush=True); time.sleep(w + 1); continue
            print(f, o.stat().st_size, flush=True); time.sleep(3)
def dec(f, t0=0, d=None):
    a = ['ffmpeg', '-v', 'error', '-ss', str(max(0, t0))] + (['-t', str(d)] if d else []) + ['-i', str(path(f)), '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.float32).astype(np.float64)
def clean(x, ref, k, q=25):
    """Вычесть ровный шум записи. ref — кусок, по которому шум измеряем, k — насколько его приглушить, дБ."""
    n, h = 2048, 512; N = np.percentile(np.abs(signal.stft(ref, SR, nperseg=n, noverlap=n - h)[2]), q, axis=1)[:, None] * 1.5 + 1e-9
    X = signal.stft(x, SR, nperseg=n, noverlap=n - h)[2]; A = np.abs(X); lo = 10 ** (-k / 20); G = np.clip((A / N - 1.1) / 1.6, 0, 1); G = ndimage.gaussian_filter(ndimage.maximum_filter(G, (3, 3)), (1, 1.2)); y = signal.istft(X * (lo + (1 - lo) * G), SR, nperseg=n, noverlap=n - h)[1]
    return np.pad(y, (0, max(0, len(x) - len(y))))[:len(x)]
def band(x, lo, hi):
    if lo: x = signal.sosfiltfilt(signal.butter(2, lo, 'highpass', fs=SR, output='sos'), x)
    if hi: x = signal.sosfiltfilt(signal.butter(2, hi, 'lowpass', fs=SR, output='sos'), x)
    return x
def fade(x, a, b):
    a, b = min(len(x), int(a * SR)), min(len(x), int(b * SR)); x = x.copy()
    if a: x[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    if b: x[-b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    return x
def loud(x):
    """Громкость по самым звучным местам, с поправкой на слух, дБ"""
    y = signal.sosfilt(signal.butter(1, 120, 'highpass', fs=SR, output='sos'), x); y = y + .7 * signal.sosfilt(signal.butter(1, 1500, 'highpass', fs=SR, output='sos'), y); n = SR // 10
    e = np.sort((y[:len(y) // n * n].reshape(-1, n) ** 2).mean(1)) if len(y) >= n else np.array([(y ** 2).mean()]); return 10 * np.log10(e[int(len(e) * .6):].mean() + 1e-12)
def limit(x, top=.89):
    a = ndimage.maximum_filter1d(np.abs(x), 441); g = np.minimum(1, top / np.maximum(a, 1e-9)); return x * ndimage.uniform_filter1d(ndimage.minimum_filter1d(g, 441), 441)
def layer(p, r):
    f, t0, t1 = p[:3]; o = {**r, **(p[3] if len(p) > 3 else {})}; m = .25; a = max(0, t0 - m); x = dec(f, a, t1 - a + m)
    if o.get('dn'): x = clean(x, dec(f, *(o['noise'] if 'noise' in o else (max(0, t0 - 6), t1 - t0 + 12))), o['dn'], o.get('q', 25))
    x = band(x, o.get('lo', 40), o.get('hi')); x = x[int((t0 - a) * SR):int((t1 - a) * SR)]
    for u, v, g in o.get('cut', []): i, j = int((u - t0) * SR), int((v - t0) * SR); w = int(.03 * SR); e = np.ones(len(x)); e[max(0, i):j] = 10 ** (g / 20); x = x * ndimage.uniform_filter1d(e, w)
    if o.get('rate', 1) != 1: n = int(len(x) / o['rate']); x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)
    return fade(x, *o.get('fade', [.03, .12])), o
def build(k):
    r = REC[k]; L = [layer(p, r) for p in r['src']]
    if len(L) == 1: x = L[0][0]
    else:
        n = max(int(o.get('at', 0) * SR) + len(x) for x, o in L); y = np.zeros(n)
        for x, o in L: i = int(o.get('at', 0) * SR); y[i:i + len(x)] += x * 10 ** ((o.get('db', 0) - loud(x)) / 20)
        x = fade(y, .02, r.get('tail', .15))
    P = r.get('loop')
    if P:
        # хор без шва: хвост плавно вливается в начало, а края повторяют соседний круг
        n, c = int(P * SR), int(min(2.5, P * .25) * SR); w = np.linspace(0, np.pi / 2, c); y = x[:n].copy(); y[:c] = x[n:n + c] * np.cos(w) + x[:c] * np.sin(w); x = np.concatenate([y[-int(.15 * SR):], y, y[:int(.35 * SR)]])
        if r.get('even'): e = np.sqrt(ndimage.uniform_filter1d(x ** 2, int(.8 * SR), mode='wrap')); x = x * (np.median(e) / np.maximum(e, np.median(e) * .3)) ** r['even']
    x = limit(x * 10 ** ((r.get('lufs', -19) - loud(x)) / 20)); OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        p = pathlib.Path(t) / 'a.raw'; p.write_bytes(x.astype(np.float32).tobytes()); o = OUT / (k + '.mp3')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', str(p), '-c:a', 'libmp3lame', '-b:a', '%dk' % r.get('kbps', 64), '-map_metadata', '-1', '-id3v2_version', '0', '-write_xing', '1', str(o)], check=True)
    return k, len(x) / SR, o.stat().st_size
def table():
    """Авторы: для сайта и для CREDITS.md"""
    S = list(dict.fromkeys(p[0] for r in REC.values() for p in r['src'])); page = lambda f: 'https://commons.wikimedia.org/wiki/File:' + urllib.parse.quote(f.replace(' ', '_'), safe="()!',")
    J = {'clips': {k: {'c': list(dict.fromkeys(S.index(p[0]) for p in r['src'])), **({'loop': r['loop']} if r.get('loop') else {}), **({'w': r['who']} if k.startswith('x_') else {})} for k, r in REC.items() if (OUT / (k + '.mp3')).exists()}, 'src': [[f, SRC[f]['author'], SRC[f]['lic'], SRC[f]['link'], SRC[f].get('who', '')] for f in S]}
    (ROOT / 'src/data/sounds.json').write_text(json.dumps(J, ensure_ascii=False, separators=(',', ':')) + '\n', 'utf8')
    T = ['# Авторы звуков', '', 'Голоса животных, птичьи песни, хоры лягушек и насекомых — настоящие записи с [Викисклада](https://commons.wikimedia.org/). Все они обрезаны, очищены от шума и выровнены по громкости; часть замедлена или сведена из нескольких. Обработанные записи доступны на условиях лицензии исходника, а сведённые из нескольких — на условиях CC BY-SA 4.0.', '', '| Кто звучит | Запись | Автор | Лицензия | Файлы музея |', '|---|---|---|---|---|']
    for i, f in enumerate(S): m = SRC[f]; T.append('| %s | [%s](%s) | %s | %s | %s |' % (m.get('who', ''), os.path.splitext(f)[0].replace('|', '/').replace('[', '(').replace(']', ')'), page(f), m['author'].replace('|', '/'), '[%s](%s)' % (m['lic'], m['link']) if m['link'] else m['lic'], ', '.join('`%s`' % k for k, r in REC.items() if any(p[0] == f for p in r['src']))))
    (ROOT / 'CREDITS.md').write_text('\n'.join(T) + '\n', 'utf8')
if __name__ == '__main__':
    if sys.argv[1:] == ['get']: get()
    else:
        with cf.ProcessPoolExecutor(3) as ex:
            for k, d, n in ex.map(build, sys.argv[1:] or list(REC)): print('%-14s %5.1f с %4d КБ' % (k, d, n / 1024), flush=True)
        table(); print('всего %.1f МБ' % (sum(p.stat().st_size for p in OUT.glob('*.mp3')) / 1e6))
