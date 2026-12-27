"""Anima el primer frame del rediseño v3 con el movimiento del reposo original (flujo óptico).
Solo usa: los 8 frames originales y el frame 1 del rediseño. Uso: python drache_an/reposo_1frame.py"""
import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "drache"))
import hoja

base = np.array(Image.open(R / "referencias/drache_an_idle_v3.png").convert("RGBA").crop((0, 0, 256, 256)))

# originales en un lienzo común, alineados por las botas
fr = hoja.fotogramas("idle")[0]
orig = []
for f in fr:
    ax, ay = hoja.ancla(f)
    c = Image.new("RGBA", (260, 250))
    c.alpha_composite(f, (round(110 - ax), round(235 - ay)))
    orig.append(np.array(c))

# escala y posición que superponen la silueta original 1 con la del rediseño 1
mb = (base[..., 3] > 10).astype(np.float32)
best = (-1,)
for s in np.arange(1.10, 1.50, 0.01):
    m = cv2.resize((orig[0][..., 3] > 10).astype(np.float32), None, fx=s, fy=s)
    P = 100
    mp = np.pad(m, P)
    big = np.pad(mb, P)
    inter = cv2.matchTemplate(mp, big[P:P + 256, P:P + 256], cv2.TM_CCORR)
    area = cv2.matchTemplate(mp, np.ones((256, 256), np.float32), cv2.TM_CCORR)
    iou = inter / np.maximum(area + mb.sum() - inter, 1)
    _, v, _, loc = cv2.minMaxLoc(iou)
    if v > best[0]:
        best = (v, s, P - loc[0], P - loc[1])
iou, s, tx, ty = best
print(f"encaje de siluetas {iou:.2f}, escala {s:.2f}, desplazamiento ({tx}, {ty})")

M = np.float32([[s, 0, tx], [0, s, ty]])
O = [cv2.warpAffine(o, M, (256, 256), flags=cv2.INTER_NEAREST) for o in orig]


def gris(a):
    al = a[..., 3:] / 255
    return (a[..., :3] * al + 128 * (1 - al)).mean(-1).astype(np.uint8)


dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
dis.setFinestScale(0)
yy, xx = np.mgrid[0:256, 0:256].astype(np.float32)
out = [base]
for i in range(1, 8):
    flow = dis.calc(gris(O[i]), gris(O[0]), None)          # de cada píxel del frame i hacia el frame 1
    w = (O[i][..., 3] > 10).astype(np.float32)
    # suavizado que además extiende el movimiento a lo que el rediseño tiene fuera de la silueta original
    num = cv2.GaussianBlur(flow * w[..., None], (0, 0), 4)
    den = cv2.GaussianBlur(w, (0, 0), 4)[..., None]
    ancho = cv2.GaussianBlur(flow * w[..., None], (0, 0), 16) / np.maximum(cv2.GaussianBlur(w, (0, 0), 16)[..., None], 1e-6)
    f = np.where(den > 0.05, num / np.maximum(den, 1e-6), ancho).astype(np.float32)
    out.append(cv2.remap(base, xx + f[..., 0], yy + f[..., 1], cv2.INTER_NEAREST, borderMode=cv2.BORDER_REPLICATE))
    print(f"frame {i + 1}: desplazamiento máx. {np.linalg.norm(f, axis=-1)[base[..., 3] > 10].max():.1f} px")

sheet = Image.new("RGBA", (2048, 256))
for i, a in enumerate(out):
    sheet.paste(Image.fromarray(a), (i * 256, 0))
sheet.save(R / "drache_an/drache_an_idle_desde_1frame.png")

# comparativa: original | desde 1 frame | v3 dibujado
v3 = Image.open(R / "referencias/drache_an_idle_v3.png").convert("RGBA")
cuadros = []
for i in range(8):
    c = Image.new("RGBA", (1216, 428), (15, 14, 24, 255))
    d = ImageDraw.Draw(c)
    celdas = [("ORIGINAL", O[i]), ("DESDE 1 FRAME", out[i]), ("V3 (8 frames dibujados)", np.array(v3.crop((i * 256, 0, i * 256 + 256, 256))))]
    for k, (t, a) in enumerate(celdas):
        x = k * 408
        d.rectangle((x, 28, x + 399, 427), fill=(31, 27, 43))
        c.alpha_composite(Image.fromarray(a).resize((400, 400), Image.NEAREST), (x, 28))
        d.text((x + 8, 8), t, fill=(255, 224, 144))
    d.text((1140, 8), f"frame {i + 1}/8", fill=(255, 255, 255))
    cuadros.append(c.convert("RGB"))
cuadros[0].save(R / "drache_an/previa_reposo_1frame.gif", save_all=True, append_images=cuadros[1:], duration=100, loop=0, disposal=1)
h = Image.new("RGB", (1216, 428 * 3))
for k, i in enumerate((0, 2, 4)):
    h.paste(cuadros[i], (0, k * 428))
h.save(R / "drache_an/revision_1frame.png")
