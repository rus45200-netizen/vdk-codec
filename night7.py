import numpy as np
from PIL import Image
full=open('scena3_full.kvq','rb').read()
F=[np.frombuffer(full[30+i*921600:30+(i+1)*921600],np.uint8).reshape(720,1280) for i in range(24)]
src=open('vdk4_scena3.kvq','rb').read()
k1=np.frombuffer(src[30+921600:30+2*921600],np.uint8).reshape(720,1280)
t=src[30+2*921600:]
A=[t[i*2720:i*2720+1440] for i in range(22)]
B=[t[i*2720+1440:(i+1)*2720] for i in range(22)]
print('razbor blokov: poloviny A protiv kolonok 0 i 1279 kadra i+2')
for i in range(22):
    Fi=F[i+2]
    c0=Fi[:,0].astype(int)
    c1=Fi[:,1279].astype(int)
    h1=np.frombuffer(A[i],np.uint8)[:720].astype(int)
    h2=np.frombuffer(A[i],np.uint8)[720:].astype(int)
    s10=int(np.abs(h1-c0).sum())
    s11=int(np.abs(h1-c1).sum())
    s20=int(np.abs(h2-c0).sum())
    s21=int(np.abs(h2-c1).sum())
    if s10+s21<=s11+s20:
        par='h1->0 h2->1279'
    else:
        par='h1->1279 h2->0'
    u0=len(set(Fi[:,0].tolist()))
    u1=len(set(Fi[:,1279].tolist()))
    print('blok %02d: h1(0=%d,1279=%d) h2(0=%d,1279=%d) %s | kol0 uniq %d kol1279 uniq %d'%(i,s10,s11,s20,s21,par,u0,u1))
print('niz B[i] protiv nizney stroki kadrov i+1,i+2,i+3:')
for i in range(22):
    bot=B[i].astype(int)
    sa=int(np.abs(bot-F[i+1][719].astype(int)).sum())
    sb=int(np.abs(bot-F[i+2][719].astype(int)).sum())
    sc=int(np.abs(bot-F[i+3][719].astype(int)).sum()) if i+3<24 else -1
    print('blok %02d: i+1 %d | i+2 %d | i+3 %d'%(i,sa,sb,sc))
