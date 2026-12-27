"""Prueba: el rostro de la Drache original puesto en el rediseño. No modifica la entrega; todo se guarda en rostro/.

En cada cuadro se toma la cara del cuadro original correspondiente y se coloca donde está la cara del rediseño. El flequillo, el adorno,
los cuernos y la ropa del rediseño quedan como están.
Uso: python drache_an/prueba_rostro.py   (después de victoria.py)
"""
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from comun import R, celdas, originales
import marcos_anim as m

OUT = R / "drache_an" / "rostro"
FUENTE = "/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf"
# contorno de la cara del rediseño en el primer cuadro de reposo (celda de 256)
CARA = [(103, 80), (105, 77), (113, 77), (118, 83), (120, 87), (124, 83), (130, 83), (130, 94), (126, 98), (120, 102), (114, 102), (108, 98), (104, 93)]
# por cuadro: dónde cae ese contorno en el rediseño y cuánto hay que mover el original para que las dos caras coincidan
REPOSO = [((0, 0), (0, 0)), ((0, 0), (0, 0)), ((-1, 0), (0, 0)), ((-2, 1), (0, 1)), ((-2, 1), (0, 1)), ((-2, 1), (0, 1)), ((-1, 0), (0, 0)), ((0, 0), (0, 0))]
VICTORIA = [((0, 0), (1, 0)), ((0, 2), (0, 2)), ((32, 21), (12, 8)), ((32, 42), (-3, 3)), ((31, 42), (-3, 2)), ((32, 21), (12, 8)),
            ((0, 3), (0, 3)), ((-1, 3), (1, 3))]


def zona(off):
    m = Image.new("L", (256, 256))
    ImageDraw.Draw(m).polygon([(x + off[0], y + off[1]) for x, y in CARA], fill=255)
    return np.array(m) > 0


def clases(a):
    r, g, b = (a[..., i].astype(int) for i in range(3))
    op = a[..., 3] > 127
    pelo = op & (r > 175) & (g > 135) & (b > 90) & (r - b < 110)
    piel = op & (r > 70) & (r < 200) & (g > 30) & (g < 135) & (b < 115) & (r - g > 22) & (g >= b - 5)
    collar = op & (b >= g) & (r - b < 25) & (r > 40) & (r < 200)                     # gris violáceo del collar original
    return op, pelo, piel, collar


def mechones(mascara, minimo=40):
    """Solo las manchas claras grandes son pelo: los brillos de los ojos y los dientes son de unos pocos píxeles."""
    n, et, st, _ = cv2.connectedComponentsWithStats(mascara.astype(np.uint8), connectivity=8)
    return np.isin(et, [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= minimo])


def cambiar(red, orig, off, mover, ref_piel):
    """Pega la cara de `orig` sobre `red`. `ref_piel` = color medio de la piel de la cara del rediseño en reposo."""
    o = np.zeros_like(red)
    dx, dy = mover
    h, w = 256, 256
    o[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = orig[max(-dy, 0):h + min(-dy, 0), max(-dx, 0):w + min(-dx, 0)]
    _, pelo_r, piel_r, _ = clases(red)
    op_o, pelo_o, piel_o, collar = clases(o)
    z = zona(off) & (red[..., 3] > 127) & ~mechones(pelo_r)
    rgb = o[..., :3].astype(int)
    gris = op_o & (rgb.max(-1) - rgb.min(-1) < 40) & (rgb.sum(-1) > 150) & (rgb.sum(-1) < 480) & ~piel_o      # cuernos y collar del original
    gris = cv2.dilate(gris.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & (rgb.sum(-1) < 150) | gris  # y su contorno
    poner = z & op_o & ~collar & ~gris

    out = red.copy()
    color = o[..., :3].astype(float)
    color[piel_o] += ref_piel - np.median(o[..., :3][poner & piel_o], axis=0)           # la piel original al tono de la del rediseño
    sombra = min(1.0, np.median(red[..., :3][z & piel_r], axis=0).sum() / ref_piel.sum())  # cuadros agachados, en sombra
    out[..., :3][poner] = np.clip(color[poner] * sombra, 0, 255).astype(np.uint8)

    resto = (z & ~poner).astype(np.uint8)                                               # huecos: se rellenan con lo de alrededor
    if resto.any():
        liso = cv2.inpaint(out[..., :3].copy(), resto, 3, cv2.INPAINT_NS)
        out[..., :3][resto > 0] = liso[resto > 0]
    return out


def hojas():
    ri = celdas("drache_an/drache_an_idle_detalles.png"); rv = celdas("drache_an/drache_an_victoria_final.png")
    oi, ov = originales("idle"), originales("victoria")
    _, _, piel, _ = clases(ri[0])
    ref = np.median(ri[0][..., :3][zona((0, 0)) & piel], axis=0)
    ni = [cambiar(r, o, off, mv, ref) for r, o, (off, mv) in zip(ri, oi, REPOSO)]
    nv = [cambiar(r, o, off, mv, ref) for r, o, (off, mv) in zip(rv, ov, VICTORIA)]
    return (ri, rv), (ni, nv)


def comparacion(antes, despues):
    """Caras ampliadas: rediseño actual arriba, con el rostro original abajo."""
    letra = ImageFont.truetype(FUENTE, 22)
    elegidos = [("Reposo", 0, 0, (0, 0)), ("Victoria, inicio", 1, 0, (0, 0)), ("Victoria, agachada", 1, 2, (32, 21)), ("Victoria, abajo", 1, 3, (32, 42))]
    h = Image.new("RGB", (400 * 4 + 24, 36 + 400 * 2 + 36 + 8), (12, 11, 18))
    d = ImageDraw.Draw(h)
    for fila, (rotulo, datos) in enumerate((("Rediseño actual", antes), ("Con el rostro original", despues))):
        y = fila * (400 + 44)
        d.text((8, y + 6), rotulo, font=letra, fill=(255, 224, 144))
        for k, (nombre, grupo, i, off) in enumerate(elegidos):
            big = Image.new("RGBA", (256, 256), (58, 52, 74, 255)); big.alpha_composite(Image.fromarray(datos[grupo][i]))
            cx, cy = 116 + off[0], 87 + off[1]
            h.paste(big.crop((cx - 25, cy - 25, cx + 25, cy + 25)).resize((400, 400), Image.NEAREST).convert("RGB"), (k * 408, y + 36))
            d.text((k * 408 + 392, y + 6), nombre, font=letra, anchor="ra", fill=(170, 164, 190))
    h.save(OUT / "comparacion_rostro.png")


def animacion(antes, despues):
    """Las dos versiones animadas en el marco, lado a lado (WebP sin pérdida)."""
    E, ctx = m.cargar_efectos(), m.contextos()
    lados = []
    for reposo, victoria in (antes, despues):
        m.celdas = lambda ruta: reposo if "idle" in ruta else victoria
        lados.append(m.animar("A", ctx, E, m.DURACIONES, "noche"))
    m.celdas = celdas
    letra = ImageFont.truetype(FUENTE, 20)
    frames = []
    for a, b in zip(*lados):
        h = Image.new("RGB", (1016, 540), (12, 11, 18))
        h.paste(a, (0, 36)); h.paste(b, (512, 36))
        d = ImageDraw.Draw(h)
        d.text((252, 18), "Rediseño actual", font=letra, anchor="mm", fill=(255, 224, 144))
        d.text((764, 18), "Con el rostro original", font=letra, anchor="mm", fill=(255, 224, 144))
        frames.append(h)
    frames[0].save(OUT / "comparacion_animada.webp", save_all=True, append_images=frames[1:], duration=m.TICK, loop=0, lossless=True, quality=100, method=4)


def main():
    OUT.mkdir(exist_ok=True)
    antes, despues = hojas()
    for nombre, cuadros in (("drache_an_idle_rostro", despues[0]), ("drache_an_victoria_rostro", despues[1])):
        Image.fromarray(np.concatenate(cuadros, axis=1)).save(OUT / f"{nombre}.png")
    comparacion(antes, despues)
    animacion(antes, despues)


if __name__ == "__main__":
    main()
