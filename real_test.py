import os, glob
import numpy as np
from PIL import Image
import kvqv

files = sorted(glob.glob('frames/f*.png'))
print('kadrov: %d' % len(files))

frames = []
for p in files:
    im = Image.open(p).convert('RGB')
    q = im.quantize(colors=256, method=Image.MEDIANCUT)
    frames.append(np.asarray(q).astype(np.uint8))
pal = np.asarray(q.getpalette()[:768], np.uint8).reshape(-1, 3)

H, W = frames[0].shape
raw = len(frames) * H * W * 3
print('razmer kadra: %dx%d, RGB raw: %d bait' % (W, H, raw))

blob = kvqv.encode(frames, pal, anchor_every=15, path='real_roll.kvqv')
print('konteiner KVQ-V: %d bait | szhatie x%.1f' % (len(blob), raw/len(blob)))

# raskladka razmerov po blokam
data = open('real_roll.kvqv','rb').read()
off = 12 + 768
sizes = []
for k in range(len(frames)):
    L = int.from_bytes(data[off:off+4], 'little')
    off += 4 + L
    sizes.append(L)
a = [s for i,s in enumerate(sizes) if i % 15 == 0]
d = [s for i,s in enumerate(sizes) if i % 15 != 0]
print('yakorov: %d, srednii %.0f KB' % (len(a), np.mean(a)/1024))
print('delt: %d | srednaya %.1f KB, min %.1f, max %.1f'
      % (len(d), np.mean(d)/1024, min(d)/1024, max(d)/1024))
print('delenie srednei dely na razmer kadra: %.1f%%'
      % (100*np.mean(d)/(H*W)))
