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

def varint(n):
    out = b''
    while True:
        b_ = n & 0x7F; n >>= 7
        out += bytes([b_ | (0x80 if n else 0)])
        if not n:
            return out

pal_g = build(files)
fr_g = q(files, pal_g)

for s, (a, b) in enumerate([(0, 31), (31, 59), (59, 75)]):
    t_z, t_r, H0, nval = 0, 0, 0.0, 0
    for k in range(a + 1, b):
        vals = fr_g[k][(fr_g[k-1] != fr_g[k])]
        if vals.size == 0:
            continue
        vb = vals.tobytes()
        t_z += len(zlib.compress(vb, 9))
        same = vals[1:] == vals[:-1]
        edges = np.flatnonzero(~same)
        runs = np.diff(np.concatenate(([0], edges + 1, [vals.size])))
        heads = vals[np.concatenate(([0], edges + 1))]
        t_r += len(zlib.compress(
            b''.join(varint(int(r)) for r in runs) + heads.tobytes(), 9))
        cnt = np.bincount(vals, minlength=256).astype(float)
        p = cnt[cnt > 0] / cnt.sum()
        H0 += float(-(p * np.log2(p)).sum()) * vals.size / 8
        nval += vals.size
    n = b - a - 1
    print('scena %d: zlib %.1f KB/kadr | rle+varint %.1f | H0 %.1f (%.2f bit/znach)'
          % (s, t_z/n/1024, t_r/n/1024, H0/n/1024, H0*8/nval))
