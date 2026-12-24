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
blk=8; ANC=8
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
def encode(T):
    out=bytearray(b'VDKQ2C'+bytes([1,0]))
    out+=int(1280).to_bytes(4,'little')+int(720).to_bytes(4,'little')+int(24).to_bytes(4,'little')
    out+=int(1120).to_bytes(4,'little')+int(ANC).to_bytes(4,'little')+bytes([blk,T])
    out+=k1.tobytes()+F[8].tobytes()
    cur=k1.copy()
    sq=0.0; n=0
    for i in range(2,24):
        up=pred(cur,i)
        d=F[i].astype(np.int32)-up
        g=np.abs(d[:ny*blk,:nx*blk]).reshape(ny,blk,nx,blk).max(axis=(1,3))
        hot=g>T
        q=np.round(d/float(T)).astype(np.int32)
        hm=np.zeros((720,1280),bool)
        hm[:ny*blk,:nx*blk]=np.kron(hot,np.ones((blk,blk),bool))
        vals=q[hm]
        mb=zlib.compress(np.packbits(hot.astype(np.uint8)).tobytes(),9)
        db=zlib.compress((vals.clip(-96,96)+96).astype(np.uint8).tobytes(),9)
        out+=len(mb).to_bytes(4,'little')+mb+len(db).to_bytes(4,'little')+db
        pd_=up.copy()
        pd_[hm]=up[hm]+vals.clip(-96,96)*T
        dd=pd_-F[i].astype(np.int32)
        sq+=float((dd.astype(np.float64)**2).sum()); n+=dd.size
        cur=pd_.clip(0,255).astype(np.uint8)
    return bytes(out),np.sqrt(sq/n)
res={}
for T in [2,4,8]:
    b,r=encode(T)
    res[T]=(b,r)
    print('zakrytyi cikl T%d: %d b (%.2f Mb), chestnyi rmse %.2f'%(T,len(b),len(b)/1e6,r))
open('vdkq2c_scena3.kvq','wb').write(res[4][0])
d2=res[4][0]
p=30
k1d=np.frombuffer(d2[p:p+921600],np.uint8).reshape(720,1280); p+=921600
an8=np.frombuffer(d2[p:p+921600],np.uint8).reshape(720,1280); p+=921600
cur=k1d.copy()
sq=0.0; n=0
for i in range(2,24):
    if i==ANC:
        up=an8.astype(np.int32)
    else:
        up=zmc(Image.fromarray(cur),1.120).astype(np.int32)
        ai=A[i-2]
        up[:,1279]=np.frombuffer(ai,np.uint8)[:720].astype(np.int16)
        up[:,1278]=np.frombuffer(ai,np.uint8)[720:].astype(np.int16)
        up[719,:]=np.frombuffer(B[i-2],np.uint8).astype(np.int16)
    lm=int.from_bytes(d2[p:p+4],'little'); p+=4
    hot=np.unpackbits(np.frombuffer(zlib.decompress(d2[p:p+lm]),np.uint8)).astype(bool).reshape(ny,nx); p+=lm
    ld=int.from_bytes(d2[p:p+4],'little'); p+=4
    vals=np.frombuffer(zlib.decompress(d2[p:p+ld]),np.uint8).astype(np.int32)-96; p+=ld
    hm=np.zeros((720,1280),bool)
    hm[:ny*blk,:nx*blk]=np.kron(hot,np.ones((blk,blk),bool))
    pd_=up.copy()
    pd_[hm]=up[hm]+vals*T
    dd=pd_-F[i].astype(np.int32)
    sq+=float((dd.astype(np.float64)**2).sum()); n+=dd.size
    cur=pd_.clip(0,255).astype(np.uint8)
print('decode T4: rmse %.2f, prochitano %d iz %d b'%(np.sqrt(sq/n),p,len(d2)))
