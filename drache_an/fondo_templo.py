"""Fondo del templo (Metal Slug Attack, stage 30-01; rip de Midian-P, ordenado por Patchworks) con sus antorchas animadas.

`ventana(fase, golpe, noche)` devuelve los 320x320 que van dentro del marco, a la misma escala que Drache (1,5x).
"""
import numpy as np
from PIL import Image

from comun import R
from reposo_detalles import scale2x

HOJA = R / "Fondo drache año nuevo.png"
FONDO = (4, 16, 982, 242)                                      # caja del fondo dentro de la hoja
CELDAS = [[(x, 261, x + 65, 351) for x in (4, 72, 140, 208, 276, 344, 412)],
          [(x, 261, x + 64, 351) for x in (484, 551, 618, 685, 752, 819, 886)]]
ANTORCHAS = [(393, 1), (521, 0)]                               # (x en el fondo, juego de cuadros) de las dos que rodean la estatua
AY = 71
X0, ANCHO = 383, 213                                           # recorte centrado en la estatua
ARRIBA, ABAJO = 18, 195                                        # el borde del suelo queda al pie de la ventana; 18 filas de muro reflejadas arriba
FRIO = np.array([(5, 5, 16), (13, 15, 38), (27, 31, 70), (48, 56, 112), (84, 98, 164), (150, 164, 220)], float)

_c = {}


def _cargar():
    if not _c:
        im = np.array(Image.open(HOJA).convert("RGB"))
        _c["fondo"] = im[FONDO[1]:FONDO[3], FONDO[0]:FONDO[2]]
        _c["antorchas"] = [[im[y0:y1, x0:x1] for x0, y0, x1, y1 in juego] for juego in CELDAS]
    return _c


def ventana(fase, golpe=0.0, noche=False):
    """fase: cuadro de la antorcha (0..6). golpe: 0..1, cuánto avivan el golpe las antorchas. noche: piedra en tono frío."""
    c = _cargar()
    f = c["fondo"].copy()
    for x, juego in ANTORCHAS:
        celda = c["antorchas"][juego][(fase + 3 * juego) % 7]
        celda = celda[1:-1, 1:-1]                              # las celdas y el fondo traen 1 px de borde negro
        f[AY + 1:AY + 1 + celda.shape[0], x + 1:x + 1 + celda.shape[1]] = celda
    a = np.concatenate([f[1:ARRIBA + 1][::-1], f[1:ABAJO]])[:, X0:X0 + ANCHO].astype(float)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    d = np.full(a.shape[:2], 1e9)
    for x, _ in ANTORCHAS:
        d = np.minimum(d, np.hypot(xx - (x + 32 - X0), (yy - (AY + 36 + ARRIBA)) * .9))
    radio = 30 + 62 * golpe + (1.5 if fase % 2 else 0)
    luz = np.clip((radio + 22 - d) / 36, 0, 1)
    luz = np.floor(luz * 4 + .5) / 4                            # luz en escalones, como en píxel art
    llama = (a[..., 0] > 190) & (a[..., 1] > 90) & (d < 34)
    if noche:
        lum = a @ [.299, .587, .114]
        frio = np.stack([np.interp(lum, [0, 14, 30, 52, 84, 150], FRIO[:, i]) for i in range(3)], -1)
        out = frio * (1 - luz[..., None]) + a * .92 * luz[..., None]
    else:
        out = np.minimum(a * (1 + (.3 * golpe * luz)[..., None]), 255)
    out[llama] = a[llama]
    rgba = np.dstack([out.astype(np.uint8), np.full(a.shape[:2], 255, np.uint8)])
    return Image.fromarray(scale2x(scale2x(rgba))).resize((320, 320), Image.NEAREST)
