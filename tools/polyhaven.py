"""Загрузка ассетов Poly Haven (CC0) в raw/ph: python3 -I tools/polyhaven.py models|textures[@2k] id [id …]
Модели — glTF с текстурами 1k, текстуры — цвет, нормали и шероховатость 1k; textures@2k — то же в 2k и карта высот,
в папку textures2k. Каждый файл сверяется по md5."""
import sys, os, json, hashlib, subprocess, pathlib, concurrent.futures as cf
ROOT = pathlib.Path(__file__).resolve().parent.parent / 'raw' / 'ph'; UA = 'asset-fetch/1.0'; LIM = 90e6
def get(url, out=None):
    a = ['curl', '-sSf', '--retry', '4', '--retry-delay', '2', '-m', '240', '-A', UA, url]
    if out: a += ['-o', str(out)]
    r = subprocess.run(a, capture_output=True)
    if r.returncode: raise RuntimeError(r.stderr.decode()[:200] + ' ' + url)
    return r.stdout
def fetch(item, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and hashlib.md5(path.read_bytes()).hexdigest() == item['md5']: return 0
    get(item['url'], path)
    if hashlib.md5(path.read_bytes()).hexdigest() != item['md5']: path.unlink(); raise RuntimeError('md5 не сошёлся: ' + str(path))
    return item['size']
def safe(base, rel):
    p = (base / rel).resolve()
    if base.resolve() not in p.parents: raise RuntimeError('путь вне папки: ' + rel)
    return p
def one(kind, i):
    kind, _, res = kind.partition('@'); res = res or '1k'; d = ROOT / (kind if res == '1k' else kind + res) / i; f = json.loads(get(f'https://api.polyhaven.com/files/{i}'))
    if kind == 'models':
        g = f['gltf'][res]['gltf']; L = [(g, d / (i + '.gltf'))] + [(v, safe(d, k)) for k, v in g['include'].items()]
    else:
        nor = f.get('nor_gl') or f.get('Normal'); rough = f.get('Rough') or f.get('rough'); L = [(f['Diffuse'][res]['jpg'], d / 'color.jpg')]
        if nor: L.append((nor[res].get('jpg') or nor[res]['png'], d / ('nor.jpg' if 'jpg' in nor[res] else 'nor.png')))
        if rough: L.append((rough[res]['jpg'], d / 'rough.jpg'))
        if res != '1k' and 'Displacement' in f: L.append((f['Displacement'][res]['jpg'], d / 'disp.jpg'))
    tot = sum(v['size'] for v, _ in L)
    if tot > LIM: return f'{i}: пропущен, {tot / 1e6:.0f} МБ'
    for v, p in L: fetch(v, p)
    return f'{i}: {tot / 1e6:.1f} МБ'
if __name__ == '__main__':
    kind, ids = sys.argv[1], sys.argv[2:]
    with cf.ThreadPoolExecutor(6) as ex:
        J = {ex.submit(one, kind, i): i for i in ids}
        for j in cf.as_completed(J):
            try: print(j.result(), flush=True)
            except Exception as e: print(J[j], 'ОШИБКА', str(e)[:260], flush=True)
    print('ГОТОВО', flush=True)
