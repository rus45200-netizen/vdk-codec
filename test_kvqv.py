import numpy as np
from PIL import Image, ImageDraw
import kvqv

img = Image.open('jt_page-11.png').convert('RGB')
pal_img = img.quantize(colors=256, method=Image.MEDIANCUT)
pl = np.asarray(pal_img.getpalette()[:768], np.uint8).reshape(-1, 3)
H, W = 1163, 726

frames, refs = [], []
for k in range(10):
    fr = img.copy()
    y = 100 + k * 80
    ImageDraw.Draw(fr).rectangle([80, y, W-80, y+60],
                                 fill=(20, 20, 40))
    frames.append(np.asarray(fr.quantize(palette=pal_img,
            dither=Image.Dither.NONE)).astype(np.uint8))
    refs.append(np.asarray(fr).astype(np.int32))

blob = kvqv.encode(frames, pl, anchor_every=5, path='test_roll.kvqv')
print('konteiner: %d bait' % len(blob))
rec = kvqv.decode('test_roll.kvqv')

ok = True
for k in range(10):
    etalon = pl[frames[k]].astype(np.int32)
    r_cnt = float(np.sqrt(((rec[k].astype(np.int32)-etalon)**2).mean()))
    r_pal = float(np.sqrt(((rec[k].astype(np.int32)-refs[k])**2).mean()))
    ok = ok and r_cnt == 0.0
    print('kad %d: konteiner %.2f | palita %.2f' % (k, r_cnt, r_pal))
print('samoprovka:', ok)
