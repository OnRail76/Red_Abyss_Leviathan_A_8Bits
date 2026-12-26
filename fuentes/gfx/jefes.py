"""RED ABYSS · los cinco jefes. Lienzos de píxeles ('.1234'), por estados de cada parte.
estado de una parte: 0 cerrada · 1 abierta (PF3 = zona vulnerable, siempre cálida o luminosa) · 2 destruida
Cada jefe: dict(W,H en caracteres, R fila de campo, K byte de ventana en reposo, partes, lienzos)
parte: (nombre, lienzo, col, fila, ancho, alto, grupo)"""
import math
from canvas import C
from conv import fix
A = 1.71

def shade(c, cx, cy, rx, ry, tones, lx=-.45, ly=-.75, tex=None, clip=None, dith=.22):
    """elipse iluminada: tonos de oscuro a claro"""
    for y in range(max(0, int(cy - ry - 1)), min(c.h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(c.w, int(cx + rx + 2))):
            u, v = (x + .5 - cx) / rx, (y + .5 - cy) / ry
            d = u * u + v * v
            if d > 1 or (clip and not clip(x, y)): continue
            z = math.sqrt(1 - d)
            l = (u * lx + v * ly + z * .55)
            if tex: l += tex(x, y, u, v)
            l += ((x + y) % 2 - .5) * dith
            k = int((l + .35) / 1.25 * len(tones))
            c.p[y][x] = tones[max(0, min(len(tones) - 1, k))]

def ring(c, cx, cy, rx, ry, w, col, a0=0, a1=360):
    for y in range(c.h):
        for x in range(c.w):
            u, v = (x + .5 - cx) / rx, (y + .5 - cy) / ry
            d = math.sqrt(u * u + v * v)
            if 1 - w <= d <= 1:
                a = math.degrees(math.atan2(-v, u)) % 360
                if a0 <= a <= a1: c.p[y][x] = col

def poly(c, pts, col):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
            if (y0 <= y < y1) or (y1 <= y < y0): xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            for x in range(int(round(a)), int(round(b)) + 1): c.set(x, y, col)

def tube(c, pts, r, tones):
    """tentáculo / tubería: grosor r(t), iluminado por arriba"""
    seq = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        n = int(max(abs(x1 - x0) * A, abs(y1 - y0))) + 1
        seq += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    N = len(seq)
    for k, (x, y) in enumerate(seq):
        rr = r(k / N) if callable(r) else r
        for yy in range(int(y - rr), int(y + rr + 1)):
            for xx in range(int(x - rr / A), int(x + rr / A + 1)):
                d = ((xx - x) * A) ** 2 + (yy - y) ** 2
                if d <= rr * rr:
                    t = (yy - y) / rr
                    c.set(xx, yy, tones[0] if t > .3 else tones[1] if t > -.45 else tones[-1])

def star(c, cx, cy, r, col):
    pts = []
    for i in range(10):
        a = math.radians(-90 + 36 * i); q = r if i % 2 == 0 else r * .42
        pts.append((cx + q * math.cos(a) / A, cy + q * math.sin(a)))
    poly(c, pts, col)

# ================================================================= 1 · K-88
def k88(st, vista=0):
    """vista 0: de proa (24x10) · vista 1: de popa, huyendo (20x10)"""
    c = C(96, 80)
    if vista == 0:
        # vela
        poly(c, [(37, 26), (40, 9), (62, 9), (66, 26)], '2')
        c.rect(40, 8, 62, 9, '3'); c.rect(56, 10, 62, 25, '1')
        for x in (45, 50, 55): c.rect(x, 0, x, 8, '3')
        c.rect(49, 2, 51, 3, '3')
        star(c, 57, 17, 6, '3')
        # casco
        shade(c, 58, 47, 57, 23, '1122222223', lx=-.1, ly=-.9, dith=.1)
        c.rect(26, 25, 82, 26, '3')
        for x in range(30, 84, 8): c.rect(x, 34, x + 1, 35, '3')             # troneras
        for x in range(24, 90, 13): c.line(x, 27, x + 1, 66, '1')            # juntas
        for x in range(12, 90): 
            if c.p[56][x] != '.': c.p[56][x] = '1'
        # popa y timón
        poly(c, [(84, 36), (95, 24), (95, 40)], '2'); poly(c, [(84, 58), (95, 70), (95, 54)], '1')
        P = PK0
    else:
        # hélice a la izquierda, casco que se pierde a la derecha
        shade(c, 58, 42, 48, 22, '1122222223', lx=.1, ly=-.9, dith=.1)
        c.rect(58, 20, 95, 63, '2')
        for y in range(20, 64):
            for x in range(58, 96):
                k = (y - 20) / 44; c.p[y][x] = '3' if k < .06 else '2' if k < .68 else '1'
        poly(c, [(18, 34), (12, 8), (22, 8), (34, 30)], '2'); c.rect(12, 8, 22, 9, '3')
        poly(c, [(18, 50), (12, 76), (22, 76), (34, 54)], '1')
        c.rect(44, 8, 62, 20, '2'); c.rect(44, 7, 62, 8, '3')
        for x in range(34, 95, 13): c.line(x, 24, x, 62, '1')
        for x in range(38, 95, 8): c.rect(x, 32, x + 1, 33, '3')
        P = PK1
    for i, (n, l, pc, pr, w, h, g) in enumerate(P):
        x, y, s = pc * 4, pr * 8, st
        if n.startswith('TUBO'):
            c.rect(x, y + 2, x + 11, y + 13, '1'); c.rect(x, y + 2, x + 11, y + 3, '3' if s != 1 else '2')
            if s == 0: c.rect(x, y + 6, x + 9, y + 9, '2'); c.rect(x + 2, y + 6, x + 2, y + 9, '3')
            if s == 1: c.rect(x, y + 5, x + 9, y + 10, '4'); c.rect(x + 3, y + 7, x + 7, y + 8, '.')
            if s == 2: c.rect(x, y + 4, x + 10, y + 11, '.'); c.line(x + 2, y + 4, x + 8, y + 10, '1')
        if n.startswith('TORRE'):
            if s == 1: c.rect(x + 1, y + 2, x + 6, y + 13, '4'); c.rect(x + 3, y + 5, x + 4, y + 10, '.')
            elif s == 0: c.rect(x + 1, y + 2, x + 6, y + 13, '1'); c.rect(x + 2, y + 6, x + 5, y + 7, '3')
            else: c.rect(x, y, x + 7, y + 15, '1'); c.rect(x + 1, y + 1, x + 5, y + 10, '.')
        if n.startswith('PROP'):
            cx, cy = x + 7, y + 12
            c.rect(x + 4, y + 2, x + 15, y + 21, '1')
            for k in range(3): c.rect(x + 13, y + 2 + k * 8, x + 15, y + 5 + k * 8, '2')
            col = '4' if s == 1 else '2'
            if s < 2:
                c.ell(x + 4, y + 5, 3.5, 6, col); c.ell(x + 4, y + 18, 3.5, 6, col)
                c.rect(x + 5, y + 9, x + 12, y + 14, col); c.rect(x + 8, y + 10, x + 10, y + 11, '.' if s else '3')
            else: c.rect(x + 6, y + 6, x + 11, y + 17, '.')
    return fix(c)
PK0 = [('TUBO SUPERIOR', 0, 3, 4, 3, 2, 1), ('TUBO INFERIOR', 0, 3, 6, 3, 2, 1), ('TORRE DE COMUNICACIONES', 0, 10, 1, 2, 2, 1)]
PK1 = [('PROPULSOR', 1, 1, 4, 4, 3, 2)]

# ================================================================= 2 · NERPA-7
PN = [('TORRETA SUPERIOR', 0, 1, 1, 4, 2, 0), ('TORRETA INFERIOR', 0, 1, 13, 4, 2, 0),
      ('DISTRIBUIDOR 1', 0, 5, 3, 3, 2, 1), ('DISTRIBUIDOR 2', 0, 4, 7, 3, 2, 1), ('DISTRIBUIDOR 3', 0, 5, 11, 3, 2, 1),
      ('NÚCLEO DE MANDO', 0, 8, 7, 4, 2, 2)]
def nerpa(st, vista=0):
    c = C(80, 128)
    # torre y cúpula
    c.rect(44, 0, 60, 14, '1'); c.rect(44, 0, 60, 1, '3'); c.rect(40, 12, 64, 15, '3')
    for x in range(46, 60, 4): c.rect(x, 5, x + 1, 8, '2')
    shade(c, 54, 46, 32, 32, '1111222333', lx=-.5, ly=-.8, dith=.25, clip=lambda x, y: y < 48)
    # cuerpo
    c.rect(22, 48, 79, 111, '1')
    c.rect(22, 48, 79, 50, '3'); c.rect(22, 80, 79, 81, '3')
    for x in range(30, 80, 12): c.rect(x, 52, x, 78, '2'); c.rect(x + 6, 84, x + 6, 110, '2')
    for y in (54, 72, 88, 104):
        for x in range(26, 78, 12): c.rect(x, y, x + 1, y + 1, '3')
    # trébol nuclear
    c.ell(58, 36, 8, 13, '3'); c.ell(58, 36, 1.6, 2.6, '1')
    for k in range(3):
        a = math.radians(90 + 120 * k)
        poly(c, [(58 + 2.2 * math.cos(a - .5) / 1, 36 + 4 * math.sin(a - .5)), (58 + 6.6 * math.cos(a - .5), 36 + 11 * math.sin(a - .5)),
                 (58 + 6.6 * math.cos(a + .5), 36 + 11 * math.sin(a + .5)), (58 + 2.2 * math.cos(a + .5), 36 + 4 * math.sin(a + .5))], '1')
    star(c, 64, 66, 13, '2'); 
    # base y zócalo
    poly(c, [(22, 111), (79, 111), (79, 127), (10, 127)], '1'); c.rect(20, 111, 79, 112, '3')
    # tuberías
    tube(c, [(20, 116), (14, 124), (30, 124)], 4, '122'); tube(c, [(20, 12), (26, 16), (28, 26)], 5, '122')
    for i, (n, l, pc, pr, w, h, g) in enumerate(PN):
        x, y, s = pc * 4, pr * 8, st
        if n.startswith('TORRETA'):
            c.rect(x + 5, y, x + 15, y + 15, '1')
            c.rect(x + 6, y + 1, x + 15, y + 2, '3'); c.rect(x + 5, y + 13, x + 15, y + 14, '2')
            if s == 0: c.rect(x, y + 5, x + 7, y + 6, '3'); c.rect(x, y + 9, x + 7, y + 10, '3'); c.rect(x + 8, y + 5, x + 13, y + 10, '2')
            if s == 1: c.rect(x, y + 5, x + 3, y + 6, '3'); c.rect(x, y + 9, x + 3, y + 10, '3'); c.rect(x + 4, y + 4, x + 13, y + 11, '4'); c.rect(x + 8, y + 6, x + 10, y + 9, '.')
            if s == 2: c.rect(x + 5, y + 1, x + 13, y + 9, '.'); c.line(x + 6, y + 8, x + 12, y + 3, '1')
        if n.startswith('DISTR'):
            c.rect(x, y, x + 11, y + 15, '1'); c.rect(x, y, x + 11, y + 1, '3'); c.rect(x, y + 14, x + 11, y + 15, '3')
            col = {0: '2', 1: '4', 2: '.'}[s]
            for k in range(3): c.rect(x + 1 + k * 4, y + 4, x + 2 + k * 4, y + 11, col)
            if s == 1: c.rect(x, y + 6, x + 11, y + 9, '4')
        if n.startswith('NÚC'):
            c.rect(x, y, x + 15, y + 15, '1'); c.box(x, y, x + 15, y + 15, '3')
            if s == 0:
                for k in range(4): c.rect(x + 2 + 3 * k, y + 2, x + 3 + 3 * k, y + 13, '2')
            if s == 1:
                c.rect(x, y, x + 15, y + 15, '1'); c.ell(x + 8, y + 8, 7, 7.5, '4'); c.ell(x + 8, y + 8, 3, 3.5, '.')
            if s == 2: c.rect(x + 2, y + 2, x + 13, y + 13, '.')
    return fix(c)

# ================================================================= 3 · X66
PX = [('CAPARAZÓN CELULAR', 0, 1, 6, 3, 4, 0), ('MEMBRANA SUPERIOR', 0, 4, 2, 3, 3, 1), ('MEMBRANA CENTRAL', 0, 5, 7, 3, 3, 1),
      ('MEMBRANA INFERIOR', 0, 4, 12, 3, 3, 1), ('NÚCLEO X66', 0, 9, 6, 5, 4, 2)]
def x66(st, vista=0):
    c = C(80, 128)
    cx, cy = 45, 64
    # brazos orgánicos
    for (a, b, d) in (((44, 40), (30, 14), (8, 2)), ((50, 34), (58, 14), (76, 0)), ((44, 88), (30, 112), (8, 126)), ((52, 92), (60, 112), (78, 127)),
                      ((30, 52), (16, 44), (2, 34)), ((30, 76), (16, 84), (2, 96)), ((66, 60), (74, 56), (79, 44)), ((66, 72), (74, 80), (79, 92))):
        tube(c, [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b, d], lambda t: 8 - 6 * t, '112')
    tex = lambda x, y, u, v: .28 * math.sin(x * .55 + math.sin(y * .16) * 2.2) * math.sin(y * .22 + x * .1)
    shade(c, cx, cy, 31, 50, '11112223', tex=tex, dith=.15)
    # placas humanas: remaches y junta recta (origen artificial)
    for y in range(30, 100, 14): c.rect(66, y, 73, y + 1, '1'); c.rect(68, y + 4, 69, y + 5, '3')
    # huevos luminosos
    for (x, y, r) in ((40, 36, 5), (58, 32, 6), (62, 92, 6), (42, 94, 5), (68, 64, 5)):
        shade(c, x, y, r, r * 1.6, '1233', dith=0)
    for i, (n, l, pc, pr, w, h, g) in enumerate(PX):
        x, y, s = pc * 4, pr * 8, st
        X, Y = x + w * 2, y + h * 4
        if n.startswith('CAPA'):
            if s < 2:
                shade(c, X, Y, 6, 16, '1123' if s == 0 else '1222', dith=.1)
                for k in (-8, 0, 8): c.rect(x + 1, Y + k, x + 10, Y + k, '1')
                if s == 1: c.ell(X, Y, 3.5, 8, '4')
            else: c.rect(x, y, x + 11, y + 31, '.'); c.rect(x + 8, y + 2, x + 9, y + 29, '1')
        if n.startswith('MEMB'):
            if s == 0: shade(c, X, Y, 6, 11.5, '1122', dith=.1); c.line(x + 1, Y, x + 10, Y, '3'); c.line(x + 3, Y - 5, x + 9, Y - 5, '1'); c.line(x + 3, Y + 5, x + 9, Y + 5, '1')
            if s == 1: c.ell(X, Y, 6, 11.5, '2'); c.ell(X, Y, 4.6, 8.8, '4'); c.ell(X - .5, Y, 1.6, 3, '.')
            if s == 2: c.ell(X, Y, 6, 11.5, '1'); c.ell(X, Y, 4.5, 8.5, '.')
        if n.startswith('NÚC'):
            c.ell(X, Y, 10, 16, '1')
            if s == 0:
                for k in range(8):
                    a = math.radians(45 * k); c.line(X, Y, X + 9 * math.cos(a), Y + 15 * math.sin(a), '2')
                c.ell(X, Y, 4, 6.5, '3')
            if s == 1:
                c.ell(X, Y, 9, 14.5, '4'); ring(c, X, Y, 6.5, 10.5, .25, '.'); c.ell(X, Y, 2, 3, '.')
            if s == 2: c.ell(X, Y, 8, 13, '.')
    return fix(c)

# ================================================================= 4 · ZOMBIE DEL MAR
# Calavera desollada: hueso (3), carne viva y sangre (2), sombra y coágulo (1); el negro de las cuencas es el fondo.
PZ = [('CADENA SUPERIOR', 0, 1, 4, 3, 2, 0), ('CADENA INFERIOR', 0, 1, 12, 3, 2, 0),
      ('OJO IZQUIERDO', 0, 6, 6, 3, 2, 1), ('OJO DERECHO', 0, 12, 6, 3, 2, 1), ('OJO CENTRAL', 0, 9, 3, 3, 2, 2)]
def _dentro(pts, u, v):
    d = False
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        if (y0 > v) != (y1 > v) and u < x0 + (v - y0) * (x1 - x0) / (y1 - y0): d = not d
    return d
def _lin(c, pts, col, g=0):
    """trazo en unidades reales (u = x * 1.71), grosor extra g hacia la derecha"""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for k in range(g + 1): c.line(x0 / A + k, y0, x1 / A + k, y1, col)
def _gota(c, u, v, l, g=1):
    """reguero de sangre que acaba en gota"""
    x = round(u / A)
    c.rect(x, v, x + g - 1, v + l, '2'); c.rect(x - (g == 1), v + l - 1, x + g - (g > 1), v + l + 1, '2'); c.set(x, v + l + 2, '1')
SOC_I = [(33, 47), (42, 45), (60, 57), (66, 64), (60, 71), (46, 73), (36, 66)]          # cuencas: ceño caído hacia la nariz
SOC_D = [(78, 64), (84, 57), (102, 45), (112, 47), (110, 66), (99, 73), (84, 71)]
HERIDA = [(57, 24), (64, 18), (72, 22), (80, 17), (87, 25), (91, 33), (85, 42), (76, 44), (68, 43), (59, 41), (53, 33)]
def zombie(st, vista=0):
    c = C(84, 128)
    # vértebras y nervios que cuelgan detrás de la mandíbula
    for (p, r) in (([(118, 70), (134, 84), (142, 104)], 4), ([(112, 96), (126, 108), (130, 127)], 3), ([(122, 40), (136, 30), (143, 12)], 3), ([(34, 100), (28, 114), (32, 127)], 2.4)):
        tube(c, [(a / A, b) for a, b in p], lambda t, r=r: r - r * .5 * t, '112')
    # cráneo y pómulos
    def hueso(u, v):
        d1 = ((u - 72) / 56) ** 2 + ((v - 42) / 41) ** 2
        d2 = ((u - 72) / 49) ** 2 + ((v - 68) / 17) ** 2
        m = abs(u - 72) < 29 - (v - 78) * .22 and 60 < v < 98
        if d1 > 1 and d2 > 1 and not m: return None
        l = -9
        if d1 <= 1: z = math.sqrt(1 - d1); l = max(l, -.42 * (u - 72) / 56 - .5 * (v - 42) / 41 + .72 * z)
        if d2 <= 1: z = math.sqrt(1 - d2); l = max(l, -.35 * (u - 72) / 49 - .8 * (v - 68) / 17 + .55 * z)
        if m: l = max(l, .62 - .010 * abs(u - 66) - .006 * (v - 78))
        return l
    for y in range(128):
        for x in range(84):
            u, v = (x + .5) * A, y + .5; l = hueso(u, v)
            if l is None: continue
            l += ((x + y) % 2 - .5) * .13
            for q in (SOC_I, SOC_D):                                  # sombra hundida alrededor de las cuencas
                cu = sum(a for a, b in q) / len(q); d = math.hypot((u - cu) / 21, (v - 60) / 18)
                if d < 1.15: l -= .34 * (1.15 - d) * 2
            tem = math.hypot((u - (18 if u < 72 else 126)) / 15, (v - 56) / 15)   # sienes hundidas
            if tem < 1: l -= .5 * (1 - tem)
            c.p[y][x] = '3' if l > .30 else '2' if l > .02 else '1'
    # media cara derecha en carne viva: fibras de músculo de la sien al pómulo
    for k in range(9):
        a = 104 + k * 2.9; _lin(c, [(a, 34 + k * 2.2), (a + 2 - k * .5, 60), (96 + k * 2.6, 80)], '1' if k % 3 == 0 else '2', 0 if k % 3 else 1)
    # suturas y grietas
    _lin(c, [(38, 12), (44, 20), (41, 27), (47, 34), (45, 41)], '1'); _lin(c, [(44, 20), (52, 22), (57, 28)], '1'); _lin(c, [(96, 8), (92, 15), (98, 21), (95, 28), (102, 33)], '1'); _lin(c, [(41, 27), (33, 30), (30, 36)], '1')
    # mandíbula, desencajada
    J = [(30, 84), (37, 88), (43, 106), (56, 114), (88, 114), (101, 106), (107, 88), (114, 84), (112, 104), (102, 120), (88, 127), (56, 127), (42, 120), (32, 104)]
    for y in range(80, 128):
        for x in range(84):
            u, v = (x + .5) * A, y + .5
            if _dentro(J, u, v):
                l = .75 - abs(u - 60) * .011 - max(0, v - 119) * .07 + ((x + y) % 2 - .5) * .13
                c.p[y][x] = '3' if l > .30 else '2' if l > .02 else '1'
    # tendones entre pómulo y mandíbula
    for s, us in ((-1, (31, 35, 39, 43)), (1, (101, 105, 109, 113))):
        for k, u in enumerate(us): _lin(c, [(u, 74 + (k % 2) * 2), (u - s * 2, 90), (u - s * 1, 108 - (k if s < 0 else 3 - k) * 0)], '12'[k % 2], 1 if k % 2 else 0)
    # boca negra y dientes largos
    boca = [(44, 97), (100, 97), (99, 106), (92, 114), (52, 114), (45, 106)]
    for y in range(94, 116):
        for x in range(84):
            if _dentro(boca, (x + .5) * A, y + .5): c.p[y][x] = '.'
    c.rect(26, 90, 58, 91, '2')
    for k, (x, l) in enumerate(((26, 8), (30, 10), (34, 9), (38, 11), (42, 11), (46, 9), (50, 13), (54, 8))):
        c.rect(x, 91, x + 2, 91 + l, '3'); c.set(x + 2, 91 + l, '.'); c.set(x, 91 + l, '.' if k % 2 else '3'); c.rect(x + 3, 89, x + 3, 91 + l, '1' if 91 + l < 97 else '1'); c.rect(x, 91, x + 2, 92, '2')
        for y in range(98, 92 + l): c.set(x + 3, y, '.')
    for x, l in ((30, 6), (34, 8), (38, 5), (46, 7), (50, 5)):
        c.rect(x, 115 - l, x + 2, 115, '3'); c.set(x, 115 - l, '.'); c.rect(x, 114, x + 2, 116, '2'); c.rect(x + 3, 113, x + 3, 117, '1')
    # hilos de carne entre los dientes
    _lin(c, [(77, 100), (75, 106), (77, 114)], '2'); _lin(c, [(56, 100), (58, 109)], '2')
    # fosa nasal
    for q in ([(71, 66), (64, 80), (62, 86), (68, 87), (71, 82)], [(73, 66), (80, 80), (82, 86), (76, 87), (73, 82)]):
        for y in range(62, 90):
            for x in range(84):
                if _dentro(q, (x + .5) * A, y + .5): c.p[y][x] = '.'
    _lin(c, [(70, 62), (60, 82), (61, 88)], '1'); _lin(c, [(74, 62), (83, 82), (82, 88)], '1')
    # cuencas
    for q in (SOC_I, SOC_D):
        cu = sum(a for a, b in q) / len(q)
        for y in range(40, 78):
            for x in range(84):
                u, v = (x + .5) * A, y + .5
                if _dentro(q, cu + (u - cu) / 1.13, 60 + (v - 60) / 1.15): c.p[y][x] = '1'
                if _dentro(q, u, v): c.p[y][x] = '.'
    for d in range(4):
        q = '1' if d == 3 else '3'
        _lin(c, [(30, 41 + d), (43, 39 + d), (62, 52 + d), (70, 61 + d)], q, 1); _lin(c, [(74, 61 + d), (82, 52 + d), (101, 39 + d), (115, 41 + d)], q, 1)     # cejas de hueso
    # nervios que salen de las cuencas
    for p in ([(36, 68), (28, 74), (24, 84), (26, 92)], [(28, 74), (20, 76)], [(34, 52), (25, 47), (20, 38)], [(25, 47), (17, 50)], [(110, 50), (118, 42), (117, 32)], [(118, 42), (125, 40)], [(48, 73), (45, 80), (48, 88)], [(98, 73), (102, 82), (99, 90)], [(45, 80), (38, 84)]):
        _lin(c, p, '2'); c.set(int(p[-1][0] / A), int(p[-1][1]) + 1, '2')
    # herida de la frente
    for y in range(12, 48):
        for x in range(84):
            u, v = (x + .5) * A, y + .5
            if _dentro(HERIDA, 72 + (u - 72) / 1.14, 31 + (v - 31) / 1.14): c.p[y][x] = '2'
            if _dentro(HERIDA, u, v): c.p[y][x] = '1'
    # sangre
    for g in ((52, 73, 13, 2), (58, 72, 7, 1), (92, 73, 11, 2), (104, 71, 8, 1), (60, 42, 7, 1), (84, 43, 6, 1), (66, 87, 5, 1), (79, 87, 7, 1), (60, 119, 5, 1), (82, 118, 6, 1), (30, 66, 9, 1), (43, 76, 16, 1), (99, 73, 13, 1), (68, 43, 13, 2), (76, 44, 8, 1), (50, 30, 5, 1)): _gota(c, *g)
    for i, (n, l, pc, pr, w, h, g) in enumerate(PZ):
        x, y, s = pc * 4, pr * 8, st
        X, Y = x + w * 2, y + h * 4
        if n.startswith('CADENA'):
            if pr > 8: c.rect(x, y, x + 6, y + 15, '.')
            if s < 2:
                c.rect(x, y + 1, x + 11, y + 14, '.' if pr > 8 else '1') if pr > 8 else [c.ell(x + 2 + 4 * k, y + 8, 3.4, 7.4, '1') for k in range(3)]
                q = '4' if s == 1 else '3'
                for k in range(3): c.ell(x + 2 + 4 * k, y + 8, 2.4, 5.5 if k % 2 == 0 else 3.4, q); c.rect(x + 1 + 4 * k, y + 7, x + 2 + 4 * k, y + 8, '.')
                if s == 1: c.rect(x + 4, y + 3, x + 7, y + 12, '4')
            else: c.rect(x + 9, y + 6, x + 11, y + 9, '1')
        else:
            cen = n.endswith('CENTRAL')
            if cen:
                for yy in range(y, y + 16):
                    for xx in range(x, x + 12):
                        if _dentro(HERIDA, (xx + .5) * A, yy + .5): c.p[yy][xx] = '1'
            if s == 0:
                if cen: c.ell(X, Y, 5, 5.5, '2'); c.line(x + 1, Y, x + 10, Y, '.'); c.line(x + 1, Y + 1, x + 10, Y + 1, '.'); c.line(X - 2, Y - 4, X - 3, Y - 7, '2')
                else: c.ell(X, Y + 1, 2.6, 4, '1'); c.rect(X - 1, Y, X, Y + 2, '2')            # un ascua al fondo de la cuenca
            if s == 1:
                c.ell(X, Y, 5.8, 7.8, '1'); c.ell(X, Y, 5, 6.8, '4'); c.rect(X - 1, Y - 4, X, Y + 4, '.')
                for a, b in ((-5, -5), (4, -6), (-5, 5), (4, 5)): c.line(X + a, Y + b, X + a * .6, Y + b * .5, '2')          # venas
            if s == 2:
                c.ell(X, Y, 5, 7, '.')
                c.line(X - 2, Y - 6, X - 1, Y + 1, '2'); c.line(X + 2, Y - 5, X + 1, Y + 4, '1')                             # nervio arrancado
    return fix(c)

# ================================================================= 5 · LEVIATÁN
PL = [('PÁRPADO SUPERIOR', 0, 5, 3, 3, 3, 0), ('PÁRPADO CENTRAL', 0, 4, 7, 3, 2, 0), ('PÁRPADO INFERIOR', 0, 5, 10, 3, 3, 0),
      ('NODO 1', 0, 1, 0, 2, 2, 1), ('NODO 2', 0, 0, 4, 2, 2, 1), ('NODO 3', 0, 0, 10, 2, 2, 1), ('NODO 4', 0, 1, 14, 2, 2, 1),
      ('OJO DE LEVIATÁN', 0, 10, 5, 5, 6, 2)]
def leviatan(st, vista=0):
    c = C(80, 128)
    # tentáculos hacia los nodos
    for (a, b, d) in (((36, 26), (20, 18), (6, 8)), ((26, 46), (14, 44), (4, 40)), ((26, 82), (14, 84), (4, 88)), ((36, 102), (20, 110), (6, 120)),
                      ((56, 18), (66, 8), (79, 4)), ((56, 110), (66, 120), (79, 124))):
        tube(c, [a, b, d], lambda t: 9 - 5 * t, '112')
    tex = lambda x, y, u, v: .22 * math.sin(math.atan2(v, u) * 14 + (u * u + v * v) * 5)
    shade(c, 50, 64, 33, 56, '11112223', tex=tex, dith=.12)
    ring(c, 50, 64, 33, 56, .05, '2')
    # cuenca y esclerótica
    c.ell(50, 64, 22, 34, '1'); ring(c, 50, 64, 22, 34, .09, '3')
    c.ell(50, 64, 19.5, 30, '.')
    for k in range(24):
        a = math.radians(15 * k + 7); c.line(50 + 12 * math.cos(a), 64 + 19 * math.sin(a), 50 + 18.5 * math.cos(a), 64 + 28.5 * math.sin(a), '1' if k % 2 else '2')
    for i, (n, l, pc, pr, w, h, g) in enumerate(PL):
        x, y, s = pc * 4, pr * 8, st
        X, Y = x + w * 2, y + h * 4
        if n.startswith('PÁRP'):
            if s < 2:
                poly(c, [(x, Y), (x + 5, y), (x + 11, y + 1), (x + 11, y + h * 8 - 2), (x + 5, y + h * 8 - 1)], '2')
                c.line(x, Y, x + 5, y, '3'); c.line(x + 5, y, x + 11, y + 1, '3'); c.line(x + 3, Y + 4, x + 10, y + h * 8 - 3, '1'); c.line(x + 4, Y, x + 11, Y - 2, '1')
                if s == 1: c.ell(X + .5, Y, 4, h * 2.4, '4'); c.rect(X, Y - 1, X + 1, Y + 1, '.')
            else: poly(c, [(x + 6, Y), (x + 11, y + 4), (x + 11, y + h * 8 - 5)], '1')
        if n.startswith('NODO'):
            c.ell(X, Y, 4, 7.5, '1')
            if s == 0: ring(c, X, Y, 4, 7.5, .3, '2'); c.ell(X, Y, 1.7, 3, '3')
            if s == 1: c.ell(X, Y, 3.6, 7, '4'); c.ell(X, Y, 1.3, 2.4, '.')
            if s == 2: c.ell(X, Y, 2.8, 5, '.')
        if n.startswith('OJO'):
            if s < 2: shade(c, X, Y, 9.8, 22, '2222333' if s == 0 else '1222', dith=.1)
            if s == 0: poly(c, [(X, Y - 20), (X + 2, Y), (X, Y + 20), (X - 2, Y)], '1'); c.rect(X - 7, Y - 1, X + 7, Y, '1')
            if s == 1: ring(c, X, Y, 9.8, 22, .16, '2'); c.ell(X, Y, 7.6, 17, '4'); poly(c, [(X, Y - 17), (X + 3, Y), (X, Y + 17), (X - 3, Y)], '.')
            if s == 2: c.ell(X, Y, 9, 20, '1'); c.ell(X, Y, 7, 16, '.')
    return fix(c)

#            fn, W, H, fila de campo, byte de ventana en reposo, partes, colores pf0-3 y destello de pf3
JEFES = {
 1: dict(fn=k88, W=24, H=10, R=5, K=24, partes=PK0 + PK1, vistas=2, pal=(0x42, 0x46, 0x0E, 0x2A, 0x1E), hp=[15, 15, 14, 44],
         bk=[0x00, 0x90] + [0x92] * 5 + [0x90] * 7 + [0x80] * 4 + [0x00] * 2),
 2: dict(fn=nerpa, W=20, H=16, R=2, K=26, partes=PN, vistas=1, pal=(0x04, 0x34, 0x0A, 0x2C, 0x2E), hp=[18, 18, 16, 16, 16, 50],
         bk=[0x00] * 8 + [0x20] * 4 + [0x22] * 4 + [0x30, 0x32, 0x32, 0x32]),
 3: dict(fn=x66, W=20, H=16, R=2, K=26, partes=PX, vistas=1, pal=(0xB4, 0xC8, 0xDC, 0x58, 0x5E), hp=[28, 20, 20, 20, 62],
         bk=[0x00] * 4 + [0xB0] * 8 + [0xB2] * 6 + [0xB0] * 2),
 4: dict(fn=zombie, W=21, H=16, R=2, K=25, partes=PZ, vistas=1, pal=(0x40, 0x44, 0x0C, 0x1E, 0x0E), hp=[20, 20, 28, 28, 66],
         bk=[0x00] * 20),
 5: dict(fn=leviatan, W=20, H=16, R=2, K=26, partes=PL, vistas=1, pal=(0x62, 0x58, 0xAC, 0x1C, 0x0E), hp=[18, 18, 18, 15, 15, 15, 15, 78],
         bk=[0x00] * 2 + [0x70] * 6 + [0x00] * 4 + [0x60] * 6 + [0x50] * 2),
}
if __name__ == '__main__':
    from PIL import Image
    from pal import atari_rgb
    im = Image.new('RGB', (1500, 1150))
    k = 0
    for j, d in JEFES.items():
        for v in range(d['vistas']):
            for s in (0, 1):
                c = d['fn'](s, v); P = d['pal']
                t = Image.new('RGB', (c.w, d['H'] * 8))
                for y in range(d['H'] * 8):
                    for x in range(c.w):
                        ch = c.p[y][x]; t.putpixel((x, y), atari_rgb(([d['bk'][d['R'] + y // 8]] + list(P))['.1234'.index(ch)]))
                t = t.resize((int(c.w * 1.71 * 2.1), int(d['H'] * 8 * 2.1)), 0)
                im.paste(t, ((k % 4) * 372, (k // 4) * 285)); k += 1
    im.save('/home/claude/x.png')
