"""Bersek Glaciar, versión 2: victoria a 2x (recortada por la ventana), con vapor del frío por la boca y rayos que salen del suelo.

Tamaño: cada píxel del sprite = 2x2 de la rejilla de 126; las celdas de la hoja comparten la esquina inferior derecha, que queda 10 px fuera de
la ventana por la derecha (se corta la cola y la punta del cañón). Los pies quedan 2 px hundidos en la nieve y la sombra del suelo sigue
lo que toca el suelo en cada paso. Todo lo de Bersek se recorta con el borde de la ventana de 80x80.

Bucle de 40 pasos de 100 ms (4,0 s; múltiplo de 8 para que los detalles animados del marco cierren):
   0-7   idle 0..7
   8-13  victoria 0..5: estalla en chispas, deja caer el cañón y se sienta
  14-31  victoria 6..9 respirando (3 vueltas de 6,7,8,9,8,7); vapor por la boca (bocanadas en los pasos 16, 22 y 28)
  32-34  carga: sigue sentado (7,6,6) y empiezan a salir rayos del suelo (1, 2 y 3 rayos)
  35-39  se levanta: victoria 5..1 al revés, con 4,4,3,2,1 rayos pegados al cuerpo; el idle 0 del paso 0 es casi igual a la victoria 0
Los rayos y el vapor se dibujan en bloques de 2x2, como el sprite, y solo usan blancos y azules de la paleta Glaciar.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "aswang_navidad"))
import fondo_nieve as fn        # noqa: E402
import glaciar as gl            # noqa: E402
import marco_glaciar as mk      # noqa: E402
from animacion_navidad import gif_local, momentos   # noqa: E402

TICK, N = 100, 40
VX, VY, VN = 23, 23, 80
SUELO, DY = 76, 2               # fila del suelo en la ventana y píxeles que se hunden los pies
X_SUELO = 1690
K_FONDO = 96
BLOQ = VN // 2                  # 40x40 bloques de 2x2 en la ventana

CICLO = [6, 7, 8, 9, 8, 7]
GUION = ([("idle", k) for k in range(8)] + [("vic", k) for k in range(6)] + [("vic", k) for k in CICLO * 3]
         + [("vic", k) for k in (7, 6, 6)] + [("vic", k) for k in (5, 4, 3, 2, 1)])
RAYOS_POR_PASO = {32: 1, 33: 2, 34: 3, 35: 4, 36: 4, 37: 3, 38: 2, 39: 1}
BOCANADAS = (16, 22, 28)
VIDA_BOCANADA = 9

AZUL, AZUL_C, AZUL_O, BLANCO = (24, 92, 220), (110, 170, 255), (30, 70, 170), (255, 255, 255)
VAPOR = [(255, 255, 255), (255, 255, 255), (255, 255, 255), (232, 244, 255), (232, 244, 255), (190, 216, 246), (190, 216, 246), (150, 184, 230), (120, 160, 220)]
PERMITIDOS_EFECTOS = {AZUL, AZUL_C, AZUL_O, BLANCO} | set(VAPOR)


# ------------------------------------------------------------------ sprites y posición
def sprites():
    io, ig, vo, vg = gl.cargar()
    return {"idle": ig, "vic": vg}, {"idle": io, "vic": vo}


def origen(spr):
    """Esquina superior izquierda (en la rejilla de 126) del sprite a 2x."""
    return VX + VN + 10 - spr.width * 2, VY + SUELO + 2 + DY - spr.height * 2


def sprite_2x(spr):
    return spr.resize((spr.width * 2, spr.height * 2), Image.NEAREST)


def mascara_ventana():
    m = np.zeros((126, 126), bool); m[VY:VY + VN, VX:VX + VN] = True
    return m


def capa_bersek(spr):
    """Capa de 126x126 con Bersek a 2x, recortado por la ventana."""
    c = Image.new("RGBA", (126, 126), (0, 0, 0, 0))
    x0, y0 = origen(spr)
    fn.pegar(c, sprite_2x(spr), x0, y0)
    a = np.array(c); a[~mascara_ventana()] = 0
    return Image.fromarray(a, "RGBA")


# ------------------------------------------------------------------ fondo con sombra
def sombra(bg, capa):
    a = np.asarray(capa)[..., 3] > 0
    ys = np.where(a.any(1))[0]
    if len(ys) == 0: return bg
    y = ys.max(); xs = np.where(a[y - 3:y + 1].any(0))[0]
    cx, rx = (xs.min() + xs.max()) / 2 - VX, (xs.max() - xs.min()) / 2 + 6
    b = np.asarray(bg.convert("RGB")).astype(float)
    yy, xx = np.mgrid[0:VN, 0:VN]
    m = ((xx - cx) / rx) ** 2 + ((yy - (y - VY + 2)) / 3.2) ** 2 <= 1
    b[m] *= 0.76
    return Image.fromarray(b.astype(np.uint8)).convert("RGBA")


def fondos(capas):
    cielos = fn.ciclo(con_luna=False, luna=(62, 30), suelo_fila=SUELO, x_suelo=X_SUELO)
    bs = [sombra(cielos[int(t * len(cielos) / N)], capas[t]) for t in range(N)]
    pila = np.concatenate([np.asarray(b.convert("RGB")) for b in bs], 0)
    q = np.asarray(Image.fromarray(pila).quantize(colors=K_FONDO, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB"))
    return [Image.fromarray(q[i * VN:(i + 1) * VN]).convert("RGBA") for i in range(N)]


# ------------------------------------------------------------------ nieve
def copos(n, semilla, tam):
    rng = np.random.default_rng(semilla)
    return [dict(x=rng.uniform(0, VN), y=rng.uniform(0, VN), fase=rng.uniform(0, 1), amp=rng.uniform(0.6, 2.0), tam=tam) for _ in range(n)]


LEJOS, CERCA = copos(28, 5, 1), copos(8, 13, 2)


def nieve(t, lista, color):
    a = np.zeros((126, 126, 4), np.uint8)
    for c in lista:
        y = (c["y"] + VN * t / N) % VN
        x = (c["x"] + c["amp"] * math.sin(2 * math.pi * (2 * t / N + c["fase"]))) % VN
        x0, y0 = VX + int(x), VY + int(y)
        for dx in range(c["tam"]):
            for dy in range(c["tam"]):
                if VX <= x0 + dx < VX + VN and VY <= y0 + dy < VY + VN: a[y0 + dy, x0 + dx] = color + (255,)
    return Image.fromarray(a, "RGBA")


# ------------------------------------------------------------------ efectos en bloques de 2x2
class Bloques:
    """Lienzo de 40x40 bloques (cada uno 2x2 px de la rejilla) alineado con los píxeles del sprite a 2x."""
    def __init__(self):
        self.a = np.zeros((BLOQ, BLOQ, 4), np.uint8)

    def put(self, bx, by, col):
        if 0 <= bx < BLOQ and 0 <= by < BLOQ: self.a[by, bx] = tuple(col) + (255,)

    def linea(self, p, q, col):
        (x0, y0), (x1, y1) = p, q
        dx, dy = abs(x1 - x0), -abs(y1 - y0); sx, sy = (1 if x0 < x1 else -1), (1 if y0 < y1 else -1); e = dx + dy
        while True:
            self.put(x0, y0, col)
            if (x0, y0) == (x1, y1): break
            e2 = 2 * e
            if e2 >= dy: e += dy; x0 += sx
            if e2 <= dx: e += dx; y0 += sy

    def capa(self):
        im = Image.fromarray(self.a, "RGBA").resize((VN, VN), Image.NEAREST)
        c = Image.new("RGBA", (126, 126), (0, 0, 0, 0)); c.paste(im, (VX, VY))
        return c


def cuerpo_bloques(spr_orig_glaciar, spr):
    """Posiciones (bx, by) en bloques de la ventana de los píxeles de Bersek que no son contorno y caen dentro de la ventana."""
    a = np.asarray(spr_orig_glaciar)
    op = (a[..., 3] > 0) & ~(a[..., :3] == 0).all(-1)
    x0, y0 = origen(spr)
    ys, xs = np.where(op)
    bx, by = (x0 + 2 * xs - VX) // 2, (y0 + 2 * ys - VY) // 2
    ok = (bx >= 0) & (bx < BLOQ) & (by >= 0) & (by < BLOQ)
    return np.stack([bx[ok], by[ok]], 1)


OBJETIVOS = [(0.78, 0.30), (0.50, 0.45), (0.22, 0.60), (0.62, 0.72), (0.35, 0.35)]       # (u, v) dentro de la caja del cuerpo
SALIDAS = [-9, 7, -3, 11, 3]                                                             # desplazamiento horizontal de cada rayo en el suelo (bloques)


def rayos(t, spr, cuerpo):
    n = RAYOS_POR_PASO.get(t, 0)
    b = Bloques()
    if not n or len(cuerpo) == 0: return b.capa()
    x_min, y_min = cuerpo.min(0); x_max, y_max = cuerpo.max(0)
    suelo_b = (SUELO + DY - 2) // 2 + 1                       # fila de bloques del suelo bajo los pies
    orden = [1, 3, 0, 2, 4][:n]
    for k in orden:
        rng = np.random.default_rng(1000 * (k + 1) + t)
        u, v = OBJETIVOS[k]
        obj = np.array([x_min + u * (x_max - x_min), y_min + v * (y_max - y_min)])
        d = ((cuerpo - obj) ** 2).sum(1); tx, ty = cuerpo[d.argmin()]
        sx = int(np.clip(tx + SALIDAS[k], 1, BLOQ - 2)); sy = min(BLOQ - 1, suelo_b + int(rng.integers(0, 2)))
        L = math.hypot(tx - sx, ty - sy); segs = max(4, int(L / 3))
        pts = [(sx, sy)]
        for i in range(1, segs):
            f = i / segs; amp = min(3.0, L / 5) * math.sin(math.pi * f) ** 0.5
            nx, ny = (ty - sy) / L, -(tx - sx) / L                                   # perpendicular
            j = rng.uniform(-amp, amp)
            pts.append((int(round(sx + (tx - sx) * f + nx * j)), int(round(sy + (ty - sy) * f + ny * j))))
        pts.append((int(tx), int(ty)))
        for i in range(len(pts) - 1):
            b.linea(pts[i], pts[i + 1], AZUL)
        for i, (px, py) in enumerate(pts):                                           # realce claro en puntos alternos
            if i % 2 == 1: b.put(px, py, AZUL_C)
        b.put(sx, sy, AZUL_C); b.put(sx - 1, sy, AZUL_O); b.put(sx + 1, sy, AZUL_O)    # impacto en el suelo
        b.put(int(tx), int(ty), BLANCO)                                               # extremo pegado al cuerpo
        for ddx, ddy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if rng.random() < 0.6: b.put(int(tx) + ddx, int(ty) + ddy, AZUL_C)
    return b.capa()


def boca(spr_orig):
    """Posición de la boca (celda original): el borde derecho y la fila más baja de la piel de la cara (arriba a la derecha de la celda)."""
    a = np.asarray(spr_orig)
    piel = [(222, 132, 82), (247, 181, 132), (123, 66, 33)]
    m = np.zeros(a.shape[:2], bool)
    for c in piel: m |= (a[..., :3] == c).all(-1)
    m &= a[..., 3] > 0
    m[19:, :] = False; m[:, :47] = False
    ys, xs = np.where(m)
    return int(xs.max()) + 1, int(ys.max())


RADIOS = [1.3, 1.9, 2.5, 3.1, 3.6, 3.9, 4.1, 4.1, 3.8]       # radio (en bloques) de la bocanada según su edad
LOBULOS = [(0.0, 0.0, 1.0), (1.6, -1.0, 0.75), (-1.3, -1.6, 0.7), (0.4, -2.4, 0.6)]   # (dx, dy, fracción del radio): una nube de varias bolas


def vapor(t, boca_emision):
    """Bocanadas: salen de la boca en BOCANADAS, suben y se desvían a la derecha mientras se ensanchan, se aclaran y se rompen en trozos."""
    b = Bloques()
    for t0 in BOCANADAS:
        e = t - t0
        if not 0 <= e < VIDA_BOCANADA: continue
        mx, my = boca_emision[t0]
        cx = mx + 1.0 + 0.7 * e + 0.6 * math.sin(e * 1.1); cy = my - 1.0 * e
        r = RADIOS[e]
        for dy in range(-9, 8):
            for dx in range(-8, 9):
                dmin = min(math.hypot((dx - lx * r / 3.0) * 1.1, dy - ly * r / 3.0) / (f * r) for lx, ly, f in LOBULOS)
                if dmin > 1.0: continue
                h = (dx * 7 + dy * 13 + t0 * 3 + e * 5) % 9                       # huecos fijos por bocanada que crecen con la edad
                if e >= 3 and h < (e - 2): continue
                if e >= 6 and dmin > 0.7 and h % 2 == 0: continue
                b.put(int(round(cx)) + dx, int(round(cy)) + dy, VAPOR[min(8, e + (1 if dmin > 0.6 else 0))])
    return b.capa()


# ------------------------------------------------------------------ composición
def render():
    """Devuelve dicts con listas por paso: fin (RGB 126), inf (capa de abajo RGBA), sup (capa de arriba RGBA), bersek (solo Bersek), efectos (vapor y rayos), cerca (nieve de delante)."""
    S, O = sprites()
    bers = [capa_bersek(S[h][k]) for h, k in GUION]
    bgs = fondos(bers)
    # posición de la boca en bloques de la ventana para cada bocanada (con el sprite del paso de emisión)
    emision = {}
    for t0 in BOCANADAS:
        h, k = GUION[t0]; cx, cy = boca(O[h][k]); x0, y0 = origen(S[h][k])
        emision[t0] = ((x0 + 2 * cx - VX) // 2, (y0 + 2 * cy - VY) // 2)
    out = {k: [] for k in ("fin", "inf", "sup", "bersek", "efectos", "cerca")}
    for t, (h, k) in enumerate(GUION):
        base = Image.new("RGBA", (126, 126), (0, 0, 0, 255)); base.paste(bgs[t], (VX, VY))
        base.alpha_composite(nieve(t, LEJOS, (190, 206, 236)))
        base.alpha_composite(mk.frame_126(t))
        cuerpo = cuerpo_bloques(S[h][k], S[h][k])
        efectos = vapor(t, emision); efectos2 = rayos(t, S[h][k], cuerpo)
        ef = efectos.copy(); ef.alpha_composite(efectos2)
        cerca = nieve(t, CERCA, (244, 248, 255))
        arriba = bers[t].copy(); arriba.alpha_composite(ef); arriba.alpha_composite(cerca)
        c = base.copy(); c.alpha_composite(arriba)
        out["fin"].append(c.convert("RGB")); out["inf"].append(base); out["sup"].append(arriba)
        out["bersek"].append(bers[t]); out["efectos"].append(ef); out["cerca"].append(cerca)
    return out


if __name__ == "__main__":
    assert len(GUION) == N and N % 8 == 0, len(GUION)
    salida = HERE / "salida"; salida.mkdir(exist_ok=True)
    r = render()
    print("colores máx", max(len(np.unique(np.asarray(f).reshape(-1, 3), axis=0)) for f in r["fin"]))
    gif_local([f.resize((504, 504), Image.NEAREST) for f in r["fin"]], salida / "prueba_x4.gif", TICK)
    momentos(r["fin"], [13, 15, 17, 20, 23, 27, 31, 32, 33, 34, 35, 36, 37, 38, 39, 0], salida / "prueba_momentos.png", cols=4, lado=252)
