import numpy as np
full=open('scena3_full.kvq','rb').read()
F=[np.frombuffer(full[30+i*921600:30+(i+1)*921600],np.uint8).reshape(720,1280) for i in range(24)]
src=open('vdk4_scena3.kvq','rb').read()
t=src[30+2*921600:]
A=[t[i*2720:i*2720+1440] for i in range(22)]
B=[t[i*2720+1440:(i+1)*2720] for i in range(22)]
FI=[f.astype(np.int32) for f in F]
print('global skan kolonok (podvyborka ryadov x2):')
for i in range(22):
    for name,off in [('h1',0),('h2',720)]:
        vec=np.frombuffer(A[i],np.uint8)[off:off+720:2].astype(np.int32)
        best=(10**12,-1,-1)
        for f in range(24):
            sads=np.abs(FI[f][::2]-vec[:,None]).sum(axis=0)
            x=int(np.argmin(sads))
            if int(sads[x])<best[0]:
                best=(int(sads[x]),f,x)
        print('blok %02d %s: SAD=%d f=%d x=%d'%(i,name,best[0],best[1],best[2]))
print('global skan strok (podvyborka kolonok x2):')
for i in range(22):
    bot=np.frombuffer(B[i],np.uint8)[::2].astype(np.int32)
    best=(10**12,-1,-1)
    for f in range(24):
        sads=np.abs(FI[f][:,::2]-bot[None,:]).sum(axis=1)
        y=int(np.argmin(sads))
        if int(sads[y])<best[0]:
            best=(int(sads[y]),f,y)
    print('blok %02d niz: SAD=%d f=%d y=%d'%(i,best[0],best[1],best[2]))
