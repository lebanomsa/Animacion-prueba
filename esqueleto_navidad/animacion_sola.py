"""Esqueleto navideño: la animación sola (sin marco ni fondo), para ver el ritmo antes de montarla.

Los 5 fotogramas de la captura (reducidos en esqueleto.py, un píxel del sprite = un píxel de la rejilla de 126) se colocan con los pies en la
fila 102 y el centro de las botas en la columna 63 (la misma posición que tendrán en la ventana de 80x80 del marco: pies en la fila 79 de la ventana).

Guion (13 pasos de 120 ms = 1,56 s):
   0-2   fotograma 1: bazuca al hombro (360 ms)
   3-6   fotogramas 2, 3, 4, 5: sube el bazuca con los brazos y abre la boca
   7-10  fotograma 5 sostenido (480 ms)
  11-13  4, 3, 2 y vuelta al 1: ida y vuelta
Variante B: en el fotograma 5 sostenido, el esqueleto "se ríe" con un rebote de 1 px hacia arriba y abajo.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "aswang_navidad"))
import esqueleto as es            # noqa: E402
import animacion_navidad as an    # noqa: E402

TICK = 120
GUION = [0, 0, 0, 1, 2, 3, 4, 4, 4, 4, 3, 2, 1]
REBOTE = {7: 0, 8: -1, 9: 0, 10: -1}
PIES_Y, CENTRO_X = 102, 63
FONDO = (30, 26, 44)
F = "/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf"


def fuente(t, peso=400):
    f = ImageFont.truetype(F, t); f.set_variation_by_axes([peso]); return f


def colocar(spr, ancla, dy=0):
    capa = Image.new("RGBA", (126, 126), (0, 0, 0, 0))
    capa.alpha_composite(spr, (CENTRO_X - ancla[0], PIES_Y - ancla[1] + dy))
    return capa


def sombra(img, dy=0):
    a = np.asarray(img.convert("RGB")).astype(float)
    yy, xx = np.mgrid[0:126, 0:126]
    m = ((xx - CENTRO_X) / 27) ** 2 + ((yy - (PIES_Y - 1)) / 3.0) ** 2 <= 1
    a[m] *= 0.62
    return Image.fromarray(a.round().astype(np.uint8))


def render(rebote=False):
    spr, _, ancla = es.fotogramas()
    base = sombra(Image.new("RGB", (126, 126), FONDO))
    out = []
    for t, k in enumerate(GUION):
        dy = REBOTE.get(t, 0) if rebote else 0
        f = base.convert("RGBA"); f.alpha_composite(colocar(spr[k], ancla, dy))
        out.append(f.convert("RGB"))
    return out


def linea_tiempo(frames, ruta, cols=7, lado=252):
    filas = (len(frames) + cols - 1) // cols
    s = Image.new("RGB", (cols * (lado + 6) + 6, filas * (lado + 40) + 6), (14, 14, 24))
    d = ImageDraw.Draw(s)
    for t, im in enumerate(frames):
        x, y = 6 + (t % cols) * (lado + 6), 6 + (t // cols) * (lado + 40)
        s.paste(im.resize((lado, lado), Image.NEAREST), (x, y))
        d.text((x + 4, y + lado + 6), f"paso {t + 1} · fotograma {GUION[t] + 1} · {TICK} ms", font=fuente(15, 700), fill=(255, 255, 255))
    s.save(ruta)


if __name__ == "__main__":
    out = HERE / "salida"; out.mkdir(exist_ok=True)
    for nombre, reb in (("A_simple", False), ("B_con_risa", True)):
        fr = render(reb)
        ag = an.gif_local([f.resize((504, 504), Image.NEAREST) for f in fr], out / f"animacion_sola_{nombre}_x4.gif", TICK)
        print(nombre, len(fr), "pasos; fotogramas con colores agrupados:", ag)
        if not reb: linea_tiempo(fr, out / "linea_tiempo.png")
