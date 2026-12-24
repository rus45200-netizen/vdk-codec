import numpy as np
from PIL import Image
full=open('scena3_full.kvq','rb').read()
F=[np.frombuffer(full[30+i*921600:30+(i+1)*921600],np.uint8).reshape(720,1280) for i in range(24)]
src=open('vdk4_scena3.kvq','rb').read()
k1=np.frombuffer(src[30+921600:30+2*921600],np.uint8).reshape(720,1280)
def zm(img,s,m=Image.BILINEAR):
    hh=max(8,int(720/s))
    ww=max(8,int(1280/s))
    y0=(720-hh)//2
    x0=(1280-ww)//2
    return np.asarray(img.crop((x0,y0,x0+ww,y0+hh)).resize((1280,720),m),np.uint8)
F0=Image.fromarray(F[0])
K1=Image.fromarray(k1)
mask=np.ones((720,1280),bool)
mask[719,:]=False
mask[:,1278:]=False
print('kandidat A: zoom(F0, 12**(i/23))')
print('kandidat B: zoom(F[i-1], 1.114)')
print('kandidat C: zoom(k1, 12**((i-1)/23)), i>=2')
for i in range(1,24):
    tot=12.0**(i/23.0)
    upA=zm(F0,tot).astype(int)
    dA=np.abs(F[i].astype(int)-upA)
    sA=int(dA.sum()); iA=int(dA[mask].sum())
    upB=zm(Image.fromarray(F[i-1]),1.114).astype(int)
    dB=np.abs(F[i].astype(int)-upB)
    sB=int(dB.sum()); iB=int(dB[mask].sum())
    sC=-1; iC=-1
    if i>=2:
        upC=zm(K1,12.0**((i-1)/23.0)).astype(int)
        dC=np.abs(F[i].astype(int)-upC)
        sC=int(dC.sum()); iC=int(dC[mask].sum())
    print('F[%02d]: A %d/%d | B %d/%d | C %d/%d'%(i,sA,iA,sB,iB,sC,iC))
print('k1 vs zoom(F0,s) tonkiy poisk:')
best=[]
s=1.05
while s<1.26:
    up=zm(F0,round(s,3)).astype(int)
    sa=int(np.abs(k1.astype(int)-up).sum())
    best.append((sa,round(s,3)))
    s+=0.005
best.sort()
for e in best[:5]:
    print('  s=%.3f SAD=%d'%(e[1],e[0]))
