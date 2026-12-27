"""Bocetos de marco (quietos, momento del golpe) y prueba de la respiración agachada.

Mismas medidas que los marcos anteriores: 126x126 ampliado x4 = 504x504, ventana de 320x320 en (92, 92). Drache va a tamaño nativo.
Uso: python drache_an/bocetos.py   (después de victoria.py)
"""
import sys
from collections import deque

import numpy as np
from PIL import Image, ImageDraw

from comun import R, celdas, hoja
import victoria as v

sys.path.insert(0, str(R / "secuencia"))
sys.path.insert(0, str(R / "drache"))
import marco
import fondo as cueva

OUT = R / "drache_an" / "marcos"
WX, VW = 92, 320
OX, OY = 109, 424 - 256                 # esquina de la celda de Drache dentro de los 504 px

LACA = [(0.0, (14, 0, 2)), (0.3, (56, 3, 6)), (0.6, (122, 10, 10)), (0.85, (182, 26, 16)), (1.0, (240, 92, 48))]
ORO = [(0.0, (30, 16, 4)), (0.3, (92, 56, 8)), (0.6, (170, 112, 12)), (0.85, (232, 176, 32)), (1.0, (255, 232, 140))]
NOCHE = [(0.0, (3, 4, 10)), (0.3, (12, 16, 32)), (0.6, (28, 36, 66)), (0.85, (56, 70, 112)), (1.0, (130, 150, 200))]
TIERRA = [(0.0, (8, 5, 4)), (0.3, (34, 20, 12)), (0.6, (82, 50, 28)), (0.85, (140, 92, 48)), (1.0, (214, 170, 98))]

COL = {"O": (34, 8, 4), "G": (232, 172, 32), "Y": (255, 232, 130), "D": (150, 96, 12), "R": (190, 24, 16), "L": (250, 110, 64),
       "M": (110, 8, 8), "W": (255, 248, 224), "E": (255, 60, 30)}

NUDO = ["......R......", ".....R.R.....", "....R.G.R....", "..R.RR.RR.R..", ".R.R.RGR.R.R.", "R.G.RGYGR.G.R", ".R.R.RGR.R.R.",
        "..R.RR.RR.R..", "....R.G.R....", ".....R.R.....", "......R......", ".....G.G.....", ".....R.R.....", ".....R.R....."]
FAROL = ["....DGD....", ".....D.....", "...DGGGD...", "..ORRGRRO..", ".ORLRGRRRO.", "ORLRRGRRRMO", "OLLRRGRRRMO", "OLRRRGRRRMO",
         "ORRRRGRRMMO", ".ORRRGRMMO.", "..ORRGMMO..", "...DGGGD...", ".....G.....", "....RGR....", "....R.R....", "....R.R...."]
CABEZA = ["...O..........", "...OY.........", "...OYO........", "....OYO...OOOO", "....OGYO.OGGGY", ".....OGOOGGYGG", "..OO.OOGGGGGGR",
          ".ORROOGGGGGGGG", "..OROGGOOOGGGG", "...OOGOEEOGGGD", ".OOOGGGOOGGGGG", ".ORRGGGGGGDGGG", "..OOGGGGGGGGOG", "...OGYGGGGGGGG",
          "...OGGOOOOOOOO", "....OOWOWOWOWO", ".ORROGORRRRRRR", "..OO.OGOWRRRRR", "......OGOOOOOO", ".......OGGYYYY", "........OOGGGG",
          "..........OOOO"]


def arte(img, filas, x, y):
    for j, fila in enumerate(filas):
        for i, c in enumerate(fila):
            if c != "." and 0 <= x + i < 126 and 0 <= y + j < 126:
                img[y + j, x + i] = (*COL[c], 255)


def base_marco(arriba, abajo):
    fr, win = marco.build(arriba, abajo)
    return np.array(fr)[1:127, 1:127].copy()


def disco(img, cx, cy, r, color):
    yy, xx = np.mgrid[0:126, 0:126]
    img[(xx - cx) ** 2 + (yy - cy) ** 2 <= r * r] = (*color, 255)


def dragon(img):
    """Cuerpo enroscado por los lados y arriba, con la cabeza al centro."""
    ruta = [(34, 118), (20, 117), (10, 108), (13, 92), (8, 76), (14, 60), (8, 44), (13, 28), (12, 15), (24, 10), (36, 14), (48, 11), (56, 12)]
    for espejo in (False, True):
        pts = []
        for (ax, ay), (bx, by) in zip(ruta, ruta[1:]):
            n = int(max(abs(bx - ax), abs(by - ay)))
            pts += [(ax + (bx - ax) * t / n, ay + (by - ay) * t / n) for t in range(n)]
        if espejo:
            pts = [(125 - x, y) for x, y in pts]
        grosor = [min(5.4, 1.5 + k * .12) for k in range(len(pts))]
        for (x, y), g in zip(pts, grosor):
            disco(img, x, y, g + 1.2, COL["O"])
        for k, ((x, y), g) in enumerate(zip(pts, grosor)):
            if k % 6 == 3 and g > 3:                                                  # cresta roja hacia fuera
                fx = -1 if x < 63 else 1
                disco(img, x + fx * (g + 1), y - (1 if y < 20 else 0), 1.6, COL["R"])
        for (x, y), g in zip(pts, grosor):
            disco(img, x, y, g, COL["G"])
        for k, ((x, y), g) in enumerate(zip(pts, grosor)):
            if k % 4 == 0 and g > 2.5:                                                # escamas
                for dx, dy, c in ((-2, 0, "D"), (-1, 1, "D"), (0, 2, "D"), (1, 1, "D"), (2, 0, "D"), (0, -1, "Y")):
                    xi, yi = int(x + dx), int(y + dy)
                    if 0 <= xi < 126 and 0 <= yi < 126:
                        img[yi, xi] = (*COL[c], 255)
    arte(img, [f + f[:-1][::-1] for f in CABEZA], 49, 1)


def encender(img, semillas, radio, color=(255, 214, 70)):
    """Luz que avanza por el marco desde los puntos `semillas` (distancia recorrida sobre el propio marco)."""
    op = img[..., 3] > 0
    dist = np.full((126, 126), 10 ** 6)
    cola = deque()
    for x, y in semillas:
        dist[y, x] = 0; cola.append((x, y))
    while cola:
        x, y = cola.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < 126 and 0 <= ny < 126 and op[ny, nx] and dist[ny, nx] > dist[y, x] + 1:
                dist[ny, nx] = dist[y, x] + 1; cola.append((nx, ny))
    lum = img[..., :3] @ [.299, .587, .114]
    out = img.copy()
    umbral = np.percentile(lum[op], 52)                                            # la mitad más clara: los relieves
    lit = op & (dist <= radio) & (lum > umbral)                                           # se encienden los relieves
    out[..., :3][lit] = (img[..., :3][lit] * .15 + np.array(color) * .85).astype(np.uint8)
    frente = op & (dist <= radio) & (dist > radio - 4) & (lum > umbral)                   # punta de la luz, más clara
    out[..., :3][frente] = (255, 246, 196)
    origen = op & (dist <= 4)
    out[..., :3][origen] = (255, 240, 170)
    return out


def rampa(sprite, tonos):
    """Recolorea un efecto de la hoja por brillo y quita el magenta."""
    a = np.array(sprite.convert("RGBA"))
    r, g, b = (a[..., i].astype(int) for i in range(3))
    a[(r > 180) & (b > 180) & (g < 90)] = 0
    lum = a[..., :3] @ [.299, .587, .114]
    op = a[..., 3] > 0
    if op.any():
        lo, hi = np.percentile(lum[op], 3), np.percentile(lum[op], 97)
        k = np.clip(((lum - lo) / max(hi - lo, 1) * len(tonos)).astype(int), 0, len(tonos) - 1)
        a[..., :3][op] = np.array(tonos, np.uint8)[k][op]
    return Image.fromarray(a)


def pegar(lienzo, img, cx, base, k=2):
    img = img.resize((img.width * k, img.height * k), Image.NEAREST)
    lienzo.alpha_composite(img, (int(cx - img.width / 2), int(base - img.height))) if 0 <= cx - img.width / 2 and base <= lienzo.height else None


ORO_FX = [(110, 10, 6), (196, 52, 12), (240, 150, 20), (255, 214, 70), (255, 244, 190)]
ROJO_FX = [(50, 0, 4), (110, 6, 8), (170, 20, 12), (222, 60, 28), (250, 190, 60)]


def fondo_noche():
    g = np.zeros((VW, VW, 4), np.uint8); g[..., 3] = 255
    for y in range(VW):
        t = (y // 16) / 19
        g[y, :, :3] = (np.array((10, 10, 28)) * (1 - t) + np.array((74, 18, 34)) * t).astype(np.uint8)
    img = Image.fromarray(g); d = ImageDraw.Draw(img)
    d.ellipse((34, 30, 98, 94), fill=(226, 196, 140, 255))
    d.ellipse((50, 26, 112, 88), fill=(14, 12, 32, 255))
    rng = np.random.default_rng(4)
    for _ in range(60):
        x, y = rng.integers(0, VW), rng.integers(0, VW * 2 // 3)
        d.point((int(x), int(y)), fill=(255, 226, 150, 255))
    return img


def fondo_cueva():
    im = Image.fromarray(cueva.ventana(1515, VW, VW)).convert("RGBA")
    return Image.alpha_composite(im, Image.new("RGBA", im.size, (20, 8, 6, 70)))


def escena(marco126, fondo320, dr, manos, detras=(), delante=()):
    """Compone los 504x504: fondo, efectos, Drache recortada a la ventana, marco y las manos apoyadas encima del marco."""
    c = Image.new("RGBA", (504, 504), (0, 0, 0, 255))
    c.paste(fondo320, (WX, WX))
    for f in detras:
        f(c)
    capa = Image.new("RGBA", (504, 504)); capa.alpha_composite(Image.fromarray(dr), (OX, OY))
    dentro = Image.new("RGBA", (504, 504)); dentro.paste(capa.crop((WX, WX, WX + VW, WX + VW)), (WX, WX))
    c.alpha_composite(dentro)
    c.alpha_composite(Image.fromarray(marco126).resize((504, 504), Image.NEAREST))
    if manos is not None:
        m = dr.copy(); m[~manos] = 0
        capa = Image.new("RGBA", (504, 504)); capa.alpha_composite(Image.fromarray(m), (OX, OY))
        c.alpha_composite(capa)
    for f in delante:
        f(c)
    return c


def marco_a():
    m = base_marco(LACA, LACA)
    lum = m[..., :3] @ [.299, .587, .114]
    op = m[..., 3] > 0
    borde = op & (lum > 66)                                                           # filetes dorados sobre la laca
    m[..., :3][borde] = v.np.array([ORO[2][1], ORO[3][1], ORO[4][1]])[np.clip(((lum[borde] - 66) / 22).astype(int), 0, 2)]
    for y in range(34, 100, 13):
        for x in (8, 116):
            disco(m, x, y, 2.6, COL["O"]); disco(m, x, y, 1.8, COL["G"]); m[y - 1, x - 1] = (*COL["Y"], 255)
    arte(m, NUDO, 57, 3)
    arte(m, FAROL, 19, 17); arte(m, FAROL, 96, 17)
    return m


def marco_b():
    m = base_marco(NOCHE, NOCHE)
    dragon(m)
    return m


def marco_c():
    m = base_marco(TIERRA, TIERRA)
    rng = np.random.default_rng(7)
    for x0, y0 in ((55, 104), (71, 104), (30, 110), (96, 110), (9, 96), (116, 96), (9, 40), (116, 40)):      # vetas de oro
        x, y = x0, y0
        for _ in range(26):
            if 0 <= x < 126 and 0 <= y < 126 and m[y, x, 3]:
                m[y, x] = (*COL["G"], 255)
            x += int(rng.integers(-1, 2)) + (-1 if x0 < 40 else 1 if x0 > 86 else 0) * int(rng.integers(0, 2))
            y += (-1 if y0 < 100 else 1) * int(rng.integers(0, 2))
    arte(m, ["..OOOO..", ".OLRRRO.", "OLRRRRMO", "OWRRRMMO", ".ORRMMO.", "..OOOO.."], 59, 1)
    return m


def bocetos():
    OUT.mkdir(exist_ok=True)
    dr = celdas("drache_an/drache_an_victoria_final.png")[3]
    manos = v.dilatar(v.capa_manos(3)[..., 3] > 0) & (dr[..., 3] > 0)
    polvo, _ = hoja.efecto("polvo_anillo", minw=3)
    pinchos, _ = hoja.efecto("pinchos", minw=3)
    chispas, _ = hoja.efecto("chispas", minw=3)
    anillo = rampa(polvo[4], ORO_FX)

    def onda(c):
        a = anillo.resize((anillo.width * 2, anillo.height * 2), Image.NEAREST)
        c.alpha_composite(a, (OX + 148 - a.width // 2, 412 - a.height + 8))

    def papelitos(c):
        rng = np.random.default_rng(3)
        for _ in range(30):
            s = rampa(chispas[int(rng.integers(13, len(chispas)))], ROJO_FX)
            x = int(rng.integers(100, 392)); y = int(rng.integers(270, 396))
            if abs(x - 256) > 75:
                c.alpha_composite(s, (x, y))

    def picos(c):
        for cx, espejo in ((124, True), (380, False)):
            s = rampa(pinchos[5], ROJO_FX)
            if espejo:
                s = s.transpose(Image.FLIP_LEFT_RIGHT)
            s = s.resize((s.width, s.height), Image.NEAREST)
            c.alpha_composite(s, (int(cx - s.width / 2), 412 - s.height + 6))

    semillas = [(55, 104), (72, 104)]
    paneles = [
        ("A. Puerta imperial", escena(encender(marco_a(), semillas, 78), fondo_noche(), dr, manos, [onda], [papelitos])),
        ("B. Dragon de Anio Nuevo", escena(encender(marco_b(), semillas, 78), fondo_noche(), dr, manos, [onda], [papelitos])),
        ("C. Cueva de oro", escena(encender(marco_c(), semillas, 78), fondo_cueva(), dr, manos, [onda, picos], [papelitos])),
    ]
    hojaimg = Image.new("RGB", (504 * 3 + 24, 532), (12, 11, 18))
    for k, (t, p) in enumerate(paneles):
        hojaimg.paste(p.convert("RGB"), (k * 516, 28))
        ImageDraw.Draw(hojaimg).text((k * 516 + 8, 8), t, fill=(255, 224, 144))
        p.convert("RGB").save(OUT / f"boceto_{t[0]}.png")
    hojaimg.save(OUT / "opciones_marco.png")


# ------------------------------------------------------------------ respiración agachada
CICLO = [0, .25, .6, .9, 1, .8, .45, .15]


def respiracion():
    """8 cuadros desde el cuadro 5 de la victoria: pecho, hombros y cabeza suben; las manos no se mueven."""
    cord = [(4, -3), (2, -2), (-1, -2), (-3, -3), (-2, -2), (1, -2), (3, -3), (5, -4)]
    adorno = [0, 0, -1, -1, -1, 0, 1, 1]
    previo = list(v.FISICA), list(v.ADORNO), list(v.GOTAS)
    out = []
    for t in range(8):
        v.FISICA[4] = (cord[t], (cord[t][0] * .5, -1)); v.FISICA[3] = (cord[t - 1], (0, 0))
        v.ADORNO[4] = adorno[t]; v.GOTAS[4] = adorno[(t - 1) % 8]
        lazo = v.desplazamiento(v.V[4], (146, 186, 166, 210))[:2]
        img = v.sombrear(v.cordones(v.secundario(v.poner_manos(v.V[4], 4), 4), 4, lazo), 4)
        yy = np.arange(256)
        peso = np.clip((230 - yy) / 38, 0, 1)                                         # 0 en las manos, 1 del pecho hacia arriba
        src = np.clip(yy + np.floor(3.4 * CICLO[t] * peso + .5).astype(int), 0, 255)
        sube = img[src].copy()
        manos = v.capa_manos(4)[..., 3] > 0
        sube[manos] = img[manos]
        out.append(sube)
    v.FISICA[:], v.ADORNO[:], v.GOTAS[:] = previo
    return out


def animaciones():
    aire = respiracion()
    vic = celdas("drache_an/drache_an_victoria_final.png")
    zoom = [Image.alpha_composite(Image.new("RGBA", (256, 256), (31, 27, 43, 255)), Image.fromarray(a)).crop((40, 64, 232, 256)).resize((576, 576), Image.NEAREST)
            for a in aire]
    zoom[0].save(OUT / "respiracion_agachada.png", save_all=True, append_images=zoom[1:], duration=110, loop=0)

    marco126 = marco_a()
    noche = fondo_noche()
    manos4 = {i: v.capa_manos(i)[..., 3] > 0 for i in (2, 3, 4, 5)}

    def cuadro(a, i):
        m = None if i not in manos4 else v.dilatar(manos4[i]) & (a[..., 3] > 0)
        return escena(marco126, noche, a, m)

    seq = [cuadro(vic[0], 0), cuadro(vic[1], 1), cuadro(vic[2], 2), cuadro(vic[3], 3)]
    ms = [150, 150, 100, 120]
    for vuelta in range(2):
        seq += [cuadro(a, 4) for a in aire]; ms += [100] * 8
    seq += [cuadro(vic[5], 5), cuadro(vic[6], 6), cuadro(vic[7], 7)]
    ms += [120, 150, 500]
    seq[0].save(OUT / "victoria_con_respiracion.png", save_all=True, append_images=seq[1:], duration=ms, loop=0)
    print("agachada:", (120 + 1600 + 120) / 1000, "s | total", sum(ms) / 1000, "s")


if __name__ == "__main__":
    bocetos()
    animaciones()
