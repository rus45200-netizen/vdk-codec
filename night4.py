import numpy as np
import math
from PIL import Image
full=open('scena3_full.kvq','rb').read()
F=[np.frombuffer(full[30+i*921600:30+(i+1)*921600],np.uint8).reshape(720,1280) for i in range(24)]
f=open('s3_zoom.y4m','rb'); f.readline()
R=[]
while True:
    ln=f.readline()
    if not ln or not ln.startswith(b'FRAME'): break
    y=f.read(921600); u=f.read(230400); v=f.read(230400)
    if len(y)<921600: break
    R.append(np.frombuffer(y,np.uint8).reshape(720,1280))

def zm(img,s,m=Image.BILINEAR):
    hh=max(8,int(720/s))
    ww=max(8,int(1280/s))
    y0=(720-hh)//2
    x0=(1280-ww)//2
    return np.asarray(img.crop((x0,y0,x0+ww,y0+hh)).resize((1280,720),m),np.uint8)

R0=Image.fromarray(R[0])
best=[]
s=1.02
while s<1.61:
    up=zm(R0,round(s,2)).astype(int)
    sa=int(np.abs(R[119][::4,::4].astype(int)-up[::4,::4].astype(int)).sum())
    best.append((sa,round(s,2)))
    s+=0.02
best.sort()
for e in best[:5]:
    print('R total: s=%.2f SAD=%d'%(e[1],e[0]))

F0=Image.fromarray(F[0])
best=[]
s=1.12
while s<1.351:
    up=zm(F0,round(s,3)).astype(int)
    sa=int(np.abs(F[1].astype(int)-up).sum())
    best.append((sa,round(s,3)))
    s+=0.005
best.sort()
for e in best[:5]:
    print('F shag: s=%.3f SAD=%d'%(e[1],e[0]))

print('setka: luchshiy render-kadr dlya kazhdogo F[i]:')
sf=12.0**(1.0/23.0)
grid=[]
for i in range(24):
    Fi=F[i]
    sads=[int(np.abs(R[j][::4,::4].astype(int)-Fi[::4,::4].astype(int)).sum()) for j in range(120)]
    jm=int(np.argmin(sads))
    grid.append(jm)
    pred=119.0*i*math.log(sf)/math.log(12.0)
    print('F[%02d]: j=%d SAD=%d pred=%.1f'%(i,jm,sads[jm],pred))
print('grid:',grid)
