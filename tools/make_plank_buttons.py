"""Corta la madera de dentro de los 8 tablones vacios (Gemini, de Ann; 2048x2048, 2x4) y les da un borde irregular, como cortado a mano,
con el borde oscurecido (desgaste). Sale frontend/public/gothic/plank-1..8.webp (RGBA, 3:1 aprox).
Uso: python tools/make_plank_buttons.py tools/planks-blank-gemini-original.jpeg frontend/public/gothic"""
import sys, numpy as np, cv2
from PIL import Image
src, out = sys.argv[1:3]
img = cv2.cvtColor(cv2.imread(src), cv2.COLOR_BGR2RGB)
k = 2048 / 1400
cols = [(142, 634), (767, 1260)]
rows = [(217, 364), (492, 639), (767, 914), (1042, 1189)]
rng = np.random.default_rng(7)
def wobble(n, amp):
    t = np.linspace(0, 1, n)
    v = np.zeros(n)
    for f in (2, 5, 11, 23):
        v += rng.normal() * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28)) / f ** .6
    return v / np.abs(v).max() * amp + rng.normal(0, amp * .12, n)
i = 0
for (y0, y1) in rows:
    for (x0, x1) in cols:
        tex = img[int(y0 * k):int(y1 * k), int(x0 * k):int(x1 * k)]
        h, w = tex.shape[:2]
        P = 16
        tex = cv2.copyMakeBorder(tex, P, P, P, P, cv2.BORDER_REFLECT)
        H, W = tex.shape[:2]
        S = 3
        mask = np.zeros((H * S, W * S), np.uint8)
        L, R, T, B = P * S + 5 * S, (W - P) * S - 5 * S, P * S + 4 * S, (H - P) * S - 4 * S
        # lados largos: casi rectos, con ondulacion suave y alguna mella
        xs = np.linspace(L, R, 90)
        topy = T + wobble(90, h * S * .035)
        boty = B + wobble(90, h * S * .035)
        for _ in range(rng.integers(2, 5)):  # mellas
            c = rng.integers(8, 82); wd = rng.integers(2, 5); dep = rng.uniform(.05, .13) * h * S
            for j in range(max(0, c - wd), min(90, c + wd)):
                f = 1 - abs(j - c) / wd
                if rng.random() < .5: topy[j] += dep * f
                else: boty[j] -= dep * f
        # extremos: astillas largas en el sentido de la veta (horizontales), de largo muy desigual
        def ends(x_base, sign):
            pts = []; y = T; 
            while y < B:
                step = rng.integers(5, 22) * S // 2
                spike = (rng.exponential(.045) if rng.random() < .55 else rng.uniform(0, .012)) * (R - L)
                spike = min(spike, .16 * (R - L))
                pts.append((x_base + sign * (-spike), y)); pts.append((x_base + sign * (-spike * rng.uniform(.2, .8)), y + step * .55))
                y += step
            return pts
        right = ends(R, 1)
        left = ends(L, -1)[::-1]
        poly = np.array([(x, y) for x, y in zip(xs, topy)] + [(x, y) for x, y in right] + [(x, y) for x, y in zip(xs[::-1], boty[::-1])] + [(x, y) for x, y in left], np.int32)
        cv2.fillPoly(mask, [poly], 255)
        # una esquina rota en cuña
        cx, cy = (L, T) if rng.random() < .5 else (R, B)
        sx = 1 if cx == L else -1; sy = 1 if cy == T else -1
        r = int(rng.uniform(.22, .45) * h * S)
        cv2.fillPoly(mask, [np.array([[cx - sx * 3 * S, cy - sy * 3 * S], [cx + sx * int(r * 1.8), cy - sy * 3 * S], [cx - sx * 3 * S, cy + sy * r]], np.int32)], 0)
        mask = cv2.GaussianBlur(mask, (0, 0), .9 * S)
        mask = cv2.resize(mask, (W, H), interpolation=cv2.INTER_AREA)
        m = (mask > 127).astype(np.uint8)
        d = cv2.distanceTransform(m, cv2.DIST_L2, 3)
        shade = .55 + .45 * np.clip(d / 8, 0, 1)
        xx = np.arange(W)[None, :] / W
        ex = np.clip(1 - np.minimum(xx, 1 - xx) / .16, 0, 1) ** 2
        fresh = ex * np.exp(-d / 5.0) * 0.3  # rotura reciente: madera algo mas clara hacia los extremos, sin cortes
        shade = shade + fresh
        rgb = (tex.astype(float) * shade[..., None]).astype(np.uint8)
        al = cv2.GaussianBlur(m * 255, (0, 0), .8)
        rgba = np.dstack([rgb, al])
        i += 1
        Image.fromarray(rgba).save(f'{out}/plank-{i}.webp', quality=88)
print('ok', i)
