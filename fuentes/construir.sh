#!/bin/sh
# Red Abyss · construye todo: 5 fases, título, final, disco (ATR 360 KB) y cartucho (AtariMax 1 MB)
set -e
cd "$(dirname "$0")"
export CC65=${CC65:-/home/claude/tools/cc65/bin}; mkdir -p build
for F in 1 2 3 4 5; do ./build_fase.sh $F | tail -1; done
./build_cine.sh
$CC65/ca65 -o build/boot.o src/boot.s; $CC65/ld65 -t none -o build/boot.bin build/boot.o
python3 tools/mkdisk.py build/red_abyss.atr
$CC65/ca65 -o build/cartldr.o src/cartldr.s; $CC65/ld65 -t none -o build/cartldr.bin build/cartldr.o
python3 tools/mkcart.py build/red_abyss.car
