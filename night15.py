import numpy as np
from PIL import Image
import os, math
names=sorted([f for f in os.listdir('.') if f.endswith('.kvq')])
print('familii po yakoryam:')
anc={}
for fn in names:
    d=open(fn,'rb').read()
    if d[:5]!=b'VDKQ1':
        print('%-22s ne VDKQ1 (%d b), mag: %s'%(fn,len(d),d[:5].hex()))
        continue
    k0=np.frombuffer(d[30:30+921600],np.uint8)
    k1=np.frombuffer(d[30+921600:30+2*921600],np.uint8)
    key=(k0.tobytes()[:64],k1.tobytes()[:64])
    if key not in anc:
        anc[key]=[]
    anc[key].append((fn,d[21]))
for key,lst in anc.items():
    print('gruppa: %s | flag b21: %s'%(', '.join(n for n,_ in lst),sorted(set(v for _,v in lst))))
def zmc(img,s,m=Image.BILINEAR):
    hh=max(8,int(720/s))
    ww=max(8,int(1280/s))
    y0=(720-hh)//2
    x0=(1280-ww)//2
    return np.asarray(img.crop((x0,y0,x0+ww,y0+hh)).resize((1280,720),m),np.uint8)
def load_kvq(fn):
    d=open(fn,'rb').read()
    k1=np.frombuffer(d[30+921600:30+2*921600],np.uint8).reshape(720,1280)
    t=d[30+2*921600:]
    nb=len(t)//2720
    A=[t[i*2720:i*2720+1440] for i in range(nb)]
    B=[t[i*2720+1440:(i+1)*2720] for i in range(nb)]
    return k1,A,B
def read_y4m(fn,maxn):
    f=open(fn,'rb')
    print(fn+' y4m: '+f.readline().decode(errors='replace').strip()[:100])
    R=[]
    while len(R)<maxn:
        ln=f.readline()
        if not ln or not ln.startswith(b'FRAME'): break
        y=f.read(921600); u=f.read(230400); v=f.read(230400)
        if len(y)<921600: break
        R.append(np.frombuffer(y,np.uint8).reshape(720,1280))
    f.close()
    return R
def load_full(fn):
    d=open(fn,'rb').read()
    return [np.frombuffer(d[30+i*921600:30+(i+1)*921600],np.uint8).reshape(720,1280) for i in range(24)]
def decode(k1,A,B,s,ref,collect):
    cur=k1.copy()
    tot=0; sq=0.0; n=0
    for i in range(2,2+len(A)):
        up=zmc(Image.fromarray(cur),s).astype(np.int16)
        ai=A[i-2]
        up[:,1279]=np.frombuffer(ai,np.uint8)[:720].astype(np.int16)
        up[:,1278]=np.frombuffer(ai,np.uint8)[720:].astype(np.int16)
        up[719,:]=np.frombuffer(B[i-2],np.uint8).astype(np.int16)
        d=np.abs(up.astype(np.int32)-ref[i].astype(np.int32))
        tot+=int(d.sum()); sq+=float((d.astype(np.float64)**2).sum()); n+=d.size
        if collect is not None:
            collect+=np.bincount(d[mask].ravel(),minlength=256)[:256]
        cur=up.astype(np.uint8)
    return tot,(sq/n)**0.5
f2=[n for n in names if '2_full' in n][0]
print('=== scena2 protiv polnogo rendera %s ==='%f2)
R2=load_full(f2)
k1,A,B=load_kvq('vdk4_scena2.kvq')
for s in [1.112,1.120,1.128]:
    tot,rm=decode(k1,A,B,s,R2,None)
    print('scena2 s=%.3f: total %d rmse %.2f'%(s,tot,rm))
print('=== scena1 protiv s1.y4m ===')
R1=read_y4m('s1.y4m',24)
print('kadriv v s1.y4m:',len(R1))
k1,A,B=load_kvq('vdk4_scena1.kvq')
for s in [1.112,1.120,1.128]:
    tot,rm=decode(k1,A,B,s,R1,None)
    print('scena1 s=%.3f: total %d rmse %.2f'%(s,tot,rm))
print('=== entropiya interernoi delty scena3 (s=1.120) ===')
f3=[n for n in names if '3_full' in n][0]
F3=load_full(f3)
k1,A,B=load_kvq('vdk4_scena3.kvq')
mask=np.ones((720,1280),bool)
mask[719,:]=False
mask[:,1278:]=False
H=np.zeros(256,np.int64)
tot,rm=decode(k1,A,B,1.120,F3,H)
p=H[H>0]/float(H.sum())
ent=float(-(p*np.log2(p)).sum())
print('rmse %.2f | entropiya %.2f bit/px'%(rm,ent))
print('busdzhet bezybytochnogo khraneniya: %d b na scenu'%int(ent*719*1278*22/8))
qv=np.array([round(k/16.0)*16 for k in range(256)])
err=float((H*qv**2).sum()/max(1,H.sum()))
print('kvant 16: rmse %.1f, bit/px ~4.0, busdzhet %d b'%((err**0.5),int(4.0*719*1278*22/8)))
qv=np.array([round(k/8.0)*8 for k in range(256)])
err=float((H*qv**2).sum()/max(1,H.sum()))
print('kvant 8: rmse %.1f, bit/px ~5.0, busdzhet %d b'%((err**0.5),int(5.0*719*1278*22/8)))
