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
    preds.append(up.astype(np.int32))
    cur=up.astype(np.uint8)
print('=== entropiinaya smeta dlya delta-blokov ===')
for blk in [8,16,32]:
    for T in [2,4,8]:
        tot_bits=0; sq=0.0; n=0
        for idx,i in enumerate(range(2,24)):
            d=F[i].astype(np.int32)-preds[idx]
            g=np.abs(d[:720//blk*blk,:1280//blk*blk]).reshape(720//blk,blk,1280//blk,blk).max(axis=(1,3))
            hot=g>T
            nb=int(hot.sum())
            tot_bits+=hot.size
            q=np.round(d/float(T)).astype(np.int32)
            qv=q[hot.repeat(blk,0).reshape(720//blk,blk,1280//blk,blk) if False else np.kron(hot,np.ones((blk,blk),bool))]
            h=np.bincount(qv.clip(-64,64)+64,minlength=129)[np.bincount(qv.clip(-64,64)+64,minlength=129)>0]
            p=h/float(h.sum())
            bits=float(-(p*np.log2(p)).sum())*len(qv)
            tot_bits+=bits
            pd=preds[idx]+q*T
            dd=pd-F[i].astype(np.int32)
            sq+=float((dd.astype(np.float64)**2).sum()); n+=dd.size
        mb=tot_bits/8.0/1e6
        r=np.sqrt(sq/n)
        print('blk %d T %d: %.2f Mb, rmse %.2f, %.2f Mb/edin'%(blk,T,mb,r,mb/max(0.01,41.70-r)))
print('=== gibrid: yakor 8 + delty (blk16 T4) ===')
cur=k1.copy(); tot_bits=0; sq=0.0; n=0
blk=16; T=4
for idx,i in enumerate(range(2,24)):
    if i==8:
        cur=F[8].copy(); tot_bits+=921600*8
    up=zmc(Image.fromarray(cur),1.120 if i!=8 else 1.0).astype(np.int32)
    if i!=8:
        ai=A[i-2]
        up[:,1279]=np.frombuffer(ai,np.uint8)[:720].astype(np.int16)
        up[:,1278]=np.frombuffer(ai,np.uint8)[720:].astype(np.int16)
        up[719,:]=np.frombuffer(B[i-2],np.uint8).astype(np.int16)
    d=F[i].astype(np.int32)-up
    g=np.abs(d[:720//blk*blk,:1280//blk*blk]).reshape(720//blk,blk,1280//blk,blk).max(axis=(1,3))
    hot=g>T
    tot_bits+=hot.size
    q=np.round(d/float(T)).astype(np.int32)
    qv=q[np.kron(hot,np.ones((blk,blk),bool))]
    h=np.bincount(qv.clip(-64,64)+64,minlength=129)
    h=h[h>0]
    p=h/float(h.sum())
    tot_bits+=float(-(p*np.log2(p)).sum())*len(qv)
    pd=up+q*T
    dd=pd-F[i].astype(np.int32)
    sq+=float((dd.astype(np.float64)**2).sum()); n+=dd.size
    cur=pd.clip(0,255).astype(np.uint8)
mb=tot_bits/8.0/1e6
r=np.sqrt(sq/n)
print('gibrid: %.2f Mb, rmse %.2f, %.2f Mb/edin'%(mb,r,mb/max(0.01,41.70-r)))
