"""Genera frontend/public/wardrobe-doors.webp y wardrobe-frame.webp a partir de una foto de Wikimedia Commons
(dominio publico): "Kleiderschrank Oberjettingen.jpg" (descargada a 1920 px) o "Linzer Reiterkasten 1793 OeMV.jpg" (2000 px).
- doors: las dos hojas de la puerta (cuadrado 1005x1005)
- frame: el borde del armario alrededor de las puertas (hueco transparente), que se queda fijo
Uso: python tools/make_wardrobe.py ober_big.jpg frontend/public [oberjettingen|linz|catalan]  (catalan: la foto 'Armari de les 5 claus.jpg', Generalitat de Catalunya; recorta la silueta con GrabCut)"""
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

if kind == 'catalan':
    import numpy as np, cv2
    BOX, HOLE = (190, 100, 1260, 1800), (428, 559, 589, 898)  # silueta; hueco (x, y, ancho, alto) = la abertura de las puertas, las columnas quedan por encima del lienzo (un cuadrado del alto de la abertura, centrado detras)
    im = Image.open(src).convert('RGB')
    crop = np.array(im.crop(BOX))
    k = 900 / max(crop.shape[:2]); small = cv2.resize(crop, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    h, w = small.shape[:2]; m = int(min(h, w) * 0.02); mask = np.zeros((h, w), np.uint8)
    cv2.grabCut(small, mask, (m, m, w - 2 * m, h - 2 * m), np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_RECT)
    fg = np.where((mask == 1) | (mask == 3), 255, 0).astype(np.uint8)
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    cs, _ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    fg = np.zeros_like(fg); cv2.drawContours(fg, [max(cs, key=cv2.contourArea)], -1, 255, -1)
    alpha = cv2.resize(cv2.GaussianBlur(fg, (5, 5), 0), (crop.shape[1], crop.shape[0]), interpolation=cv2.INTER_LINEAR)
    hx, hy, hw, hh = HOLE
    doors = im.crop((hx, hy, hx + hw, hy + hh)); doors.save(f'{out}/wardrobe-doors.webp', quality=86)
    # hueco = contorno exacto de la abertura de las puertas (medido en la foto): capiteles arriba y plintos abajo recortan las esquinas, las columnas quedan por encima
    POLY = [(446, 559), (446, 590), (433, 598), (428, 606), (428, 1412), (440, 1420), (452, 1432), (452, 1457),
            (996, 1457), (996, 1432), (1008, 1418), (1017, 1408), (1017, 606), (1010, 598), (1000, 588), (1000, 559)]
    cv2.fillPoly(alpha, [np.array([(x - BOX[0], y - BOX[1]) for x, y in POLY], np.int32)], 0)
    frame = im.crop(BOX).convert('RGBA'); frame.putalpha(Image.fromarray(alpha))
    r = 1500 / frame.height; frame = frame.resize((round(frame.width * r), 1500), Image.LANCZOS); frame.save(f'{out}/wardrobe-frame.webp', quality=88)
    W, H = BOX[2] - BOX[0], BOX[3] - BOX[1]
    print('frame', frame.size, 'aspect', round(W / H, 4), 'hole % (l,t,w,h)', round((hx - BOX[0]) / W * 100, 2), round((hy - BOX[1]) / H * 100, 2), round(hw / W * 100, 2), round(hh / H * 100, 2), '| slot % (l,t,w,h)', round((hx + hw / 2 - hh / 2 - BOX[0]) / W * 100, 2), round((hy - BOX[1]) / H * 100, 2), round(hh / W * 100, 2), round(hh / H * 100, 2))
    sys.exit()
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
