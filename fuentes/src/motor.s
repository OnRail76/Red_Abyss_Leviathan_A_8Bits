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

clrpm:  lda #0
        tax
@c:     .repeat 16, K
        sta PMA+K*256,x
        .endrepeat
        inx
        bne @c
        rts

clrtab: lda #0
        tax
@c:     sta TB,x
        sta TB+$100,x
        sta TB+$200,x
        sta TB+$2C0,x
        sta TB+$3C0,x
        inx
        bne @c
        rts

; escribe la columna coarse+47 en el anillo y desplaza los 20 LMS
newcol: inc colidx
        bne @i
        inc colidx+1
@i:     lda colidx+1
        cmp #>LEVCOLS
        bcc @w
        beq @lo
        jmp @lms
@lo:    lda colidx
        cmp #<LEVCOLS
        bcc @w
        jmp @lms
@w:     lda colidx
        and #63
        sta vt+1
        .repeat 4, Q
        ldy #0
        lda (mq0+Q*2),y
        tax
        .if Q = 0
        lda QL0,x
        sta colp
        lda QH0,x
        .elseif Q = 1
        lda QL1,x
        sta colp
        lda QH1,x
        .elseif Q = 2
        lda QL2,x
        sta colp
        lda QH2,x
        .else
        lda QL3,x
        sta colp
        lda QH3,x
        .endif
        sta colp+1
        ldx vt+1
        .repeat 5, R
        ldy #R
        lda (colp),y
        sta RING+(Q*5+R)*128,x
        sta RING+(Q*5+R)*128+64,x
        .endrepeat
        inc mq0+Q*2
        bne :+
        inc mq0+Q*2+1
:
        .endrepeat
@lms:   lda coarse
        and #63
        sta vt
        ldx #0
        ldy #8
@l:     txa
        and #1
        beq @e
        lda #128
@e:     clc
        adc vt
        sta DLBUF,y
        sta ROWLL,x
        iny
        iny
        iny
        inx
        cpx #20
        bne @l
        ; ¿llegamos a la arena?
        lda coarse+1
        cmp #>ARENA
        bne @x
        lda coarse
        cmp #<ARENA
        bne @x
        lda #0
        sta scroll
        lda #1
        sta arena
@x:     rts

; ===============================================================
; balas enemigas M2 (e0) y M3 (e1): solo lógica. Mueren en los bordes y contra el decorado
ebull:  ldx #0
        jsr @una
        ldx #e1x-e0x
@una:   lda e0x,x
        beq @r
        clc
        adc e0dx,x
        sta e0x,x
        cmp #46
        bcc @k
        cmp #214
        bcs @k
        lda frame
        and #1
        beq @r
        lda e0y,x
        clc
        adc e0dy,x
        sta e0y,x
        cmp #46
        bcc @k
        cmp #196
        bcs @k
        lda state
        cmp #ST_BOSS
        beq @r
        txa                 ; una bala en cada vuelta
        lsr a
        eor frame
        and #2
        beq @r
        stx tmp+7
        ldy e0y,x
        iny
        lda e0x,x
        jsr solidat
        ldx tmp+7
        bcc @r
@k:     lda #0
        sta e0x,x
@r:     rts

; dispara bala: A = x, Y = y, X = dy, tmp+3 = dx ; C=1 si no se dispara
; juego justo: no nace a menos de 32 color clocks por delante de la nave
fireb:  sta tmp+2
        sec
        sbc shipx
        bcc @no
        cmp dfair
        bcc @no
        lda tmp+3           ; curva de dificultad (fase y dificultad): balas más o menos rápidas
        sec
        sbc dbulx
        bpl @len            ; nunca más lenta que 2, ni quieta, ni hacia atrás
        cmp #$FE
        bcc @v
@len:   lda #$FE
@v:     sta tmp+3
        lda e0x
        bne @t1
        lda tmp+2
        sta e0x
        sty e0y
        stx e0dy
        lda tmp+3
        sta e0dx
        clc
        rts
@t1:    lda e1x
        bne @no
        lda tmp+2
        sta e1x
        sty e1y
        stx e1dy
        lda tmp+3
        sta e1dx
        clc
        rts
@no:    sec
        rts

; ===============================================================
; objetos: vuelan libres por toda la pantalla; el dibujo reparte P2 y P3 fila a fila (rslots)
; newobj: A = tipo, X = x, Y = franja de partida -> X = objeto (C=0) o C=1 si no cabe
newobj: sta tmp+5
        stx tmp+6
        sty tmp+4
        ldx #MAXO-1
@f:     lda OT,x
        beq @ok
        dex
        bpl @f
        sec
        rts
@ok:    ldy tmp+5
        lda OPAIR,y
        asl a
        sta OP,x            ; 0 = un jugador (el que esté libre) · 2 = los dos
@init:  lda #0
        sta OPAT,x
        sta OCR,x
        sta OFX,x
        lda tmp+5
        sta OT,x
        tay
        lda OHP,y
        beq @hp
        clc                 ; dificultad: -1 / 0 / +1 golpe (mínimo 1)
        adc dhp
        bne @hp
        lda #1
@hp:    sta OH,x
        lda tmp+6
        sta OX,x
        ldy tmp+4
        tya
        sta OB,x
        lda BTOP,y
        sta OBT,x
        sta OY,x
        lda #0
        sta OS,x
        sta OTM,x
        lda #$FF
        sta OW,x
        lda #1
        sta ODY,x
        lda #$FE
        sta ODX,x
        clc
        rts

; newobjy: igual pero con Y = línea
newobjy:
        sty tmp+1
        ldy #0
        jsr newobj
        bcs @r
        lda tmp+1
        sta OBT,x
        sta OY,x
        clc
@r:     rts

; libera el objeto X
freeobj:
        lda #0
        sta OT,x
        rts

; OLEADAS: cada miembro trae su retraso, su altura y su trayectoria, ya comprobadas contra el mapa (tools/oleadas.py)
spawner:
        lda spn
        beq @nw
        lda spt
        beq @sal
        dec spt
        bne @x
@sal:   ldy spk
        lda MY,y
        sta spy
        lda MP,y
        sta sppat
        and #$7F
        tay
        ldx TVS,y           ; 212 = por la derecha · 38 = por detrás
        cpx #38
        bne @n
        lda shipy           ; por detrás, nunca encima de la nave
        sec
        sbc spy
        clc
        adc #22
        cmp #45
        bcc @no
@n:     ldy #0
        lda sptyp
        jsr newobj
        bcc @ok
@no:    ldy spw             ; no cupo: la oleada ya no puede completarse
        lda #$FF
        sta WREM,y
        jmp @sig
@ok:    lda spw
        sta OW,x
        lda spy
        sta OY,x
        sta OBT,x
        lda spk
        and #3
        sta OB,x
        lda #168
        sta ODX,x
        lda sppat
        beq @sig
        jsr opini
@sig:   inc spk
        dec spn
        beq @x
        ldy spk
        lda MR,y
        sta spt
        beq @sal
@x:     rts
@nw:    ldx wv
        cpx #NWAVES
        bcs @x
        lda coarse+1
        cmp WVCH,x
        bcc @x
        bne @go
        lda coarse
        cmp WVCL,x
        bcc @x
@go:    stx spw
        lda WVTYP,x
        sta sptyp
        lda WVN,x
        sta spn
        sta WREM,x
        lda WVM,x
        sta spk
        lda #0
        sta spt
        inc wv
        jmp @sal

; cápsula pendiente: espera a una franja entera libre
capsule:
.ifdef PRUEBACAP2
        lda pcap
        bne @d0
        lda frame
        and #127
        bne @d0
        lda #3
        sta pcap
        lda $D20A
        and #127
        adc #60
        sta pcx
        lda $D20A
        and #3
        sta pcb
@d0:
.endif
        lda pcap
        bne *+3
        rts
        lda frame
        lsr a
        bcc *+3
        rts
        lda shipx           ; siempre por delante de la nave (40 color clocks como mínimo)
        clc
        adc #40
        cmp pcx
        bcc @t0
        sta pcx
@t0:    lda pcx             ; y nunca más allá del borde derecho; si no hay sitio libre
        cmp #200            ; (nunca nace dentro ni cerca de un obstáculo) espera quieta en pantalla
        bcc @t
        lda #196
        sta pcx
@t:     lda pcx
        cmp #48
        bcs @t2
        lda #48
        sta pcx
@t2:    lda shipy           ; primero la franja donde está la nave
        clc
        adc #5
        sec
        sbc #59
        bcs @sb
        lda #0
@sb:    lsr a
        lsr a
        lsr a
        lsr a
        lsr a
        cmp #4
        bcc @sb2
        lda #3
@sb2:   sta tmp+7           ; la búsqueda es cara: una fila de 6 puntos por cuadro (5 filas por franja)
        lda pcrow
        bne @go
        lda frame           ; nueva búsqueda: la franja de la nave, o las demás por turno
        and #8
        beq @sh
        lda frame
        lsr a
        lsr a
        lsr a
        lsr a
        and #3
        sta tmp+7
@sh:    lda tmp+7
.if FASE = 1
        bne @sh1            ; la franja de arriba es cielo: el Zarya no llega
        lda #1
@sh1:
.endif
        sta pcbt
@go:    ldy pcbt
        jsr caprow
        bcs @rst
        inc pcrow
        lda pcrow
        cmp #5
        bcc @r
        lda #0
        sta pcrow
        ldy pcbt
        lda pcap
        ldx pcx
        jsr newobj
        bcc @ok
        rts
@rst:   lda #0
        sta pcrow
@r:     rts
@ok:    lda OBT,x
        clc
        adc #10
        sta OY,x
        lda #0
        sta pcap
        rts

; ¿cabe una cápsula en la franja Y con x = pcx, con margen alrededor? C = 0 libre
;   6 x 5 puntos: x-6 .. x+14 cada 4 · y = arriba-6 .. abajo+7 cada 6 (la cápsula ocupa BTOP+10 .. +21)
caprow: lda pcrow           ; una fila (la pcrow) de la rejilla de capfree
        asl a
        adc pcrow
        asl a
        adc BTOP,y
        adc #4
        sta tmp+1
        lda #1
        sta tmp+2
        bne capf2
capfree:
        lda BTOP,y
        clc
        adc #4
        sta tmp+1
        lda #5
        sta tmp+2
capf2:
@fy:    lda pcx
        sec
        sbc #6
        sta tmp
        lda #6
        sta tmp+3
@fx:    lda tmp
        ldy tmp+1
        jsr solidat
        bcs @busy
        lda tmp
        clc
        adc #4
        sta tmp
        dec tmp+3
        bne @fx
        lda tmp+1
        clc
        adc #6
        sta tmp+1
        dec tmp+2
        bne @fy
        clc
        rts
@busy:  sec
        rts

; enemigo metido en el decorado (las balas no le llegan): revienta contra él, sin puntos ni sonido
;   un objeto de cada cuatro por cuadro; mira el centro de su cuerpo; revienta si sigue dentro 4 veces seguidas
crash:  lda frame
        and #3
        sta tmp+6
        ldx #MAXO-1
@l:     txa
        and #3
        cmp tmp+6
        bne @n
        lda OT,x
        cmp #1
        beq @c
        cmp #2
        beq @c
        cmp #9
        beq @c
        cmp #10
        bne @n
@c:     lda OPAT,x          ; las trayectorias ya están comprobadas
        bne @n
        lda OX,x
        cmp #48
        bcc @n
        cmp #200
        bcs @n
        stx tmp+7
        ldy OT,x
        lda OHGT,y
        lsr a
        clc
        adc OY,x
        tay
        lda OX,x
        clc
        adc #4
        jsr solidat
        ldx tmp+7
        bcc @fr
        inc OCR,x           ; cruzar una columna fina no cuenta: solo si sigue dentro ~1/4 s
        lda OCR,x
        cmp #4
        bcc @n
        lda OT,x
        jsr relray
        ldy OW,x            ; la oleada ya no se completa
        cpy #48
        bcs @e
        lda #$FF
        sta WREM,y
@e:
        lda #5
        sta OT,x
        lda #0
        sta OTM,x
        sta OPAT,x
        jmp @n
@fr:    lda #0
        sta OCR,x
@n:     dex
        bpl @l
        rts

; ---------------------------------------------------------------
; TRAYECTORIAS: pasos de N cuadros con velocidad fija en 1/16 de píxel; bit 7 de N = dispara al empezar el paso
opini:  lda #0
        sta OPC,x
        sta OXF,x
        sta OYF,x
        lda sppat
        sta OPAT,x
        and #$7F
        tay
        lda TV0,y
        sta OPP,x
        rts
opat:   lda OPC,x
        bne @mv
@car:   ldy OPP,x
        lda TVN,y
        bne @p
        lda TVX,y           ; fin de la lista: salta a otro paso
        sta OPP,x
        jmp @car
@p:     php
        and #$7F
        sta OPC,x
        inc OPP,x
        plp
        bpl @mv
        lda OX,x            ; solo dispara dentro de la pantalla
        cmp #90
        bcc @mv
        jsr aimshot
@mv:    dec OPC,x
        ldy OPP,x
        dey
        lda OXF,x
        clc
        adc TVXF,y
        sta OXF,x
        lda OX,x
        adc TVX,y
        sta OX,x
        cmp #36
        bcc @out
        cmp #217
        bcs @out
        lda OPAT,x
        bmi @esp
        lda OYF,x
        clc
        adc TVYF,y
        sta OYF,x
        lda OY,x
        adc TVY,y
        sta OY,x
        rts
@esp:   lda OYF,x           ; en espejo: la velocidad vertical, al revés
        sec
        sbc TVYF,y
        sta OYF,x
        lda OY,x
        sbc TVY,y
        sta OY,x
        rts
@out:   jmp escaped

; dispara una bala apuntada desde el objeto X (lo conserva)
aimshot:
        stx tmp+7
        lda #$FE
        sta tmp+3
        lda OY,x
        clc
        adc #6
        tay
        sty tmp+1
        ldx #0
        lda shipy
        clc
        adc #5
        cmp tmp+1
        beq @g
        ldx #1
        bcs @g
        ldx #$FF
@g:     ldy tmp+7
        lda OX,y
        ldy tmp+1
        jsr fireb
        ldx tmp+7
        rts

; orbe del jefe o fragmento de misil: muere en los bordes y contra el decorado
omove:  lda OX,x
        clc
        adc ODX,x
        sta OX,x
        cmp #40
        bcc @k
        cmp #214
        bcs @k
        lda frame
        and #3
        bne @r
        lda OY,x
        clc
        adc ODY,x
        sta OY,x
        cmp #46
        bcc @k
        cmp #190
        bcs @k
        lda state
        cmp #ST_BOSS
        beq @r
        stx tmp+7
        lda OY,x
        clc
        adc #3
        tay
        lda OX,x
        clc
        adc #4
        jsr solidat
        ldx tmp+7
        bcs @k
@r:     rts
@k:     jmp freeobj

; dispara apuntando a la nave desde el objeto X: A = línea (sobre OY), tmp+3 = dx · conserva X
aimfx:  stx tmp+7
        clc
        adc OY,x
        tay
        sty tmp+1
        ldx #0
        lda shipy
        clc
        adc #5
        cmp tmp+1
        beq @f
        ldx #1
        bcs @f
        ldx #$FF
@f:     lda tmp+7
        tay
        lda OX,y
        ldy tmp+1
        jsr fireb
        ldx tmp+7
        rts

bulship:
        lda tmp
        clc
        adc #3
        cmp shipx
        bcc @n
        lda shipx
        clc
        adc #10
        cmp tmp
        bcc @n
        lda tmp+1
        clc
        adc #2
        cmp shipy
        bcc @n
        lda shipy
        clc
        adc #9
        cmp tmp+1
        bcc @n
        sec
        rts
@n:     clc
        rts

; ===============================================================
; RENDER: todo se dibuja en el búfer oculto; al final ready=1
render: lda ready           ; el búfer oculto aún no se ha enseñado
        bne render
        lda shown
        eor #1
        sta rb
        tax
        lda PMPAGE,x
        sta pmhi
        lda BANK,x
        sta rbk
        ; --- misiles: se borran enteros y se repintan
        lda pmhi
        clc
        adc #3
        sta dst+1
        lda #0
        sta dst
        ldy #40
        ldx rb
        bne @mb
@ma:    .repeat 4, K
        sta PMA+$300+K*44,y
        .endrepeat
        iny
        cpy #84
        bne @ma
        beq @md
@mb:    .repeat 4, K
        sta PMB+$300+K*44,y
        .endrepeat
        iny
        cpy #84
        bne @mb
@md:
        lda s0x
        beq @m2
        lda sal
        lsr a
        bcc @m0b
        ldy s0y
        jsr laserd
@m0b:   lda sal
        and #2
        beq @m0c
        ldy s1y
        jsr laserd
@m0c:   lda sal
        and #4
        beq @m2
        ldy s2y
        jsr laserd
@m2:    lda e0x
        beq @m3
        ldy e0y
        ldx #3
@m2l:   lda (dst),y
        ora #$30
        sta (dst),y
        iny
        dex
        bne @m2l
@m3:    lda e1x
        beq @m4
        ldy e1y
        ldx #3
@m3l:   lda (dst),y
        ora #$C0
        sta (dst),y
        iny
        dex
        bne @m3l
@m4:    ldx rb
        lda s0x
        sta LHM0,x
        beq @h1
        clc
        adc #8
@h1:    sta LHM1,x
        lda e0x
        sta LHM2,x
        lda e1x
        sta LHM3,x
        lda shipx
        sta LHP0,x
        jsr rship
        jsr rslots
        lda #1
        sta ready
        rts

; láser cápsula en la zona de misiles (dst), desde la línea Y: M0 = cola, M1 = punta
laserd:
        ldx #0
@l:     lda (dst),y
        ora CAPSH,x
        sta (dst),y
        iny
        inx
        cpx #7
        bne @l
        rts
CAPSH:  .byte $00,$00,$03,$0B,$03,$00,$00

; nave en P0/P1 del búfer oculto (colores y X en las entradas completas 0 y 6)
rship:  lda pmhi
        clc
        adc #4
        sta dst+1
        sta src+1
        inc src+1           ; src = P1
        lda #0
        sta dst
        sta src
        ldx rb
        ldy SHY,x
        beq @d
        ldx #11
@e:     sta (dst),y
        sta (src),y
        iny
        dex
        bne @e
@d:     ldx rb
        lda #0
        sta SHY,x
        lda shipst
        cmp #1
        bne @live
        lda shiptm          ; explotando: solo P0
        cmp #8
        bcc @col
        ldy shipy
        tya
        sta SHY,x
        ldx #0
        lda frame
        and #8
        bne @b1
@b0:    lda SBOOM0,x
        sta (dst),y
        iny
        inx
        cpx #8
        bne @b0
        beq @col
@b1:    lda SBOOM1,x
        sta (dst),y
        iny
        inx
        cpx #8
        bne @b1
        beq @col
@live:  lda shipst          ; invulnerable: parpadea
        cmp #2
        bne @lv
        lda frame
        and #4
        beq @lv
        jmp @col
@lv:    ldy shipy
        tya
        sta SHY,x
        ldx #0
        lda frame
        and #4
        bne @fb
@fa:    lda SHIP_A_P0,x
        sta (dst),y
        lda SHIP_A_P1,x
        sta (src),y
        iny
        inx
        cpx #11
        bne @fa
        beq @col
@fb:    lda SHIP_B_P0,x
        sta (dst),y
        lda SHIP_B_P1,x
        sta (src),y
        iny
        inx
        cpx #11
        bne @fb
@col:   ldx #0
        lda shipst
        cmp #2
        bne @c2
        lda frame
        and #4
        beq @c2
        ldx #2
@c2:    ldy rbk
        lda SHIPCOL,x
        sta TC0,y
        sta TC0+20,y
        lda SHIPCOL+1,x
        sta TC1,y
        sta TC1+20,y
        lda shipx
        sta TX0,y
        sta TX0+20,y
        clc
        adc #6
        sta TX1,y
        sta TX1+20,y
        rts

; OBJETOS EN P2/P3: cada fila de 8 líneas tiene su X, su color y su tamaño (DLI), así que un jugador sirve
; para varios enemigos si no comparten fila. Si chocan tres en la misma, se turnan (el orden rota).
rslots: lda pmhi
        clc
        adc #6
        sta src+1           ; P2
        lda #0
        sta src
        sta dst
        ldx rb
        bne *+5
        jmp @ea
        .repeat MAXO, K
        ldy SDY+MAXO+K
        beq :+
        ldx SDH+MAXO+K
        jsr @bb
        sta SDY+MAXO+K
:
        .endrepeat
        ldx #BULCOL
        .repeat 20, K
        stx TC2+32+K
        stx TC3+32+K
        .endrepeat
        jmp @ro
@ea:    .repeat MAXO, K
        ldy SDY+K
        beq :+
        ldx SDH+K
        jsr @ba
        sta SDY+K
:
        .endrepeat
        ldx #BULCOL
        .repeat 20, K
        stx TC2+K
        stx TC3+K
        .endrepeat
@ro:    lda #0
        .repeat 20, K
        sta ROC2+K
        sta ROC3+K
        .endrepeat
        inc rrot
        lda rrot
        cmp #MAXO
        bcc @o0
        lda #0
        sta rrot
@o0:    sta tmp+6
        lda #MAXO
        sta rcnt
@o:     ldx tmp+6
        lda OT,x
        bne *+5
        jmp @nx
        tay
        lda OY,x
        cmp #43
        bcs *+5
        jmp @nx
        sbc #43             ; la fila anterior si empieza en la primera línea: la DLI llega con tiempo
        lsr a
        lsr a
        lsr a
        sta rr0
        lda OY,x
        clc
        adc OHGT,y
        sbc #42
        lsr a
        lsr a
        lsr a
        cmp #20
        bcc @r1
        lda #19
@r1:    sta rr1
        lda #0              ; ¿qué jugadores están libres en todas sus filas?
        sta tmp
        sta tmp+1
        ldy rr1
@oc:    lda ROC2,y
        ora tmp
        sta tmp
        lda ROC3,y
        ora tmp+1
        sta tmp+1
        cpy rr0
        beq @oc1
        dey
        jmp @oc
@oc1:   lda OP,x
        beq @uno
        lda tmp
        ora tmp+1
        bne @jnx
        lda #3
        bne @pin
@uno:   lda tmp
        bne @u3
        lda #1
        bne @pin
@u3:    lda tmp+1
        bne @jnx
        lda #2
@pin:   sta rbits
        ldy OT,x
        lda OHGT,y
        sta tmp+2
        lda OSIZE,y
        sta tmp+1
        txa                 ; anota lo pintado
        ldy rb
        beq @an
        clc
        adc #MAXO
@an:    tay
        lda OY,x
        sta SDY,y
        lda tmp+2
        sta SDH,y
        lda rbits
        lsr a
        bcc @p3
        lda #0
        jsr @pon
@p3:    lda rbits
        and #2
        beq @nx
        lda #1
        jsr @pon
@nx:    ldx tmp+6
        inx
        cpx #MAXO
        bcc @n1
        ldx #0
@n1:    stx tmp+6
        dec rcnt
        beq @fin
        jmp @o
@jnx:   jmp @nx
@fin:   rts
@ba:    lda #0              ; borra X líneas desde Y en los dos jugadores
@ba1:   sta PMA+$600,y
        sta PMA+$700,y
        iny
        dex
        bne @ba1
        rts
@bb:    lda #0
@bb1:   sta PMB+$600,y
        sta PMB+$700,y
        iny
        dex
        bne @bb1
        rts
; pinta el objeto tmp+6 en P2 (A = 0) o P3 (A = 1)
@pon:   sta tmp+7
        ldx tmp+6
        lda src+1
        pha
        clc
        adc tmp+7
        sta dst+1
        jsr shapeptr
        ldy OY,x
        jsr cpobj
        pla
        sta src+1
        lda #0
        sta src
        ldy OT,x
        lda OX,x
        sta tmp+4
        lda OP,x
        beq @sx
        lda tmp+7
        beq @sx
        lda OX,x
        clc
        adc OPOFS,y
.if FASE = 4
        cpy #2              ; RESTOS ANIMADOS: los dos módulos se separan y se reagrupan
        bne @s4
        clc
        adc OFX,x
@s4:
.endif
        sta tmp+4
@sx:    jsr objcol
        sta tmp+3
        lda rbk
        clc
        adc rr1
        tay
        ldx rr1
        lda tmp+7
        bne @t3
@t2:    lda #1
        sta ROC2,x
        lda tmp+4
        sta TX2,y
        lda tmp+3
        sta TC2,y
        lda tmp+1
        sta TS2,y
        cpx rr0
        beq @tx
        dey
        dex
        jmp @t2
@t3:    lda #1
        sta ROC3,x
        lda tmp+4
        sta TX3,y
        lda tmp+3
        sta TC3,y
        lda tmp+1
        sta TS3,y
        cpx rr0
        beq @tx
        dey
        dex
        jmp @t3
@tx:    rts

; copia tmp+2 bytes de (src) a la página dst+1, desde la línea Y
cpobj:  sty dst
        ldy tmp+2
        dey
@c:     lda (src),y
        sta (dst),y
        dey
        bpl @c
        lda #0
        sta dst
        rts

; src = forma del objeto X para el hueco tmp+7
shapeptr:
        ldy OT,x
        cpy #5
        bne @n
        ldy #0              ; explosión: 3 cuadros de 6
        lda OTM,x
        cmp #6
        bcc @bk
        iny
        cmp #12
        bcc @bk
        iny
@bk:    lda BOOMTAB_L,y
        sta src
        lda BOOMTAB_H,y
        sta src+1
        rts
@n:     lda OFRM,y          ; formas por tablas: 4 por tipo (cuadro 1/2 x P2/P3)
        bne @fa
        lda OFX,x           ; tipos con cuadro según su estado
        jmp @f0
@fa:    and frame
        beq @f0
        lda #2
@f0:    sta tmp
        lda OP,x
        cmp #2
        bne @g
        lda tmp+7
        and #1
        ora tmp
        sta tmp
@g:     tya
        asl a
        asl a
        ora tmp
        tay
        lda SHL,y
        sta src
        lda SHH,y
        sta src+1
        rts

; récord en dst
puthi:  lda hisc+2
        jsr put2
        lda hisc+1
        jsr put2
        lda hisc
        jmp put2
; puntuación (3 bytes BCD) en dst
putbcd: lda score+2
        jsr put2
        lda score+1
        jsr put2
        lda score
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

; suma A (unidades BCD) y X (centenas BCD)
addsc:  sta tmp+6
        stx tmp+7
        sed
        clc
        lda score
        adc tmp+6
        sta score
        lda score+1
        adc tmp+7
        sta score+1
        lda score+2
        adc #0
        sta score+2
        cld
        lda #1
        sta hudd
        jmp xlife

; A = x de pantalla (HPOS), Y = línea -> C=1 si el carácter es sólido
solidat:
        clc
        adc fine
        sec
        sbc #35
        lsr a
        lsr a
        sta tmp+4           ; byte de la ventana
        tya
        sec
        sbc #42
        bcc @yes
        lsr a
        lsr a
        lsr a
        cmp #20
        bcs @yes
        tay
        lda ROWLL,y
        clc
        adc tmp+4
        sta src
        lda ROWLH,y
        adc #0
        sta src+1
        ldy #0
        lda (src),y
        and #$7F
        cmp solid0
        rts
@yes:   sec
        rts

; sonido POKEY: la música suena en los 4 canales; los efectos pisan el 3 (explosiones,
; muerte) y el 4 (disparo, cápsulas, golpes, sirena) mientras duran
sndoff: lda #0
        sta mplay
        ldx #7
@c:     sta AUDF1,x
        dex
        bpl @c
        ldx #3
@d:     sta SDUR,x
        sta SPRI,x
        dex
        bpl @d
        sta siren
        rts

; X = canal, A = índice de efecto
sfx:
.ifdef SOLOMUS
        rts                 ; grabación de música: sin efectos
.endif
        tay
        lda SXPRI,y
        cmp SPRI,x
        bcc @r
        sta SPRI,x
        lda SXF,y
        sta SFRQ,x
        lda SXS,y
        sta SFST,x
        lda SXV,y
        sta SVOL,x
        lda SXD,y
        sta SDUR,x
        lda SXC,y
        sta SCTL,x
@r:     rts
sfxshot:
        ldx #3
        lda #0
        jmp sfx
sfxexpl:
        txa
        pha
        ldx #2
        lda #1
        jsr sfx
        pla
        tax
        rts
sfxdeath:
        ldx #2
        lda #2
        jmp sfx
sfxpick:
        txa
        pha
        ldx #3
        lda #3
        jsr sfx
        pla
        tax
        rts
sfxhit: txa
        pha
        ldx #3
        lda #4
        jsr sfx
        pla
        tax
        rts
sfxtur: txa
        pha
        ldx #3
        lda #5
        jsr sfx
        pla
        tax
        rts
siren1:
.ifdef SOLOMUS
        rts
.endif
        lda #12
        sta siren
        rts
;            torpedo explosión hundido cápsula golpe  disparo sonar  coraza
SXF:    .byte $28,$38,$60,$40,$10,$70,SONF,$08
SXS:    .byte 5,3,1,$FD,6,$FD,0,2
SXV:    .byte 7,12,15,10,10,7,7,6
SXD:    .byte 10,26,80,20,6,14,26,5
SXC:    .byte $80,$80,$80,$A0,$C0,$A0,$A0,$C0
SXPRI:  .byte 1,2,4,3,2,1,0,1
sfxson: ldx #3
        lda #6
        jmp sfx
sfxclk: txa
        pha
        ldx #3
        lda #7
        jsr sfx
        pla
        tax
        rts

sound:  ldx #3
@l:     lda SDUR,x
        beq @off
        dec SDUR,x
        txa
        asl a
        tay
        lda SFRQ,x
        sta AUDF1,y
        lda SCTL,x
        ora SVOL,x
        sta AUDC1,y
        lda SFRQ,x
        clc
        adc SFST,x
        sta SFRQ,x
        lda frame
        and #1
        bne @n
        lda SVOL,x
        beq @n
        dec SVOL,x
        jmp @n
@off:   lda #0
        sta SPRI,x
        lda mplay           ; sin música (título, pantallas): el canal se calla al acabar el efecto
        bne @n
        txa
        asl a
        tay
        lda #0
        sta AUDC1,y
@n:     dex
        cpx #2
        bcs @l
        ; canal 4
        lda siren
        beq @bass
        lda frame
        and #8
        beq @s1
        lda #SIRA
        bne @s2
@s1:    lda #SIRB
@s2:    sta AUDF1+6
        lda #$A8
        sta AUDC1+6
        lda bst
        cmp #1
        beq @x
        dec siren
@x:     rts
@bass:  rts

        .include "music.s"
