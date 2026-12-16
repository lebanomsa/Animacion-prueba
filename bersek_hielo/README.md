# Special Bersek Glaciar: victoria

Victoria de Special Bersek con la paleta **Glaciar** (abrigo y pelo plateados, franjas y rayos azul profundo), dentro de un marco de hielo y con fondo de noche nevada. Hay dos versiones:

## Versión 2x, con vapor y rayos (la más reciente)

![Bersek Glaciar 2x, 504 px](entrega_2x/bersek_glaciar_2x_x4.gif)

| Archivo | Qué es |
|---|---|
| [`entrega_2x/bersek_glaciar_2x_x4.gif`](entrega_2x/bersek_glaciar_2x_x4.gif) | Animación completa, 504 × 504 |
| [`entrega_2x/bersek_glaciar_2x_126.gif`](entrega_2x/bersek_glaciar_2x_126.gif) | Animación completa, 126 × 126 (nativa, sin reducir) |
| [`entrega_2x/separado/marco_y_fondo_x4.gif`](entrega_2x/separado/marco_y_fondo_x4.gif) · [126](entrega_2x/separado/marco_y_fondo_126.gif) | Capa de abajo: cielo, nieve del fondo, sombra y marco |
| [`entrega_2x/separado/animacion_sola_x4.gif`](entrega_2x/separado/animacion_sola_x4.gif) · [126](entrega_2x/separado/animacion_sola_126.gif) | Capa de arriba: Bersek, vapor, rayos y nieve de delante, con fondo transparente |
| [`entrega_2x/verificacion_fotogramas.png`](entrega_2x/verificacion_fotogramas.png) | Los 18 fotogramas: original, Glaciar y mapa de píxeles sin repintar |
| [`entrega_2x/momentos.png`](entrega_2x/momentos.png) · [`entrega_2x/bucle_completo.png`](entrega_2x/bucle_completo.png) | 12 momentos y los 40 pasos del bucle |

**La animación:** 40 pasos de 100 ms (4,0 s). Cada píxel del sprite mide 2 × 2 y el sprite se recorta con el borde de la ventana (opción B: se pierde la cola y la punta del cañón).

1. Espera con chispas de escarcha (idle, 8 pasos) y estalla, deja caer el cañón y se sienta (victoria 0 a 5).
2. Sentado respira tres veces (victoria 6 a 9) y suelta tres bocanadas de vapor del frío (pasos 16, 22 y 28), nubes de varias bolas que suben, se desvían, se aclaran y se rompen.
3. Carga (pasos 32 a 34): sigue sentado y empiezan a salir rayos azules del suelo, 1, 2 y 3.
4. Se levanta (victoria 5 a 1 al revés) con 4, 4, 3, 2 y 1 rayos pegados al cuerpo, como un emisor eléctrico. El idle 0 del paso 0 es casi igual a la victoria 0, así que el bucle cierra sin corte.

Los pies están 2 px hundidos en la nieve y la sombra del suelo sigue lo que toca el suelo en cada paso (las botas de pie, el cañón entero sentado). Los rayos y el vapor se dibujan en bloques de 2 × 2, como el sprite, y solo usan los blancos y azules de la paleta Glaciar.

**Verificación (dos pasadas):**

1. Sobre los sprites: los 18 fotogramas comparados con sus originales, píxel a píxel (13.086 píxeles repintados): ninguno conserva su color original, todos tienen el color que les toca y ninguno cambia de transparencia.
2. Sobre los GIF guardados, releídos del disco, en los 40 pasos: cada píxel de Bersek que no tapan los efectos ni la nieve de delante tiene el color Glaciar calculado desde el sprite original (131.954 píxeles en el de 126 px y 2.111.264 en el de 504); no aparece ningún color del Bersek original; el vapor y los rayos usan solo blancos y azules permitidos; los GIF coinciden con los fotogramas calculados y las dos capas dan el GIF completo.

Se probó el verificador sembrando errores a propósito y los detectó.

---

## Versión 1x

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
- Scripts: `glaciar.py` (recoloreado y verificación de sprites), `marco_glaciar.py`, `animacion_glaciar.py` y `entrega_glaciar.py` (versión 1x), `animacion_glaciar2.py` y `entrega_glaciar2.py` (versión 2x con vapor y rayos), `opciones_tamano.py`, `opciones_suelo.py` (las imágenes con que se eligieron el tamaño y el contacto con el suelo, en `analisis/`).
