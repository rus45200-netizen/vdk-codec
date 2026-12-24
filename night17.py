import numpy as np
d=open('backup_q192.kvq','rb').read()
h=d[:200]
print('shapka VDKQ2, struktura:')
print('magic %s ver %d.%d polya5=%d razmer=%d kadr=%d'%(h[:5],h[5],h[6],int.from_bytes(h[7:9],'little'),int.from_bytes(h[9:13],'little'),int.from_bytes(h[13:17],'little')))
print('bayty 17..24: %s'%h[17:25].hex())
print('hvost (25..199): %s'%h[25:].hex())
tail=h[25:]
print('dubl posle 25 (shag 1):')
for off in range(8):
    b=tail[off:off+8]
    v=np.frombuffer(b,dtype=np.float64)[0]
    if abs(v)>1e-6 and abs(v)<1e12:
        print('  off %d: %.6g'%(25+off,v))
print('flooat32 po vsem sramesheniam:')
for off in range(4):
    b=tail[off:off+4*((len(tail)-off)//4)]
    a=np.frombuffer(b,dtype=np.float32)
    nz=a[(np.abs(a)>1e-6)&(np.abs(a)<1e12)]
    if len(nz)>0:
        print('  off %d: %d znacheniy, unikalnyh %d, primery: %s'%(25+off,len(a),len(np.unique(nz)),['%.6g'%x for x in np.unique(nz)[:6]]))
print('uint32 po sramesheniam:')
for off in range(4):
    b=tail[off:off+4*((len(tail)-off)//4)]
    a=np.frombuffer(b,dtype='<u4')
    nz=a[a>0]
    if len(nz)>0:
        print('  off %d: %d nenulevyh, unikalnyh %d, primery %s'%(25+off,len(nz),len(np.unique(nz)),[hex(x) for x in np.unique(nz)[:6]]))
print('uint16 po sramesheniam:')
for off in range(2):
    b=tail[off:off+2*((len(tail)-off)//2)]
    a=np.frombuffer(b,dtype='<u2')
    nz=a[a>0]
    if len(nz)>0:
        print('  off %d: %d nenulevyh, unikalnyh %d, primery %s'%(25+off,len(nz),len(np.unique(nz)),[hex(x) for x in np.unique(nz)[:8]]))
poz=[i for i,v in enumerate(tail) if v==0]
print('gde nuli: %d iz %d, dlinnye probegi: %s'%(len(poz),len(tail),[ (poz[0],poz[-1]) ] if poz else 'net'))
f=open('backup_q192.kvq','rb').read()
print('posle shapki: %d b (%s)'%(len(f)-200,f[200:230].hex()))
