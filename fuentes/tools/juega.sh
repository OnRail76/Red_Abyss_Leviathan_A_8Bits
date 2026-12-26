#!/bin/sh
# el bot juega cada fase con varias semillas (en paralelo)
for f in ${F:-1 2 3 4 5}; do for s in ${S:-1 2 3 4}; do echo $f $s; done; done | xargs -P 2 -L 1 sh -c 'timeout 200 /home/claude/tools/bot build/f$0.xex build/f$0.lbl 26000 $1 $2 > t/bot_$0_$1.txt 2>/dev/null'
for f in ${F:-1 2 3 4 5}; do for s in ${S:-1 2 3 4}; do echo "== fase $f sem $s: $(grep -c golpe t/bot_${f}_$s.txt) golpes · $(grep 'bst 1 ' t/bot_${f}_$s.txt | sed 's/ *\([0-9]*\).*cascos \([0-9]\).*/jefe en \1 con \2 cascos/') · $(grep 'bst 6' t/bot_${f}_$s.txt | awk '{print "derrotado en " $1}') · $(tail -1 t/bot_${f}_$s.txt)"; done; done
