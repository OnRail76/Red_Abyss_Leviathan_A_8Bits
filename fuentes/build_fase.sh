#!/bin/sh
# Red Abyss · una fase: ./build_fase.sh N   (DEFS="-D PRUEBA=1" OUT=nombre para pruebas; NOGEN=1 reutiliza los datos ya generados)
set -e
cd "$(dirname "$0")"
CC65=${CC65:-/home/claude/tools/cc65/bin}; F=$1; O=${OUT:-f$F}
mkdir -p build
if [ -n "$NOGEN" ] && [ -f build/datos$F.s ]; then cp build/datos$F.s src/g1data.s; cp build/mus$F.s src/musdata.s
else RAFASE=$F python3 tools/gen.py; RAFASE=$F python3 tools/musica.py; cp src/g1data.s build/datos$F.s; cp src/musdata.s build/mus$F.s; fi
$CC65/ca65 -g $DEFS -I src -o build/$O.o src/ra.s
$CC65/ld65 -C src/g1.cfg -m build/$O.map -Ln build/$O.lbl -o build/dummy build/$O.o
cp build/main.bin build/$O.bin; cp build/$O.lbl build/game.lbl
python3 tools/mkxex.py build/$O.xex
