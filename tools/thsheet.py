# Контрольный лист портретов с подписями: python3 tools/thsheet.py out.png cols size список.txt [с какого] [сколько]
import sys, os
from PIL import Image, ImageDraw
o, c, s, l = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), open(sys.argv[4]).read().split()
a = int(sys.argv[5]) if len(sys.argv) > 5 else 0; n = int(sys.argv[6]) if len(sys.argv) > 6 else len(l); l = l[a:a + n]
S = Image.new('RGB', (c * s, -(-len(l) // c) * (s + 14)), '#111'); d = ImageDraw.Draw(S)
for i, f in enumerate(l):
    x, y = i % c * s, i // c * (s + 14)
    if os.path.exists(f): S.paste(Image.open(f).convert('RGB').resize((s, s), Image.LANCZOS), (x, y))
    d.text((x + 3, y + s + 1), os.path.basename(f)[:-5], fill='#fff')
S.save(o)
