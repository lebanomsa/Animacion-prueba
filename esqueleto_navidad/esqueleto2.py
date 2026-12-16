"""Esqueleto navideño, imagen de mejor calidad ('Esqueleto navideño mejor calidad.png', 3664x1088, con transparencia).

Misma idea que esqueleto.py, pero la imagen ya trae fondo transparente, así que no hace falta detectar el fondo ni quitar halos. La reducción
se hace con promedio por área sobre colores premultiplicados por el alfa (el borde transparente no mancha los colores) y alfa duro (≥ 50 %).

`fotogramas(f, bloque)`: f = píxeles de la imagen por píxel de salida (6 -> el sprite mide unos 76 px de ancho, un píxel del sprite = un píxel de
la rejilla de 126; 12,3 -> el sprite mide unos 37 px y se amplía 2x con bloques de 2x2 como la Aswang navideña).
"""
from pathlib import Path

import numpy as np
from PIL import Image

import esqueleto as es

HERE = Path(__file__).parent
FUENTE = HERE / "fuentes" / "esqueleto_navideno_mejor.png"
CAJAS = [(356, 811, 450, 939), (1070, 1518, 424, 940), (1807, 2258, 382, 943), (2520, 2963, 374, 943), (3130, 3598, 357, 949)]
MARGEN = 12


def reducir_caja(im, caja, f):
    x0, x1, y0, y1 = caja
    c = im.crop((x0 - MARGEN, y0 - MARGEN, x1 + MARGEN + 1, y1 + MARGEN + 1))
    a = np.array(c); a[a[..., 3] < 20] = 0                                 # el ruido de alfa casi nulo fuera del sprite
    c = Image.fromarray(a, "RGBA").convert("RGBa")
    w, h = round(c.width / f), round(c.height / f)
    r = np.array(c.resize((w, h), Image.BOX).convert("RGBA")).astype(float)
    return r[..., :3], r[..., 3] >= 128


def fotogramas(f=6.0, bloque=1, colores=es.PALETA):
    im = Image.open(FUENTE).convert("RGBA")
    cols, masks = [], []
    for caja in CAJAS:
        c, m = reducir_caja(im, caja, f)
        cols.append(c); masks.append(m)
    ims, pal = es.cuantizar(cols, masks, colores)
    if bloque > 1: ims = [i.resize((i.width * bloque, i.height * bloque), Image.NEAREST) for i in ims]
    anclas = [es.ancla(i) for i in ims]
    ax = max(a[0] for a in anclas); ay = max(a[1] for a in anclas)
    W = max(i.width - a[0] for i, a in zip(ims, anclas)) + ax
    H = max(i.height - a[1] for i, a in zip(ims, anclas)) + ay
    out = []
    for i, (x, y) in zip(ims, anclas):
        lienzo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        lienzo.alpha_composite(i, (ax - x, ay - y))
        out.append(lienzo)
    return out, pal, (ax, ay)


def medidas(fr):
    r = []
    for f in fr:
        a = np.array(f)[..., 3] > 0
        ys, xs = np.where(a)
        r.append((int(xs.max() - xs.min() + 1), int(ys.max() - ys.min() + 1)))
    return r
