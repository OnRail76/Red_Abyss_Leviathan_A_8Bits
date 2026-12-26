"""RED ABYSS · sprites PMG. a = primer jugador · b = segundo · c = los dos (color = OR). '.' transparente.
par con x de P3 = 4: ancho 12 (columnas 0-3 solo a; 8-11 solo b) · 0: ancho 8 (libre) · doble ancho: cada columna son 2 color clocks"""
def R(t): return [l for l in t.strip('\n').split('\n')]

# K-91 ZARYA: popa y vela en gris claro (P0), proa roja (P1), brillo en la junta
SHIP = {'A': R('''
....a.........
....a.a.......
...aaac.......
...aaac.......
a..aaaccbbb...
aaaaaaccbbbbb.
aa.a.accbbb.bb
aaaaaaccbbbbb.
a.aaaaccbbb...
..............
..............'''), 'B': R('''
....a.........
....a.a.......
...aaac.......
...aaac.......
...aaaccbbb...
aaaaaaccbbbbb.
aa.a.accbbb.bb
aaaaaaccbbbbb.
..aaaaccbbb...
..............
..............''')}
BOOM_SHIP = [R('''
...a....
.a.aa.a.
..aaaa..
aaa.aaa.
..aaaa..
.a.aa.a.
...a....
........'''), R('''
a..a..a.
.a...a..
...a....
a.a.a.a.
...a....
.a...a..
a..a..a.
........''')]
S = {}
def spr(k, ofs, dbl, cols, f1, f2=None): S[k] = dict(ofs=ofs, dbl=dbl, cols=cols, f=[R(f1), R(f2 or f1)])
# ---------------------------------------------------------------- comunes
# UNIDAD CERO, versión de buceo pesado: campana con un solo visor, lanzamisiles al hombro, pinza y botas de plomo (12 x 28, doble ancho)
spr('BUZO', 4, 1, (0x1C, 0x98), '''
.....aa.....
...aaaaa....
..aaaaaa..b.
..aa..aa.bbb
.aa....abbbb
.a..cc..bb.b
.a.cccc.bbbb
.a..cc..bb.b
.aa....abbbb
..aa..aa.bbb
..aaaaaa..b.
...aaaa.....
....bbbbbbb.
...aabbbbbbb
..aa.ccccbbb
.aa..ccccb.b
aa...bbbbb.b
a.aa.bbbbb.b
aa...aaaabb.
.aa..bbbbb..
....bbbbbbb.
....bbb.bbb.
....bb..bbb.
...abb...bb.
...aab...bb.
..aaaa..bbbb
.aaaaa..bbbb
.aaaaa..bbbb''', '''
.....aa.....
...aaaaa....
..aaaaaa..b.
..aa..aa.bbb
.aa....abbbb
.a..cc..bb.b
.a.cccc.bbbb
.a..cc..bb.b
.aa....abbbb
..aa..aa.bbb
..aaaaaa..b.
...aaaa.....
....bbbbbbb.
...aabbbbbbb
..aa.ccccbbb
.aa..ccccb.b
aa...bbbbb.b
a.aa.bbbbb.b
aa...aaaabb.
.aa..bbbbb..
....bbbbbbb.
.....bb.bbb.
.....bb.bb..
.....bbbbb..
....aabbbb..
...aaa.bbb..
..aaaaabbbb.
.....aabbbb.''')
spr('MISIL', 0, 1, (0x0E, 0x48), '''
.......b
...aaabb
.aaaaabb
bbccaaa.
bbccaaab
bbccaaa.
.aaaaabb
...aaabb
.......b''', '''
......bb
...aaabb
.aaaaabb
bbccaaab
bbccaaa.
bbccaaab
.aaaaabb
...aaabb
......bb''')
spr('CAPT', 0, 0, (0x48, 0x0E), '''
.aaaaaa.
aaaaaaaa
acccccca
aaaccaaa
aaaccaaa
aaaccaaa
aaaccaaa
aaaaaaaa
.aaaaaa.''')
spr('CAPC', 0, 0, (0xC8, 0x0E), '''
.aaaaaa.
aaaccaaa
aaaccaaa
acccccca
acccccca
aaaccaaa
aaaccaaa
aaaaaaaa
.aaaaaa.''')
spr('CAPS', 0, 0, (0x98, 0x0E), '''
.aaaaaa.
aacccaaa
acaaacaa
caacaaca
caccaaca
caacaaca
acaaacaa
aacccaaa
.aaaaaa.''')
spr('MICHI', 0, 0, (0x0A, 0x9C), '''
..bbbb..
.bbbbbb.
ba....ab
baa..aab
baaaaaab
bacaacab
baaaaaab
b.a..a.b
baaaaaab
.baaaab.
..bbbb..''', '''
..bbbb..
.bbbbbb.
ba....ab
baa..aab
baaaaaab
baaaaaab
baaaaaab
b.a..a.b
baaaaaab
.baaaab.
..bbbb..''')
spr('ORB', 0, 0, (0x2C, 0x2C), '''
..aaa...
.aaaaa..
aa.a.aa.
aaaaaaa.
aa.a.aa.
.aaaaa..
..aaa...''', '''
..aaa...
.a.a.a..
aaaaaaa.
a.aaa.a.
aaaaaaa.
.a.a.a..
..aaa...''')
BOOM = [R('''
........
...a....
..aaa...
.aa.aa..
..aaa...
...a....
........
........'''), R('''
.a...a..
..aaa...
.aa.aaa.
aa...aa.
.aaa.aa.
..aaa...
.a...a..
........'''), R('''
a..a..a.
.......a
.a...a..
a......a
..a..a..
a.......
.a..a..a
........''')]
# ---------------------------------------------------------------- fase 1
spr('TORPEDO', 4, 0, (0x0E, 0x48), '''
..........bb
........bbb.
.aaacccbbbbb
aaaacccbbbb.
aaaacccbbbbb
.aaacccbbbb.
........bbb.
..........bb''', '''
.........b..
........bbb.
.aaacccbbbb.
aaaacccbbbbb
aaaacccbbbb.
.aaacccbbbbb
........bbb.
.........b..''')
spr('MINADOR', 0, 1, (0x0A, 0x48), '''
.....a..
...a.a..
...aaa..
..aacaa.
..aaaaaa
a.aaaaaa
aacacaca
aaaaaaaa
.bbbbbbb
..bbbbb.''')
spr('HELI', 0, 1, (0x0C, 0x48), '''
aaaaaaa.
...a....
..aaa..a
.acaaaaa
aacaaa.a
aaaaa...
.bbb....
b...b...
.bbb....''', '''
..aaa...
...a....
..aaa..a
.acaaaa.
aacaaa.a
aaaaa...
.bbb....
b...b...
.bbb....''')
spr('PATRULLA', 8, 1, (0x48, 0x0A), '''
.....cc.....
.....cc.....
....cccc....
....cccc....
.aaccccccbbb
aaaccccccbbb
aacccccccbbb
aaaccccccbb.
.aaccccccbbb
...ccccccb.b
............
............''', '''
.....cc.....
.....cc.....
....cccc....
....cccc....
.aaccccccbb.
aaaccccccbbb
aacccccccbbb
aaaccccccbbb
.aaccccccbb.
...ccccccb.b
............
............''')
spr('MINA', 0, 0, (0x0E, 0x0E), '''
a..a..a.
.aaaaa..
.aa.aa..
aaa.aaa.
.aa.aa..
.aaaaa..
a..a..a.''', '''
...a....
.aaaaa..
.aaaaa..
aaa.aaa.
.aaaaa..
.aaaaa..
...a....''')
# ---------------------------------------------------------------- fase 2
spr('DRON', 4, 0, (0x2C, 0xAA), '''
.....cc.....
...cccccc...
.aaaccccbbb.
aa.accccbbbb
a..accccb.bb
aa.accccbbbb
.aaaccccbbb.
...cccccc...
....c..c....''', '''
....c..c....
...cccccc...
.aaaccccbbb.
aa.accccbbbb
a..accccbb.b
aa.accccbbbb
.aaaccccbbb.
...cccccc...
.....cc.....''')
spr('MINAMAG', 0, 0, (0x0A, 0x3A), '''
aa....aa
aa....aa
aa.bb.aa
aabbbbaa
aabccbaa
aabccbaa
aabbbbaa
.aabbaa.
..aaaa..
...aa...''', '''
bb....bb
aa....aa
aa....aa
aa.bb.aa
aabccbaa
aabccbaa
aa.bb.aa
.aabbaa.
..aaaa..
...aa...''')
spr('GENERADOR', 0, 0, (0x0C, 0xAC), '''
.aaaaaa.
.a....a.
aabbbbaa
.bbccbb.
.bccccb.
.bccccb.
.bbccbb.
aabbbbaa
.a....a.
.aaaaaa.
..a..a..''', '''
.aaaaaa.
.a....a.
aa.bb.aa
..bccb..
.bbccbb.
.bbccbb.
..bccb..
aa.bb.aa
.a....a.
.aaaaaa.
..a..a..''')
# ---------------------------------------------------------------- fase 3
spr('ESPORA', 0, 0, (0xCA, 0x5C), '''
a..aa..a
.a.aa.a.
..abba..
aabccbaa
.abccba.
aabbbbaa
..abba..
.a.aa.a.
a..aa..a''', '''
...aa...
a..aa..a
.aabbaa.
.abccba.
aabccbaa
.abbbba.
.aabbaa.
a..aa..a
...aa...''')
spr('LARVA', 4, 0, (0xDC, 0x4A), '''
.a..........
a..a........
.aaacc..bb..
aa.accccbbb.
aaaaccccbbbb
aa.accccbbb.
.aaacc..bb..
a..a........
.a..........''', '''
a...........
.a.a........
.aaa.cc..bb.
aa.accccbbbb
aaaaccccbbbb
aa.accccbbbb
.aaa.cc..bb.
.a.a........
a...........''')
spr('ANGUILA', 8, 1, (0xDC, 0xAC), '''
...........b
.aa...cc..bb
aaaa.cccc.b.
a.aaacc.ccb.
aaaaac..ccc.
.aa......c..
............''', '''
............
.aa......c..
aaaaac..ccc.
a.aaacc.ccb.
aaaa.cccc.b.
.aa...cc..bb
...........b''')
spr('CRUSTACEO', 4, 0, (0x3A, 0xCA), '''
aa...bb.....
a.a.bbbbb...
aa.ccbbbbbb.
.accccbbbbbb
.a.cccbbbbbb
.accccbbbbbb
aa.ccbbbbbb.
a.a.bbbbb...
aa...bb.....
..a.a..b.b..''', '''
aa...cc..b.b
a.a.cccccbbb
aa.cccccccb.
.accc..ccb..
.acc....cb..
.accc..ccb..
aa.cccccccb.
a.a.cccccbbb
aa...cc..b.b
..a.a..b.b..''')
spr('CRIA', 0, 0, (0xDC, 0xDC), '''
.a......
a.aa.aa.
.aaaaaaa
aa.aaaa.
.aaaaaaa
a.aa.aa.
.a......''', '''
a.......
.aaa.aa.
aa.aaaaa
.aaaaaa.
aa.aaaaa
.aaa.aa.
a.......''')
# ---------------------------------------------------------------- fase 4
spr('MEDUSA', 0, 0, (0x5C, 0x2A), '''
..aaaa..
.aabbaa.
aabbbbaa
abccccba
abccccba
aaaaaaaa
.a.bb.a.
.a.b..a.
a..bb.a.
a...b..a
.a.bb.a.''', '''
...aa...
..abba..
.abbbba.
.accccа.
aaccccaa
aaaaaaaa
a..bb..a
a..b..a.
.a.bb.a.
.a..b..a
..abb...'''.replace('а', 'a'))
spr('RESTOS', 0, 0, (0x2A, 0x3C), '''
aa.aa.aa
aaaaaaaa
aaaaaaaa
aa.aa.aa
aaaaaaaa
.aaaaaa.
.aa..aa.
..a..a..''', '''
aa.aa.aa
aaaaaaaa
aaaaaaaa
aa.aa.aa
aaaaaaaa
.aaaaaa.
..aa.aa.
...a.a..''')
spr('ANCLA', 4, 0, (0x0C, 0x5A), '''
.....cc.....
....c..c....
.....cc.....
...cccccc...
.....cc.....
.....cc.....
.....cc.....
aa..cbbc..bb
aaa.cbbc.bbb
.aaacccc bbb
..aaccccbb..
....cccc....
.....cc.....'''.replace(' ', 'b'), '''
.....cc.....
....c..c....
.....cc.....
...cccccc...
.....cc.....
.....cc.....
.....cc.....
aa..cccc..bb
aaa.cbbc.bbb
.aaacccc bbb
..aaccccbb..
....cccc....
.....cc.....'''.replace(' ', 'b'))
spr('CORALINO', 4, 0, (0x5C, 0x2C), '''
a..acccc.b.b
aa.accccbb.b
.aaaccccbbb.
..aaccccbb..
.aaaccccbbb.
.aaccccccbb.
.aac....cbb.
..accccccb..
...cc..cc...
...c....c...
..aa.cc.bb..''')
# ---------------------------------------------------------------- fase 5
spr('PRISMA', 0, 0, (0xAC, 0x5A), '''
...ab...
..aabb..
.aaabbb.
.aaabbb.
aaaccbbb
aaaccbbb
.bbbaaa.
.bbbaaa.
..bbaa..
...ba...''', '''
...ba...
..bbaa..
.bbbaaa.
.bbbaaa.
bbbccaaa
bbbccaaa
.aaabbb.
.aaabbb.
..aabb..
...ab...''')
spr('GRAVEDAD', 0, 1, (0x5C, 0xAC), '''
..aaaa..
.a....a.
a..bb..a
a.b..b.a
a.b.cb.a
a.b..b.a
a..bb..a
.a....a.
..aaaa..''', '''
..bbbb..
.b....b.
b..aa..b
b.a..a.b
b.ac.a.b
b.a..a.b
b..aa..b
.b....b.
..bbbb..''')
spr('OJO', 4, 0, (0x0E, 0x5A), '''
....cccc....
..aaccccbb..
.aa..cccbbb.
aa....ccbbbb
a..aa..cbbbb
aa....ccbbbb
.aa..cccbbb.
..aaccccbb..
....cccc....
...c.cc.c...
..a..c...b..''', '''
....cccc....
..aaccccbb..
.aa..cccbbb.
a.....ccbbbb
...aa..cbbbb
a.....ccbbbb
.aa..cccbbb.
..aaccccbb..
....cccc....
...cc..cc...
...a.cc.b...''')
spr('CENTINELA', 4, 0, (0xAC, 0x58), '''
.....cc.....
....cccc....
...cc..cc...
..aac..cbb..
.aa.cccc.bb.
aa..cccc..bb
aa..cccc..bb
.aa.cccc.bb.
..aac..cbb..
...cc..cc...
....cccc....
.....cc.....''', '''
aaaacccc bbb
aaaacccc bbb
aa........bb
aa.cccccc.bb
aa.c....c.bb
aa.c.cc.c.bb
aa.c.cc.c.bb
aa.c....c.bb
aa.cccccc.bb
aa........bb
aaaacccc bbb
aaaacccc bbb'''.replace(' ', 'b'))
def norm(rows, ofs):
    o = []
    for r in rows:
        if ofs == 0: o.append(r); continue
        q = ''
        for x, ch in enumerate(r.ljust(12, '.')):
            q += '.' if ch == '.' else 'a' if x < 4 else 'b' if x > 7 else ch
        o.append(q)
    return o
for k, d in S.items(): d['f'] = [norm(f, 0 if d['ofs'] == 0 else 4) for f in d['f']]
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    from pal import atari_rgb
    im = Image.new('RGB', (1200, 640), (0, 20, 70)); dr = ImageDraw.Draw(im)
    L = [('ZARYA', dict(dbl=0, cols=(0x0C, 0x46), f=[SHIP['A'], SHIP['B']]))] + list(S.items())
    for i, (k, d) in enumerate(L):
        X, Y = 10 + (i % 7) * 170, 10 + (i // 7) * 125
        dr.text((X, Y + 100), k, fill=(255, 255, 255))
        for fr in (0, 1):
            for y, r in enumerate(d['f'][fr]):
                for x, ch in enumerate(r):
                    if ch == '.': continue
                    a, b = d['cols']; c = atari_rgb({'a': a, 'b': b, 'c': a | b}[ch]); w = 6.8 * (2 if d['dbl'] else 1) / (1.6 if d['dbl'] else 1.0) / 1.0
                    h = 8 / (1.6 if d['dbl'] else 1.0) * .75; w *= .75
                    dr.rectangle((X + fr * 82 + x * w, Y + y * h, X + fr * 82 + (x + 1) * w - 1, Y + (y + 1) * h - 1), fill=c)
    im.save('/home/claude/x.png')
