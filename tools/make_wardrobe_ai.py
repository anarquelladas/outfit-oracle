"""Genera wardrobe-frame.webp (armario recortado del fondo, con el hueco de las puertas transparente) y wardrobe-doors.webp
(las puertas) a partir de una imagen creada por Ann con Gemini (Gemini_Generated_Image_*.png, 2048x2048, armario con frontispicio).
Los numeros son pixeles de la imagen original; POLY es el contorno exacto de la abertura (capiteles y plintos recortan las esquinas).
Uso: python tools/make_wardrobe_ai.py Gemini_Generated_Image.png frontend/public"""
import sys, numpy as np, cv2
from PIL import Image
src, out = sys.argv[1:3]
BOX = (230, 60, 1820, 2000)
POLY = [(572, 493), (572, 538), (560, 545), (541, 552), (537, 575), (537, 1760), (548, 1772), (570, 1792), (577, 1810), (577, 1833),
        (1465, 1833), (1465, 1790), (1485, 1775), (1500, 1762), (1500, 575), (1490, 545), (1470, 525), (1467, 493)]
im = Image.open(src).convert('RGB')
crop = np.array(im.crop(BOX))
k = 900 / max(crop.shape[:2]); small = cv2.resize(crop, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
h, w = small.shape[:2]; m = int(min(h, w) * 0.02); mask = np.zeros((h, w), np.uint8)
cv2.grabCut(small, mask, (m, m, w - 2 * m, h - 2 * m), np.zeros((1, 65)), np.zeros((1, 65)), 8, cv2.GC_INIT_WITH_RECT)
fg = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
cs, _ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
fg = np.zeros_like(fg); cv2.drawContours(fg, [max(cs, key=cv2.contourArea)], -1, 255, -1)
fg = cv2.erode(fg, np.ones((3, 3), np.uint8))
alpha = cv2.resize(cv2.GaussianBlur(fg, (5, 5), 0), (crop.shape[1], crop.shape[0]), interpolation=cv2.INTER_LINEAR)
xs = [p[0] for p in POLY]; ys = [p[1] for p in POLY]
hx, hy, hw, hh = min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys)
im.crop((hx, hy, hx + hw, hy + hh)).save(f'{out}/wardrobe-doors.webp', quality=88)
cv2.fillPoly(alpha, [np.array([(x - BOX[0], y - BOX[1]) for x, y in POLY], np.int32)], 0)
frame = im.crop(BOX).convert('RGBA'); frame.putalpha(Image.fromarray(alpha))
r = 1500 / frame.height; frame = frame.resize((round(frame.width * r), 1500), Image.LANCZOS); frame.save(f'{out}/wardrobe-frame.webp', quality=88)
W, H = BOX[2] - BOX[0], BOX[3] - BOX[1]
side = min(hw, hh)  # lienzo cuadrado: cabe entero en la abertura, centrado
sx, sy = hx + (hw - side) / 2, hy + (hh - side) / 2
print('frame', frame.size, 'aspect', round(W / H, 4))
print('hole % l,t,w,h', *[round(v, 2) for v in ((hx - BOX[0]) / W * 100, (hy - BOX[1]) / H * 100, hw / W * 100, hh / H * 100)])
print('slot % l,t,w,h', *[round(v, 2) for v in ((sx - BOX[0]) / W * 100, (sy - BOX[1]) / H * 100, side / W * 100, side / H * 100)])
