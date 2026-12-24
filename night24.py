import numpy as np, zlib
from PIL import Image
full=open('scena3_full.kvq','rb').read()
F=[np.frombuffer(full[30+i*921600:30+(i+1)*921600],np.uint8).reshape(720,1280) for i in range(24)]
src=open('vdk4_scena3.kvq','rb').read()
k0=np.frombuffer(src[30:30+921600],np.uint8).reshape(720,1280)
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
def sect(up,i):
    d=F[i].astype(np.int32)-up
    g=np.abs(d[:ny*blk,:nx*blk]).reshape(ny,blk,nx,blk).max(axis=(1,3))
    hot=g>T
    q=np.round(d/float(T)).astype(np.int32)
    hm=np.zeros((720,1280),bool)
    hm[:ny*blk,:nx*blk]=np.kron(hot,np.ones((blk,blk),bool))
    vals=q[hm]
    mb=zlib.compress(np.packbits(hot.astype(np.uint8)).tobytes(),9)
    db=zlib.compress((vals.clip(-96,96)+96).astype(np.uint8).tobytes(),9)
    return len(mb).to_bytes(4,'little')+mb+len(db).to_bytes(4,'little')+db
out=bytearray(b'VDKQ2C'+bytes([1,0]))
out+=int(1280).to_bytes(4,'little')+int(720).to_bytes(4,'little')+int(24).to_bytes(4,'little')
out+=int(1120).to_bytes(4,'little')+int(ANC).to_bytes(4,'little')+bytes([blk,T])
out+=k0.tobytes()+k1.tobytes()+F[8].tobytes()
cur=k1.copy()
for i in range(2,24):
    if i==ANC:
        cur=F[8].copy()
        up=cur.astype(np.int32)
    else:
        up=zmc(Image.fromarray(cur),1.120).astype(np.int32)
        ai=A[i-2]
        up[:,1279]=np.frombuffer(ai,np.uint8)[:720].astype(np.int16)
        up[:,1278]=np.frombuffer(ai,np.uint8)[720:].astype(np.int16)
        up[719,:]=np.frombuffer(B[i-2],np.uint8).astype(np.int16)
    out+=sect(up,i)
    d=F[i].astype(np.int32)-up
    g=np.abs(d[:ny*blk,:nx*blk]).reshape(ny,blk,nx,blk).max(axis=(1,3))
    hot=g>T
    q=np.round(d/float(T)).astype(np.int32)
    hm=np.zeros((720,1280),bool)
    hm[:ny*blk,:nx*blk]=np.kron(hot,np.ones((blk,blk),bool))
    cur=(up+q*T).clip(0,255).astype(np.uint8)
open('vdkq2c_scena3.kvq','wb').write(bytes(out))
print('fail zapisan: %d b (%.2f Mb) protiv 1.90 Mb u VDKQ1'%(len(out),len(out)/1e6))
d2=open('vdkq2c_scena3.kvq','rb').read()
p=30
p+=921600*3
cur=k1.copy()
sq=0.0; n=0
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
    hot=np.unpackbits(np.frombuffer(d2[p:p+lm],np.uint8)).astype(bool).reshape(ny,nx); p+=lm
    ld=int.from_bytes(d2[p:p+4],'little'); p+=4
    vals=np.frombuffer(zlib.decompress(d2[p:p+ld]),np.uint8).astype(np.int32)-96; p+=ld
    hm=np.zeros((720,1280),bool)
    hm[:ny*blk,:nx*blk]=np.kron(hot,np.ones((blk,blk),bool))
    pd=up.copy()
    pd[hm]=vals*T
    dd=pd-F[i].astype(np.int32)
    sq+=float((dd.astype(np.float64)**2).sum()); n+=dd.size
    cur=pd.clip(0,255).astype(np.uint8)
print('decode: rmse %.2f (ocenka 0.76), prochitano %d iz %d b'%(np.sqrt(sq/n),p,len(d2)))
bench='''# Bench: VDKQ1 razbor i VDKQ2C prototip
data: 2026-12-25 noch 03:20-04:05

## Format VDKQ1 (razobran)
Shapka 30 b: magic VDKQ1, ver 2.0, W=1280 H=720, kadry=24, flag sceny b21.
Telo: 2 yakorya (kadr 0 i 1, syro) + 22 bloka po 2720 b (2 kolonki 720+720, stroka 1280).
Dekod: cepochka zuma ot k1, shag 1.120, centr (640,360), bilinear; poverh - vklejka kolonok 1278/1279 i stroki 719 iz bloka i-2.
Rezultat: rmse 41.70 protiv polnogo rendera (bench govoril 44.05 - raznica osi sravneniya).

## Ceny komponentov (scena3)
- Yakor: 0.9 Mb, -3.16 rmse/edin (v processe cepochki).
- Kolca (blok): 2720 b, kromka bit-v-bit.
- Delty blk8 T4 ent-kod: ~5.0 Mb na scenu, rmse 0.81.
- Predskazanie dely po sosedu: -proval (5.47 Mb). Otkloneno.
- Maski: 0.04 Mb, xor 0.02 Mb. Goryachih blokov 30-51% kadra.

## VDKQ2C prototip (izmereno)
Fail vdkq2c_scena3.kvq, shapka 30 b, 3 yakorya + 22 sekcii (maska zlib + delty zlib, blk8 T4, yakor na kadre 8).
Rezultat v konsoli etogo progonu.
'''
open('bench.md','w').write(bench)
print('bench.md zapisan')
