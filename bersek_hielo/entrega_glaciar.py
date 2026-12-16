"""Entrega de la victoria de Bersek Glaciar, con verificación doble del recoloreado.

Verificación 1 (sprites): cada celda de idle y victoria comparada con su original, píxel a píxel (glaciar.verificar):
  ningún píxel conserva su color original (salvo el contorno negro), todos tienen exactamente el color que les toca y no cambia la transparencia.
Verificación 2 (archivos guardados): se vuelven a leer los GIF desde el disco y, en cada paso,
  a) en cada píxel donde está Bersek (y no lo tapa un copo de delante) el color es el Glaciar que le corresponde;
  b) no aparece en ningún sitio del fotograma ningún color propio del Bersek original (rojos, naranjas, verde de las chispas, piel cálida);
  c) los GIF coinciden píxel por píxel con los fotogramas calculados, y las dos capas superpuestas dan el GIF completo.

Salida en bersek_hielo/entrega/:
  bersek_glaciar_126.gif, bersek_glaciar_x4.gif     animación completa
  momentos.png, bucle_completo.png                  referencia
  verificacion_fotogramas.png                       cada fotograma original junto a su versión Glaciar y el mapa de píxeles sin repintar
  separado/marco_y_fondo_*.gif                      capa de abajo
  separado/animacion_sola_*.gif                     capa de arriba (Bersek y nieve de delante, fondo transparente)
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import animacion_glaciar as ag
import glaciar as gl

HERE = Path(__file__).parent
OUT = HERE / "entrega"
SEP = OUT / "separado"
TICK, N = ag.TICK, ag.N
FUENTE = "/usr/share/fonts/google-noto-vf/NotoSans[wght].ttf"
ORIGINALES = set(gl.GLACIAR) - set(gl.GLACIAR.values()) - {gl.CONTORNO}


def a4(im):
    return im.resize((504, 504), Image.NEAREST)


def gif_transparente(capas, ruta):
    k = lambda a: a[..., 0].astype(np.uint32) << 16 | a[..., 1].astype(np.uint32) << 8 | a[..., 2]
    ps = []
    for c in capas:
        a = np.asarray(c)
        assert set(np.unique(a[..., 3]).tolist()) <= {0, 255}
        op = a[..., 3] > 0
        cols = np.unique(k(a)[op]); assert len(cols) <= 255
        pal = np.zeros(768, np.uint8); pal[0:3] = (255, 0, 255)
        pal[3:3 + len(cols) * 3:3], pal[4:4 + len(cols) * 3:3], pal[5:5 + len(cols) * 3:3] = cols >> 16, cols >> 8 & 255, cols & 255
        idx = (np.searchsorted(cols, k(a)) + 1).astype(np.uint8); idx[~op] = 0
        p = Image.fromarray(idx, "P"); p.putpalette(pal.tolist()); ps.append(p)
    ps[0].save(ruta, save_all=True, append_images=ps[1:], duration=TICK, loop=0, transparency=0, disposal=2, optimize=False)


def leer(ruta, rgba=False):
    g = Image.open(ruta); out = []
    for i in range(g.n_frames):
        g.seek(i); out += [np.asarray(g.convert("RGBA" if rgba else "RGB")).astype(int)] * round(g.info["duration"] / TICK)
    return out


def esperado_bersek(t, escala):
    """(máscara de los píxeles de Bersek, colores Glaciar que deben tener) en el paso t, a la escala del archivo."""
    S, O = ag.sprites()
    h, k = ag.GUION[t]
    g = np.asarray(ag.colocar(S[h][k])); o = np.asarray(ag.colocar(O[h][k]))
    if escala > 1:
        g = np.asarray(a4(Image.fromarray(g, "RGBA"))); o = np.asarray(a4(Image.fromarray(o, "RGBA")))
    return g[..., 3] > 0, g[..., :3].astype(int), o[..., :3].astype(int)


def hoja_verificacion(io, ig, vo, vg, ruta):
    F = ImageFont.truetype(FUENTE, 14)
    filas = [("idle", k, o, n) for k, (o, n) in enumerate(zip(io, ig))] + [("victoria", k, o, n) for k, (o, n) in enumerate(zip(vo, vg))]
    z = 5; cw, ch = 71 * z, 43 * z
    s = Image.new("RGB", (3 * (cw + 10) + 120, len(filas) * (ch + 8) + 30), (26, 28, 36)); d = ImageDraw.Draw(s); d.font = F
    for c, txt in enumerate(("original", "Glaciar", "píxeles sin repintar (en rojo; contorno en gris)")):
        d.text((120 + c * (cw + 10), 6), txt, fill=(255, 230, 120))
    for r, (nom, k, o, n) in enumerate(filas):
        y = 30 + r * (ch + 8); d.text((6, y + ch // 2 - 8), f"{nom} {k}", fill=(220, 220, 230))
        a, b = np.asarray(o).astype(int), np.asarray(n).astype(int)
        op = a[..., 3] > 0; cont = op & (a[..., :3] == 0).all(-1); sin = op & ~cont & (a[..., :3] == b[..., :3]).all(-1)
        mapa = np.zeros(a.shape, np.uint8); mapa[op & ~cont] = (70, 90, 120, 255); mapa[cont] = (30, 30, 30, 255); mapa[sin] = (255, 0, 0, 255)
        for ci, im in enumerate((o, n, Image.fromarray(mapa, "RGBA"))):
            caja = Image.new("RGBA", (cw, ch), (48, 50, 62, 255)); big = im.resize((im.width * z, im.height * z), Image.NEAREST)
            caja.alpha_composite(big, (cw - big.width, ch - big.height)); s.paste(caja.convert("RGB"), (120 + ci * (cw + 10), y))
        d.text((120 + 2 * (cw + 10) + 6, y + 4), f"{int(sin.sum())} sin repintar", fill=(255, 255, 255))
    s.save(ruta)


def main():
    OUT.mkdir(exist_ok=True); SEP.mkdir(exist_ok=True)
    # ------------------------------------------------ verificación 1: sprites
    io, ig, vo, vg = gl.cargar()
    total = 0
    for nombre, o, n in (("idle", io, ig), ("victoria", vo, vg)):
        p, r = gl.verificar(o, n, nombre=nombre)
        total += sum(y for _, _, y in r)
        print(f"[1] {nombre}: {len(o)} fotogramas, {sum(y for _, _, y in r)} píxeles repintados; problemas: {p if p else 'ninguno'}")
        assert not p
    hoja_verificacion(io, ig, vo, vg, OUT / "verificacion_fotogramas.png")

    # ------------------------------------------------ archivos
    fin, inf, sup, solo = ag.render()
    ag1 = ag.gif_local(fin, OUT / "bersek_glaciar_126.gif", TICK)
    ag4 = ag.gif_local([a4(f) for f in fin], OUT / "bersek_glaciar_x4.gif", TICK)
    ag.gif_local([f.convert("RGB") for f in inf], SEP / "marco_y_fondo_126.gif", TICK)
    ag.gif_local([a4(f.convert("RGB")) for f in inf], SEP / "marco_y_fondo_x4.gif", TICK)
    gif_transparente(sup, SEP / "animacion_sola_126.gif")
    gif_transparente([a4(s) for s in sup], SEP / "animacion_sola_x4.gif")
    print(f"{N} pasos de {TICK} ms = {N * TICK / 1000:.2f} s; colores máx {max(len(np.unique(np.asarray(f).reshape(-1, 3), axis=0)) for f in fin)}; agrupados 126/x4: {ag1}/{ag4}")

    # ------------------------------------------------ verificación 2: releyendo los archivos guardados
    d = lambda x, y: int((np.abs(x - y).sum(-1) > 0).sum())
    for archivo, escala, ref in (("bersek_glaciar_126.gif", 1, [np.asarray(f).astype(int) for f in fin]),
                                 ("bersek_glaciar_x4.gif", 4, [np.asarray(a4(f)).astype(int) for f in fin])):
        g = leer(OUT / archivo); assert len(g) == N
        dif = [t for t in range(N) if d(g[t], ref[t])]
        delante = [np.asarray(a4(s) if escala > 1 else s)[..., 3] > 0 for s in sup]
        mal_color, restos, revisados = [], [], 0
        for t in range(N):
            m, col, orig = esperado_bersek(t, escala)
            copo = delante[t] & ~m      # (los copos de delante están en `sup` pero no en la máscara de Bersek)
            tapado = np.zeros_like(m)
            capa_nieve = np.asarray(a4(ag.nieve(t, ag.CERCA, (244, 248, 255))) if escala > 1 else ag.nieve(t, ag.CERCA, (244, 248, 255)))[..., 3] > 0
            libre = m & ~capa_nieve
            revisados += int(libre.sum())
            x = int((g[t][libre] != col[libre]).any(-1).sum())
            if x: mal_color.append((t, x))
            cols = {tuple(c) for c in g[t].reshape(-1, 3).tolist()}
            r = cols & ORIGINALES
            if r: restos.append((t, sorted(r)))
        print(f"[2] {archivo}: igual al calculado en todos los pasos: {not dif} {dif if dif else ''}; "
              f"{revisados} píxeles de Bersek revisados, con color equivocado: {mal_color if mal_color else 'ninguno'}; "
              f"pasos con algún color del Bersek original: {restos if restos else 'ninguno'}")
        assert not dif and not mal_color and not restos
    for suf, ref in (("126", [np.asarray(f).astype(int) for f in fin]), ("x4", [np.asarray(a4(f)).astype(int) for f in fin])):
        base, capa = leer(SEP / f"marco_y_fondo_{suf}.gif", rgba=True), leer(SEP / f"animacion_sola_{suf}.gif", rgba=True)
        dif = []
        for t in range(N):
            c = Image.fromarray(base[t].astype(np.uint8), "RGBA"); c.alpha_composite(Image.fromarray(capa[t].astype(np.uint8), "RGBA"))
            x = d(np.asarray(c.convert("RGB")).astype(int), ref[t])
            if x: dif.append((t, x))
        cols_capa = {tuple(c) for t in range(N) for c in capa[t][capa[t][..., 3] > 0][:, :3].tolist()}
        print(f"[2] capas {suf}: marco_y_fondo + animacion_sola = completo: {not dif} {dif if dif else ''}; colores del original en la capa de arriba: {sorted(cols_capa & ORIGINALES) or 'ninguno'}")
        assert not dif and not (cols_capa & ORIGINALES)

    E = [np.asarray(f).astype(int) for f in fin]
    ds = [d(E[t], E[(t + 1) % N]) for t in range(N)]
    print(f"cambio entre pasos (px de 15876): cierre {N - 1}->0 = {ds[-1]}; mediana {int(np.median(ds))}; mayores {sorted(((v, t) for t, v in enumerate(ds)), reverse=True)[:4]}")
    ag.momentos(fin, [0, 4, 8, 9, 10, 11, 12, 13, 18, 27, 29, 31], OUT / "momentos.png")
    ag.momentos(fin, list(range(N)), OUT / "bucle_completo.png", cols=8, lado=200)
    for r in sorted(list(OUT.iterdir()) + list(SEP.iterdir())):
        if r.is_file(): print(f"  {r.relative_to(OUT)}: {Image.open(r).size}, {r.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
