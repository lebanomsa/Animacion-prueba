"""Marcos animados: 504x504, Drache grande (1,5x, como en su marco anterior) y el marco reaccionando al golpe.

Animación principal: reposo x2 + victoria. El golpe es el comienzo del cuadro 3 de la victoria (las manos tocan el suelo).
Uso: python drache_an/marcos_anim.py          (marco A con el fondo del templo y comparación del tiempo agachada; después de victoria.py)
     python drache_an/marcos_anim.py A B C    (los tres marcos sobre fondo liso)
"""
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from comun import R, celdas, hoja
import victoria as v
import bocetos as b
import fondo_templo
from reposo_detalles import scale2x

OUT = R / "drache_an" / "marcos"
WX, VW, FIN = 92, 320, 412                     # ventana
OX, SUELO, K = 38, 420, 1.5                    # celda de Drache: el suelo queda 8 px bajo la ventana para que las manos pisen el marco
TICK = 50
DURACIONES = [100] * 16 + [150, 150, 100, 100, 100, 100, 150, 400]            # agachada 0,4 s (la aprobada)


def ajustar(dur):
    """Fija los tiempos de la animación: N ticks en total, GOLPE (cuadro 3 de la victoria) y SUBE (cuadro 7)."""
    global DUR, N, GOLPE, SUBE
    DUR = dur
    N, GOLPE, SUBE = sum(dur) // TICK, sum(dur[:18]) // TICK, sum(dur[:22]) // TICK


ajustar(DURACIONES)
MANOS = (OX + 114 * K, OX + 180 * K)           # x de las manos apoyadas
SEMILLAS = [(int(x // 4), 104) for x in MANOS]


# ------------------------------------------------------------------ Drache
def grande(a):
    return Image.fromarray(scale2x(scale2x(a))).resize((int(256 * K), int(256 * K)), Image.NEAREST)


def lienzo_drache(a, manos=None):
    """(cuerpo en 504x504 cortado en el borde de la ventana, manos completas que van por encima del marco)."""
    cuerpo = Image.new("RGBA", (504, 504)); cuerpo.alpha_composite(grande(a), (OX, SUELO - int(256 * K)))
    c = np.array(cuerpo); c[FIN:] = 0
    capa = None
    if manos is not None:
        m = a.copy(); m[~manos] = 0
        capa = Image.new("RGBA", (504, 504)); capa.alpha_composite(grande(m), (OX, SUELO - int(256 * K)))
    return Image.fromarray(c), capa


def cuadros_drache():
    idle = celdas("drache_an/drache_an_idle_detalles.png")
    vic = celdas("drache_an/drache_an_victoria_final.png")
    lista = [lienzo_drache(a) for a in idle] * 2
    for i, a in enumerate(vic):
        m = v.dilatar(v.capa_manos(i)[..., 3] > 0) & (a[..., 3] > 0) if i in v.AGACHADA else None
        lista.append(lienzo_drache(a, m))
    por_tick = []
    for c, d in zip(lista, DUR):
        por_tick += [c] * (d // TICK)
    return por_tick


# ------------------------------------------------------------------ efectos de su hoja original, recoloreados
ORO_VIVO = [(196, 104, 8), (240, 160, 20), (255, 200, 50), (255, 230, 110), (255, 250, 210)]
ROJO_VIVO = [(150, 12, 8), (214, 30, 18), (255, 76, 36), (255, 150, 60), (255, 224, 130)]


def cargar_efectos():
    def ef(n):
        return hoja.efecto(n, minw=3)[0]
    esquirlas = ef("chispas")[13:]
    return dict(polvo=[b.rampa(s, b.ORO_FX) for s in ef("polvo_anillo")],
                oro=[b.rampa(s, ORO_VIVO) for s in esquirlas],
                rojo=[b.rampa(s, ROJO_VIVO) for s in esquirlas],
                pinchos=[b.rampa(s, b.ROJO_FX) for s in ef("pinchos")],
                pepitas=[s.resize((20, 20), Image.NEAREST) for s in (b.rampa(x, ORO_VIVO) for x in ef("pepitas")[1:])])


def pegar(c, img, x, y, alfa=1.0):
    """Pega `img` centrada en x con la base en y, recortando lo que se salga."""
    x0, y0 = int(round(x - img.width / 2)), int(round(y - img.height))
    if x0 >= 504 or y0 >= 504 or x0 + img.width <= 0 or y0 + img.height <= 0:
        return
    if alfa < 1:
        a = np.array(img); a[..., 3] = (a[..., 3] * alfa).astype(np.uint8); img = Image.fromarray(a)
    capa = Image.new("RGBA", (504, 504)); capa.paste(img, (x0, y0)); c.alpha_composite(capa)


def veces(img, k):
    return img.resize((img.width * k, img.height * k), Image.NEAREST)


def onda(c, E, tau):
    """Anillo de polvo dorado que se abre desde el punto del golpe (detrás de ella)."""
    seq = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12]
    if tau < len(seq):
        pegar(c, veces(E["polvo"][seq[tau]], 3), sum(MANOS) / 2, 418)


def esquirlas(c, E, tau):
    """Las esquirlas de roca de la hoja, en oro y rojo encendido, saltando desde las dos manos."""
    if tau >= 15:
        return
    rng = np.random.default_rng(11)
    for n in range(26):
        lado = -1 if n % 2 == 0 else 1
        x0 = MANOS[n % 2]; vx = lado * rng.uniform(3, 12); vy = -rng.uniform(5, 17)
        juego = E["rojo" if n % 3 == 0 else "oro"]; s = juego[int(rng.integers(len(juego)))]
        x = x0 + vx * tau; y = 404 + vy * tau + 0.75 * tau * tau
        if y < 420:
            pegar(c, s, x, y, 1.0 if tau < 10 else (15 - tau) / 5)


def pepitas(c, E, t):
    """Pepitas pequeñas que suben por detrás de ella cuando se levanta."""
    tau = (t - SUBE) % N
    if tau >= 22:
        return
    for k, (lado, vx, vy) in enumerate([(0, -6, -22), (0, -10, -17), (1, 6, -22), (1, 10, -17), (0, -3, -27), (1, 3, -27), (0, -8, -25), (1, 8, -25)]):
        u = tau - k % 4
        if u < 0:
            continue
        x = MANOS[lado] + vx * u; y = 340 + vy * u + 1.3 * u * u
        if y < 440:
            pegar(c, E["pepitas"][(u + 5 * k) % len(E["pepitas"])], x, y)


def fuegos(c, t):
    """Fuegos artificiales en píxeles: estallido radial con estela, rojo y oro."""
    d = ImageDraw.Draw(c)
    for x, y, retraso, radio, color in ((364, 164, 0, 56, "oro"), (136, 128, 3, 44, "rojo"), (372, 278, 6, 40, "rojo"), (128, 290, 9, 36, "oro")):
        u = (t - SUBE - retraso) % N
        if u >= 15:
            continue
        tonos = ORO_VIVO if color == "oro" else ROJO_VIVO
        r = radio * (1 - np.exp(-(u + 1) / 3.5))
        alfa = 255 if u < 9 else int(255 * (15 - u) / 7)
        for k in range(16):
            ang = 2 * np.pi * k / 16
            largo = 1.0 if k % 2 == 0 else .68
            for atras, tono in ((.36, 0), (.18, 1), (0, 4 if u < 5 else 3)):
                rr = r * largo * (1 - atras)
                px = int((x + rr * np.cos(ang)) // 4 * 4); py = int((y + rr * np.sin(ang) + .09 * u * u) // 4 * 4)
                d.rectangle((px, py, px + 3, py + 3), fill=(*tonos[tono], alfa))
        if u < 2:
            d.rectangle((x - 8, y - 8, x + 7, y + 7), fill=(255, 250, 220, 255))


# ------------------------------------------------------------------ luz que recorre el marco
def distancias(marco):
    from collections import deque
    op = marco[..., 3] > 0
    d = np.full((126, 126), 10 ** 6)
    cola = deque()
    for x, y in SEMILLAS:
        d[y, x] = 0; cola.append((x, y))
    while cola:
        x, y = cola.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < 126 and 0 <= ny < 126 and op[ny, nx] and d[ny, nx] > d[y, x] + 1:
                d[ny, nx] = d[y, x] + 1; cola.append((nx, ny))
    return d


APAGADO = np.array((.52, .47, .54))


def estado_luz(t, dist):
    """(radio alcanzado, intensidad 0..1, ticks desde el golpe). Sube en 0,6 s, aguanta y se apaga a comienzos del reposo."""
    tau = (t - GOLPE) % N
    lejos = dist[dist < 10 ** 6].max()
    radio = lejos * min(1.0, ((tau + 1) / 12) ** .85)
    k = 1.0 if tau < 19 else max(0.0, 1 - (tau - 19) / 10)
    return radio, k, tau


def iluminar(base, ctx, radio, k, tau, color=(255, 214, 80), mezcla=.4, apagado=APAGADO):
    """Dormido: el marco oscurecido. Desde las manos avanza la luz, que devuelve el color y enciende los relieves."""
    op = base[..., 3] > 0
    dist = ctx["dist"]
    lum = base[..., :3] @ [.299, .587, .114]
    relieve = op & (lum > ctx["umbral"])
    vivo = base[..., :3].astype(float)
    pulso = mezcla * (1 + .25 * np.sin(tau * 2 * np.pi / 8))
    vivo[relieve] = vivo[relieve] * (1 - pulso) + np.array(color) * pulso
    a = np.where((dist <= radio) & op, k, 0.0)[..., None]
    out = base.copy()
    out[..., :3] = np.where(op[..., None], base[..., :3] * apagado * (1 - a) + vivo * a, base[..., :3]).clip(0, 255).astype(np.uint8)
    if radio < dist[dist < 10 ** 6].max() and k > 0:                                  # frente de la luz
        frente = op & (dist <= radio) & (dist > radio - 4)
        out[..., :3][frente & relieve] = (255, 246, 196)
        out[..., :3][frente & ~relieve] = (out[..., :3][frente & ~relieve] * .5 + np.array((255, 186, 70)) * .5).astype(np.uint8)
    return out


# ------------------------------------------------------------------ los tres marcos
def marco_a():
    m = b.base_marco(b.LACA, b.LACA)
    lum = m[..., :3] @ [.299, .587, .114]
    borde = (m[..., 3] > 0) & (lum > 66)
    m[..., :3][borde] = np.array([b.ORO[2][1], b.ORO[3][1], b.ORO[4][1]])[np.clip(((lum[borde] - 66) / 22).astype(int), 0, 2)]
    for y in range(34, 100, 13):
        for x in (8, 116):
            b.disco(m, x, y, 2.6, b.COL["O"]); b.disco(m, x, y, 1.8, b.COL["G"]); m[y - 1, x - 1] = (*b.COL["Y"], 255)
    b.arte(m, b.NUDO, 57, 3)
    return m


def farol(m, x, y, giro, encendido):
    """Farol colgado en (x, y) que se balancea: cada fila se desplaza en proporción a su distancia del gancho."""
    if encendido > .05:
        yy, xx = np.mgrid[0:126, 0:126]
        d = np.hypot(xx - (x + 5 + giro * .6), yy - (y + 7))
        halo = np.where(m[..., 3] > 0, np.clip((13 - d) / 8, 0, 1) * .6 * encendido, 0)[..., None]
        m[..., :3] = (m[..., :3] * (1 - halo) + np.array((255, 170, 50)) * halo).astype(np.uint8)
    for j, fila in enumerate(b.FAROL):
        dx = int(round(giro * j / 15))
        if encendido > .5:
            fila = fila.replace("R", "L").replace("M", "R")
        b.arte(m, [fila], x + dx, y + j)


def cuadro_a(t, ctx):
    radio, k, tau = estado_luz(t, ctx["dist"])
    m = iluminar(ctx["base"], ctx, radio, k, tau, (255, 208, 56), .52)
    giro = 7 * np.exp(-tau / 16) * np.sin(tau * 2 * np.pi / 11) + 0.8 * np.sin(2 * np.pi * t / N * 2)
    llega = k if ctx["dist"][24, 22] <= radio or ctx["dist"][40, 19] <= radio else 0
    farol(m, 19, 17, giro, llega); farol(m, 96, 17, giro * .9, llega)
    nudo = b.NUDO
    if 11 <= tau < 22 and tau % 4 < 2:                                              # las dos luces se juntan arriba: el nudo destella
        nudo = [f.replace("R", "W").replace("G", "Y") for f in b.NUDO]
    b.arte(m, nudo, 57, 3)
    if llega == 0:                                                                   # nudo apagado
        sel = np.zeros((126, 126), bool)
        for j, fila in enumerate(b.NUDO):
            sel[3 + j, 57:57 + len(fila)] = [ch != "." for ch in fila]
        m[..., :3][sel] = (m[..., :3][sel] * .6).astype(np.uint8)
    return m, None


def volumen(a):
    """Sombra y brillo en el oro del dragón para que no se vea plano."""
    op = a[..., 3] > 0
    oro = (a[..., :3] == b.COL["G"]).all(-1) & op
    linea = (a[..., :3] == b.COL["O"]).all(-1) & op
    def r(dy, dx):
        return np.roll(linea, (dy, dx), (0, 1))
    sombra = oro & (r(-1, 0) | r(-2, 0) | r(0, -1) | r(0, -2))
    brillo = oro & (r(1, 0) | r(0, 1)) & ~sombra
    a[sombra] = (184, 116, 12, 255); a[brillo] = (255, 214, 86, 255)
    return a


def marco_b():
    base = b.base_marco(b.NOCHE, b.NOCHE)
    con = base.copy(); b.dragon(con); volumen(con)
    cabeza = np.zeros((126, 126, 4), np.uint8); b.arte(cabeza, [f + f[:-1][::-1] for f in b.CABEZA], 49, 1)
    ojos = (cabeza[..., :3] == b.COL["E"]).all(-1) & (cabeza[..., 3] > 0)
    volumen(cabeza)
    cuerpo = (con != base).any(-1)
    return con, cuerpo, cabeza, ojos


def cuadro_b(t, ctx):
    radio, k, tau = estado_luz(t, ctx["dist"])
    dragon = ctx["cuerpo"]
    m = iluminar(ctx["base"], ctx, radio, k, tau, mezcla=.75)
    dormido = ctx["base"][..., :3] * np.array((.44, .38, .40))                       # dormido: bronce apagado
    a = np.where(ctx["dist"] <= radio, k, 0.0)[..., None]
    m[..., :3][dragon] = (dormido * (1 - a) + ctx["base"][..., :3] * a)[dragon].astype(np.uint8)
    lum = ctx["base"][..., :3] @ [.299, .587, .114]
    frente = dragon & (ctx["dist"] <= radio) & (ctx["dist"] > radio - 6) & (lum > 60) & (tau < 14)
    m[..., :3][frente] = (255, 248, 205)

    cabeza = ctx["cabeza"].copy()
    despierto = k > 0 and tau >= 6 and ctx["dist"][12, 40] <= radio
    brillo = k if despierto else 0
    op = cabeza[..., 3] > 0
    cabeza[..., :3][op] = (cabeza[..., :3][op] * (np.array((.44, .38, .40)) * (1 - brillo) + brillo)).clip(0, 255).astype(np.uint8)
    ojos = ctx["ojos"]
    if brillo <= .5:
        cabeza[ojos] = (34, 8, 4, 255)                                               # ojos cerrados
    else:
        cabeza[ojos] = (255, 255, 230, 255)
        for y, x in zip(*np.nonzero(ojos)):                                          # resplandor rojo alrededor de los ojos
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if not ojos[y + dy, x + dx]:
                    cabeza[y + dy, x + dx] = (255, 50, 20, 255)
    if despierto and tau < 22:                                                        # ruge: baja la mandíbula
        abre = [2, 4, 5, 5, 4, 5, 4, 2][min(7, (tau - 6) // 2)]
        mand = cabeza[17:23, 49:76].copy()
        cabeza[17:23 + abre, 49:76] = 0
        cabeza[17 + abre:23 + abre, 49:76] = mand
        cols = np.nonzero(cabeza[16, 49:76, 3])[0]
        cabeza[17:17 + abre, 49 + cols.min() + 3:49 + cols.max() - 2] = (96, 6, 10, 255)
    return m, cabeza


def marco_c():
    m = b.base_marco(b.TIERRA, b.TIERRA)
    rng = np.random.default_rng(7)
    vetas = np.zeros((126, 126), bool)
    for x0, y0 in ((55, 104), (71, 104), (30, 110), (96, 110), (9, 96), (116, 96), (9, 40), (116, 40)):
        x, y = x0, y0
        for _ in range(26):
            if 0 <= x < 126 and 0 <= y < 126 and m[y, x, 3]:
                m[y, x] = (176, 122, 30, 255); vetas[y, x] = True
            x += int(rng.integers(-1, 2)) + (-1 if x0 < 40 else 1 if x0 > 86 else 0) * int(rng.integers(0, 2))
            y += (-1 if y0 < 100 else 1) * int(rng.integers(0, 2))
    b.arte(m, ["..OOOO..", ".OLRRRO.", "OLRRRRMO", "OWRRRMMO", ".ORRMMO.", "..OOOO.."], 59, 1)
    return m, vetas


def cuadro_c(t, ctx):
    radio, k, tau = estado_luz(t, ctx["dist"])
    m = iluminar(ctx["base"], ctx, radio, k, tau, (214, 120, 34), .2, APAGADO * 1.3)  # la roca se calienta poco...
    vetas = ctx["vetas"]
    encendida = vetas & (ctx["dist"] <= radio)
    m[..., :3][encendida] = (m[..., :3][encendida] * (1 - k) + np.array((255, 236, 130)) * k).astype(np.uint8)   # ...y las vetas mucho
    gordas = np.zeros_like(vetas)
    gordas[:, 1:] |= encendida[:, :-1]
    gordas &= (m[..., 3] > 0) & ~vetas & (k > .5)
    m[..., :3][gordas] = (240, 150, 24)
    return m, None


# ------------------------------------------------------------------ composición
def sacudir(c, tau):
    sacudida = {0: 6, 1: -5, 2: 4, 3: -2, 4: 1}.get(tau, 0)
    if not sacudida:
        return c
    s = c.copy(); s.paste(c, (0, sacudida))
    return s


def capas(t, opcion, ctx, dr, E, fondo=None):
    """(marco y fondo, Drache con sus efectos sobre transparente). Superpuestas dan el cuadro completo."""
    tau = (t - GOLPE) % N
    c = Image.new("RGBA", (504, 504), (0, 0, 0, 255))
    destello = max(0, 3 - tau) / 3
    if fondo is None:
        liso = np.array((26, 22, 38)) + np.array((70, 40, 6)) * destello
        ImageDraw.Draw(c).rectangle((WX, WX, FIN - 1, FIN - 1), fill=tuple(int(x) for x in liso) + (255,))
    else:                                                                            # las antorchas se avivan con el golpe
        k = estado_luz(t, ctx["dist"])[1]
        aviva = min(1.0, (tau + 1) / 6) * k
        v_ = fondo_templo.ventana(int(t / N * 28) % 7, aviva, fondo == "noche")
        if destello:
            v_ = Image.blend(v_, Image.new("RGBA", v_.size, (255, 190, 80, 255)), .35 * destello)
        c.paste(v_, (WX, WX))
    detras = Image.new("RGBA", (504, 504))
    fuegos(detras, t)
    onda(detras, E, tau)
    pepitas(detras, E, t)
    if opcion == "C" and tau < len(E["pinchos"]):
        for x, espejo in ((116, True), (396, False)):
            s = E["pinchos"][tau]
            pegar(detras, veces(s.transpose(Image.FLIP_LEFT_RIGHT) if espejo else s, 2), x, 420)
    marco, cabeza = {"A": cuadro_a, "B": cuadro_b, "C": cuadro_c}[opcion](t, ctx)
    marco = Image.fromarray(marco).resize((504, 504), Image.NEAREST)
    dentro = Image.new("RGBA", (504, 504)); dentro.paste(detras.crop((WX, WX, FIN, FIN)), (WX, WX))
    d = np.array(dentro); d[np.array(marco)[..., 3] > 0] = 0                        # lo que va por detrás no tapa el marco
    base = c
    base.alpha_composite(marco)
    c = Image.fromarray(d)                                                          # capa de Drache
    cuerpo, manos = dr[t]
    c.alpha_composite(cuerpo)                                                       # cuernos y puntas de los dedos salen del marco
    if manos is not None:
        c.alpha_composite(manos)
    if cabeza is not None:                                                          # la cabeza del dragón queda por delante de sus cuernos
        c.alpha_composite(Image.fromarray(cabeza).resize((504, 504), Image.NEAREST))
    esquirlas(c, E, tau)
    if opcion == "B" and 8 <= tau < 22:                                             # chispas doradas del rugido
        rng = np.random.default_rng(5)
        for n in range(14):
            u = tau - 8 - n % 5
            if 0 <= u < 10:
                pegar(c, E["oro"][int(rng.integers(len(E["oro"])))], 252 + rng.uniform(-9, 9) * u, 104 + rng.uniform(-3, 2) * u + .5 * u * u, 1 - u / 12)
    if opcion == "C" and tau < 18:                                                  # piedrecillas que caen del techo
        rng = np.random.default_rng(9)
        for n in range(12):
            x = rng.uniform(100, 404); u = tau - rng.integers(0, 6)
            if u >= 0 and 100 + 1.3 * u * u < 400:
                pegar(c, E["oro"][int(rng.integers(len(E["oro"])))], x, 100 + 1.3 * u * u)
    return sacudir(base, tau), sacudir(c, tau)


def componer(t, opcion, ctx, dr, E, fondo=None):
    base, figura = capas(t, opcion, ctx, dr, E, fondo)
    base.alpha_composite(figura)
    return base.convert("RGB")


def guardar(frames, ruta):
    """GIF con una sola paleta para toda la animación: los colores no cambian de un cuadro a otro."""
    elegidos = [0, 8, 20, 33, GOLPE, GOLPE + 2, GOLPE + 5, GOLPE + 8, GOLPE + 11, SUBE + 2, SUBE + 6, len(frames) - 1]
    w, h = frames[0].size
    muestra = Image.new("RGB", (w * 6, h * 2))
    for i, t in enumerate(elegidos):
        muestra.paste(frames[t], ((i % 6) * w, (i // 6) * h))
    pal = muestra.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    ps = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    ps[0].save(ruta, save_all=True, append_images=ps[1:], duration=TICK, loop=0, disposal=1)


def contextos():
    a = marco_a()
    con, cuerpo, cabeza, ojos = marco_b()
    cm, vetas = marco_c()

    def umbral(img, q, fuera=False):
        op = img[..., 3] > 0
        return np.percentile((img[..., :3] @ [.299, .587, .114])[op & ~fuera], q)

    return dict(A=dict(base=a, dist=distancias(a), umbral=umbral(a, 62)),
                B=dict(base=con, cuerpo=cuerpo, cabeza=cabeza, ojos=ojos, dist=distancias(con), umbral=umbral(con, 52, cuerpo)),
                C=dict(base=cm, vetas=vetas, dist=distancias(cm), umbral=umbral(cm, 52)))


def animar(opcion, ctx, E, dur, fondo=None):
    ajustar(dur)
    dr = cuadros_drache()
    assert len(dr) == N
    return [componer(t, opcion, ctx[opcion], dr, E, fondo) for t in range(N)]


def comparar_agachada(ctx, E, fondo):
    """Las dos duraciones lado a lado, con el golpe sincronizado. El rótulo se enciende mientras ella está agachada."""
    corta = DURACIONES[:-1] + [DURACIONES[-1] + 200]                              # aguanta la pose final para durar lo mismo
    larga = [100] * 16 + [150, 150, 200, 100, 100, 200, 150, 400]                 # +0,1 s en el impacto y +0,1 s antes de levantarse
    lados = [(animar("A", ctx, E, corta, fondo), "Actual: agachada 0,4 s", corta),
             (animar("A", ctx, E, larga, fondo), "Sugerencia: agachada 0,6 s", larga)]
    letra = ImageFont.load_default(size=20)
    frames = []
    for t in range(len(lados[0][0])):
        h = Image.new("RGB", (504 * 2 + 8, 504 + 36), (12, 11, 18))
        for i, (anim, rotulo, dur) in enumerate(lados):
            h.paste(anim[t], (i * 512, 36))
            abajo = sum(dur[:18]) // TICK <= t < sum(dur[:22]) // TICK
            d = ImageDraw.Draw(h)
            if abajo:
                d.rectangle((i * 512, 0, i * 512 + 503, 32), fill=(232, 176, 32))
            d.text((i * 512 + 252, 16), rotulo, font=letra, anchor="mm", fill=(20, 8, 4) if abajo else (255, 224, 144))
        frames.append(h)
    ajustar(corta)
    guardar(frames, OUT / "A_agachada_comparacion.gif")


def main():
    E = cargar_efectos()
    ctx = contextos()
    if sys.argv[1:]:
        for o in sys.argv[1:]:
            guardar(animar(o, ctx, E, DURACIONES), OUT / f"marco_{o}.gif")
        return
    for fondo in ("templo", "noche"):
        guardar(animar("A", ctx, E, DURACIONES, fondo), OUT / f"marco_A_{fondo}.gif")
    comparar_agachada(ctx, E, "noche")


if __name__ == "__main__":
    main()
