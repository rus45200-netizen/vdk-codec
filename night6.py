import numpy as np
from PIL import Image
full=open('scena3_full.kvq','rb').read()
F=[np.frombuffer(full[30+i*921600:30+(i+1)*921600],np.uint8).reshape(720,1280) for i in range(24)]
src=open('vdk4_scena3.kvq','rb').read()
k1=np.frombuffer(src[30+921600:30+2*921600],np.uint8).reshape(720,1280)
t=src[30+2*921600:]
A=[t[i*2720:i*2720+1440] for i in range(22)]
B=[t[i*2720+1440:(i+1)*2720] for i in range(22)]

h1=np.frombuffer(A[0],np.uint8)[:720].astype(int)
h2=np.frombuffer(A[0],np.uint8)[720:].astype(int)
bot=np.frombuffer(B[0],np.uint8).astype(int)
f2=F[2]
sl=int(np.abs(h1-f2[:,0].astype(int)).sum())
sr=int(np.abs(h1-f2[:,1279].astype(int)).sum())
sl2=int(np.abs(h2-f2[:,0].astype(int)).sum())
sr2=int(np.abs(h2-f2[:,1279].astype(int)).sum())
sb=int(np.abs(bot-f2[719].astype(int)).sum())
p1=0 if sl<=sr else 1279
p2=0 if sl2<=sr2 else 1279
print('pol1 -> kolonka %d (SAD %d), pol2 -> kolonka %d (SAD %d), B niz SAD %d'%(p1,min(sl,sr),p2,min(sl2,sr2),sb))

def zm(img,s,m=Image.BILINEAR):
    hh=max(8,int(720/s))
    ww=max(8,int(1280/s))
    y0=(720-hh)//2
    x0=(1280-ww)//2
    return np.asarray(img.crop((x0,y0,x0+ww,y0+hh)).resize((1280,720),m),np.uint8)

sf=12.0**(1.0/23.0)
mask=np.ones((720,1280),bool)
mask[719,:]=False
mask[:,0]=False
mask[:,1279]=False

def decode(anchor_idx,direct):
    anchor=F[0] if anchor_idx==0 else k1
    cur=anchor.copy()
    outs=[]
    for i in range(1,24):
        if direct:
            base=anchor.copy()
            step=sf**i if anchor_idx==0 else sf**(i-1)
        else:
            base=cur
            step=sf
        if anchor_idx==1 and i==1:
            outs.append(base.copy())
            continue
        up=zm(Image.fromarray(base),round(step,6)).astype(np.int16)
        if i>=2:
            ai=A[i-2]
            hh1=np.frombuffer(ai,np.uint8)[:720].astype(np.int16)
            hh2=np.frombuffer(ai,np.uint8)[720:].astype(np.int16)
            btr=np.frombuffer(B[i-2],np.uint8).astype(np.int16)
            up[:,p1]=hh1
            up[:,p2]=hh2
            up[719,:]=btr
        outs.append(up)
        if not direct:
            cur=up.astype(np.uint8)
    return outs

def stats(outs,label):
    tot=0; intr=0; edge=0
    for i in range(1,24):
        d=np.abs(outs[i-1].astype(int)-F[i].astype(int))
        tot+=int(d.sum())
        intr+=int(d[mask].sum())
        edge+=int(d[~mask].sum())
    npix=719*1278
    print('%s: total %d interior %d edge %d | int/pix %.1f'%(label,tot,intr,edge,intr/float(npix)))

stats(decode(0,False),'D1 cep ot F0+kolca ')
stats(decode(1,False),'D2 cep ot k1+kolca')
stats(decode(0,True),'D3 zyum F0+kolca  ')
stats(decode(1,True),'D4 zyum k1+kolca  ')
d2=decode(1,False)
for i in range(1,24):
    d=np.abs(d2[i-1].astype(int)-F[i].astype(int))
    print('D2 F[%02d]: total %d interior %d'%(i,int(d.sum()),int(d[mask].sum())))
