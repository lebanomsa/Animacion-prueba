"""Aswang navideña (estilo D, "Luces de árbol"): animación de victoria en bucle dentro del marco de siempre.

Sprites: hoja 'victory_sheet.png' del repositorio Prueba-animaciones-personajes (rama navidad-idle-propuestas, estilo-D/03_victory),
14 fotogramas de 52x56, dibujados al doble de tamaño (cada píxel del sprite = 2x2 de la rejilla de 126). La estrella y el pelo sobresalen
por delante del marco. Los pies quedan en la fila 79 de las 80 de la ventana.

Ritmo de la vista previa del estilo D (un fotograma por paso, la pose final quieta 6 pasos), más lento: 24 pasos de 120 ms (2,88 s):
   0-1   v0, el brillo del destello se apaga
   2     v0: sostiene la poción
   3-14  v1..v12: la acerca a la boca, bebe, baja el frasco y se limpia con el paño
  15-20  v13: se queda satisfecha (720 ms)
  21-22  v13 se ilumina en dorado; la estrella suelta destellos desde el paso 20
  23     v0 iluminado: el cambio de pose (la poción vuelve a estar llena) ocurre entre dos pasos casi blancos, tapado por la purpurina
Los destellos de la estrella caen hasta el paso 6 del bucle siguiente; una lluvia de purpurina cae por delante de ella entre los pasos 21 y 5.
Fondo: 'nieve stage.png' (cielo estrellado sin luna, bosque nevado y suelo de nieve), con nieve que cae en dos capas (detrás y delante de ella).
La luna se descartó: a 2x Aswang tapa casi toda la ventana y la luna solo asomaba como una mancha clara junto a su piel.
Marco: marco_navidad.py (las bombillas se encienden todas a la vez durante el destello).
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import fondo_nieve as fn      # noqa: E402
import marco_navidad as mk    # noqa: E402

TICK, N, Z = 120, 24, 2
PIES = 79                     # fila de la ventana (de 80) donde apoyan los pies
OX, OY = 11, 23 + PIES - 108   # esquina de la celda de victoria (a 2x) en la rejilla de 126, centrada
VX, VY, VN = 23, 23, 80       # ventana de la rejilla de 126
SUELO_VENTANA = 72
LUNA = (62, 20)
K_FONDO = 96

GUION = [0, 0, 0] + list(range(1, 13)) + [13] * 6 + [13, 13, 0]
BRILLO = {21: 0.35, 22: 0.85, 23: 0.85, 0: 0.40, 1: 0.15}
DESTELLO_MARCO = {22, 23, 0}
ESTRELLA = (32.5, 12.5)       # centro de la estrella en la celda de v13 (coordenadas de la hoja, 1x)
T_DESTELLOS, VIDA = 20, 10
T_PURPURINA = 21
CALIDO = np.array([255, 250, 228], float)


def cargar():
    v = Image.open(HERE / "fuentes" / "victoria_navidad.png").convert("RGBA")
    return [v.crop((k * 52, 0, k * 52 + 52, 56)) for k in range(14)]


def iluminar(im, f):
    """Mezcla los colores del sprite con un blanco cálido (f = 0..1). El contorno negro se aclara menos para que la silueta se siga leyendo."""
    if not f: return im
    a = np.array(im).astype(float)
    op = a[..., 3] > 0
    lum = a[..., :3].mean(-1)
    g = np.where(lum < 30, f * 0.55, f)[..., None]
    a[..., :3] = np.where(op[..., None], a[..., :3] * (1 - g) + CALIDO * g, a[..., :3])
    return Image.fromarray(a.round().clip(0, 255).astype(np.uint8), "RGBA")


def x2(im):
    return im.resize((im.width * Z, im.height * Z), Image.NEAREST)


# ------------------------------------------------------------------ fondo
def fondos(dy=0):
    """9 fondos de 80x80 (ciclo de parpadeo de estrellas) con la sombra de sus pies (bajada `dy` px), cuantizados con una paleta común."""
    bs = [np.asarray(f.convert("RGB")).astype(float) for f in fn.ciclo(con_luna=False, luna=LUNA, suelo_fila=SUELO_VENTANA, x_suelo=1200)]
    yy, xx = np.mgrid[0:VN, 0:VN]
    cx = OX + Z * 26 - VX                       # centro de los pies en la ventana
    for rx, ry, k in ((30, 3.2, 0.82), (22, 2.4, 0.78)):
        m = ((xx - cx) / rx) ** 2 + ((yy - PIES - dy) / ry) ** 2 <= 1
        for b in bs: b[m] *= k
    pila = np.concatenate([b.astype(np.uint8) for b in bs], 0)
    q = Image.fromarray(pila).quantize(colors=K_FONDO, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    q = np.asarray(q)
    return [Image.fromarray(q[i * VN:(i + 1) * VN]).convert("RGBA") for i in range(len(bs))]


def fondos_desplazados(dy):
    return fondos(dy)


# ------------------------------------------------------------------ nieve
def copos(n, semilla, tam):
    rng = np.random.default_rng(semilla)
    return [dict(x=rng.uniform(0, VN), y=rng.uniform(0, VN), fase=rng.uniform(0, 1), amp=rng.uniform(0.6, 2.0), tam=tam) for _ in range(n)]


LEJOS, CERCA = copos(30, 7, 1), copos(9, 11, 2)


def nieve(t, lista, color):
    """Capa de 126x126 con los copos dentro de la ventana. Bajan 80 px por bucle (3,3 px por paso, unos 28 px/s) y oscilan de lado con periodo de medio bucle."""
    a = np.zeros((126, 126, 4), np.uint8)
    for c in lista:
        y = (c["y"] + VN * t / N) % VN
        x = (c["x"] + c["amp"] * math.sin(2 * math.pi * (2 * t / N + c["fase"]))) % VN
        x0, y0 = VX + int(x), VY + int(y)
        for dx in range(c["tam"]):
            for dy in range(c["tam"]):
                if VX <= x0 + dx < VX + VN and VY <= y0 + dy < VY + VN:
                    a[y0 + dy, x0 + dx] = color + (255,)
    return Image.fromarray(a, "RGBA")


# ------------------------------------------------------------------ destellos
def particulas():
    """Dos grupos: 14 destellos que salen de la estrella en abanico y 14 de purpurina que caen por delante de su cuerpo en el momento del cambio."""
    rng = np.random.default_rng(3)
    ps = []
    for k in range(14):
        ang = 2 * math.pi * (k / 14 + rng.uniform(-0.03, 0.03)) - math.pi / 2
        vel = rng.uniform(1.6, 2.8)
        ps.append(dict(x0=ESTRELLA[0], y0=ESTRELLA[1], vx=vel * math.cos(ang), vy=vel * math.sin(ang) - 0.6, g=0.18,
                       t0=T_DESTELLOS + (k % 3), vida=VIDA - (k % 3)))
    for k in range(14):
        ps.append(dict(x0=6 + 42 * (k + rng.uniform(0, 0.8)) / 14, y0=rng.uniform(4, 26), vx=rng.uniform(-0.3, 0.3), vy=rng.uniform(1.2, 2.2), g=0.08,
                       t0=T_PURPURINA + (k % 3), vida=7 + (k % 2)))
    return ps


PARTICULAS = particulas()
CRUZ = [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]
ASPA = [(0, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)]


def destellos(t):
    """Capa de 126x126: destellos dibujados a la escala del sprite (bloques de 2x2) que salen de la estrella y caen con gravedad."""
    capa = Image.new("RGBA", (126 // Z + 2, 126 // Z + 2), (0, 0, 0, 0))
    a = np.array(capa)
    for p in PARTICULAS:
        e = (t - p["t0"]) % N
        if e >= p["vida"]: continue
        x = p["x0"] + p["vx"] * e
        y = p["y0"] + p["vy"] * e + p["g"] * e * e
        cx, cy = (OX / Z) + x, (OY / Z) + y
        col = (255, 255, 240) if e < 3 else (255, 230, 120) if e < 6 else (230, 170, 50)
        forma = CRUZ if (e + p["t0"]) % 2 == 0 else (ASPA if e < 5 else [(0, 0)])
        if e >= p["vida"] - 2: forma = [(0, 0)]
        for dx, dy in forma:
            px, py = int(round(cx)) + dx, int(round(cy)) + dy
            if 0 <= px < a.shape[1] and 0 <= py < a.shape[0]:
                a[py, px] = col + (255,)
    capa = Image.fromarray(a, "RGBA").resize(((126 // Z + 2) * Z, (126 // Z + 2) * Z), Image.NEAREST)
    return capa.crop((0, 0, 126, 126))


# ------------------------------------------------------------------ composición
def render():
    """Devuelve (fotogramas RGB 126x126, capas de abajo RGBA, capas de arriba RGBA)."""
    V = cargar()
    bgs = fondos()
    fin, inf, sup = [], [], []
    for t in range(N):
        base = Image.new("RGBA", (126, 126), (0, 0, 0, 255))
        base.paste(bgs[int(t * len(bgs) / N)], (VX, VY))
        base.alpha_composite(nieve(t, LEJOS, (196, 210, 238)))
        base.alpha_composite(mk.frame_126(t, t in DESTELLO_MARCO))
        inf.append(base.copy())
        arriba = Image.new("RGBA", (126, 126), (0, 0, 0, 0))
        spr = x2(iluminar(V[GUION[t]], BRILLO.get(t, 0)))
        fn.pegar(arriba, spr, OX, OY)
        arriba.alpha_composite(nieve(t, CERCA, (244, 248, 255)))
        arriba.alpha_composite(destellos(t))
        sup.append(arriba)
        c = base.copy(); c.alpha_composite(arriba)
        fin.append(c.convert("RGB"))
    return fin, inf, sup


def gif_local(frames, ruta, dur):
    """GIF con paleta propia por fotograma (sin agrupar colores si el fotograma cabe en 256)."""
    k = lambda a: a[..., 0].astype(np.uint32) << 16 | a[..., 1].astype(np.uint32) << 8 | a[..., 2]
    ps, agrupados = [], 0
    for fr in frames:
        a = np.asarray(fr.convert("RGB")); keys = np.unique(k(a))
        if len(keys) <= 256:
            pal = np.zeros(768, np.uint8)
            pal[0:len(keys) * 3:3], pal[1:len(keys) * 3:3], pal[2:len(keys) * 3:3] = keys >> 16, keys >> 8 & 255, keys & 255
            p = Image.fromarray(np.searchsorted(keys, k(a)).astype(np.uint8), "P"); p.putpalette(pal.tolist())
        else:
            p = fr.convert("RGB").quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE); agrupados += 1
        ps.append(p)
    ps[0].save(ruta, save_all=True, append_images=ps[1:], duration=dur, loop=0, disposal=1, optimize=False)
    return agrupados


def momentos(frames, idx, ruta, cols=4, lado=252):
    filas = (len(idx) + cols - 1) // cols
    s = Image.new("RGB", (cols * (lado + 4), filas * (lado + 4)), (20, 20, 24))
    for j, i in enumerate(idx):
        s.paste(frames[i].resize((lado, lado), Image.NEAREST), ((j % cols) * (lado + 4), (j // cols) * (lado + 4)))
    s.save(ruta)


if __name__ == "__main__":
    assert len(GUION) == N, len(GUION)
    out = HERE / "salida"; out.mkdir(exist_ok=True)
    fin, _, _ = render()
    n = max(len(np.unique(np.asarray(f).reshape(-1, 3), axis=0)) for f in fin)
    ag = gif_local([f.resize((504, 504), Image.NEAREST) for f in fin], out / "prueba_x4.gif", TICK)
    print(N, "pasos de", TICK, "ms; colores máx", n, "; agrupados", ag)
    momentos(fin, [0, 2, 5, 8, 11, 14, 17, 20, 21, 22, 23, 1], out / "prueba_momentos.png")
