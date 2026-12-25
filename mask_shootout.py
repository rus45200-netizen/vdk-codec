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
        b = n & 0x7F
        n >>= 7
        out += bytes([b | (0x80 if n else 0)])
        if not n:
            return out

pal_g = build(files)
fr_g = q(files, pal_g)

for s, (a, b) in enumerate([(0, 31), (31, 59), (59, 75)]):
    t_i32, t_var, t_bit = 0, 0, 0
    for k in range(a+1, b):
        flat = (fr_g[k-1] != fr_g[k]).ravel()
        edges = np.flatnonzero(flat[1:] != flat[:-1]) + 1
        runs = np.diff(np.concatenate(([0], edges, [flat.size])))
        t_i32 += len(zlib.compress(runs.astype(np.int32).tobytes(), 9))
        t_var += len(zlib.compress(b''.join(varint(int(r))
                 for r in runs), 9))
        t_bit += len(zlib.compress(np.packbits(flat).tobytes(), 9))
    n = b - a - 1
    print('scena %d: RLE-i32 %4.1f KB/kadr | RLE-varint %4.1f | bitplan %4.1f'
          % (s, t_i32/n/1024, t_var/n/1024, t_bit/n/1024))
