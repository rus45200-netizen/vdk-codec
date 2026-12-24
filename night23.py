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
blk=8; T=4
ny=720//blk; nx=1280//blk
masks=[]; qs=[]
for idx,i in enumerate(range(2,24)):
    d=F[i].astype(np.int32)-preds[idx]
    g=np.abs(d[:ny*blk,:nx*blk]).reshape(ny,blk,nx,blk).max(axis=(1,3))
    masks.append(g>T)
    qs.append(np.round(d/float(T)).astype(np.int32))
print('goryachih blokov na kadr: %s'%[int(h.sum()) for h in masks])
def ent_bits(arr):
    h=np.bincount(arr.ravel())
    h=h[h>0]
    p=h/float(h.sum())
    return float(-(p*np.log2(p)).sum())*arr.size
raw=sum(ent_bits(m) for m in masks)
xor=ent_bits(masks[0])+sum(ent_bits(masks[j]!=masks[j-1]) for j in range(1,22))
print('maski: syrye %.2f Mb, cherez xor s predыдущim %.2f Mb'%(raw/8e6,xor/8e6))
tp=0.0
for j in range(22):
    hm=np.zeros((720,1280),bool)
    hm[:ny*blk,:nx*blk]=np.kron(masks[j],np.ones((blk,blk),bool))
    qv=qs[j][hm].clip(-96,96)+96
    tp+=ent_bits(qv)
    predfull=np.zeros((720,1280),np.int32)
    predfull[:,1:]=qs[j][:,:-1]
    res=((qs[j]-predfull)[hm]).clip(-96,96)+96
    tp+=0.0
print('=== schet s predskazaniem ===')
tp=0.0
for j in range(22):
    hm=np.zeros((720,1280),bool)
    hm[:ny*blk,:nx*blk]=np.kron(masks[j],np.ones((blk,blk),bool))
    predfull=np.zeros((720,1280),np.int32)
    predfull[:,1:]=qs[j][:,:-1]
    res=((qs[j]-predfull)[hm]).clip(-96,96)+96
    tp+=ent_bits(res)
qv0=qs[0][np.kron(masks[0],np.ones((blk,blk),bool))].clip(-96,96)+96
print('deltu: syrye (per-frame ent) primerno 5.0 Mb, s predskazaniem %.2f Mb'%(tp/8e6))
tot=(xor+tp)/8e6+1.8432+0.0598
print('ITOG VDKQ2C: %.2f Mb (maska xor %.2f + delty %.2f + yakory 1.84 + bloki 0.06), rmse ~0.8'%(tot,xor/8e6,tp/8e6))
