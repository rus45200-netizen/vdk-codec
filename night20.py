import numpy as np
from PIL import Image
full=open('scena3_full.kvq','rb').read()
F=[np.frombuffer(full[30+i*921600:30+(i+1)*921600],np.uint8).reshape(720,1280) for i in range(24)]
src=open('vdk4_scena3.kvq','rb').read()
k1=np.frombuffer(src[30+921600:30+2*921600],np.uint8).reshape(720,1280)
t=src[30+2*921600:]
A=[t[i*2720:i*2720+1440] for i in range(22)]
B=[t[i*2720+1440:(i+1)*2720] for i in range(22)]
def zmc(img,s,m=Image.BILINEAR):
    hh=max(8,int(720/s))
    ww=max(8,int(1280/s))
    y0=(720-hh)//2
    x0=(1280-ww)//2
    return np.asarray(img.crop((x0,y0,x0+ww,y0+hh)).resize((1280,720),m),np.uint8)
preds=[]
cur=k1.copy()
for i in range(2,24):
    up=zmc(Image.fromarray(cur),1.120).astype(np.int16)
    ai=A[i-2]
    up[:,1279]=np.frombuffer(ai,np.uint8)[:720].astype(np.int16)
    up[:,1278]=np.frombuffer(ai,np.uint8)[720:].astype(np.int16)
    up[719,:]=np.frombuffer(B[i-2],np.uint8).astype(np.int16)
    preds.append(up.astype(np.uint8))
    cur=up.astype(np.uint8)
print('baza: rmse %.2f'%float(np.sqrt(np.mean([( (p.astype(np.int32)-F[i+2].astype(np.int32))**2).mean() for i,p in enumerate(preds)]))))
for blk in [16,32,64]:
    nb=(720//blk)*(1280//blk)
    for T in [4,8,16,32]:
        tb=0; sq=0.0; n=0
        for idx,i in enumerate(range(2,24)):
            d=F[i].astype(np.int32)-preds[idx].astype(np.int32)
            g=np.abs(d[:720//blk*blk,:1280//blk*blk]).reshape(720//blk,blk,1280//blk,blk).max(axis=(1,3))
            hot=g>T
            tb+=int(hot.sum())*blk*blk+int(hot.sum())*2
            q=np.round(d/float(max(T,1))).clip(-255,255)
            pd=preds[idx].astype(np.int32).copy()
            for yy in range(720//blk):
                for xx in range(1280//blk):
                    if hot[yy,xx]:
                        y0=yy*blk; x0=xx*blk
                        pd[y0:y0+blk,x0:x0+blk]+=q[y0:y0+blk,x0:x0+blk].astype(np.int32)
            dd=pd-F[i].astype(np.int32)
            sq+=float((dd.astype(np.float64)**2).sum()); n+=dd.size
        print('blk %d T %d: %d b (%.2fx kvq1) rmse %.2f'%(blk,T,tb,tb/1903070.0,np.sqrt(sq/n)))
