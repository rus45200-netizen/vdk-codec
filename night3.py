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

def zm(img,s,m=Image.BILINEAR):
    hh=max(2,int(720/s))
    ww=max(2,int(1280/s))
    y0=(720-hh)//2
    x0=(1280-ww)//2
    return np.asarray(img.crop((x0,y0,x0+ww,y0+hh)).resize((1280,720),m),np.uint8)

print('tochnyi shag cepi F0->F1:')
best=[]
s=1.04
while s<1.125:
    up=zm(Image.fromarray(F[0]),round(s,3)).astype(int)
    sa=int(np.abs(F[1].astype(int)-up).sum())
    best.append((sa,round(s,3)))
    s+=0.005
best.sort()
for e in best[:5]:
    print('  s=%.3f SAD=%d'%(e[1],e[0]))

print('obshiy zoom F0->F23:')
best2=[]
s=1.5
while s<41.0:
    up=zm(Image.fromarray(F[0]),round(s,2)).astype(int)
    sa=int(np.abs(F[23][::4,::4].astype(int)-up[::4,::4].astype(int)).sum())
    best2.append((sa,round(s,2)))
    s+=0.5
best2.sort()
for e in best2[:5]:
    print('  s=%.2f SAD=%d'%(e[1],e[0]))

print('obshiy zoom R0->R119:')
R0=Image.fromarray(R[0])
best3=[]
s=1.5
while s<41.0:
    up=zm(R0,round(s,2)).astype(int)
    sa=int(np.abs(R[119][::4,::4].astype(int)-up[::4,::4].astype(int)).sum())
    best3.append((sa,round(s,2)))
    s+=0.5
best3.sort()
for e in best3[:5]:
    print('  s=%.2f SAD=%d'%(e[1],e[0]))

print('k1 vs R[118] polnyi SAD:',int(np.abs(k1.astype(int)-R[118].astype(int)).sum()))
print('F[1] vs R[118] polnyi SAD:',int(np.abs(F[1].astype(int)-R[118].astype(int)).sum()))
print('k1 vs R[0] polnyi SAD:',int(np.abs(k1.astype(int)-R[0].astype(int)).sum()))
