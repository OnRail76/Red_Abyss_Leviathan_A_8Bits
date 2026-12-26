; ===============================================================
; RED ABYSS: LEVIATHAN - EL ABISMO ALIEN - programa de una fase (FASE 1-5)
; Atari XL/XE 64 KB - 2026 Tony C. Ware
; Motor de VORTICE 6 (franjas fijas, doble bufer) con submarino, integridad, enemigos y jefes por partes nuevos
; ===============================================================
        .include "hw.inc"
HSCROL  = $D404
RING    = $A000             ; 20 filas x 128; en las paginas de texto, la pantalla
DLBUF   = $AE00
TB      = $9B80             ; 17 tablas DLI x 64
TMODE   = TB
TBK     = TB+$40
TCH     = TB+$80
TPF0    = TB+$C0
TPF1    = TB+$100
TPF2    = TB+$140
TPF3    = TB+$180
TX0     = TB+$1C0
TX1     = TB+$200
TX2     = TB+$240
TX3     = TB+$280
TC0     = TB+$2C0
TC1     = TB+$300
TC2     = TB+$340
TC3     = TB+$380
TS2     = TB+$3C0
TS3     = TB+$400
PMA     = $B000
PMB     = $B800
MAXO    = 10
ST_PLAY = 1
ST_BOSS = 2
        .segment "ZEROPAGE"
ptr:    .res 2
src:    .res 2
dst:    .res 2
colp:   .res 2
mq0:    .res 2              ; punteros del mapa (4 trozos de 5 filas)
mq1:    .res 2
mq2:    .res 2
mq3:    .res 2
tmp:    .res 8
frame:  .res 1
dlin:   .res 1
dch:    .res 1
dbk:    .res 1
shown:  .res 1              ; búfer en pantalla (0/1)
rb:     .res 1              ; búfer en preparación
rbk:    .res 1              ; banco de tablas en preparación (0/8)
pmhi:   .res 1              ; página base del búfer de sprites en preparación
ready:  .res 1
gmode:  .res 1
scroll: .res 1
mbar:   .res 2              ; música: compás actual
mpp:    .res 2              ; música: patrón
mins:   .res 2              ; música: ranuras de instrumento del tema
mt:     .res 1
mt1:    .res 1
mt2:    .res 1
mt3:    .res 1
arena:  .res 1
camx:   .res 2
coarse: .res 2
colidx: .res 2
fine:   .res 1
solid0: .res 1
state:  .res 1
trig:   .res 1
shipx:  .res 1
shipy:  .res 1
shipst: .res 1              ; 0 viva, 1 explotando, 2 invulnerable
shiptm: .res 1
lives:  .res 1
power:  .res 1
integ:  .res 1              ; integridad del casco (0-3)
score:  .res 3
hisc:   .res 3
hudd:   .res 1
hudmsg: .res 1
s0x:    .res 1
s0y:    .res 1
s1x:    .res 1              ; (libre)
s1y:    .res 1
s2y:    .res 1
sal:    .res 1              ; láseres vivos de la ráfaga: bits 0,1,2 = arriba, centro, abajo
sfan:   .res 1              ; 1 = abanico (P nivel 3)
ktyp:   .res 1              ; tipo del objeto destruido
mdrop:  .res 1
lane:   .res 1
gtm:    .res 1              ; fase 3: reloj de las erupciones              ; THALASSA: carril libre de la corriente (0-2)              ; UNIDAD CERO destruidos (sueltan P, S, P, S...)
cool:   .res 1
e0x:    .res 1
e0y:    .res 1
e0dy:   .res 1
e0dx:   .res 1
e1x:    .res 1
e1y:    .res 1
e1dy:   .res 1
e1dx:   .res 1
wv:     .res 1
spn:    .res 1
spt:    .res 1
sptyp:  .res 1
spb:    .res 1
spb2:   .res 1
spgap:  .res 1
spw:    .res 1
spk:    .res 1
pcap:   .res 1              ; cápsula pendiente (tipo), su x y su franja
pcx:    .res 1
pcb:    .res 1
nvt:    .res 1
bst:    .res 1
btm:    .res 2
bhp:    .res 1
eyefl:  .res 1
plate:  .res 1
siren:  .res 1
bassi:  .res 1
basst:  .res 1
bnote:  .res 1
lag:    .res 1
lastf:  .res 1
cheat:  .res 1              ; truco: abajo, abajo, FIRE en el título
chk:    .res 1
chkt:   .res 1
stkp:   .res 1
ctm:    .res 2              ; reloj de los estados del jefe
eyeopen:.res 1
wallk:  .res 1
bx:     .res 1              ; jefe: desplazamiento desde el borde derecho
bxl:    .res 1              ; jefe: x en pantalla de su borde izquierdo
vt:     .res 2              ; temporales SOLO de la VBI

; ---------------------------------------------------------------
        .segment "HIBSS"
HUDTOP: .res 64
HUDBOT: .res 64
; dificultad en uso (se copian de las tablas al empezar: setdif)
dbulx:  .res 1
dfair:  .res 1
dhp:    .res 1
duzw:   .res 1
duzw20: .res 1
descw:  .res 1
descw1: .res 1
descw14:.res 1
dbwarn: .res 1
dbwarn8:.res 1
dbstep: .res 1
dbstep8:.res 1
dunpl:  .res 1
dunpl8: .res 1
dbhp:   .res 1
idlec:  .res 2              ; título: cuadros sin tocar el mando (sale la historia)
stkh:   .res 1              ; título: izquierda/derecha ya pulsado
ROWLL:  .res 20
ROWLH:  .res 20
OT:     .res MAXO           ; objetos
OX:     .res MAXO
OY:     .res MAXO
OS:     .res MAXO
OTM:    .res MAXO
OH:     .res MAXO
pcrow:  .res 1              ; cápsula: fila de la comprobación en curso (0 = empezar)
pcbt:   .res 1              ; cápsula: franja que se comprueba
npar:   .res 1              ; fase 5: algún NODO PARÁSITO vivo (los glóbulos disparan el doble)
bdk:    .res 1              ; fase 5: nodos del CORAZÓN NULO destruidos (2 = sin blindaje)
bcyc:   .res 1              ; fase 5: ciclo de la Mutación (alterna carriles y aspiración)
OW:     .res MAXO
ODX:    .res MAXO
ODY:    .res MAXO
OBT:    .res MAXO           ; primera línea de su franja
OB:     .res MAXO           ; franja
OP:     .res MAXO           ; 0 = P2, 1 = P3, 2 = pareja
SDY:    .res 2*MAXO         ; por búfer y objeto: línea pintada (0 = nada),
SDH:    .res 2*MAXO         ; altura
ROC2:   .res 20             ; filas ya ocupadas en P2 y en P3
ROC3:   .res 20
rrot:   .res 1
rcnt:   .res 1
rr0:    .res 1
rr1:    .res 1
rbits:  .res 1
OPP:    .res MAXO           ; trayectoria: paso, cuadros que le quedan y fracciones
OPC:    .res MAXO
OXF:    .res MAXO
OYF:    .res MAXO
spy:    .res 1
sonar:  .res 1              ; pulso guardado (0/1)
tapn:   .res 1              ; dos toques: 1 = primer toque pulsado, 2 = soltado, a la espera del segundo, 4 = segundo pulsado, 3 = en reposo
tapt:   .res 1
onda:   .res 1              ; onda del pulso: cuadros que faltan
ondf:   .res 1              ; y fila de la que sale
SHY:    .res 2              ; y de la nave dibujada por búfer
LHP0:   .res 2              ; HPOS congelados por búfer
LHM0:   .res 2
LHM1:   .res 2
LHM2:   .res 2
LHM3:   .res 2
WREM:   .res 48
RKC:    .res 4              ; fase 3: rocas de la lluvia de escoria (columna, fila, tiempo)
RKR:    .res 4
RKT:    .res 4
OCR:    .res MAXO           ; comprobaciones seguidas con el cuerpo dentro del decorado
OPAT:   .res MAXO           ; patrón de movimiento de la oleada (0 = el propio del enemigo)
OFX:    .res MAXO           ; cuadro fijo (0 o 2) cuando el tipo no se anima solo
CBK:    .res 20             ; degradado de fondo en uso
CPH:    .res 5              ; colores del campo en uso
kx:     .res 1
kx2:    .res 4
pcxt:   .res 1
pcbt2:  .res 1
genoff: .res 1              ; fase 2: generador destruido, barrera apagada
hvc:    .res 1              ; pesados destruidos (cápsula T, C, S por turno)
nxl:    .res 1              ; siguiente casco extra (decenas de millar, BCD)
shake:  .res 1
hmt:    .res 1              ; cuadros que quedan de mensaje en el marcador
michi:  .res 1
platef: .res 1              ; compuertas cerrándose
; jefe por partes
PHPT:   .res 8              ; vida de cada parte (0 = destruida)
PST:    .res 8              ; estado dibujado
btot:   .res 1
bstg:   .res 1              ; patrón (0-2)
bmode:  .res 1
bgrp:   .res 1
bvis:   .res 1
btx:    .res 1              ; destino de bx
bspd:   .res 1
bhome:  .res 1
bsub:   .res 1
btmr:   .res 2
pph:    .res 1              ; partes: 0 cerradas, 1 aviso, 2 abiertas
ptm:    .res 1
pcur:   .res 1
gi:     .res 1
atk:    .res 1
atm:    .res 1              ; duración / 2
aclk:   .res 2
mzk:    .res 1
beamr:  .res 1
bmt:    .res 1
sppat:  .res 1              ; patrón de la oleada en curso
sbt:    .res 2              ; temporal del spawner · esperas de la UNIDAD CERO
SDUR:   .res 4              ; efectos: solo se usan los canales 3 y 4
SFRQ:   .res 4
SFST:   .res 4
SVOL:   .res 4
SCTL:   .res 4
SPRI:   .res 4
mplay:  .res 1
msong:  .res 1
mrow:   .res 1
mbarn:  .res 1
malt:   .res 1
mtick:  .res 1
MCI:    .res 4              ; instrumento por canal ($FF = calla)
MCN:    .res 4              ; nota
MCE:    .res 4              ; posición de la envolvente
MCA:    .res 4              ; posición del arpegio
MCF:    .res 4              ; frecuencia del sonido fijo

; ---------------------------------------------------------------
        .segment "INITSEG"
init:   lda PORTB
        ora #$02
        sta PORTB
        rts

; ---------------------------------------------------------------
        .segment "CODE"
        .include "g1data.s"
PMPAGE: .byte >PMA, >PMB
BANK:   .byte 0, 32
; bloque que sobrevive entre programas (pagina 5)
PERS    = $0580
P_MAGIC = PERS
P_DIF   = PERS+1
P_CHAIN = PERS+2
P_SCORE = PERS+3
P_LIVES = PERS+6
P_POWER = PERS+7
P_INTEG = PERS+8
P_HISC  = PERS+9
P_CHEAT = PERS+12
P_DISK  = PERS+13
P_NXL   = PERS+14
P_SONAR = PERS+15
LOADER  = $0710
dif     = P_DIF
TRIG3X  = $D013
CONSOLX = $D01F
        .include "nucleo.s"
