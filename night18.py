import numpy as np
d=open('backup_q192.kvq','rb').read()
z=d[101:150]
print('zonа 101-150: %s'%z.hex())
for dt in ['<u1','<u2','<u4','<f4']:
    a=np.frombuffer(z,dtype=dt)
    print(dt+': '+', '.join(('%g'%v) if dt=='<f4' else ('%d'%v) for v in a[:12]))
print('--- yachejki 0-9 (A/B) ---')
a0,a1=0,0
for i in range(10):
    cA=int.from_bytes(d[25+i*7:25+i*7+3],'little')
    cB=int.from_bytes(d[25+i*7+3:25+i*7+7],'little')
    print('yach %d: A=%d B=%d'%(i,cA,cB))
