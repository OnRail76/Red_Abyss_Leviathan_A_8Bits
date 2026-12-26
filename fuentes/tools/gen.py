#!/usr/bin/env python3
"""RED ABYSS · genera src/g1data.s de la fase RAFASE desde gfx/*.py y comprueba los límites del hardware."""
import os, sys, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, 'gfx'), os.path.join(ROOT, 'tools')]
import font, niveles, jefes, oleadas, sprites as SP, textos as TX
from cells import encode
FASE = int(os.environ.get('RAFASE', '1'))
out = []
def emit(s=''): out.append(s)
def bl(b, per=20, lab=None):
    if lab: emit(lab + ':')
    b = list(b)
    for i in range(0, len(b), per): emit('    .byte ' + ','.join('$%02X' % x for x in b[i:i + per]))
def tb(lab, vals): emit('%s: .byte %s' % (lab, ','.join(str(v) for v in vals)))
def cell(p, c, r): return tuple(''.join(p[r * 8 + y][c * 4 + x] for x in range(4)) for y in range(8))
BASE = 0x2000

class Juegos:
    """varios juegos de 128 caracteres, uno por grupo de filas; todos con la misma frontera sólido / no sólido"""
    def __init__(s, nombre, cortes): s.n = nombre; s.cortes = cortes; s.cnt = [{} for _ in cortes]
    def k(s, r): return max(i for i, c in enumerate(s.cortes) if r >= c)
    def add(s, ce, r, sol):
        e = encode(ce); assert e is not None, (s.n, ce)
        k = (e[0], bool(sol) and e[0] != bytes(8))
        d = s.cnt[s.k(r)]; d[k] = d.get(k, 0) + 1
    def cierra(s):
        # reparto: ns = máximo de no sólidos entre los juegos
        px = lambda b: [(b[y] >> (6 - 2 * x)) & 3 for y in range(8) for x in range(4)]
        s.map = []
        def reduce(d, lim, sol):
            it = {b: n for (b, so), n in d.items() if so == sol and b != bytes(8)}
            m = {b: b for b in it}; P = {b: px(b) for b in it}
            while len(it) > lim:
                L = sorted(it, key=lambda b: it[b])[:60]; best = None
                for a in L:
                    for b in it:
                        if a == b: continue
                        c = sum((u != v) * (2 if 0 in (u, v) else 1) for u, v in zip(P[a], P[b])) * it[a]
                        if best is None or c < best[0]: best = (c, a, b)
                _, a, b = best; it[b] += it.pop(a)
                for q in m:
                    if m[q] == a: m[q] = b
            return list(it), m
        cuenta = [(sum(1 for (b, so) in d if not so and b != bytes(8)), sum(1 for (b, so) in d if so)) for d in s.cnt]
        N = max(a for a, b in cuenta); M = max(b for a, b in cuenta)
        if N + M > 127:
            N = min(N, max(12, 127 - min(M, 100)))
        s.solid0 = 1 + N; s.g = []
        for d in s.cnt:
            ns, m1 = reduce(d, N, False); so, m2 = reduce(d, 127 - N, True)
            g = [bytes(8)] + ns + [bytes(8)] * (N - len(ns)) + so; g += [bytes(8)] * (128 - len(g))
            ix = {(b, False): 1 + ns.index(v) for b, v in m1.items()}; ix.update({(b, True): s.solid0 + so.index(v) for b, v in m2.items()})
            ix[(bytes(8), False)] = 0; s.map.append(ix); s.g.append(g)
        print(s.n, 'no sólidos/sólidos por juego', cuenta, '-> frontera', s.solid0)
    def code(s, ce, r, sol):
        b, inv = encode(ce); sol = bool(sol) and b != bytes(8)
        return s.map[s.k(r)][(b, sol)] | (0x80 if inv else 0)

# ======================================================================= nivel
L = niveles.cierra(niveles.FASES[FASE]()); COLS = L.cols
cuts = {1: [0, 10], 2: [0, 10], 3: [0, 7, 13], 4: [0, 9, 14], 5: [0, 10]}[FASE]
CL = Juegos('NIVEL', cuts)
solc = lambda c, r: sum(L.solid[r * 8 + y][c * 4 + x] for y in range(8) for x in range(4)) >= 6
SO = [[solc(c, r) for r in range(20)] for c in range(COLS)]
CE = [[cell(L.p, c, r) for r in range(20)] for c in range(COLS)]
for c in range(COLS):
    for r in range(20): CL.add(CE[c][r], r, SO[c][r])
CL.cierra()
CODES = [[CL.code(CE[c][r], r, SO[c][r]) for r in range(20)] for c in range(COLS)]
# ======================================================================= jefe
J = jefes.JEFES[FASE]; JW, JH, JR = J['W'], J['H'], J['R']
import functools as _ft
@_ft.lru_cache(None)
def _cel(a, b):
    q = set()
    for v in range(J['vistas']):
        for st in range(3):
            cv = J['fn'](st, v)
            for r in range(max(a, JR), min(b, JR + JH)):
                for c in range(JW): q.add(encode(cell(cv.p, c, r - JR))[0])
    return len(q)
import itertools as _it
_n = {1: 2, 2: 2}.get(FASE, 3)
cortes = min(_it.combinations(range(JR + 1, 17), _n - 1), key=lambda k: max(_cel(a, b) for a, b in zip((0,) + k, k + (20,))))
print('cortes del jefe en filas', cortes)
CB = Juegos('JEFE', [0] + list(cortes))
ar = {}
for r in (0, 1, 18, 19):
    for c in range(48):
        ar[c, r] = CE[L.ARENA + c][r]; CB.add(ar[c, r], r, True)
LZ = [[J['fn'](st, v) for st in range(3)] for v in range(J['vistas'])]
for v in range(J['vistas']):
    for r in range(JH):
        for c in range(JW): CB.add(cell(LZ[v][0].p, c, r), JR + r, True)
PARTES = J['partes']
for (n, v, pc, pr, w, h, g) in PARTES:
    for st in (1, 2):
        for r in range(h):
            for c in range(w): CB.add(cell(LZ[v][st].p, pc + c, pr + r), JR + pr + r, True)
PLACA = {1: ['3333', '2222', '1111', '1111', '1111', '1111', '2222', '3333'], 2: ['3333', '1111', '1221', '1111', '1111', '1221', '1111', '3333'],
         3: ['3232', '2112', '1111', '1121', '1211', '1111', '2112', '2323'], 4: ['3333', '2222', '2212', '1111', '2222', '1222', '2222', '1111'],
         5: ['3333', '2222', '1..1', '1221', '1221', '1..1', '2222', '3333']}[FASE]
ROCA = {1: ['..3333..', '.332222.', '33222221', '32222211', '32222111', '22221111', '.221111.', '..1111..'] * 1}
for r in range(2, 18): CB.add(tuple(PLACA), r, True)
RK = ['..3333..', '.332222.', '33222221', '32222211', '32222111', '22221111', '.221111.', '..1111..']
rk = [tuple(l[i * 4:i * 4 + 4] for l in RK) for i in range(2)]
for r in range(2, 18):
    for ce in rk: CB.add(ce, r, True)
CB.cierra()
emit('; generado por tools/gen.py: no editar')
page = BASE >> 8
CHPAG = {}
for J_ in (CL, CB):
    CHPAG[J_.n] = []
    for k, g in enumerate(J_.g):
        CHPAG[J_.n].append(page); page += 4
        emit('CH_%s%d:' % (J_.n, k)); bl(b''.join(g), 32)
FONTHI = page; emit('CH_FONT:'); bl(font.font_bytes()[:512], 32)
emit('CHHI_FONT = $%02X' % FONTHI); emit('SOLID0_N = %d' % CL.solid0); emit('SOLID0_B = %d' % CB.solid0)
tb('CHROWN', ['$%02X' % CHPAG['NIVEL'][CL.k(r)] for r in range(20)]); tb('CHROWB', ['$%02X' % CHPAG['JEFE'][CB.k(r)] for r in range(20)])
tb('PLATER', ['$%02X' % CB.code(tuple(PLACA), max(2, min(17, r)), True) for r in range(20)])
tb('ROCKL', ['$%02X' % CB.code(rk[0], max(2, min(17, r)), True) for r in range(20)]); tb('ROCKR', ['$%02X' % CB.code(rk[1], max(2, min(17, r)), True) for r in range(20)])
tb('BKG', ['$%02X' % v for v in L.BK]); tb('BKGB', ['$%02X' % v for v in J['bk']])
tb('PHCOL', ['$%02X' % v for v in L.PAL]); tb('BOCOL', ['$%02X' % v for v in J['pal']])
emit('ARENAROM:')
for r in (0, 1, 18, 19): bl([CB.code(ar[c, r], r, True) for c in range(48)], 48)
for v in range(J['vistas']):
    emit('BOSSROM%d:' % v)
    for r in range(JH): bl([CB.code(cell(LZ[v][0].p, c, r), JR + r, True) for c in range(JW)], 48)
emit('BOSSROML: .byte ' + ','.join('<BOSSROM%d' % v for v in range(J['vistas']))); emit('BOSSROMH: .byte ' + ','.join('>BOSSROM%d' % v for v in range(J['vistas'])))
emit('JW = %d\nJH = %d\nJR = %d\nJK = %d\nNP = %d' % (JW, JH, JR, J['K'], len(PARTES)))
emit('BXHOME = %d' % (4 * (48 - J['K'])))
# partes: x (píxeles desde el borde del jefe), ancho, y de pantalla, alto, vida, grupo, vista, sellos
tb('PTX', [4 * p[2] for p in PARTES]); tb('PTW', [4 * p[4] for p in PARTES]); tb('PTY', [42 + 8 * (JR + p[3]) for p in PARTES]); tb('PTH', [8 * p[5] for p in PARTES])
tb('PTC', [p[2] for p in PARTES]); tb('PTR', [JR + p[3] for p in PARTES]); tb('PTCW', [p[4] for p in PARTES]); tb('PTCH', [p[5] for p in PARTES])
tb('PTV', [p[1] for p in PARTES]); tb('PTG', [p[6] for p in PARTES]); tb('PTHP', J['hp'])
labs = []
for i, (n, v, pc, pr, w, h, g) in enumerate(PARTES):
    for st in range(3):
        labs.append('ST%d_%d' % (i, st))
        bl([CB.code(cell(LZ[v][st].p, pc + c, pr + r), JR + pr + r, True) for r in range(h) for c in range(w)], 24, labs[-1])
emit('STL: .byte ' + ','.join('<' + l for l in labs)); emit('STH: .byte ' + ','.join('>' + l for l in labs))
# hasta dónde entra un torpedo en cada fila (px desde el borde del jefe)
for v in range(J['vistas']):
    sx = []
    for r in range(20):
        q = r - JR
        if not 0 <= q < JH: sx.append(255); continue
        izq = next((x for x in range(JW * 4) if any(LZ[v][0].p[q * 8 + y][x] != '.' for y in range(8))), 255)
        d = [4 * (p[2] + p[4]) for p in PARTES if p[1] == v and p[3] <= q < p[3] + p[5]]
        sx.append(max(d) if d else min(255, izq + 6))
    tb('SHOTX%d' % v, sx)
emit('SHXL: .byte ' + ','.join('<SHOTX%d' % v for v in range(J['vistas']))); emit('SHXH: .byte ' + ','.join('>SHOTX%d' % v for v in range(J['vistas'])))
# borde izquierdo del jefe por fila (en caracteres de ventana en reposo), para las compuertas
fe = []
for r in range(20):
    q = r - JR; izq = 48
    if 0 <= q < JH: izq = next((x // 4 for x in range(JW * 4) if any(LZ[0][0].p[q * 8 + y][x] != '.' for y in range(8))), 48)
    fe.append(min(44, J['K'] + izq))
tb('FILLEND', fe)
# guion de cada patrón: (ataque, duración/2 en cuadros); 0 = vuelve a empezar
#  1 puntería 2 orbes 3 refuerzos 4 carril 5 compuertas 6 lluvia 7 corriente 8 embestida 9 barrido 10 abanico 15 pausa
GUION = {1: [[(3, 110), (4, 90), (3, 110), (1, 60)], [(1, 90), (15, 25), (3, 80), (4, 80), (6, 110)], [(8, 90), (10, 70), (2, 90), (8, 90), (3, 60)]],
         2: [[(1, 100), (4, 80), (3, 80), (15, 20)], [(5, 126), (1, 80), (2, 90), (15, 20)], [(10, 80), (4, 80), (5, 126), (2, 80)]],
         3: [[(3, 110), (2, 90), (4, 80)], [(10, 80), (3, 90), (7, 110), (2, 90)], [(9, 125), (4, 80), (10, 80), (9, 125), (3, 70)]],
         4: [[(6, 120), (1, 90), (3, 80)], [(2, 110), (6, 120), (10, 80), (4, 80)], [(8, 90), (4, 80), (6, 125), (2, 90), (3, 70)]],
         5: [[(4, 90), (2, 100), (5, 126), (10, 70)], [(7, 125), (1, 80), (4, 80), (7, 125), (3, 80)], [(4, 80), (10, 80), (9, 125), (5, 126), (7, 110), (2, 90)]]}[FASE]
for k, g in enumerate(GUION): tb('GU%d' % k, [v for a in g for v in a] + [0])
_us = {a[0] for g in GUION for a in g}; emit('USA_COMP = %d\nUSA_LLUV = %d' % (5 in _us, 6 in _us))
emit('GUL: .byte <GU0,<GU1,<GU2'); emit('GUH: .byte >GU0,>GU1,>GU2')
#  modo de apertura por patrón: 0 sin partes (dura un tiempo) 1 siempre abiertas 2 por turnos 3 todas a la vez 4 al azar
tb('GMODO', {1: [0, 2, 3], 2: [2, 2, 3], 3: [3, 4, 3], 4: [2, 2, 3], 5: [2, 1, 3]}[FASE])
tb('GGRUPO', {1: [9, 1, 2], 2: [0, 1, 2], 3: [0, 1, 2], 4: [0, 1, 2], 5: [0, 1, 2]}[FASE])
tb('GVISTA', {1: [0, 0, 1]}.get(FASE, [0, 0, 0])); tb('GBX', {1: [44, 96, 88]}.get(FASE, [4 * (48 - J['K'])] * 3))
tb('REFT', {1: [1, 1, 6, 1], 2: [2, 1, 2, 1], 3: [1, 2, 1, 9], 4: [1, 2, 1, 1], 5: [1, 9, 1, 1]}[FASE])
# bocas de fuego: (x desde el borde, y)
MZ = {1: [(4, 116), (4, 132), (40, 98)], 2: [(0, 72), (0, 168), (14, 118)], 3: [(2, 112), (10, 80), (10, 160)], 4: [(24, 108), (46, 108), (40, 154)], 5: [(16, 90), (12, 118), (16, 146)]}[FASE]
tb('MZX', [m[0] for m in MZ]); tb('MZY', [m[1] for m in MZ])
LANES = [range(2, 7), range(7, 13), range(13, 18)]
lt = []
for libre in range(3):
    filas = [r for r in range(2, 18) if r not in LANES[libre]]; ce = (LANES[libre][0] + LANES[libre][-1]) / 2
    filas.sort(key=lambda r: -abs(r - ce)); lt += filas + [0] * (12 - len(filas))
tb('LANEROWS', lt)
# ======================================================================= mapa: 4 diccionarios de trozos de 5 filas
for q in range(4):
    d = {}; seq = []
    for c in range(COLS):
        t = tuple(CODES[c][q * 5:q * 5 + 5])
        d.setdefault(t, len(d)); seq.append(d[t])
    if len(d) > 256:                       # demasiados: une los más raros con el más parecido
        cnt = {}
        for i in seq: cnt[i] = cnt.get(i, 0) + 1
        inv = {i: t for t, i in d.items()}
        while len(cnt) > 256:
            a = min(cnt, key=cnt.get); S0 = CL.solid0
            def dist(b): return sum((u != v) * (9 if ((u & 127) >= S0) != ((v & 127) >= S0) else 1) for u, v in zip(inv[a], inv[b]))
            b = min((x for x in cnt if x != a), key=dist); cnt[b] += cnt.pop(a); seq = [b if v == a else v for v in seq]
        ren = {v: i for i, v in enumerate(sorted(cnt))}; seq = [ren[v] for v in seq]; d = {inv[v]: i for v, i in ren.items()}
    print('cuarto', q, len(d), 'trozos')
    emit('QD%d:' % q)
    for t, i in sorted(d.items(), key=lambda kv: kv[1]): bl(t)
    emit('QL%d: .byte ' % q + ','.join('<(QD%d+%d)' % (q, 5 * i) for i in range(len(d)))); emit('QH%d: .byte ' % q + ','.join('>(QD%d+%d)' % (q, 5 * i) for i in range(len(d))))
    bl(seq, 32, 'MAPQ%d' % q)
emit('LEVCOLS = %d\nARENA = %d' % (COLS, L.ARENA)); emit('NGEY = %d' % len(L.G))
if L.G:
    emit('GEYCL: .byte ' + ','.join('<%d' % g[0] for g in L.G)); emit('GEYCH: .byte ' + ','.join('>%d' % g[0] for g in L.G))
    tb('GEYY0', [42 + 8 * g[1] for g in L.G]); tb('GEYY1', [42 + 8 * g[2] + 7 for g in L.G])
# ======================================================================= oleadas
emit('FASE = %d' % FASE)
BULX, HPX, HVW, GAPF = {1: (-1, 0, 80, 1.1), 2: (0, 0, 70, 1.0), 3: (0, 0, 62, 1.0), 4: (0, 0, 56, 1.0), 5: (1, 1, 48, .88)}[FASE]
hx = lambda v: '$%02X' % (v & 255)
# dos modos: VETERANO, ABISAL
tb('DBULX', [hx(BULX), hx(BULX + 1)]); fd = 36 + 6 * max(0, BULX); tb('DFAIR', [fd, fd - 4]); emit('DHPADJ: .byte 0, 1')
tb('DUZW', [HVW, round(HVW * .75)]); ew = {1: 60, 2: 44, 3: 40, 4: 36, 5: 36}[FASE]; tb('DESCW', [ew, ew - 8])
bw = {1: 48, 2: 44, 3: 40, 4: 38, 5: 34}[FASE]; tb('DBWARN', [bw, bw - 6]); bs = {1: 13, 2: 13, 3: 12, 4: 11, 5: 10}[FASE]; tb('DBSTEP', [bs, bs - 2])
tb('DORB', [32, 24]); tb('DAIM', [48, 36]); tb('DOPEN', [120, 100]); tb('DHPB', [4, 5])
# franja mínima por tipo (fase 1: arriba está el cielo)
emit('SHIPYMIN = %d' % (78 if FASE == 1 else 47))
# ======================================================================= tablas de movimiento
sb = lambda v: '%d' % (round(v) & 255)
emit('CIRX: .byte ' + ','.join(sb(20 * math.cos(2 * math.pi * i / 64)) for i in range(64))); emit('CIRY: .byte ' + ','.join(sb(10 - 10 * math.sin(2 * math.pi * i / 64)) for i in range(64)))
emit('BTOP: .byte ' + ','.join('%d' % (42 + 8 * (2 + 4 * b) + 1) for b in range(4))); emit('ZIG: .byte ' + ','.join(sb(20 * (i / 32 if i < 32 else (64 - i) / 32)) for i in range(64)))
emit('MSIN: .byte ' + ','.join(sb(6 + 6 * math.sin(2 * math.pi * i / 32)) for i in range(32))); emit('WAVE: .byte ' + ','.join(sb(10 + 10 * math.sin(2 * math.pi * i / 64)) for i in range(64)))
emit('PEND: .byte ' + ','.join(sb(20 * math.sin(2 * math.pi * i / 64)) for i in range(64)))
# ======================================================================= sprites
def pl(rows, on, shift=0, n=None, w=8):
    o = []
    for l in rows:
        v = 0
        for x in range(8): v = (v << 1) | (1 if x + shift < len(l) and l[x + shift] in on else 0)
        o.append(v)
    return (o + [0] * (n or 0))[:n] if n else o
for k in 'AB':
    bl(pl(SP.SHIP[k], 'ac', 0, 11), lab='SHIP_%s_P0' % k); bl(pl(SP.SHIP[k], 'bc', 6, 11), lab='SHIP_%s_P1' % k)
bl(pl(SP.BOOM_SHIP[0], 'a'), lab='SBOOM0'); bl(pl(SP.BOOM_SHIP[1], 'a'), lab='SBOOM1')
for i in range(3): bl(pl(SP.BOOM[i], 'a', 0, 11), lab='SH_BOOM%d' % i)
#        nombre, alto de choque, máscara de cuadro, vida
C_ = {3: ('CAPT', 9, 0, 1), 4: ('CAPC', 9, 0, 1), 14: ('CAPS', 9, 0, 1), 7: ('ORB', 6, 8, 1), 12: ('MICHI', 10, 32, 1), 6: ('MINA', 7, 8, 2), 15: ('BUZO', 27, 0, 18 if FASE == 5 else 20), 16: ('MISIL', 8, 4, 4)}
F_ = {1: {1: ('TORPEDO', 7, 4, 1), 2: ('MINADOR', 9, 8, 4), 9: ('HELI', 9, 2, 2), 8: ('PATRULLA', 10, 4, 8)},
      2: {1: ('DRON', 9, 4, 1), 2: ('MINAMAG', 10, 8, 2), 11: ('GENERADOR', 11, 4, 5)},
      3: {1: ('ESPORA', 9, 8, 1), 2: ('LARVA', 9, 8, 2), 9: ('ANGUILA', 7, 8, 2), 10: ('CRUSTACEO', 10, 0, 5), 13: ('CRIA', 7, 4, 1)},
      4: {1: ('MEDUSA', 12, 16, 2), 2: ('RESTOS', 8, 8, 2), 10: ('ANCLA', 12, 0, 7), 8: ('CORALINO', 11, 0, 8)},
      5: {1: ('PRISMA', 10, 8, 2), 2: ('GRAVEDAD', 9, 8, 10), 9: ('OJO', 10, 8, 2), 10: ('CENTINELA', 12, 0, 5)}}[FASE]
T = dict(C_); T.update(F_)
SP.S['BUZO']['cols'] = (0x1C, {1: 0x38, 3: 0x38, 5: 0x38}.get(FASE, 0x98))     # el traje, a contraste con el agua de la fase
NT = 17
usados = {}
for t, (n, hh, mk, hp) in T.items():
    d = SP.S[n]
    if n in usados: continue
    usados[n] = 1; h = len(d['f'][0])
    for fr in range(2):
        a = pl(d['f'][fr], 'ac', 0); b = a if n == 'RESTOS' else pl(d['f'][fr], 'bc', 4 if d['ofs'] else 0)
        bl(a, lab='SH_%s%d' % (n, fr * 2)); 
        if d['cols'][0] != d['cols'][1]: bl(b, lab='SH_%s%d' % (n, fr * 2 + 1))
def fila(t):
    if t == 5: return (11, 8, 8, 0, 0, 0, 0, 1), ['SH_BOOM0'] * 4, (0x3E, 0x3E)
    if t not in T: t = 7
    n, hh, mk, hp = T[t]; d = SP.S[n]; par = d['cols'][0] != d['cols'][1]; h = len(d['f'][0])
    ancho = (8 if d['ofs'] == 0 else 12) * (2 if d['dbl'] else 1)
    assert h <= 28, n
    sh = ['SH_%s%d' % (n, i if par else i & 2) for i in range(4)]
    # el segundo jugador va retrasado 'ofs' (con doble ancho, 4 columnas = 8 color clocks)
    return (h, ancho, hh, int(par), d['ofs'], d['dbl'], mk, hp + (HPX if t in (1, 2, 9, 10, 8) else 0)), sh, d['cols']
TAB = {t: fila(t) for t in range(NT)}
for k, nm in enumerate(('OHGT', 'OWID', 'OHIT', 'OPAIR', 'OPOFS', 'OSIZE', 'OFRM', 'OHP')): tb(nm, [TAB[t][0][k] for t in range(NT)])
tb('OYMAX', [max(0, 31 - TAB[t][0][0]) for t in range(NT)])
emit('SHL: .byte ' + ','.join('<' + TAB[t][1][i] for t in range(NT) for i in range(4))); emit('SHH: .byte ' + ','.join('>' + TAB[t][1][i] for t in range(NT) for i in range(4)))
tb('OCOL2', ['$%02X' % TAB[t][2][0] for t in range(NT)]); tb('OCOL3', ['$%02X' % TAB[t][2][1] for t in range(NT)])
for t in T: assert TAB[t][2][0] & 15 >= 8 and TAB[t][2][1] & 15 >= 8, ('color oscuro: las balas no se verían', t)
emit('BULCOL = $%02X' % {1: 0x2E, 2: 0xFE, 3: 0x0E, 4: 0x0E, 5: 0x2E}[FASE])
emit('BOOMTAB_L: .byte <SH_BOOM0,<SH_BOOM1,<SH_BOOM2\nBOOMTAB_H: .byte >SH_BOOM0,>SH_BOOM1,>SH_BOOM2')
emit('SHIPCOL: .byte $0C,$46,$0E,$0E')
# puntos por tipo (unidades BCD, centenas BCD)
pts = {1: (0x50, 1), 2: (0x00, 2), 6: (0x50, 0), 7: (0x20, 0), 8: (0x00, 8), 9: (0x50, 2), 10: (0x00, 5), 11: (0x00, 5), 13: (0x50, 0), 15: (0x00, 0x15), 16: (0x00, 1)}
tb('PTSL', ['$%02X' % pts.get(t, (0, 0))[0] for t in range(NT)]); tb('PTSH', ['$%02X' % pts.get(t, (0, 0))[1] for t in range(NT)])
# ======================================================================= oleadas: coreografía comprobada contra el mapa
TYP = {'A': 1, 'B': 2, 'C': 9, 'D': 10, 'H': 8, 'G': 11, 'M': 12, 'N': 6, 'Z': 15}
dim = lambda t: (TAB[t][0][1], TAB[t][0][0])
lin = lambda v, a, b, w=12: (lambda t: (212 - v * t, 212 - v * t + w, a, b) if 212 - v * t > 36 else None)
def plantado(v, xp, n, a, b, w, atras=True):
    q = (212 - xp) / v
    return lambda t: (212 - v * t, 212 - v * t + w, a, b) if t < q else (xp, xp + w, a, b) if t < q + n else None if xp + 2 * (t - q - n) > 214 and atras else (xp + 2 * (t - q - n),) * 2 + (a, b) if atras else (xp - 3 * (t - q - n), xp - 3 * (t - q - n) + w, a, b) if xp - 3 * (t - q - n) > 36 else None
CAJA = {1: {'A': lin(2.3, 0, 30), 'H': plantado(1, 168, 420, 7, 22, 24), 'N': lin(.5, 0, 27, 8)},
        2: {'A': lin(1.5, 0, 31), 'B': lin(1, 0, 30, 8)},
        3: {'A': lin(1.75, 0, 31, 8), 'B': lin(1.5, 0, 30), 'C': lin(1.5, 0, 28, 24), 'D': lin(.75, 9, 21)},
        4: {'A': lin(.75, 0, 33, 8), 'B': lin(.5, 0, 30, 36), 'D': (lambda t: (192 - t / 2, 244 - t / 2, 6, 31) if t < 300 else None)},
        5: {'A': lin(2, 0, 31, 8), 'B': lin(.25, 10, 21, 16), 'C': plantado(2, 158, 160, 0, 31, 12, False), 'D': plantado(2, 178, 110, 9, 22, 12)}}[FASE]
HUECO = {1: 40, 2: 44, 3: 40, 4: 60, 5: 44}[FASE]; CUANTOS = {'A': 3, 'B': 2, 'C': 3, 'D': 2, 'H': 1, 'N': 2}
if FASE == 5: CUANTOS.update(B=1, D=1)
K = oleadas.Coreo(SO, FASE, {c: dim(TYP[c]) for c in 'ABC' if TYP[c] in T}, (24, 28)); W = []; fallos = []
for w in L.W:
    c, q = w[0], w[1]; dr = w[2] if len(w) > 2 else ''
    if q == 'Z': r = K.buzo(c)
    elif q == 'M': r = K.fijo(c, *dim(12))
    elif q == 'G':                                                     # el generador, justo delante de su barrera
        r = K.fijo(c, *dim(11), corre=(0, 1, -1, 2, -2, 3, 4))
    elif q in 'abc': r = K.baile(c, q.upper())
    elif FASE == 1 and q in 'BC': r = (c, [(0, 59, None, 0)])          # helicóptero y minador: en el cielo
    elif FASE == 4 and q == 'H':                                       # guardia coralino: agarrado al techo, en un tramo llano
        r = None
        for d in range(0, 26):
            t = [next(i for i in range(20) if not SO[c + d + k][i]) for k in range(43, 50)]
            if t[0] and len(set(t)) == 1 and not any(SO[c + d + k][i] for k in range(43, 49) for i in range(t[0], t[0] + 3)): r = (c + d, [(0, 42 + 8 * t[0], None, 0)]); break
    else: r = K.propio(c, q, CUANTOS[q], CAJA[q], HUECO)
    if r is None and q != q.upper(): r = K.baile(c, q.upper(), corre=(14, 16, 18, 20, -4, -6))
    if r is None: fallos.append(w); continue
    W.append((r[0], q.upper(), r[1], dr))
W.sort(key=lambda w: w[0]); V = []
for w in W:                                                            # ninguna oleada empieza antes de que acabe de salir la anterior
    if V:
        p = V[-1]; fin = p[0] + sum(m[0] for m in p[2]) / 8
        if w[0] <= fin: fallos.append(('tapada', w[0], w[1])); continue
    V.append(w)
W = V; print('oleadas: %d · sin sitio: %s' % (len(W), fallos)); print('  ' + ' '.join('%d%s%s' % (w[0], w[1], '' if w[2][0][2] is None else ':%s x%d' % (w[2][0][2], len(w[2]))) for w in W))
US = [n for n in oleadas.NOM if any(m[2] == n for w in W for m in w[2])]
emit('NWAVES = %d' % len(W)); assert len(W) <= 47
emit('WVCL: .byte ' + ','.join('<%d' % w[0] for w in W)); emit('WVCH: .byte ' + ','.join('>%d' % w[0] for w in W))
tb('WVTYP', [TYP[w[1]] for w in W]); tb('WVN', [len(w[2]) for w in W]); tb('WVDROP', [{'': 0, 'P': 3, 'S': 4}[w[3]] for w in W])
MM = [m for w in W for m in w[2]]; assert len(MM) < 256
tb('WVM', [sum(len(v[2]) for v in W[:i]) for i in range(len(W))])
tb('MR', [m[0] for m in MM]); tb('MY', [m[1] for m in MM]); tb('MP', [0 if m[2] is None else (1 + US.index(m[2])) | (0x80 if m[3] else 0) for m in MM])
N_, X_, Y_, I_, D_ = oleadas.bytes_trayectorias(US)
tb('TVN', N_ or [0])
sg = lambda v: v - 256 if v > 127 else v
tb('TVX', [v if not n else (sg(v) * 16 >> 8) & 255 for n, v in zip(N_, X_)] or [0]); tb('TVXF', [sg(v) * 16 & 255 for v in X_] or [0]); tb('TVY', [(sg(v) * 16 >> 8) & 255 for v in Y_] or [0]); tb('TVYF', [sg(v) * 16 & 255 for v in Y_] or [0]); tb('TV0', [0] + I_); tb('TVS', [212] + D_)
if os.environ.get('VOLCADO'):
    import json; json.dump(dict(W=[[w[0], w[1], w[2], w[3]] for w in W], SO=SO), open(os.environ['VOLCADO'], 'w'))
# ======================================================================= textos
emit('.align 64')
FT = font.text
top = ' 000000   RÉCORD 000000   K-91 ×3  F%d ' % FASE
emit('HUD_SC = 1\nHUD_HI = %d\nHUD_LV = %d' % (top.index('RÉCORD') + 7, top.index('×') + 1))
bot = ' CASCO ■■■   TORPEDO ▸      SONAR -   '
emit('HUD_CA = %d\nHUD_PW = %d\nHUD_SO = %d' % (bot.index('■'), bot.index('▸'), bot.index('SONAR') + 6))
bl(FT(top, 40), 40, 'TX_TOP'); bl(FT(bot, 40), 40, 'TX_BOT')
bl(FT(TX.AVISO[FASE - 1], 40, True), 40, 'TX_AV1'); bl(FT(TX.JEFES[FASE - 1], 40, True), 40, 'TX_AV2')
for i in range(3):
    assert len(TX.PATRON[FASE - 1][i]) <= 38; bl(FT(TX.PATRON[FASE - 1][i], 40, True), 40, 'TX_PA%d' % i)
bl(FT((' ' + TX.CORTO[FASE - 1]).ljust(34) + 'S-', 40), 40, 'TX_BJ'); emit('HUD_BJ = %d' % (len(TX.CORTO[FASE - 1]) + 3))
emit('TXPL: .byte <TX_PA0,<TX_PA1,<TX_PA2\nTXPH: .byte >TX_PA0,>TX_PA1,>TX_PA2')
def pagina(lab, tit, txt):
    assert len(tit) <= 20, tit
    o = FT(tit, 20, True)
    if txt.count('|') < 15: txt = '|' + txt
    for ln in txt.replace('«', "'").replace('»', "'").split('|'):
        assert len(ln) <= 38, ln
        for w in ln.upper():
            if w != '#': assert w in font.CODE, (w, ln)
        o += [64 + (40 - len(ln)) // 2 + 1] if ln else [64]
        o += [130 if ch == '#' else font.CODE[ch] for ch in ln.upper()] + [128]
    bl(o + [129], 40, lab)
    assert txt.count('|') < 16
nm = font.split_lines(TX.FASES[FASE - 1], 20)
pagina('PG_CARD', 'FASE %d' % FASE, TX.FASES[FASE - 1] + '|- ' + TX.SUBT[FASE - 1] + ' -|||' + TX.CARTA[FASE - 1])
pagina('PG_TELE', 'TELETIPO', TX.TELE[FASE - 1])
pagina('PG_CLR', 'CONTACTO ELIMINADO', TX.JEFES[FASE - 1] + '||' + ['FUERA DE COMBATE', 'PARADA SEGURA COMPLETADA', 'SEÑAL X66 EXTINGUIDA', 'EL GUARDIÁN DESCANSA', 'LA SEÑAL SE HA CERRADO'][FASE - 1] + '|||PUNTUACIÓN|#')
pagina('PG_OVER', 'GAME OVER', 'EL K-91 ZARYA NO RESPONDE||FASE %d - %s|||PUNTUACIÓN|#' % (FASE, TX.FASES[FASE - 1]) if len(TX.FASES[FASE - 1]) < 29 else '')
emit('DIG0 = %d\nCH_ARROW = %d\nCH_BLOCK = %d\nCH_MINUS = %d' % tuple(font.CODE[c] for c in '0▸■-'))
open(os.path.join(ROOT, 'src', 'g1data.s'), 'w').write('\n'.join(out) + '\n')
print('fase %d · columnas %d · oleadas %d' % (FASE, COLS, len(W)))
