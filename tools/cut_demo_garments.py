"""Lamina de ropa southern gothic (Gemini, fondo verde croma, 3 filas x 4 columnas) -> backend/demo_garments/*.webp"""
import numpy as np, cv2
from scipy import ndimage as ndi
from PIL import Image
NAMES = [
    ('dress-20', 'dress', 'black', 'black lace mourning dress'), ('dress-21', 'dress', 'burgundy', 'burgundy velvet corset dress'),
    ('top-22', 'top', 'cream', 'high-collar ruffled blouse'), ('top-23', 'top', 'green', 'dark green brocade waistcoat'),
    ('bottom-24', 'bottom', 'black', 'black velvet flounced skirt'), ('bottom-25', 'bottom', 'taupe', 'weathered tiered prairie skirt'),
    ('outerwear-26', 'outerwear', 'black', 'long black leather duster'), ('outerwear-27', 'outerwear', 'black', 'black lace shawl'),
    ('accessory-28', 'accessory', 'black', 'wide-brim felt hat'), ('accessory-29', 'accessory', 'black', 'black lace parasol'),
    ('accessory-30', 'accessory', 'black', 'velvet choker with silver cameo'), ('shoes-31', 'shoes', 'brown', 'tall lace-up leather boots'),
]
img = cv2.cvtColor(cv2.imread('tools/demo-garments-gemini-original.jpeg'), cv2.COLOR_BGR2RGB).astype(np.float32)
r, g, b = img[..., 0], img[..., 1], img[..., 2]
green = g - np.maximum(r, b)
alpha = np.clip(1 - (green - 25) / 60.0, 0, 1)
hard = ndi.binary_dilation(alpha > .5, iterations=14)  # une los trozos de una misma prenda (encaje)
lbl, n = ndi.label(hard)
sizes = ndi.sum(hard, lbl, range(1, n + 1))
ids = [i + 1 for i in np.argsort(sizes)[::-1][:12]]
cents = {i: ndi.center_of_mass(hard, lbl, i) for i in ids}
rows = sorted(ids, key=lambda i: cents[i][0]); grid = []
for k in range(3): grid += sorted(rows[k * 4:(k + 1) * 4], key=lambda i: cents[i][1])
img[..., 1] -= np.clip(green, 0, None) * .9  # quita el verde que se cuela
rgb = np.clip(img, 0, 255).astype(np.uint8)
for comp, (name, *_rest) in zip(grid, NAMES):
    m = lbl == comp
    ys, xs = np.where(m); ya, yb, xa, xb = max(ys.min() - 4, 0), ys.max() + 5, max(xs.min() - 4, 0), xs.max() + 5
    a = (alpha * ndi.binary_dilation(m, iterations=3))[ya:yb, xa:xb]
    out = np.dstack([rgb[ya:yb, xa:xb], (a * 255).astype(np.uint8)])
    im = Image.fromarray(out, 'RGBA'); im.thumbnail((800, 800), Image.LANCZOS)
    im.save(f'backend/demo_garments/{name}.webp', quality=88); print(name, im.size)
