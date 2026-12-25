import glob
import numpy as np
from PIL import Image

files = sorted(glob.glob('frames480/f*.png'))
small = [Image.open(p).convert('RGB').resize((107, 60)) for p in files]
mosaic = Image.new('RGB', (107 * len(small), 60))
for i, s in enumerate(small):
    mosaic.paste(s, (i * 107, 0))
pal_img = mosaic.quantize(colors=256, method=Image.MEDIANCUT)
pl = np.asarray(pal_img.getpalette()[:768],
                np.uint8).reshape(-1, 3).astype(np.int32)

frames = [np.asarray(Image.open(p).convert('RGB').quantize(
    palette=pal_img, dither=Image.Dither.NONE)).astype(np.uint8)
    for p in files]
H, W = frames[0].shape

print('porog | pikselei v maske | szhatie maski | cena v rmse')
for T in [0, 1, 2, 4, 8]:
    kept, total, lost_sq = 0, 0, 0.0
    for k in range(1, len(frames)):
        prev, cur = frames[k-1], frames[k]
        diff = prev != cur
        d = np.sqrt(((pl[prev] - pl[cur])**2).sum(axis=2))
        drop = diff & (d <= T)
        kept += int((diff & ~drop).sum())
        total += int(diff.sum())
        lost_sq += float(((pl[prev][drop] - pl[cur][drop])**2).sum())
    gain = 100.0 * (total - kept) / total if total else 0.0
    cost = np.sqrt(lost_sq / (len(frames) * H * W * 3))
    print('%4d | %8d | %11.1f%% | %10.3f' % (T, kept, gain, cost))
