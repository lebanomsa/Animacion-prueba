"""Marco de hielo para Bersek Glaciar: el marco de siempre (secuencia/marco.py) en azul glaciar (arriba) y plata (abajo).

Coordenadas de la rejilla de 128x128 (ventana 24..103; banda exterior de 4 px: filas/columnas 1..4 y 123..126).
  * arriba: nieve sobre la banda y carámbanos que cuelgan hasta la fila 14, de largos distintos (pasan sobre el borde interior del marco)
  * esquinas: cristales de escarcha (copos de 7x7)
  * abajo al centro: copo de nieve de 9x9 que se ilumina en un pulso suave
  * anillo de la ventana: hilo de hielo plateado
  * animado (ciclo de 8 pasos): un destello blanco recorre la punta de los carámbanos, uno cada vez,
    y los copos de las esquinas y el del centro brillan por turnos
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "secuencia"))
sys.path.insert(0, str(HERE.parent / "aswang_navidad"))
import marco  # noqa: E402
from marco_navidad import Pincel, agrupar  # noqa: E402

GLACIAR = [(0.0, (4, 10, 24)), (0.3, (14, 34, 66)), (0.6, (38, 80, 134)), (0.85, (80, 136, 194)), (1.0, (140, 190, 232))]
PLATA = [(0.0, (14, 16, 22)), (0.3, (48, 54, 68)), (0.6, (98, 108, 128)), (0.85, (152, 162, 182)), (1.0, (204, 212, 226))]
K_MARCO = 40

NIEVE, NIEVE_S, BLANCO = (236, 244, 255), (186, 206, 234), (255, 255, 255)
HIELO_C, HIELO, HIELO_O = (214, 238, 255), (140, 196, 240), (70, 124, 186)
COPO, COPO_O = (226, 242, 255), (110, 160, 214)
HILO, HILO_O = (196, 214, 236), (120, 140, 168)

# carámbanos: (x, largo). Largos de 3 a 7 px; el ancho es 3 px arriba y 1 px en la punta.
CARAMBANOS = [(13, 6), (19, 9), (25, 5), (31, 8), (37, 10), (43, 6), (49, 9), (55, 5), (61, 8), (67, 10), (73, 6), (79, 9), (85, 5),
              (91, 8), (97, 10), (103, 6), (109, 9), (115, 5)]
COPO_7 = ["...X...",
          ".X.X.X.",
          "..XXX..",
          "XXXcXXX",
          "..XXX..",
          ".X.X.X.",
          "...X..."]
COPO_9 = ["....X....",
          ".X..X..X.",
          "..X.X.X..",
          "...XXX...",
          "XXXXcXXXX",
          "...XXX...",
          "..X.X.X..",
          ".X..X..X.",
          "....X...."]


def nieve(p):
    for x in range(1, 127):
        p.put(x, 1, NIEVE); p.put(x, 2, NIEVE if (x * 5) % 7 else NIEVE_S); p.put(x, 3, NIEVE_S if (x * 3) % 4 else NIEVE)
    for x in range(4, 124, 10): p.put(x, 1, BLANCO); p.put(x + 1, 1, BLANCO)


def carambanos(p, t):
    brillo = (t * 7) % len(CARAMBANOS)          # dos carámbanos con destello por paso, saltando de un lado a otro
    for i, (x, largo) in enumerate(CARAMBANOS):
        for k in range(largo):
            y = 4 + k
            ancho = 3 if k < (largo + 1) // 2 else 1
            if ancho == 3:
                p.put(x - 1, y, HIELO_O); p.put(x, y, HIELO_C); p.put(x + 1, y, HIELO)
            else:
                p.put(x, y, HIELO if k < largo - 1 else HIELO_C)
        if i == brillo or i == (brillo + 9) % len(CARAMBANOS):
            p.put(x, 3 + largo, BLANCO)
            p.put(x, 4 + largo, (230, 246, 255))


def copo(p, forma, x0, y0, encendido):
    col, centro = (BLANCO, BLANCO) if encendido else (COPO, COPO_O)
    for j, fila in enumerate(forma):
        for i, ch in enumerate(fila):
            if ch == "X": p.put(x0 + i, y0 + j, col if encendido else (COPO if (i + j) % 2 else COPO_O))
            elif ch == "c": p.put(x0 + i, y0 + j, centro if encendido else HIELO_C)


def hilo(p):
    for k in range(24, 104):
        for (x, y) in ((k, 23), (k, 104), (23, k), (104, k)):
            p.put(x, y, HILO_O if k % 5 == 0 else HILO)
    for (x, y) in ((23, 23), (104, 23), (23, 104), (104, 104)):
        p.put(x, y, BLANCO)


def build(t=0):
    fr, _ = marco.build(GLACIAR, PLATA)
    img = np.array(fr)
    o = img[..., 3] > 0
    img[..., :3][o] = agrupar(img[..., :3][o], K_MARCO)
    p = Pincel(img)
    hilo(p)
    nieve(p)
    carambanos(p, t % 8)
    turno = (t % 8) // 2                                   # cada copo de esquina brilla 2 pasos de cada 8
    for n, (x0, y0) in enumerate(((2, 2), (119, 2), (2, 119), (119, 119))):
        copo(p, COPO_7, x0, y0, n == turno)
    copo(p, COPO_9, 59, 118, t % 8 in (0, 1, 4, 5))
    return img


def frame_126(t=0):
    return Image.fromarray(build(t), "RGBA").crop((1, 1, 127, 127))


if __name__ == "__main__":
    out = HERE / "analisis"; out.mkdir(exist_ok=True)
    ims = []
    for t in (0, 2, 5):
        bg = Image.new("RGBA", (126, 126), (255, 0, 255, 255)); bg.alpha_composite(frame_126(t))
        ims.append(bg.convert("RGB").resize((504, 504), Image.NEAREST))
    s = Image.new("RGB", (504 * 3 + 20, 504), (30, 30, 30))
    for i, im in enumerate(ims): s.paste(im, (i * 514, 0))
    s.save(out / "marco_glaciar_solo.png")
    print("ok")
