import glob
import numpy as np
from PIL import Image

files = sorted(glob.glob('frames480/f*.png'))

def build(seg_files):
    small = [Image.open(p).convert('RGB').resize((107, 60)) for p in seg_files]
    mosaic = Image.new('RGB', (107 * len(small), 60))
    for i, sm in enumerate(small):
        mosaic.paste(sm, (i * 107, 0))
    return mosaic.quantize(colors=256, method=Image.MEDIANCUT)

def frac_changed(frames):
    tot = sum(int((frames[k-1] != frames[k]).sum()) for k in range(1, len(frames)))
    return 100.0 * tot / ((len(frames)-1) * frames[0].shape[0] * frames[0].shape[1])

# global
pal_g = build(files)
fr_g = [np.asarray(Image.open(p).convert('RGB').quantize(
    palette=pal_g, dither=Image.Dither.NONE)).astype(np.uint8) for p in files]
print('global: dolya izmenennyh pikselei %.1f%%' % frac_changed(fr_g))

# per-scene
for s, (a, b) in enumerate([(0, 31), (31, 59), (59, 75)]):
    pal_s = build(files[a:b])
    fr_s = [np.asarray(Image.open(p).convert('RGB').quantize(
        palette=pal_s, dither=Image.Dither.NONE)).astype(np.uint8)
        for p in files[a:b]]
    print('scena %d (kadr %d-%d): dolya %.1f%%'
          % (s, a, b-1, frac_changed(fr_s)))
