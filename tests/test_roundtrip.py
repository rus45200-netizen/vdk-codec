# -*- coding: utf-8 -*-
"""Round-trip test VDKQ2C: decode vdkq2c_scena3.kvq i sverka s etalonami.

Zapusk: python tests/test_roundtrip.py
Fixtury (scena3_full.kvq, vdk4_scena3.kvq) privatnye; bez nih test propuskaetsya.
"""
import os, sys, zlib
import numpy as np
from PIL import Image

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLK, T, ANC = 8, 4, 8
NY, NX = 720 // BLK, 1280 // BLK
ZOOM = 1.120

def zmc(img, s, m=Image.BILINEAR):
    hh = max(8, int(720 / s)); ww = max(8, int(1280 / s))
    y0 = (720 - hh) // 2; x0 = (1280 - ww) // 2
    return np.asarray(img.crop((x0, y0, x0 + ww, y0 + hh)).resize((1280, 720), m), np.uint8)

def _inflate(buf):
    try:
        return zlib.decompress(buf)
    except zlib.error as e:
        raise ValueError('truncated/corrupt zlib stream: ' + str(e))

def decode(d2, k1, anchor8, A, B, F):
    """Dekoder odin-v-odin iz night29.py. Vozvrashaet (frames, rmse, prochitano)."""
    if d2[:6] != b'VDKQ2C' or d2[6:8] != b'\x01\x00':
        raise ValueError('plohaya magika/versiya: ' + repr(d2[:8]))
    p = 30 + 921600 * 2
    cur = k1.copy()
    sq = 0.0; n = 0
    frames = {}
    for i in range(2, 24):
        if i == ANC:
            up = anchor8.astype(np.int32)
        else:
            up = zmc(Image.fromarray(cur), ZOOM).astype(np.int32)
            ai = A[i - 2]
            up[:, 1279] = np.frombuffer(ai, np.uint8)[:720].astype(np.int16)
            up[:, 1278] = np.frombuffer(ai, np.uint8)[720:].astype(np.int16)
            up[719, :] = np.frombuffer(B[i - 2], np.uint8).astype(np.int16)
        lm = int.from_bytes(d2[p:p + 4], 'little'); p += 4
        hot = np.unpackbits(np.frombuffer(_inflate(d2[p:p + lm]), np.uint8)).astype(bool).reshape(NY, NX); p += lm
        ld = int.from_bytes(d2[p:p + 4], 'little'); p += 4
        vals = np.frombuffer(_inflate(d2[p:p + ld]), np.uint8).astype(np.int32) - 96; p += ld
        hm = np.zeros((720, 1280), bool)
        hm[:NY * BLK, :NX * BLK] = np.kron(hot, np.ones((BLK, BLK), bool))
        pd_ = up.copy()
        pd_[hm] = up[hm] + vals * T
        dd = pd_ - F[i].astype(np.int32)
        sq += float((dd.astype(np.float64) ** 2).sum()); n += dd.size
        cur = pd_.clip(0, 255).astype(np.uint8)
        frames[i] = cur.copy()
    return frames, float(np.sqrt(sq / n)), p

def load_fixtures():
    fp = os.path.join(REPO, 'scena3_full.kvq')
    sp = os.path.join(REPO, 'vdk4_scena3.kvq')
    dp = os.path.join(REPO, 'vdkq2c_scena3.kvq')
    if not (os.path.exists(fp) and os.path.exists(sp) and os.path.exists(dp)):
        return None
    full = open(fp, 'rb').read()
    src = open(sp, 'rb').read()
    d2 = open(dp, 'rb').read()
    F = [np.frombuffer(full[30 + i * 921600:30 + (i + 1) * 921600], np.uint8).reshape(720, 1280) for i in range(24)]
    k1 = np.frombuffer(src[30 + 921600:30 + 2 * 921600], np.uint8).reshape(720, 1280)
    t = src[30 + 2 * 921600:]
    A = [t[i * 2720:i * 2720 + 1440] for i in range(22)]
    B = [t[i * 2720 + 1440:(i + 1) * 2720] for i in range(22)]
    return d2, k1, F[8], A, B, F

def test_roundtrip_rmse():
    fx = load_fixtures()
    if fx is None:
        print('   SKIP: fixtury ne naydeny (privatnye) - test propushen')
        return
    frames, rmse, proch = decode(*fx)
    assert proch == len(fx[0]), 'prochitano ' + str(proch) + ' iz ' + str(len(fx[0]))
    assert len(frames) == 22, 'kadrov: ' + str(len(frames))
    assert rmse <= 0.85, 'rmse ' + str(rmse) + ' vyshe poroga 0.85'
    print('   round-trip: rmse %.2f, prochitano %d/%d b' % (rmse, proch, len(fx[0])))

def test_plohaya_magika():
    fx = load_fixtures()
    if fx is None:
        print('   SKIP: net dazhe .kvq - test propushen')
        return
    d2 = fx[0]
    try:
        decode(b'VDKQ1C' + d2[6:], *fx[1:])
        assert False, 'povrezhdennaya magika ne otrabotana'
    except ValueError:
        pass
    try:
        decode(d2[:10], *fx[1:])
        assert False, 'obrezannyi fail ne otrabotan'
    except ValueError:
        pass

if __name__ == '__main__':
    fails = 0
    for name in sorted(n for n in dir() if n.startswith('test_')):
        try:
            globals()[name]()
            print('[OK]   ' + name)
        except AssertionError as e:
            print('[FAIL] ' + name + ': ' + str(e)); fails += 1
    sys.exit(1 if fails else 0)
