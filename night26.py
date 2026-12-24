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
enc_cur=k1.copy(); enc_pd={}
enc_up={}
for i in range(2,24):
    up=pred(enc_cur,i)
    enc_up[i]=up.copy()
    d=F[i].astype(np.int32)-up
    q=np.round(d/float(T)).astype(np.int32)
    pd_=up+q*T
    enc_pd[i]=pd_.copy()
    enc_cur=pd_.clip(0,255).astype(np.uint8)
d2=open('vdkq2c_scena3.kvq','rb').read()
p=30+921600*3
dec_cur=k1.copy()
first=None
for i in range(2,24):
    up=pred(dec_cur,i)
    lm=int.from_bytes(d2[p:p+4],'little'); p+=4
    mb=zlib.decompress(d2[p:p+lm]); p+=lm
    hot=np.unpackbits(np.frombuffer(mb,np.uint8)).astype(bool).reshape(ny,nx)
    ld=int.from_bytes(d2[p:p+4],'little'); p+=4
    vb=zlib.decompress(d2[p:p+ld]); p+=ld
    vals=np.frombuffer(vb,np.uint8).astype(np.int32)-96
    hm=np.zeros((720,1280),bool)
    hm[:ny*blk,:nx*blk]=np.kron(hot,np.ones((blk,blk),bool))
    dup=int(np.abs(up.astype(np.int32)-enc_up[i]).sum())
    pd_=up.copy()
    pd_[hm]=vals*T
    if first is None and dup>0:
        first=i
    print('kadr %02d: rasxozhdenie predskazaniya %d | hot %d vs %d | vals %d'%(
        i,dup,int(hm.sum()),int(np.abs(enc_pd[i]-enc_up[i]).astype(bool).sum()*0+((np.abs(enc_pd[i]-enc_up[i])>0).sum())),len(vals)))
    dec_cur=pd_.clip(0,255).astype(np.uint8)
print('pervyi kadr s rasxozhdeniem predskazaniya:',first)
sq=0.0; n=0
for i in range(2,24):
    dd=enc_pd[i]-F[i].astype(np.int32)
    sq+=float((dd.astype(np.float64)**2).sum()); n+=dd.size
print('etalon zapisannoi cepi: rmse %.2f'%np.sqrt(sq/n))
