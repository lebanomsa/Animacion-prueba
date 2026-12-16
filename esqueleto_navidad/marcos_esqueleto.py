"""Tres propuestas de marco para el esqueleto navideño, sobre el mismo marco de siempre (secuencia/marco.py, rejilla de 128, ventana 24..103).

La estructura es la del marco de Aswang navideña (patrón grabado, degradado vertical, banda exterior de 4 px, anillo en el borde de la ventana),
pero con otros colores y otros adornos:
  A  Bastón de caramelo y hueso   degradado marfil -> rojo caramelo; banda exterior con rayas de bastón; huesos cruzados en las esquinas;
                                  tres caramelos de menta abajo; hilo de hueso
  B  Escarcha y hueso             degradado azul hielo -> pizarra; carámbanos arriba; copos en las esquinas; destellos en los lados;
                                  calavera con gorro de Papá Noel abajo; hilo de plata
  C  Pesadilla navideña           los colores originales del marco (negro metálico -> morado); rayas finas blancas en la banda exterior;
                                  calabazas con gorro en las esquinas; tres velas abajo; hilo naranja
Todos los colores del marco se agrupan en K_MARCO colores (como el marco de Aswang navideña) antes de dibujar los adornos.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "secuencia"))
sys.path.insert(0, str(HERE.parent / "aswang_navidad"))
import marco              # noqa: E402
import marco_navidad as mk  # noqa: E402

K_MARCO = 40
HUESO_RAMPA = [(0.0, (34, 32, 30)), (0.3, (96, 92, 84)), (0.6, (176, 170, 150)), (0.85, (226, 220, 198)), (1.0, (252, 249, 238))]
CARAMELO_RAMPA = [(0.0, (24, 3, 6)), (0.3, (78, 10, 20)), (0.6, (150, 24, 36)), (0.85, (208, 50, 60)), (1.0, (246, 130, 130))]
HIELO_RAMPA = [(0.0, (4, 10, 26)), (0.3, (16, 40, 84)), (0.6, (44, 90, 160)), (0.85, (110, 160, 220)), (1.0, (214, 234, 255))]
PIZARRA_RAMPA = [(0.0, (10, 12, 18)), (0.3, (34, 40, 56)), (0.6, (74, 86, 110)), (0.85, (132, 146, 170)), (1.0, (200, 210, 225))]

NEGRO = (14, 10, 16)
HUESO, HUESO_C, HUESO_S, HUESO_O = (226, 216, 186), (255, 250, 234), (160, 148, 118), (60, 50, 38)
ROJO, ROJO_C, ROJO_O = (206, 34, 48), (252, 120, 120), (112, 12, 26)
BLANCO = (246, 246, 240)
HIELO, HIELO_C, HIELO_S = (190, 222, 255), (255, 255, 255), (110, 156, 214)
PLATA, PLATA_O = (200, 226, 250), (110, 140, 180)
NARANJA, NARANJA_C, NARANJA_O = (240, 130, 20), (255, 200, 80), (140, 56, 6)
VERDE, VERDE_O = (60, 150, 70), (16, 52, 24)


def disco(p, cx, cy, r, col, forzar=True):
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + 0.2: p.put(x, y, col, forzar)


def segmento(p, x0, y0, x1, y1, r, col, forzar=True):
    n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
    for k in range(n + 1):
        t = k / n
        disco(p, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, r, col, forzar)


def hilo(p, c1, c2, cesq):
    for k in range(24, 104):
        for (x, y) in ((k, 23), (k, 104), (23, k), (104, k)):
            p.put(x, y, c2 if k % 6 == 0 else c1)
    for (x, y) in ((23, 23), (104, 23), (23, 104), (104, 104)):
        p.put(x, y, cesq)


def anillo_exterior(p, color_de, grosor=3):
    """Pinta el anillo más externo de la banda (`grosor` px, filas/columnas 1..grosor) con color_de(x, y, capa)."""
    for x in range(1, 127):
        for k in range(grosor):
            for y in (1 + k, 126 - k):
                p.put(x, y, color_de(x, y, k), True)
    for y in range(1, 127):
        for k in range(grosor):
            for x in (1 + k, 126 - k):
                p.put(x, y, color_de(x, y, k), True)


def forma(p, filas, x0, y0, colores):
    p.forma(filas, x0, y0, colores, forzar=True)


# ------------------------------------------------------------------------------------------------ A
def hueso(p, x0, y0, x1, y1):
    dx, dy = x1 - x0, y1 - y0
    n = math.hypot(dx, dy); ux, uy = dx / n, dy / n; px, py = -uy, ux
    segmento(p, x0, y0, x1, y1, 2.1, HUESO_O)
    for cx, cy in ((x0, y0), (x1, y1)):
        for s in (-1, 1): disco(p, cx + px * 1.7 * s, cy + py * 1.7 * s, 2.3, HUESO_O)
    segmento(p, x0, y0, x1, y1, 1.0, HUESO)
    for cx, cy in ((x0, y0), (x1, y1)):
        for s in (-1, 1): disco(p, cx + px * 1.7 * s, cy + py * 1.7 * s, 1.3, HUESO)
    segmento(p, x0 - 0.4, y0 - 0.4, x1 - 0.4, y1 - 0.4, 0.4, HUESO_C)


def huesos_cruzados(p, cx, cy, a=5):
    hueso(p, cx - a, cy - a, cx + a, cy + a)
    hueso(p, cx + a, cy - a, cx - a, cy + a)


def caramelo_menta(p, cx, cy, r=3.5):
    disco(p, cx, cy, r + 1, ROJO_O)
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            d = math.hypot(x - cx, y - cy)
            if d > r: continue
            ang = (math.atan2(y - cy, x - cx) + 1.1 * d / r) % (2 * math.pi)
            p.put(x, y, ROJO if int(ang / (math.pi / 3)) % 2 == 0 else BLANCO, True)
    p.put(int(cx - 1), int(cy - 2), (255, 255, 255), True)


def marco_A():
    fr, _ = marco.build(HUESO_RAMPA, CARAMELO_RAMPA)
    img = np.array(fr); o = img[..., 3] > 0
    img[..., :3][o] = mk.agrupar(img[..., :3][o], K_MARCO)
    p = mk.Pincel(img)
    hilo(p, HUESO, HUESO_S, HUESO_C)
    anillo_exterior(p, lambda x, y, k: (ROJO if ((x + y) // 3) % 2 == 0 else BLANCO) if k < 2 else (ROJO_O if ((x + y) // 3) % 2 == 0 else (190, 190, 180)))
    for cx, cy in ((9, 9), (118, 9), (9, 118), (118, 118)): huesos_cruzados(p, cx, cy)
    for cx in (55, 64, 73): caramelo_menta(p, cx, 121)
    return img


# ------------------------------------------------------------------------------------------------ B
def carambanos(p):
    for x in range(1, 127):
        for y in (1, 2): p.put(x, y, HIELO_C if (x // 3) % 2 == 0 else HIELO, True)
        p.put(x, 3, HIELO_S, True)
    for x in range(3, 125):
        h = (x * 53 + 7) % 11
        largo = 9 if h == 0 else 7 if h == 5 else 5 if h in (2, 8) else 3 if h in (3, 10) else 0
        for k in range(largo):
            ancho = 2 if k < largo * 0.5 else 1
            for dx in range(ancho):
                p.put(x + dx, 4 + k, HIELO_C if (dx == 0 and k < largo - 2) else HIELO_S if k >= largo - 2 else HIELO)


def copo(p, cx, cy):
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        for k in range(1, 5): p.put(cx + dx * k, cy + dy * k, HIELO_C if k < 4 else HIELO, True)
    for dx, dy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
        for k in range(1, 4): p.put(cx + dx * k, cy + dy * k, HIELO, True)
    for s in (-1, 1):
        for (bx, by) in ((cx + 3 * s, cy - 1), (cx + 3 * s, cy + 1), (cx - 1, cy + 3 * s), (cx + 1, cy + 3 * s)):
            p.put(bx, by, HIELO_S, True)
    p.put(cx, cy, HIELO_C, True)


def destello(p, cx, cy, col=HIELO_C):
    p.put(cx, cy, col, True)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): p.put(cx + dx, cy + dy, HIELO, True)
    p.put(cx, cy - 2, HIELO_S, True); p.put(cx, cy + 2, HIELO_S, True); p.put(cx - 2, cy, HIELO_S, True); p.put(cx + 2, cy, HIELO_S, True)


CALAVERA = [
    "........oPPo...",
    "....ooooooPPo..",
    "..ooRRRRRRRRo..",
    ".oRRRRRRrrRRro.",
    ".oRRRRRRrrrrro.",
    ".oTTTTTTTTTTTo.",
    "..oWWWWWWWWWo..",
    ".oWWkkkWWkkkWo.",
    ".oWWkkkWWkkkWo.",
    ".oWWWWWooWWWWo.",
    "..oWWWWWWWWWo..",
    "...oWoWoWoWo...",
    "....ooooooo....",
]


def calavera_gorro(p, x0, y0):
    forma(p, CALAVERA, x0, y0, {"o": HUESO_O, "P": BLANCO, "R": ROJO, "r": ROJO_O, "T": (255, 255, 255), "W": HUESO, "k": NEGRO})
    for (x, y) in ((x0 + 4, y0 + 6), (x0 + 5, y0 + 6)): p.put(x, y, HUESO_C, True)


def marco_B():
    fr, _ = marco.build(HIELO_RAMPA, PIZARRA_RAMPA)
    img = np.array(fr); o = img[..., 3] > 0
    img[..., :3][o] = mk.agrupar(img[..., :3][o], K_MARCO)
    p = mk.Pincel(img)
    hilo(p, PLATA, PLATA_O, (255, 255, 255))
    carambanos(p)
    for cx, cy in ((9, 10), (118, 10), (9, 117), (118, 117)): copo(p, cx, cy)
    for y in range(28, 100, 24):
        destello(p, 3, y); destello(p, 124, y + 12)
    for x in (30, 44, 84, 98): destello(p, x, 124)
    calavera_gorro(p, 56, 113)
    return img


# ------------------------------------------------------------------------------------------------ C
def calabaza(p, cx, cy):
    disco(p, cx, cy + 1, 4.6, NARANJA_O)
    disco(p, cx, cy + 1, 3.8, NARANJA)
    for dx in (-3, 3): disco(p, cx + dx * 0.7, cy + 1, 2.4, NARANJA)
    p.put(cx - 2, cy - 1, NARANJA_C, True); p.put(cx - 3, cy, NARANJA_C, True)
    for (x, y) in ((cx - 2, cy), (cx + 2, cy), (cx - 1, cy + 2), (cx, cy + 2), (cx + 1, cy + 2)): p.put(x, y, NEGRO, True)
    p.put(cx, cy - 4, VERDE_O, True); p.put(cx + 1, cy - 5, VERDE, True)
    # gorro de Papá Noel torcido
    for (x, y, c) in ((cx - 1, cy - 5, ROJO), (cx, cy - 5, ROJO), (cx + 1, cy - 5, ROJO), (cx - 2, cy - 4, ROJO), (cx + 2, cy - 4, ROJO_O),
                      (cx - 3, cy - 3, BLANCO), (cx - 2, cy - 3, BLANCO), (cx - 1, cy - 3, BLANCO), (cx, cy - 3, BLANCO), (cx + 1, cy - 3, BLANCO),
                      (cx + 2, cy - 3, BLANCO), (cx + 3, cy - 6, BLANCO), (cx + 3, cy - 5, ROJO), (cx + 3, cy - 4, ROJO_O)):
        p.put(x, y, c, True)
    p.put(cx + 4, cy - 7, BLANCO, True); p.put(cx + 3, cy - 7, BLANCO, True)


def vela(p, x0, y0, alto):
    for y in range(y0, y0 + alto):
        p.put(x0, y, BLANCO if y % 3 else (220, 220, 210), True); p.put(x0 + 1, y, (200, 200, 190), True); p.put(x0 - 1, y, NEGRO if False else (236, 236, 226), True)
    p.put(x0, y0 - 1, NEGRO, True)
    for (dx, dy, c) in ((0, -2, NARANJA), (0, -3, NARANJA_C), (0, -4, NARANJA), (-1, -2, NARANJA_O), (1, -2, NARANJA_O)):
        p.put(x0 + dx, y0 + dy, c, True)


def marco_C():
    fr, _ = marco.build()
    img = np.array(fr); o = img[..., 3] > 0
    img[..., :3][o] = mk.agrupar(img[..., :3][o], K_MARCO)
    p = mk.Pincel(img)
    hilo(p, NARANJA, NARANJA_O, NARANJA_C)
    anillo_exterior(p, lambda x, y, k: (BLANCO if ((x if (y < 5 or y > 122) else y) % 4 == 0) else (14, 12, 20)) if k < 2 else (30, 24, 40))
    for cx, cy in ((9, 10), (118, 10), (9, 117), (118, 117)): calabaza(p, cx, cy)
    for x0, alto in ((55, 5), (63, 6), (71, 4)): vela(p, x0, 123 - alto + 1, alto)
    return img


MARCOS = {"A": ("A. Bastón de caramelo y hueso", marco_A), "B": ("B. Escarcha y hueso", marco_B), "C": ("C. Pesadilla navideña", marco_C)}


def frame_126(clave):
    return Image.fromarray(MARCOS[clave][1](), "RGBA").crop((1, 1, 127, 127))


if __name__ == "__main__":
    ims = []
    for k in MARCOS:
        bg = Image.new("RGBA", (126, 126), (255, 0, 255, 255)); bg.alpha_composite(frame_126(k))
        ims.append(bg.convert("RGB").resize((504, 504), Image.NEAREST))
    s = Image.new("RGB", (504 * 3 + 20, 504), (30, 30, 30))
    for i, im in enumerate(ims): s.paste(im, (i * 514, 0))
    s.save(HERE / "analisis_marcos_solos.png")
