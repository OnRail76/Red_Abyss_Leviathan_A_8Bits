; ===============================================================
; RED ABYSS: LEVIATHAN · TÍTULO E HISTORIA (CINE=1) y FINAL (CINE=2)
;   título: logo y sónar en ANTIC E (4 colores por franja de 4 líneas, DLI) + 5 líneas de texto
;   final:  mundo vertical de 660 filas; fondo y PF2 por línea, con un núcleo sincronizado a WSYNC
; ===============================================================
        .include "hw.inc"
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
CONSOLX = $D01F
SCR     = $A000
PIC     = $7010             ; imagen (la fila 102 empieza justo en $8000)
SONAR   = PIC+64*40
COPIA   = $30               ; páginas hasta la copia limpia del sónar ($AA10)
RET     = $A400             ; retratos ya descomprimidos
PMG     = $9800
COLDL   = $9400             ; final: lista de pantalla, rayos, tablas del mundo
RAYB    = $9600
SUBC    = $9300
TLO     = $A400
THI     = $A700
TBK     = $AA00
TP2     = $AD00

        .segment "ZEROPAGE"
frame:  .res 1
trig:   .res 1
tmp:    .res 8
mbar:   .res 2
mpp:    .res 2
mins:   .res 2
src:    .res 2
dst:    .res 2
ptr:    .res 2
dband:  .res 1
d1:     .res 1
d2:     .res 1
t1:     .res 1
level:  .res 1
pon:    .res 1
mt:     .res 1
mt1:    .res 1
mt2:    .res 1
mt3:    .res 1
bp:     .res 1              ; pitido del canal 4: cuadros, frecuencia, deriva
bpf:    .res 1
bpd:    .res 1
mt4:    .res 1
mt5:    .res 1
giro:   .res 1
pl:     .res 2              ; final: punteros a las tablas de la fila superior (en este orden)
ph:     .res 2
pb:     .res 2
pp:     .res 2
top:    .res 2

        .segment "HIBSS"
mplay:  .res 1
msong:  .res 1
mrow:   .res 1
mbarn:  .res 1
malt:   .res 1
mtick:  .res 1
MCI:    .res 4
MCN:    .res 4
MCE:    .res 4
MCA:    .res 4
MCF:    .res 4
CURBK:  .res 64
CUR0:   .res 64
CUR1:   .res 64
CUR2:   .res 64
idle:   .res 2
chk:    .res 1
chkt:   .res 1
stkp:   .res 1
stkh:   .res 1
pgw:    .res 1
shn:    .res 1              ; brillo que recorre el logo
haz:    .res 1              ; sector que barre el haz
turno:  .res 1
ndet:   .res 1              ; contactos ya identificados
tdet:   .res 1              ; ya hubo uno en esta vuelta
rvn:    .res 1              ; ficha que se revela y fila
rvr:    .res 1
BLUM:   .res 5
suby:   .res 1
subx:   .res 1
subl:   .res 1
tix:    .res 1
tdl:    .res 1
fase3:  .res 1
paso:   .res 1
hold:   .res 2

        .segment "INITSEG"
init:   lda PORTB
        ora #$02
        sta PORTB
        rts

        .segment "CODE"
        .include "cinedata.s"
.if CINE = 1
DLPIC:  .byte $70,$70
        .byte $4E, <PIC, >PIC
        .repeat 101, I
        .if (I+1) .mod 4 = 2
        .byte $8E
        .else
        .byte $0E
        .endif
        .endrepeat
        .byte $CE, $00, $80
        .repeat 57, I
        .if (I+103) .mod 4 = 2
        .byte $8E
        .else
        .byte $0E
        .endif
        .endrepeat
        .byte $42, <SCR, >SCR
        .byte $02,$02,$02,$02
        .byte $41, <DLPIC, >DLPIC
.endif
DLPG:   .byte $70,$70,$70,$47,<SCR,>SCR,$70,$42,<(SCR+40),>(SCR+40)
        .repeat 16
        .byte $02
        .endrepeat
        .byte $41,<DLPG,>DLPG

; ---------------------------------------------------------------
start:  cld
        sei
        lda #0
        sta NMIEN
        cli
        lda PORTB
        ora #$02
        sta PORTB
        lda #0
        sta SDMCTL
        sta pon
        sta mplay
        sta AUDCTL
        sta bp
        sta GRACTL
        lda #3
        sta SKCTL
        jsr sndoff
        ldx #7
@h:     sta HPOSP0,x
        dex
        bpl @h
        lda #<dli
        sta VDSLST
        lda #>dli
        sta VDSLST+1
        lda #7
        ldy #<vbi
        ldx #>vbi
        jsr SETVBV
        lda #$40
        sta NMIEN
        lda #>FONT
        sta CHBAS
        lda #0
        sta COLOR4
        sta COLOR2
        lda #1
        sta trig
        lda P_MAGIC
        cmp #$56
        beq @pm
        lda #$56
        sta P_MAGIC
        lda #0
        sta P_DIF
        sta P_CHAIN
        sta P_HISC
        sta P_HISC+1
        sta P_HISC+2
        sta P_CHEAT
        sta P_DISK
@pm:    lda P_DIF
        cmp #2
        bcc @d
        lda #0
        sta P_DIF
@d:     lda #0
        jsr musstart
.if CINE = 1
; ===============================================================
title:  jsr scrclr
        jsr tline
        jsr sonini
        lda #0
        sta idle
        sta idle+1
        sta chk
        sta chkt
        sta level
        lda #1
        sta stkp
        sta stkh
        sta trig
        jsr showpic
@l:     jsr waitfr
        jsr sonpaso
        lda frame           ; PULSA FIRE late
        and #31
        cmp #22
        ldx #9
@pf:    lda #0
        bcs @p2
        lda TXFI+15,x
@p2:    sta SCR+175,x
        dex
        bpl @pf
        inc idle
        bne @i
        inc idle+1
@i:     lda idle+1
        cmp #10             ; 43 s sin tocar nada: la historia
        bcs @st
        jsr minput
        bcc @l
        jsr picout          ; partida nueva: la historia (START la salta)
        jsr story
        lda #0
        sta P_SCORE
        sta P_SCORE+1
        sta P_SCORE+2
        ldx P_DIF
        lda DLIVES,x
        sta P_LIVES
        lda #3
        sta P_INTEG
        sta P_NXL
        lda #0
        sta P_SONAR
        lda #1
        sta P_POWER
        sta P_CHAIN
        lda P_DISK
        beq @nod
        jsr sndoff
        lda #1
        jmp cargando
@nod:   lda #0
        sta P_CHAIN
        jmp title
@st:    jsr picout
        jsr story
        jmp title
DLIVES: .byte 3,3

story:  lda #<PG0
        ldx #>PG0
        ldy #7
        jsr pagina
        bcs @x
        lda #<PG1
        ldx #>PG1
        ldy #7
        jsr pagina
        bcs @x
        lda #<PG2
        ldx #>PG2
        ldy #10
        jsr pagina
@x:     rts

; ===============================================================
; SÓNAR. El haz avanza un sector (de 128) cada 2 cuadros; cada sector pasa por 7 intensidades al apagarse.
; Las listas SECT dicen qué bytes y qué píxeles toca cada sector (medio círculo; el otro medio, girado); la retícula se repone desde una copia limpia.
sonini: lda #<ZPIC
        ldx #>ZPIC
        jsr desemp
        .word PIC
        lda #<ZRET
        ldx #>ZRET
        jsr desemp
        .word RET
        lda #<SONAR         ; copia limpia del sónar
        sta src
        sta dst
        lda #>SONAR
        sta src+1
        clc
        adc #COPIA
        sta dst+1
        ldx #15
        ldy #0
@c:     lda (src),y
        sta (dst),y
        iny
        bne @c
        inc src+1
        inc dst+1
        dex
        bne @c
        lda #0              ; sprites: los cinco ecos (4 jugadores y los misiles juntos)
        tax
@z:     sta PMG+$180,x
        sta PMG+$200,x
        sta PMG+$280,x
        sta PMG+$300,x
        inx
        bne @z
        ldx #4
@e:     lda PMH,x
        sta dst+1
        lda PML,x
        clc
        adc BLY,x
        sta dst
        bcc @e1
        inc dst+1
@e1:    ldy #4
@e2:    lda ECO,y
        sta (dst),y
        dey
        bpl @e2
        lda #0
        sta BLUM,x
        dex
        bpl @e
        ldx #7
@h:     sta HPOSP0,x
        dex
        bpl @h
        sta haz
        sta ndet
        sta tdet
        sta shn
        sta SIZEP0
        sta SIZEP1
        sta SIZEP2
        sta SIZEP3
        sta SIZEM
        lda #$FF
        sta rvn
        lda #>PMG
        sta PMBASE
        lda #$11
        sta GPRIOR
        lda #0
        jmp contxt
PML:    .byte $00,$80,$00,$80,$80
PMH:    .byte >(PMG+$200),>(PMG+$280),>(PMG+$300),>(PMG+$380),>(PMG+$180)
ECO:    .byte $20,$70,$F8,$70,$20

; A = mensaje de la línea de contactos
contxt: asl a
        tax
        lda CONT,x
        sta src
        lda CONT+1,x
        sta src+1
        ldy #39
@c:     lda (src),y
        sta SCR,y
        dey
        bpl @c
        rts
CONT:   .word CON0,CON1,CON2,CON3,CON4,CON5,CON6

sonpaso:
        lda turno
        eor #1
        sta turno
        beq @par
        ldx #3              ; el trabajo del haz se reparte entre dos cuadros
        jsr barre
        jmp contacto
@par:   ldx #6
        jsr barre2
        inc haz
        lda haz
        and #127
        sta haz
        bne @imp
        sta tdet
@imp:   lda haz
        lsr a               ; cada 4 cuadros: los ecos se apagan y el brillo recorre el logo
        bcs @rev
        ldx #4
@d:     lda BLUM,x
        cmp #6
        bcc @d1
        lda haz
        and #2
        beq @d1
        dec BLUM,x
@d1:    lda BLUM,x
        beq @d2
        ora #$40
        cpx #4
        beq @m
        sta PCOLR0,x
        bne @d2
@m:     sta COLOR3
@d2:    dex
        bpl @d
        ldx shn
        beq @s0
        cpx #17
        bcs @s1
        dex
        jsr fadeb
@s0:    ldx shn
        cpx #16
        bcs @s1
        cpx #9
        beq @s1
        lda #$0F
        sta CUR1,x
@s1:    inc shn
        lda shn
        cmp #70
        bcc @rev
        lda #0
        sta shn
@rev:   ldx rvn             ; la ficha identificada aparece fila a fila
        bmi @r
        lda FICL,x
        sta dst
        lda FICH,x
        sta dst+1
        lda RETL,x
        sta src
        lda RETH,x
        sta src+1
        ldx rvr
@a:     dex
        bmi @a1
        lda dst
        clc
        adc #40
        sta dst
        bcc *+4
        inc dst+1
        lda src
        clc
        adc #7
        sta src
        bcc *+4
        inc src+1
        jmp @a
@a1:    ldy #6
@b:     lda (src),y
        sta (dst),y
        dey
        bpl @b
        lda rvr
        cmp #27
        beq @f
        ldy #46             ; línea de lectura
        lda #$FF
@g:     sta (dst),y
        dey
        cpy #39
        bne @g
        inc rvr
        rts
@f:     lda #$FF
        sta rvn
@r:     rts
RETL:   .byte <RET,<(RET+NRET),<(RET+2*NRET),<(RET+3*NRET),<(RET+4*NRET),<(RET+5*NRET)
RETH:   .byte >RET,>(RET+NRET),>(RET+2*NRET),>(RET+3*NRET),>(RET+4*NRET),>(RET+5*NRET)

barre:  stx tmp+7
        lda haz
        sec
        sbc ESTD,x
        and #127
        jsr sector
        ldx tmp+7
        dex
        bpl barre
        rts
barre2: stx tmp+7
        lda haz
        sec
        sbc ESTD,x
        and #127
        jsr sector
        ldx tmp+7
        dex
        cpx #4
        bcs barre2
        rts
contacto:
        ldx #5              ; ¿hay algo en este rumbo?
@b:     lda BSEC,x
        cmp haz
        bne @n
        cpx ndet
        beq @nuevo
        bcs @n
        cpx #5
        bcs @n
        lda #15
        sta BLUM,x
@n:     dex
        bpl @b
@fin:   rts
@nuevo: lda tdet
        bne @fin
        inc tdet
        inc ndet
        stx rvn
        lda #0
        sta rvr
        txa
        pha
        cpx #5
        beq @tx
        lda #15
        sta BLUM,x
        lda BLX,x
        cpx #4
        beq @mis
        sta HPOSP0,x
        bne @tx
@mis:   sta HPOSM3
        clc
        adc #2
        sta HPOSM2
        adc #2
        sta HPOSM1
        adc #2
        sta HPOSM0
@tx:    lda #$1A            ; aviso: re agudo, la nota del tema
        ldx #34
        ldy #0
        jsr beep
        pla
        clc
        adc #1
        jsr contxt
        jmp @fin
ESTD:   .byte 0,4,9,14,20,27,35                 ; distancia al haz de cada cambio
ESTP:   .byte $FF,$FF, $EE,$BB, $AA,$AA, $99,$66, $55,$55, $44,$11, $00,$00

; pinta el sector A con la intensidad X
sector: pha
        txa
        asl a
        tax
        lda ESTP,x
        sta mt4
        lda ESTP+1,x
        sta mt5
        pla
        ldy #<SONAR
        ldx #>SONAR
        cmp #64
        bcc @d0
        ldy #<(SONAR+93*40+39)
        ldx #>(SONAR+93*40+39)
@d0:    sty dst
        stx dst+1
        ldx #0
        cmp #64
        bcc @d1
        dex
@d1:    stx giro
        and #63
        tax
        lda SECL,x
        sta src
        lda SECH,x
        sta src+1
        ldy #0
        lda (src),y
        sta tmp
        iny
@l:     lda (src),y
        iny
        sta tmp+2
        and #15
        cmp #15
        beq @esc
        tax
        lda DELT,x
        jmp @de
@esc:   lda (src),y
        iny
@de:    cmp #128
        bcc @mf
        and #127
        ldx mt4             ; otra fila: el tramado se cruza
        stx tmp+1
        ldx mt5
        stx mt4
        ldx tmp+1
        stx mt5
@mf:    bit giro
        bmi @res
        clc
        adc dst
        sta dst
        bcc @h
        inc dst+1
        bne @h
@res:   sta tmp+1
        lda dst
        sec
        sbc tmp+1
        sta dst
        bcs @h
        dec dst+1
@h:     lda tmp+2
        lsr a
        lsr a
        lsr a
        lsr a
        beq @s
        tax
        lda MASN,x
        bit giro
        bpl @m
        lda MASR,x
@m:     sta tmp+2
        sty tmp+3
        ldy #0
        eor #$FF
        and (dst),y
        sta tmp+4
        lda dst
        sta ptr
        lda dst+1
        clc
        adc #COPIA
        sta ptr+1
        lda (ptr),y
        ora mt4
        and tmp+2
        ora tmp+4
        sta (dst),y
        ldy tmp+3
@s:     dec tmp
        bne @l
        rts

; mando: izquierda/derecha dificultad · abajo, abajo, FIRE casco indestructible · FIRE a jugar (C=1)
minput: lda chkt
        beq @k
        dec chkt
        bne @k
        lda #0
        sta chk
@k:     lda STICK0
        cmp #15
        beq @n0
        ldx #0
        stx idle
        stx idle+1
@n0:    and #12
        cmp #12
        beq @nlr
        ldx stkh
        bne @lr
        inc stkh
        and #4
        bne @rt
        lda P_DIF
        beq @lr
        dec P_DIF
        jmp @chg
@rt:    lda P_DIF
        bne @lr
        inc P_DIF
@chg:   jsr tline
        lda #$30
        ldx #8
        ldy #0
        jsr beep
        jmp @lr
@nlr:   lda #0
        sta stkh
@lr:    lda STICK0
        and #2
        bne @up
        lda stkp
        bne @fi
        lda #1
        sta stkp
        lda chk
        cmp #2
        bcs @fi
        inc chk
        lda #240
        sta chkt
        jmp @fi
@up:    lda #0
        sta stkp
@fi:    jsr fireedge
        bcc @no
        lda chk
        cmp #2
        bne @go
        lda #0
        sta chk
        lda P_CHEAT
        eor #1
        sta P_CHEAT
        jsr tline
        lda #$10
        ldx #30
        ldy #0
        jsr beep
@no:    clc
        rts
@go:    lda #$08
        ldx #40
        ldy #1
        jsr beep
        sec
        rts

; líneas del título: dificultad, récord (o aviso del truco) y autor
tline:  lda P_DIF
        asl a
        tax
        lda DIFT,x
        sta src
        lda DIFT+1,x
        sta src+1
        ldy #39
@c:     lda (src),y
        sta SCR+40,y
        lda TXAU,y
        sta SCR+120,y
        lda P_CHEAT
        beq @h
        lda TXIN,y
        jmp @s
@h:     lda TXHI,y
@s:     sta SCR+80,y
        dey
        bpl @c
        lda P_CHEAT
        bne @r
        lda #<(SCR+80+HIOF)
        sta dst
        lda #>(SCR+80+HIOF)
        sta dst+1
        ldx #2
@d:     lda P_HISC,x
        jsr put2
        dex
        bpl @d
@r:     rts
DIFT:   .word DIF0, DIF1

.else
; ===============================================================
        lda #<PG0
        ldx #>PG0
        ldy #9
        jsr pagina
        lda #<PG1
        ldx #>PG1
        ldy #10
        jsr pagina
        jsr ascenso
        lda #<PG2
        ldx #>PG2
        ldy #40
        jsr pagina
        jsr sndoff
        lda #0
        sta P_CHEAT
        lda P_DISK
        bne @dk
        jmp start
@dk:    lda #$80
        sta P_CHAIN
        lda #0
        jmp cargando
.endif

; ===============================================================
; ASCENSO. El Zarya sube del ojo de Leviatán a la superficie. Cada línea lleva su fondo, su PF2 y el tono del casco.
.if CINE = 2
ascenso:
        jsr scrclr
        lda #<ZCIELO
        ldx #>ZCIELO
        jsr desemp
        .word PIC
        lda #<ZRAY
        ldx #>ZRAY
        jsr desemp
        .word RAYB
        lda #<ZTLO
        ldx #>ZTLO
        jsr desemp
        .word TLO
        lda #<ZTHI
        ldx #>ZTHI
        jsr desemp
        .word THI
        lda #<ZTBK
        ldx #>ZTBK
        jsr desemp
        .word TBK
        lda #<ZTP2
        ldx #>ZTP2
        jsr desemp
        .word TP2
        ldx #0              ; lista: 3 blancos, 160 líneas con su dirección y 4 de texto
        lda #$70
        sta COLDL
        sta COLDL+1
        sta COLDL+2
        lda #<(COLDL+3)
        sta dst
        lda #>(COLDL+3)
        sta dst+1
        ldx #160
@d:     ldy #0
        lda #$4E
        sta (dst),y
        lda dst
        clc
        adc #3
        sta dst
        bcc @d1
        inc dst+1
@d1:    dex
        bne @d
        ldy #9
@e:     lda COLA,y
        sta (dst),y
        dey
        bpl @e
        lda #0
        tax
@z:     sta PMG+$300,x
        sta PMG+$400,x
        sta PMG+$500,x
        sta PMG+$600,x
        sta PMG+$700,x
        sta SUBC,x
        inx
        bne @z
        sta tix
        sta tdl
        sta fase3
        sta hold
        sta COLOR4
        lda #2
        sta hold+1
        lda #<TOP0
        sta top
        lda #>TOP0
        sta top+1
        lda #42
        sta suby
        lda #30+48
        sta subx
        lda #100
        sta paso
        jsr punteros
        jsr ponlms
        jsr ponsub
        lda #1
        sta SIZEP0
        sta SIZEP1
        sta SIZEP2
        sta SIZEP3
        lda #$55
        sta SIZEM
        lda #>PMG
        sta PMBASE
        lda #$18            ; las olas (PF0, PF1) tapan el casco; rayos y nubes (PF2) quedan detrás
        sta GPRIOR
        lda #$1C
        sta COLOR3
        lda #<COLDL
        sta SDLSTL
        lda #>COLDL
        sta SDLSTL+1
        jsr waitfr
        lda #$3E
        sta SDMCTL
        lda #3
        sta GRACTL
        jsr waitfr
; ---- un cuadro
@cua:   lda VCOUNT
        cmp #15
        bne @cua
        sta WSYNC
        ldy #0
        lda (pb),y
        tax
        lda (pp),y
@k:     sta WSYNC
        stx COLBK
        sta COLPF2
        lda SUBC,y
        sta COLPM0
        sta COLPM1
        sta COLPM2
        iny
        lda (pb),y
        tax
        lda (pp),y
        cpy #160
        bne @k
        sta WSYNC
        lda #0
        sta COLBK
        sta COLPF2
        lda #$0E
        sta COLPF1
        lda CONSOLX
        and #1
        beq @fuera
        inc fase3
        lda fase3
        cmp #3
        bcc @f
        lda #0
        sta fase3
@f:     cmp #1
        beq @tx
        bcs @sb
        jsr sube
        jmp @cua
@tx:    jsr escribe
        jmp @cua
@sb:    jsr ponsub
        lda tix             ; todo escrito y a flote: unos segundos o FIRE
        cmp #160
        bcc @cu2
        lda top
        ora top+1
        bne @cu2
        jsr fireedge
        bcs @fuera
        dec hold
        bne @cu2
        dec hold+1
        beq @fuera
@cu2:   jmp @cua
@fuera: jsr waitfr
        lda #0
        sta SDMCTL
        sta GRACTL
        sta GPRIOR
        ldx #7
@h:     sta HPOSP0,x
        dex
        bpl @h
        jmp waitfr
COLA:   .byte $30,$42,<SCR,>SCR,$02,$02,$02,$41,<COLDL,>COLDL

; sube una línea (más despacio al llegar)
sube:   lda paso
        beq @s
        dec paso
        rts
@s:     lda top
        ora top+1
        beq @r
        lda top+1
        bne @v
        lda top
        cmp #70
        bcs @v
        lda #1
        sta paso
@v:     lda top
        bne @v1
        dec top+1
@v1:    dec top
        jsr punteros
        jsr ponlms
        lda top             ; la nave baja en pantalla y avanza hacia el sol
        and #7
        bne @x
        lda suby
        cmp #86
        bcs @x
        inc suby
@x:     lda top
        and #15
        bne @r
        lda subx
        cmp #48+56
        bcs @r
        inc subx
@r:     rts

punteros:
        ldx #0
        lda #>TLO
        jsr @u
        lda #>THI
        jsr @u
        lda #>TBK
        jsr @u
        lda #>TP2
@u:     clc
        adc top+1
        sta pl+1,x
        lda top
        sta pl,x
        inx
        inx
        rts

ponlms: ldy #0
        ldx #0
@a:     lda (pl),y
        sta COLDL+4,x
        lda (ph),y
        sta COLDL+5,x
        iny
        inx
        inx
        inx
        cpx #240
        bne @a
        ldx #0
@b:     lda (pl),y
        sta COLDL+244,x
        lda (ph),y
        sta COLDL+245,x
        iny
        inx
        inx
        inx
        cpx #240
        bne @b
        rts

; texto: cada verso espera a su altura
escribe:
        lda top+1           ; colores: el ojo, abajo; mar y espuma, arriba
        cmp #>FINOJO
        bcc @mar
        bne @ojo
        lda top
        cmp #<FINOJO
        bcc @mar
@ojo:   lda #$50
        sta COLOR0
        lda frame
        lsr a
        lsr a
        lsr a
        and #15
        cmp #8
        bcc @o1
        eor #15
@o1:    clc
        adc #$14
        sta COLOR1
        bne @t
@mar:   lda #$94
        sta COLOR0
        lda frame           ; la espuma respira
        and #32
        beq *+4
        lda #2
        ora #$9C
        sta COLOR1
@t:     ldx tix
        cpx #160
        bcs @r
        ldy #2
@w:     txa
        cmp VERSO,y
        bne @w1
        lda top+1           ; ¿ya estamos a esa altura?
        cmp VERSOH,y
        bcc @w1
        bne @r
        lda VERSOL,y
        cmp top
        bcc @r
@w1:    dey
        bpl @w
        inc tdl
        lda tdl
        and #1
        bne @r
@c:     lda TXV,x
        sta SCR,x
        inx
        stx tix
        cpx #160
        bcs @r
        cmp #0
        bne @r
        cpx #40
        beq @r
        cpx #120
        bne @c
@r:     rts
VERSO:  .byte 0,40,120
VERSOL: .byte <420,<270,<70
VERSOH: .byte >420,>270,>70

; dibuja el Zarya y su sombreado; la claridad (subl) crece al subir
ponsub: lda top+1
        lsr a
        lda top
        ror a
        lsr a
        lsr a
        lsr a
        lsr a               ; 15..0
        eor #15
        clc
        adc #3
        sta subl
        cmp #7              ; la proa, roja, también se aclara
        bcc *+4
        lda #6
        ora #$40
        sta PCOLR3
        lda subx
        sta HPOSP0
        clc
        adc #16
        sta HPOSP1
        adc #16
        sta HPOSP2
        adc #16
        sta HPOSP3
        lda subx
        clc
        adc #18
        sta HPOSM0
        adc #6
        sta HPOSM1
        adc #6
        sta HPOSM2
        adc #24
        sta HPOSM3
        lda suby
        sta tmp+1
        lda top             ; a flote: se mece
        ora top+1
        bne @m
        lda frame
        and #64
        beq @m
        inc tmp+1
@m:     ldy tmp+1
        lda #0              ; limpia una línea por encima y por debajo
        sta SUBC-1,y
        sta PMG+$400+31,y
        sta PMG+$500+31,y
        sta PMG+$600+31,y
        sta PMG+$700+31,y
        sta PMG+$300+31,y
        ldx #0
@l:     lda SUB0,x
        sta PMG+$400+32,y
        lda SUB1,x
        sta PMG+$500+32,y
        lda SUB2,x
        sta PMG+$600+32,y
        lda SUB3,x
        sta PMG+$700+32,y
        lda SUBM,x
        sta PMG+$300+32,y
        lda SUBTON,x
        and #15
        cmp subl
        bcc @o
        lda subl
@o:     sta tmp
        lda SUBTON,x
        and #$F0
        ora tmp
        sta SUBC,y
        iny
        inx
        cpx #SUBN
        bne @l
        lda #0
        sta PMG+$400+32,y
        sta PMG+$500+32,y
        sta PMG+$600+32,y
        sta PMG+$700+32,y
        sta PMG+$300+32,y
        rts
.endif

; descomprime de A/X a la dirección que sigue a la llamada
desemp: sta src
        stx src+1
        pla
        sta ptr
        pla
        sta ptr+1
        ldy #1
        lda (ptr),y
        sta dst
        iny
        lda (ptr),y
        sta dst+1
        lda ptr
        clc
        adc #2
        tax
        lda ptr+1
        adc #0
        pha
        txa
        pha
@l:     ldy #0
        lda (src),y
        beq @r
        bmi @run
        tax
        jsr @ns
@c:     lda (src),y
        sta (dst),y
        jsr @ns
        jsr @nd
        dex
        bne @c
        beq @l
@run:   sec
        sbc #126
        tax
        jsr @ns
        lda (src),y
@c2:    sta (dst),y
        inc dst
        bne *+4
        inc dst+1
        dex
        bne @c2
        jsr @ns
        jmp @l
@ns:    inc src
        bne *+4
        inc src+1
        rts
@nd:    inc dst
        bne @r
        inc dst+1
@r:     rts

scrclr: lda #0
        sta SDMCTL
        jsr waitfr
        lda #0
        tax
@c:     sta SCR,x
        sta SCR+$100,x
        sta SCR+$200,x
        sta SCR+$300,x
        inx
        bne @c
        rts

.if CINE = 1
; imagen: fundido de entrada y de salida
showpic:
        lda #0
        sta level
        jsr fadeall
        lda #<DLPIC
        sta SDLSTL
        lda #>DLPIC
        sta SDLSTL+1
        lda #$C0
        sta NMIEN
        lda #1
        sta pon
        lda #$2E
        sta SDMCTL
        lda #3
        sta GRACTL
@f:     jsr waitfr
        jsr waitfr
        inc level
        jsr fadeall
        lda level
        cmp #15
        bcc @f
        rts
picout: jsr waitfr
        dec level
        jsr fadeall
        lda level
        bne picout
        sta pon
        sta SDMCTL
        sta GRACTL
        ldx #7
@h:     sta HPOSP0,x
        dex
        bpl @h
        lda #$40
        sta NMIEN
        jmp waitfr
fadeall:
        ldx #NBANDS
@l:     jsr fadeb
        dex
        bpl @l
        rts
fadeb:  lda PALBK,x
        jsr dim
        sta CURBK,x
        lda PAL0,x
        jsr dim
        sta CUR0,x
        lda PAL1,x
        jsr dim
        sta CUR1,x
        lda PAL2,x
        jsr dim
        sta CUR2,x
        rts
dim:    sta t1
        and #15
        cmp level
        bcc @ok
        lda level
@ok:    cmp #1
        bcc @blk
        sta tmp
        lda t1
        and #$F0
        ora tmp
        rts
@blk:   lda t1              ; los tonos de brillo 0 con color solo se apagan al final del fundido
        ldy level
        cpy #4
        bcs @k
        lda #0
@k:     rts

.endif
; ---------------------------------------------------------------
; página de texto letra a letra (como en las fases). C=1 si se pulsa START
pagina: sta ptr
        stx ptr+1
        sty pgw
        jsr scrclr
        lda #0
        sta pon
        lda #$40
        sta NMIEN
        ldy #19
@tt:    lda (ptr),y
        sta SCR,y
        dey
        bpl @tt
        lda #$46
        sta COLOR0
        lda #$0E
        sta COLOR1
        lda #$90
        sta COLOR2
        lda #0
        sta COLOR4
        lda #<DLPG
        sta SDLSTL
        lda #>DLPG
        sta SDLSTL+1
        lda #$22
        sta SDMCTL
        lda ptr
        clc
        adc #20
        sta ptr
        bcc @p
        inc ptr+1
@p:     lda #<(SCR+40)
        sta dst
        lda #>(SCR+40)
        sta dst+1
        lda #0
        sta tmp+5
        sta tmp+7
        lda #1
        sta trig
@ch:    ldy #0
        lda (ptr),y
        inc ptr
        bne @c0
        inc ptr+1
@c0:    cmp #129
        bne *+5
        jmp @end
        cmp #128
        beq @nl
        cmp #130
        beq @sc
        cmp #64
        bcc @let
        and #63
        beq @ch
        sec
        sbc #1
        sta tmp+5
        jmp @ch
@let:   ldy tmp+5
        sta (dst),y
        inc tmp+5
        cmp #0
        beq @ch
        lda tmp+7
        bne @ch
        jsr waitfr
        lda tmp+5
        and #1
        bne @nt
        lda #$14
        ldx #2
        ldy #0
        jsr beep
@nt:    lda CONSOLX
        and #1
        beq @start
        jsr fireedge
        bcc @ch
        sta tmp+7
        lda #1
        sta tmp+7
        jmp @ch
@nl:    lda dst
        clc
        adc #40
        sta dst
        bcc @n1
        inc dst+1
@n1:    lda #0
        sta tmp+5
        jmp @ch
@sc:    lda dst
        pha
        lda dst+1
        pha
        lda dst
        clc
        adc #17
        sta dst
        bcc @s1
        inc dst+1
@s1:    ldx #2
@s2:    lda P_SCORE,x
        jsr put2
        dex
        bpl @s2
        pla
        sta dst+1
        pla
        sta dst
        jmp @ch
@end:   lda #60
        sta tmp+4
@ew:    jsr waitfr
        lda CONSOLX
        and #1
        beq @start
        jsr fireedge
        bcs @ok
        dec tmp+4
        bne @ew
        dec pgw
        bne @end
@ok:    lda #0
        sta SDMCTL
        clc
        rts
@start: lda CONSOLX
        and #1
        beq @start
        lda #0
        sta SDMCTL
        sec
        rts

put2:   pha
        lsr a
        lsr a
        lsr a
        lsr a
        clc
        adc #DIG0
        ldy #0
        sta (dst),y
        pla
        and #15
        clc
        adc #DIG0
        iny
        sta (dst),y
        inc dst
        inc dst
        rts
waitfr: lda frame
@w:     cmp frame
        beq @w
        rts
fireedge:
        lda STRIG0
        bne @up
        lda trig
        bne @no
        lda #1
        sta trig
        sec
        rts
@up:    lda #0
        sta trig
@no:    clc
        rts
sndoff: lda #0
        sta mplay
        ldx #7
@c:     sta AUDF1,x
        dex
        bpl @c
        rts

; ---------------------------------------------------------------
vbi:    cld
        lda #0
        sta ATRACT
        inc frame
.if CINE = 1
        lda pon
        beq @m
        lda #0
        sta dband
        lda CURBK
        sta COLBK
        lda CUR0
        sta COLPF0
        lda CUR1
        sta COLPF1
        lda CUR2
        sta COLPF2
@m:
.endif
        jsr mus
        lda bp
        beq @r
        dec bp
        lda bpf
        clc
        adc bpd
        sta bpf
        sta AUDF4
        lda bp
        cmp #11
        bcc @v
        lda #10
@v:     ora #$A0
        sta AUDC4
@r:     jmp XITVBV
beep:   sta bpf
        sty bpd
        stx bp
        rts
dli:
.if CINE = 1
        sta WSYNC
        pha
        txa
        pha
        tya
        pha
        inc dband
        ldx dband
        lda CUR1,x
        sta d1
        lda CURBK,x
        sta d2
        ldy CUR2,x
        lda CUR0,x
        ldx d1
        sta WSYNC
        sta COLPF0
        stx COLPF1
        sty COLPF2
        lda d2
        sta COLBK
        pla
        tay
        pla
        tax
        pla
.endif
        rti

        .include "carga.s"
        .include "music.s"
