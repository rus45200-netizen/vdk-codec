import glob
import numpy as np
from PIL import Image
import kvqv

files = sorted(glob.glob('frames480/f*.png'))
small = [Image.open(p).convert('RGB').resize((107, 60)) for p in files]
mosaic = Image.new('RGB', (107 * len(small), 60))
for i, s in enumerate(small):
    mosaic.paste(s, (i * 107, 0))
pal_img = mosaic.quantize(colors=256, method=Image.MEDIANCUT)
pl = np.asarray(pal_img.getpalette()[:768], np.uint8).reshape(-1, 3)

frames = [np.asarray(Image.open(p).convert('RGB').quantize(
    palette=pal_img, dither=Image.Dither.NONE)).astype(np.uint8)
    for p in files]

T = 4
tied = [frames[0]]
for k in range(1, len(frames)):
    prev, cur = frames[k-1], frames[k]
    diff = prev != cur
    d = np.sqrt(((pl[prev].astype(np.int32) -
                  pl[cur].astype(np.int32))**2).sum(axis=2))
    fixed = cur.copy()
    fixed[diff & (d <= T)] = prev[diff & (d <= T)]
    tied.append(fixed)

H, W = frames[0].shape
raw = len(tied) * H * W * 3
blob = kvqv.encode(tied, pl, anchor_every=15, path='t4_roll.kvqv')
print('T=%d: konteiner %d bait | szhatie x%.1f' % (T, len(blob), raw/len(blob)))

rec = kvqv.decode('t4_roll.kvqv')
errs = []
for k in range(len(files)):
    orig = np.asarray(Image.open(files[k]).convert('RGB')).astype(np.int32)
    errs.append(float(np.sqrt(((rec[k].astype(np.int32)-orig)**2).mean())))
print('rmse: srednii %.2f, min %.2f, max %.2f'
      % (np.mean(errs), min(errs), max(errs)))
