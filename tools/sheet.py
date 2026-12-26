# python3 sheet.py out.png cols w h files...
import sys
from PIL import Image
o,c,w,h=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); fs=sys.argv[5:]
import math,os
S=Image.new('RGB',(c*w,math.ceil(len(fs)/c)*h))
for i,f in enumerate(fs):
    if os.path.exists(f): S.paste(Image.open(f).convert('RGB').resize((w,h),Image.LANCZOS),((i%c)*w,(i//c)*h))
S.save(o)
