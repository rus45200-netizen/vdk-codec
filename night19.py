import numpy as np
d=open('backup_q192.kvq','rb').read()
z=d[101:149]
print('zona 101-149 (48 b, kratno 4):')
for dt in ['<u2','<u4','<f4']:
    a=np.frombuffer(z,dtype=dt)
    print(dt+': '+', '.join(('%g'%v) if dt=='<f4' else ('%d'%v) for v in a[:12]))
print('LEB128 razbor hvosta 25..199:')
i=25
vals=[]
while i<len(d):
    n=0; sh=0
    while i<len(d):
        b=d[i]; i+=1
        n|=(b&0x7f)<<sh
        sh+=7
        if not (b&0x80): break
    vals.append(n)
print('varintov: %d, pervye 20: %s'%(len(vals),vals[:20]))
print('unikalnye: %s'%sorted(set(vals))[:12])
rec=d[43:50]
print('seriinaya zapis 43..49: %s'%rec.hex())
print('  kak u16: %s'%[int.from_bytes(rec[j:j+2],'little') for j in range(6)])
print('  kak u8:  %s'%list(rec))
a=d[35:43]
print('anomalnaya 35..42: %s'%a.hex())
print('  kak u16: %s'%[int.from_bytes(a[j:j+2],'little') for j in range(7)])
for fn in ['pak_tmp_scena1.kvq']:
    e=open(fn,'rb').read()
    print(fn+' tail sovpadaet s backup_q192:',e[25:200]==d[25:200])
print('full 24 byte: %s'%hex(d[24]))
