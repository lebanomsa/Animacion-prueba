# Aswang navideña: victoria

Animación de victoria de la Aswang navideña (estilo D, "Luces de árbol") dentro del marco de siempre, con fondo de noche nevada.

![Aswang navideña, 504 px](entrega/aswang_navidad_x4.gif)

## Archivos

| Archivo | Qué es |
|---|---|
| [`entrega/aswang_navidad_x4.gif`](entrega/aswang_navidad_x4.gif) | Animación completa, 504 × 504 |
| [`entrega/aswang_navidad_126.gif`](entrega/aswang_navidad_126.gif) | Animación completa, 126 × 126 (nativa, sin reducir) |
| [`entrega/separado/marco_y_fondo_x4.gif`](entrega/separado/marco_y_fondo_x4.gif) · [126](entrega/separado/marco_y_fondo_126.gif) | Capa de abajo: cielo, nieve del fondo y marco |
| [`entrega/separado/animacion_sola_x4.gif`](entrega/separado/animacion_sola_x4.gif) · [126](entrega/separado/animacion_sola_126.gif) | Capa de arriba: Aswang, nieve de delante y destellos, con fondo transparente |
| [`entrega/momentos.png`](entrega/momentos.png) · [`entrega/bucle_completo.png`](entrega/bucle_completo.png) | 12 momentos y los 24 pasos del bucle |

Las dos capas superpuestas reproducen la animación completa píxel por píxel.

## La animación

24 pasos de 120 ms (2,88 s): el ritmo de la vista previa del estilo D (un fotograma por paso y la pose final quieta 6 pasos), un poco más lento.
Aswang va al doble de tamaño, con los pies cerca del borde de abajo de la ventana; la estrella y el pelo pasan por delante del marco.

1. Levanta la poción, bebe, baja el frasco y se limpia con el paño (los 14 fotogramas de la hoja, uno por paso).
2. Se queda satisfecha 0,72 s.
3. La estrella suelta destellos, ella se ilumina en dorado y, dentro del destello, vuelve a la pose del principio con la poción llena. Una lluvia de purpurina cae por delante mientras el brillo se apaga.

Durante todo el bucle cae nieve en dos capas (detrás y delante de ella) y las estrellas del cielo parpadean.

## Fondo

Recorte de 80 × 80 de `nieve stage.png` (el escenario del esqueleto): cielo estrellado, bosque de pinos nevados y suelo de nieve, con una sombra suave bajo sus pies. Se probó con la luna llena, pero a este tamaño Aswang tapa casi toda la ventana y la luna solo asomaba como una mancha clara junto a su piel.

## Marco

El marco de siempre en verde pino (arriba) y burdeos (abajo), los colores de su ropa, con:

- nieve acumulada sobre la banda de arriba;
- una guirnalda de bombillas por toda la banda exterior, con los colores de las luces de su pelo, que se encienden en cadena y todas a la vez durante el destello;
- acebo en las cuatro esquinas y un lazo rojo con nudo dorado abajo en el centro;
- un hilo dorado alrededor de la ventana, como el borde de su falda.

## Origen

- Sprites: hoja `estilo-D/03_victory/victory_sheet.png` de [Prueba-animaciones-personajes](https://github.com/lebanomsa/Prueba-animaciones-personajes/tree/navidad-idle-propuestas/estilo-D), copiada en `fuentes/`. Hoja original de Aswang de Metal Slug Attack, ripeada por Yubari Sugiura.
- Fondo: `nieve stage.png`.
- Scripts: `animacion_navidad.py` (animación), `marco_navidad.py` (marco), `fondo_nieve.py` (fondo), `entrega_navidad.py` (archivos finales y verificación), `opciones_ajuste.py` (las imágenes con que se eligieron la velocidad y la altura: [`analisis/opciones_velocidad.png`](analisis/opciones_velocidad.png), [`analisis/opciones_posicion.png`](analisis/opciones_posicion.png)).
