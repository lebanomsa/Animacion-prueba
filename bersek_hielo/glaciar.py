"""Bersek Glaciar: recoloreado estricto de las hojas de idle y victoria, con comprobaciones.

`recolorear_estricto` falla si encuentra en el sprite un color que no esté en la paleta (o el contorno negro), así que ningún píxel puede quedarse
con su color original por descuido. `verificar` repite la comprobación desde fuera: compara cada fotograma original con su versión Glaciar
y cuenta, píxel a píxel, los que no cambiaron, los que cambiaron a un color equivocado y los que cambiaron de transparencia.

Las celdas de la hoja están alineadas por la esquina inferior derecha (referencia de colocación de la hoja), así que se usan sin recortar.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "bersek"))
import hoja_bersek as hb     # noqa: E402
import paletas as pl         # noqa: E402

GLACIAR = pl.PALETAS["B_glaciar"]
CONTORNO = (0, 0, 0)
VERDE, MAGENTA = (0, 255, 0), (255, 0, 255)


def celdas(region):
    """Celdas completas (sin recortar al contenido), con el verde y el magenta del borde de la hoja vueltos transparentes."""
    out = []
    for c in hb.region(*region):
        a = np.array(hb.recorte(c))
        borde = ((a[..., :3] == VERDE).all(-1) | (a[..., :3] == MAGENTA).all(-1)) & (a[..., 3] == 255)
        a[borde] = 0
        a[a[..., 3] == 0] = 0
        out.append(Image.fromarray(a, "RGBA"))
    return out


IDLE = (10, 60, 0, 500)
VICTORIA = (80, 132, 0, 710)


def recolorear_estricto(img, paleta=GLACIAR):
    a = np.array(img)
    op = a[..., 3] > 0
    cols = {tuple(c) for c in a[op][:, :3].tolist()}
    desconocidos = cols - set(paleta) - {CONTORNO}
    if desconocidos:
        raise ValueError(f"colores sin asignar en la paleta: {sorted(desconocidos)}")
    b = a.copy()
    for orig, nuevo in paleta.items():
        m = (a[..., :3] == orig).all(-1) & op
        b[m, :3] = nuevo
    return Image.fromarray(b, "RGBA")


def verificar(originales, nuevos, paleta=GLACIAR, nombre=""):
    """Devuelve una lista de problemas (vacía si todo está bien) y un resumen por fotograma."""
    problemas, resumen = [], []
    permitidos = set(paleta.values()) | {CONTORNO}
    for k, (o, n) in enumerate(zip(originales, nuevos)):
        a, b = np.asarray(o).astype(int), np.asarray(n).astype(int)
        if a.shape != b.shape: problemas.append(f"{nombre} {k}: tamaño distinto"); continue
        op_a, op_b = a[..., 3] > 0, b[..., 3] > 0
        if (op_a != op_b).any(): problemas.append(f"{nombre} {k}: {int((op_a != op_b).sum())} píxeles cambiaron de transparencia")
        sin_cambio = op_a & (a[..., :3] == b[..., :3]).all(-1) & ~(a[..., :3] == CONTORNO).all(-1)
        if sin_cambio.any(): problemas.append(f"{nombre} {k}: {int(sin_cambio.sum())} píxeles conservan su color original")
        mal = 0
        for y, x in zip(*np.where(op_a)):
            orig = tuple(a[y, x, :3]); esperado = CONTORNO if orig == CONTORNO else paleta[orig]
            if tuple(b[y, x, :3]) != esperado: mal += 1
        if mal: problemas.append(f"{nombre} {k}: {mal} píxeles con un color distinto del que les toca")
        cols_b = {tuple(c) for c in b[op_b][:, :3].tolist()}
        if cols_b - permitidos: problemas.append(f"{nombre} {k}: colores fuera de la paleta Glaciar: {sorted(cols_b - permitidos)}")
        restos = cols_b & (set(paleta) - set(paleta.values()))
        if restos: problemas.append(f"{nombre} {k}: quedan colores originales: {sorted(restos)}")
        resumen.append((k, int(op_a.sum()), int((op_a & ~(a[..., :3] == CONTORNO).all(-1)).sum())))
    return problemas, resumen


def cargar():
    """(idle original, idle glaciar, victoria original, victoria glaciar)."""
    io, vo = celdas(IDLE), celdas(VICTORIA)
    return io, [recolorear_estricto(f) for f in io], vo, [recolorear_estricto(f) for f in vo]


if __name__ == "__main__":
    io, ig, vo, vg = cargar()
    for nombre, o, n in (("idle", io, ig), ("victoria", vo, vg)):
        p, r = verificar(o, n, nombre=nombre)
        print(nombre, len(o), "fotogramas; opacos / opacos sin contorno por fotograma:", [(x, y) for _, x, y in r])
        print("  problemas:", p if p else "ninguno")
