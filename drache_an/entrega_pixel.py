"""Drache y su marco con la misma rejilla que la Aswang navideña: un dibujo de 126x126 ampliado exactamente x4 (todos los píxeles del mismo tamaño).

Parte de la entrega final (marco A, templo nocturno, mismos tiempos) y redibuja a la rejilla de 126: Drache con paleta reducida y contorno,
el fondo, los efectos y la sacudida. No sustituye a entrega_marco/: se guarda en entrega_pixel/.
Uso: python drache_an/entrega_pixel.py   (después de victoria.py)
"""
import cv2
import numpy as np
from PIL import Image

from comun import R, celdas
import fondo_templo
import marcos_anim as m

OUT = R / "drache_an" / "entrega_pixel"
ASWANG = R / "aswang_navidad" / "entrega" / "aswang_navidad_x4.gif"
LADO = 96                                        # la celda de 256 px de Drache, a la rejilla de 126 (384 px en pantalla)
OX, OY = 10, 9                                   # esquina de esa celda en la rejilla de 126
CONTORNO = (20, 6, 8)
COLORES = 56


def ampliar(a, k=4):
    return np.repeat(np.repeat(a, k, 0), k, 1)


def paleta_de(cells):
    """Paleta común a todos los cuadros de Drache (k-medias en Lab: conserva los acentos pequeños, como ojos y adornos)."""
    pix = np.concatenate([a[a[..., 3] > 127][:, :3] for a in cells])
    lab = cv2.cvtColor(pix[None], cv2.COLOR_RGB2LAB)[0].astype(np.float32)
    cv2.setRNGSeed(3)
    muestra = lab[np.random.default_rng(3).choice(len(lab), 60000, replace=False)]
    _, _, centros = cv2.kmeans(muestra, COLORES, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, .5), 3, cv2.KMEANS_PP_CENTERS)
    return cv2.cvtColor(centros[None].astype(np.uint8), cv2.COLOR_LAB2RGB)[0], centros


def reducir(a, pal, centros):
    """256 -> 96 px: cada píxel nuevo toma el color de la paleta que más superficie ocupa en su zona (bordes limpios, sin mezclas borrosas)."""
    op = a[..., 3] > 127
    lab = cv2.cvtColor(a[..., :3], cv2.COLOR_RGB2LAB).astype(np.float32)
    idx = np.stack([((lab - c) ** 2).sum(-1) for c in centros]).argmin(0)
    peso = np.stack([cv2.resize(((idx == k) & op).astype(np.float32), (LADO, LADO), interpolation=cv2.INTER_AREA) for k in range(len(pal))])
    cubre = peso.sum(0)
    claro = pal.astype(float) @ [.299, .587, .114]
    peso *= np.where(claro < 45, 1.25, 1.0)[:, None, None]                          # las líneas oscuras finas no se pierden
    out = np.zeros((LADO, LADO, 4), np.uint8)
    out[..., :3] = pal[peso.argmax(0)]
    out[..., 3] = np.where(cubre >= .45, 255, 0)
    out[out[..., 3] == 0] = 0
    return out


def contornear(a):
    """Contorno oscuro de 1 px alrededor de la silueta, como en el píxel art de la Aswang."""
    op = a[..., 3] > 0
    borde = cv2.dilate(op.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_CROSS, (3, 3))).astype(bool) & ~op
    a = a.copy(); a[borde] = (*CONTORNO, 255)
    return a


# cara retocada a mano: al reducir, los ojos y la boca se pierden. Posiciones en la celda de 256 y desplazamiento en cada cuadro (8 de reposo, 8 de victoria)
OJO_IZQ, OJO_DER, BOCA = (109, 84), (127, 86), (119, 97)
CARA = [(0, 0), (0, 0), (-1, 0), (-2, 1), (-2, 1), (-2, 1), (-1, 0), (0, 0),
        (0, 0), (0, 2), (35, 22), (35, 44), (35, 44), (35, 22), (0, 3), (-1, 3)]
OJOS_CERRADOS = {11, 12}
BOCA_ABIERTA = set(range(8, 16))
TINTA = {"K": CONTORNO, "W": (255, 244, 230), "Y": (255, 184, 24), "R": (196, 34, 24), "r": (188, 62, 46), "M": (108, 14, 16), "L": (214, 104, 82)}


def retocar(a, n):
    """Ojos, rubor y boca del cuadro n (0..15) sobre la celda ya reducida."""
    dx, dy = CARA[n]
    donde = lambda p: (int((p[0] + dx) * LADO / 256), int((p[1] + dy) * LADO / 256))
    (ix, iy), (jx, jy), (bx, by) = donde(OJO_IZQ), donde(OJO_DER), donde(BOCA)
    r, g, b = (a[..., i].astype(int) for i in range(3))
    piel = (a[..., 3] > 0) & (r > 80) & (r < 190) & (g > 40) & (g < 120) & (b < 95) & (r - g > 25)
    zona = a[iy - 1:by + 2, ix - 2:jx + 2]
    colores, veces = np.unique(zona[piel[iy - 1:by + 2, ix - 2:jx + 2]], axis=0, return_counts=True)
    base = colores[veces.argmax()]
    claro = a[..., :3] @ [.299, .587, .114]                                          # el flequillo (claro) no se toca

    def punto(x, y, c):
        if a[y, x, 3] and claro[y, x] < 165:
            a[y, x] = c

    for x0, x1, y in ((ix - 2, ix + 1, iy), (jx - 1, jx + 1, jy)):
        for yy in (y - 1, y, y + 1):
            for x in range(x0, x1 + 1):
                punto(x, yy, base)
    for x0, x1, y in ((bx - 1, bx + 1, by - 1), (bx - 1, bx + 1, by)):
        for x in range(x0, x1 + 1):
            punto(x, y, base)

    def trazo(puntos):
        for x, y, k in puntos:
            punto(x, y, (*TINTA[k], 255))

    if n in OJOS_CERRADOS:
        trazo([(ix - 2, iy, "K"), (ix - 1, iy - 1, "K"), (ix, iy - 1, "K"), (ix + 1, iy, "K"),
               (jx - 1, jy, "K"), (jx, jy - 1, "K"), (jx + 1, jy, "K")])
    else:
        trazo([(ix - 2, iy - 1, "R"), (ix - 1, iy - 1, "K"), (ix, iy - 1, "K"), (ix + 1, iy - 1, "K"), (ix - 1, iy, "W"), (ix, iy, "Y"), (ix + 1, iy, "K"),
               (jx - 1, jy - 1, "K"), (jx, jy - 1, "K"), (jx + 1, jy - 1, "R"), (jx - 1, jy, "W"), (jx, jy, "Y"), (jx + 1, jy, "K")])
    trazo([(ix - 2, iy + 2, "r"), (ix - 1, iy + 2, "r"), (jx + 1, jy + 2, "r")])
    if n in BOCA_ABIERTA:
        trazo([(bx - 1, by - 1, "K"), (bx, by - 1, "W"), (bx + 1, by - 1, "W"), (bx, by, "M"), (bx + 1, by, "M")])
    else:
        trazo([(bx - 1, by - 1, "M"), (bx, by, "M"), (bx + 1, by, "M"), (bx + 2, by - 1, "M"), (bx, by + 1, "L")])
    return a


def preparar():
    """Sustituye en marcos_anim las piezas que no caen en la rejilla."""
    cells = celdas("drache_an/drache_an_idle_detalles.png") + celdas("drache_an/drache_an_victoria_final.png")
    pal, centros = paleta_de(cells)
    hechos = {a.tobytes(): contornear(retocar(reducir(a, pal, centros), n)) for n, a in enumerate(cells)}

    def lienzo(a, manos=None):
        chico = hechos[a.tobytes()]

        def poner(x):
            c = np.zeros((126, 126, 4), np.uint8)
            c[OY:OY + LADO, OX:OX + LADO] = x
            return ampliar(c)

        cuerpo = poner(chico); cuerpo[m.FIN:] = 0
        capa = None
        if manos is not None:
            zona = cv2.resize(manos.astype(np.float32), (LADO, LADO), interpolation=cv2.INTER_AREA) > .25
            zona = cv2.dilate(zona.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool)
            x = chico.copy(); x[~zona] = 0
            capa = Image.fromarray(poner(x))
        return Image.fromarray(cuerpo), capa

    ventana = fondo_templo.ventana

    def ventana_rejilla(*args):
        chica = np.asarray(ventana(*args).resize((80, 80), Image.BOX))
        return Image.fromarray(ampliar(chica))

    def pegar(c, img, x, y, alfa=1.0):
        w, h = max(1, round(img.width / 4)), max(1, round(img.height / 4))
        a = np.array(img).astype(np.float32)
        a[..., :3] *= a[..., 3:] / 255
        s = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA)
        cubre = s[..., 3]
        rgb = np.clip(s[..., :3] * 255 / np.maximum(cubre, 1)[..., None], 0, 255)
        chico = np.dstack([rgb, np.where(cubre >= 80, 255 * alfa, 0)]).astype(np.uint8)
        grande = Image.fromarray(ampliar(chico))
        x0, y0 = 4 * round((x - grande.width / 2) / 4), 4 * round((y - grande.height) / 4)
        if x0 >= 504 or y0 >= 504 or x0 + grande.width <= 0 or y0 + grande.height <= 0:
            return
        capa = Image.new("RGBA", (504, 504)); capa.paste(grande, (x0, y0)); c.alpha_composite(capa)

    def sacudir(c, tau):
        d = {0: 8, 1: -4, 2: 4}.get(tau, 0)
        if not d:
            return c
        s = c.copy(); s.paste(c, (0, d))
        return s

    m.lienzo_drache, m.pegar, m.sacudir, fondo_templo.ventana = lienzo, pegar, sacudir, ventana_rejilla


def por_tick(ruta):
    g = Image.open(ruta); out = []
    for i in range(g.n_frames):
        g.seek(i)
        out += [g.convert("RGB")] * round(g.info["duration"] / 10)
    return out                                                                       # un cuadro cada 10 ms


def main():
    OUT.mkdir(exist_ok=True)
    preparar()
    frames = m.animar("A", m.contextos(), m.cargar_efectos(), m.DURACIONES, "noche")
    nativos = [Image.fromarray(np.asarray(f)[2::4, 2::4]) for f in frames]
    x4 = [Image.fromarray(ampliar(np.asarray(f))) for f in nativos]
    m.guardar(x4, OUT / "drache_pixel_x4.gif")
    m.guardar(nativos, OUT / "drache_pixel_126.gif")

    aswang, drache = por_tick(ASWANG), por_tick(OUT / "drache_pixel_x4.gif")
    lado = []
    for t in range(m.N):
        h = Image.new("RGB", (1016, 504), (12, 11, 18))
        h.paste(aswang[(t * m.TICK // 10) % len(aswang)], (0, 0)); h.paste(drache[t * m.TICK // 10], (512, 0))
        lado.append(h)
    lado[0].save(OUT / "comparacion_aswang_drache.png", format="PNG", save_all=True, append_images=lado[1:], duration=m.TICK, loop=0)

    g = Image.open(OUT / "drache_pixel_x4.gif")
    a = np.asarray(g.convert("RGB"))
    print("x4:", g.size, g.n_frames, "fotogramas | bloques 4x4 uniformes:", (a == ampliar(a[::4, ::4])).all(), "| colores:", len(np.unique(a.reshape(-1, 3), axis=0)))
    for r in sorted(OUT.iterdir()):
        print(f"  {r.name}: {r.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
