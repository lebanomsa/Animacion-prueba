"""Opciones para que Bersek se vea asentado en el suelo al sentarse (tamaño B: 2x, recortado por la ventana).
  Actual: sin sombra propia
  1: sombra bajo todo lo que toca el suelo (el cañón entero)
  2: sombra + las poses sentadas 2 px más abajo (el cañón se hunde un poco en la nieve)
  3: sombra + las poses sentadas 4 px más abajo
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import animacion_glaciar as ag
import marco_glaciar as mk
import opciones_tamano as ot
import fondo_nieve as fn

HERE = Path(__file__).parent
VX, VY, VN = ag.VX, ag.VY, ag.VN
SUELO = 76


def sombra(bg, spr2x, dy):
    """Oscurece el fondo bajo la zona de contacto del sprite (sus 3 filas más bajas), con una elipse un poco más ancha."""
    a = np.asarray(spr2x)[..., 3] > 0
    ys = np.where(a.any(1))[0]; fila = a[ys.max() - 3:ys.max() + 1].any(0); xs = np.where(fila)[0]
    x_ini = VX + VN + 10 - spr2x.width
    cx, rx = x_ini + (xs.min() + xs.max()) / 2 - VX, (xs.max() - xs.min()) / 2 + 6
    b = np.asarray(bg.convert("RGB")).astype(float)
    yy, xx = np.mgrid[0:VN, 0:VN]
    m = ((xx - cx) / rx) ** 2 + ((yy - (SUELO + 1 + dy)) / 3.2) ** 2 <= 1
    b[m] *= 0.76
    return Image.fromarray(b.astype(np.uint8)).convert("RGBA")


def escena(spr, con_sombra, dy):
    z = 2
    bg = ot.fondo(SUELO, 30)
    s2 = spr.resize((spr.width * z, spr.height * z), Image.NEAREST)
    if con_sombra: bg = sombra(bg, s2, dy)
    c = Image.new("RGBA", (126, 126), (0, 0, 0, 255)); c.paste(bg, (VX, VY)); c.alpha_composite(mk.frame_126(0))
    y = VY + SUELO + 2 - s2.height + dy
    capa = Image.new("RGBA", (126, 126), (0, 0, 0, 0)); fn.pegar(capa, s2, VX + VN + 10 - s2.width, y)
    a = np.array(capa); m = np.ones((126, 126), bool); m[VY:VY + VN, VX:VX + VN] = False; a[m] = 0
    c.alpha_composite(Image.fromarray(a, "RGBA"))
    return c.convert("RGB").resize((504, 504), Image.NEAREST)


def main():
    S, _ = ag.sprites()
    F = ImageFont.truetype("/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf", 15)
    opciones = [("Actual", False, 0), ("1. Sombra bajo todo el cañón", True, 0), ("2. Sombra + sentado 2 px más abajo", True, 2), ("3. Sombra + sentado 4 px más abajo", True, 4)]
    poses = [("idle 0", S["idle"][0], False), ("victoria 7 (sentado)", S["vic"][7], True)]
    s = Image.new("RGB", (4 * 514, 2 * 514 + 28), (24, 26, 34)); d = ImageDraw.Draw(s); d.font = F
    for j, (titulo, sh, dy) in enumerate(opciones):
        d.text((j * 514 + 6, 5), titulo, fill=(255, 230, 120))
        for r, (nom, spr, sentado) in enumerate(poses):
            s.paste(escena(spr, sh, dy if sentado else 0), (j * 514, 28 + r * 514))
    s.save(HERE / "analisis" / "opciones_suelo.png"); print(s.size)


if __name__ == "__main__":
    main()
