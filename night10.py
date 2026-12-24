import numpy as np
from PIL import Image
full=open('scena3_full.kvq','rb').read()
F=[np.frombuffer(full[30+i*921600:30+(i+1)*921600],np.uint8).reshape(720,1280) for i in range(24)]
src=open('vdk4_scena3.kvq','rb').read()
t=src[30+2*921600:]
A=[t[i*2720:i*2720+1440] for i in range(22)]
B=[t[i*2720+1440:(i+1)*2720] for i in range(22)]
FI=[f.astype(np.int32) for f in F]
def zm(img,s,m=Image.BILINEAR):
    hh=max(8,int(720/s))
    ww=max(8,int(1280/s))
    y0=(720-hh)//2
    x0=(1280-ww)//2
    return np.asarray(img.crop((x0,y0,x0+ww,y0+hh)).resize((1280,720),m),np.uint8)
sf=1.114
print('polnyi razbor blokov 12..21:')
for i in range(12,22):
    h1=np.frombuffer(A[i],np.uint8)[:720].astype(np.int32)
    h2=np.frombuffer(A[i],np.uint8)[720:].astype(np.int32)
    bot=np.frombuffer(B[i],np.uint8).astype(np.int32)
    up=zm(Image.fromarray(F[i+1]),sf).astype(np.int32)
    for name,vec in [('h1',h1),('h2',h2)]:
        sads=np.abs(FI[i+2]-vec[:,None]).sum(axis=0)
        x=int(np.argmin(sads))
        sads2=np.abs(up-vec[:,None]).sum(axis=0)
        xu=int(np.argmin(sads2[1270:1280]))+1270
        print('blok %02d %s: F best x=%d SAD=%d | F: 1279=%d 1278=%d | up: x=%d SAD=%d'%(i,name,x,int(sads[x]),int(sads[1279]),int(sads[1278]),xu,int(sads2[xu])))
    sads3=np.abs(FI[i+2]-bot[None,:]).sum(axis=1)
    y=int(np.argmin(sads3))
    sads4=np.abs(up-bot[None,:]).sum(axis=1)
    yu=int(np.argmin(sads4[714:720]))+714
    print('blok %02d niz: F best y=%d SAD=%d | F: 719=%d 718=%d | up: y=%d SAD=%d'%(i,y,int(sads3[y]),int(sads3[719]),int(sads3[718]),yu,int(sads4[yu])))
print('bloki 0..4: chto lezhit v hranennyh linijah:')
for i in range(5):
    h1=np.frombuffer(A[i],np.uint8)[:720]
    h2=np.frombuffer(A[i],np.uint8)[720:]
    bot=np.frombuffer(B[i],np.uint8)
    print('blok %d: h1 uniq %d val %d | h2 uniq %d val %d | niz uniq %d min %d max %d'%(i,len(set(h1.tolist())),h1[0],len(set(h2.tolist())),h2[0],len(set(bot.tolist())),min(bot),max(bot)))
