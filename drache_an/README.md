# Drache Año Nuevo: comparativa de animación

Original a la izquierda, rediseño a la derecha.

## Versión final: reposo + victoria

Original a la izquierda, rediseño a la derecha.

![Reposo y victoria](previa_completa.gif)

Victoria a cámara lenta: original, hoja v2 y final.

![Victoria final, lenta](previa_victoria_final_lenta.gif)

Hojas transparentes de 8 frames (256 px por celda): [reposo](drache_an_idle_detalles.png) y [victoria](drache_an_victoria_final.png).
Se generan con `python drache_an/reposo_detalles.py` y después `python drache_an/victoria.py` (requieren numpy, Pillow y opencv-python-headless).

---

# Versiones anteriores

## Reposo desde un frame, con detalles

Original, versión anterior (un frame, sin detalles) y versión con detalles.

![Reposo con detalles](previa_reposo_detalles.gif)

A cámara lenta:

![Reposo con detalles, lento](previa_reposo_detalles_lenta.gif)

Hoja de 8 frames: [drache_an_idle_detalles.png](drache_an_idle_detalles.png). Se genera con `python drache_an/reposo_detalles.py`; las medidas de la original salen de `analizar_detalles.py`.

## Reposo generado desde un solo frame

Original, rediseño animado desde el frame 1 y reposo v3 dibujado.

![Reposo desde un frame](previa_reposo_1frame.gif)

Hoja de 8 frames: [drache_an_idle_desde_1frame.png](drache_an_idle_desde_1frame.png). Se genera con `python drache_an/reposo_1frame.py` (requiere opencv-python-headless).

## Secuencia completa: reposo v3 + victoria v2

![Reposo v3 y victoria v2](previa_v3_final.gif)

## Solo reposo v3

![Reposo v3](previa_reposo_v3.gif)

## Versiones anteriores

- [Reposo v2 + victoria v2](previa_final.gif)
- [Victoria lenta: original, v1 y v2](previa_victoria_v2_lenta.gif)

La secuencia con el reposo v3 se genera con `python drache_an/previa_v4.py`.
