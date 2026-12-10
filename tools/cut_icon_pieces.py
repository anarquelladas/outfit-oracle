"""Corta los 12 iconos de madera con la silueta del simbolo (Gemini, de Ann; 2048x2048, cuadricula 4x3) y fondo transparente.
La madera es marron (croma Lab alto) y el fondo y las sombras son grises neutros, asi que se separa por croma.
Uso: python tools/cut_icon_pieces.py tools/icons-shapes-gemini-original.jpeg frontend/public/icons"""
import sys, cv2, numpy as np
from PIL import Image
src, out = sys.argv[1:3]
img = cv2.cvtColor(cv2.imread(src), cv2.COLOR_BGR2RGB)
lab = cv2.cvtColor(img, cv2.COLOR_RGB2LAB).astype(float)
chroma = np.hypot(lab[..., 1] - 128, lab[..., 2] - 128)
k = 2048 / 1400
cols = [(55, 375), (395, 685), (715, 1015), (1030, 1345)]
rows = [(130, 450), (510, 880), (920, 1310)]
names = ['drawer', 'expand', 'background', 'oracle', 'save', 'front', 'forward', 'back', 'toback', 'flip', 'remove', 'tap']
i = 0
for (y0, y1) in rows:
    for (x0, x1) in cols:
        Y0, Y1, X0, X1 = int(y0 * k), int(y1 * k), int(x0 * k), int(x1 * k)
        c = chroma[Y0:Y1, X0:X1]
        m = (c > 5.5).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
        m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
        n, lab_, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
        keep = np.zeros_like(m); big = st[1:, 4].max()
        for j in range(1, n):
            if st[j, 4] > big * .004: keep[lab_ == j] = 1
        a = cv2.GaussianBlur(cv2.erode(keep, np.ones((3, 3), np.uint8)) * 255, (0, 0), 1.0)
        rgba = np.dstack([img[Y0:Y1, X0:X1], a])
        ys, xs = np.where(keep > 0)
        rgba = rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        im = Image.fromarray(rgba); im.thumbnail((256, 256), Image.LANCZOS)
        im.save(f'{out}/{names[i]}.webp', quality=90); i += 1
print('ok', i)
