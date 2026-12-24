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
def delta_bits(d,blk,T):
    ny=720//blk
    nx=1280//blk
    g=np.abs(d[:ny*blk,:nx*blk]).reshape(ny,blk,nx,blk).max(axis=(1,3))
    hot=g>T
    tot=int(hot.size)
    q=np.round(d/float(T)).astype(np.int32)
    hm=np.zeros((720,1280),bool)
    hm[:ny*blk,:nx*blk]=np.kron(hot,np.ones((blk,blk),bool))
    qv=q[hm]
    clipped=int((np.abs(qv)>96).sum())
    h=np.bincount(qv.clip(-96,96)+96,minlength=193)
    h=h[h>0]
    p=h/float(h.sum())
    return tot+float(-(p*np.log2(p)).sum())*len(qv),q,hm,clipped
print('=== zavershenie setki (blk 32) ===')
for T in [2,4,8]:
    tb=0; sq=0.0; n=0; cl=0
    for idx,i in enumerate(range(2,24)):
        d=F[i].astype(np.int32)-preds[idx]
        bits,q,hm,c=delta_bits(d,32,T)
        tb+=bits; cl+=c
        pd=preds[idx]+q*T
        dd=pd-F[i].astype(np.int32)
        sq+=float((dd.astype(np.float64)**2).sum()); n+=dd.size
    mb=tb/8e6; r=np.sqrt(sq/n)
    print('blk 32 T %d: %.2f Mb, rmse %.2f, %.2f Mb/edin, clipped %d'%(T,mb,r,mb/max(0.01,41.70-r),cl))
print('=== gibrid: yakor 8 + delty blk8 T4 ===')
cur=k1.copy(); tot=0; sq=0.0; n=0
for i in range(2,24):
    if i==8:
        cur=F[8].copy()
        tot+=921600*8
        up=cur.astype(np.int32)
    else:
        up=zmc(Image.fromarray(cur),1.120).astype(np.int32)
        ai=A[i-2]
        up[:,1279]=np.frombuffer(ai,np.uint8)[:720].astype(np.int16)
        up[:,1278]=np.frombuffer(ai,np.uint8)[720:].astype(np.int16)
        up[719,:]=np.frombuffer(B[i-2],np.uint8).astype(np.int16)
    d=F[i].astype(np.int32)-up
    bits,q,hm,c=delta_bits(d,8,4)
    tot+=bits
    pd=up+q*4
    dd=pd-F[i].astype(np.int32)
    sq+=float((dd.astype(np.float64)**2).sum()); n+=dd.size
    cur=pd.clip(0,255).astype(np.uint8)
print('gibrid: %.2f Mb, rmse %.2f'%(tot/8e6,np.sqrt(sq/n)))
print('=== globalnyi kodbuk (blk8 T4, odna gistogramma na scenu) ===')
allq=[]
for idx,i in enumerate(range(2,24)):
    d=F[i].astype(np.int32)-preds[idx]
    bits,q,hm,c=delta_bits(d,8,4)
    allq.append(q[hm])
qa=np.concatenate(allq)
h=np.bincount(qa.clip(-96,96)+96,minlength=193)
h=h[h>0]
p=h/float(h.sum())
per=float(-(p*np.log2(p)).sum())
tot=0
for idx,i in enumerate(range(2,24)):
    d=F[i].astype(np.int32)-preds[idx]
    ny=720//8; nx=1280//8
    g=np.abs(d[:ny*8,:nx*8]).reshape(ny,8,nx,8).max(axis=(1,3))
    hot=g>4
    q=np.round(d/4.0).astype(np.int32)
    hm=np.zeros((720,1280),bool)
    hm[:ny*8,:nx*8]=np.kron(hot,np.ones((8,8),bool))
    tot+=int(hot.size)+int(hm.sum())*per
print('globalnyi: %.2f Mb (kodbuk %.1f bit/znach)'%(tot/8e6,per))
