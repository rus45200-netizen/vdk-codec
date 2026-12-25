import zlib
import numpy as np

MAGIC = b'KVQW'

def varint(n):
    out = b''
    while True:
        b_ = n & 0x7F
        n >>= 7
        out += bytes([b_ | (0x80 if n else 0)])
        if not n:
            return out

def enc_values(vals):
    if vals.size == 0:
        return b''
    same = vals[1:] == vals[:-1]
    edges = np.flatnonzero(~same)
    runs = np.diff(np.concatenate(([0], edges + 1, [vals.size])))
    heads = vals[np.concatenate(([0], edges + 1))]
    return b''.join(varint(int(r)) for r in runs) + heads.tobytes()

def dec_values(b, n):
    runs, i, total = [], 0, 0
    while total < n:
        shift, r = 0, 0
        while True:
            byte = b[i]
            i += 1
            r |= (byte & 0x7F) << shift
            if byte & 0x80:
                shift += 7
            else:
                break
        runs.append(r)
        total += r
    heads = np.frombuffer(b[i:], np.uint8)
    assert len(heads) == len(runs), 'delta povrezhdena'
    return np.repeat(heads, np.array(runs, np.int64))


def enc_anchor(idx):
    return zlib.compress(idx.ravel().tobytes(), 9)

def enc_delta(prev, cur):
    ch = (cur != prev)
    payload = (int(ch.sum()).to_bytes(4, 'little') +
               np.packbits(ch.ravel()).tobytes() +
               enc_values(cur[ch]))
    return zlib.compress(payload, 9)

def encode(frames, pal, anchor_every=5, path='out.kvqv'):
    H, W = frames[0].shape
    ncol = len(pal)
    parts = [MAGIC, W.to_bytes(2, 'little'), H.to_bytes(2, 'little'),
             len(frames).to_bytes(2, 'little'),
             bytes([anchor_every, 0 if ncol == 256 else ncol]),
             pal.astype(np.uint8).tobytes()]
    prev = None
    for k, f in enumerate(frames):
        if k % anchor_every == 0:
            body = enc_anchor(f)
        else:
            body = enc_delta(prev, f)
        parts.append(len(body).to_bytes(4, 'little') + body)
        prev = f
    blob = b''.join(parts)
    open(path, 'wb').write(blob)
    return blob

def decode(path):
    blob = open(path, 'rb').read()
    assert blob[:4] == MAGIC, 'ne tot format'
    W = int.from_bytes(blob[4:6], 'little')
    H = int.from_bytes(blob[6:8], 'little')
    nfr = int.from_bytes(blob[8:10], 'little')
    ae = blob[10]
    ncol = blob[11] or 256
    off = 12 + ncol * 3
    pal = np.frombuffer(blob[12:12+ncol*3], np.uint8).reshape(-1, 3)
    out = np.zeros((nfr, H, W, 3), np.uint8)
    cur = None
    for k in range(nfr):
        L = int.from_bytes(blob[off:off+4], 'little')
        data = blob[off+4:off+4+L]; off += 4 + L
        if k % ae == 0:
            cur = np.frombuffer(zlib.decompress(data), np.uint8).copy()
        else:
            p = zlib.decompress(data)
            n = int.from_bytes(p[:4], 'little')
            mb = (H*W + 7) // 8
            m = np.unpackbits(np.frombuffer(p[4:4+mb], np.uint8)
                              )[:H*W].astype(bool)
            v = dec_values(p[4+mb:], n)
            assert len(v) == n and m.sum() == n, 'delta povrezhdena'
            cur[m] = v
        out[k] = pal[cur.reshape(H, W)]
    assert off == len(blob), 'konteiner ne dopolnen do kontsa'
    return out

if __name__ == '__main__':
    import sys
    print('modul kvqv: encode(frames, pal, path=...) / decode(path)')
