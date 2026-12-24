import numpy as np, zlib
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
blk=8; T=4; ANC=8
ny=720//blk; nx=1280//blk
def pred(cur,i):
    if i==ANC:
        return F[8].astype(np.int32)
    up=zmc(Image.fromarray(cur),1.120).astype(np.int32)
    ai=A[i-2]
    up[:,1279]=np.frombuffer(ai,np.uint8)[:720].astype(np.int16)
    up[:,1278]=np.frombuffer(ai,np.uint8)[720:].astype(np.int16)
    up[719,:]=np.frombuffer(B[i-2],np.uint8).astype(np.int16)
    return up
def maskup(hot):
    hm=np.zeros((720,1280),bool)
    hm[:ny*blk,:nx*blk]=np.kron(hot,np.ones((blk,blk),bool))
    return hm
enc_cur=k1.copy(); enc_rec={}
for i in range(2,24):
    up=pred(enc_cur,i)
    d=F[i].astype(np.int32)-up
    g=np.abs(d[:ny*blk,:nx*blk]).reshape(ny,blk,nx,blk).max(axis=(1,3))
    hot=g>T
    hm=maskup(hot)
    q=np.round(d/float(T)).astype(np.int32)
    vals=q[hm]
    pd_=up.copy()
    pd_[hm]=up[hm]+vals.clip(-96,96)*T
    enc_rec[i]=pd_.copy()
    enc_cur=pd_.clip(0,255).astype(np.uint8)
d2=open('vdkq2c_scena3.kvq','rb').read()
p=30
k1d=np.frombuffer(d2[p:p+921600],np.uint8).reshape(720,1280); p+=921600
an8=np.frombuffer(d2[p:p+921600],np.uint8).reshape(720,1280); p+=921600
dec_cur=k1d.copy()
for i in range(2,24):
    up=pred(dec_cur,i)
    lm=int.from_bytes(d2[p:p+4],'little'); p+=4
    hot=np.unpackbits(np.frombuffer(zlib.decompress(d2[p:p+lm]),np.uint8)).astype(bool).reshape(ny,nx); p+=lm
    ld=int.from_bytes(d2[p:p+4],'little'); p+=4
    vals=np.frombuffer(zlib.decompress(d2[p:p+ld]),np.uint8).astype(np.int32)-96; p+=ld
    hm=maskup(hot)
    pd_=up.copy()
    pd_[hm]=up[hm]+vals*T
    denc=np.abs(enc_rec[i]-pd_).sum()
    r=np.sqrt(float(((pd_-F[i].astype(np.int32)).astype(np.float64)**2).mean()))
    print('kadr %02d: dec rmse %6.2f | rassogl rec %d | hot %d | vals %d | hot_ravno %s'%(
        i,r,denc,int(hot.sum()),len(vals),'da' if denc==0 else 'NET'))
    dec_cur=pd_.clip(0,255).astype(np.uint8)
