"""Prueba: arreglo del lado derecho de la cara y del tono azulado al agacharse. No modifica la entrega; todo se guarda en arreglo_cara/.

Dos opciones para el ojo derecho (el lejano), que en el rediseño se sale del contorno de la cara:
  A. ojo más estrecho, dentro del contorno.
  B. un mechón del flequillo que lo cubre.
Las dos incluyen la corrección de la sombra, que caía sobre la cara (la sombra del cuello quedaba a la altura de los ojos) y la volvía azulada.
Uso: python drache_an/prueba_cara.py   (después de victoria.py)
"""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from comun import R, celdas
import marcos_anim as m
import victoria as v

OUT = R / "drache_an" / "arreglo_cara"
FUENTE = "/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf"
# dónde está la cara en cada cuadro respecto al primero de reposo (8 de reposo, 8 de victoria)
REPOSO = [(0, 0), (0, 0), (-1, 0), (-2, 1), (-2, 1), (-2, 1), (-1, 0), (0, 0)]
VICTORIA = [(0, 0), (0, 2), (35, 22), (35, 44), (35, 45), (35, 22), (0, 3), (-1, 3)]
CERRADOS = {3, 4}                                                              # cuadros de victoria con los ojos cerrados
CARA = [(103, 78), (113, 75), (130, 79), (131, 94), (126, 99), (120, 103), (114, 103), (107, 99), (103, 92)]
MECHON = [(121, 72), (134, 72), (135, 84), (133, 91), (129, 97), (129, 92), (126, 90), (123, 86), (122, 79)]
K, ROJO, GRANATE, ORO, AMARILLO, PARDO, BLANCO, SOMBRA = ((30, 8, 6), (162, 18, 14), (100, 14, 10), (250, 178, 24), (255, 232, 44),
                                                        (104, 40, 8), (250, 242, 232), (222, 200, 184))


def poligono(puntos, off):
    im = Image.new("L", (256, 256))
    ImageDraw.Draw(im).polygon([(x + off[0], y + off[1]) for x, y in puntos], fill=255)
    return np.array(im) > 0


def rubio(a):
    r, g, b = (a[..., i].astype(int) for i in range(3))
    return (a[..., 3] > 127) & (r > 140) & (g > 110) & (b > 80) & (r - b < 110) & (g > r * .7)


def cabeza(img, off):
    """Cara y pelo que la rodea: se quedan con la misma luz que de pie."""
    yy, xx = np.mgrid[0:256, 0:256]
    cerca = (xx >= 96 + off[0]) & (xx <= 142 + off[0]) & (yy >= 45 + off[1]) & (yy <= 104 + off[1])
    return poligono(CARA, off) | (rubio(img) & cerca)


def sombrear(img, i):
    """La misma luz desde arriba de victoria.py, sin tocar la cara, sin el corte recto del flequillo y con la sombra del cuello bajo la barbilla."""
    g_ = v.AGACHADA[i]
    off = VICTORIA[i]
    r, g, b, al = v.rgba(img)
    hay = al > 10
    yy, xx = np.mgrid[0:256, 0:256]
    cab = cabeza(img, off)
    curva = g_["pecho"] - 0.006 * (xx - 145) ** 2
    cuello = (((xx - 117 - off[0]) / 13) ** 2 + ((yy - 105 - off[1]) / 4) ** 2 <= 1)
    brazos = v.caja(98, int(g_["pecho"]) - 14, 124, 256) | v.caja(162, int(g_["pecho"]) - 14, 196, 256)
    hondo = hay & ((yy > curva) | cuello | (brazos & (r > g * 1.25)))
    arriba = np.zeros_like(hay)
    for x in range(256):
        ys = np.nonzero(hay[:, x])[0]
        if len(ys):
            arriba[ys[0]:ys[0] + 6, x] = True
    piel = hay & (r > 60) & (r > g * 1.3) & (g >= b - 4) & (g < 140)
    hombros = np.zeros_like(hay)
    for hx, hy in g_["hombros"]:
        hombros |= ((xx - hx) / 13) ** 2 + ((yy - hy) / 10) ** 2 <= 1
    luz = (hombros & piel) | (arriba & (yy < g_["pecho"] - 45) & hay)
    brillo = hay & (r > 225) & (g > 185)
    atras = hay & (xx < 102) & (r > 110) & (g > 75) & (r - b > 25) & (g > r * .62)
    luz &= ~atras
    hondo |= atras
    s = g_["fuerza"]
    factor = np.ones((256, 256, 3))
    factor[hay] = 1 - s * (1 - np.array([.96, .95, .945]))
    factor[hondo] = 1 - s * (1 - np.array([.85, .815, .80]))                      # sombra cálida: antes tiraba a violeta
    factor[luz] = 1 + s * (np.array([1.16, 1.14, 1.10]) - 1)
    factor[brillo | cab] = 1
    out = img.copy()
    out[..., :3] = np.clip(img[..., :3] * factor, 0, 255).astype(np.uint8)
    return out


def cuadros_victoria():
    original = v.sombrear
    v.sombrear = sombrear
    out = v.construir()
    v.sombrear = original
    zona = poligono(CARA, VICTORIA[2]) & (out[2][..., 3] > 127) & (out[5][..., 3] > 127)
    out[2][zona] = out[5][zona]                                                 # la cara del cuadro 3 salía deformada: se usa la del 6
    return out


# ------------------------------------------------------------------ las dos opciones (coordenadas del primer cuadro de reposo)
def limpiar(img, off, filas):
    """Borra lo que asoma a la derecha del contorno (vuelve a ser el mechón de al lado) y cierra el contorno."""
    dx, dy = off
    pelo = rubio(img)
    for x in range(131, 137):
        fuente = next((img[yy + dy, x + dx].copy() for yy in range(92, 99) if pelo[yy + dy, x + dx]), None)
        if fuente is None:                                                        # ahí no hay mechón: se toma el tono del de al lado
            fuente = next((img[yy + dy, 131 + dx].copy() for yy in range(92, 99) if pelo[yy + dy, 131 + dx]), None)
        for y in filas:
            if img[y + dy, x + dx, 3] and fuente is not None:
                img[y + dy, x + dx] = fuente
    for y in filas:
        img[y + dy, 130 + dx] = (*K, 255)


def ojo_estrecho(img, off, cerrado):
    img = img.copy()
    dx, dy = off
    piel = img[89 + dy, 121 + dx].copy()

    def p(x, y, color):
        img[y + dy, x + dx] = (*color, 255)

    for y in range(85, 90 if cerrado else 88):
        for x in range(123, 130):
            img[y + dy, x + dx] = piel
    limpiar(img, off, range(80, 90 if cerrado else 88))
    if cerrado:
        for x, y in ((123, 86), (124, 87), (125, 88), (126, 88), (127, 88), (128, 87), (129, 86)):
            p(x, y, K)
        for x in (124, 125, 126, 127):
            p(x, y=86, color=GRANATE)
        return img
    for x in range(124, 129):
        p(x, 82, GRANATE)
    for x in range(123, 130):
        p(x, 83, K)
    fila = {84: (K, K, PARDO, ORO, PARDO, K, K), 85: (K, PARDO, ORO, AMARILLO, K, BLANCO, None), 86: (None, GRANATE, AMARILLO, ORO, PARDO, SOMBRA, None),
            87: (None, None, ROJO, GRANATE, ROJO, None, None)}
    for y, colores in fila.items():
        for x, c in zip(range(123, 130), colores):
            if c:
                p(x, y, c)
    return img


def mechon(img, off, cerrado):
    img = img.copy()
    dx, dy = off
    limpiar(img, off, range(84, 90))
    zona = poligono(MECHON, off) & (img[..., 3] > 127)
    origen = img.copy()
    pelo = rubio(origen)
    for y, x in zip(*np.nonzero(zona)):                                          # textura tomada del mechón central, 9 px a la izquierda
        yy = min(y, 84 + dy)                                                   # solo flequillo: sin ojos ni dientes
        while yy > 40 and not pelo[yy, x - 9]:
            yy -= 1
        img[y, x] = origen[yy, x - 9]
    dentro = cv2.erode(zona.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
    borde = zona & ~dentro
    yy, xx = np.mgrid[0:256, 0:256]
    abajo = borde & (yy >= 80 + dy) & (xx <= 131 + dx)                           # la punta y el lado que da a la cara se perfilan
    img[..., :3][abajo] = (132, 92, 58)
    sombra = cv2.dilate(abajo.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~zona & ~rubio(img) & (img[..., 3] > 127)
    img[..., :3][sombra] = (img[..., :3][sombra] * .78).astype(np.uint8)
    return img


def versiones():
    reposo = celdas("drache_an/drache_an_idle_detalles.png")
    actual = celdas("drache_an/drache_an_victoria_final.png")
    victoria = cuadros_victoria()
    out = {"Actual": (reposo, actual)}
    for nombre, f in (("A: ojo más estrecho", ojo_estrecho), ("B: mechón sobre el ojo", mechon)):
        out[nombre] = ([f(a, off, False) for a, off in zip(reposo, REPOSO)],
                       [f(a, off, i in CERRADOS) for i, (a, off) in enumerate(zip(victoria, VICTORIA))])
    return out


def comparacion(todas):
    letra = ImageFont.truetype(FUENTE, 22)
    elegidos = [("Reposo", 0, 0), ("Victoria, inicio", 1, 0), ("Golpe", 1, 2), ("Agachada", 1, 3)]
    h = Image.new("RGB", (408 * 4 - 8, 444 * 3 - 8), (12, 11, 18))
    d = ImageDraw.Draw(h)
    for fila, (rotulo, datos) in enumerate(todas.items()):
        d.text((8, fila * 444 + 4), rotulo, font=letra, fill=(255, 224, 144))
        for k, (nombre, grupo, i) in enumerate(elegidos):
            off = (REPOSO if grupo == 0 else VICTORIA)[i]
            big = Image.new("RGBA", (256, 256), (58, 52, 74, 255)); big.alpha_composite(Image.fromarray(datos[grupo][i]))
            cx, cy = 118 + off[0], 87 + off[1]
            h.paste(big.crop((cx - 25, cy - 25, cx + 25, cy + 25)).resize((400, 400), Image.NEAREST).convert("RGB"), (k * 408, fila * 444 + 36))
            d.text((k * 408 + 392, fila * 444 + 4), nombre, font=letra, anchor="ra", fill=(170, 164, 190))
    h.save(OUT / "comparacion_cara.png")


def animacion(todas):
    E, ctx = m.cargar_efectos(), m.contextos()
    lados = []
    for reposo, victoria in todas.values():
        m.celdas = lambda ruta: reposo if "idle" in ruta else victoria
        lados.append(m.animar("A", ctx, E, m.DURACIONES, "noche"))
    m.celdas = celdas
    letra = ImageFont.truetype(FUENTE, 20)
    frames = []
    for trio in zip(*lados):
        h = Image.new("RGB", (504 * 3 + 16, 540), (12, 11, 18))
        d = ImageDraw.Draw(h)
        for k, (nombre, f) in enumerate(zip(todas, trio)):
            h.paste(f, (k * 512, 36))
            d.text((k * 512 + 252, 18), nombre, font=letra, anchor="mm", fill=(255, 224, 144))
        frames.append(h)
    frames[0].save(OUT / "comparacion_cara.webp", save_all=True, append_images=frames[1:], duration=m.TICK, loop=0, lossless=True, quality=100, method=4)


def main():
    OUT.mkdir(exist_ok=True)
    todas = versiones()
    comparacion(todas)
    animacion(todas)


if __name__ == "__main__":
    main()
