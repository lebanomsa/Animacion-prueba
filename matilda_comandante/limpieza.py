"""Matilda comandante: devuelve a su rejilla de píxeles original los 15 fotogramas del rediseño.

'matilda_comandante_transparente.png' (2016 x 506) es la hoja original 'matilda victoria.PNG' (1131 x 284) ampliada 1,7825 veces y repintada, con
el fondo magenta quitado a partir de un JPEG (de ahí el ruido y el borde magenta). Como la ampliación conserva la rejilla de la hoja original, cada
píxel del sprite original corresponde a un bloque de 1,78 x 1,78 px del archivo nuevo, y se recupera el pixel art así:

  1. Cada píxel nativo se toma de su bloque: color = mediana de los píxeles opacos y sin tinte magenta del bloque; opaco si lo es la mitad o más.
  2. Efectos (las ráfagas de notas, que el rediseño no cambió): si el píxel original es de un color de efecto, se toma el color original exacto,
     salvo que el rediseño tenga ahí un píxel del personaje (el personaje va por delante).
  3. Borde magenta: un píxel de borde con exceso de magenta (min(R,B) - G) mucho mayor que el de sus vecinos del interior se sustituye por el color de esos vecinos.
  4. Paleta del personaje: los colores se agrupan en PALETA colores con k-medias; los efectos conservan sus 9 colores originales.
Los fotogramas se cortan como en victoria/make_victoria.py (celdas de 94 x 122, paso 100, filas en y = 11 y 151).
"""
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).parent
ROOT = HERE.parent
NUEVA = ROOT / "referencias" / "matilda_comandante_transparente.png"
ORIGINAL = ROOT / "matilda victoria.PNG"
MAG = (248, 0, 248)
CELL_W, CELL_H, PITCH, ROW_Y, COLS, N = 94, 122, 100, (11, 151), 11, 15
PALETA = 40
EFECTOS = [(240, 112, 176), (0, 144, 208), (248, 232, 112), (200, 208, 224), (216, 136, 248), (248, 176, 120), (216, 160, 200), (128, 160, 168), (232, 184, 184)]


def tinte(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    return (np.minimum(r, b) > 30) & (g < 0.45 * np.minimum(r, b)) & (np.abs(r - b) < 70)


def muestrear():
    """Hoja reconstruida a la rejilla original: (array RGBA de 284 x 1131, máscara de píxeles con tinte que quedaron)."""
    nueva = np.array(Image.open(NUEVA).convert("RGBA")).astype(int)
    oh, ow = 284, 1131
    nh, nw = nueva.shape[:2]
    sx, sy = nw / ow, nh / oh
    ft = tinte(nueva[..., :3])
    out = np.zeros((oh, ow, 4), int)
    for j in range(oh):
        ya, yb = int(round(j * sy)), max(int(round((j + 1) * sy)), int(round(j * sy)) + 1)
        for i in range(ow):
            xa, xb = int(round(i * sx)), max(int(round((i + 1) * sx)), int(round(i * sx)) + 1)
            blk = nueva[ya:yb, xa:xb].reshape(-1, 4)
            op = blk[:, 3] > 0
            if op.sum() * 2 < len(blk): continue
            limpio = op & ~ft[ya:yb, xa:xb].reshape(-1)
            sel = blk[limpio] if limpio.any() else blk[op]
            out[j, i, :3] = np.median(sel[:, :3], axis=0)
            out[j, i, 3] = 255
    return out


def celda(a, k):
    r, c = divmod(k, COLS)
    x, y = 17 + PITCH * c, ROW_Y[r]
    return a[y:y + CELL_H, x:x + CELL_W].copy()


def exceso(rgb):
    return np.minimum(rgb[..., 0], rgb[..., 2]) - rgb[..., 1]


def quitar_borde(c, es_efecto, iters=3):
    """Sustituye los píxeles de borde con exceso de magenta por el color de sus vecinos del interior (solo personaje)."""
    c = c.copy()
    for _ in range(iters):
        op = c[..., 3] > 0
        borde = np.zeros_like(op)
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            borde |= op & ~np.roll(np.roll(op, dy, 0), dx, 1)
        e = exceso(c[..., :3])
        cambios = 0
        for y, x in zip(*np.where(borde & ~es_efecto)):
            ys, xs = slice(max(0, y - 1), y + 2), slice(max(0, x - 1), x + 2)
            vec = c[ys, xs]; ov = (vec[..., 3] > 0) & ~borde[ys, xs] & ~es_efecto[ys, xs]
            if not ov.any(): continue
            ev = e[ys, xs][ov]
            if e[y, x] - np.median(ev) > 45:
                c[y, x, :3] = np.round(vec[ov][:, :3].mean(0)); cambios += 1
        if not cambios: break
    return c


def kmedias(px, k, it=25, semilla=0):
    rng = np.random.default_rng(semilla)
    px = px.astype(float)
    cen = px[rng.choice(len(px), k, replace=False)]
    for _ in range(it):
        d = ((px[:, None] - cen[None]) ** 2).sum(-1); a = d.argmin(1)
        for j in range(k):
            m = a == j
            if m.any(): cen[j] = px[m].mean(0)
    d = ((px[:, None] - cen[None]) ** 2).sum(-1)
    return np.round(cen).astype(int), d.argmin(1)


def vecinos4(m):
    """True donde algún vecino (4) de la máscara m es True."""
    r = np.zeros_like(m)
    r[1:] |= m[:-1]; r[:-1] |= m[1:]; r[:, 1:] |= m[:, :-1]; r[:, :-1] |= m[:, 1:]
    return r


def aislados(c, es_efecto, umbral=110):
    """Quita el ruido del JPEG: un píxel cuyo color no está en ninguno de sus 8 vecinos y se parece (a menos de `umbral`) al color mayoritario de ellos toma ese color.
    Los detalles de 1 px que contrastan (dorado sobre azul marino, ojos) se conservan."""
    out = c.copy()
    h, w = c.shape[:2]
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if c[y, x, 3] == 0 or es_efecto[y, x]: continue
            vec = c[y - 1:y + 2, x - 1:x + 2].reshape(-1, 4)
            vec = np.delete(vec, 4, axis=0)
            vec = vec[vec[:, 3] > 0]
            if len(vec) < 6: continue
            cols, cnt = np.unique(vec[:, :3], axis=0, return_counts=True)
            if (np.abs(cols - c[y, x, :3]).sum(-1) == 0).any(): continue
            m = cols[cnt.argmax()]
            if cnt.max() >= 4 and np.sqrt(((m - c[y, x, :3]) ** 2).sum()) < umbral:
                out[y, x, :3] = m
    return out


def fotogramas():
    nueva = muestrear()
    orig = np.array(Image.open(ORIGINAL).convert("RGBA")).astype(int)
    efectos = np.array(EFECTOS)
    cels = []
    for k in range(N):
        cn, co = celda(nueva, k), celda(orig, k)
        o_mag = (co[..., 0] == MAG[0]) & (co[..., 1] == MAG[1]) & (co[..., 2] == MAG[2])
        o_efecto = (~o_mag) & (co[..., :3][..., None, :] == efectos[None, None]).all(-1).any(-1)
        c = cn.copy()
        # 1. efectos: color original exacto donde el rediseño tiene ese mismo efecto (color parecido) o no tiene nada; si tiene un color distinto, es el personaje
        lum = cn[..., :3] @ np.array([0.299, 0.587, 0.114])
        personaje = (cn[..., 3] > 0) & (lum < 90)          # los efectos son claros y saturados; lo oscuro por delante de ellos es el personaje (moño, contorno)
        pon = o_efecto & ~personaje
        c[pon] = np.concatenate([co[pon][:, :3], np.full((int(pon.sum()), 1), 255)], 1)
        # 2. restos de efecto del rediseño que el original no tenía (borde violeta de las ráfagas): fuera
        cerca_ef = pon | vecinos4(pon)
        cerca_ef = cerca_ef | vecinos4(cerca_ef)
        resto = (~pon) & (cn[..., 3] > 0) & cerca_ef & ((exceso(cn[..., :3]) > 30) | tinte(cn[..., :3]))
        c[resto] = 0
        # 3. contorno: el original tiene el 100 % de los bordes del personaje en negro (0,0,0); los píxeles del personaje junto a vacío o a un efecto pasan a negro
        pj = (c[..., 3] > 0) & ~pon
        vacio_o_efecto = (c[..., 3] == 0) | pon
        borde = pj & vecinos4(vacio_o_efecto)
        c[borde, :3] = 0
        cels.append((c, pon))
    px = np.concatenate([c[(c[..., 3] > 0) & ~e][:, :3] for c, e in cels])
    cen, _ = kmedias(px[:: max(1, len(px) // 40000)], PALETA)
    cen = np.vstack([cen, [[0, 0, 0]]])
    res = []
    for c, e in cels:
        c = c.copy()
        m = (c[..., 3] > 0) & ~e
        d = ((c[m][:, None, :3] - cen[None]) ** 2).sum(-1)
        c[m, :3] = cen[d.argmin(1)]
        c[c[..., 3] == 0] = 0
        c = aislados(c, e)
        res.append(Image.fromarray(c.astype(np.uint8), "RGBA"))
    return res, cen


if __name__ == "__main__":
    fr, cen = fotogramas()
    print(len(fr), fr[0].size, "colores del personaje", len(cen))
