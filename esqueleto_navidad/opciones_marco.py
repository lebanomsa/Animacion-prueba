"""Esqueleto navideño: las tres propuestas de marco montadas con el fondo de Aswang navideña y el sprite (dos poses)."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "aswang_navidad"))
import esqueleto as es            # noqa: E402
import marcos_esqueleto as me     # noqa: E402
import fondo_nieve as fn          # noqa: E402
import animacion_sola as sola     # noqa: E402

VX, VY, VN = 23, 23, 80
LUNA = (62, 20)
F = sola.F


def ventana_fondo(sombra=True):
    w = fn.ventana(sky_idx=fn.SIN_LUNA[0], luna=LUNA, suelo_fila=72, x_suelo=1200).convert("RGB")
    a = np.asarray(w).astype(float)
    if sombra:
        yy, xx = np.mgrid[0:VN, 0:VN]
        m = ((xx - (sola.CENTRO_X - VX)) / 27) ** 2 + ((yy - (sola.PIES_Y - VY - 1)) / 3.0) ** 2 <= 1
        a[m] *= 0.62
    return Image.fromarray(a.round().astype(np.uint8)).convert("RGBA")


def montar(clave, k):
    spr, _, ancla = es.fotogramas()
    base = Image.new("RGBA", (126, 126), (0, 0, 0, 255))
    base.paste(ventana_fondo(), (VX, VY))
    base.alpha_composite(me.frame_126(clave))
    base.alpha_composite(sola.colocar(spr[k], ancla))
    return base.convert("RGB")


def hoja(salida, escala=3):
    lado = 126 * escala
    s = Image.new("RGB", (3 * (lado + 14) + 14, 116 + 2 * (lado + 14) + 14), (14, 14, 24))
    d = ImageDraw.Draw(s)
    f = lambda t, p=400: (lambda g: (g.set_variation_by_axes([p]), g)[1])(ImageFont.truetype(F, t))
    d.text((20, 14), "Esqueleto navideño · tres marcos con el fondo de Aswang navideña", font=f(28, 700), fill=(255, 226, 150))
    d.text((20, 56), "Fila de arriba: el esqueleto con el bazuca al hombro (fotograma 1). Fila de abajo: con el bazuca en alto (fotograma 5), que cruza el borde superior.",
           font=f(15), fill=(190, 190, 210))
    for i, (clave, (nombre, _)) in enumerate(me.MARCOS.items()):
        for j, k in enumerate((0, 4)):
            x, y = 14 + i * (lado + 14), 116 + j * (lado + 14)
            s.paste(montar(clave, k).resize((lado, lado), Image.NEAREST), (x, y))
        d.text((14 + i * (lado + 14) + 6, 76), nombre, font=f(20, 700), fill=(255, 255, 255))
    s.save(salida)
    return s.size


if __name__ == "__main__":
    print(hoja(HERE / "opciones_marco.png"))
