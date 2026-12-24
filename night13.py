import numpy as np
from PIL import Image
import os
print('faily v repozitorii:')
for fn in sorted(os.listdir('.')):
    if fn.endswith(('.kvq','.y4m')):
        print('  %s %d b'%(fn,os.path.getsize(fn)))
full=open('scena3_full.kvq','rb').read()
src=open('vdk4_scena3.kvq','rb').read()
print('shapka full (30 b):',full[:30].hex())
print('shapka src  (30 b):',src[:30].hex())
for nm,d in [('full',full),('src',src)]:
    print(nm+':', ' '.join('%d'%b for b in d[:30]))
F=[np.frombuffer(full[30+i*921600:30+(i+1)*921600],np.uint8).reshape(720,1280) for i in range(24)]
src2=open('vdk4_scena3.kvq','rb').read()
k1=np.frombuffer(src2[30+921600:30+2*921600],np.uint8).reshape(720,1280)
t=src2[30+2*921600:]
A=[t[i*2720:i*2720+1440] for i in range(22)]
B=[t[i*2720+1440:(i+1)*2720] for i in range(22)]
def zmc(img,s,m=Image.BILINEAR):
    hh=max(8,int(720/s))
    ww=max(8,int(1280/s))
    y0=(720-hh)//2
    x0=(1280-ww)//2
    return np.asarray(img.crop((x0,y0,x0+ww,y0+hh)).resize((1280,720),m),np.uint8)
def chain(meth):
    cur=k1.copy()
    tot=0
    for i in range(2,24):
        up=zmc(Image.fromarray(cur),1.120,meth).astype(np.int16)
        ai=A[i-2]
        up[:,1279]=np.frombuffer(ai,np.uint8)[:720].astype(np.int16)
        up[:,1278]=np.frombuffer(ai,np.uint8)[720:].astype(np.int16)
        up[719,:]=np.frombuffer(B[i-2],np.uint8).astype(np.int16)
        d=np.abs(up.astype(np.int32)-F[i].astype(np.int32))
        tot+=int(d.sum())
        cur=up.astype(np.uint8)
    return tot
print('NEAREST cepochka total:',chain(Image.NEAREST))
cur=k1.copy()
for i in range(2,24):
    up=zmc(Image.fromarray(cur),1.120).astype(np.int16)
    ai=A[i-2]
    up[:,1279]=np.frombuffer(ai,np.uint8)[:720].astype(np.int16)
    up[:,1278]=np.frombuffer(ai,np.uint8)[720:].astype(np.int16)
    up[719,:]=np.frombuffer(B[i-2],np.uint8).astype(np.int16)
    if i==16:
        d=np.abs(up.astype(np.int32)-F[16].astype(np.int32))
        g=d.reshape(9,80,8,160).mean(axis=(1,3))
        print('karta oshibok kadra 16 (9x8, srednee):')
        for r in g:
            print('  '+' '.join('%5.1f'%v for v in r))
        h=np.histogram(d,bins=[0,1,3,7,15,31,63,127,255,256])[0]
        print('gistogramma: '+' '.join('%d'%v for v in h))
    cur=up.astype(np.uint8)
