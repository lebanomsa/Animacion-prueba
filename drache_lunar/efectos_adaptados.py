"""Drache año nuevo: muestra de los efectos de la hoja original (drache/fuentes/drache.png) adaptados a los colores del nuevo diseño.

Cada efecto se recolorea con un mapa de degradado por luminosidad (los píxeles transparentes no cambian), así que la forma, la animación y el volumen
del original se conservan. Paletas: rojo laca, oro y marfil del nuevo diseño (qipao rojo, borde y brazaletes dorados, nudo del pelo).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "drache"))
import hoja  # noqa: E402

F = "/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf"

FUEGO = [(0.0, (46, 4, 14)), (0.30, (140, 10, 30)), (0.55, (214, 40, 36)), (0.78, (255, 150, 50)), (0.92, (255, 224, 120)), (1.0, (255, 250, 220))]
HUMO = [(0.0, (30, 6, 14)), (0.4, (92, 16, 30)), (0.7, (160, 50, 50)), (1.0, (232, 150, 110))]
POLVO = [(0.0, (120, 84, 30)), (0.5, (214, 170, 70)), (1.0, (255, 240, 190))]
ORO = [(0.0, (80, 36, 0)), (0.4, (190, 110, 6)), (0.7, (255, 196, 36)), (1.0, (255, 246, 176))]
ARANAZO = [(0.0, (70, 6, 18)), (0.5, (190, 24, 40)), (1.0, (255, 190, 80))]


def segmentos(y0, y1, gap=3, minw=6):
    a = np.asarray(hoja.hoja())[..., 3] > 10
    cols = np.where(a[y0:y1].any(0))[0]
    out, st, pv = [], cols[0], cols[0]
    for x in cols[1:]:
        if x - pv > gap: out.append((st, pv)); st = x
        pv = x
    out.append((st, pv))
    cajas = []
    for s, e in out:
        if e - s + 1 < minw: continue
        r = np.where(a[y0:y1, s:e + 1].any(1))[0]
        cajas.append((s, y0 + r.min(), e - s + 1, r.max() - r.min() + 1))
    return cajas


def recorte(caja):
    x, y, w, h = caja
    return hoja.hoja().crop((x, y, x + w, y + h))


def mapa(im, rampa, lo=None, hi=None):
    a = np.array(im).astype(float)
    lum = a[..., :3] @ [0.299, 0.587, 0.114] / 255
    op = a[..., 3] > 0
    l0 = np.percentile(lum[op], 2) if lo is None else lo
    l1 = np.percentile(lum[op], 98) if hi is None else hi
    v = np.clip((lum - l0) / max(l1 - l0, 1e-6), 0, 1)
    xs = [s[0] for s in rampa]
    for c in range(3): a[..., c] = np.interp(v, xs, [s[1][c] for s in rampa])
    return Image.fromarray(a.round().astype(np.uint8), "RGBA")


def fuente(t, p=400):
    f = ImageFont.truetype(F, t); f.set_variation_by_axes([p]); return f


def main():
    # (nombre, banda y0..y1, índice de fotograma, rampa, descripción del uso)
    bandas = {
        "fuego": (3712, 3962), "pepitas": (3562, 3679), "explosion": (4006, 4125), "humo": (4172, 4297),
        "polvo": (3215, 3257), "pilar": (4616, 4771), "aranazo": (1697, 1794),
    }
    piezas = []
    for nombre, (y0, y1) in bandas.items():
        segs = segmentos(y0, y1)
        piezas.append((nombre, [recorte(c) for c in segs]))
        print(nombre, len(segs), "fotogramas")
    P = dict(piezas)
    elegidos = [
        ("Columna de fuego", P["fuego"][min(10, len(P["fuego"]) - 1)], FUEGO, "llamas rojas y doradas (año de la Cabra de Fuego)"),
        ("Bola de fuego", P["fuego"][0], FUEGO, "destello de petardo"),
        ("Pepita de oro", P["pepitas"][0], ORO, "lingotes / monedas de la fortuna"),
        ("Pepitas girando", P["pepitas"][5], ORO, "26 fotogramas de giro"),
        ("Explosión", P["explosion"][5], FUEGO, "estallido de fuegos artificiales"),
        ("Humo de la explosión", P["humo"][2], HUMO, "humo granate en vez de marrón"),
        ("Aro de polvo", P["polvo"][2], POLVO, "nube dorada al golpear el suelo"),
        ("Zarpazos", P["aranazo"][1], ARANAZO, "marcas de garra rojas y doradas"),
    ]
    S = 2
    celda = 260
    n = len(elegidos)
    lienzo = Image.new("RGB", (4 * (celda + 12) + 12, 90 + 2 * (2 * (celda + 12) + 56) + 10), (14, 14, 24))
    d = ImageDraw.Draw(lienzo)
    d.text((16, 12), "Efectos de la hoja original de Drache, adaptados al diseño de año nuevo", font=fuente(26, 700), fill=(255, 226, 150))
    d.text((16, 50), "Arriba de cada pareja: original. Abajo: recolor (misma forma y misma animación, solo cambia el color).", font=fuente(15), fill=(190, 190, 210))
    for i, (nombre, im, rampa, uso) in enumerate(elegidos):
        col, fila = i % 4, i // 4
        x0 = 12 + col * (celda + 12)
        y0 = 90 + fila * (2 * (celda + 12) + 56)
        for j, versión in enumerate((im, mapa(im, rampa))):
            e = max(1, min(S, celda // max(versión.size) if max(versión.size) else 1))
            e = min(e, 3)
            g = versión.resize((versión.width * e, versión.height * e), Image.NEAREST)
            if max(g.size) > celda:
                r = celda / max(g.size); g = g.resize((max(1, round(g.width * r)), max(1, round(g.height * r))), Image.NEAREST)
            fondo = Image.new("RGBA", (celda, celda), (60, 70, 92, 255) if j == 0 else (34, 30, 52, 255))
            fondo.alpha_composite(g, ((celda - g.width) // 2, (celda - g.height) // 2))
            lienzo.paste(fondo.convert("RGB"), (x0, y0 + j * (celda + 12)))
        d.text((x0, y0 + 2 * (celda + 12) + 2), nombre, font=fuente(18, 700), fill=(255, 255, 255))
        d.text((x0, y0 + 2 * (celda + 12) + 26), uso, font=fuente(13), fill=(190, 190, 210))
    lienzo.save(HERE / "efectos_adaptados.png")
    print(lienzo.size)


if __name__ == "__main__":
    main()
