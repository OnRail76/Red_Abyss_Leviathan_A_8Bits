"""RED ABYSS · los cinco recorridos. Lienzo de 4 px x 8 líneas por carácter, 20 filas; cada píxel lleva si es sólido.
Terreno por perfiles (altura en filas por columna), obstáculos y adornos alineados a carácter."""
import math, random
from canvas import C
from conv import fix
from jefes import shade, poly, tube, ring, star

class Nivel:
    def __init__(s, cols, semilla):
        s.cols = cols; s.p = [['.'] * (cols * 4) for _ in range(160)]; s.solid = [[False] * (cols * 4) for _ in range(160)]
        s.r = random.Random(semilla); s.tope = 0; s.zonas = []; s.bajo = 3
    def put(s, t, col, row, solid=True, over=True):
        """pega un lienzo (múltiplo de 4x8) en columna/fila"""
        for y in range(t.h):
            for x in range(t.w):
                Y, X = row * 8 + y, col * 4 + x
                if 0 <= Y < 160 and 0 <= X < s.cols * 4 and t.p[y][x] != '.':
                    if not over and s.solid[Y][X]: continue
                    s.p[Y][X] = t.p[y][x]; s.solid[Y][X] = solid
    def huecos(s, c, extra=None):
        g = []; r = 0
        so = [sum(s.solid[r * 8 + y][c * 4 + x] or bool(extra and extra(c * 4 + x, r * 8 + y)) for y in range(8) for x in range(4)) >= 6 for r in range(20)]
        while r < 20:
            if not so[r]:
                a = r
                while r < 20 and not so[r]: r += 1
                g.append((a, r))
            else: r += 1
        return g
    def pasa(s, c0, c1, extra, tope=0):
        """¿queda un paso de 5 filas o más, continuo, entre las columnas c0 y c1?"""
        prev = None
        for c in range(max(0, c0), min(s.cols, c1)):
            ok = [(max(a, tope), b) for a, b in s.huecos(c, extra) if b - max(a, tope) >= 5]
            if prev is not None: ok = [(a, b) for a, b in ok if any(min(b, d) - max(a, e) >= 3 for e, d in prev)]
            if not ok: return False
            prev = ok
        return True
    def abierta(s, a, b=None):
        """zonas de combate: sin obstáculos y con el techo y el suelo bajos, para que quepan las formaciones"""
        return any(a < q and (b or a) >= p for p, q in s.zonas)
    def pon(s, t, col, row, mueve=False, over=True, siempre=False):
        """obstáculo sólido: solo si deja paso; los flotantes pueden subir o bajar hasta 4 filas"""
        if not siempre and s.abierta(col - 2, col + t.w // 4 + 2): return False
        for d in (0, -1, 1, -2, 2, -3, 3, -4, 4) if mueve else (0,):
            r = row + d; X0, Y0 = col * 4, r * 8
            f = lambda x, y: 0 <= x - X0 < t.w and 0 <= y - Y0 < t.h and t.p[y - Y0][x - X0] != '.'
            if s.pasa(col - 3, col + t.w // 4 + 4, f, s.tope): s.put(t, col, r, True, over); s.ult = r; return True
        s.fuera = getattr(s, 'fuera', 0) + 1
        return False
    def libre(s, col, row, w, h):
        return all(not s.solid[y][x] and s.p[y][x] == '.' for y in range(max(0, row * 8), min(160, (row + h) * 8)) for x in range(col * 4, min(s.cols * 4, (col + w) * 4)))
    def terreno(s, prof, tex, abajo=True):
        """prof(c) = altura en filas en el borde izquierdo de la columna c (enteros, saltos de ±1 como mucho)"""
        P = [min(int(round(prof(c))), s.bajo if s.abierta(c) and prof(c) > 0 else 99) for c in range(s.cols + 1)]
        for c in range(s.cols - 1, 0, -1): P[c] = min(P[c], P[c + 1] + 1)
        for c in range(s.cols):
            P[c + 1] = max(P[c] - 1, min(P[c] + 1, P[c + 1]))
        for c in range(s.cols):
            a, b = P[c] * 8, P[c + 1] * 8
            for x in range(4):
                h = a + (b - a) * (x + .5) / 4 if a != b else a
                if a == b == 0: continue
                for d in range(int(h)):
                    y = 159 - d if abajo else d
                    dep = h - d                       # profundidad desde la superficie
                    v = tex(c * 4 + x, y, dep, (b > a) - (b < a))
                    s.p[y][c * 4 + x] = v; s.solid[y][c * 4 + x] = True
        s.ultimo = P
        return P

def seg(pts):
    """perfil por tramos lineales [(col, alt), ...]"""
    def f(c):
        for (a, u), (b, v) in zip(pts, pts[1:]):
            if a <= c <= b: return u + (v - u) * (c - a) / max(1, b - a)
        return pts[-1][1]
    return f

def adornos(n, lista, dens, rmin=3, rmax=16, desde=10, hasta=None, solid=False, cada=6):
    hasta = hasta or n.cols - 8
    for c in range(desde, hasta, cada):
        if n.r.random() < dens:
            t = n.r.choice(lista); r = n.r.randint(rmin, rmax); c2 = c + n.r.randint(0, 3)
            if n.libre(c2, r, t.w // 4, t.h // 8): n.put(t, c2, r, solid)

# ------------------------------------------------------------------ FASE 1
def fase1():
    COLS, AR = 860, 812
    n = Nivel(COLS, 1); n.tope = 5; n.zonas = [(262, 350), (425, 572), (608, 690), (722, 812)]; n.bajo = 5
    def hielo(x, y, d, s):
        if d <= 2: return '3'
        k = (x * 2 + y) % 32
        if d <= 7: return '2' if (x + y // 2) % 8 < 6 else '3'
        return '2' if k < 9 else '1' if (x * 2 - y) % 32 < 13 else '2' if (x + y) % 4 == 0 else '1'
    def lecho(x, y, d, s):
        if d <= 2: return '2'
        return '1' if (x + (y // 4) * 3) % 8 < (6 if d < 16 else 7) else '.'
    # hielo: mar abierto 0-150 · banquisa 150-400 · mar abierto 410-560 · cañón de hielo 570-812
    hi = [(0, 0), (150, 0), (156, 5), (180, 5), (190, 7), (200, 5), (225, 5), (232, 8), (240, 8), (247, 5), (280, 5), (288, 8), (300, 9), (310, 6), (335, 5), (345, 8), (355, 8), (362, 5),
          (396, 5), (402, 0), (572, 0), (578, 5), (600, 6), (610, 8), (622, 8), (630, 5), (660, 5), (668, 8), (676, 8), (684, 6), (710, 6), (718, 9), (726, 9), (734, 6), (760, 5), (860, 5)]
    su = [(0, 0), (60, 0), (64, 2), (90, 2), (96, 1), (150, 1), (170, 2), (190, 2), (210, 4), (225, 4), (240, 2), (262, 2), (270, 6), (276, 6), (284, 3), (300, 1), (318, 4), (330, 4), (340, 2),
          (380, 2), (400, 1), (470, 1), (480, 3), (510, 3), (520, 1), (580, 1), (592, 5), (606, 5), (614, 3), (630, 2), (645, 7), (652, 7), (661, 3), (690, 3), (698, 6), (706, 6), (714, 2), (740, 3), (752, 5), (764, 3), (780, 2), (860, 2)]
    n.terreno(seg(hi), hielo, False); n.bajo = 2; n.terreno(seg(su), lecho)
    # cielo abierto: oleaje y témpanos lejanos
    OLA = C.rows('''....33......3...
.223322...2233..
2222222222222222
2122221221222122
1222212222122221
2121121212112121
.1..1..1...1..1.
...1.......1....''')
    BERG = C(48, 24); poly(BERG, [(0, 23), (8, 9), (16, 4), (22, 12), (30, 7), (38, 16), (47, 23)], '1'); poly(BERG, [(8, 9), (16, 4), (18, 14), (10, 23), (0, 23)], '2')
    BUQUE = C.rows('''...........1....................
.........1.1.1..................
.........11111..................
........1111111....1............
...1....1111111....111..........
.11111111111111111111111111111..
..11111111111111111111111111....
...111111111111111111111111.....''')
    LUNA = C(16, 16); LUNA.ell(8, 8, 5, 7.5, '2'); LUNA.ell(9.5, 7, 4.2, 6.5, '3')
    for a, b in ((0, 156), (402, 578)):
        for c in range(a, b, 4): n.put(OLA, c, 5, False, over=False)
        for c in range(a + 4, b - 12, 34): n.put(BERG, c + n.r.randint(0, 9), 2, False, over=False)
        for c in range(a + 26, b - 10, 47): n.put(BUQUE, c, 4, False, over=False)
    n.put(LUNA, 24, 0, False); n.put(LUNA, 470, 0, False)
    # carámbanos, bloques a la deriva, boyas y pecios
    CAR = C(24, 40); poly(CAR, [(0, 0), (23, 0), (17, 14), (13, 39), (8, 20), (3, 12)], '2'); poly(CAR, [(0, 0), (10, 0), (11, 34), (8, 20), (3, 12)], '3'); poly(CAR, [(16, 0), (23, 0), (17, 14), (14, 30)], '1')
    BLO = C(32, 24); poly(BLO, [(2, 8), (12, 0), (25, 2), (31, 12), (24, 22), (8, 23), (0, 15)], '2'); poly(BLO, [(2, 8), (12, 0), (25, 2), (17, 8)], '3'); poly(BLO, [(17, 10), (31, 12), (24, 22), (12, 23)], '1')
    ROCA = C(32, 32); poly(ROCA, [(0, 31), (5, 14), (13, 2), (19, 6), (25, 16), (31, 31)], '1'); poly(ROCA, [(5, 14), (13, 2), (15, 10), (9, 24), (3, 31), (0, 31)], '2'); 
    for c, r in ((168, 5), (212, 5), (258, 5), (322, 5), (374, 5), (590, 5), (642, 5), (694, 6), (742, 5)): n.pon(CAR, c, r)
    for c, r in ((192, 11), (252, 12), (306, 13), (352, 13), (386, 10), (586, 11), (636, 10), (680, 12), (712, 11), (748, 9)): n.pon(BLO, c, r, True)
    for c, r in ((82, 14), (130, 15), (430, 15), (500, 13), (548, 15)): n.pon(ROCA, c, r)
    BUR = C.rows('''........
..2.....
.....2..
.2......
........
......2.
...2....
........'''); PEZ = C.rows('''........
.11...1.
11111.11
.1111111
11111.11
.11...1.
........
........'''); RAYO = C.rows('''...1
..1.
....
.1..
1...
....
....
....''')
    adornos(n, [BUR, BUR, PEZ, RAYO], .5, 8, 17, solid=False)
    # oleadas: minúscula = formación (la elige y comprueba tools/oleadas.py) · mayúscula = conducta propia · Z = UNIDAD CERO · M = Michi
    W = [(14, 'C'), (28, 'a', 'P'), (54, 'B'), (66, 'a'), (88, 'H'), (98, 'C'), (122, 'a', 'S'), (150, 'N'), (178, 'N'), (204, 'a'), (232, 'N'), (258, 'Z', ''), (290, 'a', 'P'), (312, 'M'), (322, 'a'), (344, 'A'), (372, 'a', 'S'),
         (402, 'C'), (412, 'B'), (424, 'a'), (446, 'a', 'P'), (468, 'Z'), (494, 'C'), (508, 'a'), (530, 'a', 'S'), (552, 'H'), (580, 'N'), (606, 'a', 'P'), (628, 'A'), (648, 'a'), (670, 'a', 'S'), (700, 'N'), (722, 'Z'), (750, 'a', 'P'), (772, 'a')]
    n.PAL = (0xA4, 0xAA, 0x0E, 0x46, 0x4A); n.ARENA = AR; n.W = W; n.G = []
    n.BK = [0x00, 0x00, 0x90, 0x90, 0x92] + [0x94] * 3 + [0x92] * 5 + [0x90] * 4 + [0x80] * 3
    return n

# ------------------------------------------------------------------ FASE 2
def fase2():
    COLS, AR = 880, 832
    n = Nivel(COLS, 2); n.zonas = [(56, 132), (226, 302), (392, 474), (560, 644), (716, 832)]
    def pared(x, y, d, s):
        if d <= 2: return '3'
        if d <= 4: return '1'
        X, Y = x % 16, y % 16
        if Y == 0: return '2'
        if X == 0: return '.'
        if Y in (4, 5) and X in (3, 4, 11, 12): return '3'
        return '1'
    te = [(0, 2), (60, 2), (64, 3), (100, 3), (104, 2), (150, 2), (156, 5), (176, 5), (182, 2), (240, 2), (246, 4), (300, 4), (304, 2), (360, 2), (366, 6), (386, 6), (392, 3), (440, 3), (445, 5), (520, 5), (526, 2),
          (590, 2), (596, 5), (612, 5), (618, 3), (660, 3), (665, 6), (690, 6), (696, 3), (740, 3), (745, 5), (770, 5), (776, 2), (880, 2)]
    su = [(0, 2), (40, 2), (44, 4), (70, 4), (74, 2), (120, 2), (126, 5), (142, 5), (147, 2), (200, 2), (206, 6), (226, 6), (232, 3), (300, 3), (306, 5), (340, 5), (345, 2), (400, 2), (406, 6), (424, 6), (430, 4),
          (520, 4), (526, 2), (560, 2), (566, 6), (584, 6), (590, 2), (630, 2), (636, 5), (650, 5), (656, 2), (700, 2), (706, 6), (730, 6), (736, 3), (780, 3), (784, 2), (880, 2)]
    n.terreno(seg(te), pared, False); n.terreno(seg(su), pared)
    # chimeneas térmicas (fondo) con remate naranja y compuertas
    CH = C(20, 96); CH.rect(3, 8, 16, 95, '1'); CH.rect(3, 8, 4, 95, '2'); CH.rect(0, 0, 19, 8, '2'); CH.rect(0, 0, 19, 2, '3')
    for y in range(18, 96, 16): CH.rect(5, y, 16, y + 1, '.')
    TV = C(16, 16); TV.rect(0, 2, 15, 13, '2'); TV.rect(0, 2, 15, 3, '3'); TV.rect(0, 12, 15, 13, '1'); TV.rect(6, 0, 9, 15, '2'); TV.rect(6, 0, 6, 15, '3')
    COL = C(24, 40); COL.rect(2, 0, 21, 39, '1'); COL.box(2, 0, 21, 39, '3'); COL.rect(6, 6, 17, 33, '2'); COL.rect(8, 10, 15, 13, '1'); COL.rect(8, 18, 15, 21, '1'); COL.rect(8, 26, 15, 29, '1')
    TUB = C(48, 16); TUB.rect(0, 3, 47, 12, '2'); TUB.rect(0, 3, 47, 4, '3'); TUB.rect(0, 11, 47, 12, '1')
    for x in (0, 22, 44): TUB.rect(x, 1, x + 3, 14, '2'); TUB.rect(x, 1, x + 3, 2, '3')
    for c in range(14, COLS - 60, 57): n.put(CH, c, 6, False, over=False)
    for c, r, k in ((86, 8, 'T'), (110, 13, 'T'), (164, 11, 'C'), (212, 5, 'C'), (258, 9, 'T'), (276, 12, 'T'), (318, 6, 'C'), (374, 12, 'C'), (412, 5, 'T'), (462, 9, 'T'), (486, 11, 'T'), (506, 8, 'T'),
                    (540, 5, 'C'), (572, 4, 'C'), (604, 11, 'C'), (640, 6, 'T'), (676, 12, 'C'), (716, 5, 'C'), (756, 11, 'C'), (790, 7, 'T'), (806, 13, 'T')):
        t = TUB if k == 'T' else COL
        if n.pon(t, c, r, True):                                          # cuelga del techo con dos tirantes (fondo)
            for q in ((c + 1) * 4 + 1, (c + t.w // 4 - 1) * 4 - 2):
                for y in range(n.ult * 8 - 1, -1, -1):
                    if n.solid[y][q]: break
                    n.p[y][q] = '1' if y % 8 < 6 else '2'
    # barreras eléctricas: columna de PF3 entre emisores
    EM = C(12, 8); EM.rect(0, 0, 11, 7, '1'); EM.rect(1, 1, 10, 3, '3'); EM.rect(4, 4, 7, 7, '3')
    EM2 = C(12, 8); EM2.rect(0, 0, 11, 7, '1'); EM2.rect(1, 4, 10, 6, '3'); EM2.rect(4, 0, 7, 3, '3')
    RAY = C.rows('''.44.
44..
.44.
..44
.44.
44..
.44.
..44''')
    G = []
    for c in (194, 350, 548, 700):
        a = next(r for r in range(20) if not n.solid[r * 8 + 4][c * 4]); b = next(r for r in range(19, 0, -1) if not n.solid[r * 8 + 4][c * 4])
        for r in range(a, b + 1):
            for q in range(4 * 3):
                for y in range(8): n.p[r * 8 + y][(c - 1) * 4 + q] = '.'
        n.put(EM, c - 1, a); n.put(EM2, c - 1, b)
        for r in range(a + 1, b): n.put(RAY, c, r, False)
        G.append((c, a + 1, b - 1))
    CHIS = C.rows('''........
....4...
........
.4......
........
......4.
..4.....
........'''); HUM = C.rows('''........
..1.....
.1.1....
..1..1..
....1.1.
.....1..
..1.....
........''')
    adornos(n, [HUM, HUM, CHIS], .35, 5, 14)
    # oleadas: minúscula = formación (la elige y comprueba tools/oleadas.py) · mayúscula = conducta propia · Z = UNIDAD CERO · M = Michi
    W = [(16, 'A', 'P'), (34, 'a'), (56, 'a', 'S'), (80, 'Z'), (108, 'b'), (134, 'A'), (147, 'G'), (172, 'B'), (200, 'A', 'P'), (226, 'a'), (244, 'a', 'S'), (262, 'Z'), (292, 'M'), (303, 'G'), (322, 'b', 'P'), (344, 'B'), (368, 'A'),
         (394, 'a', 'S'), (414, 'b'), (432, 'Z'), (462, 'a', 'P'), (488, 'B'), (501, 'G'), (524, 'A'), (556, 'a', 'S'), (576, 'a'), (594, 'Z'), (622, 'b', 'P'), (644, 'A'), (653, 'G'), (676, 'B'), (704, 'a', 'S'), (724, 'a'), (742, 'Z'), (770, 'b', 'P'), (788, 'a')]
    n.PAL = (0x04, 0x34, 0x28, 0xAC, 0x0E); n.ARENA = AR; n.W = W; n.G = G
    n.BK = [0x00] * 9 + [0x20] * 3 + [0x30] * 3 + [0x32] * 3 + [0x22] * 2
    return n

# ------------------------------------------------------------------ FASE 3
def fase3():
    COLS, AR = 900, 852
    n = Nivel(COLS, 3); n.zonas = [(46, 122), (200, 276), (318, 402), (466, 548), (598, 682), (732, 852)]
    def roca(x, y, d, s):
        if d <= 2: return '3' if (x // 2) % 3 else '2'
        if d <= 6: return '2' if (x + y) % 2 or x % 8 < 3 else '1'
        k = (x * 3 + y * 2) % 32
        if (x % 16, y % 16) in ((5, 6), (6, 6), (5, 7), (6, 7)): return '3'
        return '1' if k < 24 else '.'
    te = [(0, 1), (40, 2), (60, 4), (80, 2), (110, 3), (130, 6), (145, 3), (180, 2), (200, 5), (215, 7), (228, 4), (260, 2), (290, 5), (310, 3), (340, 7), (350, 7), (362, 3), (400, 2), (420, 5), (450, 5), (460, 7), (475, 4),
          (510, 3), (530, 6), (545, 6), (560, 3), (600, 2), (615, 7), (625, 7), (640, 3), (670, 6), (690, 4), (715, 8), (722, 8), (738, 3), (770, 6), (785, 6), (800, 2), (900, 1)]
    su = [(0, 2), (30, 4), (50, 2), (80, 5), (95, 5), (105, 2), (150, 3), (165, 7), (175, 7), (188, 3), (220, 2), (245, 6), (258, 6), (270, 3), (300, 6), (315, 6), (325, 3), (360, 4), (380, 7), (390, 7), (402, 3), (440, 3), (490, 7),
          (500, 7), (515, 4), (560, 5), (580, 8), (587, 8), (600, 4), (650, 6), (660, 6), (670, 3), (700, 3), (745, 7), (755, 7), (770, 3), (820, 3), (835, 2), (900, 2)]
    n.terreno(seg(te), roca, False); n.terreno(seg(su), roca)
    # corales luminosos, nidos y columnas
    KEL = C(24, 40)                                                     # laminaria: cintas largas que ondean
    for x0, h, f, am, tn in ((5, 30, .2, 2.0, '12'), (18, 32, 1.4, 2.0, '12'), (12, 39, 2.6, 2.6, '23')):
        for y in range(40 - h, 40):
            q = (39 - y) / h; cx = x0 + am * q * math.sin(y * .22 + f) * 1.4; w = 2.6 * (1 - q) ** .45 * (.75 + .25 * math.sin(y * .8 + f))
            for x in range(24):
                if abs(x + .5 - cx) < max(.55, w): KEL.p[y][x] = tn[0] if x + .5 > cx + .4 else tn[1]
            if y % 6 == 2 and q < .8: KEL.set(int(cx) - 3, y, tn[0]); KEL.set(int(cx) + 3, y + 1, tn[0])
    ABA = C(32, 32)                                                     # gorgonia: abanico de ramas finas sobre un pie
    def rama(x, y, a, l, n):
        x2, y2 = x + math.sin(a) * l / 1.71, y - math.cos(a) * l; ABA.line(int(x), int(y), int(x2), int(y2), '3' if n < 2 else '2' if n < 3 else '1')
        if n == 3: ABA.line(int(x) + 1, int(y), int(x2) + 1, int(y2), '1')
        if n: rama(x2, y2, a - .42, l * .78, n - 1); rama(x2, y2, a + .38, l * .78, n - 1)
    rama(16, 31, 0, 9.5, 3)
    COR, NID = KEL, ABA
    ALG = C.rows('''...2....
..22..2.
..2..22.
.22..2..
.2..22..
.22.2...
..222...
...22...'''); MED = C.rows('''..1111..
.111111.
11111111
1.1..1.1
1.1..1..
..1.1...
.1..1...
........'''); LUZ = C.rows('''........
...3....
..343...
...3....
........
......3.
.3......
........''')
    fix(LUZ)
    P = n.ultimo
    for c in range(12, COLS - 60, 31):
        c2 = c + n.r.randint(0, 9)
        if P[c2] == P[c2 + 6] == P[c2 + 3]: n.put(COR, c2, 20 - P[c2] - 5, False, over=False)
    for c in range(24, COLS - 60, 43):                                  # los abanicos, también con el pie en el suelo
        c2 = c + n.r.randint(0, 6)
        if len(set(P[c2:c2 + 9])) == 1: n.put(NID, c2, 20 - P[c2] - 4, False, over=False)
    adornos(n, [MED, LUZ, LUZ, ALG], .55, 4, 15)
    # oleadas: minúscula = formación (la elige y comprueba tools/oleadas.py) · mayúscula = conducta propia · Z = UNIDAD CERO · M = Michi
    W = [(14, 'A', 'P'), (34, 'c'), (50, 'a', 'S'), (72, 'Z'), (100, 'b'), (126, 'D'), (152, 'A'), (176, 'C', 'P'), (204, 'a'), (222, 'c', 'S'), (242, 'b'), (266, 'D'), (292, 'A'), (318, 'M'), (330, 'Z'), (358, 'a', 'P'), (376, 'c'), (400, 'D'),
         (426, 'B', 'S'), (450, 'A'), (470, 'a'), (488, 'b', 'P'), (508, 'Z'), (536, 'c'), (562, 'D'), (582, 'A', 'S'), (604, 'a'), (622, 'c'), (640, 'Z'), (666, 'b', 'P'), (690, 'D'), (714, 'A'), (736, 'a', 'S'), (754, 'Z'), (782, 'c', 'P'), (800, 'a')]
    n.PAL = (0xB4, 0xC6, 0xDA, 0x58, 0x5E); n.ARENA = AR; n.W = W; n.G = []
    n.BK = [0x00] * 4 + [0xB0] * 9 + [0xB2] * 5 + [0xB0] * 2
    return n

# ------------------------------------------------------------------ FASE 4
def fase4():
    COLS, AR = 900, 852
    n = Nivel(COLS, 4); n.zonas = [(56, 132), (166, 242), (328, 404), (478, 556), (616, 694), (734, 852)]
    def carne(x, y, d, s):
        if d <= 2: return '4' if (x // 3) % 2 else '1'
        k = (x * 2 + (y // 2) * (1 if (x // 8) % 2 else -1)) % 16
        if d <= 7: return '1'
        return '1' if k < 11 else '.'
    def madera(x, y, d, s):
        if d <= 2: return '3'
        Y = y % 16
        if Y in (0, 8): return '.'
        if (x + (y // 8) * 7) % 16 == 0: return '.'
        if Y in (3, 11) and (x + (y // 8) * 7) % 16 in (2, 14): return '3'
        return '2' if Y in (1, 2, 9, 10) else '1' if (x + y) % 4 == 0 else '2'
    te = [(0, 0), (90, 0), (95, 3), (150, 3), (156, 1), (230, 1), (236, 5), (300, 5), (330, 4), (336, 6), (350, 6), (356, 4), (420, 4), (426, 1), (500, 1), (506, 5), (520, 5), (526, 2), (590, 2), (596, 5), (680, 5), (688, 3), (716, 6), (730, 6),
          (738, 3), (790, 4), (800, 2), (900, 2)]
    su = [(0, 2), (30, 3), (50, 2), (100, 2), (108, 5), (128, 5), (136, 2), (180, 3), (200, 5), (212, 2), (240, 2), (246, 5), (300, 5), (306, 3), (330, 3), (420, 4), (430, 2), (470, 5), (482, 5), (494, 2), (540, 3), (560, 6), (572, 6),
          (584, 3), (600, 4), (640, 4), (650, 6), (666, 6), (676, 4), (700, 3), (748, 6), (760, 6), (772, 3), (820, 3), (830, 2), (900, 2)]
    # bodegas de madera entre 236-430 y 596-690; el resto, biosfera
    def mix(x, y, d, s):
        c = x // 4
        return madera(x, y, d, s) if 232 <= c < 432 or 592 <= c < 692 or 90 <= c < 160 else carne(x, y, d, s)
    n.terreno(seg(te), mix, False); n.terreno(seg(su), mix)
    # casco, mástil con vela rota, ancla con cadena, costillas y cofre
    CAS = C(72, 48); poly(CAS, [(0, 10), (10, 4), (62, 4), (71, 0), (68, 22), (60, 40), (50, 47), (18, 47), (6, 34)], '2')
    for y in (12, 20, 28, 36, 44): CAS.line(2, y, 68, y, '1')
    CAS.line(0, 10, 10, 4, '3'); CAS.line(10, 4, 62, 4, '3'); CAS.line(62, 4, 71, 0, '3'); CAS.line(10, 5, 62, 5, '3')
    for x in (16, 30, 44, 56): CAS.rect(x, 14, x + 4, 18, '.'); CAS.box(x - 1, 13, x + 5, 19, '3')
    for y in range(48):
        for x in range(72):
            if CAS.p[y][x] == '1' and not any(0 <= xx < 72 and CAS.p[y][xx] in '23' for xx in (x - 1, x + 1)) and x in (0, 71): CAS.p[y][x] = '.'
    q = [r[:] for r in CAS.p]
    MAS = C(40, 104); MAS.rect(18, 0, 21, 103, '2'); MAS.rect(18, 0, 18, 103, '3'); MAS.rect(4, 14, 36, 17, '2'); MAS.rect(4, 14, 36, 14, '3'); MAS.rect(8, 52, 32, 55, '2'); MAS.rect(8, 52, 32, 52, '3')
    VEL = C(40, 104); poly(VEL, [(5, 18), (17, 18), (17, 50), (12, 40), (9, 48), (6, 34)], '1'); poly(VEL, [(23, 18), (35, 18), (33, 30), (30, 42), (26, 36), (23, 48)], '1')
    ANC = C(24, 40); ANC.rect(11, 6, 13, 34, '3'); ANC.rect(5, 10, 19, 12, '3'); ring(ANC, 12, 4, 3.4, 5, .4, '3'); ring(ANC, 12, 22, 11, 16, .2, '3', 200, 340); poly(ANC, [(0, 22), (4, 30), (0, 32)], '2'); poly(ANC, [(23, 22), (20, 30), (23, 32)], '2')
    CAD = C(24, 8); CAD.ell(12, 4, 2.2, 4, '3'); CAD.rect(12, 3, 12, 5, '.')
    COS = C(16, 56)
    tube(COS, [(14, 55), (6, 40), (4, 20), (10, 2)], lambda t: 4.5 - 2 * t, '233')
    COF = C(24, 16); COF.rect(1, 2, 22, 15, '2'); COF.box(1, 2, 22, 15, '3'); COF.rect(1, 7, 22, 8, '3'); COF.rect(10, 6, 13, 10, '3')
    for c, r in ((14, 13), (166, 13), (438, 13), (532, 12), (700, 12)): n.pon(CAS, c, r)
    for c in (44, 72, 176, 206, 448, 480, 516, 552, 704, 778):
        n.put(VEL, c, 5, False, over=False); n.put(MAS, c, 5, False, over=False)
    for c, L in ((60, 3), (116, 4), (190, 5), (262, 2), (318, 2), (392, 4), (456, 6), (514, 2), (578, 4), (626, 2), (672, 1), (744, 3), (796, 4)):
        t = next((r for r in range(20) if not n.solid[r * 8 + 4][(c + 3) * 4]), 0)
        while L >= 0:                          # cadena más corta si no deja paso
            Z = C(24, L * 8 + 40)
            for k in range(L): Z.paste(CAD, 0, k * 8, '.')
            Z.paste(ANC, 0, L * 8, '.')
            if n.pon(Z, c, t): break
            L -= 1
    for c, r in ((272, 8), (278, 8), (284, 8), (346, 10), (352, 10), (604, 9), (610, 9), (616, 9)): n.pon(COS, c, r)
    P = n.ultimo
    for c in (120, 250, 292, 410, 478, 568, 636, 658, 754): n.pon(COF, c, 20 - P[c + 2] - 2, False, over=False)
    BUR = C.rows('''........
..4.....
.....4..
.4......
........
......4.
...4....
........'''); CRU = C.rows('''..3333..
.333333.
.3.33.3.
.333333.
..3333..
..3.3.3.
........
........''')
    adornos(n, [BUR, BUR, CRU], .4, 3, 15)
    # oleadas: minúscula = formación (la elige y comprueba tools/oleadas.py) · mayúscula = conducta propia · Z = UNIDAD CERO · M = Michi
    W = [(14, 'a', 'P'), (36, 'B'), (58, 'a', 'S'), (78, 'Z'), (108, 'a'), (128, 'D'), (152, 'H'), (170, 'a', 'P'), (190, 'b'), (208, 'Z'), (236, 'a', 'S'), (262, 'D'), (286, 'H'), (306, 'B'), (332, 'M'), (342, 'a', 'P'), (362, 'Z'), (392, 'a'),
         (414, 'H'), (458, 'B', 'S'), (482, 'a'), (500, 'b', 'P'), (520, 'Z'), (548, 'a'), (570, 'H'), (592, 'D'), (616, 'a', 'S'), (636, 'b'), (654, 'Z'), (682, 'a', 'P'), (706, 'H'), (722, 'D'), (742, 'a', 'S'), (758, 'Z'), (788, 'b', 'P'), (804, 'a')]
    n.PAL = (0x44, 0x24, 0x2A, 0x5A, 0x5E); n.ARENA = AR; n.W = W; n.G = []
    n.BK = [0x00] * 3 + [0x50] * 9 + [0x52] * 5 + [0x40] * 3
    return n

# ------------------------------------------------------------------ FASE 5
def fase5():
    COLS, AR = 900, 852
    n = Nivel(COLS, 5); n.zonas = [(46, 132), (198, 282), (348, 432), (478, 562), (636, 722), (748, 852)]
    def alien(x, y, d, s):
        if d <= 2: return '3'
        if d <= 4: return '2'
        X, Y = x % 16, y % 32
        if X in (0, 1): return '.'
        if Y in (6, 7) and 4 <= X <= 13: return '2'
        if X in (8, 9) and 12 <= Y < 26: return '3' if Y < 14 or Y > 23 else '2'
        return '1'
    def esc(pts):          # perfil a escalones (arquitectura)
        def f(c):
            v = 0
            for a, u in pts:
                if c >= a: v = u
            return v
        return f
    def terr(pts, abajo):
        f = esc(pts); P = [min(f(c), 2) if n.abierta(c) else f(c) for c in range(COLS)]
        for c in range(COLS):
            h = P[c] * 8
            for x in range(4):
                for d in range(h):
                    y = 159 - d if abajo else d
                    dep = h - d
                    v = alien(c * 4 + x, y, dep, 0)
                    n.p[y][c * 4 + x] = v; n.solid[y][c * 4 + x] = True
        n.ultimo = P + [P[-1]]
    terr([(0, 1), (60, 3), (80, 1), (140, 5), (160, 2), (212, 6), (228, 1), (300, 4), (320, 6), (332, 4), (352, 1), (420, 5), (520, 3), (560, 7), (572, 3), (620, 1), (668, 6), (684, 2), (740, 7), (752, 3), (800, 1)], False)
    terr([(0, 1), (40, 3), (72, 1), (112, 5), (128, 2), (180, 6), (196, 2), (260, 5), (276, 2), (340, 6), (356, 1), (420, 4), (460, 6), (480, 4), (520, 2), (600, 6), (616, 1), (650, 3), (704, 7), (716, 2), (770, 5), (784, 2), (820, 1)], True)
    # torres imposibles, portales, monolitos y estrellas
    TOR = C(24, 80); poly(TOR, [(12, 0), (17, 20), (20, 79), (3, 79), (6, 20)], '1'); TOR.rect(11, 14, 12, 79, '3'); TOR.line(12, 0, 6, 20, '2'); TOR.line(6, 20, 3, 79, '2'); TOR.line(12, 0, 17, 20, '2'); TOR.line(17, 20, 20, 79, '2')
    TOI = C(24, 80)
    for y in range(80): TOI.p[y] = TOR.p[79 - y][:]
    POR = C(40, 64); ring(POR, 20, 32, 19, 31, .2, '2'); ring(POR, 20, 32, 15, 25, .12, '3'); ring(POR, 20, 32, 12, 19, .16, '1')
    MON = C(24, 24); poly(MON, [(12, 0), (23, 12), (12, 23), (0, 12)], '1'); poly(MON, [(12, 0), (23, 12), (12, 12), (0, 12)], '2'); MON.line(12, 0, 23, 12, '3'); MON.line(12, 0, 0, 12, '3'); MON.rect(10, 9, 13, 14, '3')
    BLQ = C(32, 24); BLQ.rect(0, 0, 31, 23, '1'); BLQ.box(0, 0, 31, 23, '2'); BLQ.rect(0, 0, 31, 1, '3'); BLQ.rect(6, 8, 25, 15, '.'); BLQ.box(6, 8, 25, 15, '3'); BLQ.rect(14, 10, 17, 13, '2')
    P = n.ultimo
    for c in (20, 92, 166, 236, 366, 540, 634, 760): n.pon(TOR, c, 20 - P[c + 2] - 10)
    for c, t in ((48, 1), (120, 1), (244, 1), (372, 1), (400, 1), (590, 3), (640, 1), (700, 2)): n.pon(TOI, c, t, False, over=False) if c in (120, 400, 590) else None
    for c, r in ((102, 6), (286, 6), (500, 6), (724, 6)): n.put(POR, c, r, False, over=False)
    for c, r in ((74, 9), (148, 12), (204, 11), (256, 7), (316, 11), (346, 8), (392, 13), (436, 8), (446, 11), (476, 7), (530, 12), (580, 8), (606, 9), (660, 11), (688, 6), (736, 12), (764, 7), (792, 12), (812, 6)): n.pon(MON, c, r, True)
    for c, r in ((192, 9), (328, 9), (410, 9), (556, 11), (620, 13), (672, 13), (744, 9)): n.pon(BLQ, c, r, True)
    ES1 = C.rows('''........
...3....
........
......2.
........
.2......
........
........'''); ES2 = C.rows('''...4....
...4....
..444...
...4....
...4....
........
........
........''')
    adornos(n, [ES1, ES1, ES2], .75, 2, 17, cada=4)
    # oleadas: minúscula = formación (la elige y comprueba tools/oleadas.py) · mayúscula = conducta propia · Z = UNIDAD CERO · M = Michi
    W = [(14, 'C'), (32, 'a', 'P'), (52, 'a'), (72, 'Z'), (100, 'c', 'S'), (124, 'B'), (150, 'A'), (174, 'D'), (200, 'a', 'P'), (218, 'c'), (236, 'Z'), (264, 'a', 'S'), (286, 'B'), (312, 'A'), (334, 'D'), (352, 'M'), (362, 'a', 'P'), (380, 'Z'),
         (408, 'c'), (430, 'D'), (454, 'A', 'S'), (480, 'a'), (498, 'c', 'P'), (516, 'Z'), (544, 'a'), (568, 'B'), (592, 'A'), (616, 'D'), (638, 'a', 'S'), (656, 'c'), (674, 'Z'), (702, 'a', 'P'), (726, 'D'), (750, 'a', 'S'), (768, 'Z'), (794, 'c'), (808, 'a')]
    n.PAL = (0x64, 0x56, 0xAC, 0x5C, 0x0E); n.ARENA = AR; n.W = W; n.G = []
    n.BK = [0x00] * 3 + [0x70] * 5 + [0x60] * 6 + [0x70] * 3 + [0x00] * 3
    return n

FASES = {1: fase1, 2: fase2, 3: fase3, 4: fase4, 5: fase5}

def cierra(n):
    """arena: solo techo y suelo de dos filas, sin nada en medio; y celdas válidas"""
    for y in range(160):
        for x in range(n.ARENA * 4, n.cols * 4):
            if 16 <= y < 144 and not n.solid[y][x]: n.p[y][x] = '.'
    print('obstáculos descartados por estrechar el paso:', getattr(n, 'fuera', 0))
    c = C(1, 1); c.w, c.h, c.p = n.cols * 4, 160, n.p; fix(c)
    return n

if __name__ == '__main__':
    import sys
    from PIL import Image
    from pal import atari_rgb
    from cells import encode
    f = int(sys.argv[1]); n = cierra(FASES[f]())
    W = 160 * 4
    rows = math.ceil(n.cols * 4 / W)
    im = Image.new('RGB', (W, rows * 164))
    P = [atari_rgb(v) for v in n.PAL]
    for y in range(160):
        b = atari_rgb(n.BK[y // 8])
        for x in range(n.cols * 4):
            ch = n.p[y][x]; im.putpixel((x % W, (x // W) * 164 + y), b if ch == '.' else P[int(ch) - 1])
    im.resize((int(W * 1.71 * 1.4), int(im.height * 1.4)), 0).save('/home/claude/x%d.png' % f)
    for a, b in ((0, 10), (10, 20)):
        print(f, 'filas', a, b, len({encode(tuple(''.join(n.p[r * 8 + y][c * 4:c * 4 + 4]) for y in range(8)))[0] for r in range(a, b) for c in range(n.cols)}), 'caracteres')
