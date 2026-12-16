"""Esqueleto navideño: extracción limpia de los 5 fotogramas de 'Esqueleto navideño.png' (captura ampliada y suavizada, 2400x713).

La imagen no es una ampliación exacta de un sprite (los "píxeles" no caen en una rejilla regular), así que no se puede recuperar el
sprite original por rejilla. En su lugar se reduce a la mitad de su detalle visible:
  1. Máscara del fondo: relleno desde los bordes con el color casi blanco (253,253,253) y tolerancia; lo que queda encerrado por el contorno
     negro (gorro blanco, dientes) se conserva.
  2. Reducción por 4 (126 de 504 equivale a un píxel del sprite = un píxel de la rejilla de 126): promedio de los píxeles de primer plano de cada
     bloque de 4x4 (los del fondo no cuentan, así no sale halo blanco) y alfa duro (primer plano si ≥ 50 % del bloque).
  3. Una única paleta de PALETA colores para los cinco fotogramas, sin tramado.
  4. Alineación: los pies de todos los fotogramas en la misma fila, y el centro de las botas en la misma columna.
"""
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
FUENTE = HERE / "fuentes" / "esqueleto_navideno.png"
CAJAS = [(231, 534, 292, 619), (697, 998, 275, 619), (1180, 1483, 249, 621), (1647, 1944, 242, 621), (2049, 2358, 233, 624)]
F = 4
PALETA = 40
TOL = 14


def fondo_mascara(rgb):
    """True donde hay fondo: píxeles casi blancos conectados con el borde del recorte."""
    h, w, _ = rgb.shape
    cerca = (np.abs(rgb.astype(int) - np.array([253, 253, 253])).max(-1) <= TOL) | (rgb.min(-1) >= 249)
    fondo = np.zeros((h, w), bool)
    pila = [(0, x) for x in range(w)] + [(h - 1, x) for x in range(w)] + [(y, 0) for y in range(h)] + [(y, w - 1) for y in range(h)]
    pila = [p for p in pila if cerca[p]]
    for p in pila: fondo[p] = True
    while pila:
        y, x = pila.pop()
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and cerca[ny, nx] and not fondo[ny, nx]:
                fondo[ny, nx] = True; pila.append((ny, nx))
    return fondo


def quitar_halo(rgb, fondo, radio=3, luz=150):
    """El suavizado de la captura deja un borde claro entre el contorno negro y el fondo: los píxeles claros a menos de `radio` px del fondo pasan a ser fondo."""
    cerca = fondo.copy()
    for _ in range(radio):
        n = cerca.copy()
        n[1:] |= cerca[:-1]; n[:-1] |= cerca[1:]; n[:, 1:] |= cerca[:, :-1]; n[:, :-1] |= cerca[:, 1:]
        cerca = n
    return fondo | (cerca & (rgb.mean(-1) > luz))


def recortar(k, margen=8):
    """Recorte del fotograma k con su máscara de primer plano; el recorte se ajusta a múltiplos de F."""
    im = np.array(Image.open(FUENTE).convert("RGB"))
    x0, x1, y0, y1 = CAJAS[k]
    x0, y0 = x0 - margen, y0 - margen
    w = ((x1 - x0 + margen) // F + 1) * F
    h = ((y1 - y0 + margen) // F + 1) * F
    rgb = im[y0:y0 + h, x0:x0 + w]
    fondo = fondo_mascara(rgb)
    return rgb, ~quitar_halo(rgb, fondo)


def reducir(rgb, fg):
    h, w, _ = rgb.shape
    bl = rgb.astype(float).reshape(h // F, F, w // F, F, 3).transpose(0, 2, 1, 3, 4).reshape(h // F, w // F, F * F, 3)
    m = fg.reshape(h // F, F, w // F, F).transpose(0, 2, 1, 3).reshape(h // F, w // F, F * F)
    n = m.sum(-1)
    col = (bl * m[..., None]).sum(2) / np.maximum(n, 1)[..., None]
    return col, n >= (F * F) / 2


def cargar_todos():
    cols, masks = [], []
    for k in range(5):
        rgb, fg = recortar(k)
        c, m = reducir(rgb, fg)
        cols.append(c); masks.append(m)
    return cols, masks


def cuantizar(cols, masks, n=PALETA):
    """Paleta común a los cinco fotogramas (solo píxeles de primer plano)."""
    todo = np.concatenate([c[m] for c, m in zip(cols, masks)]).astype(np.uint8)
    q = Image.fromarray(todo.reshape(-1, 1, 3), "RGB").quantize(colors=n, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = np.array(q.getpalette()[:n * 3], np.uint8).reshape(-1, 3)
    out = []
    for c, m in zip(cols, masks):
        flat = c.reshape(-1, 3)
        d = ((flat[:, None, :].astype(int) - pal[None].astype(int)) ** 2).sum(-1)
        idx = d.argmin(1)
        rgba = np.zeros((c.shape[0], c.shape[1], 4), np.uint8)
        rgba[..., :3] = pal[idx].reshape(c.shape)
        rgba[..., 3] = np.where(m, 255, 0)
        rgba[~m, :3] = 0
        out.append(Image.fromarray(rgba, "RGBA"))
    return out, pal


def recorte_ajustado(im):
    a = np.array(im)
    ys, xs = np.where(a[..., 3] > 0)
    return im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))


def ancla(im):
    """(x, y) de apoyo: centro de las botas (filas más bajas del sprite, 6 filas) y fila más baja."""
    a = np.array(im)[..., 3] > 0
    ys, xs = np.where(a)
    yb = ys.max()
    zona = a[yb - 5:yb + 1]
    xs_b = np.where(zona.any(0))[0]
    return int(round((xs_b.min() + xs_b.max()) / 2)), int(yb)


def fotogramas():
    """Los 5 fotogramas ya reducidos y cuantizados, sin recortar (el mismo lienzo para cada uno, alineados por los pies)."""
    cols, masks = cargar_todos()
    ims, pal = cuantizar(cols, masks)
    anclas = [ancla(i) for i in ims]
    ax = max(a[0] for a in anclas); ay = max(a[1] for a in anclas)
    W = max(i.width - a[0] for i, a in zip(ims, anclas)) + ax
    H = max(i.height - a[1] for i, a in zip(ims, anclas)) + ay
    out = []
    for im, (x, y) in zip(ims, anclas):
        lienzo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        lienzo.alpha_composite(im, (ax - x, ay - y))
        out.append(lienzo)
    return out, pal, (ax, ay)


if __name__ == "__main__":
    fr, pal, an = fotogramas()
    print(len(fr), fr[0].size, "ancla", an, "colores", len(pal))
    for i, f in enumerate(fr):
        a = np.array(f)[..., 3] > 0
        ys, xs = np.where(a)
        print(i + 1, "ancho", xs.max() - xs.min() + 1, "alto", ys.max() - ys.min() + 1, "px", int(a.sum()))
    s = Image.new("RGBA", (fr[0].width * 5 * 4 + 40, fr[0].height * 4 + 20), (60, 60, 80, 255))
    for i, f in enumerate(fr):
        s.alpha_composite(f.resize((f.width * 4, f.height * 4), Image.NEAREST), (10 + i * (f.width * 4 + 5), 10))
    s.convert("RGB").save(HERE / "analisis_reduccion.png")
