import sys, time, csv, os, subprocess, json, threading, queue
import numpy as np
from concurrent.futures import ThreadPoolExecutor

LOG = 'vgpu_pi2_log.csv'
W, H = 640, 360
BANDS = 8                    # полос = ядер; каждая полоса — независимый кусок кадра
MAX_ACTIVE = 4               # одновременно молотят не более 4 ядер (тепловой лимит)
T_MAX = 42.0                 # порог температуры батареи, град. Цельсия
COOLDOWN_S = 2.0             # пауза при перегреве
THERMO_EVERY = 30            # проверять температуру раз в N кадров

def btemp():
    """Температура: Termux — батарея, Pi — CPU через vcgencmd."""
    try:
        j = subprocess.run(['termux-battery-status'],
                           capture_output=True, text=True, timeout=3).stdout
        return float(json.loads(j).get('temperature', 0))
    except Exception:
        pass
    try:
        out = subprocess.run(['vcgencmd', 'measure_temp'],
                             capture_output=True, text=True, timeout=3).stdout
        return float(out.split('=')[1].split("'")[0])
    except Exception:
        return -1.0   # не измерили — термоконтроллер отключён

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

def band_task(args):
    """Смешивание одной полосы В ЦЕЛЫХ ЧИСЛАХ: без float32 вообще."""
    A_band, B_band, t256, dy, dx = args
    h, w = A_band.shape[:2]
    out = np.empty((h, w, 3), dtype=np.uint8)
    for c in range(3):
        ch = np.roll(np.roll(A_band[..., c], dy, axis=0), dx, axis=1)
        out[..., c] = ((ch.astype(np.uint16) * (256 - t256)
                        + B_band[..., c].astype(np.uint16) * t256) >> 8)
    return out

def generate(A, B, t, pool):
    t0 = time.perf_counter()
    gA, gB = to_gray_small(A), to_gray_small(B)
    dx, dy = find_motion(gA, gB)
    t1 = time.perf_counter()
    t256 = int(t * 256)
    edges = np.linspace(0, H, BANDS + 1).astype(int)
    jobs = [(A[e0:e1], B[e0:e1], t256, dy, dx)
            for e0, e1 in zip(edges[:-1], edges[1:])]
    result = pool.map(band_task, jobs)
    C = np.empty((H, W, 3), dtype=np.uint8)
    for e0, e1, band in zip(edges[:-1], edges[1:], result):
        C[e0:e1] = band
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

def main():
    n = int(sys.argv[sys.argv.index('--n') + 1]) if '--n' in sys.argv else 300
    limit_active = MAX_ACTIVE
    print('ядер: %d, полос: %d, одновременно активны: %d, T_max: %.0f C'
          % (os.cpu_count(), BANDS, limit_active, T_MAX))
    pool = ThreadPoolExecutor(max_workers=limit_active)
    sem = threading.Semaphore(limit_active)
    frames = synthetic(n)
    A = next(frames)
    rows = []
    throttled = 0
    for i, B in enumerate(frames):
        temp = btemp() if (i % THERMO_EVERY == 0) else -1
        if temp > T_MAX:
            throttled += 1
            print('  кадр %d: T=%.1f C — пауза %.1f с' % (i, temp, COOLDOWN_S))
            time.sleep(COOLDOWN_S)
        t0 = time.perf_counter()
        C, m1, m2 = generate(A, B, 0.5, pool)
        t1 = time.perf_counter()
        rows.append(((t1 - t0) * 1000, m1, m2))
        A = B
    pool.shutdown()
    tot = np.array([r[0] for r in rows])
    mot = np.array([r[1] for r in rows])
    gen = np.array([r[2] for r in rows])
    print()
    print('=== v2: uint8 + пул %d, результаты, мс на кадр ===' % limit_active)
    print('поиск движения:  медиана %.1f  p95 %.1f'
          % (np.median(mot), np.percentile(mot, 95)))
    print('генерация+сдвиг: медиана %.1f  p95 %.1f'
          % (np.median(gen), np.percentile(gen, 95)))
    print('ИТОГО на кадр:   медиана %.1f  p95 %.1f'
          % (np.median(tot), np.percentile(tot, 95)))
    k1080 = (1920 * 1080) / (W * H)
    v = np.median(tot) * k1080
    print('пересчёт в 1080p: медиана %.0f мс' % v)
    print('вердикт для 1080p: %s' % (
        'ВЛЕЗАЕТ В 30 Гц' if v < 33.3 else
        'ВЛЕЗАЕТ ТОЛЬКО В 15 Гц ИСТОЧНИКА' if v < 66.7 else 'НЕ ВЛЕЗАЕТ'))
    print('сработок термозащиты: %d из %d кадров' % (throttled, n))
    with open(LOG, 'a', newline='') as f:
        w = csv.writer(f)
        w.writerow(['frame', 'total_ms', 'motion_ms', 'gen_ms'])
        for i, r in enumerate(rows):
            w.writerow([i, '%.2f' % r[0], '%.2f' % r[1], '%.2f' % r[2]])
    print('лог: %s' % os.path.abspath(LOG))

if __name__ == '__main__':
    main()
