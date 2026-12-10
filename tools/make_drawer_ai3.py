"""Genera frontend/public/drawer.webp a partir del cajon que Ann creo con Gemini (tools/drawer-gemini-3-original.jpeg, 2048x2048,
vista cenital, tirador arriba, fondo blanco liso, nogal como el del armario). Se quita el fondo blanco (incluido el hueco del asa)
y se gira 180 grados (tirador abajo; la web lo gira despues 90 a la izquierda). Imprime las medidas del suelo para el CSS.
Uso: python tools/make_drawer_ai3.py tools/drawer-gemini-3-original.jpeg frontend/public/drawer.webp"""
import sys, cv2, numpy as np
from PIL import Image
src, out = sys.argv[1:3]
img = cv2.cvtColor(cv2.imread(src), cv2.COLOR_BGR2RGB)
hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
white = ((hsv[..., 1] < 45) & (hsv[..., 2] > 205)).astype(np.uint8)
n, lab, st, _ = cv2.connectedComponentsWithStats(white, connectivity=4)
bg = np.zeros(white.shape, np.uint8)
for i in range(1, n):
    x, y, w, h, a = st[i]
    if x == 0 or y == 0 or x + w >= white.shape[1] or y + h >= white.shape[0] or a > 1500:
        bg[lab == i] = 255
fg = cv2.erode(255 - bg, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3)))
n, lab, st, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
fg = np.where(lab == 1 + np.argmax(st[1:, cv2.CC_STAT_AREA]), 255, 0).astype(np.uint8)
alpha = cv2.GaussianBlur(fg, (0, 0), 1.0)
OX, OY, OX1, OY1 = 100, 252, 1947, 1778
rgba = np.dstack([img, alpha])[OY:OY1, OX:OX1]
W, H = OX1 - OX, OY1 - OY
rgba = cv2.rotate(rgba, cv2.ROTATE_180)
Image.fromarray(rgba).resize((1200, round(1200 * H / W)), Image.LANCZOS).save(out, quality=88)
# suelo (en pixeles del original): x0,y0,x1,y1
fx0, fy0, fx1, fy1 = 290, 525, 1760, 1600
print('visual aspect (w/h) =', round(H / W, 4), ' half-height ratio =', round(W / H / 2, 4))
print('rotated floor %: left', round((H - (fy1 - OY)) / H * 100, 2), 'top', round((fx0 - OX) / W * 100, 2), 'w', round((fy1 - fy0) / H * 100, 2), 'h', round((fx1 - fx0) / W * 100, 2))
print('mobile floor %: left', round((W - (fx1 - OX)) / W * 100, 2), 'top', round((H - (fy1 - OY)) / H * 100, 2), 'w', round((fx1 - fx0) / W * 100, 2), 'h', round((fy1 - fy0) / H * 100, 2), ' img aspect w/h', round(W / H, 4))
