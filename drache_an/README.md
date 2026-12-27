# Drache Año Nuevo

## Cuadros para corregir a mano

**[Descargar los cuadros (ZIP)](https://github.com/lebanomsa/Animacion-prueba/raw/matilda-animacion/drache_an/cuadros/drache_cuadros.zip)**: dos PNG de 2048x512, con 16 cuadros de 256x256 cada uno (fila 1 reposo, fila 2 victoria), solo Drache, fondo transparente.

Rostro del rediseño (`drache_cuadros_actual.png`):

![Cuadros, rostro del rediseño](cuadros/drache_cuadros_actual.png)

Rostro original (`drache_cuadros_rostro_original.png`):

![Cuadros, rostro original](cuadros/drache_cuadros_rostro_original.png)

## Animación con el rostro original

![Rostro original con mechón](entrega_rostro/drache_marco_discord.webp)

[Para Discord (ZIP)](https://github.com/lebanomsa/Animacion-prueba/raw/matilda-animacion/drache_an/entrega_rostro/drache_discord.zip) · [APNG 504x504](https://github.com/lebanomsa/Animacion-prueba/raw/matilda-animacion/drache_an/entrega_rostro/drache_marco_x4.png)

## Prueba: arreglo de la cara (ojo derecho y tono azulado)

La entrega no cambia todavía. Arriba la actual, en medio la opción A y abajo la B.

![Caras ampliadas](arreglo_cara/comparacion_cara.png)

![Animación: actual, A y B](arreglo_cara/comparacion_cara.webp)

## Prueba: rostro original en el rediseño

La entrega no cambia. Es solo para decidir.

![Caras ampliadas](rostro/comparacion_rostro.png)

![Animación, actual y con el rostro original](rostro/comparacion_animada.webp)

## Para subir a Discord (la más detallada)

**[Descargar (ZIP, 2 MB)](https://github.com/lebanomsa/Animacion-prueba/raw/matilda-animacion/drache_an/entrega_marco/drache_discord.zip)**: descomprímelo y sube a Discord el archivo `drache_marco_discord.webp` como adjunto (WebP animado sin pérdida, 1008x1008, color completo).

![Versión detallada para Discord](entrega_marco/drache_marco_discord.webp)

## Entrega final: marco y fondo

504x504 px, 57 cuadros de 50 ms (2,85 s en bucle). Agachada 0,4 s, templo nocturno.

### Animación completa

![Animación completa](entrega_marco/drache_marco_x4.png)

### Drache sola (fondo transparente, con sus efectos)

![Drache sola](entrega_marco/animacion_sola_x4.gif)

### Marco y fondo (sin Drache)

![Marco y fondo](entrega_marco/marco_y_fondo_x4.gif)

| Pieza | APNG, color completo | GIF, 256 colores |
|---|---|---|
| Completa | [drache_marco_x4.png](https://github.com/lebanomsa/Animacion-prueba/raw/matilda-animacion/drache_an/entrega_marco/drache_marco_x4.png) | [drache_marco_x4.gif](https://github.com/lebanomsa/Animacion-prueba/raw/matilda-animacion/drache_an/entrega_marco/drache_marco_x4.gif) |
| Drache sola | [animacion_sola_x4.png](https://github.com/lebanomsa/Animacion-prueba/raw/matilda-animacion/drache_an/entrega_marco/animacion_sola_x4.png) | [animacion_sola_x4.gif](https://github.com/lebanomsa/Animacion-prueba/raw/matilda-animacion/drache_an/entrega_marco/animacion_sola_x4.gif) |
| Marco y fondo | [marco_y_fondo_x4.png](https://github.com/lebanomsa/Animacion-prueba/raw/matilda-animacion/drache_an/entrega_marco/marco_y_fondo_x4.png) | [marco_y_fondo_x4.gif](https://github.com/lebanomsa/Animacion-prueba/raw/matilda-animacion/drache_an/entrega_marco/marco_y_fondo_x4.gif) |
| Completa a 126x126 | | [drache_marco_126.gif](https://github.com/lebanomsa/Animacion-prueba/raw/matilda-animacion/drache_an/entrega_marco/drache_marco_126.gif) |

[Descargar todo en un ZIP](https://github.com/lebanomsa/Animacion-prueba/raw/matilda-animacion/drache_an/entrega_marco/drache_marco_entrega.zip). La capa de Drache va encima de la de marco y fondo, ambas en la posición 0,0.

Fondo: Metal Slug Attack, stage 30-01 (rip de Midian-P, ordenado por Patchworks). Se regenera con `python drache_an/entrega_marco.py`.

## Versión a la misma rejilla que la Aswang navideña

Un dibujo de 126x126 ampliado exactamente x4: 504x504, todos los píxeles del mismo tamaño. Mismos tiempos que la entrega final.

![Drache en la rejilla de 126](entrega_pixel/drache_pixel_x4.gif)

Junto a la Aswang navideña:

![Aswang y Drache](entrega_pixel/comparacion_aswang_drache.png)

Se regenera con `python drache_an/entrega_pixel.py`.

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
