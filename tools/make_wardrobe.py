"""Genera frontend/public/wardrobe-doors.webp y wardrobe-frame.webp a partir de una foto de Wikimedia Commons
(dominio publico): "Kleiderschrank Oberjettingen.jpg" (descargada a 1920 px) o "Linzer Reiterkasten 1793 OeMV.jpg" (2000 px).
- doors: las dos hojas de la puerta (cuadrado 1005x1005)
- frame: el borde del armario alrededor de las puertas (hueco transparente), que se queda fijo
Uso: python tools/make_wardrobe.py ober_big.jpg frontend/public [oberjettingen|linz]"""
import sys
from PIL import Image, ImageEnhance

src, out = sys.argv[1:3]
kind = sys.argv[3] if len(sys.argv) > 3 else 'oberjettingen'
im = Image.open(src).convert('RGB')

# zona de las puertas (cuadrada), grosor del borde y filas de cornisa / zocalo, segun la foto
PRESETS = {
    'oberjettingen': dict(box=(445, 1450, 290, 1295), side=55, top=40, bot=40, top_y=250, bot_y=1620, sat=0.8, bri=0.94),
    'linz': dict(box=(340, 1655, 400, 1715), side=70, top=60, bot=60, top_y=340, bot_y=2040, sat=0.95, bri=0.92),
}
P = PRESETS[kind]

def tone(i):  # un poco mas apagado, mas de armario antiguo
    i = ImageEnhance.Color(i).enhance(P['sat'])
    return ImageEnhance.Brightness(i).enhance(P['bri'])

DX0, DX1, DY0, DY1 = P['box']
SIDE, TOP, BOT = P['side'], P['top'], P['bot']
doors = tone(im.crop((DX0, DY0, DX1, DY1)))
doors.save(f'{out}/wardrobe-doors.webp', quality=84)

W = (DX1 - DX0) + 2 * SIDE
H = (DY1 - DY0) + TOP + BOT
frame = Image.new('RGBA', (W, H), (0, 0, 0, 0))
frame.paste(tone(im.crop((DX0 - SIDE, P['top_y'], DX1 + SIDE, P['top_y'] + TOP))), (0, 0))                              # cornisa
frame.paste(tone(im.crop((DX0 - SIDE, DY0, DX0, DY1))), (0, TOP))                                          # poste izquierdo
frame.paste(tone(im.crop((DX1, DY0, DX1 + SIDE, DY1))), (W - SIDE, TOP))                                   # poste derecho
frame.paste(tone(im.crop((DX0 - SIDE, P['bot_y'], DX1 + SIDE, P['bot_y'] + BOT))), (0, H - BOT))                       # zocalo
frame.save(f'{out}/wardrobe-frame.webp', quality=86)
print('frame', frame.size, 'hole %', round(SIDE / W * 100, 2), round(TOP / H * 100, 2), round((DX1 - DX0) / W * 100, 2), round((DY1 - DY0) / H * 100, 2))
