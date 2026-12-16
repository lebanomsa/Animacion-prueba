"""Special Bersek de hielo: tres propuestas de paleta probadas sobre el fotograma 0 del idle.

El sprite tiene 18 colores. Se agrupan así:
  contorno        (0,0,0)                                     se mantiene
  abrigo, pelo y cañón   (41,41,41) (66,66,74) (99,107,132) (132,140,148) (198,198,206) (247,247,231)
                  (el pelo y el abrigo comparten los mismos grises, así que cambian juntos)
  franjas y rayos (255,0,0) (255,57,0) (255,49,0) (189,74,33)
  ojos y detalles (148,0,0) (0,90,74) (90,198,41) (173,148,165)
  piel            (123,66,33) (222,132,82) (247,181,132)
Cada paleta es un diccionario color original -> color nuevo; los colores que no aparecen se quedan igual.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "bersek"))
sys.path.insert(0, str(HERE.parent / "aswang_navidad"))
import hoja_bersek as hb      # noqa: E402

PALETAS = {
    "A_escarcha": {   # abrigo azul marino, franjas celeste hielo, piel fría
        (41, 41, 41): (18, 28, 56), (66, 66, 74): (34, 52, 92), (99, 107, 132): (66, 100, 156), (132, 140, 148): (112, 150, 204),
        (198, 198, 206): (200, 228, 252), (247, 247, 231): (255, 255, 255),
        (255, 0, 0): (52, 196, 255), (255, 57, 0): (170, 236, 255), (255, 49, 0): (170, 236, 255), (189, 74, 33): (40, 140, 210),
        (148, 0, 0): (20, 110, 200), (0, 90, 74): (30, 90, 140), (90, 198, 41): (150, 240, 255), (173, 148, 165): (170, 186, 220),
        (123, 66, 33): (104, 92, 128), (222, 132, 82): (200, 168, 176), (247, 181, 132): (240, 214, 214),
    },
    "B_glaciar": {    # abrigo y pelo plateados, franjas azul profundo
        (41, 41, 41): (72, 88, 116), (66, 66, 74): (118, 138, 168), (99, 107, 132): (168, 188, 214), (132, 140, 148): (204, 220, 238),
        (198, 198, 206): (238, 246, 255), (247, 247, 231): (255, 255, 255),
        (255, 0, 0): (24, 92, 220), (255, 57, 0): (110, 170, 255), (255, 49, 0): (110, 170, 255), (189, 74, 33): (30, 70, 170),
        (148, 0, 0): (16, 60, 170), (0, 90, 74): (40, 80, 150), (90, 198, 41): (120, 190, 255), (173, 148, 165): (190, 200, 230),
        (123, 66, 33): (110, 100, 130), (222, 132, 82): (206, 178, 184), (247, 181, 132): (244, 222, 222),
    },
    "C_ventisca": {   # abrigo casi negro azulado, franjas blancas que brillan en celeste
        (41, 41, 41): (16, 22, 34), (66, 66, 74): (32, 42, 62), (99, 107, 132): (60, 78, 112), (132, 140, 148): (96, 120, 156),
        (198, 198, 206): (190, 214, 236),
        (255, 0, 0): (220, 248, 255), (255, 57, 0): (120, 220, 255), (255, 49, 0): (120, 220, 255), (189, 74, 33): (70, 170, 230),
        (148, 0, 0): (60, 190, 255), (0, 90, 74): (30, 110, 160),
    },
}
NOMBRES = {"original": "Original", "A_escarcha": "A. Escarcha", "B_glaciar": "B. Glaciar", "C_ventisca": "C. Ventisca"}
DESCRIPCION = {
    "original": "negro, gris y rojo",
    "A_escarcha": "abrigo azul marino, franjas celeste hielo, piel fría",
    "B_glaciar": "abrigo y pelo plateados, franjas azul profundo",
    "C_ventisca": "abrigo negro azulado, franjas blancas con brillo celeste",
}


def recolorear(img, paleta):
    a = np.array(img)
    for orig, nuevo in paleta.items():
        m = (a[..., :3] == orig).all(-1) & (a[..., 3] > 0)
        a[m, :3] = nuevo
    return Image.fromarray(a, "RGBA")


def main():
    import fondo_nieve as fn
    idle = hb.fotogramas(10, 60, 0, 500)[0]
    fuente = ImageFont.truetype("/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf", 16)
    chica = ImageFont.truetype("/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf", 13)
    opciones = ["original"] + list(PALETAS)
    col_w, z1, z2 = 420, 6, 5
    fondo = fn.ventana(sky_idx=0, luna=(62, 20), suelo_fila=64, x_suelo=1200)
    s = Image.new("RGB", (col_w * len(opciones), 56 + 260 + 410), (24, 26, 34))
    d = ImageDraw.Draw(s)
    for j, op in enumerate(opciones):
        spr = idle if op == "original" else recolorear(idle, PALETAS[op])
        x0 = j * col_w
        d.text((x0 + 10, 6), NOMBRES[op], fill=(255, 230, 120), font=fuente)
        d.text((x0 + 10, 30), DESCRIPCION[op], fill=(200, 205, 220), font=chica)
        big = spr.resize((spr.width * z1, spr.height * z1), Image.NEAREST)
        caja = Image.new("RGBA", (col_w - 20, 250), (44, 46, 56, 255))
        caja.alpha_composite(big, ((caja.width - big.width) // 2, (caja.height - big.height) // 2))
        s.paste(caja.convert("RGB"), (x0 + 10, 56))
        esc = fondo.copy()
        cx, by = hb.pies(spr)
        fn.pegar(esc, spr, 40 - cx, 66 - by)
        s.paste(esc.convert("RGB").resize((80 * z2, 80 * z2), Image.NEAREST), (x0 + 10, 56 + 260))
    out = HERE / "analisis"; out.mkdir(exist_ok=True)
    s.save(out / "paletas_hielo_idle.png")
    print(s.size)


if __name__ == "__main__":
    main()
