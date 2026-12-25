# PNG-rezhim: decode -> kadry v otdelnuyu papku
import sys, os
import numpy as np
from PIL import Image
import vdkq2c

src = open(sys.argv[1], 'rb').read()
d2 = open(sys.argv[2], 'rb').read()
outdir = sys.argv[3]
A, B = vdkq2c.load_edges_vdkq1(src)
fr = vdkq2c.decode(d2, A, B)
if 0 not in fr:
    fr[0] = np.frombuffer(src[30:30 + vdkq2c.FRAME],
                          np.uint8).reshape(720, 1280)
if 1 not in fr:
    fr[1] = np.frombuffer(src[30 + vdkq2c.FRAME:30 + 2 * vdkq2c.FRAME],
                          np.uint8).reshape(720, 1280)
if 8 not in fr:
    fr[8] = np.frombuffer(d2[30:30 + vdkq2c.FRAME],
                          np.uint8).reshape(720, 1280)
os.makedirs(outdir, exist_ok=True)
for i in sorted(fr):
    Image.fromarray(fr[i]).save(os.path.join(outdir, 'kad_%02d.png' % i))
print('zapisano png:', len(fr))
