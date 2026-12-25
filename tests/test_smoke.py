# -*- coding: utf-8 -*-
"""Smoke-tests dlya repositoriya vdk-codec.

Proveryayut celnost' vitriny: nalicie artefaktov noci i ih bazovye
svojstva. Zapusk:  python tests/test_smoke.py
"""
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def test_artefakty_na_meste():
    """Vse klyuchevye artefakty noci prisutstvuyut v repozitorii."""
    for name in ("README.md", "bench.md", "LICENSE", "requirements.txt",
                 "vdkq2c_scena3.kvq", "night.py", "night29.py"):
        assert os.path.exists(os.path.join(REPO, name)), "net faila: " + name

def test_kvq_razmer_zdorovyi():
    """Zakodirovannyi fail ne pustoi i ne razbit: poryadka megabaita."""
    path = os.path.join(REPO, "vdkq2c_scena3.kvq")
    size = os.path.getsize(path)
    assert 1_000_000 < size < 20_000_000, "podozritelnyi razmer: " + str(size)

def test_kvq_nachinaetsya_s_magiki():
    """Pervye baiti faila - zagolovok formata VDKQ, ne musor."""
    with open(os.path.join(REPO, "vdkq2c_scena3.kvq"), "rb") as f:
        head = f.read(8)
    assert len(head) == 8, "fail koroche 8 bait - povrezhden"
    # magika po specifikacii iz bench.md; esli test padet - smotri pervye
    # baity: xxd -l 8 vdkq2c_scena3.kvq
    assert head[:6] == b"VDKQ2C" and head[6:] == b"\x01\x00", "plohaya magika: " + repr(head)

if __name__ == "__main__":
    fails = 0
    for name in sorted(n for n in dir() if n.startswith("test_")):
        try:
            globals()[name]()
            print("[OK]   " + name)
        except AssertionError as e:
            print("[FAIL] " + name + ": " + str(e))
            fails += 1
    sys.exit(1 if fails else 0)
