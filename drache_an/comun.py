"""Utilidades compartidas: cuadros originales llevados a la celda de 256 px del rediseño."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "drache"))
import hoja

ESC = 1.26
ALTO = 272                         # la celda de 256 más 16 px por debajo, para ver lo que el original tiene bajo la línea de corte


def originales(nombre, alto=256):
    out = []
    for f in hoja.fotogramas(nombre)[0]:
        ax, ay = hoja.ancla(f.crop((0, f.height - 22, f.width, f.height)))    # solo botas: el collar usa los mismos tonos
        ay += f.height - 22
        c = Image.new("RGBA", (320, 260))
        c.alpha_composite(f, (round(130 - ax), round(235 - ay)))
        out.append(np.array(c.transform((256, alto), Image.AFFINE, (1 / ESC, 0, 20 + 17 / ESC, 0, 1 / ESC, 43 / ESC), Image.NEAREST)))
    return out


def celdas(archivo):
    im = np.array(Image.open(R / archivo).convert("RGBA"))
    n = im.shape[0]
    return [im[:, i * n:(i + 1) * n].copy() for i in range(im.shape[1] // n)]
