"""Fondo de la ventana (80x80 px, tamaño nativo) a partir de 'nieve stage.png' (el escenario del esqueleto).
El cielo y el suelo de nieve son capas separadas en la hoja: aquí el cielo se baja respecto al suelo para que el bosque nevado asome sobre el suelo.
La hoja trae 9 cielos con luna y 9 sin luna; cada grupo es un ciclo de parpadeo de estrellas. Los cielos sin luna tienen las mismas medidas, así que
`luna` solo fija dónde quedaría la luna (y con ello la altura del bosque)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parent / "nieve"))
import stage as st

VN = 80
MOON_FRAMES = [3, 4, 5, 9, 10, 11, 15, 16, 17]
SIN_LUNA = [0, 1, 2, 6, 7, 8, 12, 13, 14]      # los mismos 9 pasos del parpadeo de estrellas, sin la luna
LUNA_COL, LUNA_FIL = 279, 115          # centro de la luna en el cielo (columna, fila); radio unos 28 px


def pegar(dst, src, x, y):
    x, y = int(round(x)), int(round(y))
    l, t = max(0, -x), max(0, -y)
    r, b = min(src.width, dst.width - x), min(src.height, dst.height - y)
    if r > l and b > t: dst.alpha_composite(src.crop((l, t, r, b)), (x + l, y + t))


def ventana(sky_idx=3, luna=(58, 24), suelo_fila=72, x_suelo=1200):
    """Cielo con la luna centrada en `luna` (columna, fila de la ventana), suelo plano de nieve en la fila `suelo_fila`."""
    sh = st.load_sheet()
    sky = st.skies(sh)[sky_idx].convert("RGBA")
    g = st.ground(sh)
    c = Image.new("RGBA", (VN, VN), (14, 16, 38, 255))
    pegar(c, sky, luna[0] - LUNA_COL, luna[1] - LUNA_FIL)
    pegar(c, g, -x_suelo, suelo_fila - st.GROUND_FLAT_Y)
    return c


def ciclo(con_luna=True, **kw):
    return [ventana(sky_idx=i, **kw) for i in (MOON_FRAMES if con_luna else SIN_LUNA)]
