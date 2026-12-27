# Drache Año Nuevo

## Marco elegido: A, Puerta imperial

### Fondo en tono nocturno (recomendado)

![Marco A, templo nocturno](marcos/marco_A_noche.gif)

### Fondo con sus colores originales

![Marco A, templo original](marcos/marco_A_templo.gif)

### Tiempo agachada: 0,4 s contra 0,6 s

El rótulo se enciende mientras ella está agachada. Para que ambas vayan sincronizadas, la de 0,4 s mantiene la pose final 0,2 s más.

![Comparación del tiempo agachada](marcos/A_agachada_comparacion.gif)

Fondo: Metal Slug Attack, stage 30-01 (rip de Midian-P, ordenado por Patchworks). Se regenera con `python drache_an/marcos_anim.py`.

## Animación final (rediseño, 1024x1024, fondo transparente)

![Drache Año Nuevo, animación final](final/drache_completa_4x.png)

| Archivo | Para qué |
|---|---|
| [drache_completa_4x.png](final/drache_completa_4x.png) | Animación APNG transparente, color completo |
| [drache_completa_4x_fondo.gif](final/drache_completa_4x_fondo.gif) | GIF con fondo oscuro, para compartir |
| [drache_hoja_1x.png](final/drache_hoja_1x.png) | Hoja nativa: fila 1 reposo, fila 2 victoria, celdas de 256 px |
| [drache_cuadros.zip](https://github.com/lebanomsa/Animacion-prueba/raw/matilda-animacion/drache_an/final/drache_cuadros.zip) | Cuadros sueltos a 1x y 4x (descarga) |
| [tiempos_ms.txt](final/tiempos_ms.txt) | Duración de cada cuadro |

Se regenera con `reposo_detalles.py`, `victoria.py` y `exportar.py`, en ese orden.

# Comparativa con la original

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
