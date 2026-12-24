import numpy as np
from PIL import Image
full=open('scena3_full.kvq','rb').read()
F=[np.frombuffer(full[30+i*921600:30+(i+1)*921600],np.uint8).reshape(720,1280).reshape(720,1280) for i in range(24)]
src=open('vdk4_scena3.kvq','rb').read()
k1=np.frombuffer(src[30+921600:30+2*921600],np.uint8).reshape(720,1280).reshape(720,1280)
k0=F[0]
d=k1.astype(int)-F[1].astype(int)
sad=int(np.abs(d).sum())
eq=(d==0).mean()*100
le2=(np.abs(d)<=2).mean()*100
print('k1 vs F[1]: SAD=%d ravnyh %.2f%% |d|<=2: %.1f%% min %d max %d'%(sad,eq,le2,d.min(),d.max()))
kv=[int(np.abs(d[a:b,c:e]).sum()) for a,b,c,e in [(0,360,0,640),(0,360,640,1280),(360,720,0,640),(360,720,640,1280)]]
print('kvadranty:',kv)
for q in [2,4,8,16,32]:
    kq=((F[1].astype(int)+q//2)//q*q).clip(0,255).astype(np.uint8).reshape(720,1280)
    s2=int(np.abs(kq.astype(int)-k1.astype(int)).sum())
    print('kvant %d: sovp %.2f%% SAD %d'%(q,(kq==k1).mean()*100,s2))
def zm(img,s,m=Image.BILINEAR):
    hh=int(720/s)
    ww=int(1280/s)
    y0=(720-hh)//2
    x0=(1280-ww)//2
    return np.asarray(img.crop((x0,y0,x0+ww,y0+hh)).resize((1280,720),m),np.uint8).reshape(720,1280)
k0im=Image.fromarray(k0)
for s in [1.05,1.10,1.15]:
    up=zm(k0im,s).astype(int)
    a1=int(np.abs(k1.astype(int)-up).sum())
    a2=int(np.abs(F[1].astype(int)-up).sum())
    print('zoom(k0,%.2f): SAD k1=%d SAD F[1]=%d'%(s,a1,a2))
print('cep:')
for i in range(1,24):
    fim=Image.fromarray(F[i-1])
    best=[]
    for s in [1.08,1.10,1.12]:
        up=zm(fim,s).astype(int)
        sa=int(np.abs(F[i].astype(int)-up).sum())
        best.append((sa,s))
    best.sort()
    print('F[%02d]: SAD=%d s=%.2f'%(i,best[0][0],best[0][1]))
