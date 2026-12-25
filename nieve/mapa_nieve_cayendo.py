"""Nieve cayendo sobre TODO el escenario de nieve ('nieve stage.png', 2176 x 379 px a tamaño nativo).

Mismo efecto que en la ventana de 80 x 80 de la animación de Aswang navideña, a la misma densidad y velocidad:
  capa de atrás   copos de 1 px, color (196, 210, 238)    30 copos por cada 6400 px^2
  capa de delante copos de 2 px, color (244, 248, 255)     9 copos por cada 6400 px^2
Cada copo baja 80 px por bucle (3,3 px por paso con 24 pasos de 120 ms) y se balancea de lado dos veces por bucle. Para que el bucle cierre
exacto con un escenario más alto que 80 px, los copos se definen en una franja de 80 px de alto que se repite hacia abajo.
Los copos desaparecen al llegar al suelo: se mira, para cada columna, la primera fila opaca del sprite del suelo (la parte llana, el escalón de
la izquierda y el foso de la derecha).
Las estrellas parpadean con los 9 cielos de la hoja, recorridos una vez por bucle.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import stage as st  # noqa: E402

N, TICK = 24, 120
TILE = 80
VENTANA = 80 * 80
LEJOS = dict(color=(196, 210, 238), tam=1, por_ventana=30, semilla=7)
CERCA = dict(color=(244, 248, 255), tam=2, por_ventana=9, semilla=11)
SIN_LUNA = [0, 1, 2, 6, 7, 8, 12, 13, 14]
CON_LUNA = [3, 4, 5, 9, 10, 11, 15, 16, 17]


def cielos(con_luna=False, ancho=2176):
    """9 versiones del escenario completo (RGB) para el parpadeo de estrellas."""
    idx = CON_LUNA if con_luna else SIN_LUNA
    return [np.asarray(st.build_stage(width=ancho, moon_tile=None if not con_luna else 1, sky_index=i if not con_luna else 0, moon_index=i)) for i in idx]


def borde_suelo(ancho, alto):
    """Primera fila opaca del suelo en cada columna (alto si no hay suelo)."""
    g = np.asarray(st.ground(st.load_sheet()))[..., 3] > 0
    y0 = st.SUELO_Y - st.GROUND_FLAT_Y
    top = np.full(ancho, alto, int)
    for x in range(min(ancho, g.shape[1])):
        ys = np.where(g[:, x])[0]
        if len(ys): top[x] = y0 + int(ys[0])
    return top


def generar(capa, ancho, alto):
    rng = np.random.default_rng(capa["semilla"])
    n = round(capa["por_ventana"] * ancho * TILE / VENTANA)
    return dict(x=rng.uniform(0, ancho, n), y=rng.uniform(0, TILE, n), fase=rng.uniform(0, 1, n), amp=rng.uniform(0.6, 2.0, n), **capa)


def posiciones(c, t, ancho, alto):
    x = (c["x"] + c["amp"] * np.sin(2 * np.pi * (2 * t / N + c["fase"]))) % ancho
    reps = -(-alto // TILE) + 1
    base = (c["y"] + TILE * t / N) % TILE
    xs = np.tile(x, reps); ys = np.concatenate([base + TILE * k for k in range(reps)])
    return xs.astype(int), ys.astype(int)


def dibujar(canvas, c, t, top):
    alto, ancho = canvas.shape[:2]
    xs, ys = posiciones(c, t, ancho, alto)
    tam = c["tam"]
    for dx in range(tam):
        for dy in range(tam):
            X, Y = xs + dx, ys + dy
            ok = (X < ancho) & (Y < alto) & (Y < top[np.minimum(X, ancho - 1)])
            canvas[Y[ok], X[ok]] = c["color"]


def render(con_luna=False, ancho=2176):
    sk = cielos(con_luna, ancho)
    alto = sk[0].shape[0]
    top = borde_suelo(ancho, alto)
    lejos, cerca = generar(LEJOS, ancho, alto), generar(CERCA, ancho, alto)
    out = []
    for t in range(N):
        f = sk[int(t * len(sk) / N)].copy()
        dibujar(f, lejos, t, top)
        dibujar(f, cerca, t, top)
        out.append(Image.fromarray(f, "RGB"))
    return out, (lejos, cerca, top)


if __name__ == "__main__":
    fr, info = render()
    print(len(fr), "pasos", fr[0].size, "copos atrás", len(info[0]["x"]) * (-(-fr[0].height // TILE) + 1), "delante", len(info[1]["x"]) * (-(-fr[0].height // TILE) + 1))
    prev = HERE / "previews"; prev.mkdir(exist_ok=True)
    fr[0].save(prev / "mapa_nieve_paso0.png")
