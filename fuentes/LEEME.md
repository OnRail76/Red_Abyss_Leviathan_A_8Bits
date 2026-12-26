# Red Abyss 1.0 · fuentes

`./construir.sh` lo reconstruye todo en `build/` (hace falta cc65 en `CC65=…/bin`, Python 3, Pillow y numpy).

| Fichero | Qué hay |
|---|---|
| `src/ra.s` | variables y arranque de cada programa de fase |
| `src/nucleo.s` | bucle, páginas de texto, nave, colisiones, marcador |
| `src/enemigos.s` | los enemigos, la Unidad Cero buzo con su misil, y las cápsulas |
| `src/jefe.s` | jefes por partes: patrones, apertura y ataques |
| `src/motor.s` | rutinas del motor de Vórtice 6 (sprites multiplexados por filas, oleadas, trayectorias, sonido) |
| `src/cine.s` | título, historia y final |
| `gfx/niveles.py` | los cinco recorridos y sus oleadas |
| `gfx/jefes.py` | los cinco jefes, con sus partes y su vida |
| `gfx/portada.py`, `tools/gencine.py` | logo, sónar y ascenso, dibujados por código, y las páginas de texto |
| `gfx/sprites.py`, `gfx/textos.py` | sprites y textos |
| `tools/oleadas.py` | coreógrafo: trayectorias y formaciones, simuladas contra el mapa antes de aceptarlas |
| `tools/auditoria.c` | juega una fase y avisa de balas paradas, enemigos dentro del decorado, cuadros perdidos y sprites que se turnan |
| `tools/toques.c` | comprueba qué gestos lanzan el SONAR y cuáles no |
| `tools/gen.py` | dificultad, guion de ataques de cada jefe y tablas |
| `tools/musica.py` | la banda sonora |
| `tools/libro.py` | los tres PDF (usa `../capturas` y la carpeta del paquete de diseño; además de lo anterior, fontTools y Chrome) |

## Lecciones para el próximo juego

- La DLI del motor anterior escribía el juego de caracteres una línea tarde: en la última línea de una fila ANTIC 4 casi no quedan ciclos. Solución: tener el valor ya calculado y escribirlo nada más llegar.
- El anillo de scroll (128 bytes por fila) sirve de arena para el jefe: dibujado en la columna 48, se mueve píxel a píxel cambiando LMS y HSCROL, con el techo y el suelo fijos.
- Un jefe que avanza enseña el corte de su borde derecho. Que tome carrerilla hacia atrás y solo adelante unos píxeles.
- Comprobar el paso libre al colocar los obstáculos (`Nivel.pon`), no después: había columnas cerradas.
- Las oleadas se calculan al construir, no al jugar: el decorado avanza siempre igual, así que cada enemigo se puede simular antes y el 6502 solo lee una tabla.
- HPOS, color y tamaño se cambian en cada fila de 8 líneas: un jugador sirve para varios enemigos si no comparten fila. No hacen falta franjas fijas.
- Si una vuelta se pasa un poco de un cuadro, esperar a la siguiente VBI cuesta un cuadro entero. Con doble búfer se puede seguir sin esperar: de un 10 % de cuadros perdidos a menos de un 2 %.
- La VBI mueve el decorado: la pausa tiene que parar también `scroll`.
- Con el SIO ocupado, el SO no copia las sombras de vídeo. La pantalla de carga hay que ponerla dos cuadros antes.
- `tools/bot.c` juega esquivando de verdad; sirve para medir la dificultad fase a fase.
