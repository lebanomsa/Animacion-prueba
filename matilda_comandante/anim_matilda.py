"""Matilda comandante: la victoria rediseñada (15 fotogramas de 80 ms, como victoria/make_victoria.py) en tres versiones para elegir.

  A  'tal cual el archivo'   los 15 fotogramas de matilda_comandante_transparente.png recortados con la misma rejilla que la hoja original (a su resolución, sin tocar,
                             con el borde magenta que trae el archivo). Fondo oscuro liso.
  B  pixel art recuperado    los mismos fotogramas devueltos a la rejilla del sprite original (limpieza.py): contorno negro, ráfagas exactas del original, 41 colores.
                             Se muestran ampliados x4 con vecino más cercano.
  C  B + efectos nuevos      anillos de pulso que nacen con cada ráfaga, notas pequeñas que suben y chispas doradas, dibujados a la escala del sprite.

Todos con el mismo ritmo que la animación original: 15 fotogramas x 80 ms = 1,2 s.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "aswang_navidad"))
import limpieza as L          # noqa: E402
import animacion_navidad as an  # noqa: E402

TICK, N = 80, 15
BG = (30, 26, 44)
LIENZO = (112, 130)            # ancho, alto nativos
CELDA_XY = (8, 8)              # esquina de la celda de 94 x 122 dentro del lienzo
SALIDA = HERE / "salida"

RAFAGAS = {                     # nombre: (centro en la celda, fotograma (0-14) en que nace, fotograma del máximo, color del efecto)
    "azul": ((45, 24), 1, 4, (120, 200, 255)),
    "rosa": ((67, 30), 4, 8, (255, 160, 210)),
    "amarillo": ((26, 31), 8, 12, (255, 240, 140)),
}
ORO, ORO_C = (255, 200, 64), (255, 248, 200)
NOTA = ["..XX.",
        "..X.X",
        "..X..",
        "..X..",
        ".XX..",
        "XXX..",
        ".X..."]


def sobre_fondo(im):
    b = Image.new("RGBA", im.size, BG + (255,)); b.alpha_composite(im); return b


def fotogramas_archivo():
    """A: recorta la hoja nueva con la rejilla de la hoja original (escala 1,7825)."""
    hoja = Image.open(L.NUEVA).convert("RGBA")
    sx, sy = hoja.width / 1131, hoja.height / 284
    out = []
    for k in range(N):
        r, c = divmod(k, L.COLS)
        x0, y0 = 17 + L.PITCH * c, L.ROW_Y[r]
        box = (round(x0 * sx), round(y0 * sy), round((x0 + L.CELL_W) * sx), round((y0 + L.CELL_H) * sy))
        out.append(hoja.crop(box))
    return out


def circulo(r, paso=2):
    pts, vistos = [], set()
    for i in range(96):
        a = 2 * math.pi * i / 96
        p = (round(r * math.cos(a)), round(r * math.sin(a)))
        if p not in vistos: vistos.add(p); pts.append(p)
    return pts[::paso]


def efectos(k):
    """Capa RGBA nativa (LIENZO) de los efectos nuevos para el fotograma k (0-14)."""
    a = np.zeros((LIENZO[1], LIENZO[0], 4), np.uint8)
    ox, oy = CELDA_XY

    def px(x, y, col):
        x, y = int(round(x)) + ox, int(round(y)) + oy
        if 0 <= x < LIENZO[0] and 0 <= y < LIENZO[1]: a[y, x] = col + (255,)

    for nombre, ((cx, cy), nace, pico, col) in RAFAGAS.items():
        # anillo de pulso: 3 fotogramas desde el nacimiento, cada vez más grande y más punteado
        e = (k - nace) % N
        if e < 3:
            for (dx, dy) in circulo((9, 15, 21)[e], paso=(1, 2, 3)[e]): px(cx + dx, cy + dy, col)
        # chispas doradas: de 2 a 5 fotogramas después del nacimiento, en cuatro puntos alrededor de la ráfaga
        e2 = (k - nace - 1) % N
        if e2 < 4:
            tam = (1, 2, 2, 1)[e2]
            for (dx, dy) in ((-25, -12), (24, -15), (-18, 20), (22, 18)):
                x, y = cx + dx + (e2 % 2) * (1 if dx > 0 else -1), cy + dy
                px(x, y, ORO_C)
                for (ux, uy) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    for s in range(1, tam + 1): px(x + ux * s, y + uy * s, ORO if s == tam else ORO_C)
        # notas pequeñas: tres notas salen en el máximo y suben 2 px por fotograma hacia arriba y a la derecha; la última se apaga parpadeando
        e3 = (k - pico) % N
        if e3 < 6:
            for j, (vx, vy, dx0, dy0) in enumerate(((2.0, -2.6, 8, -16), (1.0, -3.0, -4, -20), (2.8, -1.6, 14, -6))):
                if e3 == 5 and j % 2 == 0: continue
                x0, y0 = cx + dx0 + vx * e3, cy + dy0 + vy * e3
                for yy, fila in enumerate(NOTA):
                    for xx, ch in enumerate(fila):
                        if ch == "X": px(x0 + xx, y0 + yy, col)
    return Image.fromarray(a, "RGBA")


def fotogramas_pixel_art(con_efectos):
    cel, _ = L.fotogramas()
    out = []
    for k, c in enumerate(cel):
        lienzo = Image.new("RGBA", LIENZO, BG + (255,))
        lienzo.alpha_composite(c, CELDA_XY)
        if con_efectos: lienzo.alpha_composite(efectos(k))
        out.append(lienzo)
    return out, cel


def x4(im):
    return im.resize((im.width * 4, im.height * 4), Image.NEAREST)


if __name__ == "__main__":
    SALIDA.mkdir(exist_ok=True)
    A = [sobre_fondo(f).convert("RGB") for f in fotogramas_archivo()]
    A2 = [f.resize((f.width * 2, f.height * 2), Image.NEAREST) for f in A]
    B, cel = fotogramas_pixel_art(False)
    C, _ = fotogramas_pixel_art(True)
    ag = an.gif_local(A2, SALIDA / "A_tal_cual_el_archivo_x2.gif", TICK)
    an.gif_local([x4(f).convert("RGB") for f in B], SALIDA / "B_pixel_art_recuperado_x4.gif", TICK)
    an.gif_local([x4(f).convert("RGB") for f in C], SALIDA / "C_con_efectos_nuevos_x4.gif", TICK)
    print("A: fotogramas agrupados a 256 colores:", ag)
    for nombre, fr in (("B", B), ("C", C)):
        cols = max(len(np.unique(np.asarray(f.convert('RGB')).reshape(-1, 3), axis=0)) for f in fr)
        print(nombre, len(fr), "fotogramas, colores máx por fotograma:", cols)
