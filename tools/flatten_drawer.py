"""Quita la perspectiva del cajon: endereza suelo, fondo, paredes y frente a un rectangulo.
Uso: python tools/flatten_drawer.py tools/drawer-perspective.webp frontend/public/drawer.webp"""
import sys, numpy as np, cv2
src, out = sys.argv[1], sys.argv[2]
im = cv2.imread(src, cv2.IMREAD_UNCHANGED)
def warp(pts, w, h):
    M = cv2.getPerspectiveTransform(np.float32(pts), np.float32([[0, 0], [w, 0], [w, h], [0, h]]))
    return cv2.warpPerspective(im, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
FW, FH, WS, BH, FRH = 800, 340, 62, 100, 100
W, H = FW + 2 * WS, BH + FH + FRH
o = np.zeros((H, W, 4), np.uint8)
o[0:BH + FH, 0:WS] = warp([(172, 12), (205, 102), (108, 452), (8, 462)], WS, BH + FH)
o[0:BH + FH, W - WS:W] = warp([(1030, 12), (998, 102), (1072, 452), (1180, 462)], WS, BH + FH)
o[0:BH, WS:WS + FW] = warp([(205, 14), (998, 14), (998, 102), (205, 102)], FW, BH)
o[BH:BH + FH, WS:WS + FW] = warp([(205, 102), (998, 102), (1072, 452), (108, 452)], FW, FH)
o[BH + FH:H, :] = warp([(4, 466), (1190, 466), (1190, 588), (0, 588)], W, FRH)
cv2.imwrite(out, o, [cv2.IMWRITE_WEBP_QUALITY, 90])
print(W, H)
