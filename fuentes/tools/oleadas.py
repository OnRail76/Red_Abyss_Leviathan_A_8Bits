"""RED ABYSS · coreógrafo de oleadas. Cada enemigo sale con una trayectoria que se ha simulado contra el mapa:
si roza el decorado, se prueba otra formación, otra altura, otra trayectoria o se corre unas columnas.
Coordenadas del juego: x = HPOS (212 = borde derecho), y = línea (42 = arriba); el decorado avanza 1 px cada 2 cuadros."""
import math, random
W_ENT, X0 = 212, 212
# ---------------------------------------------------------------- trayectorias: pasos (cuadros, vx, vy en 1/16 px, dispara)
def curva(f, n, paso=8):
    """muestrea f(t) -> (x, y) cada 'paso' cuadros y devuelve pasos con el error compensado"""
    o = []; x = y = 0.; 
    for k in range(1, n // paso + 1):
        a, b = f(k * paso); vx = max(-120, min(120, round((a - x) / paso * 16))); vy = max(-120, min(120, round((b - y) / paso * 16)))
        o.append([paso, vx, vy, 0]); x += vx * paso / 16; y += vy * paso / 16
    return o
def T(): 
    P = {}
    P['RECTA'] = ([[120, -34, 0, 0]], 0)
    s = curva(lambda t: (-2.0 * t, 20 * math.sin(2 * math.pi * t / 96)), 96); s[5][3] = 1; P['SENO'] = (s, 0)
    b = [[40, -36, 0, 0]] + curva(lambda t: (-22 * math.sin(2 * math.pi * t / 64) - .3 * t, 22 - 22 * math.cos(2 * math.pi * t / 64)), 64) + [[120, -38, 0, 0]]; b[5][3] = 1; P['BUCLE'] = (b, len(b) - 1)
    g = [[54, -38, 0, 0]] + curva(lambda t: (-24 * math.sin(math.pi * t / 40), 24 - 24 * math.cos(math.pi * t / 40)), 40) + [[120, 40, 0, 0]]; g[3][3] = 1; P['GANCHO'] = (g, len(g) - 1)
    P['PICADO'] = ([[26, -30, 0, 0], [8, -30, 10, 0], [36, -32, 24, 0], [8, -34, 10, 1], [120, -40, 0, 0]], 4)
    P['PARADA'] = ([[14, -48, 0, 0], [8, -20, 0, 0], [28, 0, 8, 0], [28, 0, -8, 1], [8, 14, 0, 1], [120, 46, 0, 0]], 5)
    P['ESCALON'] = ([[16, -38, 0, 0], [8, -8, 36, 0], [16, -38, 0, 1], [8, -8, -36, 0]], 0)
    P['CARGA'] = ([[14, -32, 0, 0], [6, 0, 12, 0], [6, 0, -12, 0], [6, 0, 12, 0], [6, 0, -12, 1], [120, -72, 0, 0]], 5)
    P['CRUCE'] = ([[120, -34, 13, 0]], 0)
    d = [[52, 34, 0, 0]] + curva(lambda t: (20 * math.sin(math.pi * t / 32), 20 - 20 * math.cos(math.pi * t / 32)), 32) + [[120, -44, 0, 0]]; d[1][3] = 1; P['DETRAS'] = (d, len(d) - 1)
    return P
TR = T(); NOM = list(TR)
def anda(nom, espejo, x, y, n=420):
    """posiciones cuadro a cuadro, con la misma aritmética que el 6502 (fracciones de 1/256)"""
    p, vu = TR[nom]; k = 0; c = 0; X, Y = x * 256, y * 256; o = []
    for t in range(n):
        if c == 0: c = p[k][0]; vx, vy = p[k][1], p[k][2] * (-1 if espejo else 1); k = k + 1 if k + 1 < len(p) else vu
        c -= 1; X += vx * 16; Y += vy * 16
        if X < 36 * 256 or X >= 216 * 256: break
        o.append((X >> 8, Y >> 8))
    return o
# ---------------------------------------------------------------- formaciones: (retraso, dy, espejo)
FORM = {
 'V': [(0, 0, 0), (9, -20, 0), (0, 20, 0), (9, -40, 0), (0, 40, 0)], 'MURO': [(0, -36, 0), (0, -12, 0), (0, 12, 0), (0, 36, 0)], 'MURO3': [(0, -24, 0), (0, 0, 0), (0, 24, 0)],
 'DIAG': [(0, -40, 0), (10, -20, 0), (10, 0, 0), (10, 20, 0), (10, 40, 0)], 'DIAGA': [(0, 40, 0), (10, 20, 0), (10, 0, 0), (10, -20, 0), (10, -40, 0)],
 'PINZA': [(0, -46, 0), (0, 46, 1), (22, -22, 0), (0, 22, 1)], 'TIJERA': [(0, -34, 0), (0, 34, 1)], 'PAR': [(0, -14, 0), (12, 14, 0)], 'FLECHA': [(0, -20, 0), (0, 20, 0), (10, 0, 0)],
 'TRIO': [(0, -22, 0), (14, 0, 0), (14, 22, 0)], 'SOLO': [(0, 0, 0)]}
CASA = {'RECTA': 'V DIAG DIAGA MURO', 'SENO': 'V MURO DIAG TRIO', 'BUCLE': 'DIAG DIAGA MURO3 TRIO PAR', 'GANCHO': 'PINZA MURO3 TRIO TIJERA PAR', 'PICADO': 'PINZA TIJERA DIAG TRIO PAR', 'PARADA': 'MURO FLECHA V MURO3 PAR',
        'ESCALON': 'DIAG V TRIO PAR', 'CARGA': 'MURO MURO3 FLECHA PAR', 'CRUCE': 'TIJERA PINZA TRIO', 'DETRAS': 'TIJERA PAR SOLO'}
class Coreo:
    def __init__(s, SO, fase, tipos, buzo, semilla=7):
        s.SO, s.C, s.f, s.t, s.bz = SO, len(SO), fase, tipos, buzo; s.r = random.Random(semilla + fase)
        s.uso = {}; s.uf = {}; s.viv = []; s.log = []; s.oc = {}
        s.ymin = 82 if fase == 1 else 48; s.ymax = 188
    def solido(s, x0, x1, y0, y1, col, t):
        """¿hay decorado en el rectángulo de pantalla, t cuadros después de llegar a la columna col?"""
        w = col * 4 + t / 2 - 35; a, b = int((w + max(x0, 36)) // 4), int((w + min(x1, 222)) // 4); r0, r1 = max(0, int((y0 - 42) // 8)), min(19, int((y1 - 42) // 8))
        for c in range(a, b + 1):
            if c >= s.C: return False
            for r in range(r0, r1 + 1):
                if s.SO[c][r]: return True
        return False
    def limpio(s, pos, w, h, col, t0, m=3):
        for k, (x, y) in enumerate(pos):
            if k % 3: continue
            if y < s.ymin or y + h > s.ymax: return False
            if s.solido(x - m, x + w + m, y - m, y + h + m, col, t0 + k): return False
        return True
    def cruces(s, L, h):
        """parte del tiempo en que dos sprites de dos colores comparten fila (parpadearían)"""
        T_ = {}
        for t0, pos in L:
            for k in range(0, len(pos), 4): T_.setdefault((t0 + k) // 4, []).append(pos[k][1])
        n = sum(1 for v in T_.values() if any((min(a, b) + h + 1 - 43) // 8 >= (max(a, b) - 43) // 8 for i, a in enumerate(v) for b in v[i + 1:]))
        return n / max(1, len(T_))
    # filas de pantalla ocupadas en cada instante (cada 4 cuadros): dos enemigos de dos colores en la misma fila parpadean
    def marca(s, col, L, h):
        for t0, pos in L:
            for k in range(0, len(pos), 4): s.oc.setdefault((col * 8 + t0 + k) // 4, []).append(((pos[k][1] - 43) // 8, (pos[k][1] + h - 43) // 8))
    def estorba(s, col, L, h):
        n = m = 0
        for t0, pos in L:
            for k in range(0, len(pos), 4):
                a, b = (pos[k][1] - 43) // 8, (pos[k][1] + h - 43) // 8; n += 1; m += any(a <= d and b >= c for c, d in s.oc.get((col * 8 + t0 + k) // 4, ()))
        return m / max(1, n)
    def ruta(s, caja, y, h, t0):
        o = []
        for k in range(0, 700):
            q = caja(k)
            if q is None or q[1] < 37: break
            o.append((q[0], y + (q[2] + q[3] - h) / 2))
        return (t0, o)
    def vivos(s, col, dur, n):
        """objetos ya en pantalla en ese intervalo (en columnas)"""
        return sum(m for a, b, m in s.viv if a < col + dur / 8 and b > col)
    def baile(s, col, tipo, maxn=5, corre=(0, 2, 4, -2, 6, 8, 10, 12), fin=None):
        w, h = s.t[tipo]; mejor = None
        for d in corre:
            c = col + d
            for tr in s.r.sample(list(CASA), len(CASA)):
                for fo in CASA[tr].split():
                    F = FORM[fo]
                    for esp in (0, 1):
                        for yc in range(s.ymin, s.ymax - h, 6):
                            t = 0; L = []; M = []
                            if any(not s.ymin <= yc + dy <= s.ymax - h for _, dy, _ in F): continue
                            for k, (dt, dy, e) in enumerate(F[:maxn]):
                                t += dt; e ^= esp; x = 38 if tr == 'DETRAS' else X0; pos = anda(tr, e, x, yc + dy)
                                if not s.limpio(pos, w, h, c, t): break
                                L.append((t, pos)); M.append((dt, yc + dy, tr, e))
                            else:
                                if s.cruces(L, h) > .12 or s.estorba(c, L, h) > .12: continue
                                dur = max(a + len(p) for a, p in L); 
                                if s.vivos(c, dur, 0) + len(M) > 7: continue
                                if fin and c + t / 8 > fin: continue
                                v = len(M) * 2.2 - 2.6 * s.uso.get(tr, 0) - 1.3 * s.uf.get(fo, 0) - abs(d) * .12 + s.r.random() * 1.5 + {'RECTA': -1.5, 'CARGA': 0, 'PARADA': 0, 'DETRAS': 1}.get(tr, 2.4) + max(abs(a[1] - b[1]) for a in M for b in M) * .012
                                if mejor is None or v > mejor[0]: mejor = (v, c, tr, fo, M, dur, L)
        if not mejor: return None
        _, c, tr, fo, M, dur, L = mejor; s.marca(c, L, h); s.uso = {k: v * .8 for k, v in s.uso.items()}; s.uf = {k: v * .8 for k, v in s.uf.items()}
        s.uso[tr] = s.uso.get(tr, 0) + 1; s.uf[fo] = s.uf.get(fo, 0) + 1; s.viv.append((c, c + dur / 8, len(M))); s.log.append((c, tipo, tr, fo, len(M)))
        return c, M
    def propio(s, col, tipo, n, caja, hueco=30, corre=(0, 2, 4, 6, -2, 8, 10, 12, 14, 16, 20), base=None, peso=1):
        """enemigo con conducta propia: caja(t) -> (x0, x1, y0, y1) relativa a su base, o None al acabar"""
        h = s.t.get(tipo, (12, 11))[1]
        for lim, q in [(l, q) for q in range(n, 0, -1) for l in (.15,)] + [(.4, 1)]:
            for d in corre:
                c = col + d; M = []; LL = []; t = 0; bs = list(base or range(s.ymin - 1, s.ymax - 20, 4)); s.r.shuffle(bs); ant = []
                for k in range(q):
                    for y in bs:
                        if any(abs(y - a) < 24 for a in ant[-2:]): continue
                        if s.va(caja, y, c, t):
                            ru = s.ruta(caja, y, h, t)
                            if s.estorba(c, [ru], h) > lim: continue
                            M.append((0 if k == 0 else hueco, y, None, 0)); LL.append(ru); ant.append(y); break
                    else: break
                    t += hueco
                if len(M) < q or s.vivos(c, 200, 0) + q > 7: continue
                s.viv.append((c, c + (t + 160) / 8, q)); s.marca(c, LL, h); s.log.append((c, tipo, 'PROPIA', '', q)); return c, M
        return None
    def va(s, caja, y, c, t):
        for k in range(0, 700, 4):
            q = caja(k)
            if q is None: return True
            x0, x1, a, b = q
            if x1 < 37: return True
            if y + a < s.ymin - 2 or y + b > s.ymax + 2: return False
            if s.solido(x0, x1, y + a, y + b, c, t + k): return False
        return True
    # ---- objetos que van con el decorado: sitio despejado y alcanzable, junto al borde derecho
    def fijo(s, col, w, h, corre=range(0, 40)):
        for d in corre:
            c = col + d; L = []
            for y in range(s.ymin + 4, s.ymax - h - 4, 3):
                if not s.solido(X0 - 12, X0 + w + 14, y - 10, y + h + 10, c, 0) and not s.solido(X0 - 44, X0 - 12, y - 2, y + h + 2, c, 0): L.append(y)
            L = [y for y in L if s.estorba(c, [s.ruta(lambda t: (212 - t / 2, 220 - t / 2, 0, h), y, h, 0)], h) < .2]
            if L: y = L[len(L) // 2]; s.marca(c, [s.ruta(lambda t: (212 - t / 2, 220 - t / 2, 0, h), y, h, 0)], h); s.viv.append((c, c + 44, 1)); return c, [(0, y, None, 0)]
        return None
    # ---- UNIDAD CERO: camina por el fondo, se planta en x = 170 mientras lanza sus misiles y se queda atrás con el decorado
    def suelo(s, X):
        c = min(s.C - 1, int(X // 4)); r = 19
        while r >= 0 and s.SO[c][r]: r -= 1
        return 42 + 8 * (r + 1)
    def buzo(s, col, corre=range(-14, 40)):
        w, h = s.bz
        for d in sorted(corre, key=abs):
            c = col + d; x = X0; oy = None; ok = True; y0 = None; ru = []
            for t in range(0, 900):
                x = x - 1 if x > 170 else 170 if t < 275 else x - (t & 1)
                if x < 60: break
                wx = c * 4 + t / 2 - 35 + x; fy = min(s.suelo(wx + 6), s.suelo(wx + 18)) - h
                if oy is None: oy = y0 = fy
                if abs(fy - oy) > 17: ok = False; break
                oy += max(-1, min(1, fy - oy))
                ru.append((x, oy))
                if t % 4 == 0 and (s.solido(x - 2, x + w, oy - 26, oy + h - 14, c, t) or oy < s.ymin + 26): ok = False; break
            if ok and s.vivos(c, 420, 0) <= 5 and s.estorba(c, [(0, ru)], h) < .25: s.marca(c, [(0, ru)], h); s.viv.append((c, c + 60, 3)); s.log.append((c, 'Z', 'BUZO', '', 1)); return c, [(0, y0, None, 0)]
        return None
def bytes_trayectorias(usadas):
    """tablas TVN (cuadros | $80 dispara; 0 = salta al paso TVX), TVX, TVY y primer paso de cada trayectoria"""
    N, X, Y, I, D = [], [], [], [], []
    for u in usadas:
        p, v = TR[u]; I.append(len(N)); b = len(N)
        for n, vx, vy, f in p: N.append(n | (0x80 if f else 0)); X.append(vx & 255); Y.append(vy & 255)
        N.append(0); X.append(b + v); Y.append(0); D.append(38 if u == 'DETRAS' else 212)
    assert len(N) < 256; return N, X, Y, I, D
