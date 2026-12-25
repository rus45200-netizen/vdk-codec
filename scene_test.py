import glob
import numpy as np
from PIL import Image
import kvqv

files = sorted(glob.glob('frames480/f*.png'))
segments = [(0, 31), (31, 59), (59, 75)]
total_blob, total_raw, errs = 0, 0, []

for s, (a, b) in enumerate(segments):
    seg = files[a:b]
    small = [Image.open(p).convert('RGB').resize((107, 60)) for p in seg]
    mosaic = Image.new('RGB', (107 * len(small), 60))
    for i, sm in enumerate(small):
        mosaic.paste(sm, (i * 107, 0))
    pal_img = mosaic.quantize(colors=256, method=Image.MEDIANCUT)
    pl = np.asarray(pal_img.getpalette()[:768], np.uint8).reshape(-1, 3)

    frames = [np.asarray(Image.open(p).convert('RGB').quantize(
        palette=pal_img, dither=Image.Dither.NONE)).astype(np.uint8)
        for p in seg]
    H, W = frames[0].shape
    raw = len(frames) * H * W * 3
    blob = kvqv.encode(frames, pl, anchor_every=15,
                       path='scene%d.kvqv' % s)
    print('scena %d: kadr %d-%d, konteiner %d bait, yakorov %d'
          % (s, a, b-1, len(blob), (b-a+14)//15))
    total_blob += len(blob)
    total_raw += raw

    rec = kvqv.decode('scene%d.kvqv' % s)
    for k in range(len(seg)):
        orig = np.asarray(Image.open(seg[k]).convert('RGB')).astype(np.int32)
        errs.append(float(np.sqrt(((rec[k].astype(np.int32)-orig)**2).mean())))

print('itog: konteiner %d bait | szhatie x%.1f'
      % (total_blob, total_raw/total_blob))
print('rmse: srednii %.2f, min %.2f, max %.2f'
      % (np.mean(errs), min(errs), max(errs)))
