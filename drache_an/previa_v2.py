"""Reposo (2 vueltas) + victoria v2 frente al original. Uso: python drache_an/previa_v2.py"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw

R = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(R / "drache"))
import hoja

FONDO, PANEL = (15, 14, 24), (31, 27, 43)
W, H = 440, 410
K = 400 / 256                         # escala de pantalla de una celda de victoria
IDLE_LADO, IDLE_POS = 230, (32, 5)    # celda de reposo llevada a la escala de la victoria
DUR_VIC = [150, 150, 100, 100, 100, 100, 150, 400]


def celdas(archivo):
    im = Image.open(R / "referencias" / archivo).convert("RGBA")
    n = im.height
    return [im.crop((i * n, 0, (i + 1) * n, n)) for i in range(im.width // n)]


def lienzo(img, lado, pos):
    c = Image.new("RGBA", (400, 400))
    s = round(lado * K)
    c.alpha_composite(img.resize((s, s), Image.NEAREST), (round(pos[0] * K), round(pos[1] * K)))
    return c


def original():
    """Reposo y victoria con un mismo lienzo, alineados por las botas, a 2x."""
    fr = hoja.fotogramas("idle")[0] + hoja.fotogramas("victoria")[0]
    anc = [hoja.ancla(f) for f in fr]
    izq = max(a[0] for a in anc); der = max(f.width - a[0] for f, a in zip(fr, anc))
    arr = max(a[1] for a in anc); aba = max(f.height - a[1] for f, a in zip(fr, anc))
    out = []
    for f, (ax, ay) in zip(fr, anc):
        c = Image.new("RGBA", (round(izq + der), round(arr + aba)))
        c.alpha_composite(f, (round(izq - ax), round(arr - ay)))
        out.append(c.resize((c.width * 2, c.height * 2), Image.NEAREST))
    return out[:8], out[8:]


def cuadro(paneles, rotulo):
    c = Image.new("RGBA", ((W + 8) * len(paneles) - 8, H + 28), FONDO + (255,))
    d = ImageDraw.Draw(c)
    for k, (titulo, img) in enumerate(paneles):
        x0 = k * (W + 8)
        d.rectangle((x0, 28, x0 + W - 1, H + 27), fill=PANEL)
        c.alpha_composite(img, (x0 + (W - img.width) // 2, H + 28 - img.height))
        d.text((x0 + 8, 8), titulo, fill=(255, 224, 144))
    d.text((c.width - 110, 8), rotulo, fill=(255, 255, 255))
    return c.convert("RGB")


def gif(nombre, cuadros, ms):
    cuadros[0].save(R / "drache_an" / nombre, save_all=True, append_images=cuadros[1:], duration=ms, loop=0, disposal=1)


o_idle, o_vic = original()
idle = [lienzo(f, IDLE_LADO, IDLE_POS) for f in celdas("drache_an_idle.png")]
v1 = [lienzo(f, 256, (0, 0)) for f in celdas("drache_an_victoria.png")]
v2 = [lienzo(f, 256, (0, 0)) for f in celdas("drache_an_victoria_v2.png")]

todo, ms = [], []
for vuelta in range(2):
    for i in range(8):
        todo.append(cuadro([("ORIGINAL", o_idle[i]), ("REDISENO v2", idle[i])], f"reposo {i + 1}/8")); ms.append(100)
for i in range(8):
    todo.append(cuadro([("ORIGINAL", o_vic[i]), ("REDISENO v2", v2[i])], f"victoria {i + 1}/8")); ms.append(DUR_VIC[i])
gif("previa_idle_victoria_v2.gif", todo, ms)

lento = [cuadro([("ORIGINAL", o_vic[i]), ("VICTORIA v1", v1[i]), ("VICTORIA v2", v2[i])], f"cuadro {i + 1}/8") for i in range(8)]
gif("previa_victoria_v2_lenta.gif", lento, 600)

hoja_rev = Image.new("RGB", (lento[0].width, lento[0].height * 8))
for i, c in enumerate(lento):
    hoja_rev.paste(c, (0, i * c.height))
hoja_rev.save(R / "drache_an" / "revision_v2.png")
