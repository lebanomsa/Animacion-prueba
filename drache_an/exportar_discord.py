"""Copia para Discord de la entrega detallada: WebP animado sin pérdida (color completo), ampliado x2 a 1008x1008.

Discord encoge las imágenes en el chat y suaviza los bordes; con el doble de tamaño el píxel art aguanta mejor esa reducción.
Uso: python drache_an/exportar_discord.py   (después de entrega_marco.py)
"""
import zipfile

import numpy as np
from PIL import Image

from comun import R
from entrega_marco import OUT, leer
import marcos_anim as m

RUTA = OUT / "drache_marco_discord.webp"


def main():
    origen = leer(OUT / "drache_marco_x4.png")
    frames = [Image.fromarray(a[..., :3]).resize((1008, 1008), Image.NEAREST) for a in origen]
    frames[0].save(RUTA, save_all=True, append_images=frames[1:], duration=m.TICK, loop=0, lossless=True, quality=100, method=6, minimize_size=False)

    g = Image.open(RUTA); leidos = []; t = 0
    for i in range(g.n_frames):
        g.seek(i); g.load()
        d = g.info["duration"]; t += d
        leidos += [np.asarray(g.convert("RGB"))] * round(d / m.TICK)
    iguales = len(leidos) == len(frames) and all(np.array_equal(a, np.asarray(f)) for a, f in zip(leidos, frames))
    print(RUTA.name, g.size, "duración", t, "ms |", f"{RUTA.stat().st_size / 1024 / 1024:.2f} MB", "| idéntico píxel a píxel:", iguales,
          "| colores en un cuadro:", len(frames[20].getcolors(10 ** 6)))
    with zipfile.ZipFile(OUT / "drache_discord.zip", "w") as z:                     # el navegador abre un .webp; un .zip lo descarga
        z.write(RUTA, RUTA.name)


if __name__ == "__main__":
    main()
