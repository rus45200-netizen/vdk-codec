import glob, time
import numpy as np
from PIL import Image
import kvqv

files = sorted(glob.glob('frames480/f*.png'))
print('kadrov: %d' % len(files))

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
print('razmer kadra: %dx%d, RGB raw: %d bait' % (W, H, raw))

t0 = time.time()
blob = kvqv.encode(frames, pl, anchor_every=15, path='real_roll480.kvqv')
t_enc = time.time() - t0
print('konteiner: %d bait | szhatie x%.1f | kodirovanie %.1f s'
      % (len(blob), raw/len(blob), t_enc))

data = open('real_roll480.kvqv','rb').read()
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
print('potok: %.1f Mbit/s' % (len(blob)*8/5/1e6))
