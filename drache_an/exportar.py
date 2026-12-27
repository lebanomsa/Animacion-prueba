"""Entrega final en drache_an/final/: cuadros transparentes a 1x y 4x (vecino más cercano), hoja, animación APNG y GIF, y un zip.
Uso: python drache_an/exportar.py   (después de reposo_detalles.py y victoria.py)"""
import shutil
import zipfile

from PIL import Image

from comun import R, celdas

OUT = R / "drache_an" / "final"
FONDO = (31, 27, 43, 255)
shutil.rmtree(OUT, ignore_errors=True)
for d in ("cuadros_1x", "cuadros_4x"):
    (OUT / d).mkdir(parents=True)

anim = {"reposo": [Image.fromarray(a) for a in celdas("drache_an/drache_an_idle_detalles.png")],
        "victoria": [Image.fromarray(a) for a in celdas("drache_an/drache_an_victoria_final.png")]}
hoja = Image.new("RGBA", (2048, 512))
for fila, (nombre, fr) in enumerate(anim.items()):
    for i, f in enumerate(fr):
        hoja.paste(f, (i * 256, fila * 256))
        f.save(OUT / "cuadros_1x" / f"{nombre}_{i + 1}.png")
        f.resize((1024, 1024), Image.NEAREST).save(OUT / "cuadros_4x" / f"{nombre}_{i + 1}.png")
hoja.save(OUT / "drache_hoja_1x.png")

# secuencia completa: reposo x2 + victoria
seq = anim["reposo"] * 2 + anim["victoria"]
ms = [100] * 16 + [150, 150, 100, 100, 100, 100, 150, 400]
grande = [f.resize((1024, 1024), Image.NEAREST) for f in seq]
grande[0].save(OUT / "drache_completa_4x.png", save_all=True, append_images=grande[1:], duration=ms, loop=0, disposal=1, blend=0)
fondo = [Image.alpha_composite(Image.new("RGBA", g.size, FONDO), g).convert("RGB") for g in grande]
fondo[0].save(OUT / "drache_completa_4x_fondo.gif", save_all=True, append_images=fondo[1:], duration=ms, loop=0)

with zipfile.ZipFile(OUT / "drache_cuadros.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(OUT.rglob("*.png")):
        z.write(f, f.relative_to(OUT))
(OUT / "tiempos_ms.txt").write_text("reposo: 100 cada cuadro (se repite 2 veces)\nvictoria: " + ", ".join(map(str, ms[16:])) + "\n")
print("colores en el cuadro 1:", len(set(seq[0].getdata())), "| duración total", sum(ms), "ms")
