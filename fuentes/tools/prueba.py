#!/usr/bin/env python3
"""prueba.py fase cuadros paso [defs...]: compila con PRUEBA, juega en zigzag con fuego y monta una hoja de capturas"""
import sys, os, subprocess, re, random
sys.path.insert(0, 'gfx')
from PIL import Image
from pal import atari_rgb
f, total, paso = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); ini = int(os.environ.get('INI', '0')); defs = sys.argv[4:]
o = os.environ.get('OUT', 'p' + f)
if not os.environ.get('NOB'):
    subprocess.check_call(['./build_fase.sh', f], env=dict(os.environ, DEFS=' '.join(defs or ['-D PRUEBA=1']), OUT=o, NOGEN=os.environ.get('NOGEN', '')), stdout=subprocess.DEVNULL)
r = random.Random(int(os.environ.get('SEM', '1'))); L = ['in 0 %d 0 0 0' % total, 'in 60 64 0 0 1']; c = 150
while c < total:
    d = r.choice([1, 2, 1, 2, 5, 6, 9, 10, 0, 4]); n = r.randint(8, 34)
    L.append('in %d %d %d 1 0' % (c, c + n, d)); c += n + 1
sh = list(range(max(ini, paso), total, paso))
lb = {m[1]: int(m[0], 16) for m in re.findall(r'al ([0-9A-F]+) \.(\w+)\n', open('build/%s.lbl' % o).read())}
for s in sh: L.append('shot %d t/%s_%05d.raw' % (s, o, s)); L.append('mem %d 0080 128 t/%s_%05d.zp' % (s, o, s)); L.append('mem %d AA00 1024 t/%s_%05d.hi' % (s, o, s))
L.append('end %d' % total); open('t/%s.txt' % o, 'w').write('\n'.join(L))
subprocess.run(['/home/claude/tools/run8', 'build/%s.xex' % o, 't/%s.txt' % o] + (['-pal'] if os.environ.get('PAL') else []), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
P = [atari_rgb(i) for i in range(256)]; cols = int(os.environ.get('COLS', '4')); im = Image.new('RGB', (cols * 484, ((len(sh) + cols - 1) // cols) * 364))
for k, s in enumerate(sh):
    b = open('t/%s_%05d.raw' % (o, s), 'rb').read(); q = Image.new('RGB', (384, 240)); q.putdata([P[v] for v in b])
    im.paste(q.crop((32, 0, 352, 240)).resize((480, 360), 0), ((k % cols) * 484, (k // cols) * 364))
    z = open('t/%s_%05d.zp' % (o, s), 'rb').read(); h = open('t/%s_%05d.hi' % (o, s), 'rb').read()
    g = lambda n, i=0: (z[lb[n] + i - 0x80] if lb[n] < 256 else h[lb[n] + i - 0xAA00])
    print(s, 'col', g('coarse') + 256 * g('coarse', 1), 'bst', g('bst'), 'pat', g('bstg'), 'atk', g('atk'), 'vida', g('btot'), 'bx', g('bx'), 'cascos', g('lives'), 'int', g('integ'), 'lag', g('lag'), 'pts', '%02X%02X%02X' % (g('score', 2), g('score', 1), g('score')), 'pow', g('power'), 'OT', [g('OT', i) for i in range(10) if g('OT', i)])
im.save('/home/claude/x.png')
