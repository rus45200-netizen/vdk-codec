import glob
import numpy as np
from PIL import Image
import kvqv

files = sorted(glob.glob('frames/f*.png'))
small = [Image.open(p).convert('RGB').resize((107, 60)) for p in files]
mosaic = Image.new('RGB', (107 * len(small), 60))
for i, s in enumerate(small):
    mosaic.paste(s, (i * 107, 0))
pal_img = mosaic.quantize(colors=256, method=Image.MEDIANCUT)

frames = [np.asarray(Image.open(p).convert('RGB').quantize(
    palette=pal_img, dither=Image.Dither.NONE)).astype(np.uint8)
    for p in files]

rec = kvqv.decode('real_roll2.kvqv')
errs = []
for k in range(len(files)):
    orig = np.asarray(Image.open(files[k]).convert('RGB')).astype(np.int32)
    errs.append(float(np.sqrt(((rec[k].astype(np.int32)-orig)**2).mean())))
print('rmse: srednii %.2f, min %.2f, max %.2f'
      % (np.mean(errs), min(errs), max(errs)))
