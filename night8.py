import numpy as np
full=open('scena3_full.kvq','rb').read()
F=[np.frombuffer(full[30+i*921600:30+(i+1)*921600],np.uint8).reshape(720,1280) for i in range(24)]
src=open('vdk4_scena3.kvq','rb').read()
t=src[30+2*921600:]
A=[t[i*2720:i*2720+1440] for i in range(22)]
B=[t[i*2720+1440:(i+1)*2720] for i in range(22)]
Fi=[f.astype(int) for f in F]
print('skan vseh kolonok i strok, kadry i+1..i+3')
for i in range(22):
    h1=np.frombuffer(A[i],np.uint8)[:720].astype(int)
    h2=np.frombuffer(A[i],np.uint8)[720:].astype(int)
    bot=np.frombuffer(B[i],np.uint8).astype(int)
    otv=[]
    for name,vec,ax in [('h1',h1,0),('h2',h2,0),('niz',bot,1)]:
        best=(10**12,-1,-1)
        s0779=-1
        for f in [i+1,i+2,i+3]:
            if f>23: continue
            G=Fi[f]
            if ax==0:
                sads=np.abs(G-vec[:,None]).sum(axis=0)
            else:
                sads=np.abs(G-vec[None,:]).sum(axis=1)
            j=int(np.argmin(sads))
            if int(sads[j])<best[0]:
                best=(int(sads[j]),f,j)
            if name=='h1':
                s0779=(int(sads[0]),int(sads[1279]))
        otv.append('%s: SAD=%d f=%d idx=%d'%(name,best[0],best[1],best[2]))
        if name=='h1':
            otv.append('h1: c0=%d c1279=%d'%(s0779[0],s0779[1]))
    print('blok %02d: %s | %s | %s'%(i,otv[0],otv[1],otv[3]))
