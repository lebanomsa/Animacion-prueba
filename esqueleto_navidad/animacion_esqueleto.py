"""Esqueleto navideño: victoria en bucle dentro del marco "bastón de caramelo y hueso", con el fondo de noche nevada de Aswang navideña.

Sprites: 'Esqueleto navideño mejor calidad.png' (5 fotogramas, 3664x1088 con transparencia) reducidos por 6 con promedio por área y 96 colores
(esqueleto2.py): un píxel del sprite = un píxel de la rejilla de 126. Los pies quedan en la fila 79 de las 80 de la ventana y el centro de las
botas en el centro de la ventana; con el bazuca en alto el sprite cruza el borde superior del marco (pasa por delante, bajo el anillo de rayas).

Ritmo (13 pasos de 120 ms = 1,56 s), el mismo de la animación sola que se aprobó (versión A, sin rebote):
   0-2   fotograma 1: bazuca al hombro
   3-6   fotogramas 2, 3, 4 y 5: sube el bazuca
   7-9   fotograma 5 sostenido
  10-12  fotogramas 4, 3, 2 y vuelta al 1
(el fotograma 5 dura 4 pasos: el 6 y los 3 siguientes)

Fondo: 'nieve stage.png' (cielo estrellado sin luna, bosque nevado, suelo de nieve) con la sombra de sus pies; las 9 versiones del cielo
(parpadeo de estrellas) se recorren una vez por bucle. La nieve cae en dos capas (detrás y delante del esqueleto). Como el bucle es corto, cada
capa de nieve se define en una franja de 40 px de alto repetida dos veces: así cada copo baja 40 px por bucle (3,1 px por paso, unos 26 px/s,
como en Aswang navideña) y el bucle cierra exacto.
Marco: marcos_esqueleto.py, opción A. Cuatro destellos en los huesos de las esquinas se encienden de uno en uno.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "aswang_navidad"))
import esqueleto2 as e2           # noqa: E402
import marcos_esqueleto as me     # noqa: E402
import fondo_nieve as fn          # noqa: E402

TICK = 120
GUION = [0, 0, 0, 1, 2, 3, 4, 4, 4, 4, 3, 2, 1]
N = len(GUION)
VX, VY, VN = 23, 23, 80
PIES = 79                 # fila de la ventana (de 80) donde apoyan los pies
CENTRO = VX + VN // 2     # columna de la rejilla de 126 donde queda el centro de las botas
LUNA = (62, 20)
SUELO_VENTANA = 72
K_FONDO = 96
NIEVE_LEJOS, NIEVE_CERCA = (196, 210, 238), (244, 248, 255)
TILE = 40                 # alto de la franja de nieve; baja TILE px por bucle
DESTELLOS = {0: (1, 2), 1: (4, 5), 2: (7, 8), 3: (10, 11)}     # esquina -> pasos en que brilla (el segundo es la forma grande)
ESQUINAS = [(8, 8), (117, 8), (8, 117), (117, 117)]            # centro de los huesos cruzados en la rejilla de 126


def sprites():
    fr, pal, ancla = e2.fotogramas(6.0, 1)
    return fr, ancla


def colocar(spr, ancla):
    capa = Image.new("RGBA", (126, 126), (0, 0, 0, 0))
    capa.alpha_composite(spr, (CENTRO - ancla[0], VY + PIES - ancla[1]))
    return capa


def fondos():
    """9 fondos de 80x80 (ciclo de parpadeo de estrellas) con la sombra de los pies, cuantizados con una paleta común de K_FONDO colores."""
    bs = [np.asarray(f.convert("RGB")).astype(float) for f in fn.ciclo(con_luna=False, luna=LUNA, suelo_fila=SUELO_VENTANA, x_suelo=1200)]
    yy, xx = np.mgrid[0:VN, 0:VN]
    cx = CENTRO - VX
    for rx, ry, k in ((30, 3.2, 0.82), (22, 2.4, 0.78)):
        m = ((xx - cx) / rx) ** 2 + ((yy - PIES) / ry) ** 2 <= 1
        for b in bs: b[m] *= k
    pila = np.concatenate([b.astype(np.uint8) for b in bs], 0)
    q = Image.fromarray(pila).quantize(colors=K_FONDO, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    q = np.asarray(q)
    return [Image.fromarray(q[i * VN:(i + 1) * VN]).convert("RGBA") for i in range(len(bs))]


def copos(n, semilla, tam):
    rng = np.random.default_rng(semilla)
    return [dict(x=rng.uniform(0, VN), y=rng.uniform(0, TILE), fase=rng.uniform(0, 1), amp=rng.uniform(0.6, 2.0), tam=tam) for _ in range(n)]


LEJOS, CERCA = copos(15, 7, 1), copos(5, 11, 2)


def nieve(t, lista, color):
    """Capa de 126x126 con los copos dentro de la ventana. La franja de TILE px se repite dos veces; el vaivén da 2 oscilaciones por bucle."""
    a = np.zeros((126, 126, 4), np.uint8)
    for c in lista:
        x = (c["x"] + c["amp"] * math.sin(2 * math.pi * (2 * t / N + c["fase"]))) % VN
        for rep in range(VN // TILE):
            y = (c["y"] + TILE * t / N) % TILE + rep * TILE
            x0, y0 = VX + int(x), VY + int(y)
            for dx in range(c["tam"]):
                for dy in range(c["tam"]):
                    if VX <= x0 + dx < VX + VN and VY <= y0 + dy < VY + VN:
                        a[y0 + dy, x0 + dx] = color + (255,)
    return Image.fromarray(a, "RGBA")


def destellos(t):
    """Destellos de los huesos de las esquinas: una cruz pequeña el primer paso y una mayor el segundo."""
    a = np.zeros((126, 126, 4), np.uint8)
    for k, (cx, cy) in enumerate(ESQUINAS):
        for j, paso in enumerate(DESTELLOS[k]):
            if t != paso: continue
            cols = ((255, 255, 240), (255, 244, 190))
            pts = [(0, 0, cols[0])] + [(dx, dy, cols[0]) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            if j == 1: pts += [(dx * 2, dy * 2, cols[1]) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
            for dx, dy, c in pts: a[cy + dy, cx + dx] = c + (255,)
    return Image.fromarray(a, "RGBA")


def render():
    """Devuelve (fotogramas RGB 126x126, capas de abajo RGBA, capas de arriba RGBA)."""
    spr, ancla = sprites()
    bgs = fondos()
    marco = me.frame_126("A")
    fin, inf, sup = [], [], []
    for t in range(N):
        base = Image.new("RGBA", (126, 126), (0, 0, 0, 255))
        base.paste(bgs[int(t * len(bgs) / N)], (VX, VY))
        base.alpha_composite(nieve(t, LEJOS, NIEVE_LEJOS))
        base.alpha_composite(marco)
        base.alpha_composite(destellos(t))
        inf.append(base.copy())
        arriba = colocar(spr[GUION[t]], ancla)
        arriba.alpha_composite(nieve(t, CERCA, NIEVE_CERCA))
        sup.append(arriba)
        c = base.copy(); c.alpha_composite(arriba)
        fin.append(c.convert("RGB"))
    return fin, inf, sup


if __name__ == "__main__":
    fin, inf, sup = render()
    print(len(fin), "pasos", max(len(np.unique(np.asarray(f).reshape(-1, 3), axis=0)) for f in fin), "colores máx por fotograma")
