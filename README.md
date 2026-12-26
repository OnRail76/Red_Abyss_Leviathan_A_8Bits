<p align="center"><img src="00_CARATULA_OFICIAL.png" width="480" alt="Red Abyss: Leviathan — Carátula oficial"></p>

# RED ABYSS: LEVIATHAN — El Abismo Alien

**Atari XL/XE · 64 KB · 2026 · Tony C. Ware**

Un shoot ’em up submarino de desplazamiento horizontal con cinco fases y cinco jefes. En 1984, el submarino soviético K-91 Zarya sigue una señal misteriosa hacia las profundidades del Atlántico. A bordo está también Michi, el gato de la tripulación.

## Descarga y ejecución

Descarga los archivos de la [release V1.0](../../releases/tag/V1.0):

- **`red_abyss.atr`** — disco de doble densidad, juego completo, inicio automático.
- **`red_abyss.car`** — cartucho AtariMax de 8 Mbit (tipo 42), juego completo.
- **`RED_ABYSS_V1.0.zip`** — paquete completo: ejecutables, fuentes, XEX, capturas, música y documentación.

Necesitas un Atari XL/XE con 64 KB o un emulador compatible como Atari800. El juego admite NTSC y PAL (ajustado para NTSC).

**Atención:** los XEX de `xex/` son módulos de fase independientes, no una partida encadenada. Para jugar al juego completo, emplea ATR o CAR.

## Controles

- **Joystick puerto 1:** ocho direcciones; FIRE dispara torpedos.
- **SONAR:** dos pulsaciones cortas consecutivas de FIRE o barra espaciadora (si hay carga).
- **START:** pausa.
- **Menú inicial:** izquierda/derecha para elegir Veterano o Abisal; FIRE para empezar.

## Fases

1. El estrecho de Islandia — submarino nuclear ruso.
2. Brecha térmica — central nuclear submarina armada.
3. La zona crepuscular — anomalía marina X66.
4. El vientre de la bestia — Zombie del Mar.
5. El abismo alien — Leviatán.

## Desarrollo

`fuentes/construir.sh` genera el software desde las fuentes. Requiere **cc65, Python 3, Pillow y numpy**. Consulta `fuentes/LEEME.md` para los detalles técnicos y el material fuente.

## Documentación

- `RED_ABYSS_Instrucciones.pdf` — manual del jugador.
- `RED_ABYSS_Atlas.pdf` — atlas gráfico y de niveles.
- `RED_ABYSS_Memoria_del_Proyecto.pdf` — memoria de diseño, técnica y pruebas.

**Créditos:** historia, diseño y dirección: Tony C. Ware. Programa y asistencia: Claude. Gato de a bordo: Michi.

El proyecto se probó en el emulador Atari800; la memoria del proyecto indica que no se ha probado todavía en hardware Atari real.

© 2026 Tony C. Ware. Consultar `LICENSE` para los términos del repositorio.
