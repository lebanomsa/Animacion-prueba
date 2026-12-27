"""Reposo desde el frame 1 del rediseño v3, con las medidas del reposo original y movimiento secundario.

  cuerpo      control por puntos (thin plate spline) con el desplazamiento medido en la original
  piezas      flequillo, borlas del adorno, colgantes del top y cordones del short, con retraso propio
Uso: python drache_an/reposo_detalles.py   (después de reposo_1frame.py, cuya hoja usa para comparar)
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "drache"))
import hoja

BASE = np.array(Image.open(R / "referencias/drache_an_idle_v3.png").convert("RGBA").crop((0, 0, 256, 256)))
ESC = 1.26                                             # px del rediseño por cada px de la hoja original
PERFIL = [0, .18, .55, .9, 1, .9, .55, .18]            # ciclo del cuerpo medido en la original (máximo en el cuadro 5)


def ciclo(v, t):
    """Valor de la secuencia periódica v en el instante t (admite fracciones)."""
    i = int(np.floor(t)) % len(v)
    f = t - np.floor(t)
    return v[i] * (1 - f) + v[(i + 1) % len(v)] * f


# ------------------------------------------------------------------ cuerpo
# (x, y del rediseño, dx, dy máximos en px de la original, retraso en cuadros)
PUNTOS = [
    # cabeza: las puntas de los cuernos se mueven más que la cara (la cabeza se inclina)
    (101, 6, -5, 0, 0), (103, 30, -4.3, 0, 0), (106, 52, -3.2, 0, 0), (150, 6, -7, -1, 0), (148, 30, -5.5, -.6, 0), (138, 58, -3.8, 0, 0),
    (55, 82, -3, 2.5, 0), (68, 56, -3, 1.5, 0), (68, 96, -2.5, 2.5, 0), (90, 62, -3, .5, 0), (158, 92, -2.8, 1, 0), (155, 74, -3, .5, 0),
    (122, 62, -3, 0, 0), (112, 85, -2, 0, 0), (129, 86, -2, 0, 0), (119, 103, -1, 1, 0), (122, 112, -.8, .5, 0),
    # mechones largos: la punta sigue al pecho, con retraso
    (92, 118, -1.5, .5, .4), (97, 135, -.5, -1, .8), (96, 155, 0, -2, 1), (150, 125, -.5, -1, .5), (152, 170, 0, -1.5, 1),
    # hombros y pecho (respiración)
    (82, 122, -.4, -.6, 0), (155, 122, 0, -.6, 0), (110, 143, .8, -3, 0), (142, 141, 0, -2.3, 0), (126, 156, 0, -2.5, 0), (108, 163, .3, -2, 0),
    (150, 162, .3, -1.8, 0),
    # vientre, cadera, piernas y cola: casi quietos
    (134, 180, 2, -1, 0), (105, 192, 1.5, 0, 0), (130, 198, 1.5, 0, 0), (158, 192, 1.5, 0, 0), (95, 225, 1, 0, 0), (155, 228, 1, 0, 0),
    (98, 255, 0, 0, 0), (150, 255, 0, 0, 0), (75, 210, 2, 1, 0), (52, 245, 1.5, 1, 0), (172, 230, 1.2, 0, 0), (186, 225, 1.2, 0, 0),
    # brazo izquierdo
    (52, 163, 0, -.6, 0), (66, 141, 0, -1, 0), (63, 167, 0, -1, 0),
    # garra izquierda: nudillos casi quietos, puntas que se estiran (medido por la forma, no solo por la posición)
    (84, 162, 0, -1, 0), (90, 170, 0, -1.2, 0), (83, 176, 0, -1, 0),
    (87, 150, -1.3, -3.4, 0), (89, 142, -3.4, -6, 0),          # índice
    (79, 154, -.6, -2.9, 0), (74, 149, -.9, -5.6, 0),          # segundo dedo
    (79, 167, -1.9, -1.2, 0), (72, 168, -4.4, -.8, 0),         # tercero
    (80, 174, -2.6, -2.4, 0), (75, 180, -4.8, -4.2, .25),      # cuarto
    (100, 164, -.3, -1.6, 0), (110, 159, 0, -2.6, 0),          # pulgar
    # brazo derecho: sube desde el codo
    (162, 155, .7, -1.8, 0), (180, 172, 1.8, -3.6, 0), (196, 184, 2.8, -5, 0), (208, 188, 3, -5.2, 0), (214, 196, 3.2, -5, 0),
    # dedos: la mano gira sobre la muñeca; anular y meñique se recogen en la parte baja del ciclo
    (222, 180, 2, -5.6, 0), (232, 171, .8, -5.5, 0),          # pulgar
    (232, 188, 3, -6, 0), (251, 190, .8, -6.6, .25),          # índice (sin salirse de la celda)
    (232, 198, 4, -5.6, 0), (245, 209, 4.6, -6, .35),         # medio
    (222, 205, 4, -4.4, 0), (224, 218, 5, -3, .5),            # anular
    (212, 205, 3.6, -4.4, 0), (208, 217, 4.4, -2.6, .5),      # meñique
    # bordes fijos del lienzo
    (0, 0, 0, 0, 0), (255, 0, 0, 0, 0), (0, 255, 0, 0, 0), (255, 255, 0, 0, 0), (0, 128, 0, 0, 0), (200, 0, 0, 0, 0), (200, 255, 0, 0, 0),
    (255, 128, 0, 0, 0), (40, 0, 0, 0, 0),
]


def tps(pts, val, q, lam=0.01):                         # con 3.0 el movimiento quedaba hasta 6 px corto
    def U(a, b):
        r2 = ((a[:, None] - b[None]) ** 2).sum(-1)
        return 0.5 * r2 * np.log(r2 + 1e-9)
    n = len(pts)
    P = np.c_[np.ones(n), pts]
    A = np.block([[U(pts, pts) + lam * np.eye(n), P], [P.T, np.zeros((3, 3))]])
    sol = np.linalg.solve(A, np.r_[val, np.zeros((3, 2))])
    return U(q, pts) @ sol[:n] + np.c_[np.ones(len(q)), q] @ sol[n:]


def scale2x(a):
    """EPX: amplía x2 sin colores nuevos y redondeando las diagonales."""
    p = np.pad(a, ((1, 1), (1, 1), (0, 0)), mode="edge")
    e = p[1:-1, 1:-1]; b = p[:-2, 1:-1]; d = p[1:-1, :-2]; f = p[1:-1, 2:]; h = p[2:, 1:-1]
    eq = lambda x, y: (x == y).all(-1)
    out = np.repeat(np.repeat(a, 2, 0), 2, 1)
    for (oy, ox), c in {(0, 0): eq(d, b) & ~eq(b, f) & ~eq(d, h), (0, 1): eq(b, f) & ~eq(b, d) & ~eq(f, h),
                        (1, 0): eq(d, h) & ~eq(d, b) & ~eq(h, f), (1, 1): eq(h, f) & ~eq(d, h) & ~eq(b, f)}.items():
        src = {(0, 0): d, (0, 1): f, (1, 0): d, (1, 1): f}[(oy, ox)]
        out[oy::2, ox::2][c] = src[c]
    return out


# zonas con detalle fino que se mueven en bloque (centro x, y, radio x, y): así no cambian de forma entre cuadros
RIGIDAS = [(118, 91, 12, 13),        # ojos, nariz y boca
           (98, 68, 11, 10),         # flor del adorno
           (116, 136, 10, 8),        # bordado izquierdo
           (140, 133, 9, 9),         # bordado derecho
           (120, 117, 8, 6)]         # nudo del cuello


def deformar(img, t):
    p = np.array([(x, y) for x, y, *_ in PUNTOS], float)
    d = np.array([(dx * ESC * ciclo(PERFIL, t - l), dy * ESC * ciclo(PERFIL, t - l)) for _, _, dx, dy, l in PUNTOS])
    if np.abs(d).max() < 1e-6:
        return img
    yy, xx = np.mgrid[0:256, 0:256]
    q = np.c_[xx.ravel(), yy.ravel()].astype(float)
    inv = tps((p + d) / 256, -d, q / 256)              # mapeo inverso: de cada píxel de salida a su origen
    src = q + inv
    g = scale2x(scale2x(img))
    ix = np.clip(np.floor(src[:, 0] * 4 + 1.5).astype(int), 0, 1023)
    iy = np.clip(np.floor(src[:, 1] * 4 + 1.5).astype(int), 0, 1023)
    out = g[iy, ix].reshape(256, 256, 4).copy()
    yy, xx = np.mgrid[0:256, 0:256]
    centros = np.array([(c[0], c[1]) for c in RIGIDAS], float)
    mov = tps(p / 256, d, centros / 256)
    for (cx, cy, rx, ry), (mx, my) in zip(RIGIDAS, mov):
        mx, my = int(np.floor(mx + 0.5)), int(np.floor(my + 0.5))
        ys, xs = np.nonzero(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1)
        out[ys + my, xs + mx] = img[ys, xs]
    return out


# ------------------------------------------------------------------ piezas
def rgb(a):
    return [a[..., i].astype(int) for i in range(3)]


def mecer(img, mascara, y0, y1, amp):
    """Desplaza en horizontal los píxeles de `mascara`: 0 en la raíz (y0) y `amp` px en la punta (y1)."""
    out = img.copy()
    movidos = []
    for y in range(256):
        xs = np.nonzero(mascara[y])[0]
        s = int(round(amp * min(max((y - y0) / (y1 - y0), 0), 1)))
        if not len(xs) or not s:
            continue
        paso = -1 if s > 0 else 1
        for x in xs:                                    # tapar el hueco con el píxel vecino que no es de la pieza
            k = x + paso
            while 0 < k < 255 and mascara[y, k]:
                k += paso
            out[y, x] = img[y, k]
        movidos.append((y, xs, s))
    for y, xs, s in movidos:
        out[y, xs + s] = img[y, xs]
    return out


def caja(x0, y0, x1, y1):
    m = np.zeros((256, 256), bool); m[y0:y1, x0:x1] = True
    return m


def flequillo(img, t):
    r, g, b = rgb(BASE)
    m = (caja(110, 70, 132, 80) | caja(116, 80, 124, 90)) & (r > 165) & (g > 128) & (b > 85) & (r - b > 25)    # sin tocar los ojos
    return mecer(img, m, 70, 88, ciclo([0, 1, 2, 1.4, 0, -1, -2, -1.4], t))


def borlas_pelo(img, t):
    r, g, b = rgb(BASE)
    m = caja(89, 77, 102, 99) & (((r > 70) & (g < 45) & (b < 45)) | ((r > 150) & (g > 90) & (b < 90)))
    return mecer(img, m, 77, 93, ciclo([0, 0, -1, -2, -1, 0, 2, 1.4], t))


def colgantes(img, t):
    r, g, b = rgb(BASE)
    oro = ((r > 150) & (g > 0.5 * r) & (b < 0.38 * r)) | ((r > 220) & (g > 180))
    for k, (x0, y0, x1, y1) in enumerate([(104, 167, 109, 173), (113, 163, 118, 169), (123, 160, 128, 166), (132, 156, 137, 162),
                                          (141, 159, 146, 165), (147, 162, 153, 168)]):
        m = caja(x0, y0, x1, y1) & oro
        img = mecer(img, m, y0 - 1, y1 - 2, ciclo([0, -1, 0, 1, 2, 1.6, 1, .6], t - 0.15 * k))     # cada gota un poco después
    return img


BORDE = ([200, 208, 215, 220, 225, 230, 235, 241], [158, 159.5, 161, 162, 163.5, 165.5, 167, 168])   # borde del cuerpo junto a los cordones


CORDONES = (   # (puntos del nudo a la cuenta, caja de cuenta y borla en el cuadro base, retraso, fuerza)
    ([(160, 208), (163, 211), (166, 214.5), (169, 219), (171.5, 223)], (168, 222, 178, 239), 0, 1.0),
    ([(158.5, 200), (163, 203.5), (168, 207), (173.5, 210.5), (178, 213.5), (181.5, 216)], (179, 215, 190, 233), 1, 0.85))


def borla(k):
    """Píxeles de la cuenta y la borla del cordón k, tomados del cuadro base."""
    bx0, by0, bx1, by1 = CORDONES[k][1]
    return [(x, y, BASE[y, x].copy()) for y in range(by0, by1) for x in range(bx0, bx1) if BASE[y, x, 3] > 10 and x > np.interp(y, *BORDE)]


def pintar_cordon(out, k, punta, medio, origen=(0, 0), borde=None, delante=None):
    """Dibuja el cordón k. punta/medio = (dx, dy) del extremo y del tramo central; origen = desplazamiento del lazo;
    borde(y) = hasta dónde llega el muslo; delante = píxeles que tapan el cordón (el brazo)."""
    raiz, (bx0, by0, bx1, by1), _, _ = CORDONES[k]
    borde = borde or (lambda y: np.interp(y - origen[1], *BORDE) + origen[0])
    def poner(x, y, c):
        if 0 <= x < 256 and 0 <= y < 256 and not (delante is not None and delante[y, x]):
            out[y, x] = c
    pts = np.array(raiz, float) + origen
    largo = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    linea = []
    for q in np.linspace(0, largo[-1], 200):
        u = q / largo[-1]
        d = 2 * u * (1 - u) * 2 * np.array(medio) * 0.5 + u * u * np.array(punta)       # curva: la punta va por detrás del tramo alto
        xy = np.array([np.interp(q, largo, pts[:, 0]), np.interp(q, largo, pts[:, 1])]) + d
        pix = (int(np.floor(xy[0] + .5)), int(np.floor(xy[1] + .5)))
        if pix not in linea:
            linea.append(pix)
    for i, (x, y) in enumerate(linea):                                                  # contorno oscuro y después hilo dorado
        if 0 < x < 256 and 0 <= y < 256 and out[y, x - 1, 3] < 10:
            poner(x - 1, y, (58, 12, 8, 255))
        poner(x, y, (250, 214, 62, 255) if (i // 3) % 3 == 0 else (214, 138, 24, 255))
    alto = by1 - by0
    for x, y, c in borla(k):
        f = (y - by0) / alto
        X = int(np.floor(x + origen[0] + punta[0] + 0.3 * (medio[0] - punta[0]) * f + .5))  # redondeo fijo: el "al par" deja filas vacías
        Y = int(np.floor(y + origen[1] + punta[1] + .5))
        X = max(X, int(np.ceil(borde(Y))))                                              # no atraviesa el muslo
        poner(X, Y, c)


def cordones(img, t):
    out = img.copy()
    yy, xx = np.mgrid[0:256, 0:256]
    out[(yy >= 200) & (yy < 241) & (xx > np.interp(yy, *BORDE)) & (xx <= 192)] = 0
    for k, (_, caja_borla, fase, fuerza) in enumerate(CORDONES):
        hueco = min(x - np.interp(y, *BORDE) for x, y, _ in borla(k))                   # lo que recorre hasta tocar el muslo
        toque = -max(hueco, 1) - 1
        claves = [toque * .5, 4, 9, 11, 8, 1, toque, 4]                                 # sale, vuela, vuelve, golpea y rebota
        dx = lambda u: fuerza * ciclo(claves, t - fase * .75 - u)
        punta = (dx(0), -max(dx(0), 0) ** 1.5 / 11)                                     # al abrirse, la borla sube
        medio = (dx(-.9) * .55, -max(dx(-.9), 0) * .18)                                 # el tramo alto se adelanta
        pintar_cordon(out, k, punta, medio)
    return out


# ------------------------------------------------------------------ salida
def original():
    """Los 8 cuadros originales con el mismo encaje que la hoja del rediseño (solo las botas alinean: el collar usa sus tonos)."""
    out = []
    for f in hoja.fotogramas("idle")[0]:
        ax, ay = hoja.ancla(f.crop((0, f.height - 22, f.width, f.height)))
        ay += f.height - 22
        c = Image.new("RGBA", (260, 250))
        c.alpha_composite(f, (round(110 - ax), round(235 - ay)))
        out.append(c.transform((256, 256), Image.AFFINE, (1 / ESC, 0, 17 / ESC, 0, 1 / ESC, 43 / ESC), Image.NEAREST))
    return out


def main():
    cuadros_nuevos = []
    for t in range(8):
        img = BASE                                     # el cuadro 1 pasa por lo mismo: así los cordones se ven igual en los 8
        img = flequillo(img, t); img = borlas_pelo(img, t); img = colgantes(img, t); img = cordones(img, t)
        img = deformar(img, t)
        cuadros_nuevos.append(Image.fromarray(img))
    tira = Image.new("RGBA", (2048, 256))
    for i, c in enumerate(cuadros_nuevos):
        tira.paste(c, (i * 256, 0))
    tira.save(R / "drache_an/drache_an_idle_detalles.png")

    orig = original()
    antes = Image.open(R / "drache_an/drache_an_idle_desde_1frame.png").convert("RGBA")
    gif = []
    for i in range(8):
        c = Image.new("RGBA", (1552, 540), (15, 14, 24, 255))
        d = ImageDraw.Draw(c)
        for k, (titulo, a) in enumerate((("ORIGINAL", orig[i]), ("ANTES (1 frame)", antes.crop((i * 256, 0, i * 256 + 256, 256))),
                                         ("CON DETALLES", cuadros_nuevos[i]))):
            x = k * 520
            d.rectangle((x, 28, x + 511, 539), fill=(31, 27, 43))
            c.alpha_composite(a.resize((512, 512), Image.NEAREST), (x, 28))
            d.text((x + 8, 8), titulo, fill=(255, 224, 144))
        d.text((1470, 8), f"frame {i + 1}/8", fill=(255, 255, 255))
        gif.append(c.convert("RGB"))
    gif[0].save(R / "drache_an/previa_reposo_detalles.gif", save_all=True, append_images=gif[1:], duration=100, loop=0, disposal=1)
    gif[0].save(R / "drache_an/previa_reposo_detalles_lenta.gif", save_all=True, append_images=gif[1:], duration=350, loop=0, disposal=1)


if __name__ == "__main__":
    main()
