"""Recorta los trinkets de la hoja sobre verde croma (tools/trinkets-green-gemini-original.jpeg)
-> frontend/public/trinkets/NAME.webp (RGBA). Orden: 3 filas x 6."""
import os, sys
import numpy as np, cv2
from scipy import ndimage as ndi
from PIL import Image

SRC = 'tools/trinkets-green-gemini-original.jpeg'
OUT = 'frontend/public/trinkets'
NAMES = ['crucifix', 'rosary', 'rib', 'vertebra', 'birdskull', 'jaw',
         'nail', 'key', 'horseshoe', 'heart', 'leg', 'feather',
         'spur', 'rose', 'watch', 'vial', 'coins', 'locket']
img = cv2.imread(SRC); H, W = img.shape[:2]
rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB).astype(np.float32)
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
green = g - np.maximum(r, b)          # >0 = verde
# alpha suave: verde fuerte = fondo (0), sin verde = objeto (1)
alpha = np.clip(1 - (green - 25) / 60.0, 0, 1)
hard = alpha > 0.5
hard = ndi.binary_opening(hard, iterations=2)
lbl, n = ndi.label(ndi.binary_closing(hard, iterations=4))
objs = ndi.find_objects(lbl)
items = []
for i, sl in enumerate(objs, 1):
    area = (lbl[sl] == i).sum()
    if area < 3000: continue
    items.append(((sl[0].start + sl[0].stop) / 2, (sl[1].start + sl[1].stop) / 2, i, sl))
print('componentes', len(items))
items.sort(key=lambda t: t[0])
# separar en 3 filas por saltos de y y ordenar por x
ys = np.array([t[0] for t in items])
cuts = np.argsort(np.diff(ys))[-2:]; cuts.sort()
rows = [items[:cuts[0] + 1], items[cuts[0] + 1:cuts[1] + 1], items[cuts[1] + 1:]]
print([len(x) for x in rows])
if [len(x) for x in rows] != [6, 6, 6]:
    cv2.imwrite('tools/_trinkets_debug.png', (hard * 255).astype(np.uint8)); sys.exit('no son 6+6+6')
os.makedirs(OUT, exist_ok=True)
k = 0
for row in rows:
    for cy, cx, i, sl in sorted(row, key=lambda t: t[1]):
        pad = 10
        ya, yb = max(sl[0].start - pad, 0), min(sl[0].stop + pad, H)
        xa, xb = max(sl[1].start - pad, 0), min(sl[1].stop + pad, W)
        own = ndi.binary_dilation(lbl[ya:yb, xa:xb] == i, iterations=6)  # solo este objeto
        a = alpha[ya:yb, xa:xb] * own
        a = cv2.GaussianBlur(a, (0, 0), 0.8)
        c = rgb[ya:yb, xa:xb].copy()
        # quitar el verde que se cuela en los bordes
        spill = np.clip(c[..., 1] - np.maximum(c[..., 0], c[..., 2]), 0, None)
        c[..., 1] -= spill
        out = np.dstack([np.clip(c, 0, 255), a * 255]).astype(np.uint8)
        im = Image.fromarray(out, 'RGBA'); im.thumbnail((640, 640), Image.LANCZOS)
        im.save(f'{OUT}/{NAMES[k]}.webp', quality=92)
        k += 1
print('guardados', k)
