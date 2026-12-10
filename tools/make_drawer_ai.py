"""Genera frontend/public/drawer.webp a partir de una imagen de cajon visto desde arriba creada por Ann con Gemini
(Gemini_Generated_Image_*.jpeg, 2048x2048; tirador arriba). Se recorta del tablero, se gira 180 grados (frente abajo; la web lo gira
despues 90 grados a la izquierda) y el suelo se forra con papel pintado (lining.webp, Rijksmuseum BK-2001-21, CC0), manchado.
Uso: python tools/make_drawer_ai.py Gemini_Generated_Image.jpeg tools/lining.webp frontend/public/drawer.webp"""
import sys, cv2, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
src, lining_path, out_path = sys.argv[1:4]
rng = np.random.default_rng(7)
img = cv2.cvtColor(cv2.imread(src), cv2.COLOR_BGR2RGB)
H, W = img.shape[:2]
FL = (284, 528, 1766, 1606)           # suelo (x0, y0, x1, y1)
OUT = (111, 345, 1936, 1767)          # contorno exterior del cajon
HB = (770, 250, 1285, 362)            # caja del tirador
# 1) suelo forrado con papel
paper = Image.open(lining_path).convert('RGB')
tile = paper.resize((640, int(640 * paper.size[1] / paper.size[0])))
big = Image.new('RGB', (W, H))
for y in range(0, H, tile.size[1]):
    for x in range(0, W, tile.size[0]):
        big.paste(tile, (x, y))
big = np.array(big).astype(np.float32)
mask = np.zeros((H, W), np.float32); mask[FL[1]:FL[3], FL[0]:FL[2]] = 1
mask = gaussian_filter(mask, 3)[..., None]
luma = img.mean(axis=2, keepdims=True).astype(np.float32)
shade = np.clip(luma / luma[FL[1] + 40:FL[3] - 40, FL[0] + 40:FL[2] - 40].mean(), .7, 1.2)
shade = gaussian_filter(shade[..., 0], 2)[..., None]
paper_shaded = np.clip(big * shade * 1.1, 0, 255)
a = 0.62 * mask
mixed = img.astype(np.float32) * (1 - a) + paper_shaded * a
# manchas de humedad y oscurecido hacia las esquinas
n1 = gaussian_filter(rng.random((H, W)), 80); n1 = (n1 - n1.min()) / np.ptp(n1)
n2 = gaussian_filter(rng.random((H, W)), 12); n2 = (n2 - n2.min()) / np.ptp(n2)
stain = np.clip((n1 - .5) * 2.0, 0, 1) * .38 + np.clip((n2 - .68) * 3.0, 0, 1) * .18
yy, xx = np.mgrid[0:H, 0:W]
cx, cy = (FL[0] + FL[2]) / 2, (FL[1] + FL[3]) / 2
vig = np.clip(np.hypot((xx - cx) / 900, (yy - cy) / 650) - .5, 0, 1) * .45
dark = np.clip(stain + vig, 0, .85)[..., None] * mask
mixed = mixed * (1 - dark) + mixed * np.array([.62, .46, .30]) * dark
mixed = np.clip(mixed, 0, 255).astype(np.uint8)
# 2) recorte: rectangulo del cajon + tirador (GrabCut)
alpha = np.zeros((H, W), np.uint8); alpha[OUT[1]:OUT[3], OUT[0]:OUT[2]] = 255
gm = np.zeros((H, W), np.uint8)
x0, y0, x1, y1 = HB
gm[y0:y1, x0:x1] = cv2.GC_PR_BGD
gm[y0 + 22:y1 - 4, x0 + 50:x1 - 50] = cv2.GC_PR_FGD
gm[OUT[1] - 6:OUT[1] + 2, x0 - 10:x1 + 10] = cv2.GC_BGD  # tablero justo encima del borde = fondo, salvo el tirador
bgd = np.zeros((1, 65)); fgd = np.zeros((1, 65))
cv2.grabCut(cv2.cvtColor(img, cv2.COLOR_RGB2BGR), gm, None, bgd, fgd, 8, cv2.GC_INIT_WITH_MASK)
handle = np.where((gm == 1) | (gm == 3), 255, 0).astype(np.uint8)
handle[:y0] = 0; handle[y1:] = 0; handle[:, :x0] = 0; handle[:, x1:] = 0
handle = cv2.morphologyEx(handle, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
alpha = np.maximum(alpha, handle)
alpha = cv2.GaussianBlur(alpha, (0, 0), 1.3)
rgba = np.dstack([mixed, alpha])
crop = rgba[240:1780, 100:1950]
crop = cv2.rotate(crop, cv2.ROTATE_180)
Image.fromarray(crop).resize((1200, round(1200 * crop.shape[0] / crop.shape[1])), Image.LANCZOS).save(out_path, quality=88)
print(crop.shape)
