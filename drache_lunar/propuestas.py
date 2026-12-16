"""Drache, Año Nuevo Lunar 2027 (Año de la Cabra de Fuego): propuestas de color sobre el fotograma 0 del reposo.

Solo recolorea (la forma del sprite no cambia). Grupos:
  piel y ojos      se mantienen (el marrón de la piel ya funciona con rojo, jade y oro)
  relleno del conjunto  parte grande y lisa del top y del bikini (colores 3, 4, 5 y brillos 18 dentro de las piezas grandes)
  joyas y cola     lo dorado que no es relleno: abalorios, pulseras, collar y cola (mismos colores 3, 4, 5, 18)
  cuernos          6, 7, 8, 14, 19
  pelo             9, 11, 16, 21
  botas            12, 13, 20, 22, 29
El relleno se separa de las joyas por forma: se toma lo que resiste una apertura morfológica de 5x5 dentro de las dos piezas grandes.
"""
import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "drache"))
import hoja  # noqa: E402

F_BOLD = "/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf"

DORADOS = {"base": (248, 184, 0), "sombra": (160, 128, 72), "oscuro": (112, 88, 40), "brillo": (248, 248, 224)}
CUERNOS = {"6": (152, 144, 120), "7": (104, 96, 80), "8": (88, 64, 56), "14": (72, 64, 40), "19": (208, 192, 176)}
PELO = {"9": (200, 176, 136), "11": (160, 128, 96), "16": (224, 208, 160), "21": (240, 240, 208)}
BOTAS = {"12": (96, 80, 80), "13": (64, 48, 72), "20": (128, 128, 128), "22": (184, 168, 168), "29": (168, 144, 144)}


def _desplazar(m, dy, dx):
    out = np.zeros_like(m)
    h, w = m.shape
    out[max(dy, 0):h + min(dy, 0), max(dx, 0):w + min(dx, 0)] = m[max(-dy, 0):h + min(-dy, 0), max(-dx, 0):w + min(-dx, 0)]
    return out


def erosion(m, r):
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            out &= _desplazar(m, dy, dx)
    return out


def dilatacion(m, r):
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            out |= _desplazar(m, dy, dx)
    return out


def componentes(m):
    lab = np.zeros(m.shape, int); n = 0
    for y, x in zip(*np.where(m)):
        if lab[y, x]: continue
        n += 1; q = deque([(y, x)]); lab[y, x] = n
        while q:
            cy, cx = q.popleft()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < m.shape[0] and 0 <= nx < m.shape[1] and m[ny, nx] and not lab[ny, nx]:
                        lab[ny, nx] = n; q.append((ny, nx))
    return lab, n


def mascaras(img):
    """Devuelve el array RGBA y la máscara del relleno del conjunto (top y bikini)."""
    a = np.array(img)
    op = a[..., 3] > 10
    dor = np.zeros(op.shape, bool)
    for c in DORADOS.values():
        dor |= (a[..., :3] == c).all(-1) & op
    lab, n = componentes(dor)
    tam = np.bincount(lab.ravel(), minlength=n + 1)
    grandes = [i for i in range(1, n + 1) if tam[i] >= 300]
    # la cola es la pieza grande que llega más a la izquierda
    xs_min = {i: np.where(lab == i)[1].min() for i in grandes}
    cola = min(grandes, key=lambda i: xs_min[i])
    piezas = dor & np.isin(lab, [i for i in grandes if i != cola])
    relleno = dilatacion(erosion(piezas, 2), 2) & piezas
    return a, relleno, dor


def aplicar(img, p):
    a, relleno, dor = mascaras(img)
    op = a[..., 3] > 10
    b = a.copy()
    rgb = a[..., :3]

    def pintar(mask, color):
        b[mask, :3] = color

    for clave, orig in DORADOS.items():
        m = (rgb == orig).all(-1) & op
        if p.get("relleno"): pintar(m & relleno, p["relleno"][clave])
        if p.get("joyas"): pintar(m & dor & ~relleno, p["joyas"][clave])
    for grupo, tabla in (("cuernos", CUERNOS), ("pelo", PELO), ("botas", BOTAS)):
        if p.get(grupo):
            for clave, orig in tabla.items():
                if clave in p[grupo]: pintar((rgb == orig).all(-1) & op & ~dor, p[grupo][clave])
    return Image.fromarray(b, "RGBA")


def tono(base, sombra, oscuro, brillo):
    return {"base": base, "sombra": sombra, "oscuro": oscuro, "brillo": brillo}


ORO = tono((248, 184, 0), (160, 128, 72), (112, 88, 40), (255, 240, 170))   # oro como el original, brillo algo más cálido

PROPUESTAS = {
    "A": {
        "nombre": "A. Rojo imperial",
        "desc": "conjunto rojo laca, joyas y cola doradas, cuernos de oro viejo, botas rojo oscuro",
        "relleno": tono((214, 24, 40), (160, 14, 34), (108, 8, 30), (255, 226, 140)),
        "joyas": ORO,
        "cuernos": {"6": (236, 190, 70), "7": (176, 128, 34), "8": (140, 96, 24), "14": (112, 76, 20), "19": (255, 236, 150)},
        "botas": {"12": (110, 20, 40), "13": (64, 10, 30), "20": (200, 70, 80), "22": (236, 170, 110), "29": (214, 150, 100)},
        "chips": [(214, 24, 40), (160, 14, 34), (236, 190, 70), (248, 184, 0)],
    },
    "B": {
        "nombre": "B. Jade y oro",
        "desc": "conjunto jade, joyas doradas, cuernos de jade pálido, botas verde bosque",
        "relleno": tono((36, 168, 120), (22, 120, 88), (14, 80, 64), (220, 255, 235)),
        "joyas": ORO,
        "cuernos": {"6": (170, 214, 190), "7": (110, 160, 140), "8": (80, 120, 104), "14": (60, 100, 90), "19": (235, 255, 245)},
        "botas": {"12": (30, 76, 62), "13": (16, 44, 38), "20": (120, 190, 160), "22": (200, 240, 220), "29": (170, 220, 196)},
        "chips": [(36, 168, 120), (22, 120, 88), (170, 214, 190), (248, 184, 0)],
    },
    "C": {
        "nombre": "C. Cabra de fuego",
        "desc": "el elemento del año: pelo de llama, conjunto naranja brasa, cuernos de carbón",
        "relleno": tono((236, 84, 22), (176, 48, 16), (112, 26, 14), (255, 224, 130)),
        "joyas": ORO,
        "pelo": {"9": (240, 150, 44), "11": (196, 96, 36), "16": (255, 204, 100), "21": (255, 232, 168)},
        "cuernos": {"6": (92, 80, 84), "7": (60, 52, 58), "8": (70, 46, 50), "14": (34, 28, 36), "19": (170, 130, 116)},
        "botas": {"12": (60, 46, 52), "13": (32, 24, 32), "20": (130, 100, 100), "22": (200, 150, 120), "29": (180, 130, 110)},
        "chips": [(236, 84, 22), (240, 150, 44), (255, 204, 100), (60, 52, 58)],
    },
    "D": {
        "nombre": "D. Laca negra y oro",
        "desc": "conjunto negro laca, cuernos rojos, botas negras con filo dorado",
        "relleno": tono((38, 32, 44), (24, 20, 30), (12, 10, 18), (255, 210, 90)),
        "joyas": ORO,
        "cuernos": {"6": (200, 30, 40), "7": (150, 18, 34), "8": (120, 14, 30), "14": (96, 10, 28), "19": (255, 120, 110)},
        "botas": {"12": (44, 36, 48), "13": (22, 18, 28), "20": (210, 170, 70), "22": (236, 196, 96), "29": (214, 174, 76)},
        "chips": [(38, 32, 44), (200, 30, 40), (150, 18, 34), (248, 184, 0)],
    },
    "E": {
        "nombre": "E. Porcelana azul y blanco",
        "desc": "conjunto blanco porcelana, joyas y cola azul cobalto, cuernos de porcelana",
        "relleno": tono((240, 244, 250), (186, 200, 226), (120, 140, 190), (60, 100, 200)),
        "joyas": tono((40, 90, 200), (24, 60, 150), (16, 40, 110), (190, 215, 255)),
        "cuernos": {"6": (214, 226, 244), "7": (150, 172, 214), "8": (110, 130, 190), "14": (80, 100, 160), "19": (255, 255, 255)},
        "botas": {"12": (36, 64, 150), "13": (20, 36, 100), "20": (150, 180, 240), "22": (210, 226, 255), "29": (180, 205, 250)},
        "chips": [(240, 244, 250), (40, 90, 200), (214, 226, 244), (24, 60, 150)],
    },
}


def partir(d, texto, fuente, ancho):
    lineas, actual = [], ""
    for palabra in texto.split():
        prueba = (actual + " " + palabra).strip()
        if d.textlength(prueba, font=fuente) <= ancho: actual = prueba
        else: lineas.append(actual); actual = palabra
    return lineas + [actual]


def hoja_comparativa(salida, escala=3):
    img = hoja.fotogramas("idle")[0][0]
    W, H = img.size
    tw, th = W * escala + 40, H * escala + 122
    cols, filas = 3, 2
    top = 96
    lienzo = Image.new("RGB", (cols * tw, top + filas * th), (14, 14, 24))
    d = ImageDraw.Draw(lienzo)
    f_t = ImageFont.truetype(F_BOLD, 30); f_t.set_variation_by_axes([700])
    f_n = ImageFont.truetype(F_BOLD, 22); f_n.set_variation_by_axes([700])
    f_s = ImageFont.truetype(F_BOLD, 15); f_s.set_variation_by_axes([400])
    d.text((24, 16), "Drache · Año Nuevo Lunar 2027 (Año de la Cabra de Fuego, 6 de febrero)", font=f_t, fill=(255, 226, 150))
    d.text((24, 58), "Solo cambio de color sobre el reposo; la forma no cambia. Los cuernos de carnero encajan con el año de la Cabra.", font=f_s, fill=(190, 190, 210))
    items = [("original", {"nombre": "Original", "desc": "para comparar", "chips": [(248, 184, 0), (152, 104, 80), (152, 144, 120), (200, 176, 136)]})] + list(PROPUESTAS.items())
    for i, (k, p) in enumerate(items):
        x0, y0 = (i % cols) * tw, top + (i // cols) * th
        fondo = Image.new("RGBA", (W, H), (28, 24, 40, 255))
        spr = img if k == "original" else aplicar(img, p)
        fondo.alpha_composite(spr)
        grande = fondo.resize((W * escala, H * escala), Image.NEAREST).convert("RGB")
        lienzo.paste(grande, (x0 + 20, y0 + 8))
        if k == "A":
            d.rectangle((x0 + 14, y0 + 2, x0 + 26 + W * escala, y0 + 14 + H * escala), outline=(255, 210, 90), width=3)
        d.text((x0 + 20, y0 + H * escala + 16), p["nombre"], font=f_n, fill=(255, 255, 255))
        for k2, linea in enumerate(partir(d, p["desc"], f_s, W * escala)):
            d.text((x0 + 20, y0 + H * escala + 46 + 19 * k2), linea, font=f_s, fill=(190, 190, 210))
        for j, c in enumerate(p["chips"]):
            d.rectangle((x0 + 20 + j * 34, y0 + H * escala + 88, x0 + 46 + j * 34, y0 + H * escala + 106), fill=c, outline=(255, 255, 255))
    lienzo.save(salida)
    return lienzo.size


if __name__ == "__main__":
    print(hoja_comparativa(HERE / "propuestas.png"))
