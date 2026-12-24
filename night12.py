import numpy as np
from PIL import Image
full=open('scena3_full.kvq','rb').read()
F=[np.frombuffer(full[30+i*921600:30+(i+1)*921600],np.uint8).reshape(720,1280) for i in range(24)]
src=open('vdk4_scena3.kvq','rb').read()
k1=np.frombuffer(src[30+921600:30+2*921600],np.uint8).reshape(720,1280)
t=src[30+2*921600:]
A=[t[i*2720:i*2720+1440] for i in range(22)]
B=[t[i*2720+1440:(i+1)*2720] for i in range(22)]
FI=[f.astype(np.int32) for f in F]
KI=k1.astype(np.int32)
def zmc(img,s,cx,cy,m=Image.BILINEAR):
    hh=max(8,int(720/s))
    ww=max(8,int(1280/s))
    x0=int(round(cx-ww/2.0))
    y0=int(round(cy-hh/2.0))
    x0=max(0,min(1280-ww,x0))
    y0=max(0,min(720-hh,y0))
    return np.asarray(img.crop((x0,y0,x0+ww,y0+hh)).resize((1280,720),m),np.uint8)
msk=np.ones((720,1280),bool)
msk[719,:]=False
msk[:,1278:]=False
msk4=msk[::4,::4]
print('grubaya setka (odin shag, interior, podvyborka 4):')
res=[]
for s in [1.112,1.116,1.120,1.124]:
    for cx in [600,620,640,660,680]:
        for cy in [330,350,360,370,390]:
            tot=0
            for i in [2,8,16,23]:
                up=zmc(Image.fromarray(F[i-1]),s,cx,cy).astype(np.int32)
                d=np.abs(up[::4,::4]-FI[i][::4,::4])
                tot+=int(d[msk4].sum())
            res.append((tot,s,cx,cy))
res.sort()
for r in res[:8]:
    print('SAD4=%d s=%.3f cx=%d cy=%d'%r)
print('polnyi cepochka s luchshimi parametrami:')
for (tot,s,cx,cy) in res[:3]:
    cur=k1.copy()
    ti=0; te=0; sq=0.0
    for i in range(2,24):
        up=zmc(Image.fromarray(cur),s,cx,cy).astype(np.int16)
        ai=A[i-2]
        up[:,1279]=np.frombuffer(ai,np.uint8)[:720].astype(np.int16)
        up[:,1278]=np.frombuffer(ai,np.uint8)[720:].astype(np.int16)
        up[719,:]=np.frombuffer(B[i-2],np.uint8).astype(np.int16)
        d=np.abs(up.astype(np.int32)-FI[i])
        ti+=int(d[msk].sum())
        te+=int(d[~msk].sum())
        sq+=float((d.astype(np.float64)**2).mean())
        cur=up.astype(np.uint8)
    print('s=%.3f cx=%d cy=%d: interior %d edge %d rmse %.2f'%(s,cx,cy,ti,te,(sq/22.0)**0.5))
bs,bbx,bby=res[0][1],res[0][2],res[0][3]
cur=k1.copy()
ti=0; te=0; sq=0.0
for i in range(2,24):
    up=zmc(Image.fromarray(cur),bs,bbx,bby,Image.LANCZOS).astype(np.int16)
    ai=A[i-2]
    up[:,1279]=np.frombuffer(ai,np.uint8)[:720].astype(np.int16)
    up[:,1278]=np.frombuffer(ai,np.uint8)[720:].astype(np.int16)
    up[719,:]=np.frombuffer(B[i-2],np.uint8).astype(np.int16)
    d=np.abs(up.astype(np.int32)-FI[i])
    ti+=int(d[msk].sum())
    te+=int(d[~msk].sum())
    sq+=float((d.astype(np.float64)**2).mean())
    cur=up.astype(np.uint8)
print('LANCZOS s=%.3f cx=%d cy=%d: interior %d edge %d rmse %.2f'%(bs,bbx,bby,ti,te,(sq/22.0)**0.5))
