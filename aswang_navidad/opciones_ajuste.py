"""(Ya decidido: opción B de velocidad y 7 px más abajo.) Imágenes fijas para decidir dos ajustes de la victoria navideña: la velocidad (líneas de tiempo) y la altura de Aswang (posición en la ventana).
  python opciones_ajuste.py  -> analisis/opciones_velocidad.png y analisis/opciones_posicion.png
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import animacion_navidad as an
import fondo_nieve as fn

HERE = Path(__file__).parent
OUT = HERE / "analisis"

# (fotograma de la hoja, brillo) por paso
_G = [0, 0] + [0] * 3 + [1] * 3 + [2, 3, 4, 5, 6, 7] + [8, 8, 9, 9, 10, 10] + [11, 11, 12, 12, 13, 13, 13, 13] + [13, 13, 13] + [0]   # versión anterior (80 ms)
_B = {29: 0.35, 30: 0.85, 31: 0.85, 0: 0.40, 1: 0.15}
ACTUAL = [(_G[t], _B.get(t, 0)) for t in range(32)]
ORIGINAL = [(k, 0) for k in range(13)] + [(13, 0)] * 6                    # vista previa del estilo D: 100 ms por fotograma
NUEVO = [(0, 0.40), (0, 0.15), (0, 0)] + [(k, 0) for k in range(1, 13)] + [(13, 0)] * 6 + [(13, 0.35), (13, 0.85), (0, 0.85)]
OPCIONES = [
    ("Actual: 80 ms por paso, con pausas mías", ACTUAL, 80),
    ("Vista previa original del estilo D: 100 ms por fotograma (sin cierre de bucle)", ORIGINAL, 100),
    ("Opción A: ritmo de la vista previa original (100 ms) + destello de cierre", NUEVO, 100),
    ("Opción B: lo mismo que A, más lento (120 ms)", NUEVO, 120),
]
ESCALA = 0.55            # píxeles por milisegundo en el gráfico
try:
    FUENTE = ImageFont.truetype("/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf", 13)
except OSError:
    FUENTE = ImageFont.load_default()


def segmentos(pasos, ms):
    segs = []
    for f, b in pasos:
        if segs and segs[-1][0] == f and segs[-1][1] == b: segs[-1][2] += ms
        else: segs.append([f, b, ms])
    return segs


def velocidad():
    V = an.cargar()
    total_max = max(len(p) * ms for _, p, ms in OPCIONES)
    W = int(total_max * ESCALA) + 60
    fila_h = 160
    s = Image.new("RGB", (W, fila_h * len(OPCIONES) + 40), (24, 26, 34))
    d = ImageDraw.Draw(s); d.font = FUENTE
    for r, (titulo, pasos, ms) in enumerate(OPCIONES):
        y0 = r * fila_h + 8
        total = len(pasos) * ms
        d.text((10, y0 - 2), f"{titulo}  |  {len(pasos)} pasos, {total / 1000:.2f} s por vuelta", fill=(255, 230, 120))
        x = 10
        for i, (f, b, dur) in enumerate(segmentos(pasos, ms)):
            w = dur * ESCALA
            col = (60, 66, 92) if i % 2 == 0 else (46, 50, 72)
            if b: col = (120, 110, 60)
            d.rectangle((x, y0 + 18, x + w - 2, y0 + 128), fill=col)
            spr = an.iluminar(V[f], b)
            if w - 2 >= spr.width:
                s.paste(spr.convert("RGB"), (int(x + (w - 2 - spr.width) / 2), y0 + 22), spr)
            else:
                th = spr.resize((max(1, int(w - 4)), int(spr.height * (w - 4) / spr.width)), Image.NEAREST) if w > 8 else None
                if th: s.paste(th.convert("RGB"), (int(x + 1), y0 + 22), th)
            d.text((x + 3, y0 + 92), f"v{f}", fill=(230, 230, 240))
            d.text((x + 3, y0 + 108), f"{dur}", fill=(170, 180, 200))
            x += w
        for t in range(0, total + 1, 500):
            xx = 10 + t * ESCALA
            d.line((xx, y0 + 130, xx, y0 + 136), fill=(200, 200, 210))
            d.text((xx + 2, y0 + 136), f"{t / 1000:.1f} s", fill=(200, 200, 210))
    d.text((10, fila_h * len(OPCIONES) + 14), "Cada bloque es un fotograma de la hoja; su ancho es lo que dura en pantalla (ms). Los bloques dorados son el destello de cierre.", fill=(200, 200, 210))
    s.save(OUT / "opciones_velocidad.png")
    print("velocidad:", s.size)


def posicion():
    V = an.cargar()
    bg = an.fondos()[0]
    dys = [(0, "Actual"), (4, "4 px más abajo"), (7, "7 px más abajo")]
    s = Image.new("RGB", (504 * 3 + 20, 504 * 2 + 46), (24, 26, 34))
    d = ImageDraw.Draw(s); d.font = FUENTE
    for j, (dy, nombre) in enumerate(dys):
        d.text((j * 514 + 6, 4), f"{nombre}: pies en la fila {an.SUELO_VENTANA + dy} de 80 de la ventana", fill=(255, 230, 120))
        for r, k in enumerate((5, 13)):
            fondo = bg.copy()
            if dy:                                     # la sombra baja con ella
                fondo = Image.fromarray(np.asarray(an.fondos_desplazados(dy)[0]))
            c = Image.new("RGBA", (126, 126), (0, 0, 0, 255)); c.paste(fondo, (an.VX, an.VY)); c.alpha_composite(an.mk.frame_126(0))
            fn.pegar(c, an.x2(V[k]), an.OX, an.OY + dy)
            s.paste(c.convert("RGB").resize((504, 504), Image.NEAREST), (j * 514, 26 + r * 514))
    s.save(OUT / "opciones_posicion.png")
    print("posición:", s.size)


if __name__ == "__main__":
    velocidad()
    posicion()
