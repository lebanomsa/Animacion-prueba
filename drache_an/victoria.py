"""Victoria del rediseño a partir de la hoja v2 y del comportamiento de la original.

  cuadro 3    se genera desde el cuadro 6 (en la original son casi la misma postura), con el pelo al vuelo del cuadro 3 de la v2
  cuadro 8    se genera desde el cuadro 7
  manos       las apoyadas en el suelo se completan con las de la original, recoloreadas
  sombra      por zonas en los cuadros 3 a 6: luz desde arriba
  efectos     estelas (forma original, en rojo) y goteo
  movimiento  cordones con rebote, borlas del adorno y colgantes
Uso: python drache_an/victoria.py   (después de reposo_detalles.py)
"""
import cv2
import numpy as np
from PIL import Image, ImageDraw

from comun import R, ESC, hoja, originales, celdas
from reposo_detalles import BASE, BORDE, pintar_cordon, mecer, caja, scale2x

V = celdas("referencias/drache_an_victoria_v2.png")
O = originales("victoria")

# medidas de los cuadros agachados de la v2 (índice 2 = cuadro 3, que sale del cuadro 6)
AGACHADA = {
    2: dict(pecho=183, hombros=[(105, 129), (174, 135)], munecas=[(113, 235), (173.5, 234)], fuerza=.85),
    3: dict(pecho=188, hombros=[(107, 136), (178, 142)], munecas=[(113, 237), (184, 236)], fuerza=1.0),
    4: dict(pecho=189, hombros=[(108, 137), (175, 143)], munecas=[(114.5, 238), (176.5, 236)], fuerza=1.0),
    5: dict(pecho=183, hombros=[(105, 129), (174, 135)], munecas=[(113, 235), (173.5, 234)], fuerza=.85),
}


def rgba(a):
    return [a[..., i].astype(int) for i in range(4)]


def dilatar(m, n=1):
    return cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=n).astype(bool)


def sobre(abajo, arriba):
    return np.array(Image.alpha_composite(Image.fromarray(abajo), Image.fromarray(arriba)))


def desplazamiento(cuadro, box):
    """Cuánto se ha movido en `cuadro` la zona `box` del cuadro base (dx, dy, parecido)."""
    gris = lambda a: (a[..., :3] * (a[..., 3:] / 255) + 40 * (1 - a[..., 3:] / 255)).astype(np.uint8)
    x0, y0, x1, y1 = box
    m = cv2.matchTemplate(gris(cuadro), gris(BASE)[y0:y1, x0:x1], cv2.TM_CCOEFF_NORMED)
    _, s, _, loc = cv2.minMaxLoc(m)
    return loc[0] - x0, loc[1] - y0, s


# ------------------------------------------------------------------ manos
PIEL_O = [(152, 104, 80), (128, 72, 40), (96, 40, 0), (184, 128, 120), (176, 120, 88), (136, 88, 64), (80, 24, 0)]
A_REDISENO = {(0, 0, 0): (30, 8, 6), (80, 24, 0): (72, 28, 14), (96, 40, 0): (90, 38, 22), (128, 72, 40): (124, 62, 42),
              (136, 88, 64): (132, 72, 50), (152, 104, 80): (143, 80, 55), (176, 120, 88): (158, 94, 66), (184, 128, 120): (172, 108, 86),
              (64, 48, 72): (66, 46, 58), (88, 64, 56): (80, 52, 46), (96, 80, 80): (108, 90, 100), (128, 128, 128): (150, 136, 150)}


def manos_originales():
    """Las dos manos apoyadas del cuadro 4 original, suavizadas, recortadas por color y recoloreadas. Devuelve [(hoja, muñeca_x, muñeca_y)]."""
    f = hoja.fotogramas("victoria")[0][3]
    ax, ay = hoja.ancla(f.crop((0, f.height - 22, f.width, f.height))); ay += f.height - 22
    c = Image.new("RGBA", (320, 260)); c.alpha_composite(f, (round(130 - ax), round(235 - ay)))
    g = Image.fromarray(scale2x(scale2x(np.array(c))))
    k = 4
    a = np.array(g.transform((256, 256), Image.AFFINE, (k / ESC, 0, k * (20 + 17 / ESC), 0, k / ESC, k * 43 / ESC), Image.NEAREST))
    r, gr, b, al = rgba(a)
    piel = np.zeros((256, 256), bool)
    for col in PIEL_O:
        piel |= (r == col[0]) & (gr == col[1]) & (b == col[2]) & (al > 10)
    oro = (r > 230) & (gr > 150) & (b < 80) & (al > 10)
    out = []
    for x0, x1 in ((78, 138), (148, 215)):
        o = oro & caja(x0, 222, x1, 242)
        ys, xs = np.nonzero(o)
        mx, my = (xs.min() + xs.max()) / 2, ys.max()                              # muñeca: borde inferior de la pulsera
        m = piel & caja(x0, int(my) - 1, x1, 256)
        n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
        m = lab == 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        garra = dilatar(m, 2) & caja(x0, int(my) + 6, x1, 256) & (((b >= r - 10) & (al > 10) & (r > 40)))
        m |= garra
        borde = dilatar(m) & (al > 10) & (r + gr + b < 30) & caja(x0, int(my), x1, 256)
        m |= borde
        mano = np.zeros_like(a)
        for col, nuevo in A_REDISENO.items():
            sel = m & (r == col[0]) & (gr == col[1]) & (b == col[2])
            mano[sel] = (*nuevo, 255)
        alfa = mano[..., 3] > 0
        mano[dilatar(alfa) & ~alfa & caja(0, int(my) + 2, 256, 256)] = (30, 8, 6, 255)       # contorno continuo
        out.append((mano, mx, my))
    return out


def capa_manos(i):
    """Las dos manos completas colocadas bajo las muñequeras del cuadro i."""
    capa = np.zeros((256, 256, 4), np.uint8)
    for (mano, mx, my), (wx, wy) in zip(manos_originales(), AGACHADA[i]["munecas"]):
        dx, dy = int(round(wx - mx)), int(round(wy - my))
        ys, xs = np.nonzero(mano[..., 3])
        ok = (ys + dy < 256) & (xs + dx < 256) & (ys + dy >= 0)
        capa[ys[ok] + dy, xs[ok] + dx] = mano[ys[ok], xs[ok]]
    return capa


def poner_manos(img, i):
    """Coloca las manos completas. De la mano cortada de la v2 solo se borra lo que asoma sobre el fondo, para no agujerear los muslos."""
    nueva = capa_manos(i)
    fuera = np.zeros((256, 256), bool)                              # zonas donde detrás de la mano no hay cuerpo
    (lx, ly), (rx, ry) = AGACHADA[i]["munecas"]
    fuera |= caja(int(rx) + 10, int(ry) - 3, 256, 256)
    out = img.copy()
    out[fuera & ~dilatar(nueva[..., 3] > 0)] = 0
    return sobre(out, nueva)


# ------------------------------------------------------------------ cuadros derivados (3 desde el 6, 8 desde el 7)
def derivar(base, desde, hasta, cuanto=1.0):
    """Deforma `base` (cuadro `desde` del rediseño) con la pequeña diferencia que hay en la original entre los cuadros `desde` y `hasta`."""
    def gris(a):
        al = a[..., 3:] / 255
        return (a[..., :3] * al + 128 * (1 - al)).mean(-1).astype(np.uint8)
    destino = O[hasta].copy()
    destino[~dilatar(O[desde][..., 3] > 10, 2)] = 0                               # sin estelas ni pelo al vuelo
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); dis.setFinestScale(0)
    flow = dis.calc(gris(destino), gris(O[desde]), None)
    w = (destino[..., 3] > 10).astype(np.float32)
    num = cv2.GaussianBlur(flow * w[..., None], (0, 0), 14); den = cv2.GaussianBlur(w, (0, 0), 14)[..., None]
    f = np.clip(np.where(den > .01, num / np.maximum(den, 1e-6), 0), -5, 5) * cuanto
    yy, xx = np.mgrid[0:256, 0:256]
    g = scale2x(scale2x(base))                                                    # muestreo sobre EPX: no parte las líneas finas
    ix = np.clip(np.floor((xx + f[..., 0]) * 4 + 1.5).astype(int), 0, 1023)
    iy = np.clip(np.floor((yy + f[..., 1]) * 4 + 1.5).astype(int), 0, 1023)
    return g[iy, ix].copy()


def pelo_al_vuelo():
    r, g, b, al = rgba(V[2])
    pelo = (al > 10) & (r > 110) & (g > 75) & (b > 45) & (r - b > 25) & (g > r * .62) & caja(30, 100, 118, 200)
    n, lab, st, _ = cv2.connectedComponentsWithStats(pelo.astype(np.uint8), connectivity=8)
    m = np.isin(lab, [k for k in range(1, n) if st[k, cv2.CC_STAT_AREA] > 60])
    m |= dilatar(m) & (al > 10) & (r < 110) & (g < 70)
    capa = np.zeros_like(V[2]); capa[m] = V[2][m]
    return capa


# ------------------------------------------------------------------ cordones
# por cuadro: (dx, dy) de la punta y del tramo medio. Se levantan al caer, golpean el muslo y rebotan
FISICA = [((-1, 0), (0, 0)), ((2, 0), (3, 0)),
          ((9, -13), (6, -4)),        # 3: cae, los cordones se quedan arriba
          ((-6, -6), (-2, -2)),       # 4: aterriza y golpean el muslo
          ((8, -7), (4, -2)),         # 5: rebote
          ((-3, -4), (2, -1)),        # 6: segundo golpe, suave
          ((-6, 4), (-3, 1)),         # 7: se levanta, quedan pegados
          ((9, -6), (3, -2))]         # 8: salen despedidos


def brazo_delante(img, lazo):
    """Brazo y muñequera que pasan por delante de la cadera: manchas grandes de piel o de dorado a la derecha del muslo."""
    ox, oy = lazo
    r, g, b, al = rgba(img)
    yy, xx = np.mgrid[0:256, 0:256]
    fuera = (al > 10) & (xx > np.interp(yy - oy, *BORDE) + ox + 1) & (yy > 170)
    piel = fuera & (r > 60) & (r > g * 1.25) & (g >= 30) & (g >= b - 4) & (g < 130) & (b < 95)
    oro = fuera & (r > 140) & (g > 70) & (b < 110)
    out = np.zeros((256, 256), bool)
    for m, minimo, ancho in ((piel, 120, 1), (oro, 80, 12)):                  # las borlas antiguas son estrechas: no se protegen
        n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
        out |= np.isin(lab, [k for k in range(1, n) if st[k, cv2.CC_STAT_AREA] >= minimo and st[k, cv2.CC_STAT_WIDTH] >= ancho])
    return dilatar(out, 2) & (al > 10)


def mascara_cordones(img, i, lazo):
    """Píxeles de los cordones dibujados en la v2, para quitarlos antes de redibujar."""
    ox, oy = lazo
    yy, xx = np.mgrid[0:256, 0:256]
    zona = (yy >= 198 + oy) & (yy < min(241 + oy, 246)) & (xx > np.interp(yy - oy, *BORDE) + ox) & (xx <= 194 + ox)
    if i in AGACHADA:                                              # todo lo que hay a la derecha del muslo y no es brazo ni mano
        zona &= (xx > np.interp(yy - oy, *BORDE) + ox + 1) & ~brazo_delante(img, lazo)
    return zona


def cordones(img, i, lazo):
    out = img.copy()
    delante = None
    if i in AGACHADA:                                              # brazo y manos tapan los cordones
        delante = brazo_delante(img, lazo) | (capa_manos(i)[..., 3] > 0)
        out[mascara_cordones(img, i, lazo) & ~delante] = 0
    else:
        out[mascara_cordones(img, i, lazo)] = 0
    punta, medio = FISICA[i]
    for k in (0, 1):
        previo = FISICA[i - 1][0]
        p = punta if k == 0 else ((punta[0] * 3 + previo[0]) / 4, (punta[1] * 3 + previo[1]) / 4)    # el segundo va algo retrasado
        pintar_cordon(out, k, p, medio, origen=lazo, delante=delante)
    return out


# ------------------------------------------------------------------ sombra
def sombrear(img, i):
    """Luz desde arriba: flequillo, borde superior de cuernos y hombros iluminados; bajo el pecho, sombra."""
    g_ = AGACHADA[i]
    r, g, b, al = rgba(img)
    hay = al > 10
    yy, xx = np.mgrid[0:256, 0:256]
    curva = g_["pecho"] - 0.006 * (xx - 145) ** 2                                  # el borde de la sombra sigue la forma del pecho
    cuello = ((xx - 148) / 17) ** 2 + ((yy - (g_["pecho"] - 62)) / 6) ** 2 <= 1
    brazos = caja(98, int(g_["pecho"]) - 14, 124, 256) | caja(162, int(g_["pecho"]) - 14, 196, 256)
    hondo = hay & ((yy > curva) | cuello | (brazos & (r > g * 1.25)))
    arriba = np.zeros_like(hay)                                                    # borde superior de la silueta
    for x in range(256):
        ys = np.nonzero(hay[:, x])[0]
        if len(ys):
            arriba[ys[0]:ys[0] + 6, x] = True
    piel = hay & (r > 60) & (r > g * 1.3) & (g >= b - 4) & (g < 140)
    hombros = np.zeros_like(hay)
    for hx, hy in g_["hombros"]:
        hombros |= ((xx - hx) / 13) ** 2 + ((yy - hy) / 10) ** 2 <= 1
    flequillo = hay & (r > 165) & (g > 130) & (b > 85) & (yy < g_["pecho"] - 72) & (xx > 128) & (xx < 172)
    luz = (hombros & piel) | flequillo | (arriba & (yy < g_["pecho"] - 45) & hay)
    brillo = hay & (r > 225) & (g > 185)                                           # destellos del dorado
    atras = hay & (xx < 102) & (r > 110) & (g > 75) & (r - b > 25) & (g > r * .62)   # pelo que vuela por detrás
    luz &= ~atras
    hondo |= atras
    s = g_["fuerza"]
    factor = np.ones((256, 256, 3))
    factor[hay] = 1 - s * (1 - np.array([.96, .945, .96]))
    factor[hondo] = 1 - s * (1 - np.array([.85, .80, .84]))
    factor[luz] = 1 + s * (np.array([1.16, 1.14, 1.10]) - 1)
    factor[brillo] = 1
    out = img.copy()
    out[..., :3] = np.clip(img[..., :3] * factor, 0, 255).astype(np.uint8)
    return out


# ------------------------------------------------------------------ efectos
def estelas(i):
    """Forma de las estelas de la original (cuadros 3 y 4), en rampa roja y colocadas junto a la mano derecha."""
    con, sin_, (bx, by) = {2: (2, 5, (169, 222)), 3: (3, 4, (169, 236))}[i]
    r, g, b, al = rgba(O[con])
    color = np.zeros((256, 256), bool)
    for cr, cg, cb in ((80, 24, 0), (96, 40, 0), (128, 72, 40), (136, 88, 64), (176, 120, 88)):     # tonos de las estelas, sin los del pelo
        color |= (r == cr) & (g == cg) & (b == cb)
    m = color & (al > 10) & ~dilatar(O[sin_][..., 3] > 10) & caja(176, 120, 256, 256)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
    m = np.isin(lab, [k for k in range(1, n) if st[k, cv2.CC_STAT_AREA] >= 6])
    lum = r * .3 + g * .59 + b * .11
    capa = np.zeros((256, 256, 4), np.uint8)
    wx, wy = AGACHADA[i]["munecas"][1]
    dx, dy = int(round(wx - bx)), int(round(wy - by))
    for y, x in zip(*np.nonzero(m)):
        col = (96, 6, 6) if lum[y, x] < 55 else (140, 14, 10) if lum[y, x] < 100 else (184, 34, 20)
        if 0 <= y + dy < 256 and 0 <= x + dx < 256:
            capa[y + dy, x + dx] = (*col, 255)
    return capa


def goteo(img):
    out = img.copy()
    piel = img[..., 3] > 10
    for x, largo, hueco in ((197, 9, 0), (207, 14, 2), (216, 8, 0), (224, 11, 3)):
        ys = np.nonzero(piel[60:150, x])[0]
        if not len(ys):
            continue
        y = 60 + ys.max() + 1
        for k in range(largo):
            if hueco and largo - 5 <= k < largo - 5 + hueco:
                continue                                                           # una gota ya desprendida
            if y + k < 256 and not piel[y + k, x]:
                out[y + k, x] = (128, 40, 12, 255) if k > 2 else (150, 64, 30, 255)
                if not piel[y + k, x - 1]:
                    out[y + k, x - 1] = (40, 8, 4, 255)
        if y + largo < 256:
            out[y + largo, x] = (40, 8, 4, 255)
    return out


# ------------------------------------------------------------------ montaje
ADORNO = [0, 0, -2, 2, -1, 0, 2, -1]
GOTAS = [0, 0, 2, -2, 1, 0, -1, 1]
CAJAS_GOTAS = [(104, 167, 109, 173), (113, 163, 118, 169), (123, 160, 128, 166), (132, 156, 137, 162), (141, 159, 146, 165), (147, 162, 153, 168)]


def secundario(img, i):
    r, g, b, al = rgba(img)
    ox, oy, s = desplazamiento(img, (86, 57, 108, 80))                             # flor del adorno
    if s > .6 and ADORNO[i]:
        m = caja(89 + ox, 77 + oy, 102 + ox, 99 + oy) & (((r > 70) & (g < 45) & (b < 45)) | ((r > 150) & (g > 90) & (b < 90)))
        img = mecer(img, m, 77 + oy, 93 + oy, ADORNO[i])
    px, py, s = desplazamiento(img, (112, 128, 148, 152))                          # bordado del top
    if s > .5 and GOTAS[i]:
        r, g, b, al = rgba(img)
        oro = ((r > 140) & (g > .5 * r) & (b < .4 * r)) | ((r > 210) & (g > 170))
        for x0, y0, x1, y1 in CAJAS_GOTAS:
            m = caja(x0 + px, y0 + py, x1 + px, y1 + py) & oro
            img = mecer(img, m, y0 + py - 1, y1 + py - 2, GOTAS[i])
    return img


def construir():
    base6 = poner_manos(V[5], 5)
    out = []
    for i in range(8):
        lazo = desplazamiento(V[i], (146, 186, 166, 210))[:2]
        if i == 2:
            img = derivar(base6, 5, 2)
            lazo = (0, 8)
        elif i == 7:                                                               # la mano ya no sube respecto al 7
            img = derivar(V[6], 6, 7, cuanto=.6)
            lazo = desplazamiento(V[6], (146, 186, 166, 210))[:2]
        elif i == 5:
            img = base6
        elif i in AGACHADA:
            img = poner_manos(V[i], i)
        else:
            img = V[i].copy()
        if i == 3:                                                                 # quitar las estelas de la v2
            r, g, b, al = rgba(img)
            img[caja(196, 190, 256, 250) & (r > g * 2) & (g < 45) & (r < 150)] = 0
        img = secundario(img, i)
        img = cordones(img, i, lazo)
        if i in AGACHADA:
            img = sombrear(img, i)
        if i == 2:
            img = sobre(sombrear(pelo_al_vuelo(), i), img)                       # el pelo va detrás del cuerpo
        if i in (2, 3):
            img = sobre(estelas(i), img)                                           # las estelas, detrás de la mano
        if i == 1:
            img = goteo(img)
        n, lab, st, _ = cv2.connectedComponentsWithStats((img[..., 3] > 10).astype(np.uint8), connectivity=8)
        img[np.isin(lab, [k for k in range(1, n) if st[k, cv2.CC_STAT_AREA] <= 2])] = 0     # píxeles sueltos
        out.append(img)
    return out


def main():
    cuadros = construir()
    tira = Image.new("RGBA", (2048, 256))
    for i, c in enumerate(cuadros):
        tira.paste(Image.fromarray(c), (i * 256, 0))
    tira.save(R / "drache_an/drache_an_victoria_final.png")

    orig_reposo = originales("idle")
    reposo = celdas("drache_an/drache_an_idle_detalles.png")

    def lienzo(paneles, rotulo):
        c = Image.new("RGBA", (520 * len(paneles) - 8, 540), (15, 14, 24, 255))
        d = ImageDraw.Draw(c)
        for k, (titulo, a) in enumerate(paneles):
            x = k * 520
            d.rectangle((x, 28, x + 511, 539), fill=(31, 27, 43))
            c.alpha_composite(Image.fromarray(a).resize((512, 512), Image.NEAREST), (x, 28))
            d.text((x + 8, 8), titulo, fill=(255, 224, 144))
        d.text((c.width - 110, 8), rotulo, fill=(255, 255, 255))
        return c.convert("RGB")

    def gif(nombre, fr, ms):
        fr[0].save(R / "drache_an" / nombre, save_all=True, append_images=fr[1:], duration=ms, loop=0, disposal=1)

    todo, ms = [], []
    for _ in range(2):
        for i in range(8):
            todo.append(lienzo([("ORIGINAL", orig_reposo[i]), ("REDISENO", reposo[i])], f"reposo {i + 1}/8")); ms.append(100)
    vic = [lienzo([("ORIGINAL", O[i]), ("REDISENO", cuadros[i])], f"victoria {i + 1}/8") for i in range(8)]
    gif("previa_completa.gif", todo + vic, ms + [150, 150, 100, 100, 100, 100, 150, 400])
    gif("previa_victoria_final_lenta.gif",
        [lienzo([("ORIGINAL", O[i]), ("TU HOJA v2", V[i]), ("FINAL", cuadros[i])], f"victoria {i + 1}/8") for i in range(8)], 600)


if __name__ == "__main__":
    main()
