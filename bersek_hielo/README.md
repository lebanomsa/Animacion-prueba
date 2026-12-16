# Special Bersek Glaciar: victoria

Victoria de Special Bersek con la paleta **Glaciar** (abrigo y pelo plateados, franjas y rayos azul profundo), dentro de un marco de hielo y con fondo de noche nevada.

![Bersek Glaciar, 504 px](entrega/bersek_glaciar_x4.gif)

## Archivos

| Archivo | Qué es |
|---|---|
| [`entrega/bersek_glaciar_x4.gif`](entrega/bersek_glaciar_x4.gif) | Animación completa, 504 × 504 |
| [`entrega/bersek_glaciar_126.gif`](entrega/bersek_glaciar_126.gif) | Animación completa, 126 × 126 (nativa, sin reducir) |
| [`entrega/separado/marco_y_fondo_x4.gif`](entrega/separado/marco_y_fondo_x4.gif) · [126](entrega/separado/marco_y_fondo_126.gif) | Capa de abajo: cielo, nieve del fondo y marco |
| [`entrega/separado/animacion_sola_x4.gif`](entrega/separado/animacion_sola_x4.gif) · [126](entrega/separado/animacion_sola_126.gif) | Capa de arriba: Bersek y nieve de delante, con fondo transparente |
| [`entrega/verificacion_fotogramas.png`](entrega/verificacion_fotogramas.png) | Los 18 fotogramas (8 de idle y 10 de victoria): original, Glaciar y mapa de píxeles sin repintar |
| [`entrega/momentos.png`](entrega/momentos.png) · [`entrega/bucle_completo.png`](entrega/bucle_completo.png) | 12 momentos y los 32 pasos del bucle |

## La animación

32 pasos de 100 ms (3,2 s), a tamaño nativo (1x).

1. Espera con las chispas de escarcha (los 8 fotogramas del idle).
2. Estalla en chispas, deja caer el cañón y se sienta sobre él (victoria 0 a 5).
3. Descansa respirando (victoria 6 a 9, de ida y vuelta).
4. Se levanta y recoge el cañón: la victoria 5 a 1 al revés. La victoria 0 es casi igual al idle 0, así que el bucle cierra sin corte.

Cae nieve en dos capas (detrás y delante de él) y las estrellas del cielo parpadean.

## Recoloreado y verificación

El sprite usa 18 colores, y los 18 tienen asignado un color Glaciar (el contorno negro se conserva). Se comprobó dos veces:

1. **Sobre los sprites:** cada uno de los 18 fotogramas comparado con su original, píxel a píxel. Ningún píxel conserva su color original, todos tienen exactamente el color que les toca y ninguno cambia de transparencia. El script se detiene si encuentra un color sin asignar.
2. **Sobre los GIF guardados:** se vuelven a leer desde el disco y, en cada paso, se comprueba que cada píxel de Bersek tiene su color Glaciar y que no aparece en ningún sitio un color del Bersek original. También se comprueba que los GIF coinciden con los fotogramas calculados y que las dos capas superpuestas dan el GIF completo.

Las dos comprobaciones se probaron estropeando un píxel a propósito, y lo detectaron.

## Fondo y marco

- **Fondo:** recorte de 80 × 80 de `nieve stage.png` (el del esqueleto y la Aswang navideña): cielo estrellado sin luna, bosque de pinos nevados y un tramo plano del suelo de nieve, con una sombra suave bajo él. Se compararon también `fondo 2` y el salón de Percier ([`analisis/fondos_opciones.png`](analisis/fondos_opciones.png)): el cielo oscuro es el que mejor separa el abrigo plateado.
- **Marco:** el marco de siempre en azul glaciar (arriba) y plata (abajo), con nieve y carámbanos colgando de la banda de arriba, copos de escarcha en las esquinas y uno grande abajo en el centro, y un hilo plateado alrededor de la ventana. Los carámbanos destellan y los copos brillan por turnos.

## Origen

- Sprites: hoja `Special Bersek.png` de Metal Slug Attack (sprite rip de Midian-P, referencia de colocación de SamuelGR, ordenada por Patchworks), en `../bersek/fuentes/`.
- Paleta: `paletas.py` (opción B, Glaciar; la imagen con las tres opciones es [`analisis/paletas_hielo_idle.png`](analisis/paletas_hielo_idle.png)).
- Scripts: `glaciar.py` (recoloreado y verificación de sprites), `marco_glaciar.py`, `animacion_glaciar.py`, `entrega_glaciar.py` (archivos finales y las dos verificaciones).
