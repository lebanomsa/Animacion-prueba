"""Drache, Año Nuevo Lunar: boceto de REDISEÑO (no solo color) sobre el fotograma 0 del reposo.

Sobre la propuesta A (rojo imperial) se dibujan, píxel a píxel y con el mismo contorno negro de 1 px del sprite, piezas nuevas:
  1 flor de peonía en el pelo con cadenita de abalorios dorados
  2 borla con nudo chino colgando del cuerno de carnero izquierdo
  3 faldón ceremonial rojo con borde y moneda dorados, flecos
  4 cinta de seda roja que sale de la muñeca derecha, con punta dorada
Cada pieza está en su propia capa para poder animarla (balanceo) y colocarla por fotograma más adelante.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "drache"))
sys.path.insert(0, str(HERE))
import hoja         # noqa: E402
import propuestas   # noqa: E402

NEGRO = (0, 0, 0)
R_LUZ, R_BASE, R_SOMBRA, R_OSC = (240, 70, 80), (214, 24, 40), (160, 14, 34), (108, 8, 30)
ORO_LUZ, ORO, ORO_SOMBRA = (255, 236, 150), (248, 184, 0), (176, 128, 24)
PAD_X, PAD_Y = 30, 12


class Capa:
    def __init__(self, w, h):
        self.a = np.zeros((h, w, 4), np.uint8)
        self.h, self.w = h, w

    def px(self, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < self.w and 0 <= y < self.h: self.a[y, x] = (*c, 255)

    def masc(self):
        return self.a[..., 3] > 0

    def contorno(self):
        m = self.masc()
        e = np.zeros_like(m)
        e[1:] |= m[:-1]; e[:-1] |= m[1:]; e[:, 1:] |= m[:, :-1]; e[:, :-1] |= m[:, 1:]
        borde = e & ~m
        self.a[borde] = (*NEGRO, 255)

    def imagen(self):
        return Image.fromarray(self.a, "RGBA")


def disco(c, cx, cy, r, color):
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r: c.px(x, y, color)


def flor(w, h, cx, cy):
    """Peonía de 5 pétalos con luz arriba-izquierda y centro dorado, más cadenita colgante."""
    c = Capa(w, h)
    for k in range(5):
        ang = -math.pi / 2 + k * 2 * math.pi / 5
        px_, py_ = cx + 3.4 * math.cos(ang), cy + 3.4 * math.sin(ang)
        disco(c, px_, py_, 2.6, R_BASE)
    disco(c, cx, cy, 3.2, R_SOMBRA)
    # luz y sombra de pétalos: mitad arriba-izquierda más clara, abajo-derecha más oscura
    m = c.masc().copy()
    for y in range(h):
        for x in range(w):
            if not m[y, x]: continue
            d = (x - cx) + (y - cy)
            if d < -3: c.px(x, y, R_LUZ)
            elif d > 4: c.px(x, y, R_OSC)
    # separación de pétalos (líneas oscuras desde el centro)
    for k in range(5):
        ang = -math.pi / 2 + (k + 0.5) * 2 * math.pi / 5
        for r in (2.2, 3.2, 4.2):
            x, y = int(round(cx + r * math.cos(ang))), int(round(cy + r * math.sin(ang)))
            if m[y, x]: c.px(x, y, R_OSC)
    disco(c, cx, cy, 1.5, ORO)
    c.px(cx - 1, cy - 1, ORO_LUZ)
    # cadenita: hilo con abalorios cada 4 px y colgante de jade-oro al final
    ch = Capa(w, h)
    x0, y0 = int(cx) + 1, int(cy) + 6
    for i in range(0, 20):
        ch.px(x0, y0 + i, ORO_SOMBRA)
        if i % 5 == 3:
            ch.px(x0 - 1, y0 + i, ORO); ch.px(x0 + 1, y0 + i, ORO); ch.px(x0, y0 + i - 1, ORO_LUZ); ch.px(x0, y0 + i + 1, ORO)
    ym = y0 + 20
    for dy, ancho in enumerate((1, 3, 3, 3, 1)):
        for dx in range(-(ancho // 2), ancho // 2 + 1):
            ch.px(x0 + dx, ym + dy, ORO if dy > 0 else ORO_LUZ)
    ch.px(x0, ym + 2, R_BASE)
    return c, ch


def borla(w, h, cx, cy, largo=24):
    """Nudo chino (rombo con cruz) y flecos rojos con cuenta dorada."""
    c = Capa(w, h)
    c.px(cx, cy - 2, ORO); c.px(cx, cy - 1, ORO_SOMBRA)
    for dy in range(-4, 5):
        ancho = 4 - abs(dy)
        for dx in range(-ancho, ancho + 1):
            col = R_BASE
            if dx + dy < -2: col = R_LUZ
            if dx + dy > 2: col = R_SOMBRA
            c.px(cx + dx, cy + 3 + dy, col)
    for i in range(-2, 3): c.px(cx + i, cy + 3, R_OSC)
    for i in range(-2, 3): c.px(cx, cy + 3 + i, R_OSC)
    c.px(cx, cy + 3, ORO)
    yb = cy + 8
    c.px(cx, yb, ORO_SOMBRA); c.px(cx, yb + 1, ORO)
    disco(c, cx, yb + 3, 1.6, ORO); c.px(cx - 1, yb + 2, ORO_LUZ)
    y0 = yb + 5
    for dx in range(-4, 5):
        longitud = largo - 14 - abs(dx) // 2
        for i in range(longitud):
            col = R_BASE if (dx + i // 3) % 2 == 0 else R_SOMBRA
            if dx < -2: col = R_LUZ if i % 2 == 0 else R_BASE
            c.px(cx + dx, y0 + i, col)
    return c


def faldon(w, h, cx, y0, alto=22, ancho=12):
    """Faldón ceremonial en punta (gallardete) que cuelga del centro del bikini: rojo, borde dorado, nudo y moneda."""
    c = Capa(w, h)
    m = np.zeros((h, w), bool)
    for dy in range(alto):
        mitad = ancho / 2 if dy < alto - 9 else ancho / 2 * (alto - dy) / 9
        for dx in range(-int(round(mitad)), int(round(mitad)) + 1):
            m[y0 + dy, cx + dx] = True
    er = m.copy()
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        er &= np.roll(np.roll(m, dy, 0), dx, 1)
    for y, x in zip(*np.where(m)):
        if not er[y, x]:
            c.px(x, y, ORO if x <= cx else ORO_SOMBRA)
        else:
            rel = x - cx
            col = R_LUZ if rel < -2 else (R_BASE if rel < 2 else R_SOMBRA)
            c.px(x, y, col)
    # nudo dorado arriba y moneda bordada en el centro
    for dx in (-1, 0, 1): c.px(cx + dx, y0, ORO_LUZ if dx < 1 else ORO)
    mx, my = cx, y0 + 8
    disco(c, mx, my, 3.2, ORO_SOMBRA); disco(c, mx, my, 2.5, ORO)
    c.px(mx - 1, my - 1, ORO_LUZ)
    c.px(mx, my, R_OSC)
    # borla en la punta
    ty = y0 + alto
    c.px(cx, ty, ORO); c.px(cx, ty + 1, ORO_LUZ)
    for dx in range(-2, 3):
        for i in range(4):
            c.px(cx + dx, ty + 2 + i, R_BASE if (dx + i) % 2 == 0 else R_SOMBRA)
    return c


def cinta(w, h, x0, y0, largo=48, onda=7, ancho=6):
    """Cinta de seda ondulante hacia abajo: tres tonos según la posición en el ancho y dorso más oscuro en los giros."""
    c = Capa(w, h)
    n = largo * 3
    for k in range(n + 1):
        t = k / n
        cy = y0 + largo * t
        cx = x0 + onda * math.sin(2 * math.pi * 1.25 * t + 0.4) * (0.35 + 0.65 * t)
        dx = onda * (2 * math.pi * 1.25 / largo) * math.cos(2 * math.pi * 1.25 * t + 0.4) * (0.35 + 0.65 * t)
        # la cinta se ve más o menos ancha según gire: ancho horizontal = ancho * |cos| (mínimo 2)
        giro = abs(math.cos(2 * math.pi * 1.25 * t + 0.4 + 1.1))
        mitad = max(1.2, (ancho / 2) * (0.45 + 0.55 * giro))
        dorso = math.cos(2 * math.pi * 1.25 * t + 0.4 + 1.1) < 0
        for sx in np.linspace(-mitad, mitad, int(mitad * 4) + 1):
            rel = sx / mitad
            if dorso:
                col = R_SOMBRA if rel < 0.2 else R_OSC
            else:
                col = R_LUZ if rel < -0.45 else (R_BASE if rel < 0.5 else R_SOMBRA)
            if t > 0.9: col = ORO if rel < 0.2 else ORO_SOMBRA
            if t > 0.96: col = ORO_LUZ if rel < 0 else ORO
            c.px(cx + sx, cy, col)
    return c


def componer(base, capas, pad_x=PAD_X, pad_y=PAD_Y):
    W, H = base.size
    lienzo = Image.new("RGBA", (W + pad_x, H + pad_y), (0, 0, 0, 0))
    lienzo.alpha_composite(base, (0, 0))
    for cap in capas:
        cap.contorno()
        lienzo.alpha_composite(cap.imagen())
    return lienzo


def rediseno(img, capas_aparte=False):
    A = propuestas.aplicar(img, propuestas.PROPUESTAS["A"])
    w, h = A.width + PAD_X, A.height + PAD_Y
    fl, cad = flor(w, h, 80, 70)
    bo = borla(w, h, 22, 78, largo=24)
    fa = faldon(w, h, 70, 174)
    ci = cinta(w, h, 126, 150, largo=52, onda=10, ancho=9)
    capas = [ci, bo, fa, cad, fl]
    if capas_aparte: return A, capas
    return componer(A, capas)


F_BOLD = "/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf"


def hoja_rediseno(salida, escala=4):
    img = hoja.fotogramas("idle")[0][0]
    orig = Image.new("RGBA", (img.width + PAD_X, img.height + PAD_Y), (0, 0, 0, 0)); orig.alpha_composite(img)
    A = Image.new("RGBA", orig.size, (0, 0, 0, 0)); A.alpha_composite(propuestas.aplicar(img, propuestas.PROPUESTAS["A"]))
    R = rediseno(img)
    W, H = orig.size
    tw, th = W * escala + 30, H * escala + 120
    lienzo = Image.new("RGB", (3 * tw, th + 90), (14, 14, 24))
    d = ImageDraw.Draw(lienzo)
    f_t = ImageFont.truetype(F_BOLD, 30); f_t.set_variation_by_axes([700])
    f_n = ImageFont.truetype(F_BOLD, 22); f_n.set_variation_by_axes([700])
    f_s = ImageFont.truetype(F_BOLD, 16); f_s.set_variation_by_axes([400])
    d.text((24, 16), "Drache · de recolor a rediseño (Año Nuevo Lunar 2027)", font=f_t, fill=(255, 226, 150))
    d.text((24, 56), "Boceto sobre un solo fotograma. Las piezas nuevas están dibujadas píxel a píxel con el mismo contorno negro del sprite.", font=f_s, fill=(190, 190, 210))
    for i, (im, nombre, sub) in enumerate([(orig, "Original", ""), (A, "A. Solo recolor", "lo que ya viste"), (R, "A+. Rediseño", "piezas nuevas: 1 flor, 2 borla, 3 faldón, 4 cinta")]):
        x0 = i * tw
        fondo = Image.new("RGBA", im.size, (28, 24, 40, 255)); fondo.alpha_composite(im)
        lienzo.paste(fondo.resize((W * escala, H * escala), Image.NEAREST).convert("RGB"), (x0 + 15, 90))
        d.text((x0 + 15, 90 + H * escala + 8), nombre, font=f_n, fill=(255, 255, 255))
        d.text((x0 + 15, 90 + H * escala + 40), sub, font=f_s, fill=(190, 190, 210))
    # números de las piezas nuevas sobre el tercer panel
    x0 = 2 * tw + 15
    for n, (px_, py_) in {"1": (90, 62), "2": (30, 98), "3": (82, 190), "4": (140, 196)}.items():
        X, Y = x0 + px_ * escala, 90 + py_ * escala
        d.ellipse((X - 11, Y - 11, X + 11, Y + 11), fill=(255, 210, 90))
        d.text((X - 5, Y - 11), n, font=f_n, fill=(20, 20, 30))
    lienzo.save(salida)
    return lienzo.size


if __name__ == "__main__":
    print(hoja_rediseno(HERE / "rediseno_boceto.png"))
