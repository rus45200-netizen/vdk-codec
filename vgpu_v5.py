import time, math, subprocess, sys
import numpy as np

W, H = 640, 360
TILE = 32
THR = 8

def to_gray_small(img, down_w=160):
    h, w = img.shape[:2]
    s = img[::max(1, h // (h * down_w // w)), ::max(1, w // down_w)]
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

def blend_full(A, B, t256):
    return ((A.astype(np.uint16) * (256 - t256)
             + B.astype(np.uint16) * t256) >> 8).astype(np.uint8)

def blend_delta(A, B, t256, dy, dx):
    S = np.roll(np.roll(A, dy, axis=0), dx, axis=1)
    t0 = time.perf_counter()
    d = np.abs(S.astype(np.int16) - B.astype(np.int16)).mean(axis=2)
    nt_y, nt_x = H // TILE, W // TILE
    grid = d[:nt_y * TILE, :nt_x * TILE] \
        .reshape(nt_y, TILE, nt_x, TILE).mean(axis=(1, 3))
    sel = grid > THR
    t1 = time.perf_counter()
    out = S.copy()
    if sel.any():
        S6 = S[:nt_y * TILE, :nt_x * TILE].reshape(nt_y, TILE, nt_x, TILE, 3)
        B6 = B[:nt_y * TILE, :nt_x * TILE].reshape(nt_y, TILE, nt_x, TILE, 3)
        Ss, Bs = S6[sel], B6[sel]
        out6 = S6
        out6[sel] = ((Ss.astype(np.uint16) * (256 - t256)
                      + Bs.astype(np.uint16) * t256) >> 8).astype(np.uint8)
        out[:nt_y * TILE, :nt_x * TILE] = out6.reshape(nt_y * TILE, nt_x * TILE, 3)
    t2 = time.perf_counter()
    return out, (t1 - t0) * 1000, (t2 - t1) * 1000, sel.mean()

def synth_coherent(n):
    """Гладкий фон без шума: градиент + статичный узор + движущийся квадрат."""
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

def video_frames(n, path):
    p = subprocess.Popen(
        ['ffmpeg', '-v', 'error', '-i', path, '-f', 'rawvideo',
         '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-'],
        stdout=subprocess.PIPE, bufsize=W * H * 3)
    got = 0
    while got < n + 1:
        raw = p.stdout.read(W * H * 3)
        if len(raw) < W * H * 3:
            break
        yield np.frombuffer(raw, np.uint8).reshape(H, W, 3)
        got += 1
    p.terminate()

def run(gen, n):
    frames = gen
    A = next(frames)
    rows = []
    for i, B in enumerate(frames):
        t0 = time.perf_counter()
        dx, dy = find_motion(to_gray_small(A), to_gray_small(B))
        t1 = time.perf_counter()
        C, ms_mask, ms_blend, frac = blend_delta(A, B, 128, dy, dx)
        t2 = time.perf_counter()
        rows.append(((t2 - t0) * 1000, (t1 - t0) * 1000, ms_mask, ms_blend, frac))
        A = B
    tot, mot, msk, bl, fc = (np.array([r[i] for r in rows]) for i in range(5))
    return tot, mot, msk, bl, fc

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
    print()
    print('бюджет 1080p: 33.3 мс (30 Гц источника), пересчёт: итого x 9.0')
