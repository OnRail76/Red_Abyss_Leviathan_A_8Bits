#!/usr/bin/env python3
"""Red Abyss · música POKEY: instrumentos, tablas de afinación medidas y temas.
Genera src/musdata.s.  Canales: 0 synth principal · 1 bajo (distorsión C) · 2 batería · 3 eco/pad
(el 3 lo pisan los efectos y la sirena; el 2 lo pisan explosiones y muerte)."""
import math

CLK = 63921.0                       # reloj base NTSC de 64 kHz
NOMBRE = 'C C# D D# E F F# G G# A A# B'.split()

def midi(t):
    t = t.replace('b', '#') if False else t
    n, o = (t[:-1], int(t[-1]))
    return NOMBRE.index(n) + 12 * (o + 1)

def hz(m): return 440 * 2 ** ((m - 69) / 12)

# --- afinación (comprobada en el emulador midiendo los 256 valores de AUDF)
#   tono puro ($A): f = CLK / (2 (N+1))
#   distorsión C ($C): f = CLK / (15 (N+1)) cuando N no es múltiplo de 3 ni de 5 (si no, otro timbre)
BASE = 24                            # índice 0 de la tabla = C1 (MIDI 24)
NT = 80
def best(fn, ok):
    out = []
    for i in range(NT):
        f = hz(BASE + i)
        c = min(((abs(1200 * math.log2(fn(n) / f)), n) for n in range(256) if ok(n)))
        out.append(c)
    return out
PURA = best(lambda n: CLK / (2 * (n + 1)), lambda n: True)
ZUMB = best(lambda n: CLK / (15 * (n + 1)), lambda n: n % 3 and n % 5)

# --- instrumentos: ctl, tabla (0 puro, 1 zumbido, 2 fijo), N fijo, desliz por cuadro, envolvente, arpegio, vaivén
INS = {}
def ins(nombre, ctl, tab, env, arp=(0,), fix=0, sld=0, wob=0):
    INS[nombre] = dict(ctl=ctl, tab=tab, env=list(env), arp=list(arp), fix=fix, sld=sld & 255, wob=wob)
ins('pulso',   0xA0, 0, [11, 10, 9, 9, 8, 8, 7, 7, 6, 6, 5, 5, 4, 4, 3, 3, 2, 2, 1, 0])
ins('sierra',  0xA0, 0, [7, 9, 10, 10, 9, 9, 9, 8, 8, 8, 8, 7, 7, 7, 7, 6], wob=1)
ins('acmen',   0xA0, 0, [10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0], arp=(0, 3, 7))
ins('acmay',   0xA0, 0, [10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0], arp=(0, 4, 7))
ins('bajo',    0xC0, 1, [14, 13, 11, 10, 9, 8, 7, 6, 5, 4, 0])
ins('bajolar', 0xC0, 1, [13, 13, 12, 12, 11, 11, 11, 10, 10, 10, 10, 9])
ins('bombo',   0xC0, 2, [15, 14, 12, 10, 8, 6, 4, 2, 0], fix=26, sld=9)
ins('caja',    0x80, 2, [14, 12, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0], fix=10)
ins('charles', 0x80, 2, [7, 4, 2, 0], fix=1)
ins('abierto', 0x80, 2, [7, 6, 5, 4, 3, 3, 2, 2, 1, 0], fix=1)
ins('ecopul',  0xA0, 0, [5, 5, 4, 4, 4, 3, 3, 3, 2, 2, 2, 1, 1, 0])
ins('ecosie',  0xA0, 0, [3, 4, 5, 5, 4, 4, 4, 4, 3, 3, 3, 3, 3, 2], wob=1)
ins('padmen',  0xA0, 0, [2, 3, 4, 5, 5, 5, 5, 5, 4, 4, 4, 4], arp=(0, 3, 7, 12))
ins('padmay',  0xA0, 0, [2, 3, 4, 5, 5, 5, 5, 5, 4, 4, 4, 4], arp=(0, 4, 7, 12))
ins('campana', 0xA0, 0, [13, 10, 8, 7, 6, 5, 5, 4, 4, 3, 3, 3, 2, 2, 2, 1, 1, 0], arp=(0, 19, 12, 24))
ins('coro',    0xA0, 0, [1, 2, 3, 4, 5, 6, 7, 7, 7, 7, 6, 6, 6, 6, 6, 6, 5], arp=(0, 12, 7, 12), wob=1)
ins('piano',   0xA0, 0, [12, 10, 9, 8, 7, 7, 6, 6, 5, 5, 4, 4, 3, 3, 3, 2, 2, 2, 1, 1, 0])
ins('tom',     0xA0, 2, [13, 11, 9, 7, 6, 5, 4, 3, 2, 1, 0], fix=90, sld=6)
INAMES = list(INS)

# --- notación: compases de 16 semicorcheas; ficha = nota[:ranura] · '.' sigue · '-' calla
class Tema:
    def __init__(s, nombre, vel, ranuras):
        s.nombre, s.vel, s.ran = nombre, vel, ranuras     # ranuras: 4 canales x 4 instrumentos
        s.can = [[], [], [], []]
        s.bucle = 0
    def compas(s, c, txt):
        f = txt.split()
        assert len(f) == 16, (s.nombre, c, txt, len(f))
        s.can[c].append(f)
    def marca_bucle(s): s.bucle = len(s.can[0])

def cod(tema, c, tok):
    if tok == '.': return 0
    if tok == '-': return 1
    slot = 0
    if ':' in tok: tok, slot = tok.split(':'); slot = int(slot)
    if c == 2:                       # batería: letra = instrumento
        slot = 'KSHO'.index(tok); val = 2
    else:
        val = midi(tok) - BASE + 2
        assert 2 <= val < 64, tok
    return slot << 6 | val

# ---------------------------------------------------------------- utilidades de composición
def bajo_rueda(r, quinta, final=None):
    """bajo tecno rodando entre bombos: . r r r . r r r . r r r . r q r"""
    q = final or quinta
    return '. %s %s %s . %s %s %s . %s %s %s . %s %s %s' % (r, r, r, r, r, r, r, r, r, r, q, r)

def bateria(t):
    return {'main': 'K H O H S H O H K H O K S H O H',
            'fill': 'K H O H S H O H K S H S S S S S',
            'intro': 'K . H . K . H . K . H . K . H .',
            'hats': '. . H . . . O . . . H . . . O .',
            'medio': 'K . . . . . H . K . . . S . H .',
            'redob': 'S . S . S . S . S S S S S S S S',
            'duro': 'K H K H S H K H K H O K S H S S',
            'nada': '. . . . . . . . . . . . . . . .',
            'lento': 'K . . . . . H . S . . . . . H .',
            'lento2': 'K . . K . . H . S . . . K . H H',
            'rito': 'K . H . S . H . K K H . S . O .',
            'latido': 'K . K . . . H . K . K . . . H .',
            'latido2': 'K . K . S . H . K . K . S . H H',
            'carrera': 'K H K H S H K H K H K H S S S S'}[t]

def acordes(raiz, ran):
    return '%s:%d . %s:%d %s:%d . %s:%d . %s:%d %s:%d . %s:%d . %s:%d %s:%d . %s:%d' % ((raiz, ran) * 10)

def eco(tema, desde, hasta, retardo=3, mapa={0: 0, 1: 1}):
    """el canal 3 repite el canal 0 con 3 semicorcheas de retraso (eco de 'dotted eighth')"""
    plano = [t for comp in tema.can[0] for t in comp]
    for b in range(desde, hasta):
        fila = []
        for k in range(16):
            i = b * 16 + k - retardo
            t = plano[i] if i >= desde * 16 else '.'
            if t not in '.-':
                n, s = (t.split(':') + ['0'])[:2]
                t = '%s:%d' % (n, mapa.get(int(s), 0))
            fila.append(t)
        tema.can[3][b] = fila

# ================================================================ RED ABYSS
# Todo sale de una progresión de acordes: bajo, acompañamiento y melodía comparten armonía (la comprueba armonia()).
for _k in INS: INS[_k]['wob'] = 0                    # el vaivén de AUDF desafinaba la voz hasta un cuarto de tono
ins('voz',     0xA0, 0, [6, 9, 11, 11, 10, 10, 9, 9, 8, 8, 8, 7, 7, 7, 7, 6, 6, 6, 5, 5, 5, 4, 4, 4, 4, 3])
ins('flauta',  0xA0, 0, [3, 5, 7, 8, 9, 9, 9, 9, 8, 8, 8, 8, 7, 7, 7, 7, 6, 6, 6, 6, 5, 5, 5, 5, 4])
ins('pica',    0xA0, 0, [12, 10, 9, 8, 6, 5, 4, 3, 2, 1, 0])
ins('gota',    0xA0, 0, [5, 5, 4, 4, 3, 3, 2, 2, 1, 1, 0])
ins('pam',     0xA0, 0, [6, 6, 5, 4, 3, 2, 1, 0], arp=(0, 3, 7))
ins('paM',     0xA0, 0, [6, 6, 5, 4, 3, 2, 1, 0], arp=(0, 4, 7))
ins('sonar',   0xA0, 0, [7, 6, 5, 5, 4, 4, 3, 3, 3, 2, 2, 2, 2, 1, 1, 1, 1, 0])
ins('tuba',    0xC0, 1, [13, 12, 11, 10, 8, 6, 4, 2, 0])
ins('fondo',   0xC0, 1, [5, 7, 9, 10, 10, 9, 9, 9, 8, 8, 8, 8, 7])
ins('golpe',   0x80, 2, [13, 10, 7, 5, 3, 2, 1, 0], fix=60, sld=12)
INAMES[:] = list(INS)
V = '. . . . . . . . . . . . . . . .'
BAT = {'nada': V, 'pulso': 'K . . . . . . . . . . . . . . .', 'lat': 'K . . K . . . . . . . . . . . .',
       'paso': 'K . . . S . . . K . . . S . . .', 'paso2': 'K . . . S . . . K . . . S . S S', 'taller': 'K . O . . . O . S . O . . . O H', 'taller2': 'K . O . . . O . S . O . S . S S',
       'agua': 'K . . . . . H . . . K . . . H .', 'agua2': 'K . . . . . H . . . K . S . . S', 'boga': 'K . . . . . . . . S . . . . . .', 'boga2': 'K . . . . . . . . S . . K . S .',
       'epica': 'K . . K . . S . . . K . S . . .', 'epica2': 'K . . K . . S . . . K . S . S S',
       'polca': 'K . H . S . H . K . H . S . H .', 'polca2': 'K . H . S . H . K . S S S . S .', 'tres': 'K . . K . . S . K . . K . . S .', 'tres2': 'K . . K . . S . K . . S . . S S',
       'vals': 'K . . . . . S . K . . . S . . .', 'vals2': 'K . . . . . S . K . S . S . S S', 'losa': 'K . . . S . . . K . K . S . . .', 'losa2': 'K . . . S . . . K . K . S S S S',
       'caza': 'K . H H S . H H K . H H S . H H', 'caza2': 'K . H H S . H H K . S S S S S S'}
def nn(m): return NOMBRE[m % 12] + str(m // 12 - 1)
def ac(a):
    menor = a.endswith('m'); r = NOMBRE.index(a.rstrip('m')); return r, (3 if menor else 4), menor
def graves(a):
    """fundamental y quinta del bajo, siempre en C1-C#2, donde la distorsión C afina bien"""
    r = 24 + ac(a)[0]; q = r + 7 if r + 7 <= 37 else r - 5
    return nn(r), nn(q)
def mel(t, s=0):
    """'D5/6 C5/2 ...' -> 16 casillas"""
    o = []
    for x in t.split():
        n, l = x.split('/'); o += [n if n == '-' or not s else '%s:%d' % (n, s)] + ['.'] * (int(l) - 1)
    assert len(o) == 16, (t, len(o)); return ' '.join(o)
def bajo(a, est, s=0):
    r, q = graves(a); f = {'largo': 'r . . . . . . . . . . . . . . .', 'marcha': 'r . . . q . . . r . . . q . . .', 'tres': 'r . . r . . r . q . . q . . r .', 'motor': 'r . r . . . r . r . r . . . q .',
         'boga': 'r . . . . . q . . r . . . . . .', 'epica': 'r . . r . . r . . . q . r . . .', 'galope': 'r . r r r . r r q . q q r . r r', 'losa': 'r . . . r . . . q . q . r . . .', 'vals': 'r . . . . . q . r . . . q . . .'}[est]
    return ' '.join({'r': r, 'q': q}.get(x, x) + (':%d' % s if s and x != '.' else '') for x in f.split())
def terna(a, base=60):
    r, t, m = ac(a); n = [base + (r - base) % 12]; n += [n[0] + t, n[0] + 7]; return n
def acomp(a, est, base=55):
    """canal 3: ranura 1 = nota suelta, 2/3 = acorde menor/mayor"""
    if est == 'nada': return V
    n = terna(a, base); s = 2 if ac(a)[2] else 3
    if est in ('oom', 'contra', 'tres'):
        f = {'oom': '. . x . . . x . . . x . . . x .', 'contra': '. . . . x . . . . . . . x . . .', 'tres': '. . x . . x . . . . x . . x . .'}[est]
        return f.replace('x', '%s:%d' % (nn(n[0]), s))
    f = {'arpa': '0 . 1 . 2 . 1 . 0 . 1 . 2 . 1 .', 'ola': '0 . . 1 . . 2 . . 1 . . 0 . . .', 'campana': '2 . . . . . . . . . . . . . . .', 'rueda': '0 1 2 1 0 1 2 1 0 1 2 1 0 1 2 1'}[est]
    return ' '.join('%s:1' % nn(n[int(x)]) if x != '.' else x for x in f.split())
SON = lambda n: '%s:0 . . . . . . . . . . . . . . .' % n
RAN = lambda voz, b0='tuba', b1='fondo', extra='pica', extra2='abierto': [[voz, extra, 'pam', 'paM'], [b0, b1, b0, b0], ['bombo', 'caja', 'charles', extra2], ['sonar', 'gota', 'pam', 'paM']]
ARM = []                                               # (tema, compás, acorde) para la comprobación
def seccion(T, prog, voces, est_b, bat, est_a, sb=0, sm=0, sonar=None, base=55):
    P = prog.split()
    for i, a in enumerate(P):
        b = bat + '2' if i == len(P) - 1 and bat + '2' in BAT else bat
        c3 = SON(sonar) if sonar and i == 0 else acomp(a, est_a, base)
        ARM.append((T, len(T.can[0]), a))
        v = V if voces is None else (acomp(a, voces[1:], 60) if voces[0] == '@' else mel(voces.split('|')[i], sm))
        if voces is not None and voces[0] == '@': v = v.replace(':1', ':1')
        for c, x in enumerate((v, bajo(a, est_b, sb) if est_b else V, BAT[b], c3)): T.compas(c, x)

def fase1():          # HIELO · Re menor: marcha de la tripulación
    T = Tema('FASE1', (7, 7), RAN('voz'))
    seccion(T, 'Dm Dm Gm A', None, 'largo', 'pulso', 'ola', 1, sonar='D5'); T.marca_bucle()
    A = 'A4/6 F4/2 D4/4 F4/4|A4/6 A#4/2 A4/8|A#4/6 G4/2 D4/4 G4/4|F4/6 E4/2 D4/8|D5/6 C5/2 A#4/4 F4/4|C5/6 A#4/2 A4/8|G4/4 E4/4 C#4/4 E4/4|D4/12 -/4'
    B_ = 'D5/4 D5/2 C5/2 A#4/4 G4/4|A4/4 F4/4 D4/8|E4/4 A4/4 C#5/4 A4/4|D5/12 -/4|A#4/4 D5/2 C5/2 D5/4 A#4/4|A4/6 G4/2 F4/8|E4/6 F4/2 G4/4 C#4/4|D4/12 -/4'
    seccion(T, 'Dm Dm Gm Dm A# F A Dm', A, 'marcha', 'paso', 'oom')
    seccion(T, 'Gm Dm A Dm Gm Dm A Dm', B_, 'marcha', 'paso', 'arpa')
    seccion(T, 'Dm Dm Gm A', None, 'largo', 'lat', 'ola', 1, sonar='D5')
    return T
def fase2():          # CENTRAL · Mi menor: maquinaria a compás
    T = Tema('FASE2', (7, 6), RAN('voz'))
    seccion(T, 'Em C Am B', None, 'motor', 'taller', 'arpa', sonar='E5'); T.marca_bucle()
    A = 'E4/4 G4/4 B4/8|B4/2 A4/2 G4/2 F#4/2 E4/8|E4/4 G4/4 C5/8|A4/4 F#4/4 D4/8|B4/6 A4/2 G4/4 E4/4|C5/6 B4/2 G4/8|A4/4 B4/4 C5/4 A4/4|B4/4 F#4/4 D#4/8'
    B_ = 'C5/8 A4/8|B4/8 G4/8|A4/4 F#4/4 D#4/4 F#4/4|E4/16|G4/8 C5/8|B4/8 D5/8|C5/4 B4/4 A4/4 C5/4|B4/12 -/4'
    seccion(T, 'Em Em C D Em C Am B', A, 'motor', 'taller', 'oom')
    seccion(T, 'Am Em B Em C G Am B', B_, 'marcha', 'paso', 'arpa')
    return T
def fase3():          # ANOMALÍA · Do menor: arpa de burbujas y canto lento
    T = Tema('FASE3', (8, 8), RAN('flauta'))
    seccion(T, 'Cm G# Fm G', None, 'largo', 'nada', 'arpa', 1, sonar='C5'); T.marca_bucle()
    A = 'G4/12 F4/4|D#4/16|F4/8 G#4/8|G4/8 B3/8|C5/12 A#4/4|G4/16|C5/8 G#4/8|G4/8 D4/8'
    seccion(T, 'Cm G# Fm G Cm D# G# G', A, 'boga', 'boga', 'arpa')
    seccion(T, 'Cm G# Fm G', '@ola', 'largo', 'boga', 'campana', 1)
    return T
def fase4():          # CEMENTERIO DE PECIOS · Sol menor: canción marinera de ultratumba (3+3+3+3+2+2)
    T = Tema('FASE4', (8, 7), RAN('flauta', extra='piano'))
    seccion(T, 'Gm D', None, 'largo', 'pulso', 'campana', 1, sonar='G4'); T.marca_bucle()
    A = 'G4/3 A#4/3 D5/3 D5/3 C5/2 A#4/2|C5/6 A4/3 F4/7|A#4/3 D5/3 G5/3 F5/3 D5/2 C5/2|D5/12 -/4|D#5/3 D5/3 C5/3 A#4/3 A4/2 G4/2|A4/6 F#4/3 D4/7|F#4/3 G4/3 A4/3 C5/3 A4/2 F#4/2|G4/12 -/4'
    seccion(T, 'Gm F Gm D Cm D D Gm', A, 'boga', 'boga', 'ola')
    seccion(T, 'D# A# Cm D', '@ola', 'largo', 'boga', 'campana', 1)
    seccion(T, 'Gm F Gm D Cm D D Gm', A, 'boga', 'boga', 'arpa', sm=1)
    return T
def fase5():          # EL ABISMO · La menor: descenso y asalto
    T = Tema('FASE5', (7, 7), RAN('voz'))
    seccion(T, 'Am F Dm E', None, 'largo', 'lat', 'ola', 1, sonar='A4'); T.marca_bucle()
    A = 'A4/8 C5/8|C5/4 A4/4 F4/8|D5/8 A4/4 F4/4|E4/8 G#4/8|C5/4 B4/4 A4/8|G4/4 C5/4 E5/8|D5/4 C5/4 A4/4 F4/4|E4/4 G#4/4 B4/8'
    B_ = 'E5/6 D5/2 C5/4 A4/4|C5/4 F4/4 A4/8|D5/4 A4/4 F4/4 A4/4|G#4/4 B4/4 E5/8'
    seccion(T, 'Am F Dm E Am C Dm E', A, 'epica', 'epica', 'contra')
    seccion(T, 'Am F Dm E', '@rueda', 'epica', 'epica', 'campana')
    seccion(T, 'Am F Dm E', B_, 'epica', 'epica', 'arpa')
    return T
def jefe1():          # K-88 · Re menor: danza rusa al doble de paso
    T = Tema('JEFE1', (5, 5), RAN('voz')); T.marca_bucle()
    A = 'D4/2 E4/2 F4/2 G4/2 A4/4 A4/4|A4/2 A#4/2 A4/2 G4/2 E4/8|F4/2 G4/2 A4/4 D5/4 A4/4|C#5/4 A4/4 E4/8|D5/4 A#4/2 D5/2 G4/8|A4/4 F4/2 A4/2 D4/8|E4/2 F4/2 G4/2 E4/2 C#4/4 E4/4|D4/4 F4/4 D4/4 -/4'
    seccion(T, 'Dm A Dm A Gm Dm A Dm', A, 'marcha', 'polca', 'oom')
    seccion(T, 'A# F Gm A', '@arpa', 'marcha', 'polca', 'contra')
    return T
def jefe2():          # NERPA-7 · Mi menor: martillo en 3+3+2
    T = Tema('JEFE2', (6, 6), RAN('pica')); T.marca_bucle()
    A = 'E4/3 G4/3 B4/2 E4/3 G4/3 B4/2|D5/3 B4/3 G4/2 E4/8|C5/3 B4/3 G4/2 E4/3 G4/3 C5/2|B4/3 F#4/3 D#4/2 B3/8|E5/3 D5/3 B4/2 G4/3 B4/3 G4/2|C5/3 B4/3 A4/2 E4/8|G4/3 C5/3 D5/2 E5/3 C5/3 G4/2|F#4/3 A4/3 F#4/2 D#4/3 F#4/3 B4/2'
    seccion(T, 'Em Em C B Em Am C B', A, 'tres', 'tres', 'tres')
    seccion(T, 'Am Em C B', '@arpa', 'tres', 'tres', 'campana')
    return T
def jefe3():          # X66 · Do menor: danza coja
    T = Tema('JEFE3', (6, 7), RAN('voz')); T.marca_bucle()
    A = 'C5/6 G4/2 D#4/8|C5/6 G#4/2 F4/8|D5/6 B4/2 G4/4 F4/4|D#4/4 G4/4 C5/8|D#5/6 C5/2 G#4/8|A#4/6 G4/2 D#4/8|F4/4 G#4/4 C5/4 G#4/4|G4/4 B4/4 D5/8'
    seccion(T, 'Cm Fm G Cm G# D# Fm G', A, 'vals', 'vals', 'arpa')
    return T
def jefe4():          # ZOMBIE DEL MAR · Sol menor: marcha de losas, lenta y pesada
    T = Tema('JEFE4', (8, 8), RAN('voz')); T.marca_bucle()
    A = 'G4/2 -/2 G4/2 A4/2 A#4/4 G4/4|D5/6 C5/2 A#4/4 G4/4|D#5/4 A#4/4 G4/4 A#4/4|D5/4 A4/4 F#4/8|D#5/6 D5/2 C5/4 G4/4|D5/6 C5/2 A#4/8|A4/4 C5/4 A4/4 F#4/4|G4/12 -/4'
    seccion(T, 'Gm Gm D# D Cm Gm D Gm', A, 'losa', 'losa', 'contra')
    seccion(T, 'Gm D# Cm D', '@rueda', 'losa', 'losa', 'campana')
    return T
def jefe5():          # LEVIATÁN · La menor: galope final
    T = Tema('JEFE5', (5, 6), RAN('voz')); T.marca_bucle()
    A = 'A4/4 E4/2 A4/2 C5/4 B4/2 A4/2|E5/6 D5/2 C5/4 A4/4|C5/4 A4/2 C5/2 F5/8|E5/4 B4/4 G#4/8|F5/4 D5/2 F5/2 A4/8|E5/4 C5/2 E5/2 A4/8|D5/2 C5/2 B4/4 G#4/4 B4/4|A4/12 -/4'
    seccion(T, 'Am Am F E Dm Am E Am', A, 'galope', 'caza', 'oom')
    seccion(T, 'F G Am E', '@rueda', 'galope', 'caza', 'campana')
    return T
def intro():          # título: sonar y tema de Volkov (Re menor, lento)
    T = Tema('INTRO', (8, 8), RAN('flauta'))
    P = 'Dm C Dm F Gm Dm A A'
    m = 'D4/6 F4/2 A4/8|G4/4 F4/4 E4/8|F4/6 A4/2 D5/8|C5/4 A#4/4 A4/8|A#4/6 A4/2 G4/4 D4/4|F4/4 E4/4 D4/8|E4/4 F4/4 G4/4 E4/4|A4/12 -/4'
    seccion(T, 'Dm Dm', None, 'largo', 'nada', 'ola', 1, sonar='D5'); T.marca_bucle()
    seccion(T, P, m, 'largo', 'nada', 'ola', 1)
    seccion(T, P, m, 'marcha', 'paso', 'arpa', sm=1)
    return T
def final():          # la tripulación vuelve a casa: Re mayor, sereno
    T = Tema('FINAL', (11, 11), RAN('flauta', extra='piano'))
    P = 'D A Bm G D G A D'
    m = 'F#4/6 E4/2 D4/8|E4/8 C#4/4 A3/4|D4/6 F#4/2 B4/4 A4/4|G4/12 -/4|F#4/6 A4/2 D5/8|B4/4 D5/4 G4/4 B4/4|A4/8 E4/4 C#4/4|D4/12 -/4'
    seccion(T, 'D A', None, 'largo', 'nada', 'arpa', 1, sonar='D5'); T.marca_bucle()
    seccion(T, P, m, 'largo', 'nada', 'arpa', 1)
    seccion(T, P, m, 'marcha', 'pulso', 'arpa', sm=1)
    return T

def tope(tab):
    """entradas de la tabla de afinación que hacen falta"""
    m = 0
    for T in TEMAS:
        for c in (0, 1, 3):
            for comp in T.can[c]:
                for x in comp:
                    if x in '.-': continue
                    n, k = (x.split(':') + ['0'])[:2]; i = INS[T.ran[c][int(k)]]
                    if i['tab'] == tab: m = max(m, midi(n) - BASE + max(i['arp']) + 1)
    return m

def armonia():
    """toda nota de bajo y acompañamiento es del acorde; las de melodía son de la escala, y del acorde (o su séptima) en los tiempos 1 y 3"""
    mal = tot = 0
    for T, b, a in ARM:
        r, t, m = ac(a); ch = {r, (r + t) % 12, (r + 7) % 12}; tonic = {'1': 2, '2': 4, '3': 0, '4': 7, '5': 9}.get(T.nombre[-1], 2)
        esc = {(tonic + x) % 12 for x in ((0, 2, 4, 5, 7, 9, 11) if T.nombre == 'FINAL' else (0, 2, 3, 5, 7, 8, 10))} | ch
        for c in (0, 1, 3):
            for k, x in enumerate(T.can[c][b]):
                if x in '.-': continue
                p = midi(x.split(':')[0]) % 12; tot += 1
                if c == 0: ok = p in esc and (k % 8 or p in ch or p == (r + 10) % 12)
                else: ok = p in ch
                if not ok: mal += 1; print('!! fuera de armonía', T.nombre, 'compás', b, 'canal', c, 'casilla', k, x, a)
    print('armonía: %d notas, %d fuera' % (tot, mal))

import os
FASE = int(os.environ.get('RAFASE', '1'))
TODOS = {1: (fase1, jefe1), 2: (fase2, jefe2), 3: (fase3, jefe3), 4: (fase4, jefe4), 5: (fase5, jefe5)}
if os.environ.get('V6TEMAS'):
    EXTRA = {'intro': intro, 'final': final, 'jefe': jefe1}
    TEMAS = [EXTRA[n]() for n in os.environ['V6TEMAS'].split(',')]
else: TEMAS = [f() for f in TODOS[FASE]]
# solo se guardan los instrumentos que se usan
for T in TEMAS:
    for c in range(4):
        us = {('KSHO'.index(x) if c == 2 else int((x.split(':') + ['0'])[1])) for comp in T.can[c] for x in comp if x not in '.-'}
        T.ran[c] = [n if i in us else T.ran[c][min(us)] for i, n in enumerate(T.ran[c])] if us else [T.ran[0][0]] * 4
_u = [n for n in INAMES if any(n in q for T in TEMAS for q in T.ran)]
INAMES[:] = _u

# ---------------------------------------------------------------- salida
def main():
    L = ['; generado por tools/musica.py · no editar', '']
    pats, pid = [], {}
    temas = []
    for T in TEMAS:
        n = len(T.can[0])
        assert all(len(c) == n for c in T.can), T.nombre
        compases = []
        for b in range(n):
            fila = []
            for c in range(4):
                p = tuple(cod(T, c, t) for t in T.can[c][b])
                if p not in pid: pid[p] = len(pats); pats.append(p)
                fila.append(pid[p])
            compases.append(fila)
        temas.append((T, compases))
    assert len(pats) < 256
    # tablas de afinación (con hueco para arpegios)
    L.append('MUS_PURA: .byte ' + ','.join('$%02X' % n for c, n in PURA[:tope(0)]))
    L.append('MUS_ZUMB: .byte ' + ','.join('$%02X' % n for c, n in ZUMB[:tope(1)]))
    # aviso de sonar y sirena de los jefes, en el tono de la fase
    t = {1: 62, 2: 64, 3: 60, 4: 67, 5: 57}[FASE] - BASE
    for n, v in (('SONF', t + 24), ('SIRA', t), ('SIRB', t + 7)): L.append('%s = $%02X' % (n, PURA[v][1]))
    # instrumentos
    env, arp, eo, ao = [], [], [], []
    for k in INAMES:
        i = INS[k]
        def mete(tab, v):
            for q in range(len(tab) - len(v) + 1):
                if tab[q:q + len(v)] == v: return q
            tab += v; return len(tab) - len(v)
        eo.append(mete(env, i['env'])); ao.append(mete(arp, i['arp']))
    assert len(env) < 256 and len(arp) < 256
    def row(nm, vals): L.append('%s: .byte %s' % (nm, ','.join('$%02X' % v for v in vals)))
    row('MI_CTL', [INS[k]['ctl'] for k in INAMES])
    row('MI_TAB', [INS[k]['tab'] for k in INAMES])
    row('MI_FIX', [INS[k]['fix'] for k in INAMES])
    row('MI_SLD', [INS[k]['sld'] for k in INAMES])
    row('MI_ENV', eo)
    row('MI_ENVL', [len(INS[k]['env']) - 1 for k in INAMES])
    row('MI_ARP', ao)
    row('MI_ARPL', [len(INS[k]['arp']) for k in INAMES])
    row('MI_WOB', [INS[k]['wob'] for k in INAMES])
    row('MUS_ENVT', env)
    row('MUS_ARPT', arp)
    # patrones
    L.append('MUS_PATLO: .byte ' + ','.join('<MP%d' % i for i in range(len(pats))))
    L.append('MUS_PATHI: .byte ' + ','.join('>MP%d' % i for i in range(len(pats))))
    for i, p in enumerate(pats): L.append('MP%d: .byte %s' % (i, ','.join('$%02X' % v for v in p)))
    # temas
    for k, (T, comp) in enumerate(temas):
        L.append('MUS_T%d: .byte %s' % (k, ','.join('%d' % v for f in comp for v in f)))
        L.append('MUS_T%d_INS: .byte %s' % (k, ','.join('%d' % INAMES.index(x) for c in T.ran for x in c)))
    row('MUS_LEN', [len(c) for T, c in temas])
    row('MUS_LOOP', [T.bucle for T, c in temas])
    row('MUS_SPD0', [T.vel[0] - 1 for T, c in temas])
    row('MUS_SPD1', [T.vel[1] - 1 for T, c in temas])
    L.append('MUS_TLO: .byte ' + ','.join('<MUS_T%d' % k for k in range(len(temas))))
    L.append('MUS_THI: .byte ' + ','.join('>MUS_T%d' % k for k in range(len(temas))))
    L.append('MUS_ILO: .byte ' + ','.join('<MUS_T%d_INS' % k for k in range(len(temas))))
    L.append('MUS_IHI: .byte ' + ','.join('>MUS_T%d_INS' % k for k in range(len(temas))))
    L.append('MUS_BASE = %d' % BASE)
    open('src/musdata.s', 'w').write('\n'.join(L) + '\n')
    tam = len(pats) * 16 + sum(len(c) * 4 for T, c in temas) + 2 * NT + len(env) + len(arp)
    for T, c in temas:
        bpm = 3600 / (sum(T.vel) / 2 * 4) * 59.94 / 60
        print('%s: %d compases (bucle desde %d) · %.0f BPM · %.0f s' % (T.nombre, len(c), T.bucle, bpm, len(c) * 16 * sum(T.vel) / 2 / 59.94))
    print('patrones %d · datos de música ~%d bytes' % (len(pats), tam))
    # notas usadas y su desafinación
    usadas = {}
    for T in TEMAS:
        for c in (0, 1, 3):
            for comp in T.can[c]:
                for t in comp:
                    if t in '.-': continue
                    n = t.split(':')[0]; m = midi(n)
                    tab = ZUMB if c == 1 else PURA
                    usadas[(c == 1, n)] = round(tab[m - BASE][0])
    peor = sorted(((v, k) for k, v in usadas.items()), reverse=True)[:6]
    print('mayor desafinación (cents):', ', '.join('%s %s %d' % ('bajo' if b else 'synth', n, v) for v, (b, n) in peor))

if __name__ == '__main__':
    main(); armonia()
