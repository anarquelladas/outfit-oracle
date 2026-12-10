"""Lleva las maderas (iconos, botones de tablon, armario y cajon) a un termino medio entre su tono y el de los tablones de fondo
(frontend/public/gothic/planks.webp). T = 0 deja el original, 1 iguala el fondo. Solo toca pixeles opacos, en Lab.
Guarda los originales en tools/originals-wood/ (se parte siempre de ellos). Uso: python tools/tone_match.py [T]  (por defecto 0.5)"""
import cv2, numpy as np, glob, os, shutil, sys
from PIL import Image
T = float(sys.argv[1]) if len(sys.argv) > 1 else .5
ref = cv2.cvtColor(np.array(Image.open('frontend/public/gothic/planks.webp').convert('RGB')), cv2.COLOR_RGB2LAB).astype(float)
rm = ref.reshape(-1, 3).mean(0)
files = sorted(glob.glob('frontend/public/icons/*.webp') + glob.glob('frontend/public/gothic/plank-*.webp') + ['frontend/public/wardrobe-frame.webp', 'frontend/public/wardrobe-doors.webp', 'frontend/public/drawer.webp'])
os.makedirs('tools/originals-wood', exist_ok=True)
for f in files:
    f = f.replace(os.sep, '/')
    orig = 'tools/originals-wood/' + f.replace('frontend/public/', '').replace('/', '_')
    if not os.path.exists(orig): shutil.copy(f, orig)
    im = np.array(Image.open(orig).convert('RGBA'))
    lab = cv2.cvtColor(im[..., :3], cv2.COLOR_RGB2LAB).astype(float)
    mu = lab[im[..., 3] > 128].mean(0)
    target = mu + T * (rm - mu)
    lift = 6 * T if '/icons/' in f else 0   # los iconos algo mas claros para que se lean los simbolos
    new = lab.copy()
    new[..., 0] = lab[..., 0] - mu[0] + target[0] + lift
    for c in (1, 2):
        new[..., c] = (lab[..., c] - mu[c]) * (1 - .55 * T) + target[c]
    rgb = cv2.cvtColor(np.clip(new, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB)
    Image.fromarray(np.dstack([rgb, im[..., 3]])).save(f, quality=90)
print('ok', len(files), 'T =', T)
