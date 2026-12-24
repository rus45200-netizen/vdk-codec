import numpy as np
from PIL import Image
full=open('scena3_full.kvq','rb').read()
F=[np.frombuffer(full[30+i*921600:30+(i+1)*921600],np.uint8).reshape(720,1280) for i in range(24)]
src=open('vdk4_scena3.kvq','rb').read()
k1=np.frombuffer(src[30+921600:30+2*921600],np.uint8).reshape(720,1280)
t=src[30+2*921600:]
A=[t[i*2720:i*2720+1440] for i in range(22)]
B=[t[i*2720+1440:(i+1)*2720] for i in range(22)]
def zm(img,s,m=Image.BILINEAR):
    hh=max(8,int(720/s))
    ww=max(8,int(1280/s))
    y0=(720-hh)//2
    x0=(1280-ww)//2
    return np.asarray(img.crop((x0,y0,x0+ww,y0+hh)).resize((1280,720),m),np.uint8)
mask=np.ones((720,1280),bool)
mask[719,:]=False
mask[:,1278:]=False
def run(sf,order):
    cur=k1.copy()
    ti=0; te=0; sq=0.0
    for i in range(2,24):
        up=zm(Image.fromarray(cur),sf).astype(np.int16)
        ai=A[i-2]
        c1=np.frombuffer(ai,np.uint8)[:720].astype(np.int16)
        c2=np.frombuffer(ai,np.uint8)[720:].astype(np.int16)
        bot=np.frombuffer(B[i-2],np.uint8).astype(np.int16)
        if order==0:
            up[:,1279]=c1
            up[:,1278]=c2
        else:
            up[:,1279]=c2
            up[:,1278]=c1
        up[719,:]=bot
        d=np.abs(up.astype(np.int32)-F[i].astype(np.int32))
        ti+=int(d[mask].sum())
        te+=int(d[~mask].sum())
        sq+=float((d.astype(np.float64)**2).mean())
        cur=up.astype(np.uint8)
    return ti,te,(sq/22.0)**0.5
best=None
s=1.108
while s<1.125:
    for o in [0,1]:
        ti,te,r=run(round(s,3),o)
        print('s=%.3f p=%d: interior %d edge %d rmse %.2f'%(s,o,ti,te,r))
        if best is None or ti<best[0]:
            best=(ti,te,r,round(s,3),o)
    s+=0.002
print('BEST: s=%.3f order=%d interior %d edge %d rmse %.2f'%(best[3],best[4],best[0],best[1],best[2]))
