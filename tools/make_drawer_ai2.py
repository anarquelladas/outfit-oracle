"""Genera frontend/public/drawer.webp a partir del cajon que Ann creo con Gemini (mitad derecha de
Gemini_Generated_Image_euuf*.jpeg, 2688x1512: madera oscura como la del armario, suelo ya forrado con el dibujo de lirios).
Se recorta de la pared (rectangulo + tirador con GrabCut) y se gira 180 grados (frente abajo; la web lo gira despues 90 a la izquierda).
Uso: python tools/make_drawer_ai2.py tools/drawer-gemini-2-original.jpeg frontend/public/drawer.webp"""
import sys, cv2, numpy as np
from PIL import Image, ImageFile
ImageFile.LOAD_TRUNCATED_IMAGES = True
src, out = sys.argv[1:3]
img = cv2.cvtColor(cv2.imread(src), cv2.COLOR_BGR2RGB)
H, W = img.shape[:2]
OUT = (1417, 324, 2612, 1257)     # contorno exterior (x0, y0, x1, y1)
HB = (1850, 255, 2180, 336)       # caja del tirador
alpha = np.zeros((H, W), np.uint8); alpha[OUT[1]:OUT[3], OUT[0]:OUT[2]] = 255
# tirador: GrabCut sobre la caja del tirador y despues se quita el gris de la pared que queda dentro del asa
x0, y0, x1, y1 = HB
gm = np.full((H, W), cv2.GC_BGD, np.uint8)
gm[y0:y1, x0:x1] = cv2.GC_PR_BGD
gm[y0 + 14:y1 - 2, x0 + 40:x1 - 40] = cv2.GC_PR_FGD
cv2.grabCut(cv2.cvtColor(img, cv2.COLOR_RGB2BGR), gm, None, np.zeros((1, 65)), np.zeros((1, 65)), 8, cv2.GC_INIT_WITH_MASK)
handle = np.where((gm == 1) | (gm == 3), 255, 0).astype(np.uint8)
handle[:y0] = 0; handle[y1:] = 0; handle[:, :x0] = 0; handle[:, x1:] = 0
handle = cv2.morphologyEx(handle, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
handle0 = handle.copy()
hsv = cv2.cvtColor(img, cv2.COLOR_RGB2HSV)
wall = ((hsv[..., 1] < 70) & (hsv[..., 2] > 95)).astype(np.uint8)
wall[:y0] = 0; wall[y1 + 20:] = 0; wall[:, :x0 - 20] = 0; wall[:, x1 + 20:] = 0
n, lab, st, _ = cv2.connectedComponentsWithStats(wall, connectivity=8)
for i in range(1, n):
    if st[i, cv2.CC_STAT_AREA] > 1500:
        handle[lab == i] = 0
handle[:301, 1993:2037] = handle0[:301, 1993:2037]  # el bulbo central no se toca (sus brillos parecen pared); por debajo de la fila 301 empieza el hueco del asa
handle[303:321, 2077:2097] = 0  # mota de pared
n2, lab2, st2, _ = cv2.connectedComponentsWithStats(handle, connectivity=8)
for i in range(1, n2):
    if st2[i, cv2.CC_STAT_AREA] < 1500:
        handle[lab2 == i] = 0
alpha = np.maximum(alpha, handle)
alpha = cv2.GaussianBlur(alpha, (0, 0), 1.3)
rgba = np.dstack([img, alpha])[255:1275, 1395:2634]
rgba = cv2.rotate(rgba, cv2.ROTATE_180)
Image.fromarray(rgba).resize((1200, round(1200 * rgba.shape[0] / rgba.shape[1])), Image.LANCZOS).save(out, quality=88)
print(rgba.shape)
