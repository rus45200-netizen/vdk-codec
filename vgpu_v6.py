import time, math
import numpy as np

W, H = 640, 360
TILE = 32
THR = 8
SCALE = 4   # серый мини-кадр в 4 раза меньше: 160x90

def to_small(img):
    s = img[::SCALE, ::SCALE]
    if s.ndim == 3:
        s = s[..., :3].mean(axis=2)
    return s.astype(np.float32)

def sad(a, b):
    return float(np.mean(np.abs(a - b)))

def find_motion(prev, cur, search=32):
    h, w = prev.shape
    best = (0, 0); best_s = sad(prev, cur)
    for step, rng in ((8, search), (2, 6), (1, 2)):
        bx, by = best
        for dy in range(max(-rng, by - step), min(rng, by + step) + 1, step):
            for dx in range(max(-rng, bx - step), min(rng, bx + step) + 1, step):
                ys, xs = max(0, dy), max(0, dx)
                ye, xe = h + min(0, dy), w + min(0, dx)
                s = sad(prev[ys:ye, xs:xe],
                        cur[ys - dy:ye - dy, xs - dx:xe - dx])
                if s < best_s:
                    best_s, best = s, (dx, dy)
    return best

def blend_delta(A, B, t256, dy, dx, gA, gB):
    S = np.roll(np.roll(A, dy, axis=0), dx, axis=1)
    t0 = time.perf_counter()
    dy_s, dx_s = int(round(dy / SCALE)), int(round(dx / SCALE))
    d = np.abs(np.roll(np.roll(gA, dy_s, axis=0), dx_s, axis=1) - gB)
    nt_y, nt_x = H // TILE, W // TILE          # 11 x 20 плиток
    th, tw = H // SCALE, W // SCALE            # 90 x 160 мини-кадр
    block = d[:nt_y * 8, :nt_x * 8].reshape(nt_y, 8, nt_x, 8).mean(axis=(1, 3))
    sel = block > THR
    ys, xs = np.nonzero(sel)
    t1 = time.perf_counter()
    out = S.copy()
    K = 256 - t256
    for y, x in zip(ys, xs):
        y0, x0 = y * TILE, x * TILE
        out[y0:y0 + TILE, x0:x0 + TILE] = (
            (S[y0:y0 + TILE, x0:x0 + TILE].astype(np.uint16) * K
             + B[y0:y0 + TILE, x0:x0 + TILE].astype(np.uint16) * t256) >> 8
        ).astype(np.uint8)
    t2 = time.perf_counter()
    return out, (t1 - t0) * 1000, (t2 - t1) * 1000, sel.mean()

def blend_full(A, B, t256):
    return ((A.astype(np.uint16) * (256 - t256)
             + B.astype(np.uint16) * t256) >> 8).astype(np.uint8)

def synth_coherent(n):
    yy, xx = np.mgrid[0:H, 0:W]
    base = np.stack([(xx * 255 // W), (yy * 255 // H),
                     ((xx + yy) * 255 // (W + H))], axis=-1).astype(np.uint8)
    side = 90
    for i in range(n):
        f = base.copy()
        x = int(40 + (i / max(1, n)) * (W - side - 40))
        y = int(40 + (i / max(1, n)) * (H - side - 40))
        f[y:y + side, x:x + side] = (200, 180, 60)
        yield f

def synth_full(n):
    rng = np.random.default_rng(7)
    for i in range(n):
        yield rng.integers(0, 255, (H, W, 3), dtype=np.uint8)

def run(gen, n):
    frames = iter(gen)
    A = next(frames)
    rows = []
    for B in frames:
        t0 = time.perf_counter()
        gA, gB = to_small(A), to_small(B)
        dx, dy = find_motion(gA, gB)
        t1 = time.perf_counter()
        C, ms_mask, ms_blend, frac = blend_delta(A, B, 128, dy, dx, gA, gB)
        t2 = time.perf_counter()
        rows.append(((t2 - t0) * 1000, (t1 - t0) * 1000, ms_mask, ms_blend, frac))
        A = B
    return tuple(np.array([r[i] for r in rows]) for i in range(5))

if __name__ == '__main__':
    n = 200
    print('кадры %dx%d, плитка %d px, %d прогонок на сцену' % (W, H, TILE, n))
    print()
    print('сцена            | итого | движ | маска | смеш | меняется')
    print('-----------------+-------+------+-------+------+---------')
    for name, gen in (('связная 5%', synth_coherent(n)),
                      ('полная шум', synth_full(n))):
        tot, mot, msk, bl, fc = run(gen, n)
        print('%-16s | %5.1f | %4.1f | %5.1f | %4.1f | %4.0f%%'
              % (name, np.median(tot), np.median(mot),
                 np.median(msk), np.median(bl), np.median(fc) * 100))
    frames = synth_full(n)
    A = next(frames)
    t_list = []
    for B in frames:
        t0 = time.perf_counter()
        blend_full(A, B, 128)
        t_list.append((time.perf_counter() - t0) * 1000)
        A = B
    print()
    print('контроль без дельт: медиана %.1f мс' % np.median(t_list))
    print('бюджет 1080p: 33.3 мс (30 Гц источника), пересчёт: итого x 9.0')
