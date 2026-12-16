"""Entrega de la victoria de Aswang navideña: GIF completo (126 y 504 px) y las dos capas por separado, con verificación de que coinciden.

Salida en aswang_navidad/entrega/:
  aswang_navidad_126.gif, aswang_navidad_x4.gif     animación completa
  momentos.png, bucle_completo.png                  referencia (12 momentos y los 24 pasos)
  separado/marco_y_fondo_*.gif                      capa de abajo: cielo, nieve del fondo y marco (animada: estrellas, copos y bombillas)
  separado/animacion_sola_*.gif                     capa de arriba: Aswang, nieve de delante y destellos (transparente, sin semitransparencias)
"""
from pathlib import Path

import numpy as np
from PIL import Image

import animacion_navidad as an

HERE = Path(__file__).parent
OUT = HERE / "entrega"
SEP = OUT / "separado"
TICK = an.TICK


def a4(im):
    return im.resize((504, 504), Image.NEAREST)


def gif_transparente(capas, ruta):
    """GIF con paleta propia por fotograma; el índice 0 de cada paleta es el transparente."""
    k = lambda a: a[..., 0].astype(np.uint32) << 16 | a[..., 1].astype(np.uint32) << 8 | a[..., 2]
    ps, maximo = [], 0
    for c in capas:
        a = np.asarray(c)
        assert set(np.unique(a[..., 3]).tolist()) <= {0, 255}, "la capa de arriba tiene semitransparencias"
        op = a[..., 3] > 0
        cols = np.unique(k(a)[op]); maximo = max(maximo, len(cols))
        assert len(cols) <= 255, len(cols)
        pal = np.zeros(768, np.uint8); pal[0:3] = (255, 0, 255)
        pal[3:3 + len(cols) * 3:3], pal[4:4 + len(cols) * 3:3], pal[5:5 + len(cols) * 3:3] = cols >> 16, cols >> 8 & 255, cols & 255
        idx = (np.searchsorted(cols, k(a)) + 1).astype(np.uint8); idx[~op] = 0
        p = Image.fromarray(idx, "P"); p.putpalette(pal.tolist()); p.info["transparency"] = 0
        ps.append(p)
    ps[0].save(ruta, save_all=True, append_images=ps[1:], duration=TICK, loop=0, transparency=0, disposal=2, optimize=False)
    return maximo


def leer(ruta, rgba=False):
    """Fotogramas del GIF expandidos por duración (Pillow junta los fotogramas idénticos seguidos)."""
    g = Image.open(ruta); out = []
    for i in range(g.n_frames):
        g.seek(i); out += [np.asarray(g.convert("RGBA" if rgba else "RGB")).astype(int)] * round(g.info["duration"] / TICK)
    return out


def main():
    OUT.mkdir(exist_ok=True); SEP.mkdir(exist_ok=True)
    fin, inf, sup = an.render()
    n = len(fin)
    cols = max(len(np.unique(np.asarray(f).reshape(-1, 3), axis=0)) for f in fin)
    print(f"{n} pasos de {TICK} ms = {n * TICK / 1000:.2f} s; máximo de colores por fotograma: {cols}")
    ag1 = an.gif_local(fin, OUT / "aswang_navidad_126.gif", TICK)
    ag4 = an.gif_local([a4(f) for f in fin], OUT / "aswang_navidad_x4.gif", TICK)
    print("fotogramas agrupados a 256 colores: 126 ->", ag1, "| x4 ->", ag4)
    an.gif_local([f.convert("RGB") for f in inf], SEP / "marco_y_fondo_126.gif", TICK)
    an.gif_local([a4(f.convert("RGB")) for f in inf], SEP / "marco_y_fondo_x4.gif", TICK)
    m1 = gif_transparente(sup, SEP / "animacion_sola_126.gif")
    m4 = gif_transparente([a4(s) for s in sup], SEP / "animacion_sola_x4.gif")
    print("colores máximos por fotograma en la capa de arriba:", m1, m4)

    # ------------------------------------------------------------ verificación
    d = lambda x, y: int((np.abs(x - y).sum(-1) > 0).sum())
    E = [np.asarray(f).astype(int) for f in fin]
    E4 = [np.asarray(a4(f)).astype(int) for f in fin]
    g126, g4 = leer(OUT / "aswang_navidad_126.gif"), leer(OUT / "aswang_navidad_x4.gif")
    assert len(g126) == n and len(g4) == n, (len(g126), len(g4))
    print("aswang_navidad_126.gif vs exacto, pasos con diferencia:", [t for t in range(n) if d(E[t], g126[t])])
    print("aswang_navidad_x4.gif vs exacto, pasos con diferencia:", [t for t in range(n) if d(E4[t], g4[t])])
    for tam, sufijo, ref in ((126, "126", E), (504, "x4", E4)):
        base, capa = leer(SEP / f"marco_y_fondo_{sufijo}.gif", rgba=True), leer(SEP / f"animacion_sola_{sufijo}.gif", rgba=True)
        dif = []
        for t in range(n):
            c = Image.fromarray(base[t].astype(np.uint8), "RGBA"); c.alpha_composite(Image.fromarray(capa[t].astype(np.uint8), "RGBA"))
            x = d(np.asarray(c.convert("RGB")).astype(int), ref[t])
            if x: dif.append((t, x))
        print(f"marco_y_fondo + animacion_sola ({sufijo}) vs completo, pasos con diferencia:", dif)
    ds = [d(E[t], E[(t + 1) % n]) for t in range(n)]
    print(f"cambio entre pasos (px de 15876): cierre {n - 1}->0 =", ds[-1], "; mediana", int(np.median(ds)), "; mayores", sorted(((v, t) for t, v in enumerate(ds)), reverse=True)[:4])

    an.momentos(fin, [0, 2, 5, 8, 11, 14, 17, 20, 21, 22, 23, 1], OUT / "momentos.png")
    an.momentos(fin, list(range(n)), OUT / "bucle_completo.png", cols=6, lado=200)
    for r in sorted(list(OUT.iterdir()) + list(SEP.iterdir())):
        if r.is_file(): print(f"  {r.relative_to(OUT)}: {Image.open(r).size}, {r.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
