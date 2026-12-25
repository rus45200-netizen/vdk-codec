import sys, time, csv, os, argparse
import numpy as np

LOG = 'vgpu_pi_log.csv'

def to_gray_small(img, down_w):
    h, w = img.shape[:2]
    step_y = max(1, h // (h * down_w // w))
    s = img[::step_y, ::max(1, w // down_w)]
    if s.ndim == 3:
        s = s[..., :3].mean(axis=2)
    return s.astype(np.float32)

def sad(a, b):
    return float(np.mean(np.abs(a - b)))

def find_motion(prev, cur, search):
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

def generate(A, B, t, P):
    gA = to_gray_small(A, P['down_w'])
    gB = to_gray_small(B, P['down_w'])
    t0 = time.perf_counter()
    dx, dy = find_motion(gA, gB, P['search'])
    t1 = time.perf_counter()
    k = A.shape[1] / P['down_w']
    C = (np.roll(np.roll(A.astype(np.float32), int(dy * k), axis=0),
                 int(dx * k), axis=1) * (1 - t)
         + B.astype(np.float32) * t).astype(np.uint8)
    t2 = time.perf_counter()
    return C, (t1 - t0) * 1000, (t2 - t1) * 1000

def synthetic(n, W, H):
    rng = np.random.default_rng(7)
    base = rng.integers(0, 60, (H, W, 3), dtype=np.uint8)
    for i in range(n):
        f = base.copy()
        x = int(40 + (i / max(1, n)) * (W - 200))
        f[H // 2 - 60:H // 2 + 60, x:x + 90] = (200, 180, 60)
        yield f

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--test', action='store_true')
    ap.add_argument('--n', type=int, default=200)
    ap.add_argument('--size', type=int, default=640)
    a = ap.parse_args()
    W, H = a.size, int(a.size * 9 / 16)
    P = {'down_w': 160, 'search': 32}
    print('режим: синтетика, кадры %dx%d, ядер: %d' % (W, H, os.cpu_count()))
    rows = []
    frames = synthetic(a.n, W, H)
    A = next(frames)
    for i, B in enumerate(frames):
        t0 = time.perf_counter()
        C, m1, m2 = generate(A, B, 0.5, P)
        t1 = time.perf_counter()
        rows.append((i, (t1 - t0) * 1000, m1, m2))
        A = B
    tot = np.array([r[1] for r in rows])
    mot = np.array([r[2] for r in rows])
    gen = np.array([r[3] for r in rows])
    print()
    print('=== результаты при %dx%d, мс на кадр ===' % (W, H))
    print('поиск движения:  сред %.1f  медиана %.1f  p95 %.1f'
          % (mot.mean(), np.median(mot), np.percentile(mot, 95)))
    print('генерация+сдвиг: сред %.1f  медиана %.1f  p95 %.1f'
          % (gen.mean(), np.median(gen), np.percentile(gen, 95)))
    print('ИТОГО на кадр:   сред %.1f  медиана %.1f  p95 %.1f'
          % (tot.mean(), np.median(tot), np.percentile(tot, 95)))
    k1080 = (1920 * 1080) / (W * H)
    print()
    print('пересчёт в 1920x1080 (примерно x%.1f): медиана %.0f мс'
          % (k1080, np.median(tot) * k1080))
    v = np.median(tot) * k1080
    print('вердикт для 1080p: %s' % (
        'ВЛЕЗАЕТ В 30 Гц' if v < 33.3 else
        'ВЛЕЗАЕТ ТОЛЬКО В 15 Гц ИСТОЧНИКА' if v < 66.7 else 'НЕ ВЛЕЗАЕТ'))
    with open(LOG, 'a', newline='') as f:
        w = csv.writer(f)
        w.writerow(['frame', 'total_ms', 'motion_ms', 'gen_ms'])
        for r in rows:
            w.writerow([r[0], '%.2f' % r[1], '%.2f' % r[2], '%.2f' % r[3]])
    print('лог: %s' % os.path.abspath(LOG))

if __name__ == '__main__':
    main()
