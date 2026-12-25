# -*- coding: utf-8 -*-
"""VDKQ2C: modul kodeka. Dekod iz .kvq; kromki A/B poka vneshnie.

Format: shapka 30 b (magic VDKQ2C, ver 1.0), 2 yakorya (k1, kadr 8),
22 sekcii: maska zlib + delty zlib, blk8, T=4, cepochka zuma 1.120.
"""
import zlib
import numpy as np
from PIL import Image

MAGIC = b'VDKQ2C'
VERSION = b'\x01\x00'
BLK, T, ANC = 8, 4, 8
W, H = 1280, 720
NY, NX = H // BLK, W // BLK
ZOOM = 1.120
FRAME = W * H
HEADER = 30


def zmc(img, s, m=Image.BILINEAR):
    hh = max(8, int(H / s)); ww = max(8, int(W / s))
    y0 = (H - hh) // 2; x0 = (W - ww) // 2
    return np.asarray(img.crop((x0, y0, x0 + ww, y0 + hh)).resize((W, H), m), np.uint8)


def _inflate(buf):
    try:
        return zlib.decompress(buf)
    except zlib.error as e:
        raise ValueError('truncated/corrupt zlib stream: ' + str(e))


def decode(d2, A, B):
    """Dekodiruet VDKQ2C-fail. Yakorya beret iz samogo faila.

    A, B - kromki (22 bloka po 1440 i 1280 b) iz ishodnogo VDKQ1.
    Vozvrashaet slovar {nomer kadra: massiv (720,1280) uint8}."""
    if d2[:6] != MAGIC or d2[6:8] != VERSION:
        raise ValueError('plohaya magika/versiya: ' + repr(d2[:8]))
    k1 = np.frombuffer(d2[HEADER:HEADER + FRAME], np.uint8).reshape(H, W)
    anchor8 = np.frombuffer(d2[HEADER + FRAME:HEADER + 2 * FRAME], np.uint8).reshape(H, W)
    p = HEADER + 2 * FRAME
    cur = k1.copy()
    frames = {}
    for i in range(2, 24):
        if i == ANC:
            up = anchor8.astype(np.int32)
        else:
            up = zmc(Image.fromarray(cur), ZOOM).astype(np.int32)
            ai = A[i - 2]
            up[:, W - 1] = np.frombuffer(ai, np.uint8)[:H].astype(np.int16)
            up[:, W - 2] = np.frombuffer(ai, np.uint8)[H:].astype(np.int16)
            up[H - 1, :] = np.frombuffer(B[i - 2], np.uint8).astype(np.int16)
        lm = int.from_bytes(d2[p:p + 4], 'little'); p += 4
        hot = np.unpackbits(np.frombuffer(_inflate(d2[p:p + lm]), np.uint8)).astype(bool).reshape(NY, NX); p += lm
        ld = int.from_bytes(d2[p:p + 4], 'little'); p += 4
        vals = np.frombuffer(_inflate(d2[p:p + ld]), np.uint8).astype(np.int32) - 96; p += ld
        hm = np.zeros((H, W), bool)
        hm[:NY * BLK, :NX * BLK] = np.kron(hot, np.ones((BLK, BLK), bool))
        pd_ = up.copy()
        pd_[hm] = up[hm] + vals * T
        cur = pd_.clip(0, 255).astype(np.uint8)
        frames[i] = cur.copy()
    if p != len(d2):
        raise ValueError('lishnie bayty: prochitano ' + str(p) + ' iz ' + str(len(d2)))
    return frames


def load_edges_vdkq1(src):
    """Rezhet kromki A/B iz tela VDKQ1 (posle shapki i 2 yakorei)."""
    t = src[HEADER + 2 * FRAME:]
    A = [t[i * 2720:i * 2720 + 2 * H] for i in range(22)]
    B = [t[i * 2720 + 2 * H:(i + 1) * 2720] for i in range(22)]
    return A, B


def load_frames_vdkq1(full):
    return [np.frombuffer(full[HEADER + i * FRAME:HEADER + (i + 1) * FRAME], np.uint8).reshape(H, W) for i in range(24)]


def rmse(frames, F):
    sq = 0.0; n = 0
    for i, fr in frames.items():
        dd = fr.astype(np.int32) - F[i].astype(np.int32)
        sq += float((dd.astype(np.float64) ** 2).sum()); n += dd.size
    return float(np.sqrt(sq / n))




def encode(F, k1, A, B):
    """Kodiruet 24 kadra v VDKQ2C. k1 - startovyi yakor iz VDKQ1."""
    out = bytearray(MAGIC + VERSION)
    out += int(W).to_bytes(4, 'little') + int(H).to_bytes(4, 'little') + int(24).to_bytes(4, 'little')
    out += int(1120).to_bytes(4, 'little') + int(ANC).to_bytes(4, 'little') + bytes([BLK, T])
    out += k1.tobytes() + F[ANC].tobytes()
    cur = k1.copy()
    for i in range(2, 24):
        if i == ANC:
            cur = F[ANC].copy()
            up = cur.astype(np.int32)
        else:
            up = zmc(Image.fromarray(cur), ZOOM).astype(np.int32)
            ai = A[i - 2]
            up[:, W - 1] = np.frombuffer(ai, np.uint8)[:H].astype(np.int16)
            up[:, W - 2] = np.frombuffer(ai, np.uint8)[H:].astype(np.int16)
            up[H - 1, :] = np.frombuffer(B[i - 2], np.uint8).astype(np.int16)
        d = F[i].astype(np.int32) - up
        g = np.abs(d[:NY * BLK, :NX * BLK]).reshape(NY, BLK, NX, BLK).max(axis=(1, 3))
        hot = g > T
        q = np.round(d / float(T)).astype(np.int32)
        hm = np.zeros((H, W), bool)
        hm[:NY * BLK, :NX * BLK] = np.kron(hot, np.ones((BLK, BLK), bool))
        vals = q[hm]
        mb = zlib.compress(np.packbits(hot.astype(np.uint8)).tobytes(), 9)
        db = zlib.compress((vals.clip(-96, 96) + 96).astype(np.uint8).tobytes(), 9)
        out += len(mb).to_bytes(4, 'little') + mb + len(db).to_bytes(4, 'little') + db
        cur = up.copy()
        cur[hm] = np.clip(up[hm] + q[hm] * T, 0, 255)
        cur = cur.astype(np.uint8)
    return bytes(out)


# CLI: rabota s failami iz komandnoi stroki


# CLI: rabota s failami iz komandnoi stroki
def main_cli(argv):
    if len(argv) < 5:
        print('ispolzovanie:')
        print('  decode <vdk4.kvq> <vdkq2c.kvq> <vyhod.bin>')
        print('  encode <full.kvq> <vdk4.kvq> <vyhod.kvq>')
        return 1
    cmd = argv[1]
    if cmd == 'decode':
        src = open(argv[2], 'rb').read()
        d2 = open(argv[3], 'rb').read()
        A, B = load_edges_vdkq1(src)
        fr = decode(d2, A, B)
        k1 = np.frombuffer(src[30 + FRAME:30 + 2 * FRAME],
                           np.uint8).reshape(720, 1280)
        if 1 not in fr:
            fr[1] = k1
        if 8 not in fr:
            fr[8] = np.frombuffer(d2[30:30 + FRAME],
                                  np.uint8).reshape(720, 1280)
        if 0 not in fr:
            fr[0] = np.frombuffer(src[30:30 + FRAME], np.uint8).reshape(720, 1280)
        out = bytearray()
        for i in sorted(fr):
            out += fr[i].tobytes()
        open(argv[4], 'wb').write(bytes(out))
        print('zapisano kadrov:', len(fr))
        return 0
    if cmd == 'encode':
        F = load_frames_vdkq1(open(argv[2], 'rb').read())
        src = open(argv[3], 'rb').read()
        A, B = load_edges_vdkq1(src)
        k1 = np.frombuffer(src[30 + FRAME:30 + 2 * FRAME],
                           np.uint8).reshape(720, 1280)
        out = encode(F, k1, A, B)
        open(argv[4], 'wb').write(out)
        print('zapisano baitov:', len(out))
        return 0
    print('neizvestnaya komanda:', cmd)
    return 1


if __name__ == '__main__':
    import sys
    sys.exit(main_cli(sys.argv))
