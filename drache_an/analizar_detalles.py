"""Sigue puntos del reposo original cuadro a cuadro (desplazamiento respecto al cuadro 1, en px de la hoja original).
Uso: python drache_an/analizar_detalles.py"""
import sys; sys.path.insert(0, 'drache')
import cv2, numpy as np
from PIL import Image
import hoja

O = []
for f in hoja.fotogramas('idle')[0]:
    ax, ay = hoja.ancla(f.crop((0, f.height - 22, f.width, f.height))); ay += f.height - 22    # solo botas: el collar usa los mismos tonos
    c = Image.new('RGBA', (260, 250), (31, 27, 43, 255)); c.alpha_composite(f, (round(110 - ax), round(235 - ay)))
    O.append(np.array(c.convert('RGB')))

PUNTOS = {'punta cuerno central': (92, 45), 'punta cuerno derecho': (130, 45), 'cuerno enroscado': (68, 95),
          'ojo': (103, 100), 'flequillo (punta)': (109, 102), 'barbilla': (105, 112), 'mechon largo, arriba': (92, 118),
          'mechon largo, punta': (92, 155), 'brillo pecho izq': (101, 141), 'brillo pecho der': (125, 140),
          'ombligo': (120, 182), 'pulsera derecha': (172, 184), 'dedo pulgar': (195, 172), 'dedo indice': (208, 185),
          'dedo medio': (205, 198), 'dedo anular': (192, 204), 'dedo menique': (180, 205), 'brazalete izq': (68, 146),
          'garra izq 1': (72, 153), 'garra izq 2': (70, 165), 'garra izq 3': (74, 175), 'pulgar izq': (98, 162),
          'cola': (60, 222), 'muslo': (92, 212), 'bota izq': (95, 228), 'bota der': (138, 228)}

def seguir(p, r=7, busca=12):
    x, y = p
    t = O[0][y - r:y + r + 1, x - r:x + r + 1]
    res = []
    for o in O:
        z = o[max(y - r - busca, 0):y + r + busca + 1, max(x - r - busca, 0):x + r + busca + 1]
        m = cv2.matchTemplate(z, t, cv2.TM_SQDIFF)
        _, _, loc, _ = cv2.minMaxLoc(m)
        res.append((loc[0] - min(busca, x - r), loc[1] - min(busca, y - r)))
    return res

for n, p in PUNTOS.items():
    d = seguir(p)
    print(f"{n:24s} dx {[a for a, b in d]}  dy {[b for a, b in d]}")

def cuentas(caja):
    x0, y0, x1, y1 = caja
    out = []
    for o in O:
        z = o[y0:y1, x0:x1].astype(int)
        m = ((z[..., 0] > 230) & (z[..., 1] > 170) & (z[..., 2] < 230)).astype(np.uint8)
        n, _, st, cen = cv2.connectedComponentsWithStats(m, connectivity=8)
        out.append(sorted((round(float(cen[i][0]) + x0, 1), round(float(cen[i][1]) + y0, 1)) for i in range(1, n) if st[i][4] >= 4))
    return out

for n, c in (('cuentas bajo el top', (92, 162, 140, 176)), ('cuentas cadera izq', (80, 192, 108, 212)), ('cuentas cadera der', (122, 192, 146, 210))):
    print(n)
    for i, l in enumerate(cuentas(c)):
        print('  ', i + 1, l)
