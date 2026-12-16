"""Marco navideño para Aswang (estilo D, "Luces de árbol"): el marco de siempre (secuencia/marco.py) en verde pino y burdeos, con detalles en oro.

Coordenadas de la rejilla de 128x128 (ventana 24..103; banda exterior de 4 px: filas/columnas 1..4 y 123..126).
  * arriba: nieve acumulada sobre la banda, con goteras irregulares
  * guirnalda: cable verde oscuro con bombillas de 2x2 por la banda exterior (debajo de la nieve, a los lados y abajo);
    las bombillas se encienden en cadena (ciclo de 8 pasos) y todas a la vez durante el destello del final del bucle
  * esquinas: acebo (dos hojas y tres bayas)
  * abajo al centro: lazo rojo con nudo dorado
  * anillo de la ventana: hilo dorado, como el borde de la falda
Los colores de las bombillas son los de las luces de su pelo, más apagados cuando no están encendidas.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "secuencia"))
import marco  # noqa: E402

PINO = [(0.0, (4, 14, 8)), (0.3, (12, 40, 22)), (0.6, (28, 78, 44)), (0.85, (54, 116, 66)), (1.0, (96, 156, 100))]
BURDEOS = [(0.0, (20, 3, 7)), (0.3, (66, 10, 22)), (0.6, (116, 22, 38)), (0.85, (160, 40, 54)), (1.0, (196, 84, 92))]
K_MARCO = 40

ORO, ORO_C, ORO_O = (236, 186, 52), (255, 236, 150), (150, 100, 20)
CABLE = (14, 44, 22)
NIEVE, NIEVE_S, NIEVE_B = (236, 244, 255), (186, 204, 232), (255, 255, 255)
BOMBILLAS = [(222, 52, 52), (246, 196, 52), (70, 140, 236), (72, 196, 98), (236, 120, 180)]
HOJA, HOJA_C, HOJA_O = (40, 120, 56), (90, 170, 90), (14, 50, 22)
BAYA, BAYA_C = (210, 30, 40), (255, 140, 140)
LAZO, LAZO_C, LAZO_O = (200, 30, 44), (250, 110, 110), (110, 10, 24)


class Pincel:
    def __init__(self, img):
        self.img, self.op = img, img[..., 3] > 0

    def put(self, x, y, col, forzar=False):
        if 0 <= x < 128 and 0 <= y < 128 and (forzar or self.op[y, x]):
            self.img[y, x, :3] = col
            if forzar: self.img[y, x, 3] = 255

    def forma(self, filas, x0, y0, colores, forzar=False):
        """`filas`: lista de cadenas; cada carácter es una clave de `colores` ('.' = nada)."""
        for j, fila in enumerate(filas):
            for i, ch in enumerate(fila):
                if ch != ".": self.put(x0 + i, y0 + j, colores[ch], forzar)


def agrupar(rgb, k):
    q = Image.fromarray(rgb.reshape(-1, 1, 3).astype(np.uint8), "RGB").quantize(colors=k, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = np.array(q.getpalette()[:768], np.uint8).reshape(-1, 3)
    return pal[np.asarray(q).reshape(-1)]


def apagar(c, f=0.42):
    return tuple(int(v * f) for v in c)


# ------------------------------------------------------------------ posiciones de la guirnalda
def guirnalda():
    """Lista de (x, y, lado) de las bombillas (esquina superior izquierda del 2x2) y puntos del cable, recorriendo la banda en sentido horario."""
    bombillas, cable = [], []
    # arriba, bajo la nieve (fila 3..4), sin las esquinas
    for x in range(12, 116):
        cable.append((x, 4 + (1 if (x // 4) % 2 else 0)))
    for x in range(14, 114, 8):
        bombillas.append((x, 5, "arriba"))
    # derecha (columnas 2..3)
    for y in range(10, 118):
        cable.append((124 - (1 if (y // 4) % 2 else 0), y))
    for y in range(14, 116, 8):
        bombillas.append((123, y, "der"))
    # abajo (filas 123..124), sin el lazo del centro
    for x in range(10, 118):
        if not 51 <= x <= 76: cable.append((x, 124 - (1 if (x // 4) % 2 else 0)))
    for x in list(range(108, 76, -8)) + list(range(48, 10, -8)):
        bombillas.append((x, 123, "abajo"))
    # izquierda
    for y in range(10, 118):
        cable.append((3 + (1 if (y // 4) % 2 else 0), y))
    for y in range(110, 12, -8):
        bombillas.append((3, y, "izq"))
    return bombillas, cable


BOMB, CABLE_PTS = guirnalda()


# ------------------------------------------------------------------ detalles
def nieve_arriba(p):
    """Capa de nieve sobre la banda de arriba (filas 1..3, visible tras recortar el borde) con goteras irregulares hasta la fila 6."""
    for x in range(1, 127):
        for y in (1, 2): p.put(x, y, NIEVE)
        p.put(x, 3, NIEVE if (x * 7) % 5 else NIEVE_S)
    for x in range(2, 126):
        h = (x * 37 + 11) % 9
        largo = 3 if h == 0 else 2 if h in (3, 7) else 1 if h in (1, 5) else 0
        for k in range(largo): p.put(x, 4 + k, NIEVE_S if k else NIEVE)
    for x in range(4, 124, 9): p.put(x, 1, NIEVE_B); p.put(x + 1, 1, NIEVE_B)


def acebo(p, x0, y0, espejo_x=False, espejo_y=False):
    """Ramita de acebo de 10x9: dos hojas en abanico y tres bayas."""
    f = ["oo........",
         "oHHo..o...",
         ".oHhHoHo..",
         "..oHHHhHo.",
         "...oHHHHHo",
         "..oHHBBoo.",
         ".oHHoBbB..",
         ".ooo..BB..",
         ".........."]
    filas = [r[::-1] if espejo_x else r for r in f]
    if espejo_y: filas = filas[::-1]
    p.forma(filas, x0, y0, {"o": HOJA_O, "H": HOJA, "h": HOJA_C, "B": BAYA, "b": BAYA_C})


def lazo(p):
    """Lazo rojo de 19x8 con nudo dorado, abajo en el centro."""
    f = ["oLLo.............oLLo",
         "oLlLLo.........oLLlLo",
         ".oLLLLoo..N..ooLLLLo.",
         ".oLLLLLLoNNNoLLLLLLo.",
         ".oLLLLLLoNnNoLLLLLLo.",
         "oLLLLoo..oNo..ooLLLLo",
         "oLLo.....oLLo.....oLLo",
         ".........oL.Lo........"]
    p.forma(f, 53, 119, {"o": LAZO_O, "L": LAZO, "l": LAZO_C, "N": ORO, "n": ORO_C})


def hilo_oro(p):
    for k in range(24, 104):
        for (x, y) in ((k, 23), (k, 104), (23, k), (104, k)):
            p.put(x, y, ORO_O if (k % 6 == 0) else ORO)
    for (x, y) in ((23, 23), (104, 23), (23, 104), (104, 104)):
        p.put(x, y, ORO_C)


def luces(p, t, destello):
    for (x, y) in CABLE_PTS:
        p.put(x, y, CABLE)
    for i, (x, y, _) in enumerate(BOMB):
        col = BOMBILLAS[i % len(BOMBILLAS)]
        encendida = destello or (i + t // 2) % 4 == 0
        c = col if encendida else apagar(col)
        for dx in (0, 1):
            for dy in (0, 1):
                p.put(x + dx, y + dy, c)
        if encendida: p.put(x, y, tuple(min(255, v + 90) for v in col))


def build(t=0, destello=False):
    fr, win = marco.build(PINO, BURDEOS)
    img = np.array(fr)
    o = img[..., 3] > 0
    img[..., :3][o] = agrupar(img[..., :3][o], K_MARCO)
    p = Pincel(img)
    hilo_oro(p)
    luces(p, t, destello)
    nieve_arriba(p)
    acebo(p, 1, 2)
    acebo(p, 117, 2, espejo_x=True)
    acebo(p, 1, 117, espejo_y=True)
    acebo(p, 117, 117, espejo_x=True, espejo_y=True)
    lazo(p)
    return img


def frame_126(t=0, destello=False):
    return Image.fromarray(build(t, destello), "RGBA").crop((1, 1, 127, 127))


if __name__ == "__main__":
    out = HERE / "analisis"; out.mkdir(exist_ok=True)
    ims = []
    for t, dest in ((0, False), (2, False), (4, True)):
        bg = Image.new("RGBA", (126, 126), (255, 0, 255, 255)); bg.alpha_composite(frame_126(t, dest))
        ims.append(bg.convert("RGB").resize((504, 504), Image.NEAREST))
    s = Image.new("RGB", (504 * 3 + 20, 504), (30, 30, 30))
    for i, im in enumerate(ims): s.paste(im, (i * 514, 0))
    s.save(out / "marco_navidad_solo.png")
    print("ok")
