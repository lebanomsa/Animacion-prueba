"""Entrega de Bersek Glaciar 2x (con vapor y rayos), con verificación doble del recoloreado.

Salida en bersek_hielo/entrega_2x/ (la versión a 1x sigue en entrega/):
  bersek_glaciar_2x_126.gif, bersek_glaciar_2x_x4.gif   animación completa
  momentos.png, bucle_completo.png                      referencia
  separado/marco_y_fondo_*.gif                          capa de abajo
  separado/animacion_sola_*.gif                         capa de arriba (Bersek, vapor, rayos y nieve de delante, fondo transparente)

Verificación 1 (sprites, antes de dibujar nada): los 18 fotogramas de idle y victoria comparados con sus originales, píxel a píxel.
Verificación 2 (archivos guardados, releyéndolos del disco), en cada uno de los 40 pasos:
  a) cada píxel de Bersek que no tapan los efectos ni los copos de delante tiene el color Glaciar que le toca, calculado de forma independiente
     desde el sprite ORIGINAL (color original -> paleta Glaciar, contorno negro) y no desde el sprite ya recoloreado;
  b) en ningún sitio del fotograma aparece ningún color del Bersek original;
  c) el vapor y los rayos usan solo los blancos y azules permitidos;
  d) los GIF coinciden con los fotogramas calculados y las dos capas superpuestas dan el GIF completo.
Y se comprueba que el verificador detecta errores sembrados a propósito.
"""
from pathlib import Path

import numpy as np
from PIL import Image

import animacion_glaciar2 as a2
import glaciar as gl
from animacion_navidad import gif_local, momentos
from entrega_glaciar import a4, gif_transparente, leer, hoja_verificacion

HERE = Path(__file__).parent
OUT = HERE / "entrega_2x"
SEP = OUT / "separado"
TICK, N = a2.TICK, a2.N
ORIGINALES = set(gl.GLACIAR) - set(gl.GLACIAR.values()) - {gl.CONTORNO}


def esperado_independiente(orig, escala):
    """Colores que debe tener Bersek en este paso, calculados desde el sprite original: (máscara, color RGB) en la rejilla de 126 (o x4)."""
    a = np.asarray(orig)
    rgb = np.zeros(a.shape[:2] + (3,), np.int32); op = a[..., 3] > 0
    for y, x in zip(*np.where(op)):
        c = tuple(int(v) for v in a[y, x, :3])
        rgb[y, x] = c if c == gl.CONTORNO else gl.GLACIAR[c]
    im = Image.fromarray(np.dstack([rgb.astype(np.uint8), np.where(op, 255, 0).astype(np.uint8)]), "RGBA")
    capa = a2.capa_bersek(im)                               # misma colocación y recorte que la animación
    if escala > 1: capa = a4(capa)
    c = np.asarray(capa)
    return c[..., 3] > 0, c[..., :3].astype(int)


def main():
    OUT.mkdir(exist_ok=True); SEP.mkdir(exist_ok=True)
    # ------------------------------------------------ verificación 1
    io, ig, vo, vg = gl.cargar()
    for nombre, o, n in (("idle", io, ig), ("victoria", vo, vg)):
        p, r = gl.verificar(o, n, nombre=nombre)
        print(f"[1] {nombre}: {len(o)} fotogramas, {sum(y for _, _, y in r)} píxeles repintados; problemas: {p if p else 'ninguno'}")
        assert not p
    hoja_verificacion(io, ig, vo, vg, OUT / "verificacion_fotogramas.png")

    # ------------------------------------------------ archivos
    r = a2.render()
    fin, inf, sup = r["fin"], r["inf"], r["sup"]
    cols = max(len(np.unique(np.asarray(f).reshape(-1, 3), axis=0)) for f in fin)
    ag1 = gif_local(fin, OUT / "bersek_glaciar_2x_126.gif", TICK)
    ag4 = gif_local([a4(f) for f in fin], OUT / "bersek_glaciar_2x_x4.gif", TICK)
    gif_local([f.convert("RGB") for f in inf], SEP / "marco_y_fondo_126.gif", TICK)
    gif_local([a4(f.convert("RGB")) for f in inf], SEP / "marco_y_fondo_x4.gif", TICK)
    gif_transparente(sup, SEP / "animacion_sola_126.gif")
    gif_transparente([a4(s) for s in sup], SEP / "animacion_sola_x4.gif")
    print(f"{N} pasos de {TICK} ms = {N * TICK / 1000:.2f} s; colores máx {cols}; agrupados 126/x4: {ag1}/{ag4}")

    # ------------------------------------------------ verificación 2
    S, O = a2.sprites()
    d = lambda x, y: int((np.abs(x - y).sum(-1) > 0).sum())
    permitidos = a2.PERMITIDOS_EFECTOS
    for archivo, esc in (("bersek_glaciar_2x_126.gif", 1), ("bersek_glaciar_2x_x4.gif", 4)):
        g = leer(OUT / archivo); assert len(g) == N
        ref = [np.asarray(a4(f) if esc > 1 else f).astype(int) for f in fin]
        dif = [t for t in range(N) if d(g[t], ref[t])]
        mal, restos, revisados = [], [], 0
        for t, (h, k) in enumerate(a2.GUION):
            m, col = esperado_independiente(O[h][k], esc)
            ef = np.asarray(a4(r["efectos"][t]) if esc > 1 else r["efectos"][t])[..., 3] > 0
            nv = np.asarray(a4(r["cerca"][t]) if esc > 1 else r["cerca"][t])[..., 3] > 0
            libre = m & ~ef & ~nv
            revisados += int(libre.sum())
            x = int((g[t][libre] != col[libre]).any(-1).sum())
            if x: mal.append((t, x))
            usados = {tuple(c) for c in g[t].reshape(-1, 3).tolist()}
            if usados & ORIGINALES: restos.append((t, sorted(usados & ORIGINALES)))
        print(f"[2] {archivo}: igual al calculado: {not dif}; {revisados} píxeles de Bersek revisados contra el sprite original, con color equivocado: {mal if mal else 'ninguno'}; "
              f"pasos con colores del Bersek original: {restos if restos else 'ninguno'}")
        assert not dif and not mal and not restos
    # colores de los efectos
    ef_cols = {tuple(c) for e in r["efectos"] for c in np.asarray(e)[np.asarray(e)[..., 3] > 0][:, :3].tolist()}
    print(f"[2] colores de vapor y rayos: {sorted(ef_cols)}; fuera de lo permitido: {sorted(ef_cols - permitidos) or 'ninguno'}")
    assert not (ef_cols - permitidos)
    # capas superpuestas
    for suf, esc in (("126", 1), ("x4", 4)):
        base, capa = leer(SEP / f"marco_y_fondo_{suf}.gif", rgba=True), leer(SEP / f"animacion_sola_{suf}.gif", rgba=True)
        ref = [np.asarray(a4(f) if esc > 1 else f).astype(int) for f in fin]
        dif = []
        for t in range(N):
            c = Image.fromarray(base[t].astype(np.uint8), "RGBA"); c.alpha_composite(Image.fromarray(capa[t].astype(np.uint8), "RGBA"))
            x = d(np.asarray(c.convert("RGB")).astype(int), ref[t])
            if x: dif.append((t, x))
        cc = {tuple(c) for t in range(N) for c in capa[t][capa[t][..., 3] > 0][:, :3].tolist()}
        print(f"[2] capas {suf}: marco_y_fondo + animacion_sola = completo: {not dif} {dif if dif else ''}; colores del original en la capa de arriba: {sorted(cc & ORIGINALES) or 'ninguno'}")
        assert not dif and not (cc & ORIGINALES)

    # ------------------------------------------------ el verificador detecta errores sembrados
    g = leer(OUT / "bersek_glaciar_2x_126.gif")
    t = 12; h, k = a2.GUION[t]
    m, col = esperado_independiente(O[h][k], 1)
    f = g[t].copy(); ys, xs = np.where(m)
    f[ys[10], xs[10]] = (255, 0, 0); f[ys[20], xs[20]] = (10, 10, 10)
    ef = np.asarray(r["efectos"][t])[..., 3] > 0; nv = np.asarray(r["cerca"][t])[..., 3] > 0
    libre = m & ~ef & ~nv
    print("[prueba del verificador] errores sembrados detectados:", int((f[libre] != col[libre]).any(-1).sum()), "de 2; color original detectado:",
          bool({tuple(c) for c in f.reshape(-1, 3).tolist()} & ORIGINALES))

    E = [np.asarray(x).astype(int) for x in fin]
    ds = [d(E[i], E[(i + 1) % N]) for i in range(N)]
    print(f"cambio entre pasos (px de 15876): cierre {N - 1}->0 = {ds[-1]}; mediana {int(np.median(ds))}; mayores {sorted(((v, i) for i, v in enumerate(ds)), reverse=True)[:4]}")
    momentos(fin, [0, 8, 12, 14, 17, 21, 25, 31, 33, 35, 37, 39], OUT / "momentos.png")
    momentos(fin, list(range(N)), OUT / "bucle_completo.png", cols=8, lado=200)
    for p in sorted(list(OUT.iterdir()) + list(SEP.iterdir())):
        if p.is_file(): print(f"  {p.relative_to(OUT)}: {Image.open(p).size}, {p.stat().st_size / 1024:.0f} KB")


if __name__ == "__main__":
    main()
