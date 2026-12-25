import time, math
import numpy as np

W, H = 640, 360
TILE = 32      # размер плитки дельты, px
THR = 8        # порог "плитка изменилась", средняя разность 0..255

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

def blend_full(A, B, t256, dy, dx):
    S = np.roll(np.roll(A, dy, axis=0), dx, axis=1)
    return ((S.astype(np.uint16) * (256 - t256)
             + B.astype(np.uint16) * t256) >> 8).astype(np.uint8)

def blend_delta(A, B, t256, dy, dx):
    S = np.roll(np.roll(A, dy, axis=0), dx, axis=1)
    t1 = time.perf_counter()
    diff = np.abs(S.astype(np.int16) - B.astype(np.int16)).mean(axis=2)
    nt_y, nt_x = H // TILE, W // TILE
    grid = diff[:nt_y * TILE, :nt_x * TILE] \
        .reshape(nt_y, TILE, nt_x, TILE).mean(axis=(1, 3))
    ys, xs = np.nonzero(grid > THR)
    t2 = time.perf_counter()
    out = S.copy()
    K = 256 - t256
    for y, x in zip(ys, xs):
        y0, x0 = y * TILE, x * TILE
        out[y0:y0 + TILE, x0:x0 + TILE] = (
            (S[y0:y0 + TILE, x0:x0 + TILE].astype(np.uint16) * K
             + B[y0:y0 + TILE, x0:x0 + TILE].astype(np.uint16) * t256) >> 8
        ).astype(np.uint8)
    t3 = time.perf_counter()
    return out, (t2 - t1) * 1000, (t3 - t2) * 1000, len(ys) / (nt_y * nt_x)

def synthetic(n, frac):
    rng = np.random.default_rng(7)
    side = max(8, int(math.sqrt(W * H * frac)))
    for i in range(n):
        if frac >= 0.999:
            f = rng.integers(0, 255, (H, W, 3), dtype=np.uint8)
        else:
            f = rng.integers(0, 60, (H, W, 3), dtype=np.uint8)
            x = int(40 + (i / max(1, n)) * (W - side - 40))
            y = int(40 + (i / max(1, n)) * (H - side - 40))
            f[y:y + side, x:x + side] = (200, 180, 60)
        yield f

def run(n, frac):
    frames = synthetic(n, frac)
    A = next(frames)
    rows = []
    for B in frames:
        t0 = time.perf_counter()
        dx, dy = find_motion(to_gray_small(A), to_gray_small(B))
        t1 = time.perf_counter()
        C, ms_mask, ms_blend, frac_changed = blend_delta(A, B, 128, dy, dx)
        t2 = time.perf_counter()
        rows.append(((t2 - t0) * 1000, (t1 - t0) * 1000, ms_mask, ms_blend, frac_changed))
        A = B
    tot = np.array([r[0] for r in rows])
    mot = np.array([r[1] for r in rows])
    msk = np.array([r[2] for r in rows])
    bl  = np.array([r[3] for r in rows])
    fc  = np.array([r[4] for r in rows])
    return tot, mot, msk, bl, fc

if __name__ == '__main__':
    n = 200
    print('кадры %dx%d, плитка %d px, %d прогонок на сцену' % (W, H, TILE, n))
    print()
    print('сцена      | итого | движ | маска | смеш | меняется')
    print('-----------+-------+------+-------+------+---------')
    for name, frac in (('статика 3%', 0.03),
                       ('средняя 30%', 0.30),
                       ('полная 100%', 0.999)):
        tot, mot, msk, bl, fc = run(n, frac)
        print('%-10s | %5.1f | %4.1f | %5.1f | %4.1f | %4.0f%%'
              % (name, np.median(tot), np.median(mot),
                 np.median(msk), np.median(bl), np.median(fc) * 100))
    # контроль: полное смешивание без дельт, для сравнения с v3
    frames = synthetic(n, 0.999)
    A = next(frames)
    t_list = []
    for B in frames:
        t0 = time.perf_counter()
        blend_full(A, B, 128, 0, 0)
        t_list.append((time.perf_counter() - t0) * 1000)
        A = B
    print()
    print('контроль без дельт (полное смешивание): медиана %.1f мс' % np.median(t_list))
    print()
    print('бюджет 1080p: 33.3 мс на 30 Гц источника')
    print('пересчёт 1080p линейный по пикселям: умножь итого на 9.0')
