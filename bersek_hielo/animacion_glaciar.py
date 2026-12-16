"""Bersek Glaciar: victoria en bucle de ida y vuelta, a tamaño nativo (1x), dentro del marco de hielo.

Sprites: hoja 'Special Bersek.png' (idle y victoria) recoloreada con la paleta Glaciar (glaciar.py, recoloreado estricto y verificado).
Las celdas de la hoja comparten la esquina inferior derecha, así que todas se pegan con esa esquina en el mismo punto.

Bucle de 32 pasos de 100 ms (3,2 s):
   0-7   idle 0..7 (espera con chispas)
   8-13  victoria 0..5: estalla en chispas, deja caer el cañón y se sienta sobre él
  14-26  victoria 6..9 respirando (6,7,8,9,8,7,6,7,8,9,8,7,6)
  27-31  victoria 5..1 al revés: se levanta y recoge el cañón; el idle 0 del paso 0 es casi igual a la victoria 0
Fondo: 'nieve stage.png' (cielo estrellado sin luna, bosque nevado y suelo de nieve plano), con nieve que cae en dos capas.
Marco: marco_glaciar.py.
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

TICK, N = 100, 32
VX, VY, VN = 23, 23, 80
SUELO = 70                      # fila de la ventana donde apoya
ESQUINA = (VX + 74, VY + SUELO + 2)   # esquina inferior derecha de las celdas en la rejilla de 126 (la fila de pies es 2 px sobre el borde de la celda)
X_SUELO = 1690                  # tramo plano del suelo de nieve
K_FONDO = 96

GUION = ([("idle", k) for k in range(8)] + [("vic", k) for k in range(6)]
         + [("vic", k) for k in (6, 7, 8, 9, 8, 7, 6, 7, 8, 9, 8, 7, 6)] + [("vic", k) for k in (5, 4, 3, 2, 1)])


def fondos():
    bs = [np.asarray(f.convert("RGB")).astype(float) for f in fn.ciclo(con_luna=False, luna=(62, 20), suelo_fila=SUELO, x_suelo=X_SUELO)]
    yy, xx = np.mgrid[0:VN, 0:VN]
    cx = ESQUINA[0] - VX - 32
    for rx, ry, k in ((30, 3.0, 0.84), (20, 2.2, 0.80)):
        m = ((xx - cx) / rx) ** 2 + ((yy - SUELO) / ry) ** 2 <= 1
        for b in bs: b[m] *= k
    pila = np.concatenate([b.astype(np.uint8) for b in bs], 0)
    q = np.asarray(Image.fromarray(pila).quantize(colors=K_FONDO, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB"))
    return [Image.fromarray(q[i * VN:(i + 1) * VN]).convert("RGBA") for i in range(len(bs))]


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


def sprites():
    io, ig, vo, vg = gl.cargar()
    return {"idle": ig, "vic": vg}, {"idle": io, "vic": vo}


def colocar(spr):
    """Capa de 126x126 con la celda pegada por su esquina inferior derecha."""
    c = Image.new("RGBA", (126, 126), (0, 0, 0, 0))
    fn.pegar(c, spr, ESQUINA[0] - spr.width, ESQUINA[1] - spr.height)
    return c


def render():
    """(fotogramas RGB, capas de abajo, capas de arriba, capas solo de Bersek) de 126x126."""
    S, _ = sprites()
    bgs = fondos()
    fin, inf, sup, solo = [], [], [], []
    for t, (h, k) in enumerate(GUION):
        base = Image.new("RGBA", (126, 126), (0, 0, 0, 255))
        base.paste(bgs[int(t * len(bgs) / N)], (VX, VY))
        base.alpha_composite(nieve(t, LEJOS, (190, 206, 236)))
        base.alpha_composite(mk.frame_126(t))
        inf.append(base.copy())
        b = colocar(S[h][k]); solo.append(b)
        arriba = b.copy(); arriba.alpha_composite(nieve(t, CERCA, (244, 248, 255)))
        sup.append(arriba)
        c = base.copy(); c.alpha_composite(arriba); fin.append(c.convert("RGB"))
    return fin, inf, sup, solo


if __name__ == "__main__":
    assert len(GUION) == N
    out = HERE / "salida"; out.mkdir(exist_ok=True)
    fin, _, _, _ = render()
    print("colores máx", max(len(np.unique(np.asarray(f).reshape(-1, 3), axis=0)) for f in fin))
    gif_local([f.resize((504, 504), Image.NEAREST) for f in fin], out / "prueba_x4.gif", TICK)
    momentos(fin, list(range(N)), out / "prueba_bucle.png", cols=8, lado=200)
