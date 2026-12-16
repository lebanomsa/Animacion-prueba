"""Imagen fija con las opciones de tamaño de Bersek Glaciar (dos poses: idle 0 y victoria 7, la más ancha).
  A: 1x, mejor composición (más abajo y con el bosque nevado detrás)
  B: 2x, recortado por el borde de la ventana de 80x80
  C: 2x, por delante del marco, recortado solo por el borde del lienzo de 126x126
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import animacion_glaciar as ag
import marco_glaciar as mk
import fondo_nieve as fn

HERE = Path(__file__).parent
VX, VY, VN = ag.VX, ag.VY, ag.VN
FUENTE = "/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf"


def fondo(suelo, luna_fila):
    f = fn.ventana(sky_idx=0, luna=(62, luna_fila), suelo_fila=suelo, x_suelo=ag.X_SUELO)
    return f


def escena(spr, opcion):
    z = 1 if opcion == "A" else 2
    suelo = 74 if opcion == "A" else 76
    bg = fondo(suelo, 24 if opcion == "A" else 30)
    c = Image.new("RGBA", (126, 126), (0, 0, 0, 255)); c.paste(bg, (VX, VY)); c.alpha_composite(mk.frame_126(0))
    s = spr.resize((spr.width * z, spr.height * z), Image.NEAREST)
    y = VY + suelo + 2 - s.height
    if opcion == "A":
        x = VX + 74 - s.width
        fn.pegar(c, s, x, y)
    elif opcion == "B":                       # recortado por la ventana: la esquina derecha de la celda 10 px fuera por la derecha
        capa = Image.new("RGBA", (126, 126), (0, 0, 0, 0)); fn.pegar(capa, s, VX + VN + 10 - s.width, y)
        a = np.array(capa); m = np.ones((126, 126), bool); m[VY:VY + VN, VX:VX + VN] = False; a[m] = 0
        c.alpha_composite(Image.fromarray(a, "RGBA"))
    else:                                      # C: centrado en el lienzo, por delante del marco
        fn.pegar(c, s, (126 - s.width) // 2 + 4, y)
    return c.convert("RGB").resize((504, 504), Image.NEAREST)


def main():
    S, _ = ag.sprites()
    poses = [("idle 0", S["idle"][0]), ("victoria 7 (la más ancha)", S["vic"][7])]
    F = ImageFont.truetype(FUENTE, 15)
    titulos = {"A": "A. 1x, mejor composición", "B": "B. 2x, recortado por la ventana", "C": "C. 2x, por delante del marco"}
    s = Image.new("RGB", (3 * 514, 2 * 514 + 28), (24, 26, 34)); d = ImageDraw.Draw(s); d.font = F
    for j, op in enumerate("ABC"):
        d.text((j * 514 + 6, 5), titulos[op], fill=(255, 230, 120))
        for r, (nom, spr) in enumerate(poses):
            s.paste(escena(spr, op), (j * 514, 28 + r * 514))
    out = HERE / "analisis"; s.save(out / "opciones_tamano.png")
    print(s.size)
    for nom, spr in poses:
        print(nom, "celda", spr.size, "-> a 2x", (spr.width * 2, spr.height * 2), "; ventana 80, lienzo 126")


if __name__ == "__main__":
    main()
