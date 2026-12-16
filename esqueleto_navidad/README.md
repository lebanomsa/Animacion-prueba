# Esqueleto navideño: victoria

Animación de victoria del esqueleto navideño (bazuca de bastón de caramelo) dentro de un marco de bastón de caramelo y hueso, con el fondo de noche nevada de Aswang navideña.

![Esqueleto navideño, 504 px](entrega/esqueleto_navidad_x4.gif)

## Archivos

| Archivo | Qué es |
|---|---|
| [`entrega/esqueleto_navidad_x4.gif`](entrega/esqueleto_navidad_x4.gif) | Animación completa, 504 × 504 |
| [`entrega/esqueleto_navidad_126.gif`](entrega/esqueleto_navidad_126.gif) | Animación completa, 126 × 126 (nativa, sin reducir) |
| [`entrega/separado/marco_y_fondo_x4.gif`](entrega/separado/marco_y_fondo_x4.gif) · [126](entrega/separado/marco_y_fondo_126.gif) | Capa de abajo: cielo, nieve del fondo, marco y destellos |
| [`entrega/separado/animacion_sola_x4.gif`](entrega/separado/animacion_sola_x4.gif) · [126](entrega/separado/animacion_sola_126.gif) | Capa de arriba: esqueleto y nieve de delante, con fondo transparente |
| [`entrega/momentos.png`](entrega/momentos.png) · [`entrega/bucle_completo.png`](entrega/bucle_completo.png) | 10 momentos y los 13 pasos del bucle |
| [`entrega/comparacion_fuente.png`](entrega/comparacion_fuente.png) | Imagen original frente al sprite reducido, fotograma a fotograma |

Las dos capas superpuestas reproducen la animación completa píxel por píxel.

## La animación

13 pasos de 120 ms (1,56 s), con los 5 fotogramas de la imagen:

| Pasos | Fotograma |
|---|---|
| 1-3 | 1: bazuca al hombro |
| 4-7 | 2, 3, 4, 5: sube el bazuca |
| 8-10 | 5 sostenido (la risa) |
| 11-13 | 4, 3, 2 y vuelta al 1 |

El salto del fotograma 1 al 2 es brusco porque la imagen no trae fotogramas intermedios; no se inventó ninguno.
Con el bazuca en alto el esqueleto cruza el borde superior del marco (por delante, bajo el anillo de rayas).

## Sprites

`fuentes/esqueleto_navideno_mejor.png` (3664 × 1088, con transparencia). No es una ampliación exacta de un sprite (no hay una rejilla regular de píxeles),
así que no se recuperó la rejilla original: cada fotograma se reduce por 6 con promedio por área sobre colores premultiplicados y alfa duro, y se reduce a
una paleta común de 96 colores sin tramado. Un píxel del sprite equivale a un píxel de la rejilla de 126 (más fino que los bloques de 2 × 2 de Aswang navideña).
Se probó una reducción a bloques de 2 × 2 y salía borrosa, y con 40 colores la cara tenía manchas; por eso 96.
`fuentes/esqueleto_navideno.png` es la primera imagen, de menor calidad, que ya no se usa.

## Fondo

Recorte de 80 × 80 de `nieve stage.png` (el de Aswang navideña): cielo estrellado sin luna, bosque nevado y suelo de nieve, con la sombra bajo los pies.
Los pies están en la fila 79 de las 80 de la ventana. Las estrellas parpadean (los 9 cielos, una vez por bucle) y la nieve cae en dos capas: detrás y delante del esqueleto.
Como el bucle es corto, cada capa se define en una franja de 40 px repetida dos veces, de modo que cada copo baja 40 px por bucle (unos 26 px/s) y cierra exacto.

## Marco

El marco de siempre (el mismo de Aswang navideña) en marfil arriba y rojo caramelo abajo:

- banda exterior con rayas rojas y blancas de bastón de caramelo;
- huesos cruzados en las cuatro esquinas, con un destello que se enciende en cada una por turnos;
- tres caramelos de menta abajo en el centro;
- hilo de hueso en el borde de la ventana.

Las otras dos propuestas (escarcha y hueso, pesadilla navideña) están en `marcos_esqueleto.py` y `salida/opciones_marco.png`.

## Verificación

`entrega_esqueleto.py` repite estas comprobaciones sobre los GIF ya escritos y releídos:

1. Cada GIF coincide con los fotogramas calculados, y capa de abajo + capa de arriba coinciden con la animación completa (126 y × 4).
2. Cada paso lleva el esqueleto que le toca: el 100 % de sus píxeles coincide con el sprite esperado (sin contar los copos de delante, que lo tapan) y ninguno de los otros 4 coincide más.
3. Contra la imagen original: la silueta coincide al 97 % (IoU a la resolución original, con 1 px de margen de redondeo por la reducción) y el error de color medio es de unos 3,7 sobre 255.
4. Ningún píxel del esqueleto sale de la paleta de 96 colores, y ningún fotograma pasa de 256 colores (máximo 239), así que no se agrupa nada.
5. Errores sembrados: se estropean unos píxeles a propósito y los 4 controles los detectan.

Cierre del bucle: del paso 13 al 1 cambian 4.282 píxeles, como cualquier otro cambio de fotograma del esqueleto (mediana 3.941; los mayores, 4.318 y 4.282).
