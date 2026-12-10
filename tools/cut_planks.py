"""Corta los 8 tablones rotos y oscuros (Gemini, de Ann; 2048x2048, 2x4) con su borde natural y fondo transparente.
Sale frontend/public/gothic/plank-1..8.webp. Uso: python tools/cut_planks.py tools/planks-broken-gemini-original.jpeg frontend/public/gothic"""
import sys, cv2, numpy as np
from PIL import Image
src, out = sys.argv[1:3]
img = cv2.cvtColor(cv2.imread(src), cv2.COLOR_BGR2RGB)
k = 2048 / 1400
cols = [(68, 672), (728, 1334)]
rows = [(108, 356), (422, 664), (735, 980), (1046, 1294)]
i = 0
for (y0, y1) in rows:
    for (x0, x1) in cols:
        m = 18
        X0, X1, Y0, Y1 = [int(v * k) for v in (x0 - m, x1 + m, y0 - m, y1 + m)]
        crop = img[Y0:Y1, X0:X1].copy(); h, w = crop.shape[:2]
        bgc = np.median(np.concatenate([crop[:8].reshape(-1, 3), crop[-8:].reshape(-1, 3)]), 0)
        diff = np.abs(crop.astype(float) - bgc).sum(2)
        gm = np.full((h, w), cv2.GC_PR_BGD, np.uint8)
        gm[diff > 38] = cv2.GC_PR_FGD
        gm[diff > 90] = cv2.GC_FGD
        e = int(m * k * .6)
        gm[:e] = gm[-e:] = cv2.GC_BGD; gm[:, :e] = gm[:, -e:] = cv2.GC_BGD
        cv2.grabCut(cv2.cvtColor(crop, cv2.COLOR_RGB2BGR), gm, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK)
        fg = np.where((gm == 1) | (gm == 3), 255, 0).astype(np.uint8)
        fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        cs, _ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        fg = np.zeros_like(fg); cv2.drawContours(fg, [max(cs, key=cv2.contourArea)], -1, 255, -1)
        fg = cv2.erode(fg, np.ones((3, 3), np.uint8))
        a = cv2.GaussianBlur(fg, (0, 0), 1.0)
        ys, xs = np.where(fg > 0)
        rgba = np.dstack([crop, a])[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        im = Image.fromarray(rgba); im.thumbnail((760, 400), Image.LANCZOS)
        i += 1; im.save(f'{out}/plank-{i}.webp', quality=88)
print('ok', i)
