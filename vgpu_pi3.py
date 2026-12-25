import time, os
import numpy as np
from concurrent.futures import ThreadPoolExecutor

W, H = 640, 360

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

def blend_task(args):
    """Одна векторная операция на всю полосу: без цикла по каналам."""
    A_band, B_band, t256, dy, dx = args
    S = np.roll(np.roll(A_band, dy, axis=0), dx, axis=1)
    return ((S.astype(np.uint16) * (256 - t256)
             + B_band.astype(np.uint16) * t256) >> 8).astype(np.uint8)

def generate(A, B, t, n_bands, pool):
    t0 = time.perf_counter()
    dx, dy = find_motion(to_gray_small(A), to_gray_small(B))
    t1 = time.perf_counter()
    t256 = int(t * 256)
    if n_bands == 1:
        C = blend_task((A, B, t256, dy, dx))
    else:
        edges = np.linspace(0, H, n_bands + 1).astype(int)
        parts = list(pool.map(blend_task,
                    [(A[e0:e1], B[e0:e1], t256, dy, dx)
                     for e0, e1 in zip(edges[:-1], edges[1:])]))
        C = np.vstack(parts)
    t2 = time.perf_counter()
    return C, (t1 - t0) * 1000, (t2 - t1) * 1000

def synthetic(n):
    rng = np.random.default_rng(7)
    base = rng.integers(0, 60, (H, W, 3), dtype=np.uint8)
    for i in range(n):
        f = base.copy()
        x = int(40 + (i / max(1, n)) * (W - 200))
        f[H // 2 - 60:H // 2 + 60, x:x + 90] = (200, 180, 60)
        yield f

def run(n, n_bands, pool):
    frames = synthetic(n)
    A = next(frames)
    rows = []
    for B in frames:
        t0 = time.perf_counter()
        C, m1, m2 = generate(A, B, 0.5, n_bands, pool)
        t1 = time.perf_counter()
        rows.append(((t1 - t0) * 1000, m1, m2))
        A = B
    tot = np.array([r[0] for r in rows])
    gen = np.array([r[2] for r in rows])
    return np.median(tot), np.median(gen)

if __name__ == '__main__':
    n = 200
    pool = ThreadPoolExecutor(max_workers=4)
    print('ядер: %d, кадры %dx%d, %d прогонок на схему' % (os.cpu_count(), W, H, n))
    print()
    print('схема            | итого мс | смешивание мс')
    print('-----------------+----------+--------------')
    for nb in (1, 2, 4, 8):
        med, gen = run(n, nb, pool)
        print('%d полос          | %8.1f | %8.1f' % (nb, med, gen))
    med, gen = run(n, 1, pool)
    k1080 = (1920 * 1080) / (W * H)
    print()
    print('лучшая схема в пересчёте на 1080p: медиана %.0f мс' % (med * k1080))
    print('вердикт: %s' % (
        'ВЛЕЗАЕТ В 30 Гц' if med * k1080 < 33.3 else
        'ВЛЕЗАЕТ ТОЛЬКО В 15 Гц ИСТОЧНИКА' if med * k1080 < 66.7 else 'НЕ ВЛЕЗАЕТ'))
    pool.shutdown()
