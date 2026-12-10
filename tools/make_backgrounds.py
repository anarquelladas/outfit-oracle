"""Fondos del Studio (Gemini, tools/backgrounds/*.jpeg) -> frontend/public/backgrounds/*.webp, recorte centrado a 720:1002."""
import glob, os
from PIL import Image
R = 720 / 1002
for f in glob.glob('tools/backgrounds/*.jpeg'):
    im = Image.open(f).convert('RGB'); w, h = im.size
    if w / h > R: nw = int(h * R); im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else: nh = int(w / R); im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    im = im.resize((900, 1253), Image.LANCZOS)
    out = 'frontend/public/backgrounds/' + os.path.basename(f).replace('.jpeg', '.webp')
    im.save(out, quality=78); print(out, os.path.getsize(out) // 1024, 'KB')
