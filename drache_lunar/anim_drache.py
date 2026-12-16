"""Drache año nuevo: animación de victoria SOLA (sin marco ni fondo) con los efectos de la hoja original adaptados al nuevo diseño.

Sprites: 'drache_anio_nuevo_transparente.png' (8 fotogramas de victoria, 1,69 veces el tamaño original), en alta resolución sobre un lienzo de 504 x 504.
Los pies (la fila de abajo de cada fotograma) quedan en la fila GY y el ancla horizontal de cada fotograma (calculada con la punta de los cuernos
y el ancla de botas del original, ver analisis/anclas_nuevo.json) en la columna CX.

Efectos (hoja original 'drache.png', recoloreados a rojo laca, oro y marfil, escalados por 1,69 con filtro suave):
  pepitas de oro que caen girando (26 fotogramas de giro), columnas de fuego, aros de polvo, explosión y su humo, bolas de fuego.
  Los zarpazos del original vienen pegados a la mano y al antebrazo, que ya están en los nuevos fotogramas, así que se redibujaron
  siguiendo su forma (abanico de trazos que acaba en punta) en rojo y oro.

Dos versiones:
  A  pocos efectos y legibles: 7 pepitas, 2 zarpazos, 2 aros de polvo, 2 columnas de fuego y una explosión detrás de ella
  B  cargada: 14 pepitas, 4 columnas de fuego, 4 aros de polvo, 3 explosiones con su humo, bolas de fuego en los zarpazos, resplandor y chispas
"""
import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "drache"))
sys.path.insert(0, str(HERE))
import efectos_adaptados as ea  # noqa: E402

W = H = 504
CX, GY = 252, 464
SC = 1.69
N = 32
TICK = 100
FUENTE = HERE.parent / "referencias" / "drache_anio_nuevo_transparente.png"

# fotograma de victoria que se muestra en cada paso (0-7 = los 8 fotogramas)
DURACION = [4, 4, 3, 3, 3, 3, 4, 8]
GUION = [k for k, d in enumerate(DURACION) for _ in range(d)]
assert len(GUION) == N


# --------------------------------------------------------------------------------------------- sprites
def sprites():
    img = Image.open(FUENTE).convert("RGBA")
    out = []
    for a in json.load(open(HERE / "analisis" / "anclas_nuevo.json")):
        c = img.crop((a["x0"], a["y0"], a["x1"] + 1, a["y1"] + 1))
        out.append((c, a["u"], c.height - 1))
    return out


def colocar_sprite(spr):
    c, u, v = spr
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    capa.alpha_composite(c, (CX - round(u), GY - round(v)))
    return capa


# --------------------------------------------------------------------------------------------- efectos de la hoja
def escalar(im, f):
    w, h = im.size
    return im.convert("RGBa").resize((max(1, round(w * f)), max(1, round(h * f))), Image.LANCZOS).convert("RGBA")


def mapa_secuencia(frames, rampa):
    """Mapa de degradado con los límites de luminosidad de TODA la secuencia (así no parpadea el brillo entre fotogramas)."""
    lums = []
    for f in frames:
        a = np.array(f).astype(float); op = a[..., 3] > 0
        if op.any(): lums.append((a[..., :3] @ [0.299, 0.587, 0.114] / 255)[op])
    todo = np.concatenate(lums)
    l0, l1 = np.percentile(todo, 2), np.percentile(todo, 98)
    xs = [s[0] for s in rampa]
    out = []
    for f in frames:
        a = np.array(f).astype(float)
        lum = a[..., :3] @ [0.299, 0.587, 0.114] / 255
        v = np.clip((lum - l0) / max(l1 - l0, 1e-6), 0, 1)
        for c in range(3): a[..., c] = np.interp(v, xs, [s[1][c] for s in rampa])
        out.append(Image.fromarray(a.round().astype(np.uint8), "RGBA"))
    return out


def secuencia(y0, y1, rampa, desde=0, hasta=None, gap=3):
    cajas = ea.segmentos(y0, y1, gap=gap)[desde:hasta]
    frames = mapa_secuencia([ea.recorte(c) for c in cajas], rampa)
    return [escalar(f, SC) for f in frames]


_cache = {}


def efecto(nombre):
    if nombre not in _cache:
        _cache[nombre] = dict(
            pepitas=lambda: secuencia(3562, 3679, ea.ORO, 1, 25),
            columna=lambda: secuencia(3712, 3962, ea.FUEGO, 3, 19),
            bola=lambda: secuencia(3712, 3962, ea.FUEGO, 0, 3),
            explosion=lambda: secuencia(4006, 4125, ea.FUEGO),
            humo=lambda: secuencia(4172, 4297, ea.HUMO),
            polvo=lambda: secuencia(3215, 3257, ea.POLVO, 0, 12),
        )[nombre]()
    return _cache[nombre]


# --------------------------------------------------------------------------------------------- composición
class Lienzo:
    def __init__(self, fondo):
        self.a = fondo.astype(float).copy()

    def poner(self, im, x, y, modo="normal", k=1.0):
        """Pega `im` (RGBA) con su esquina superior izquierda en (x, y). modo 'add' suma la luz (fuego, chispas)."""
        x, y = int(round(x)), int(round(y))
        a = np.asarray(im).astype(float)
        h, w = a.shape[:2]
        x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
        if x1 <= x0 or y1 <= y0: return
        s = a[y0 - y:y1 - y, x0 - x:x1 - x]
        al = s[..., 3:4] / 255 * k
        d = self.a[y0:y1, x0:x1]
        if modo == "add": d += s[..., :3] * al
        else: d[:] = d * (1 - al) + s[..., :3] * al

    def poner_ancla(self, im, ax, ay, x, y, **kw):
        self.poner(im, x - ax, y - ay, **kw)

    def img(self):
        return Image.fromarray(np.clip(self.a.round(), 0, 255).astype(np.uint8), "RGB")


def fondo():
    yy, xx = np.mgrid[0:H, 0:W]
    t = yy / H
    base = np.zeros((H, W, 3))
    for c, (a, b) in enumerate(((22, 40), (18, 28), (40, 60))): base[..., c] = a + (b - a) * t
    r = np.hypot((xx - W / 2) / (W * 0.75), (yy - H * 0.55) / (H * 0.8))
    base *= np.clip(1.15 - r * 0.5, 0.6, 1.1)[..., None]
    # sombra suave del suelo
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).ellipse((CX - 190, GY - 14, CX + 190, GY + 20), fill=150)
    m = np.asarray(m.filter(ImageFilter.GaussianBlur(9))).astype(float) / 255
    base *= (1 - 0.55 * m)[..., None]
    return base


FONDO = fondo()


def resplandor(radio, color=(255, 170, 60)):
    yy, xx = np.mgrid[0:2 * radio, 0:2 * radio]
    d = np.hypot(xx - radio, yy - radio) / radio
    a = np.clip(1 - d, 0, 1) ** 2
    out = np.zeros((2 * radio, 2 * radio, 4), np.uint8)
    out[..., :3] = color; out[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


# --------------------------------------------------------------------------------------------- eventos
class Evento:
    def __init__(self, nombre, x, y, t0, dur, esc=1.0, capa="atras", modo="normal", k=1.0, extra=None):
        self.nombre, self.x, self.y, self.t0, self.dur, self.esc, self.capa, self.modo, self.k = nombre, x, y, t0, dur, esc, capa, modo, k
        base = efecto(nombre) + (efecto(extra) if extra else [])
        self.frames = base
        self._esc = {}

    def dibujar(self, L, t):
        tt = (t - self.t0) % N
        if tt >= self.dur: return
        i = min(len(self.frames) - 1, int(len(self.frames) * tt / self.dur))
        f = self.frames[i]
        if self.esc != 1.0:
            key = (i, self.esc)
            if key not in self._esc: self._esc[key] = escalar(f, self.esc)
            f = self._esc[key]
        L.poner_ancla(f, f.width / 2, f.height - 1, self.x, self.y, modo=self.modo, k=self.k)


class Pepita:
    def __init__(self, x, y0, esc, sentido, fase, delante):
        self.x, self.y0, self.esc, self.sentido, self.fase, self.delante = x, y0, esc, sentido, fase, delante

    def dibujar(self, L, t):
        seq = efecto("pepitas")
        Hs = H + 100
        y = (self.y0 + Hs * t / N) % Hs - 50
        i = int(self.fase + self.sentido * len(seq) * t / N) % len(seq)
        f = seq[i]
        if self.esc != 1.0: f = escalar(f, self.esc)
        x = self.x + 6 * math.sin(2 * math.pi * (2 * t / N + self.fase / len(seq)))
        L.poner(f, x - f.width / 2, y - f.height / 2)


def pepitas(n, xs, escalas, delante_si):
    out = []
    for i in range(n):
        x = xs[i % len(xs)]
        out.append(Pepita(x, ((i * 5) % n) * (H + 100) / n, escalas[i % len(escalas)], 1 if i % 2 == 0 else -1, (i * 7) % 24, delante_si(x)))
    return out


# --------------------------------------------------------------------------------------------- zarpazos
ZARPAZO_COL = [(110, 8, 26), (200, 24, 40), (255, 90, 50), (255, 214, 96)]


def _color(t):
    xs = [0, 0.4, 0.75, 1.0]
    return tuple(int(np.interp(t, xs, [c[i] for c in ZARPAZO_COL])) for i in range(3))


def zarpazo(etapa, origen, escala=1.0, trazos=5):
    """Capa RGBA con un abanico de trazos que salen de `origen` hacia arriba y a la derecha; etapa 0..3 (0 empieza a dibujarse, 3 se desvanece)."""
    SS = 2
    img = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    cabeza = [0.55, 1.0, 1.0, 1.0][etapa]
    cola = [0.0, 0.0, 0.40, 0.80][etapa]
    alfa = [1.0, 1.0, 0.9, 0.6][etapa]
    ox, oy = origen
    L = [170, 210, 195, 160, 125, 90][:trazos]
    for i in range(trazos):
        p0 = (ox - 26 * escala + 15 * i * escala, oy + 4 * abs(i - 2) * escala)
        p1 = (p0[0] + (8 + 7 * i) * escala, p0[1] - 0.35 * L[i] * escala)
        p2 = (p0[0] + (26 + 15 * i) * escala, p0[1] - 0.72 * L[i] * escala)
        p3 = (p0[0] + (50 + 24 * i) * escala, p0[1] - 1.0 * L[i] * escala)
        n = 220
        for k in range(n):
            u = k / (n - 1)
            if u > cabeza or u < cola: continue
            x = (1 - u) ** 3 * p0[0] + 3 * (1 - u) ** 2 * u * p1[0] + 3 * (1 - u) * u ** 2 * p2[0] + u ** 3 * p3[0]
            y = (1 - u) ** 3 * p0[1] + 3 * (1 - u) ** 2 * u * p1[1] + 3 * (1 - u) * u ** 2 * p2[1] + u ** 3 * p3[1]
            r = max(1.1, (6.0 * escala) * (1 - u) ** 0.9) * (1.0 if i != 2 else 1.2)
            col = _color(0.15 + 0.85 * u)
            d.ellipse(((x - r) * SS, (y - r) * SS, (x + r) * SS, (y + r) * SS), fill=col + (int(255 * alfa),))
    img = img.resize((W, H), Image.LANCZOS)
    return img


MANO_DER = (CX + 92, GY - 8)


class Zarpazo:
    def __init__(self, t0, escala, trazos, origen=MANO_DER):
        self.t0, self.escala, self.trazos, self.origen = t0, escala, trazos, origen
        self._c = {}

    def dibujar(self, L, t):
        e = (t - self.t0) % N
        if e > 3: return
        if e not in self._c: self._c[e] = zarpazo(e, self.origen, self.escala, self.trazos)
        L.poner(self._c[e], 0, 0)


# --------------------------------------------------------------------------------------------- chispas y resplandor
class Chispas:
    """Chispas que salen de un punto en abanico, caen con gravedad y se apagan de blanco a rojo."""

    def __init__(self, centro, t0, n=30, semilla=5, vel=(7, 15), vida=11):
        rng = np.random.default_rng(semilla)
        self.c, self.t0, self.vida = centro, t0, vida
        self.p = [dict(a=rng.uniform(0, 2 * math.pi), v=rng.uniform(*vel), r=rng.uniform(0, 2), tam=int(rng.integers(3, 6))) for _ in range(n)]

    def dibujar(self, L, t):
        e = (t - self.t0) % N
        if e >= self.vida: return
        for p in self.p:
            ee = max(0, e - p["r"] * 0.5)
            x = self.c[0] + p["v"] * math.cos(p["a"]) * ee
            y = self.c[1] + p["v"] * math.sin(p["a"]) * ee + 0.5 * 0.9 * ee * ee
            f = e / self.vida
            col = (255, int(250 - 150 * f), int(210 - 190 * f))
            im = Image.new("RGBA", (p["tam"], p["tam"]), col + (int(255 * (1 - f * 0.8)),))
            L.poner(im, x - p["tam"] / 2, y - p["tam"] / 2, modo="add")


class Resplandor:
    def __init__(self, centro, t0, dur, radio=260, fuerza=0.55):
        self.c, self.t0, self.dur, self.k = centro, t0, dur, fuerza
        self.im = resplandor(radio)

    def dibujar(self, L, t):
        e = (t - self.t0) % N
        if e >= self.dur: return
        k = self.k * (1 - e / self.dur)
        L.poner(self.im, self.c[0] - self.im.width / 2, self.c[1] - self.im.height / 2, modo="add", k=k)


# --------------------------------------------------------------------------------------------- versiones
def version(clave):
    fondo_ev, frente_ev, = [], []
    delante_pepitas = lambda x: abs(x - CX) >= 190
    if clave == "A":
        pep = pepitas(7, [48, 112, 176, 330, 394, 458, 252], [1.0, 1.2, 0.85, 1.1], delante_pepitas)
        atras = [
            Evento("polvo", MANO_DER[0] - 10, GY + 4, 9, 8, 0.9),
            Evento("polvo", CX - 38, GY + 4, 12, 8, 0.9),
            Evento("columna", CX - 185, GY, 11, 11, 1.05, modo="add"),
            Evento("columna", CX + 185, GY, 12, 11, 1.05, modo="add"),
            Evento("explosion", CX, GY - 70, 19, 12, 1.55, modo="add", k=0.85),
        ]
        delante = [Zarpazo(8, 1.0, 5), Zarpazo(11, 0.7, 4)]
        extras = []
    else:
        pep = pepitas(14, [40, 88, 136, 184, 232, 280, 328, 376, 424, 464, 64, 300, 400, 150], [1.0, 1.25, 0.85, 1.1, 1.4], delante_pepitas)
        atras = [
            Evento("polvo", MANO_DER[0] - 10, GY + 4, 9, 8, 1.0),
            Evento("polvo", CX - 38, GY + 4, 12, 8, 1.0),
            Evento("polvo", MANO_DER[0] + 10, GY + 4, 13, 9, 1.3),
            Evento("polvo", CX - 70, GY + 4, 16, 9, 1.2),
            Evento("columna", CX - 140, GY, 11, 11, 1.15, modo="add"),
            Evento("columna", CX + 140, GY, 12, 11, 1.15, modo="add"),
            Evento("columna", CX - 215, GY, 13, 11, 0.95, modo="add"),
            Evento("columna", CX + 215, GY, 14, 11, 0.95, modo="add"),
            Evento("bola", MANO_DER[0] + 60, GY - 110, 9, 4, 0.9, modo="add"),
            Evento("bola", MANO_DER[0] + 40, GY - 90, 11, 4, 0.7, modo="add"),
            Evento("explosion", CX, GY - 70, 19, 13, 1.7, modo="add", extra="humo", k=0.85),
            Evento("explosion", CX - 190, GY - 40, 21, 11, 1.1, modo="add", extra="humo", k=0.85),
            Evento("explosion", CX + 190, GY - 40, 23, 9, 1.1, modo="add", extra="humo", k=0.85),
        ]
        delante = [Zarpazo(8, 1.0, 5), Zarpazo(11, 0.7, 4)]
        extras = [Resplandor((CX, GY - 200), 19, 12, 260, 0.45), Chispas((CX, GY - 200), 19, 34, 5), Chispas((CX - 195, GY - 110), 22, 20, 8, vida=9),
                  Chispas((CX + 195, GY - 110), 24, 20, 9, vida=9)]
    return pep, atras, delante, extras


def render(clave):
    """(fotogramas RGB, capas de abajo y de arriba en RGB para repasar) para la versión A o B."""
    S = sprites()
    pep, atras, delante, extras = version(clave)
    out = []
    for t in range(N):
        L = Lienzo(FONDO)
        for e in extras:
            if isinstance(e, Resplandor): e.dibujar(L, t)
        for p in pep:
            if not p.delante: p.dibujar(L, t)
        for e in atras: e.dibujar(L, t)
        L.poner(colocar_sprite(S[GUION[t]]), 0, 0)
        for e in delante: e.dibujar(L, t)
        for p in pep:
            if p.delante: p.dibujar(L, t)
        for e in extras:
            if not isinstance(e, Resplandor): e.dibujar(L, t)
        out.append(L.img())
    return out


# --------------------------------------------------------------------------------------------- exportación
def paleta_global(frames, n=256):
    s = 3
    cols = 8
    mont = Image.new("RGB", (cols * W // s, (len(frames) + cols - 1) // cols * H // s))
    for i, f in enumerate(frames): mont.paste(f.resize((W // s, H // s), Image.LANCZOS), ((i % cols) * W // s, (i // cols) * H // s))
    return mont.quantize(colors=n, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)


def guardar_gif(frames, ruta):
    pal = paleta_global(frames)
    ps = [f.quantize(palette=pal, dither=Image.Dither.FLOYDSTEINBERG) for f in frames]
    ps[0].save(ruta, save_all=True, append_images=ps[1:], duration=TICK, loop=0, disposal=1, optimize=False)


def guardar_apng(frames, ruta):
    frames[0].save(ruta, save_all=True, append_images=frames[1:], duration=TICK, loop=0, format="PNG")


def momentos(frames, idx, ruta, cols=5, lado=300):
    filas = (len(idx) + cols - 1) // cols
    s = Image.new("RGB", (cols * (lado + 4), filas * (lado + 4)), (14, 14, 22))
    for j, i in enumerate(idx):
        s.paste(frames[i].resize((lado, lado), Image.LANCZOS), ((j % cols) * (lado + 4), (j // cols) * (lado + 4)))
    s.save(ruta)


if __name__ == "__main__":
    out = HERE / "anim"; out.mkdir(exist_ok=True)
    for clave in ("A", "B"):
        fr = render(clave)
        momentos(fr, [0, 4, 8, 10, 12, 15, 19, 21, 24, 28], out / f"momentos_{clave}.png")
        print(clave, len(fr), "pasos", fr[0].size)
