# -*- coding: utf-8 -*-
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import vdkq2c

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def test_roundtrip_and_determinism():
    full = open(os.path.join(HERE, 'scena3_full.kvq'), 'rb').read()
    src = open(os.path.join(HERE, 'vdk4_scena3.kvq'), 'rb').read()
    F = vdkq2c.load_frames_vdkq1(full)
    A, B = vdkq2c.load_edges_vdkq1(src)
    k1 = np.frombuffer(src[30 + vdkq2c.FRAME:30 + 2 * vdkq2c.FRAME], np.uint8).reshape(720, 1280)
    d2 = vdkq2c.encode(F, k1, A, B)
    d2b = vdkq2c.encode(F, k1, A, B)
    assert d2 == d2b, 'encode nedeterminirovan'
    fr = vdkq2c.decode(d2, A, B)
    r = vdkq2c.rmse(fr, F)
    assert r <= 0.85, 'round-trip rmse %.2f > 0.85' % r
    print('OK: determinizm + rmse %.2f' % r)


if __name__ == '__main__':
    test_roundtrip_and_determinism()
