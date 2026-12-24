import numpy as np
from PIL import Image
full=open('scena3_full.kvq','rb').read()
F=[np.frombuffer(full[30+i*921600:30+(i+1)*921600],np.uint8).reshape(720,1280) for i in range(24)]
src=open('vdk4_scena3.kvq','rb').read()
k1=np.frombuffer(src[30+921600:30+2*921600],np.uint8).reshape(720,1280)
f=open('s3_zoom.y4m','rb'); f.readline()
R=[]
while True:
    ln=f.readline()
    if not ln or not ln.startswith(b'FRAME'): break
    y=f.read(921600); u=f.read(230400); v=f.read(230400)
    if len(y)<921600: break
    R.append(np.frombuffer(y,np.uint8).reshape(720,1280))
print('k1 vs render[j]:')
sads=[int(np.abs(R[j][::4,::4].astype(int)-k1[::4,::4].astype(int)).sum()) for j in range(0,120,2)]
jm=int(np.argmin(sads))*2
print('luchshiy j=%d SAD=%d (min po vsem: %d)'%(jm,sads[jm//2],min(sads)))
print('F[1] vs render[j]:')
sads2=[int(np.abs(R[j][::4,::4].astype(int)-F[1][::4,::4].astype(int)).sum()) for j in range(0,120,2)]
jm2=int(np.argmin(sads2))*2
print('luchshiy j=%d SAD=%d (min po vsem: %d)'%(jm2,sads2[jm2//2],min(sads2)))
def zm(img,s,m=Image.BILINEAR):
    hh=int(720/s)
    ww=int(1280/s)
    y0=(720-hh)//2
    x0=(1280-ww)//2
    return np.asarray(img.crop((x0,y0,x0+ww,y0+hh)).resize((1280,720),m),np.uint8)
print('cep s 1.12-1.30:')
for i in range(1,24):
    fim=Image.fromarray(F[i-1])
    best=[]
    s=1.12
    while s<1.301:
        up=zm(fim,round(s,3)).astype(int)
        sa=int(np.abs(F[i].astype(int)-up).sum())
        best.append((sa,round(s,3)))
        s+=0.01
    best.sort()
    print('F[%02d]: SAD=%d s=%.2f (vtoroy SAD=%d s=%.2f)'%(i,best[0][0],best[0][1],best[1][0],best[1][1]))
