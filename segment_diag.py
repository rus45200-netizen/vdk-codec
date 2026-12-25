import glob
import numpy as np
from PIL import Image

files = sorted(glob.glob('frames480/f*.png'))
small = [Image.open(p).convert('RGB').resize((107, 60)) for p in files]
mosaic = Image.new('RGB', (107 * len(small), 60))
for i, sm in enumerate(small):
    mosaic.paste(sm, (i * 107, 0))
pal_g = mosaic.quantize(colors=256, method=Image.MEDIANCUT)

def build(seg_files):
    sm2 = [Image.open(p).convert('RGB').resize((107, 60)) for p in seg_files]
    mo = Image.new('RGB', (107 * len(sm2), 60))
    for i, s in enumerate(sm2):
        mo.paste(s, (i * 107, 0))
    return mo.quantize(colors=256, method=Image.MEDIANCUT)

def q(frames_files, pal):
    return [np.asarray(Image.open(p).convert('RGB').quantize(
        palette=pal, dither=Image.Dither.NONE)).astype(np.uint8)
        for p in frames_files]

def frac(fr):
    tot = sum(int((fr[k-1] != fr[k]).sum()) for k in range(1, len(fr)))
    return 100.0 * tot / ((len(fr)-1) * fr[0].shape[0] * fr[0].shape[1])

fr_g = q(files, pal_g)
for s, (a, b) in enumerate([(0, 31), (31, 59), (59, 75)]):
    fg = frac(fr_g[a:b])
    fs = frac(q(files[a:b], build(files[a:b])))
    print('scena %d (kadr %d-%d): global %.1f%% | dedicated %.1f%%'
          % (s, a, b-1, fg, fs))
