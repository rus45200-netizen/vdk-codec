# -*- coding: utf-8 -*-
"""Round-trip test VDKQ2C cherez modul vdkq2c.

Zapusk: python tests/test_roundtrip.py
Fixtury privatnye; bez nih test propuskaetsya.
"""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import vdkq2c

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_fixtures():
    fp = os.path.join(REPO, 'scena3_full.kvq')
    sp = os.path.join(REPO, 'vdk4_scena3.kvq')
    dp = os.path.join(REPO, 'vdkq2c_scena3.kvq')
    if not (os.path.exists(fp) and os.path.exists(sp) and os.path.exists(dp)):
        return None
    full = open(fp, 'rb').read()
    src = open(sp, 'rb').read()
    d2 = open(dp, 'rb').read()
    F = vdkq2c.load_frames_vdkq1(full)
    A, B = vdkq2c.load_edges_vdkq1(src)
    return d2, A, B, F


def test_roundtrip_rmse():
    fx = load_fixtures()
    if fx is None:
        print('   SKIP: fixtury ne naydeny (privatnye)')
        return
    d2, A, B, F = fx
    frames = vdkq2c.decode(d2, A, B)
    r = vdkq2c.rmse(frames, F)
    assert len(frames) == 22, 'kadrov: ' + str(len(frames))
    assert r <= 0.85, 'rmse ' + str(r) + ' vyshe poroga 0.85'
    print('   round-trip: rmse %.2f' % r)


def test_plohaya_magika():
    fx = load_fixtures()
    if fx is None:
        print('   SKIP: net dazhe .kvq')
        return
    d2 = fx[0]
    try:
        vdkq2c.decode(b'VDKQ1C' + d2[6:], fx[1], fx[2])
        assert False, 'povrezhdennaya magika ne otrabotana'
    except ValueError:
        pass
    try:
        vdkq2c.decode(d2[:10], fx[1], fx[2])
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
