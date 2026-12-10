"""Genera frontend/public/wardrobe-doors.webp y wardrobe-frame.webp a partir de la foto
"Kleiderschrank Oberjettingen.jpg" (Wikimedia Commons, dominio publico), descargada a 1920 px.
- doors: las dos hojas de la puerta (cuadrado 1005x1005)
- frame: el borde del armario alrededor de las puertas (hueco transparente), que se queda fijo
Uso: python tools/make_wardrobe.py ober_big.jpg frontend/public"""
import sys
from PIL import Image, ImageEnhance

src, out = sys.argv[1:3]
im = Image.open(src).convert('RGB')

def tone(i):  # un poco mas apagado, mas de armario antiguo
    i = ImageEnhance.Color(i).enhance(0.8)
    return ImageEnhance.Brightness(i).enhance(0.94)

DX0, DX1, DY0, DY1 = 445, 1450, 290, 1295  # zona de las puertas
SIDE, TOP, BOT = 55, 40, 40
doors = tone(im.crop((DX0, DY0, DX1, DY1)))
doors.save(f'{out}/wardrobe-doors.webp', quality=84)

W = (DX1 - DX0) + 2 * SIDE
H = (DY1 - DY0) + TOP + BOT
frame = Image.new('RGBA', (W, H), (0, 0, 0, 0))
frame.paste(tone(im.crop((DX0 - SIDE, 250, DX1 + SIDE, 250 + TOP))), (0, 0))                              # cornisa
frame.paste(tone(im.crop((DX0 - SIDE, DY0, DX0, DY1))), (0, TOP))                                          # poste izquierdo
frame.paste(tone(im.crop((DX1, DY0, DX1 + SIDE, DY1))), (W - SIDE, TOP))                                   # poste derecho
frame.paste(tone(im.crop((DX0 - SIDE, 1620, DX1 + SIDE, 1620 + BOT))), (0, H - BOT))                       # zocalo
frame.save(f'{out}/wardrobe-frame.webp', quality=86)
print('frame', frame.size, 'hole %', round(SIDE / W * 100, 2), round(TOP / H * 100, 2), round((DX1 - DX0) / W * 100, 2), round((DY1 - DY0) / H * 100, 2))
