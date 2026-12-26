#!/usr/bin/env python3
"""Convierte saltos condicionales fuera de alcance (errores de ca65) en salto invertido + jmp, en cualquier fichero incluido."""
import re, subprocess, sys
INV = {'beq': 'bne', 'bne': 'beq', 'bcc': 'bcs', 'bcs': 'bcc', 'bpl': 'bmi', 'bmi': 'bpl', 'bvc': 'bvs', 'bvs': 'bvc'}
cc = '/home/claude/tools/cc65/bin'; src = sys.argv[1]; extra = sys.argv[2:]
for it in range(20):
    r = subprocess.run([cc + '/ca65', '-I', 'src', *extra, '-o', '/tmp/x.o', src], capture_output=True, text=True)
    E = {(f, int(n)) for f, n in re.findall(r'(\S+\.s):(\d+): Error: Range error', r.stderr)}
    if not E: print('ok tras', it, 'pasadas'); print('\n'.join(l for l in r.stderr.split('\n') if 'Error' in l)[:3000]); break
    for f in {f for f, _ in E}:
        L = open(f).read().split('\n')
        for n in sorted({n for g, n in E if g == f}, reverse=True):
            m = re.match(r'^(\S*:)?(\s+)(b(?:eq|ne|cc|cs|pl|mi|vc|vs))\s+(\S+)(.*)$', L[n - 1])
            if not m: print('no sé arreglar', f, n, L[n - 1]); sys.exit(1)
            lab, sp, op, tgt, rest = m.groups()
            L[n - 1] = (lab or '') + sp + INV[op] + ' *+5' + rest; L.insert(n, '        jmp ' + tgt)
        open(f, 'w').write('\n'.join(L))
