"""Entrega final: Drache en el marco A con el templo nocturno (agachada 0,4 s).

Genera en entrega_marco/: la animación completa, Drache sola (transparente) y el marco con el fondo, cada una en APNG (color completo) y GIF
(256 colores), más la versión de 126 px, una hoja de momentos y un ZIP.
Uso: python drache_an/entrega_marco.py   (después de victoria.py)
"""
import zipfile

import numpy as np
from PIL import Image

from comun import R
import marcos_anim as m

OUT = R / "drache_an" / "entrega_marco"


def apng(frames, ruta):
    frames[0].save(ruta, format="PNG", save_all=True, append_images=frames[1:], duration=m.TICK, loop=0, disposal=0, blend=0)


def gif_transparente(frames, ruta):
    """Paleta común de 255 colores más el transparente (índice 0). El GIF no admite medias transparencias: se cortan al 50 %."""
    arrs = [np.asarray(f) for f in frames]
    pix = np.concatenate([a[a[..., 3] >= 128][:, :3] for a in arrs])
    base = Image.fromarray(pix[None], "RGB").quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    colores = base.getpalette()[:765]
    paleta = Image.new("P", (1, 1)); paleta.putpalette(colores)
    salida = []
    for a in arrs:
        idx = np.asarray(Image.fromarray(a[..., :3]).quantize(palette=paleta, dither=Image.Dither.NONE)).astype(int) + 1
        idx[a[..., 3] < 128] = 0
        p = Image.fromarray(np.minimum(idx, 255).astype(np.uint8), "P"); p.putpalette([255, 0, 255] + colores)
        salida.append(p)
    salida[0].save(ruta, save_all=True, append_images=salida[1:], duration=m.TICK, loop=0, transparency=0, disposal=2, optimize=False)


def leer(ruta):
    """Fotogramas de una animación repetidos según su duración (uno por tick)."""
    g = Image.open(ruta); out = []
    for i in range(g.n_frames):
        g.seek(i); g.load()
        out += [np.asarray(g.convert("RGBA"))] * round(g.info["duration"] / m.TICK)
    return out


def main():
    OUT.mkdir(exist_ok=True)
    E, ctx = m.cargar_efectos(), m.contextos()
    m.ajustar(m.DURACIONES)
    dr = m.cuadros_drache()
    base, figura = zip(*[m.capas(t, "A", ctx["A"], dr, E, "noche") for t in range(m.N)])
    completa = []
    for b, f in zip(base, figura):
        c = b.copy(); c.alpha_composite(f); completa.append(c.convert("RGB"))
    base = [b.convert("RGB") for b in base]

    apng(completa, OUT / "drache_marco_x4.png")
    apng(list(figura), OUT / "animacion_sola_x4.png")
    apng(base, OUT / "marco_y_fondo_x4.png")
    m.guardar(completa, OUT / "drache_marco_x4.gif")
    m.guardar(base, OUT / "marco_y_fondo_x4.gif")
    gif_transparente(figura, OUT / "animacion_sola_x4.gif")
    m.guardar([c.resize((126, 126), Image.BOX) for c in completa], OUT / "drache_marco_126.gif")

    momentos = [20, m.GOLPE, m.GOLPE + 3, m.GOLPE + 7, m.SUBE, m.SUBE + 4, m.SUBE + 9, 5]
    hoja = Image.new("RGB", (504 * 4, 504 * 2))
    for i, t in enumerate(momentos):
        hoja.paste(completa[t], ((i % 4) * 504, (i // 4) * 504))
    hoja.save(OUT / "momentos_x4.png")

    with zipfile.ZipFile(OUT / "drache_marco_entrega.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for r in sorted(OUT.glob("*")):
            if r.suffix in (".png", ".gif"):
                z.write(r, r.name)

    # comprobaciones: los APNG conservan cada píxel y las dos capas reconstruyen la completa
    for nombre, frames in (("drache_marco_x4.png", completa), ("animacion_sola_x4.png", figura), ("marco_y_fondo_x4.png", base)):
        leidos = leer(OUT / nombre)
        assert len(leidos) == m.N
        malos = 0
        for a, f in zip(leidos, frames):
            o = np.asarray(f.convert("RGBA"))
            visible = o[..., 3] > 0
            malos += int((a[..., 3] != o[..., 3]).sum() + (a[visible] != o[visible]).any(-1).sum())
        print(nombre, "píxeles distintos al releer:", malos)
    fs, bs = leer(OUT / "animacion_sola_x4.png"), leer(OUT / "marco_y_fondo_x4.png")
    peor = 0
    for b, f, c in zip(bs, fs, completa):
        x = Image.fromarray(b); x.alpha_composite(Image.fromarray(f))
        peor = max(peor, int(np.abs(np.asarray(x.convert("RGB")).astype(int) - np.asarray(c)).max()))
    print("diferencia máxima al superponer las dos capas:", peor)
    print(m.N, "ticks de", m.TICK, "ms =", m.N * m.TICK / 1000, "s | colores en un cuadro:", len(completa[20].getcolors(10 ** 6)))
    for r in sorted(OUT.glob("*")):
        extra = ""
        if r.suffix != ".zip":
            im = Image.open(r); extra = f"{im.size} {getattr(im, 'n_frames', 1)} fotogramas"
        print(f"  {r.name}: {r.stat().st_size / 1024:.0f} KB {extra}")


if __name__ == "__main__":
    main()
