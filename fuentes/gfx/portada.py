"""RED ABYSS · dibujos propios del título (logo y sónar) y del final (ascenso). Matrices de 0-3, 160 de ancho (píxel 1.71:1)."""
import math
import numpy as np
from PIL import Image, ImageDraw
from jefes import JEFES
import sprites as SP
A = 1.71
# --- alfabeto macizo: polígonos en caja de 10 x 10 (contorno, huecos)
GL = {
 'R': ([(0,0),(8,0),(10,1.8),(10,4.8),(8.3,6.2),(10,10),(6.6,10),(5.2,6.8),(3,6.8),(3,10),(0,10)], [[(3,2.4),(7,2.4),(7,4.5),(3,4.5)]]),
 'E': ([(0,0),(10,0),(9.2,2.5),(3,2.5),(3,3.8),(8,3.8),(7.4,6.1),(3,6.1),(3,7.5),(10,7.5),(9.2,10),(0,10)], []),
 'D': ([(0,0),(7,0),(10,2.6),(10,7.4),(7,10),(0,10)], [[(3,2.5),(6,2.5),(7,3.5),(7,6.5),(6,7.5),(3,7.5)]]),
 'A': ([(3,0),(7,0),(10,10),(6.8,10),(6.2,8),(3.8,8),(3.2,10),(0,10)], [[(5,2.4),(5.8,5.8),(4.2,5.8)]]),
 'B': ([(0,0),(8,0),(9.7,1.5),(9.7,3.7),(8.5,4.9),(10,6.2),(10,8.4),(8.2,10),(0,10)], [[(3,2.3),(6.8,2.3),(6.8,3.9),(3,3.9)], [(3,6),(7,6),(7,7.7),(3,7.7)]]),
 'Y': ([(0,0),(3.4,0),(5,3.4),(6.6,0),(10,0),(6.5,6.2),(6.5,10),(3.5,10),(3.5,6.2)], []),
 'S': ([(2,0),(10,0),(9.2,2.5),(3,2.5),(3,3.8),(8,3.8),(10,5.4),(10,8.2),(8,10),(0,10),(.8,7.5),(7,7.5),(7,6.2),(2,6.2),(0,4.6),(0,1.8)], []),
 'L': ([(0,0),(3,0),(3,7.5),(10,7.5),(9.2,10),(0,10)], []),
 'V': ([(0,0),(3.3,0),(5,6.4),(6.7,0),(10,0),(6.8,10),(3.2,10)], []),
 'I': ([(0,0),(3.4,0),(3.4,10),(0,10)], []),
 'T': ([(0,0),(10,0),(9.4,2.6),(6.5,2.6),(6.5,10),(3.5,10),(3.5,2.6),(.6,2.6)], []),
 'H': ([(0,0),(3,0),(3,3.7),(7,3.7),(7,0),(10,0),(10,10),(7,10),(7,6.3),(3,6.3),(3,10),(0,10)], []),
 'N': ([(0,0),(3,0),(7,5.2),(7,0),(10,0),(10,10),(7,10),(3,4.8),(3,10),(0,10)], [])}
Q = 8
def rotulo(txt, x, y, w, h, gap, incl, ancho={}):
    """máscara (160 x alto) con el rótulo en cursiva"""
    im = Image.new('L', (160 * Q, 160 * Q)); d = ImageDraw.Draw(im); X = x
    f = lambda px, py: ((X + px * w * ancho.get(ch, 1) / 10 + (1 - py / 10) * incl) * Q, (y + py * h / 10) * Q)
    for ch in txt:
        if ch == ' ': X += w * .45; continue
        o, hs = GL[ch]; k = .34 if ch == 'I' else 1
        d.polygon([f(a, b) for a, b in o], fill=255)
        for q in hs: d.polygon([f(a, b) for a, b in q], fill=0)
        X += (w * .34 if ch == 'I' else w) + gap - (w * .22 if txt == 'LEVIATHAN' and ch in 'VA' and not (ch == 'V') else 0)
    return np.asarray(im.resize((160, 160), Image.BOX)) > 118, X
def relieve(M, a, gx, gy):
    """letra: canto en 1 (extrusión), cara en 2, filo de luz en 3"""
    H, W = M.shape
    for k in range(1, max(gx, gy) + 1):
        dx, dy = round(k * gx / max(gx, gy)), round(k * gy / max(gx, gy)); s = np.zeros_like(M); s[dy:, dx:] = M[:H - dy, :W - dx]; a[s & (a == 0)] = 1
    a[M] = 2
    up = np.zeros_like(M); up[1:] = M[:-1]; lf = np.zeros_like(M); lf[:, 1:] = M[:, :-1]
    a[M & ~up] = 3; a[M & ~lf] = 3

def letra_fina(a, txt, x, y, col):
    import font
    for ch in txt:
        g = font._G[ch]; w = 6
        for j, r in enumerate(g[:7] if ch in 'ÁÉÍÓÚ' else g[1:7]):
            for i, b in enumerate(r[:6]):
                if b == 'X': a[y + j, x + i] = col
        x += 7 if ch != ' ' else 4
    return x

# ================================================================ TÍTULO
CX, CY, RR = 80, 111, 47                # centro y radio (en líneas) del sónar
FICHAS = [(3, 65), (3, 96), (3, 127), (30, 65), (30, 96), (30, 127)]   # byte y fila de cada ficha (7 x 31)
BLIP = [(38, 30), (97, 36), (160, 24), (222, 38), (301, 31)]           # ángulo (0 = norte, horario) y distancia de cada anomalía
PAL_T = []
def titulo():
    a = np.zeros((160, 160), int)
    M, X = rotulo('RED ABYSS', 5, 3, 14.6, 29, 1.5, 9); relieve(M, a, 2, 3)
    # estela de velocidad bajo el rótulo, afilada hacia los dos lados
    for x in range(2, 158):
        g = 1.6 * min(1, (x - 2) / 40, (157 - x) / 40)
        for y in range(35, 40):
            if abs(y - 37) <= g: a[y, x] = 3 if y == 36 else 2
    M2, X2 = rotulo('LEVIATHAN', 25, 41, 11, 14, 1.8, 4); b = np.zeros_like(a); relieve(M2, b, 1, 2); a[41:60] = np.where(b[41:60] > 0, b[41:60], a[41:60])
    # sónar: anillos, cruz y corona graduada
    for y in range(64, 160):
        for x in range(48, 112):
            u, v = (x + .5 - CX) * A, y + .5 - CY; r = math.hypot(u, v)
            if any(abs(r - k) < .62 for k in (15.5, 31)) or (r < RR - 1 and (abs(u) < .9 or abs(v) < .55)): a[y, x] = 1
            if RR - 1.1 <= r <= RR + .5: a[y, x] = 2
    for k in range(0, 360, 10):
        t = math.radians(k)
        for r in range(int(RR - (5 if k % 30 == 0 else 3)), int(RR)): a[int(CY + r * math.sin(t)), int(CX + r * math.cos(t) / A)] = 2
    # fichas: marco e interrogación
    for bx, y in FICHAS:
        x = bx * 4; a[y, x:x + 28] = 1; a[y + 29, x:x + 28] = 1; a[y:y + 30, x] = 1; a[y:y + 30, x + 27] = 1
        for (i, j) in ((0, 0), (27, 0), (0, 29), (27, 29)): a[y + j, x + i] = 2
        for j, r in enumerate(('.XXXX.', 'XX..XX', '....XX', '...XX.', '..XX..', '......', '..XX..')):
            for i, c in enumerate(r):
                if c == 'X': a[y + 8 + 2 * j:y + 10 + 2 * j, x + 11 + i] = 1
    return a
def sector(x, y):
    u, v = (x + .5 - CX) * A, y + .5 - CY
    if math.hypot(u, v) > RR - 1.3: return None
    return int((math.degrees(math.atan2(u, -v)) % 360) * 128 / 360) & 127
def retratos():
    """interior de cada ficha (24 x 28): las cinco anomalías, reducidas de su dibujo del juego, y Michi"""
    out = []
    for n in range(1, 6):
        d = JEFES[n]; c = d['fn'](1 if n in (4, 5) else 0); H = d['H'] * 8; L = {'.': 0, '1': 80, '2': 170, '3': 255, '4': 255}
        im = Image.new('L', (c.w, H)); im.putdata([L[c.p[y][x]] for y in range(H) for x in range(c.w)])
        w = 24 if n == 1 else 22; h = round(H * w / c.w); h = min(28, h); im = im.resize((w, h), Image.LANCZOS)
        q = np.zeros((28, 24), int); m = np.asarray(im).astype(float); m = m / m.max() * 255
        q[(28 - h) // 2:(28 - h) // 2 + h, (24 - w) // 2:(24 - w) // 2 + w] = np.digitize(m, (52, 118, 186)); out.append(q)
    q = np.zeros((28, 24), int)                                        # Michi, con su escafandra
    for y in range(28):
        for x in range(24):
            u, v = (x + .5 - 12) * A, y + .5 - 14; r = math.hypot(u, v)
            if 12.6 < r < 14.2: q[y, x] = 1
            if (u / 9.5) ** 2 + ((v - 3) / 7.5) ** 2 < 1: q[y, x] = 2
            if -9 < v < 0 and 3 < abs(u) < 9.4 and v > -9 + abs(abs(u) - 7) * 1.7: q[y, x] = 2
            if abs(abs(u) - 4.4) < 2 and abs(v - 1) < 2: q[y, x] = 3
            if abs(abs(u) - 4.4) < .9 and abs(v - 1) < 1.6: q[y, x] = 0
            if abs(u) < 1.2 and 4 < v < 6: q[y, x] = 3
            if 2 < abs(u) < 4 and 6 < v < 7.2: q[y, x] = 0
            if 6 < abs(u) < 12 and (abs(v - 5.5) < .6 or abs(v - 7.6) < .6): q[y, x] = 3
    out.append(q); return out
def pal_titulo():
    P = []
    cara = [0x1E, 0x1E, 0x1C, 0x2A, 0x38, 0x36, 0x46, 0x44, 0x44]; canto = [0x32, 0x32, 0x32, 0x42, 0x42, 0x42, 0x40, 0x40, 0x40]
    for k in range(9): P.append([0, canto[k], cara[k], 0x0E])
    P.append([0, 0x90, 0x46, 0x4A])                                    # estela
    for v in (0xAE, 0x9C, 0x98, 0x94, 0x96): P.append([0, 0x90, v, 0x0E])
    P.append([0, 0x90, 0x94, 0x9C])
    for k in range(24): P.append([0, 0xB4, 0xB8, 0xBE])
    return P

# ================================================================ FINAL
CIELO = 128                              # filas de cielo y olas · debajo, agua
def cielo():
    a = np.zeros((CIELO, 160), int); H = 104
    def nube(cx, cy, w):
        for k, (dx, dw) in enumerate(((0, 1), (.12, .72), (-.16, .4))):
            for y in (cy - k * 2, cy - k * 2 + 1): x0 = int(cx + dx * w - dw * w / 2); a[y, max(0, x0):x0 + int(dw * w)] = 2
    nube(28, 26, 44); nube(118, 17, 58); nube(86, 45, 30); nube(148, 52, 40); nube(14, 62, 36)
    for y in range(60, H):                                              # sol saliendo
        for x in range(160):
            r = math.hypot((x + .5 - 118) * A, y - 100)
            if r < 30 and not (y > 82 and (y - 82) % 6 < (y - 82) / 7): a[y, x] = 2
    for x in range(0, 74):                                              # costa helada
        h = int(9 * abs(math.sin(x * .09 + .6)) * (1 - x / 78) + 3 * abs(math.sin(x * .37)) * (1 - x / 78))
        a[H - h:H, x] = 1; a[H - h:H - h + 1 + h // 4, x] = 3
    for y in range(H, CIELO):                                           # olas en tres planos
        for x in range(160):
            k = (y - H) // 8; p = (y - H) % 8
            c = 2.2 + 1.8 * math.sin(x * (.30 - .06 * k) + k * 2.1) + .9 * math.sin(x * .71 + k)
            a[y, x] = 3 if abs(p - c) < .8 else 1 if p > c else (1 if k else 0)
    for x in range(160):                                                # reflejo del sol y borde inferior que se deshace
        for y in range(H, CIELO):
            if abs(x - 118) < 5 + (y - H) * .35 and (y * 5 + x * 3) % 11 < 3 and y % 2: a[y, x] = 3
            if y > CIELO - 7 and (x * 7 + y * 13) % 11 < (y - CIELO + 7) * 1.6: a[y, x] = 0
    return a
OJO = 72
def ojo():
    a = np.zeros((OJO, 160), int); cy = 36
    for y in range(OJO):
        for x in range(160):
            u, v = (x + .5 - 80) * A, y + .5 - cy
            lim = 33 * max(0, 1 - (u / 112) ** 2) ** .8
            if abs(v) < lim:
                r = math.hypot(u, v)
                a[y, x] = 1 if r > 31 else 2 if r > 28 or (int(math.degrees(math.atan2(v, u)) / 9) + int(r / 9)) % 2 else 3
                if r > 31 and abs(math.sin(u * .13 + v * .4)) < .12: a[y, x] = 2
                if (u / 5.5) ** 2 + (v / 27) ** 2 < 1: a[y, x] = 0
            elif abs(v) < lim + 3: a[y, x] = 2
            elif abs(v) < lim + 9 and abs(math.sin(u * .09)) < (.5 - (abs(v) - lim) * .05): a[y, x] = 1
    return a
def rayos():
    """una fila de rayos: 80 bytes en 4 fases de medio byte; la inclinación sale de cambiar la dirección de cada línea"""
    r = np.zeros(80 * 4 + 16, int)
    for x0, w in ((6, 9), (31, 4), (52, 15), (88, 6), (107, 11), (143, 5), (168, 14), (201, 7), (226, 12), (262, 5), (281, 16)): r[x0:x0 + w] = 2
    return r
AGUA = 440                               # filas de agua entre las olas y el ojo
TOTAL = CIELO + AGUA + OJO + 20
def colores_final():
    """fondo y PF2 de cada fila del mundo"""
    bk, p2 = [], []
    ck = [(0, 0x90), (10, 0x92), (22, 0x94), (34, 0x96), (46, 0x98), (57, 0x9A), (67, 0x3A), (77, 0x3C), (87, 0x2C), (96, 0x2E), (104, 0x9A)]
    for y in range(CIELO): bk.append([c for f, c in ck if f <= y][-1]); p2.append(0x0E if y < 60 else 0x1E if y < 80 else 0x1C if y < 88 else 0x3C if y < 95 else 0x3A if y < 104 else 0x9C)
    ag = [(0, 0xAA), (22, 0xA8), (50, 0x98), (84, 0x96), (124, 0x94), (176, 0x92), (246, 0x90), (320, 0x00)]
    for y in range(AGUA):
        c = [c for f, c in ag if f <= y][-1]; n = next((k for f, k in ag if f > y), 0x00); f0 = [f for f, k in ag if f <= y][-1]; f1 = next((f for f, k in ag if f > y), y + 1)
        if (y - f0) > (f1 - f0) * .72 and y % 2: c = n                 # tramado entre un azul y el siguiente
        elif (y - f0) > (f1 - f0) * .9 and y % 4: c = n
        bk.append(c); l = min(14, (c & 15) + 2); p2.append(((c & 0xF0) or 0x90) | l if y < 210 or (y < 300 and y % 2) else 0x90 if y < 300 else 0)
    for y in range(OJO + 20): bk.append(0); p2.append(0x54 if y < OJO else 0)
    return bk, p2
ZARYA = r'''
.............#..................
.............#..#...............
.............#..#...............
.............#..#...............
............##..#...............
...........#######..............
...........########.............
...........########.............
...........########.............
...........###oo###.............
...........########.............
##.........########.............
###........########.............
###.......##########............
####.....############...........
####..####################......
#############################...
##############################..
###########################**##.
#########oo#oo#oo##########**###
################################
################################
################################
###############################.
####.#########################..
###....#####################....
###......#################......
##..............................
'''.strip('\n').split('\n')
