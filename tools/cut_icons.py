"""Corta la hoja de 12 placas de madera (creada por Ann con Gemini, 2048x2048, cuadricula 4x3) en iconos sueltos con fondo transparente.
Uso: python tools/cut_icons.py tools/icons-gemini-original.jpeg frontend/public/icons"""
import sys, cv2, numpy as np
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True
src, out = sys.argv[1:3]
img = cv2.cvtColor(cv2.imread(src), cv2.COLOR_BGR2RGB)
k = 2048 / 1400
cols = [(75, 362), (398, 683), (722, 1008), (1040, 1330)]
rows = [(183, 500), (545, 862), (905, 1225)]
names = ['drawer', 'expand', 'background', 'oracle', 'save', 'front', 'forward', 'back', 'toback', 'flip', 'remove', 'tap']
i = 0
for (y0, y1) in rows:
    for (x0, x1) in cols:
        m = 26
        X0, X1, Y0, Y1 = [int(v * k) for v in (x0 - m, x1 + m, y0 - m, y1 + m)]
        crop = img[Y0:Y1, X0:X1].copy()
        h, w = crop.shape[:2]
        gm = np.full((h, w), cv2.GC_PR_BGD, np.uint8)
        mm = int(m * k * .55)
        gm[:mm] = gm[-mm:] = cv2.GC_BGD; gm[:, :mm] = gm[:, -mm:] = cv2.GC_BGD
        c = int(m * k * 1.5)
        gm[c:h - c, c:w - c] = cv2.GC_PR_FGD
        cv2.grabCut(cv2.cvtColor(crop, cv2.COLOR_RGB2BGR), gm, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK)
        fg = np.where((gm == 1) | (gm == 3), 255, 0).astype(np.uint8)
        fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
        cs, _ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        fg = np.zeros_like(fg); cv2.drawContours(fg, [max(cs, key=cv2.contourArea)], -1, 255, -1)
        fg = cv2.erode(fg, np.ones((3, 3), np.uint8))
        a = cv2.GaussianBlur(fg, (0, 0), 1.2)
        ys, xs = np.where(fg > 0)
        rgba = np.dstack([crop, a])[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        im = Image.fromarray(rgba)
        im.thumbnail((256, 256), Image.LANCZOS)
        im.save(f'{out}/{names[i]}.webp', quality=88)
        i += 1
print('ok', i)
