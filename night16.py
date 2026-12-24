import numpy as np
from PIL import Image
print('=== 1. VDKQ2 zagolovki (200 b) ===')
for fn in ['backup_q192.kvq','pak_tmp_scena1.kvq']:
    d=open(fn,'rb').read()
    print(fn+':')
    for r in range(0,len(d),25):
        c=d[r:r+25]
        print('  %03d %s |%s|'%(r,c.hex(),''.join(chr(x) if 32<=x<127 else '.' for x in c)))
print('=== 2. anomaliya scena1 ===')
d1=open('vdk4_scena1.kvq','rb').read()
k1=np.frombuffer(d1[30+921600:30+2*921600],np.uint8).reshape(720,1280)
print('scena1 k1: min %d max %d mean %.1f uniq %d'%(k1.min(),k1.max(),k1.mean(),len(set(k1.ravel().tolist()))))
t=d1[30+2*921600:]
A=[t[i*2720:i*2720+1440] for i in range(22)]
B=[t[i*2720+1440:(i+1)*2720] for i in range(22)]
nzA=sum(1 for b in A if any(b))
nzB=sum(1 for b in B if any(b))
print('scena1 blokov s dannymi: A %d/22, B %d/22'%(nzA,nzB))
f=open('s1.y4m','rb')
f.readline()
R=[]
while True:
    ln=f.readline()
    if not ln or not ln.startswith(b'FRAME'): break
    y=f.read(921600); u=f.read(230400); v=f.read(230400)
    if len(y)<921600: break
    R.append(np.frombuffer(y,np.uint8).reshape(720,1280))
f.close()
print('s1.y4m kadriv:',len(R))
if R:
    print('R[0]: min %d max %d mean %.1f uniq %d'%(R[0].min(),R[0].max(),R[0].mean(),len(set(R[0].ravel().tolist()))))
    print('R0 vs R1 SAD: %d'%int(np.abs(R[1].astype(int)-R[0].astype(int)).sum()))
    print('R1 vs R2 SAD: %d'%int(np.abs(R[2].astype(int)-R[1].astype(int)).sum()))
def zmc(img,s,m=Image.BILINEAR):
    hh=max(8,int(720/s))
    ww=max(8,int(1280/s))
    y0=(720-hh)//2
    x0=(1280-ww)//2
    return np.asarray(img.crop((x0,y0,x0+ww,y0+hh)).resize((1280,720),m),np.uint8)
cur=k1.copy()
for i in range(2,8):
    up=zmc(Image.fromarray(cur),1.120).astype(np.int16)
    ai=A[i-2]
    up[:,1279]=np.frombuffer(ai,np.uint8)[:720].astype(np.int16)
    up[:,1278]=np.frombuffer(ai,np.uint8)[720:].astype(np.int16)
    up[719,:]=np.frombuffer(B[i-2],np.uint8).astype(np.int16)
    print('decode F[%02d] vs R: SAD %d | uniqup %d uniqR %d'%(i,int(np.abs(up.astype(np.int32)-R[i].astype(np.int32)).sum()),len(set(up.ravel().tolist())),len(set(R[i].ravel().tolist()))))
    cur=up.astype(np.uint8)
print('=== 3. skolko stoit yakor (scena3, s=1.120) ===')
d3=open('scena3_full.kvq','rb').read()
F=[np.frombuffer(d3[30+i*921600:30+(i+1)*921600],np.uint8).reshape(720,1280) for i in range(24)]
d4=open('vdk4_scena3.kvq','rb').read()
kk1=np.frombuffer(d4[30+921600:30+2*921600],np.uint8).reshape(720,1280)
tt=d4[30+2*921600:]
AA=[tt[i*2720:i*2720+1440] for i in range(22)]
BB=[tt[i*2720+1440:(i+1)*2720] for i in range(22)]
msk=np.ones((720,1280),bool)
msk[719,:]=False
msk[:,1278:]=False
for anchors in [[],[8],[16],[8,16]]:
    cur=kk1.copy()
    ti=0; npx=0
    for i in range(2,24):
        if i in anchors:
            cur=F[i].copy()
        if i+1 in anchors or i in anchors:
            step=1.0
        else:
            step=1.120
        up=zmc(Image.fromarray(cur),step).astype(np.int16)
        ai=AA[i-2]
        up[:,1279]=np.frombuffer(ai,np.uint8)[:720].astype(np.int16)
        up[:,1278]=np.frombuffer(ai,np.uint8)[720:].astype(np.int16)
        up[719,:]=np.frombuffer(BB[i-2],np.uint8).astype(np.int16)
        d=np.abs(up.astype(np.int32)-F[i].astype(np.int32))
        ti+=int(d[msk].sum()); npx+=719*1278
        cur=up.astype(np.uint8)
    print('yakory %s: interior %d, %.2f/px, +%d MB k failu'%(anchors,ti,ti/float(npx),len(anchors)*0.9))
