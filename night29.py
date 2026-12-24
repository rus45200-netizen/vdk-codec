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
d2=open('vdkq2c_scena3.kvq','rb').read()
p=30+921600*2
cur=k1.copy()
sq=0.0; n=0
frames={}
for i in range(2,24):
    if i==ANC:
        up=F[8].astype(np.int32)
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
    frames[i]=cur.copy()
print('decode T4 (yavno!): rmse %.2f, prochitano %d iz %d b'%(np.sqrt(sq/n),p,len(d2)))
for fi in [8,23]:
    pair=np.concatenate([F[fi],np.full((720,4),255,np.uint8),frames[fi]],axis=1)
    Image.fromarray(pair).save('vdkq2c_kadr%02d_sravnenie.png'%fi)
    print('sravnenie kadra %02d: render sleva, decode sprava -> vdkq2c_kadr%02d_sravnenie.png'%(
fi,fi))
bench='''# Bench: VDKQ1 razbor i VDKQ2C prototip
data: 2026-12-25 noch 03:20-04:13

## Format VDKQ1 (razobran)
Shapka 30 b: magic VDKQ1, ver 2.0, W=1280 H=720, kadry=24, flag sceny b21.
Telo: 2 yakorya (kadr 0 i 1, syro) + 22 bloka po 2720 b (2 kolonki 720+720, stroka 1280).
Dekod: cepochka zuma ot k1, shag 1.120, centr (640,360), bilinear; poverh - vklejka kolonok 1278/1279 i stroki 719 iz bloka i-2.
Rezultat: rmse 41.70 protiv polnogo rendera.

## Ceny komponentov (scena3)
- Yakor: 0.9 Mb, -3.16 rmse/edin (v processe cepochki).
- Kolca (blok): 2720 b, kromka bit-v-bit.
- Delty blk8 T4: ~5.0 Mb na scenu. Predskazanie po sosedu: proval. Maski xor: 0.02 Mb.
- Goryachih blokov 30-51% kadra. NEAREST huze, LANCZOS huze.

## Uroki
1. Otkrytyi cikl l'stit: vsya smeta merilas s nestorguemymi pravkami. Tolko zamknutyi cikl.
2. Zatenenie peremennoi: T iz cikla svodki pereshla v dekod (vals*8 vmesto *4) -> fiktivnyi rmse 35.41. Diagnostika pokadrovoi diff: rassogl rec 0 na vseh kadrax -> kodek cel, vinovata peremennaya.

## VDKQ2C (zamknutyi cikl, itog)
- T2: 6.67 Mb, rmse 1.44
- T4: 6.00 Mb, rmse 0.79  <- vybor
- T8: 5.34 Mb, rmse 1.42
File: vdkq2c_scena3.kvq, shapka 30 b + 2 yakorya (k1, kadr 8) + 22 sekcii (maska zlib + delty zlib, blk8 T4).
Sravnenie kadr 8 i 23: vdkq2c_kadr08/23_sravnenie.png.
'''
open('bench.md','w').write(bench)
print('bench.md perepisan: itogi nochi')
