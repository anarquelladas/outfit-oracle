"""Genera frontend/public/drawer.webp: foto real de un cajon antiguo (Australian Museum, CC BY 4.0,
Wikimedia Commons "Drawer (AM 648112).jpg", descargada a 1920 px) con el fondo recortado, la etiqueta
retocada y el suelo forrado con papel pintado (lining.webp) a media opacidad, manchado para que parezca antiguo.
Uso: python tools/make_drawer.py drawer_am_big.jpg tools/lining.webp frontend/public/drawer.webp"""
import sys
import cv2
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

src, lining_path, out_path = sys.argv[1:4]
rng = np.random.default_rng(7)
img = cv2.cvtColor(cv2.imread(src), cv2.COLOR_BGR2RGB)
H, W = img.shape[:2]

# 1) retoque: etiqueta roja y cordel blanco
roi = np.zeros((H, W), np.uint8)
r = img[..., 0].astype(int); g = img[..., 1].astype(int); b = img[..., 2].astype(int)
red = (r > 170) & (g < 90) & (b < 90)
red[:600] = False; red[760:] = False
roi[red] = 255
white = (r > 150) & (g > 150) & (b > 140)
box = np.zeros((H, W), bool); box[715:915, 1370:1500] = True
roi[white & box] = 255
gray = img.mean(axis=2)
str_box = np.zeros((H, W), bool); str_box[725:885, 1385:1490] = True
roi[(gray > 112) & str_box] = 255
roi = cv2.dilate(roi, np.ones((21, 21), np.uint8))
img = cv2.inpaint(img, roi, 7, cv2.INPAINT_TELEA)
# el cordel tapaba el segundo tirador: se sustituye por una copia del primero (ambos son iguales)
patch = img[830:942, 452:618].copy()
pm = 255 * np.ones(patch.shape[:2], np.uint8)
img = cv2.seamlessClone(patch, img, pm, (1378, 886), cv2.NORMAL_CLONE)

# 2) suelo forrado con papel pintado (perspectiva), a media opacidad y manchado
floor = np.array([(380, 205), (1500, 205), (1700, 750), (200, 750)], np.float32)
paper = Image.open(lining_path).convert('RGB')
tile = paper.resize((640, int(640 * paper.size[1] / paper.size[0])))
big = Image.new('RGB', (1400, 760))
for y in range(0, 760, tile.size[1]):
    for x in range(0, 1400, tile.size[0]):
        big.paste(tile, (x, y))
big = np.array(big)
srcq = np.array([(0, 0), (1400, 0), (1400, 760), (0, 760)], np.float32)
M = cv2.getPerspectiveTransform(srcq, floor)
warped = cv2.warpPerspective(big, M, (W, H), flags=cv2.INTER_AREA)
mask = np.zeros((H, W), np.float32)
cv2.fillConvexPoly(mask, floor.astype(np.int32), 1.0)
mask = gaussian_filter(mask, 2.5)[..., None]

luma = img.mean(axis=2, keepdims=True)
shade = np.clip(luma / luma[mask[..., 0] > .9].mean(), .75, 1.15)
paper_shaded = np.clip(warped * shade * 1.12, 0, 255)
a = 0.55 * mask  # opacidad del papel
mixed = img * (1 - a) + paper_shaded * a

# manchas: humedad, foxing y oscurecido hacia las esquinas
n1 = gaussian_filter(rng.random((H, W)), 60); n1 = (n1 - n1.min()) / (np.ptp(n1))
n2 = gaussian_filter(rng.random((H, W)), 9); n2 = (n2 - n2.min()) / (np.ptp(n2))
stain = np.clip((n1 - .5) * 2.0, 0, 1) * .38 + np.clip((n2 - .68) * 3.0, 0, 1) * .18
yy, xx = np.mgrid[0:H, 0:W]
cx, cy = (floor[:, 0].mean(), floor[:, 1].mean())
vig = np.clip(np.hypot((xx - cx) / 800, (yy - cy) / 380) - .55, 0, 1) * .4
spots = (rng.random((H, W)) > .99985).astype(np.float32)
spots = gaussian_filter(spots, 5) * 160
tint = np.array([.62, .46, .30])  # marron de humedad
dark = np.clip(stain + vig, 0, .85)[..., None] * mask
mixed = mixed * (1 - dark) + mixed * tint * dark
mixed = mixed * (1 - np.clip(spots, 0, .25)[..., None] * mask)

# 3) recorte del cajon (sin fondo) con borde suave
poly = np.array([(318, 66), (1562, 58), (1888, 772), (1876, 948), (110, 958), (46, 792), (128, 520)], np.int32)
alpha = np.zeros((H, W), np.float32); cv2.fillPoly(alpha, [poly], 1.0)
alpha = gaussian_filter(alpha, 1.2)
# la espuma blanca del museo en el borde (a la derecha de los pomos y abajo) se quita: pixeles claros y poco saturados pegados al contorno
hsv = cv2.cvtColor(np.clip(mixed, 0, 255).astype(np.uint8), cv2.COLOR_RGB2HSV)
foam = ((hsv[..., 2] > 135) & (hsv[..., 1] < 75)).astype(np.uint8)
inner = np.zeros((H, W), np.uint8); cv2.fillPoly(inner, [poly], 1); inner = cv2.erode(inner, np.ones((31, 31), np.uint8))
n, lab, stats, _ = cv2.connectedComponentsWithStats(foam, connectivity=8)
keep = np.zeros((H, W), np.uint8)
for i in range(1, n):  # solo las manchas grandes que tocan el borde del recorte (la espuma), no los brillos de los pomos
    comp = lab == i
    if stats[i, cv2.CC_STAT_AREA] > 700 and (comp & (inner == 0)).any():
        keep[comp] = 1
foam = cv2.dilate(keep, np.ones((7, 7), np.uint8))
alpha = alpha * (1 - np.clip(gaussian_filter(foam.astype(np.float32), 1.0), 0, 1))
# el halo verde del lado izquierdo es del recorte original: se apaga
m = np.clip(mixed, 0, 255)
green = (m[..., 1] > m[..., 0] + 12) & (m[..., 1] > m[..., 2] + 12)
m[..., 1] = np.where(green, (m[..., 0] + m[..., 2]) / 2, m[..., 1])
mixed = m
out = np.dstack([np.clip(mixed, 0, 255).astype(np.uint8), (alpha * 255).astype(np.uint8)])
x0, y0, x1, y1 = poly[:, 0].min() - 4, poly[:, 1].min() - 4, poly[:, 0].max() + 4, poly[:, 1].max() + 4
out = out[y0:y1, x0:x1]
im = Image.fromarray(out, 'RGBA')
im = im.resize((1200, int(1200 * im.size[1] / im.size[0])), Image.LANCZOS)
im.save(out_path, quality=84)
print('drawer', im.size, 'crop', (x0, y0, x1, y1))
