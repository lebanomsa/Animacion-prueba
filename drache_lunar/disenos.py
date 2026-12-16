"""Drache, Año Nuevo Lunar: catálogo de piezas nuevas y seis conjuntos de rediseño sobre el fotograma 0 del reposo.

Las piezas se dibujan con código, píxel a píxel, en capas separadas con el contorno negro de 1 px del sprite. Las coordenadas
se dan en píxeles del sprite (0..170, 0..200); el lienzo tiene márgenes (ML, MT...) para las piezas que salen de la silueta.
Algunas capas van detrás del sprite (chal) y otras se recortan a una zona del sprite (anillos de los cuernos).

Piezas:
  1 peonía con cadenita       2 borla con nudo chino      3 faldón en punta          4 cinta de seda en la muñeca
  5 anillos en los cuernos    6 collar de monedas         7 farolillo flotante       8 horquilla con flecos
  9 ristra de petardos       10 chal de seda (detrás)    11 nubes doradas a los pies 12 abanico en la mano
 13 lazo en la cola          14 sobre rojo en la mano
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "drache"))
sys.path.insert(0, str(HERE))
import hoja          # noqa: E402
import propuestas    # noqa: E402
import rediseno as rd  # noqa: E402
from rediseno import (Capa, disco, R_LUZ, R_BASE, R_SOMBRA, R_OSC, ORO_LUZ, ORO, ORO_SOMBRA)  # noqa: E402

ML, MR, MT, MB = 26, 30, 4, 16
SW, SH = 170, 201
CW, CH = SW + ML + MR, SH + MT + MB
NUBE = ((255, 250, 228), (246, 214, 128), (200, 140, 40))
ROJO = (R_LUZ, R_BASE, R_SOMBRA, R_OSC)
F = "/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf"


def o(x, y):
    return x + ML, y + MT


def capa():
    return Capa(CW, CH)


def mascara(dibujar):
    im = Image.new("L", (CW, CH), 0)
    dibujar(ImageDraw.Draw(im))
    return np.array(im) > 0


def sombrear(c, m, rampa, cortes=(0.7, 1.35)):
    """Rellena la máscara con luz arriba-izquierda y sombra abajo-derecha; el borde inferior/derecho toma el tono más oscuro."""
    ys, xs = np.where(m)
    if not len(ys): return
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    u = (xs - x0) / max(1, x1 - x0) + (ys - y0) / max(1, y1 - y0)
    abajo = np.zeros_like(m); abajo[:-1] = m[1:]
    dcha = np.zeros_like(m); dcha[:, :-1] = m[:, 1:]
    borde = m & (~abajo | ~dcha)
    for y, x, uu in zip(ys, xs, u):
        col = rampa[0] if uu < cortes[0] else rampa[1] if uu < cortes[1] else rampa[2]
        if borde[y, x] and len(rampa) > 3 and uu > 0.6: col = rampa[3]
        c.px(x, y, col)


def moneda(c, cx, cy, r):
    disco(c, cx, cy, r, ORO_SOMBRA)
    disco(c, cx - 0.3, cy - 0.3, r - 0.9, ORO)
    c.px(cx - r + 1.4, cy - r + 1.4, ORO_LUZ)
    c.px(cx, cy, R_OSC)
    if r >= 3:
        c.px(cx + 1, cy, R_OSC); c.px(cx, cy + 1, R_OSC); c.px(cx + 1, cy + 1, R_OSC)


# ---------------------------------------------------------------- piezas (cada una devuelve lista de (capa, modo))
# modo: "delante", "detras" o ("recorte", máscara) para limitar la capa a una zona del sprite


def p_peonia(spr):
    fl, cad = rd.flor(CW, CH, *o(80, 70))
    return [(cad, "delante"), (fl, "delante")]


def p_borla(spr):
    return [(rd.borla(CW, CH, *o(22, 78), largo=24), "delante")]


def p_faldon(spr):
    return [(rd.faldon(CW, CH, *o(70, 174)), "delante")]


def p_cinta(spr):
    return [(rd.cinta(CW, CH, *o(126, 150), largo=52, onda=10, ancho=9), "delante")]


def mascara_cuernos(spr):
    a = np.array(spr)
    op = a[..., 3] > 10
    m = np.zeros(op.shape, bool)
    for c in propuestas.CUERNOS.values():
        m |= (a[..., :3] == c).all(-1) & op
    full = np.zeros((CH, CW), bool)
    full[MT:MT + a.shape[0], ML:ML + a.shape[1]] = m
    return full


def p_anillos(spr, rampa=(ORO_LUZ, ORO, ORO_SOMBRA)):
    """Tres anillos en cada cuerno recto, perpendiculares a la dirección local del cuerno y 1 px más anchos que él."""
    cu = mascara_cuernos(spr)
    rectos = cu.copy()
    rectos[o(0, 56)[1]:] = False
    izq = rectos.copy(); izq[:, o(58, 0)[0]:] = False; izq[:, :o(44, 0)[0]] = False
    der = rectos.copy(); der[:, :o(68, 0)[0]] = False; der[o(0, 44)[1]:] = False
    c = capa()
    YY, XX = np.mgrid[0:CH, 0:CW]
    for parte, filas in ((izq, (12, 24, 36)), (der, (10, 20, 30))):
        ancho = parte.copy()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ancho |= np.roll(np.roll(parte, dy, 0), dx, 1)
        for fy in filas:
            yr = o(0, fy)[1]
            ys = [y for y in range(yr - 5, yr + 6) if parte[y].any()]
            xc = np.array([np.where(parte[y])[0].mean() for y in ys])
            pend = np.polyfit(ys, xc, 1)[0]          # dx/dy del eje del cuerno
            x0 = np.interp(yr, ys, xc)
            n = math.hypot(pend, 1)
            proy = ((XX - x0) * pend + (YY - yr)) / n
            for k, col in enumerate(rampa):
                m = ancho & (proy >= k) & (proy < k + 1)
                for y, x in zip(*np.where(m)): c.px(x, y, col)
    return [(c, "delante")]


def p_collar(spr):
    c = capa()
    x0, x1, ybase, caida = 53, 71, 86, 4
    pts = []
    for x in range(x0, x1 + 1):
        t = (x - (x0 + x1) / 2) / ((x1 - x0) / 2)
        y = ybase + caida * (1 - t * t)
        c.px(*o(x, y), ORO_SOMBRA); pts.append((x, y))
    for x, r in ((56, 2.2), (62, 3.0), (68, 2.2)):
        y = ybase + caida * (1 - ((x - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2)
        c.px(*o(x, y + 1), ORO)
        moneda(c, *o(x, y + 2 + r), r)
    return [(c, "delante")]


def p_farolillo(spr, cx=150, cy=112):
    c = capa()
    X, Y = o(cx, cy)
    rx, ry = 7, 6
    for y in range(Y - ry, Y + ry + 1):
        hw = rx * math.sqrt(max(0.0, 1 - ((y - Y) / (ry + 0.5)) ** 2))
        for x in range(int(round(X - hw)), int(round(X + hw)) + 1):
            rel = (x - X) / rx
            col = R_LUZ if rel < -0.45 else R_BASE if rel < 0.35 else R_SOMBRA
            c.px(x, y, col)
        for s in (-1, 1):
            c.px(X + s * round(hw * 0.5), y, R_OSC)
    c.px(X - 4, Y - 2, (255, 150, 150)); c.px(X - 4, Y - 1, (255, 150, 150))
    for dx in range(-3, 4):
        c.px(X + dx, Y - ry - 1, ORO_LUZ if dx < 1 else ORO); c.px(X + dx, Y - ry, ORO if dx < 1 else ORO_SOMBRA)
        c.px(X + dx, Y + ry, ORO if dx < 1 else ORO_SOMBRA); c.px(X + dx, Y + ry + 1, ORO_SOMBRA)
    for k in range(2, 6): c.px(X, Y - ry - k, ORO_SOMBRA)
    c.px(X - 1, Y - ry - 6, ORO); c.px(X + 1, Y - ry - 6, ORO); c.px(X, Y - ry - 7, ORO_LUZ)
    c.px(X, Y + ry + 2, ORO); c.px(X, Y + ry + 3, ORO_LUZ)
    for dx in range(-2, 3):
        for i in range(6):
            c.px(X + dx, Y + ry + 4 + i, R_BASE if (dx + i) % 2 == 0 else R_SOMBRA)
    return [(c, "delante")]


def p_horquilla(spr):
    c = capa()
    X, Y = o(65, 47)
    disco(c, X, Y, 2.6, ORO)
    c.px(X - 1, Y - 1, ORO_LUZ); c.px(X, Y, R_BASE); c.px(X + 1, Y + 1, ORO_SOMBRA)
    for k in range(1, 4): c.px(X - 2 - k, Y + 2 + k // 2, ORO_SOMBRA)
    for dx, largo in ((3, 12), (7, 9)):
        x = X + dx
        for i in range(largo):
            y = Y + 1 + i
            c.px(x, y, ORO if i % 4 else ORO_LUZ)
        c.px(x, Y + 1 + largo, R_BASE); c.px(x, Y + 2 + largo, R_SOMBRA)
    for i in range(1, 4): c.px(X + 2 + i, Y + 1, ORO_SOMBRA)
    return [(c, "delante")]


def p_petardos(spr, x0=12, y0=76, n=6):
    c = capa()
    X, Y = o(x0, y0)
    largo = n * 4 + 3
    for i in range(largo): c.px(X, Y + i, ORO_SOMBRA)
    c.px(X - 1, Y - 1, ORO); c.px(X, Y - 1, ORO_LUZ); c.px(X + 1, Y - 1, ORO)
    for i in range(n):
        y = Y + 3 + i * 4
        lado = -1 if i % 2 == 0 else 1
        for j in range(6):
            x = X + lado * (1 + j)
            yy = y + (j // 3)
            filas = (R_LUZ, R_BASE, R_SOMBRA)
            for r, col in enumerate(filas):
                if j == 2: col = ORO if r < 2 else ORO_SOMBRA
                if j == 5: col = ORO_LUZ if r == 0 else ORO
                c.px(x, yy + r, col)
    # el último, encendido
    chispa = capa()
    yb = Y + largo
    for dx, dy, col in ((0, 1, ORO_LUZ), (0, 2, (255, 255, 230)), (-1, 2, ORO), (1, 2, ORO), (0, 3, ORO), (-2, 3, ORO_LUZ), (2, 1, ORO_LUZ), (-2, 0, ORO)):
        chispa.px(X + dx, yb + dy, col)
    return [(c, "delante"), (chispa, "sin_contorno")]


def bezier(p, t):
    p0, p1, p2, p3 = [np.array(q, float) for q in p]
    t = t[:, None]
    return (1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * p1 + 3 * (1 - t) * t ** 2 * p2 + t ** 3 * p3


def banda(c, puntos, ancho0, ancho1, giros=1.2, fase=0.6, rampa=ROJO, dorso=(R_SOMBRA, R_OSC)):
    """Banda de tela a lo largo de una curva de Bézier, con ancho variable y giros que muestran el revés más oscuro."""
    t = np.linspace(0, 1, 500)
    P = bezier(puntos, t)
    d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    N = np.stack([-d[:, 1], d[:, 0]], 1)
    cosg = np.cos(2 * math.pi * giros * t + fase)
    hw = (ancho0 + (ancho1 - ancho0) * t) / 2 * (0.35 + 0.65 * np.abs(cosg))
    hw = np.maximum(hw, 1.0)
    x0, y0 = np.floor(P.min(0) - max(ancho0, ancho1)).astype(int)
    x1, y1 = np.ceil(P.max(0) + max(ancho0, ancho1)).astype(int)
    ys, xs = np.mgrid[max(0, y0):min(CH, y1), max(0, x0):min(CW, x1)]
    q = np.stack([xs.ravel(), ys.ravel()], 1).astype(float)
    for k0 in range(0, len(q), 4000):
        qq = q[k0:k0 + 4000]
        dist = np.linalg.norm(qq[:, None, :] - P[None], axis=2)
        j = dist.argmin(1)
        s = ((qq - P[j]) * N[j]).sum(1) / hw[j]
        along = np.abs(((qq - P[j]) * d[j]).sum(1))
        dentro = (np.abs(s) <= 1.0) & (along < 1.0)
        for (x, y), ss, jj in zip(qq[dentro].astype(int), s[dentro], j[dentro]):
            if cosg[jj] < 0:
                col = dorso[0] if ss < 0.1 else dorso[1]
            else:
                col = rampa[0] if ss < -0.4 else rampa[1] if ss < 0.45 else rampa[2]
            c.px(x, y, col)


def p_chal(spr, rampa=ROJO):
    c = capa()
    izq = [o(38, 92), o(4, 60), o(-24, 120), o(-14, 196)]
    der = [o(92, 90), o(132, 70), o(112, 140), o(126, 198)]
    banda(c, izq, 5, 9, giros=1.1, fase=0.2, rampa=rampa)
    banda(c, der, 5, 9, giros=1.1, fase=2.4, rampa=rampa)
    return [(c, "detras")]


def nube(c, cx, cy, espejo=False):
    """Nube auspiciosa (xiangyun): tres lóbulos con espiral y una cola larga y fina."""
    s = -1 if espejo else 1
    lobulos = ((0, 0, 3.0), (5, -2.6, 4.0), (10, -0.6, 3.2))
    def dib(d):
        for dx, dy, r in lobulos:
            d.ellipse((cx + s * dx - r, cy + dy - r, cx + s * dx + r, cy + dy + r), fill=255)
        cola = [(cx + s * 9, cy + 1), (cx + s * 24, cy + 2), (cx + s * 25, cy + 3), (cx + s * 8, cy + 3)]
        d.polygon(cola, fill=255)
        d.rectangle((min(cx, cx + s * 10), cy, max(cx, cx + s * 10), cy + 3), fill=255)
    m = mascara(dib)
    sombrear(c, m, NUBE, cortes=(0.45, 1.2))
    for dx, dy, r in lobulos:
        pasos = 12 if r > 3.5 else 8
        for k in range(pasos):
            a = math.pi * 0.9 + k / (pasos - 1) * 1.6 * math.pi
            rr = (r - 1.2) * (1 - 0.55 * k / pasos)
            c.px(cx + s * dx + s * rr * math.cos(a), cy + dy + rr * math.sin(a), NUBE[2])


def p_nubes(spr):
    c = capa()
    nube(c, *o(6, 198))
    nube(c, *o(128, 198), espejo=True)
    nube(c, *o(60, 204))
    return [(c, "delante")]


def p_abanico(spr, cx=24, cy=122, r=18, a0=168, a1=282, papel=ROJO):
    c = capa()
    X, Y = o(cx, cy)
    pliegues = 8
    for y in range(Y - r - 1, Y + 2):
        for x in range(X - r - 1, X + r + 2):
            dx, dy = x - X, y - Y
            d = math.hypot(dx, dy)
            ang = math.degrees(math.atan2(dy, dx)) % 360
            if not (a0 <= ang <= a1) or d > r: continue
            k = int((ang - a0) / (a1 - a0) * pliegues)
            if d < 6:
                f = (ang - a0) / (a1 - a0) * pliegues
                if abs(f - round(f)) < 0.18 * (6 / max(d, 1)): c.px(x, y, ORO_SOMBRA)
                continue
            col = papel[1] if k % 2 == 0 else papel[2]
            if d >= r - 2: col = ORO if k % 2 == 0 else ORO_SOMBRA
            c.px(x, y, col)
    # flor de ciruelo dorada en el papel
    fx, fy = X + int((r - 7) * math.cos(math.radians(225))), Y + int((r - 7) * math.sin(math.radians(225)))
    for dx, dy in ((0, -1), (-1, 0), (1, 0), (0, 1), (-1, 1), (1, 1)): c.px(fx + dx, fy + dy, ORO)
    c.px(fx, fy, ORO_LUZ)
    for k in range(pliegues + 1):
        ang = math.radians(a0 + (a1 - a0) * k / pliegues)
        for rr in range(1, 6): c.px(X + rr * math.cos(ang), Y + rr * math.sin(ang), ORO_SOMBRA)
    c.px(X, Y, ORO_LUZ)
    return [(c, "delante")]


def p_lazo(spr, cx=24, cy=165):
    c = capa()
    X, Y = o(cx, cy)
    for poly in ([(X, Y), (X - 8, Y - 5), (X - 9, Y + 3)], [(X, Y), (X + 8, Y - 6), (X + 9, Y + 2)]):
        m = mascara(lambda d, p=poly: d.polygon(p, fill=255))
        sombrear(c, m, ROJO)
    for poly in ([(X - 1, Y + 1), (X - 5, Y + 11), (X - 2, Y + 11)], [(X + 1, Y + 1), (X + 5, Y + 12), (X + 2, Y + 12)]):
        m = mascara(lambda d, p=poly: d.polygon(p, fill=255))
        sombrear(c, m, ROJO)
    disco(c, X, Y, 1.6, R_SOMBRA); c.px(X - 1, Y - 1, R_BASE)
    return [(c, "delante")]


def p_sobre(spr, x0=148, y0=121):
    c = capa()
    X, Y = o(x0, y0)
    w, h = 9, 13
    for y in range(Y, Y + h):
        for x in range(X, X + w):
            col = R_LUZ if x == X else R_SOMBRA if x == X + w - 1 else R_BASE
            c.px(x, y, col)
    for i in range(5):
        c.px(X + i, Y + 2 + i // 2 + i % 2, R_OSC if i < 4 else R_OSC)
        c.px(X + w - 1 - i, Y + 2 + i // 2 + i % 2, R_OSC)
    moneda(c, X + 4, Y + 8, 2.2)
    return [(c, "delante")]


PIEZAS = {
    1: ("Peonía con cadenita", p_peonia),
    2: ("Borla con nudo chino", p_borla),
    3: ("Faldón en punta", p_faldon),
    4: ("Cinta de seda", p_cinta),
    5: ("Anillos en los cuernos", p_anillos),
    6: ("Collar de monedas", p_collar),
    7: ("Farolillo flotante", p_farolillo),
    8: ("Horquilla con flecos", p_horquilla),
    9: ("Ristra de petardos", p_petardos),
    10: ("Chal de seda", p_chal),
    11: ("Nubes doradas", p_nubes),
    12: ("Abanico", p_abanico),
    13: ("Lazo en la cola", p_lazo),
    14: ("Sobre rojo", p_sobre),
}

CONJUNTOS = [
    ("1. Fiesta de farolillos", "A", [7, 8, 2, 13], {}),
    ("2. Fortuna", "D", [5, 6, 14, 3], {}),
    ("3. Petardos", "A", [9, 1, 4], {}),
    ("4. Diosa celestial", "B", [10, 11, 8], {}),
    ("5. Abanico de fuego", "C", [12, 5, 13], {}),
    ("6. Todo a la vez (para ver el límite)", "A", [10, 7, 6, 1, 11, 5], {5: dict(rampa=(R_LUZ, R_BASE, R_SOMBRA))}),
]
NOMBRE_PALETA = {"A": "rojo imperial", "B": "jade y oro", "C": "cabra de fuego", "D": "laca negra y oro"}


def sprite_paleta(img, clave):
    s = propuestas.aplicar(img, propuestas.PROPUESTAS[clave])
    return s


def limpiar(cap, minimo=3):
    """Quita grupos de menos de `minimo` píxeles (restos del muestreo) para que no salgan puntos negros sueltos."""
    m = cap.masc()
    lab, n = propuestas.componentes(m)
    tam = np.bincount(lab.ravel(), minlength=n + 1)
    for k in range(1, n + 1):
        if tam[k] < minimo: cap.a[lab == k] = 0


def componer(spr_pal, spr_orig, piezas, opciones=None):
    """spr_pal: sprite ya recoloreado; spr_orig: original (para máscaras por color)."""
    opciones = opciones or {}
    detras, delante = [], []
    for n in piezas:
        for cap, modo in PIEZAS[n][1](spr_orig, **opciones.get(n, {})):
            if modo != "sin_contorno":
                limpiar(cap)
                cap.contorno()
            (detras if modo == "detras" else delante).append(cap)
    lienzo = Image.new("RGBA", (CW, CH), (0, 0, 0, 0))
    for cap in detras: lienzo.alpha_composite(cap.imagen())
    lienzo.alpha_composite(spr_pal, (ML, MT))
    for cap in delante: lienzo.alpha_composite(cap.imagen())
    return lienzo


def fuente(t, peso):
    f = ImageFont.truetype(F, t); f.set_variation_by_axes([peso]); return f


def hoja_conjuntos(salida, escala=3):
    img = hoja.fotogramas("idle")[0][0]
    tw, th = CW * escala + 30, CH * escala + 110
    top = 100
    lienzo = Image.new("RGB", (3 * tw, top + 2 * th), (14, 14, 24))
    d = ImageDraw.Draw(lienzo)
    d.text((24, 16), "Drache · seis rediseños para el Año Nuevo Lunar 2027", font=fuente(30, 700), fill=(255, 226, 150))
    d.text((24, 58), "Cada conjunto combina piezas nuevas del catálogo (números entre corchetes) con una de las paletas. Un solo fotograma, sin animar.",
           font=fuente(16, 400), fill=(190, 190, 210))
    for i, (titulo, pal, piezas, opc) in enumerate(CONJUNTOS):
        x0, y0 = (i % 3) * tw, top + (i // 3) * th
        r = componer(sprite_paleta(img, pal), img, piezas, opc)
        fondo = Image.new("RGBA", r.size, (28, 24, 40, 255)); fondo.alpha_composite(r)
        lienzo.paste(fondo.resize((CW * escala, CH * escala), Image.NEAREST).convert("RGB"), (x0 + 15, y0))
        d.text((x0 + 15, y0 + CH * escala + 8), titulo, font=fuente(22, 700), fill=(255, 255, 255))
        d.text((x0 + 15, y0 + CH * escala + 40), f"paleta {NOMBRE_PALETA[pal]}", font=fuente(16, 400), fill=(255, 210, 120))
        lista = " · ".join(f"[{n}] {PIEZAS[n][0].lower()}" for n in piezas)
        for k, linea in enumerate(propuestas.partir(d, lista, fuente(15, 400), CW * escala)):
            d.text((x0 + 15, y0 + CH * escala + 62 + 19 * k), linea, font=fuente(15, 400), fill=(190, 190, 210))
    lienzo.save(salida)
    return lienzo.size


def hoja_catalogo(salida, escala=5):
    img = hoja.fotogramas("idle")[0][0]
    A = sprite_paleta(img, "A")
    base = componer(A, img, [])
    paneles = []
    for n, (nombre, fn) in PIEZAS.items():
        pal = "D" if n == 5 else "A"
        con = componer(sprite_paleta(img, pal), img, [n])
        sin = componer(sprite_paleta(img, pal), img, [])
        dif = (np.array(con) != np.array(sin)).any(-1)
        ys, xs = np.where(dif)
        m = 6
        caja = (max(0, xs.min() - m), max(0, ys.min() - m), min(CW, xs.max() + m + 1), min(CH, ys.max() + m + 1))
        if n == 10: caja = (0, MT + 50, ML + 75, MT + 200)        # el chal entero no cabe ampliado: se muestra el lado izquierdo
        rec = con.crop(caja)
        fondo = Image.new("RGBA", rec.size, (28, 24, 40, 255)); fondo.alpha_composite(rec)
        paneles.append((n, nombre, fondo))
    # escala por panel para que quepan en celdas de 300x300
    celda = 300
    cols = 5
    filas = math.ceil(len(paneles) / cols)
    lienzo = Image.new("RGB", (cols * (celda + 20) + 20, 100 + filas * (celda + 60)), (14, 14, 24))
    d = ImageDraw.Draw(lienzo)
    d.text((24, 16), "Catálogo de piezas nuevas", font=fuente(30, 700), fill=(255, 226, 150))
    d.text((24, 58), "Cada pieza aislada sobre Drache (paleta A; los anillos sobre la D para que se vean). Se pueden combinar libremente.",
           font=fuente(16, 400), fill=(190, 190, 210))
    for i, (n, nombre, im) in enumerate(paneles):
        x0, y0 = 20 + (i % cols) * (celda + 20), 100 + (i // cols) * (celda + 60)
        e = max(1, min(8, celda // max(im.size)))
        g = im.resize((im.width * e, im.height * e), Image.NEAREST).convert("RGB")
        d.rectangle((x0, y0, x0 + celda, y0 + celda), fill=(28, 24, 40))
        lienzo.paste(g, (x0 + (celda - g.width) // 2, y0 + (celda - g.height) // 2))
        d.text((x0, y0 + celda + 8), f"[{n}] {nombre}", font=fuente(19, 700), fill=(255, 255, 255))
    lienzo.save(salida)
    return lienzo.size


if __name__ == "__main__":
    print(hoja_conjuntos(HERE / "rediseno_conjuntos.png"))
    print(hoja_catalogo(HERE / "rediseno_catalogo.png"))
