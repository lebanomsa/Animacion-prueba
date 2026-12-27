"""Drache con el rostro original integrado en el rediseño, y los cuadros sueltos (solo ella) para corregir a mano.

Rostro: de la original se toman solo el ojo, la nariz y la boca; la piel, la mandíbula y la barbilla son las del rediseño (así no hay papada).
El ojo derecho lo tapa un mechón. La sombra al agacharse no toca la cara (antes la volvía violácea).

Genera:
  cuadros/drache_cuadros_actual.png            rostro del rediseño, 16 cuadros sin efectos
  cuadros/drache_cuadros_rostro_original.png   rostro original, 16 cuadros sin efectos
  cuadros/drache_cuadros.zip                   los dos y las instrucciones
  entrega_rostro/                              la animación con marco y fondo con el rostro original (APNG, WebP para Discord)
Uso: python drache_an/rostro_original.py   (después de victoria.py)
"""
import zipfile

import cv2
import numpy as np
from PIL import Image, ImageDraw

from comun import R, ESC, hoja, celdas
from reposo_detalles import scale2x
import marcos_anim as m
import prueba_cara as pc
import prueba_rostro as pr
import victoria as v

CUADROS = R / "drache_an" / "cuadros"
ENTREGA = R / "drache_an" / "entrega_rostro"
# zonas de la original que se copian, en coordenadas del primer cuadro de reposo (x0, y0, x1, y1)
REPOSO = [(99, 79, 114, 88), (114, 91, 124, 95), (117, 95, 121, 98)]           # ojo, nariz y labio
BOCAS = {0: (112, 90, 122, 97), 1: (113, 91, 123, 98), 2: (111, 94, 123, 99), 5: (111, 93, 122, 98), 6: (113, 91, 123, 98), 7: (112, 88, 123, 97)}
# los ojos cerrados se redibujan con la forma de la original (copiados quedaban como una mancha): centro del ojo en cada cuadro de victoria
OJOS = [(107, 82), (107, 82), (106, 84), (108, 85), (108, 84), (107, 84), (107, 82), (107, 81)]
NARIZ, LINEA, LABIO = (84, 34, 16), (52, 14, 8), (188, 112, 94)
OJO_CERRADO = [((-6, 1), (30, 8, 6)), ((-5, 0), (30, 8, 6)), ((-4, 0), (30, 8, 6)), ((-3, -1), (30, 8, 6)), ((-2, -1), (30, 8, 6)),
               ((-1, -1), (30, 8, 6)), ((0, -1), (30, 8, 6)), ((1, -1), (30, 8, 6)), ((2, -1), (30, 8, 6)), ((3, 0), (30, 8, 6)), ((4, 0), (30, 8, 6)),
               ((5, 1), (30, 8, 6)), ((-3, 0), (30, 8, 6)), ((-2, 0), (30, 8, 6)), ((-1, 0), (30, 8, 6)), ((0, 0), (30, 8, 6)), ((1, 0), (30, 8, 6)),
               ((2, 0), (30, 8, 6)), ((-7, 1), (118, 12, 10)), ((-6, 2), (118, 12, 10)), ((-5, 1), (118, 12, 10)), ((-4, 1), (118, 12, 10)),
               ((-5, 2), (118, 12, 10)), ((-4, 2), (170, 54, 32)), ((-3, 2), (170, 54, 32)), ((-2, 2), (170, 54, 32)), ((-1, 2), (170, 54, 32)),
               ((0, 2), (170, 54, 32)), ((1, 2), (170, 54, 32))]
# trazos añadidos a mano (x, y, color) donde la original solo deja un punto o líneas sueltas
BOCA_REPOSO = [(116, 95, LINEA), (117, 96, LINEA), (118, 96, LINEA), (119, 95, LINEA), (117, 97, LABIO), (118, 97, LABIO)]
SONRISA = [(113, 93, LINEA), (114, 94, LINEA), (115, 95, LINEA), (116, 95, LINEA), (117, 95, LINEA), (118, 94, LINEA), (119, 93, LINEA),
           (115, 96, LABIO), (116, 96, LABIO), (117, 96, LABIO), (120, 90, NARIZ), (121, 91, NARIZ)]

# color de la original -> color con el que se pinta (contornos y sombra al tono del rediseño)
TINTAS = {(0, 0, 0): (30, 8, 6), (96, 40, 0): (84, 34, 16), (128, 0, 0): (118, 12, 10), (192, 48, 0): (170, 54, 32),
          (248, 240, 232): (248, 240, 232), (200, 152, 40): (214, 166, 40), (144, 112, 0): (150, 112, 6), (184, 128, 120): (188, 112, 94)}
INTERIOR = [(104, 78), (113, 75), (129, 80), (129, 93), (125, 97), (119, 101), (115, 101), (108, 97), (104, 91)]


def originales_suaves(nombre):
    """Como comun.originales, pero ampliando antes con EPX: las diagonales quedan redondeadas y sin escalones desiguales."""
    out = []
    for f in hoja.fotogramas(nombre)[0]:
        ax, ay = hoja.ancla(f.crop((0, f.height - 22, f.width, f.height)))
        ay += f.height - 22
        c = Image.new("RGBA", (320, 260))
        c.alpha_composite(f, (round(130 - ax), round(235 - ay)))
        grande = Image.fromarray(scale2x(scale2x(np.array(c))))
        out.append(np.array(grande.transform((256, 256), Image.AFFINE, (4 / ESC, 0, 80 + 68 / ESC, 0, 4 / ESC, 172 / ESC), Image.NEAREST)))
    return out


def borrar_rasgos(red, off):
    """Quita ojos, cejas, rubor, nariz y boca del rediseño y deja su piel y su contorno."""
    r, g, b = (red[..., i].astype(int) for i in range(3))
    lum = .299 * r + .587 * g + .114 * b
    piel = (red[..., 3] > 127) & (r > 90) & (r < 190) & (g > 50) & (g < 128) & (b > 35) & (b < 105) & (r - g < 72) & (lum > 68)
    zona = pc.poligono(INTERIOR, off) & (red[..., 3] > 127) & ~pr.mechones(pc.rubio(red))
    borrar = cv2.dilate((zona & ~piel).astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & zona
    blanco = np.zeros((256, 256), bool)                                              # el blanco del ojo del rediseño a veces se confunde con pelo
    blanco[80 + off[1]:91 + off[1], 102 + off[0]:117 + off[0]] = True
    borrar |= blanco & (red[..., 3] > 127) & (lum > 195) & (r - b < 40)
    liso = cv2.inpaint(red[..., :3].copy(), (~piel | borrar).astype(np.uint8), 4, cv2.INPAINT_NS)     # se rellena solo a partir de piel
    out = red.copy()
    out[..., :3][borrar] = liso[borrar]
    return out


def rostro(red, orig, off, mover, cajas, trazos=(), sin=()):
    """Borra los rasgos del rediseño, pone el mechón y pinta encima los rasgos de la original (sin pisar el mechón)."""
    out = pc.mechon(borrar_rasgos(red, off), off, False)
    libre = (out[..., 3] > 127) & ~pc.poligono(pc.MECHON, off)

    o = np.zeros_like(orig)
    dx, dy = mover
    o[max(dy, 0):256 + min(dy, 0), max(dx, 0):256 + min(dx, 0)] = orig[max(-dy, 0):256 + min(-dy, 0), max(-dx, 0):256 + min(-dx, 0)]
    dentro = np.zeros((256, 256), bool)
    for x0, y0, x1, y1 in cajas:
        dentro[y0 + off[1]:y1 + off[1], x0 + off[0]:x1 + off[0]] = True
    for color, tinta in TINTAS.items():
        if color in sin:
            continue
        out[..., :3][dentro & libre & (o[..., 3] > 127) & (np.abs(o[..., :3].astype(int) - color).sum(-1) <= 6)] = tinta
    for x, y, color in trazos:
        if libre[y + off[1], x + off[0]]:
            out[y + off[1], x + off[0], :3] = color
    return out


def victoria_limpia(efectos):
    """Los 8 cuadros de victoria con la sombra corregida; `efectos=False` quita las estelas y el goteo."""
    previos = v.estelas, v.goteo
    if not efectos:
        v.estelas = lambda i: np.zeros((256, 256, 4), np.uint8)
        v.goteo = lambda img: img
    out = pc.cuadros_victoria()
    v.estelas, v.goteo = previos
    if not efectos:                                                                  # un resto de zarpazo suelto en el cuadro 4
        n, lab, st, _ = cv2.connectedComponentsWithStats((out[3][..., 3] > 10).astype(np.uint8), connectivity=8)
        out[3][np.isin(lab, [k for k in range(1, n) if st[k, 4] < 40 and st[k, 0] > 190 and st[k, 1] > 220])] = 0
    return out


def con_rostro(reposo, victoria):
    oi, ov = originales_suaves("idle"), originales_suaves("victoria")
    ni = [rostro(a, oi[0], off, off, REPOSO, BOCA_REPOSO) for a, off in zip(reposo, pc.REPOSO)]    # el ojo del primer cuadro en todos: no parpadea
    nv = []
    for i, (a, off) in enumerate(zip(victoria, pc.VICTORIA)):
        ex, ey = OJOS[i]
        trazos = [(ex + x, ey + y, c) for (x, y), c in OJO_CERRADO] + (SONRISA if i not in BOCAS else [])
        nv.append(rostro(a, ov[i], off, pr.VICTORIA[i][1], [BOCAS[i]] if i in BOCAS else [], trazos, sin=[(96, 40, 0)]))
    return ni, nv


def hoja_png(reposo, victoria, ruta):
    Image.fromarray(np.concatenate([np.concatenate(reposo, 1), np.concatenate(victoria, 1)], 0)).save(ruta)


LEEME = """Drache Año Nuevo - cuadros para corregir a mano

drache_cuadros_actual.png             rostro del rediseño
drache_cuadros_rostro_original.png    rostro original con mechón

Cada PNG mide 2048x512 y tiene 16 cuadros de 256x256 con fondo transparente, sin efectos, fondo ni marco.
Fila 1: reposo (cuadros 1 a 8). Fila 2: victoria (cuadros 1 a 8).

Al editar: no cambies el tamaño de la imagen ni muevas los cuadros, usa el lápiz sin suavizado y guarda en PNG.

Tiempos: reposo 100 ms por cuadro (se repite dos veces); victoria 150, 150, 100, 100, 100, 100, 150, 400 ms.
"""


def animacion(reposo, victoria):
    ENTREGA.mkdir(exist_ok=True)
    original = m.celdas
    m.celdas = lambda ruta: reposo if "idle" in ruta else victoria
    frames = m.animar("A", m.contextos(), m.cargar_efectos(), m.DURACIONES, "noche")
    m.celdas = original
    frames[0].save(ENTREGA / "drache_marco_x4.png", format="PNG", save_all=True, append_images=frames[1:], duration=m.TICK, loop=0, disposal=0, blend=0)
    grandes = [f.resize((1008, 1008), Image.NEAREST) for f in frames]
    webp = ENTREGA / "drache_marco_discord.webp"
    grandes[0].save(webp, save_all=True, append_images=grandes[1:], duration=m.TICK, loop=0, lossless=True, quality=100, method=6)
    with zipfile.ZipFile(ENTREGA / "drache_discord.zip", "w") as z:
        z.write(webp, webp.name)


def main():
    CUADROS.mkdir(exist_ok=True)
    reposo = celdas("drache_an/drache_an_idle_detalles.png")
    sin = victoria_limpia(False)
    hoja_png(reposo, sin, CUADROS / "drache_cuadros_actual.png")
    hoja_png(*con_rostro(reposo, sin), CUADROS / "drache_cuadros_rostro_original.png")
    (CUADROS / "LEEME.txt").write_text(LEEME, encoding="utf-8")
    with zipfile.ZipFile(CUADROS / "drache_cuadros.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for n in ("drache_cuadros_actual.png", "drache_cuadros_rostro_original.png", "LEEME.txt"):
            z.write(CUADROS / n, n)
    animacion(*con_rostro(reposo, victoria_limpia(True)))


if __name__ == "__main__":
    main()
