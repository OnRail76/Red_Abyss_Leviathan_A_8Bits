#!/usr/bin/env python3
"""RED ABYSS · intro/título (RACINE=1) y final (RACINE=2): logo y sónar, ascenso y páginas de texto (dibujos en gfx/portada.py)"""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [os.path.join(ROOT, 'gfx'), os.path.join(ROOT, 'tools')]
import numpy as np
import font
from atpic import tobytes
import portada as PT
C = int(os.environ.get('RACINE', '1')); os.makedirs('build/cine', exist_ok=True)
o = []
def tb(l, v):
    v = list(v); o.append(l + ':')
    for i in range(0, len(v), 32): o.append('    .byte ' + ','.join('$%02X' % x for x in v[i:i + 32]))
def rle(d):
    """0 fin · 1-127 literales · 128-255 repite (n-126) veces el byte siguiente"""
    r, i, lit = bytearray(), 0, bytearray()
    def suelta():
        while lit: r.append(min(127, len(lit))); r.extend(lit[:127]); del lit[:127]
    while i < len(d):
        n = 1
        while i + n < len(d) and n < 129 and d[i + n] == d[i]: n += 1
        if n >= 3 or (n == 2 and not lit): suelta(); r += bytes((n + 126, d[i])); i += n
        else: lit.append(d[i]); i += 1
    suelta(); r.append(0); return bytes(r)
def paquete(l, d): tb(l, rle(bytes(d)))
if C == 1:
    paquete('ZPIC', tobytes(PT.titulo())); P = PT.pal_titulo()
    tb('PALBK', [p[0] for p in P] + [0]); tb('PAL0', [p[1] for p in P] + [0]); tb('PAL1', [p[2] for p in P] + [0x0E]); tb('PAL2', [p[3] for p in P] + [0])
    o.append('NBANDS = %d' % len(P))
    # listas de los sectores 0-63 (los otros 64 son su giro de 180 grados): número y un byte por celda
    #   nibble alto = píxeles que toca · nibble bajo = salto, según DELT (15 = el salto va en el byte siguiente); bit 7 del salto = cambia de fila
    S = [dict() for _ in range(64)]
    for y in range(64, 158):
        for x in range(48, 112):
            k = PT.sector(x, y)
            if k is not None and k < 64: q = (y - 64) * 40 + x // 4; S[k][q] = S[k].get(q, 0) | 8 >> (x % 4)
            assert k is None or PT.sector(159 - x, 221 - y) == (k + 64) % 128
    from collections import Counter
    ent, cu = [], Counter()
    for d in S:
        v, a = [], 0
        for q in sorted(d):
            m = d[q]
            while q - a > 127: v.append((0, 120)); a += 120
            j = (q - a) | (0x80 if q // 40 != a // 40 else 0); v.append((m, j)); cu[j] += 1; a = q
        ent.append(v)
    D = [k for k, n in cu.most_common(15)]; L = []
    for v in ent:
        assert len(v) < 128; w = [len(v)]
        for m, j in v: w += [m << 4 | D.index(j)] if j in D else [m << 4 | 15, j]
        L.append(w)
    pos = 0; ps = []
    for v in L: ps.append(pos); pos += len(v)
    tb('DELT', D); tb('SECT', sum(L, [])); o.append('SECL: .byte ' + ','.join('<(SECT+%d)' % q for q in ps)); o.append('SECH: .byte ' + ','.join('>(SECT+%d)' % q for q in ps))
    tb('MASN', [sum((3 << 2 * i) for i in range(4) if m >> i & 1) for m in range(16)]); tb('MASR', [sum((3 << 2 * (3 - i)) for i in range(4) if m >> i & 1) for m in range(16)])
    R = []
    for q in PT.retratos():
        a = np.zeros((28, 28), int); a[:, 0] = a[:, 27] = 1; a[:, 2:26] = q; R.append(tobytes(a))
    paquete('ZRET', b''.join(R)); o.append('NRET = 196')
    fi = [PT.FICHAS[k] for k in range(6)]
    tb('FICL', [(0x7010 + (y + 1) * 40 + bx) & 255 for bx, y in fi]); tb('FICH', [(0x7010 + (y + 1) * 40 + bx) >> 8 for bx, y in fi])
    import math
    bs, bx, by = [], [], []
    for g, r in PT.BLIP:
        t = math.radians(g); x = PT.CX + r * math.sin(t) / PT.A; y = PT.CY - r * math.cos(t); bs.append(PT.sector(int(x), int(y))); bx.append(48 + round(x) - 3); by.append(round((24 + y) / 2) - 2)
    tb('BSEC', bs + [64]); tb('BLX', bx); tb('BLY', by); assert bs == sorted(bs)
else:
    cam = np.array([0, 1, 3, 2])                                       # el 2 del dibujo va en PF2 (color por línea, detrás de la nave)
    paquete('ZCIELO', tobytes(cam[PT.cielo()]) + tobytes(cam[PT.ojo()]))
    r = PT.rayos(); paquete('ZRAY', b''.join(tobytes(np.array([[cam[r[16 + x - f]] for x in range(320)]])) for f in range(4)) + bytes(40))
    bk, p2 = PT.colores_final(); ad = []
    for y in range(PT.CIELO): ad.append(0x7010 + 40 * y)
    for y in range(PT.AGUA): s_ = int(y * .53); ad.append(0x9600 + (s_ & 3) * 80 + 40 - (s_ >> 2) if y < 300 else 0x9740)
    for y in range(PT.OJO): ad.append(0x7010 + 40 * (PT.CIELO + y))
    ad += [0x9740] * 20; assert len(ad) == len(bk) == PT.TOTAL
    paquete('ZTLO', [v & 255 for v in ad]); paquete('ZTHI', [v >> 8 for v in ad]); paquete('ZTBK', bk); paquete('ZTP2', p2)
    o.append('TOP0 = %d\nFINOJO = %d' % (PT.TOTAL - 160, PT.CIELO + PT.AGUA - 160))
    Z = PT.ZARYA; assert all(len(l) == 32 for l in Z), [len(l) for l in Z]
    ton = [0x06] * 5 + [0x0A, 0x0A, 0x08, 0x08, 0x08, 0x08, 0x08, 0x06, 0x06, 0x06, 0x0C, 0x0C, 0x0A, 0x0A, 0x08, 0x08, 0x08, 0x06, 0x06, 0x04, 0x04, 0x02, 0x02]
    est = range(len(Z))
    for k in range(4): tb('SUB%d' % k, [int(''.join('1' if c == '#' else '0' for c in Z[f][k * 8:k * 8 + 8]), 2) for f in est])
    tb('SUBM', [(0xC0 if '*' in Z[f] else 0) | (0x3F if f == 19 else 0) for f in est]); tb('SUBTON', [ton[f] for f in est])
    o.append('SUBN = %d' % len(est))
def pagina(lab, tit, txt):
    assert len(tit) <= 20, tit
    q = font.text(tit, 20, True)
    if txt.count('|') < 15: txt = '|' + txt
    for ln in txt.split('|'):
        assert len(ln) <= 38, ln
        for w in ln.upper(): assert w == '#' or w in font.CODE, (w, ln)
        q += [64 + (40 - len(ln)) // 2 + 1] if ln else [64]
        q += [130 if ch == '#' else font.CODE[ch] for ch in ln.upper()] + [128]
    q.append(129); o.append(lab + ':'); 
    for i in range(0, len(q), 32): o.append('    .byte ' + ','.join(str(v) for v in q[i:i + 32]))
if C == 1:
    pagina('PG0', 'ATLÁNTICO NORTE 1984', 'DURANTE UN EJERCICIO ENCUBIERTO,|EL K-91 ZARYA DESAPARECE|DE LAS PANTALLAS SOVIÉTICAS.||EL CAPITÁN ALEKSÉI VOLKOV|HA DESOBEDECIDO LA ORDEN DE VOLVER.||SU SONAR HA CAPTADO UNA SECUENCIA|DE PULSOS DEMASIADO PRECISA|PARA SER UNA BALLENA O UNA ROCA.')
    pagina('PG1', 'ORDEN DE CAZA', 'OCCIDENTE LO CREE UN RENEGADO.|MOSCÚ HA ENVIADO UN INTERCEPTOR.||A BORDO: VOLKOV AL MANDO,|LA DOCTORA SOKOLOVA, DE POLIZÓN,|KOROLEV EN MÁQUINAS, ORLOV AL SONAR|Y MICHI, EL GATO DEL BARCO.||LA SEÑAL VIENE DE ABAJO.|SIEMPRE DE MÁS ABAJO.')
    pagina('PG2', 'MANDOS', 'PALANCA: MOVER EL ZARYA|FIRE: TORPEDOS   START: PAUSA|DOS TOQUES DE FIRE O BARRA: SONAR||ROJA (T): MEJOR TORPEDO|VERDE (CRUZ): REPARA EL CASCO|AZUL (ONDA): CARGA EL SONAR||MICHI EN SU ESCAFANDRA:|CASCO ENTERO Y 5000 PUNTOS||DISPARA A LO QUE BRILLA.|SI UN CARRIL DESTELLA, SAL DE ÉL.')
else:
    pagina('PG0', 'LA SEÑAL CALLA', 'EL OJO SE CIERRA.|NO HA SIDO DESTRUIDO:|VUELVE A DORMIR.||EL FARO SIGUE EN SU SITIO|Y LA CAVIDAD, SELLADA.||VOLKOV: DESTRUIR|NO SIEMPRE ES VENCER.')
    pagina('PG1', 'RUMBO ARRIBA', 'EL K-91 SUELTA LASTRE Y SUBE.|TODA LA TRIPULACIÓN, A SALVO.||SOKOLOVA QUEMA EL EXPEDIENTE X66.|ORLOV APAGA EL SONAR.||MICHI DUERME ENCIMA,|DONDE ESTÁ CALENTITO.||Y MUY ABAJO, UN PULSO.|SOLO UNO.')
    pagina('PG2', 'RED ABYSS LEVIATHAN', 'EL ABISMO ALIEN||HISTORIA, DISEÑO Y DIRECCIÓN|TONY C. WARE||PROGRAMA Y ASISTENCIA|CLAUDE||GATO DE A BORDO|MICHI||2026 - TONY C. WARE||PUNTUACIÓN FINAL|#')
o.append('    .align 64')
if C == 1:
    for i, t in enumerate(('BUSCANDO ANOMALÍAS...', 'CONTACTO 1: INTERCEPTOR K-88', 'CONTACTO 2: CENTRAL NERPA-7', 'CONTACTO 3: ANOMALÍA X66', 'CONTACTO 4: ZOMBIE DEL MAR', 'CONTACTO 5: LEVIATÁN', 'CONTACTO 6: MICHI. ES DE LOS NUESTROS')): o.append('CON%d: .byte ' % i + ','.join(str(v) for v in font.text(t, 40, True)))
else:
    o.append('TXV: .byte ' + ','.join(str(v) for t in ('VUELVES A CASA...', 'PERO UNA PARTE DE TI', 'ESTÁ EN ESE ABISMO...', 'PARA SIEMPRE...') for v in font.text(t, 40, True)))
for i, t in enumerate(('◂ VETERANO ▸', '◂ ABISAL ▸')): o.append('DIF%d: .byte ' % i + ','.join(str(v) for v in font.text(t, 40, True)))
def ln(l, t): o.append('%s: .byte ' % l + ','.join(str(v) for v in font.text(t, 40, True)))
ln('TXFI', 'PULSA FIRE'); ln('TXAU', 'EL ABISMO ALIEN - 2026 TONY C. WARE'); ln('TXIN', 'CASCO INDESTRUCTIBLE'); ln('TXHI', 'RÉCORD 000000')
o.append('HIOF = %d\nDIG0 = %d' % ('RÉCORD 000000'.center(40).index('0'), font.CODE['0']))
o.append('    .align 1024\nFONT:'); fb = font.font_bytes()[:512]
for i in range(0, 512, 32): o.append('    .byte ' + ','.join(str(v) for v in fb[i:i + 32]))
open('build/cine/cinedata.s', 'w').write('\n'.join(o) + '\n')
