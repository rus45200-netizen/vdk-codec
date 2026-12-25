import glob, zlib
import numpy as np
from PIL import Image

files = sorted(glob.glob('frames480/f*.png'))

def build(seg):
    small = [Image.open(p).convert('RGB').resize((107, 60)) for p in seg]
    mo = Image.new('RGB', (107 * len(small), 60))
    for i, s in enumerate(small):
        mo.paste(s, (i * 107, 0))
    return mo.quantize(colors=256, method=Image.MEDIANCUT)

def q(ff, pal):
    return [np.asarray(Image.open(p).convert('RGB').quantize(
        palette=pal, dither=Image.Dither.NONE)).astype(np.uint8)
        for p in ff]

def anatomy(fr):
    tot_px, tot_runs, tot_vz, tot_mz = 0, 0, 0, 0
    for k in range(1, len(fr)):
        diff = fr[k-1] != fr[k]
        flat = diff.ravel()
        edges = np.flatnonzero(flat[1:] != flat[:-1]) + 1
        runs = np.diff(np.concatenate(([0], edges, [flat.size])))
        vals = fr[k][diff]
        tot_px += int(diff.sum())
        tot_runs += runs.size
        tot_vz += len(zlib.compress(vals.tobytes(), 9))
        tot_mz += len(zlib.compress(runs.astype(np.int32).tobytes(), 9))
    return tot_px, tot_runs, tot_vz, tot_mz

pal_g = build(files)
fr_g = q(files, pal_g)
for s, (a, b) in enumerate([(0, 31), (31, 59), (59, 75)]):
    for name, fr in [('global', fr_g[a:b]),
                     ('dedic ', q(files[a:b], build(files[a:b])))]:
        px, rn, vz, mz = anatomy(fr)
        print('scena %d %s: pikselei %7d | serii %7d | znach %4d KB | maska %4d KB'
              % (s, name, px, rn, vz // 1024, mz // 1024))
