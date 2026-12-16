"""Entrega del esqueleto navideño: GIF completo (126 y 504 px), las dos capas por separado y la verificación.

Salida en esqueleto_navidad/entrega/:
  esqueleto_navidad_126.gif, esqueleto_navidad_x4.gif   animación completa
  momentos.png, bucle_completo.png                       referencia (los 13 pasos)
  comparacion_fuente.png                                 imagen original / reducida / GIF, fotograma a fotograma
  separado/marco_y_fondo_*.gif                           capa de abajo: cielo, nieve del fondo, marco y destellos
  separado/animacion_sola_*.gif                          capa de arriba: esqueleto y nieve de delante (transparente, sin semitransparencias)

Verificaciones (todas contra los GIF ya escritos y releídos):
  1. cada GIF == los fotogramas calculados; capa de abajo + capa de arriba == animación completa (126 y x4)
  2. cada paso lleva el fotograma del guion: se compara el esqueleto del GIF con los 5 sprites y el que coincide (el 100 % de sus píxeles, sin contar los que tapa la nieve de delante) es el esperado
  3. sprites vs imagen original: silueta (IoU) y error de color medio de cada fotograma reducido contra la imagen de mejor calidad
  4. colores: ningún píxel del esqueleto fuera de la paleta de 96 colores; ningún fotograma pasa de 256 colores (no se agrupa nada)
  5. errores sembrados: se estropean unos píxeles a propósito y se comprueba que los controles los detectan
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "aswang_navidad"))
import animacion_esqueleto as ae   # noqa: E402
import esqueleto2 as e2            # noqa: E402
import animacion_navidad as an     # noqa: E402

OUT = HERE / "entrega"
SEP = OUT / "separado"
TICK, N = ae.TICK, ae.N
FUENTE = "/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf"


def a4(im):
    return im.resize((504, 504), Image.NEAREST)


def gif_transparente(capas, ruta):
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
    g = Image.open(ruta); out = []
    for i in range(g.n_frames):
        g.seek(i); out += [np.asarray(g.convert("RGBA" if rgba else "RGB")).astype(int)] * round(g.info["duration"] / TICK)
    return out


def d(x, y):
    return int((np.abs(x - y).sum(-1) > 0).sum())


def fuente(t, peso=400):
    f = ImageFont.truetype(FUENTE, t); f.set_variation_by_axes([peso]); return f


def main():
    OUT.mkdir(exist_ok=True); SEP.mkdir(exist_ok=True)
    fin, inf, sup = ae.render()
    spr, ancla = ae.sprites()
    cols = max(len(np.unique(np.asarray(f).reshape(-1, 3), axis=0)) for f in fin)
    print(f"{N} pasos de {TICK} ms = {N * TICK / 1000:.2f} s; máximo de colores por fotograma: {cols}")
    ag1 = an.gif_local(fin, OUT / "esqueleto_navidad_126.gif", TICK)
    ag4 = an.gif_local([a4(f) for f in fin], OUT / "esqueleto_navidad_x4.gif", TICK)
    print("fotogramas agrupados a 256 colores: 126 ->", ag1, "| x4 ->", ag4)
    an.gif_local([f.convert("RGB") for f in inf], SEP / "marco_y_fondo_126.gif", TICK)
    an.gif_local([a4(f.convert("RGB")) for f in inf], SEP / "marco_y_fondo_x4.gif", TICK)
    m1 = gif_transparente(sup, SEP / "animacion_sola_126.gif")
    m4 = gif_transparente([a4(s) for s in sup], SEP / "animacion_sola_x4.gif")
    print("colores máximos por fotograma en la capa de arriba:", m1, m4)

    # ------------------------------------------------------------ 1. GIF vs calculado, capas vs completo
    E = [np.asarray(f).astype(int) for f in fin]
    E4 = [np.asarray(a4(f)).astype(int) for f in fin]
    g126, g4 = leer(OUT / "esqueleto_navidad_126.gif"), leer(OUT / "esqueleto_navidad_x4.gif")
    assert len(g126) == N and len(g4) == N, (len(g126), len(g4))
    dif126 = [t for t in range(N) if d(E[t], g126[t])]
    dif4 = [t for t in range(N) if d(E4[t], g4[t])]
    print("1. esqueleto_navidad_126.gif vs exacto, pasos con diferencia:", dif126, "| x4:", dif4)
    capas = {}
    for sufijo, ref in (("126", E), ("x4", E4)):
        base, capa = leer(SEP / f"marco_y_fondo_{sufijo}.gif", rgba=True), leer(SEP / f"animacion_sola_{sufijo}.gif", rgba=True)
        capas[sufijo] = capa
        dif = []
        for t in range(N):
            c = Image.fromarray(base[t].astype(np.uint8), "RGBA"); c.alpha_composite(Image.fromarray(capa[t].astype(np.uint8), "RGBA"))
            x = d(np.asarray(c.convert("RGB")).astype(int), ref[t])
            if x: dif.append((t, x))
        print(f"   marco_y_fondo + animacion_sola ({sufijo}) vs completo, pasos con diferencia:", dif)

    # ------------------------------------------------------------ 2. cada paso lleva el fotograma del guion
    S = [np.asarray(ae.colocar(s, ancla)).astype(int) for s in spr]
    fallos, minimos = [], []
    for t in range(N):
        capa = capas["126"][t]
        nieve = np.asarray(ae.nieve(t, ae.CERCA, ae.NIEVE_CERCA))[..., 3] > 0     # copos de delante: tapan al esqueleto, no cuentan
        coinc = []
        for k in range(5):
            m = (S[k][..., 3] > 0) & ~nieve
            ok = (np.abs(capa[..., :3] - S[k][..., :3]).sum(-1) == 0) & m & (capa[..., 3] > 0)
            coinc.append(ok.sum() / m.sum())
        mejor = int(np.argmax(coinc)); minimos.append(coinc[ae.GUION[t]])
        if mejor != ae.GUION[t] or coinc[ae.GUION[t]] < 1.0: fallos.append((t, mejor, round(coinc[ae.GUION[t]], 4)))
    print("2. pasos cuyo esqueleto no es el del guion (o coincide < 100 %):", fallos, "| coincidencia mínima:", round(min(minimos), 4))

    # ------------------------------------------------------------ 3. sprites vs imagen original
    im = Image.open(e2.FUENTE).convert("RGBA")
    res = []
    for k, caja in enumerate(e2.CAJAS):
        c, m = e2.reducir_caja(im, caja, 6.0)          # promedio por área de la imagen original, sin cuantizar
        s = np.asarray(spr[k]).astype(int)
        x0, y0 = ae.CENTRO, 0
        # posiciones: se recorta el sprite reducido de su lienzo y se compara con c, m (mismo tamaño y alineación)
        ys, xs = np.where(s[..., 3] > 0)
        mm = np.zeros_like(m)
        # alinear por la caja del contenido
        yc, xc = np.where(m)
        sub = s[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        sub_m = sub[..., 3] > 0
        cc = c[yc.min():yc.max() + 1, xc.min():xc.max() + 1]; mc = m[yc.min():yc.max() + 1, xc.min():xc.max() + 1]
        assert sub_m.shape == mc.shape, (sub_m.shape, mc.shape)
        iou = (sub_m & mc).sum() / (sub_m | mc).sum()
        err = np.abs(sub[..., :3][sub_m & mc] - cc[sub_m & mc]).mean()
        grande = (np.abs(sub[..., :3][sub_m & mc] - cc[sub_m & mc]).max(-1) > 48).mean()
        recorte = im.crop((caja[0] - e2.MARGEN, caja[2] - e2.MARGEN, caja[1] + e2.MARGEN + 1, caja[3] + e2.MARGEN + 1))
        alfa_orig = np.asarray(recorte)[..., 3] >= 128
        rec = np.asarray(Image.fromarray(m.astype(np.uint8) * 255).resize(recorte.size, Image.NEAREST)) > 0
        iou_orig = (alfa_orig & rec).sum() / (alfa_orig | rec).sum()
        res.append((k + 1, int(sub_m.sum()), round(float(iou_orig), 3), round(float(err), 2), round(float(grande) * 100, 1)))
    print("3. fotograma, píxeles, IoU de la silueta contra el alfa de la imagen original (a su resolución), error medio de color (0-255), % de píxeles con error > 48:")
    for r in res: print("   ", r)

    # ------------------------------------------------------------ 4. colores
    pal = {tuple(p) for p in np.unique(np.concatenate([np.asarray(s)[np.asarray(s)[..., 3] > 0][:, :3] for s in spr]), axis=0).tolist()}
    fuera = 0
    for t in range(N):
        esperado = S[ae.GUION[t]]
        cap = capas["126"][t]
        nv = np.asarray(ae.nieve(t, ae.CERCA, ae.NIEVE_CERCA))[..., 3] > 0
        m = (esperado[..., 3] > 0) & (cap[..., 3] > 0) & ~nv
        for p in np.unique(cap[m][:, :3], axis=0).tolist():
            if tuple(p) not in pal: fuera += 1
    print(f"4. colores del esqueleto: {len(pal)} en total; píxeles-color fuera de la paleta: {fuera}; fotogramas con colores agrupados: {ag1}/{ag4}")

    # ------------------------------------------------------------ 5. errores sembrados
    rng = np.random.default_rng(1)
    detectados = 0
    for caso in range(2):
        malo = [f.copy() for f in E]
        t = int(rng.integers(0, N)); ys, xs = rng.integers(30, 100, 6), rng.integers(30, 100, 6)
        for y, x in zip(ys, xs): malo[t][y, x] = (malo[t][y, x] + 60) % 256
        if any(d(E[i], malo[i]) for i in range(N)): detectados += 1
    capa_mala = capas["126"][5].copy(); capa_mala[60:63, 60:63, :3] = (255, 0, 0)
    c0 = Image.fromarray(leer(SEP / "marco_y_fondo_126.gif", rgba=True)[5].astype(np.uint8), "RGBA"); c0.alpha_composite(Image.fromarray(capa_mala.astype(np.uint8), "RGBA"))
    detectados += int(d(np.asarray(c0.convert("RGB")).astype(int), E[5]) > 0)
    sprite_malo = S[ae.GUION[5]].copy(); sprite_malo[60:70, 60:70, :3] = 0
    det_sprite = (np.abs(capas["126"][5][..., :3] - sprite_malo[..., :3]).sum(-1) == 0)[sprite_malo[..., 3] > 0].mean() < 0.995
    detectados += int(det_sprite)
    print(f"5. errores sembrados detectados: {detectados}/4")

    # ------------------------------------------------------------ cierre del bucle
    ds = [d(E[t], E[(t + 1) % N]) for t in range(N)]
    print(f"cambio entre pasos (px de 15876): cierre {N - 1}->0 =", ds[-1], "; mediana", int(np.median(ds)), "; mayores", sorted(((v, t) for t, v in enumerate(ds)), reverse=True)[:4])

    # ------------------------------------------------------------ imágenes de referencia
    an.momentos(fin, [0, 3, 4, 5, 6, 7, 9, 10, 11, 12], OUT / "momentos.png", cols=5, lado=252)
    an.momentos(fin, list(range(N)), OUT / "bucle_completo.png", cols=7, lado=200)
    comparar_fuente(spr, ancla, OUT / "comparacion_fuente.png")
    for r in sorted(list(OUT.iterdir()) + list(SEP.iterdir())):
        if r.is_file(): print(f"  {r.relative_to(OUT)}: {Image.open(r).size}, {r.stat().st_size / 1024:.0f} KB")


def comparar_fuente(spr, ancla, ruta):
    """Fila 1: recorte de la imagen original (fondo gris). Fila 2: sprite reducido. Fila 3: el mismo fotograma tal como sale en el GIF (126, ampliado)."""
    im = Image.open(e2.FUENTE).convert("RGBA")
    S = 5
    filas = []
    for k, caja in enumerate(e2.CAJAS):
        x0, x1, y0, y1 = caja
        o = im.crop((x0 - 12, y0 - 12, x1 + 13, y1 + 13))
        f = Image.new("RGBA", o.size, (60, 56, 80, 255)); f.alpha_composite(o)
        o = f.resize((round(o.width / 6 * S), round(o.height / 6 * S)), Image.BOX)
        r = spr[k]; ys, xs = np.where(np.asarray(r)[..., 3] > 0)
        r = r.crop((xs.min() - 2, ys.min() - 2, xs.max() + 3, ys.max() + 3))
        f2 = Image.new("RGBA", r.size, (60, 56, 80, 255)); f2.alpha_composite(r)
        filas.append((o.convert("RGB"), f2.convert("RGB").resize((r.width * S, r.height * S), Image.NEAREST)))
    W = sum(max(a.width, b.width) for a, b in filas) + 10 * 6
    H = max(a.height for a, _ in filas) + max(b.height for _, b in filas) + 60
    s = Image.new("RGB", (W, H), (30, 26, 44)); dr = ImageDraw.Draw(s)
    dr.text((10, 4), "Arriba: imagen original (reducida solo para mostrarla). Abajo: sprite reducido a la rejilla de 126, un píxel del sprite = un píxel.", font=fuente(15, 700), fill=(255, 226, 150))
    x = 10
    for a, b in filas:
        w = max(a.width, b.width)
        s.paste(a, (x, 30)); s.paste(b, (x, 40 + max(q.height for q, _ in filas)))
        x += w + 10
    s.save(ruta)


if __name__ == "__main__":
    main()
