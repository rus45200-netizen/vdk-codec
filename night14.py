import numpy as np
import os
names=sorted([f for f in os.listdir('.') if f.endswith('.kvq')])
print('shapki vseh kvq-failov:')
for fn in names:
    d=open(fn,'rb').read()
    h=d[:30]
    n=int.from_bytes(h[14:18],'little')
    hh=int.from_bytes(h[10:14],'little')
    print('%-22s razmer %9d | VDKQ1=%s | h=%d kadry=%d | ost: %s'%(fn,len(d),h[:5]==b'VDKQ1',hh,n,h[18:].hex()))
print('raznica shapok full/src:', [i for i in range(30) if open('scena3_full.kvq','rb').read()[i]!=open('vdk4_scena3.kvq','rb').read()[i]])
def load(fn):
    d=open(fn,'rb').read()
    k0=np.frombuffer(d[30:30+921600],np.uint8).reshape(720,1280)
    k1=np.frombuffer(d[30+921600:30+2*921600],np.uint8).reshape(720,1280)
    t=d[30+2*921600:]
    A=[t[i*2720:i*2720+1440] for i in range(len(t)//2720)]
    B=[t[i*2720+1440:(i+1)*2720] for i in range(len(t)//2720)]
    return k0,k1,A,B
a0,a1,aA,aB=load('vdk4_scena3.kvq')
b0,b1,bA,bB=load('vdk4_scena3.night.kvq')
print('night: yakor 0 sovpadaet s dnevnym:',int(np.abs(a0.astype(int)-b0.astype(int)).sum()))
print('night: yakor 1 sovpadaet s dnevnym:',int(np.abs(a1.astype(int)-b1.astype(int)).sum()))
same=0; sadb=0; sada=0
for i in range(22):
    if aA[i]==bA[i] and aB[i]==bB[i]:
        same+=1
    else:
        sada+=int(np.abs(np.frombuffer(aA[i],np.int8).astype(int)-np.frombuffer(bA[i],np.int8).astype(int)).sum())
        sadb+=int(np.abs(np.frombuffer(aB[i],np.int8).astype(int)-np.frombuffer(bB[i],np.int8).astype(int)).sum())
print('blokov bit-v-bit: %d iz 22, SAD razlic A=%d B=%d'%(same,sada,sadb))
print('hvataet li blokov: %d 2720-blok v night (%d b tail)'%(len(bA),len(open('vdk4_scena3.night.kvq','rb').read())-30-2*921600))
