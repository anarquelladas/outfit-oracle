"""Cartel de madera (Gemini, fondo verde croma) -> frontend/public/gothic/sign.webp, tono medio de las maderas."""
import numpy as np, cv2
from scipy import ndimage as ndi
from PIL import Image
img = cv2.cvtColor(cv2.imread('tools/sign-gemini-original.jpeg'), cv2.COLOR_BGR2RGB).astype(np.float32)
r, g, b = img[..., 0], img[..., 1], img[..., 2]
alpha = np.clip(1 - ((g - np.maximum(r, b)) - 25) / 60.0, 0, 1)
hard = ndi.binary_opening(alpha > .5, iterations=2)
lbl, n = ndi.label(hard); sizes = ndi.sum(hard, lbl, range(1, n + 1)); keep = lbl == (1 + int(np.argmax(sizes)))
keep = ndi.binary_fill_holes(keep)
a = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), 1.0) * alpha.clip(0.0, 1.0).max()
spill = np.clip(g - np.maximum(r, b), 0, None); img[..., 1] -= spill
lab = cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
lab += np.array([52.0, 128.8, 135.4]) - lab[keep].mean(0)
rgb = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB)
ys, xs = np.where(keep); ya, yb, xa, xb = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
out = np.dstack([rgb, (a * 255).astype(np.uint8)])[ya:yb, xa:xb]
im = Image.fromarray(out, 'RGBA'); im.thumbnail((1000, 1300), Image.LANCZOS)
im.save('frontend/public/gothic/sign.webp', quality=90); print(im.size)
