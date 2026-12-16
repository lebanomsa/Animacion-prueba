"""Drache, Año Nuevo Lunar: pintura roja sobre la piel (tres estilos), con anillos en los cuernos, chal de seda y farolillo.

La pintura se dibuja como una máscara de trazos en coordenadas del sprite y se recorta a los tres tonos de la piel, así que nunca cae
sobre pelo, ropa, contorno ni líneas interiores. Cada tono de piel se cambia por un tono de rojo (luz, medio, sombra) para que la
pintura conserve el volumen del dibujo original. Sin contorno negro: es pintura, no una pieza encima.

Estilos:
  S1 marcas huadian   flores de ciruelo pequeñas y puntos (inspirado en el maquillaje huadian de mejillas y sienes)
  S2 pinceladas       trazos de pincel que empiezan gruesos y terminan en punta
  S3 nubes y llamas   volutas de nube a lo largo de los brazos y lenguas de fuego en las caderas
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "drache"))
sys.path.insert(0, str(HERE))
import hoja          # noqa: E402
import propuestas    # noqa: E402
import disenos as D  # noqa: E402

PIEL_A_PINTURA = {
    (184, 128, 120): (236, 78, 78),    # luz de la piel
    (152, 104, 80): (196, 30, 40),     # piel media
    (128, 72, 40): (138, 18, 30),      # sombra de la piel
}
SW, SH = 170, 201


class Lienzo:
    def __init__(self):
        self.m = np.zeros((SH, SW), bool)

    def punto(self, x, y, r):
        r = max(r, 0.5)
        for yy in range(int(math.floor(y - r)), int(math.ceil(y + r)) + 1):
            for xx in range(int(math.floor(x - r)), int(math.ceil(x + r)) + 1):
                if 0 <= xx < SW and 0 <= yy < SH and (xx - x) ** 2 + (yy - y) ** 2 <= r * r + 0.15:
                    self.m[yy, xx] = True


def curva(p, n=120):
    t = np.linspace(0, 1, n)
    if len(p) == 2:
        p = [p[0], p[0], p[1], p[1]]
    if len(p) == 3:
        p = [p[0], p[1], p[1], p[2]]
    return D.bezier(p, t), t


def pincelada(L, p, ancho, cola=0.8, entrada=0.12):
    """Trazo de pincel: entra redondo, alcanza el ancho máximo y se afina hasta la punta."""
    P, t = curva(p)
    for (x, y), tt in zip(P, t):
        w = ancho * min(1.0, (tt + 0.05) / entrada) * (1 - tt) ** cola
        L.punto(x, y, max(0.5, w / 2))


def linea(L, p, ancho=1.0):
    P, _ = curva(p)
    for x, y in P: L.punto(x, y, ancho / 2)


def ciruelo(L, cx, cy, r=1.8, petalo=1.0, centro_vacio=True):
    """Flor de ciruelo de cinco pétalos; el centro se deja sin pintar para que se lea como flor."""
    for k in range(5):
        a = -math.pi / 2 + k * 2 * math.pi / 5
        L.punto(cx + r * math.cos(a), cy + r * math.sin(a), petalo)
    if centro_vacio: L.m[int(round(cy)), int(round(cx))] = False


def voluta(L, cx, cy, r, vueltas=1.2, sentido=1, ancho=1.0, inicio=0.0):
    pts = []
    n = 60
    for k in range(n):
        f = k / (n - 1)
        a = inicio + sentido * f * vueltas * 2 * math.pi
        rr = r * (1 - 0.75 * f)
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    for x, y in pts: L.punto(x, y, ancho / 2)


def llama(L, x, y, alto, ancho, curva_x=2.0):
    """Lengua de fuego: pincelada de abajo arriba que empieza ancha y termina en punta curvada."""
    pincelada(L, [(x, y), (x + curva_x * 0.3, y - alto * 0.4), (x - curva_x, y - alto * 0.7), (x + curva_x * 0.5, y - alto)], ancho, cola=1.0, entrada=0.05)


# ------------------------------------------------------------------------------------------------- estilos


def estilo_huadian():
    L = Lienzo()
    ciruelo(L, 62, 72, r=1.7, petalo=0.9)               # mejilla
    L.punto(59, 61, 0.6); L.punto(59, 62, 0.6)        # gota en la sien
    ciruelo(L, 40, 95, r=2.6, petalo=1.3)               # hombro izquierdo
    for i, (x, y) in enumerate(((104, 121), (110, 128), (116, 135))):
        L.punto(x, y, 1.0 if i != 1 else 1.4)           # tres puntos en el brazo derecho
    ciruelo(L, 47, 172, r=2.2, petalo=1.1)              # muslo izquierdo
    ciruelo(L, 86, 175, r=2.2, petalo=1.1)              # muslo derecho
    L.punto(68, 146, 0.8)                               # punto bajo el ombligo
    return L


def estilo_pinceladas():
    L = Lienzo()
    pincelada(L, [(57, 70), (61, 69), (66, 70)], 2.2)                     # mejilla, dos trazos
    pincelada(L, [(58, 74), (62, 73), (67, 74)], 1.8)
    pincelada(L, [(32, 90), (40, 88), (48, 96), (52, 106)], 4.5)           # hombro izquierdo, curva grande
    for k in range(3):                                                    # bandas que cruzan el brazo derecho
        x0, y0 = 100 + k * 8, 116 + k * 9
        pincelada(L, [(x0 - 4, y0 + 4), (x0 + 5, y0 - 5)], 2.6, cola=0.6)
    pincelada(L, [(50, 135), (47, 143), (50, 154)], 3.2)                   # costado izquierdo
    pincelada(L, [(86, 135), (89, 143), (86, 154)], 3.2)                   # costado derecho
    pincelada(L, [(38, 165), (48, 170), (60, 168)], 3.0)                   # muslo izquierdo
    pincelada(L, [(40, 176), (50, 180), (60, 177)], 2.4)
    pincelada(L, [(76, 166), (85, 171), (96, 169)], 3.0)                   # muslo derecho
    pincelada(L, [(77, 177), (86, 181), (96, 178)], 2.4)
    return L


def nube_ruyi(L, cx, cy, r=2.8, ancho=1.2):
    """Nube de dos volutas enfrentadas sobre una línea de base (forma clásica de nube auspiciosa)."""
    voluta(L, cx - r, cy - r * 0.6, r, vueltas=0.95, sentido=-1, ancho=ancho, inicio=0.0)
    voluta(L, cx + r, cy - r * 0.6, r, vueltas=0.95, sentido=1, ancho=ancho, inicio=math.pi)
    linea(L, [(cx - 2.2 * r, cy + r * 0.5), (cx, cy + r * 0.9), (cx + 2.4 * r, cy + r * 0.4)], ancho)


def estilo_nubes_llamas():
    L = Lienzo()
    pincelada(L, [(58, 68), (62, 67), (66, 63)], 2.0, cola=0.9)          # ala roja desde el rabillo del ojo
    nube_ruyi(L, 41, 96, r=3.2, ancho=1.3)                               # hombro izquierdo
    linea(L, [(100, 115), (107, 123), (113, 131), (121, 140)], 1.4)       # brazo derecho: línea con volutas en los extremos
    voluta(L, 101, 119, 3.0, vueltas=1.0, sentido=-1, ancho=1.3, inicio=math.pi * 0.25)
    voluta(L, 119, 143, 2.8, vueltas=1.0, sentido=1, ancho=1.3, inicio=math.pi * 1.25)
    for x, alto, cx in ((48, 16, 2.2), (54, 10, -1.6)):                  # llamas en las caderas
        llama(L, x, 158, alto, 4.6, cx)
    for x, alto, cx in ((88, 16, -2.2), (82, 10, 1.6)):
        llama(L, x, 158, alto, 4.6, cx)
    nube_ruyi(L, 49, 175, r=3.0, ancho=1.3)                              # muslos
    nube_ruyi(L, 86, 177, r=3.0, ancho=1.3)
    return L


ESTILOS = {
    "S1": ("S1. Marcas huadian", "flores de ciruelo y puntos pequeños", estilo_huadian),
    "S2": ("S2. Pinceladas", "trazos de pincel gruesos que terminan en punta", estilo_pinceladas),
    "S3": ("S3. Nubes y llamas", "volutas en los brazos y llamas en las caderas", estilo_nubes_llamas),
}


def pintar(spr, lienzo):
    """Aplica la pintura solo sobre los tres tonos de piel; devuelve el sprite pintado y el número de píxeles cambiados."""
    a = np.array(spr)
    op = a[..., 3] > 10
    b = a.copy()
    total = 0
    for piel, rojo in PIEL_A_PINTURA.items():
        m = lienzo.m & op & (a[..., :3] == piel).all(-1)
        b[m, :3] = rojo
        total += int(m.sum())
    return Image.fromarray(b, "RGBA"), total


def verificar(spr, pintado, lienzo):
    """Comprueba que solo cambiaron píxeles de piel dentro de la máscara y que cada uno tomó el rojo que le toca."""
    a, b = np.array(spr).astype(int), np.array(pintado).astype(int)
    cambio = (a != b).any(-1)
    fuera = cambio & ~lienzo.m
    no_piel = cambio & ~np.any([(a[..., :3] == c).all(-1) for c in PIEL_A_PINTURA], 0)
    mal = 0
    for y, x in zip(*np.where(cambio)):
        if tuple(b[y, x, :3]) != PIEL_A_PINTURA.get(tuple(a[y, x, :3])): mal += 1
    return int(fuera.sum()), int(no_piel.sum()), mal, int(cambio.sum())


BASE = [5, 10, 7]
OPC = {"A": {5: dict(rampa=(D.R_LUZ, D.R_BASE, D.R_SOMBRA))}, "D": {}}
NOMBRE = {"A": "rojo imperial", "D": "laca negra y oro"}


def hoja_estilos(salida, escala=3):
    img = hoja.fotogramas("idle")[0][0]
    tw, th = D.CW * escala + 30, D.CH * escala + 80
    top = 100
    lienzo = Image.new("RGB", (3 * tw, top + 2 * th), (14, 14, 24))
    d = ImageDraw.Draw(lienzo)
    d.text((24, 16), "Drache · pintura roja en la piel + anillos, chal y farolillo", font=D.fuente(30, 700), fill=(255, 226, 150))
    d.text((24, 58), "Tres estilos de pintura (columnas) sobre dos paletas (filas). Un solo fotograma, sin animar.", font=D.fuente(16, 400), fill=(190, 190, 210))
    informe = []
    for fila, pal in enumerate(("A", "D")):
        for col, (k, (titulo, sub, fn)) in enumerate(ESTILOS.items()):
            x0, y0 = col * tw, top + fila * th
            spr = D.sprite_paleta(img, pal)
            L = fn()
            pint, n = pintar(spr, L)
            informe.append((pal, k, n, verificar(spr, pint, L)))
            r = D.componer(pint, img, BASE, OPC[pal])
            fondo = Image.new("RGBA", r.size, (28, 24, 40, 255)); fondo.alpha_composite(r)
            lienzo.paste(fondo.resize((D.CW * escala, D.CH * escala), Image.NEAREST).convert("RGB"), (x0 + 15, y0))
            d.text((x0 + 15, y0 + D.CH * escala + 8), f"{titulo} · paleta {NOMBRE[pal]}", font=D.fuente(21, 700), fill=(255, 255, 255))
            d.text((x0 + 15, y0 + D.CH * escala + 40), sub, font=D.fuente(15, 400), fill=(190, 190, 210))
    lienzo.save(salida)
    return lienzo.size, informe


def hoja_detalle(salida, pal="D", escala=5):
    """Los tres estilos ampliados sobre cara, brazo y torso, sin piezas, para ver los trazos."""
    img = hoja.fotogramas("idle")[0][0]
    caja = (8, 52, 132, 192)
    w, h = caja[2] - caja[0], caja[3] - caja[1]
    tw = w * escala + 30
    lienzo = Image.new("RGB", (3 * tw, h * escala + 150), (14, 14, 24))
    d = ImageDraw.Draw(lienzo)
    d.text((24, 16), f"Detalle de los trazos (paleta {NOMBRE[pal]}, sin piezas)", font=D.fuente(28, 700), fill=(255, 226, 150))
    for col, (k, (titulo, sub, fn)) in enumerate(ESTILOS.items()):
        pint, _ = pintar(D.sprite_paleta(img, pal), fn())
        rec = pint.crop(caja)
        fondo = Image.new("RGBA", rec.size, (28, 24, 40, 255)); fondo.alpha_composite(rec)
        lienzo.paste(fondo.resize((w * escala, h * escala), Image.NEAREST).convert("RGB"), (col * tw + 15, 70))
        d.text((col * tw + 15, 80 + h * escala), titulo, font=D.fuente(21, 700), fill=(255, 255, 255))
    lienzo.save(salida)
    return lienzo.size


if __name__ == "__main__":
    tam, inf = hoja_estilos(HERE / "pintura_estilos.png")
    print(tam)
    for pal, k, n, (fuera, no_piel, mal, cambio) in inf:
        print(f"{pal} {k}: {n} px pintados; fuera de máscara {fuera}, sobre algo que no es piel {no_piel}, color equivocado {mal}")
    print(hoja_detalle(HERE / "pintura_detalle.png"))
