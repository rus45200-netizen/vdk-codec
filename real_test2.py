import glob
import numpy as np
from PIL import Image
import kvqv

files = sorted(glob.glob('frames/f*.png'))
print('kadrov: %d' % len(files))

# mozaika: kazhdyi kadr umenshaem i skleivaem v odno izobrazhenie
small = [Image.open(p).convert('RGB').resize((107, 60)) for p in files]
mosaic = Image.new('RGB', (107 * len(small), 60))
for i, s in enumerate(small):
    mosaic.paste(s, (i * 107, 0))
pal_img = mosaic.quantize(colors=256, method=Image.MEDIANCUT)
pl = np.asarray(pal_img.getpalette()[:768], np.uint8).reshape(-1, 3)

frames = [np.asarray(Image.open(p).convert('RGB').quantize(
    palette=pal_img, dither=Image.Dither.NONE)).astype(np.uint8)
    for p in files]
H, W = frames[0].shape
raw = len(frames) * H * W * 3

blob = kvqv.encode(frames, pl, anchor_every=15, path='real_roll2.kvqv')
print('konteiner: %d bait | szhatie x%.1f' % (len(blob), raw/len(blob)))

data = open('real_roll2.kvqv','rb').read()
off = 12 + 768
sizes = []
for k in range(len(files)):
    L = int.from_bytes(data[off:off+4], 'little')
    off += 4 + L
    sizes.append(L)
a = [s for i,s in enumerate(sizes) if i % 15 == 0]
d = [s for i,s in enumerate(sizes) if i % 15 != 0]
print('yakorov: %d, srednii %.0f KB' % (len(a), np.mean(a)/1024))
print('delt: %d | srednaya %.1f KB, min %.1f, max %.1f'
      % (len(d), np.mean(d)/1024, min(d)/1024, max(d)/1024))
print('dolya izmenennyh pikselei: %.1f%%' % (100*np.mean(d)/(H*W)))
