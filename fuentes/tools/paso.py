"""comprueba que siempre queda un paso: hueco libre (en filas de píxel) alcanzable en cada columna"""
import sys; sys.path[:0]=['gfx','tools']
import niveles
for f in range(1,6):
    n=niveles.cierra(niveles.FASES[f]()); prev=[(50,150)]; malos=[]
    for c in range(n.cols):
        # caracteres sólidos como en el juego (>=6 píxeles)
        s=[sum(n.solid[r*8+y][c*4+x] for y in range(8) for x in range(4))>=6 for r in range(20)]
        g=[];r=0
        while r<20:
            if not s[r]:
                a=r
                while r<20 and not s[r]: r+=1
                g.append((a*8,r*8))
            else: r+=1
        ok=[(a,b) for a,b in g if b-a>=24 and any(min(b,d)-max(a,e)>=16 for e,d in prev)]
        if f==1: ok=[(max(a,40),b) for a,b in ok if b-max(a,40)>=24]
        m=max((b-a for a,b in ok),default=0)
        if m<40: malos.append((c,m))
        prev=ok or prev
    print(f,'columnas con paso < 5 filas:',malos)
