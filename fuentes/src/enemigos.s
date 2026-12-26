; ===============================================================
; ENEMIGOS de Red Abyss (X = objeto; todas conservan X)
; ===============================================================
objects:
        ldx #MAXO-1
@l:     lda OT,x
        beq @nx
        ldy OPAT,x
        beq @nop
        jsr opat
        jmp @nx
@nop:   asl a
        tay
        lda OJT,y
        sta src
        lda OJT+1,y
        sta src+1
        jsr @go
@nx:    dex
        bpl @l
        rts
@go:    jmp (src)
OJT:    .word orts, ENEM1, ENEM2, ocap, ocap, oboom, omina, omove, ENEM8, ENEM9, ENEM10, ENEM11, ocap, ENEM13, ocap, BUZO, MISIL
orts:   rts
oboom:  inc OTM,x
        lda OTM,x
        cmp #18
        bcc orts
        jmp freeobj
; va con el decorado y sale por la izquierda (cápsulas, minas, generador)
ocap:   lda frame
        and #1
        bne orts
        dec OX,x
        lda OX,x
        cmp #37
        bcs orts
        jmp escaped
; MINA: se hunde despacio, deriva con la corriente y a los 5 segundos revienta sola (destella antes)
omina:  jsr ocap
        lda OT,x
        beq orts
        lda frame
        and #1
        bne @m
        inc OTM,x
        lda OTM,x
        cmp #150
        bcc @m
        lda #5
        sta OT,x
        lda #0
        sta OTM,x
        jmp sfxhit
@m:
        lda OS,x
        bne @f
        lda RANDOM          ; altura estable propia
        and #15
        adc #4
        sta OS,x
@f:     lda frame
        and #3
        bne orts
        lda OY,x
        sec
        sbc OBT,x
        cmp OS,x
        bcs orts
        inc OY,x
        rts
; flota 0-4 líneas a media franja
obob:   lda frame
        lsr a
        lsr a
        lsr a
        and #7
        tay
        lda OBT,x
        clc
        adc BOB,y
        adc #7
        sta OY,x
        rts
BOB:    .byte 0,1,2,3,4,3,2,1

; persigue la posición ANTIGUA de la nave (la memoriza cada 32 cuadros): se puede fintar
otrack: lda OTM,x
        and #31
        bne @mv
        lda shipy
        sec
        sbc #1
        sta ODY,x
@mv:    lda frame
        and #1
        beq otrk2
        rts
otrk2:  lda ODY,x
        cmp OBT,x
        bcs @t1
        lda OBT,x
@t1:    sta tmp
        ldy OT,x
        lda OBT,x
        clc
        adc OYMAX,y
        cmp tmp
        bcs @t2
        sta tmp
@t2:    lda OY,x
        cmp tmp
        beq @f
        bcc @dn
        dec OY,x
        rts
@dn:    inc OY,x
@f:     rts

.if FASE = 1
; ------------------------------------------------ TORPEDO BUSCADOR
ENEM1:  inc OTM,x
        jsr otrack
        ldy #2
        lda OTM,x
        cmp #48             ; a partir de aquí, acelera
        bcc @s
        iny
@s:     sty tmp
        lda OX,x
        sec
        sbc tmp
        sta OX,x
        cmp #37
        bcs @r
        jmp escaped
@r:     rts
; ------------------------------------------------ MINADOR DE ESCOLTA: navega y suelta minas
ENEM2:  lda OBT,x
        clc
        adc #21
        sta OY,x
        inc OTM,x
        lda OTM,x
        and #3
        beq @n
        dec OX,x
        lda OX,x
        cmp #37
        bcs @n
        jmp escaped
@n:     lda OTM,x
        and #63
        cmp #40
        bne @r
        lda OX,x
        cmp #80
        bcc @r
        cmp #205
        bcs @r
        stx tmp+7
        tax
        lda #6
        ldy #1
        jsr newobj
        ldx tmp+7
@r:     rts
; ------------------------------------------------ HELICÓPTERO: marca el carril de la nave y lanza el pulso
ENEM9:  jsr obob
        jmp oray
RAYT    = 9
; ------------------------------------------------ SUBMARINO DE PATRULLA: avisa, dispara tres veces y se retira
ENEM8:  jsr obob
        lda OS,x
        bne @s1
        dec OX,x
        lda OX,x
        cmp ODX,x
        bcs @r
        inc OS,x
        lda #0
        sta OTM,x
        sta ODY,x
@r:     rts
@s1:    cmp #4
        beq @leave
        inc OTM,x
        lda OTM,x
        cmp duzw
        bcc @r
        lda #$FD
        sta tmp+3
        lda #5
        jsr aimfx
        bcs @nf             ; sin hueco para la bala: cuenta igual (si no, se eternizaba)
        jsr sfxtur
@nf:    lda #0
        sta OTM,x
        inc ODY,x
        lda ODY,x
        cmp #4
        bcc @r
        lda #4
        sta OS,x
        rts
@leave: inc OX,x
        lda OX,x
        cmp #214
        bcc @r
        jmp escaped
ENEM10  = orts
ENEM11  = orts
ENEM13  = orts

.elseif FASE = 2
; ------------------------------------------------ DRON TORPEDERO: se alinea y dispara
ENEM1:  inc OTM,x
        lda OTM,x
        and #1
        bne @a
        dec OX,x
@a:     dec OX,x
        lda OX,x
        cmp #37
        bcs @k
        jmp escaped
@k:     lda OTM,x
        and #7
        bne @t
        lda shipy
        sec
        sbc #1
        sta ODY,x
@t:     lda frame
        and #1
        bne @f
        jsr otrk2
@f:     lda OTM,x
        cmp #44
        beq @s
        cmp #108
        bne @r
@s:     lda OX,x
        cmp #100
        bcc @r
        jmp aimshot
@r:     rts
; ------------------------------------------------ MINA MAGNETIZADA: la nave la atrae despacio
ENEM2:  inc OTM,x
        dec OX,x
        lda OX,x
        cmp #37
        bcs @k
        jmp escaped
@k:     lda OTM,x
        and #3
        bne @r
        lda shipy
        sta ODY,x
        jmp otrk2
@r:     rts
ENEM8   = orts
ENEM11  = ocap              ; GENERADOR
ENEM9   = ENEM1
ENEM10  = ENEM1
ENEM13  = orts

.elseif FASE = 3
; ------------------------------------------------ ESPORA RASTREADORA
ENEM1:  inc OTM,x
        jsr otrack
        lda OTM,x
        and #3
        beq @a
        dec OX,x
@a:     dec OX,x
        lda OX,x
        cmp #37
        bcs @r
        jmp escaped
@r:     rts
; ------------------------------------------------ LARVA X66: zigzag; herida de muerte, se divide
ENEM2:  dec OX,x
        lda frame
        and #1
        beq @a
        dec OX,x
@a:     inc OTM,x
        lda OTM,x
        and #63
        tay
        lda OBT,x
        clc
        adc ZIG,y
        sta OY,x
        lda OX,x
        cmp #37
        bcs @r
        jmp escaped
@r:     rts
; ------------------------------------------------ CRÍA: rebota dentro de su franja
ENEM13: lda OX,x
        sec
        sbc #2
        sta OX,x
        cmp #37
        bcs @k
        jmp freeobj
@k:     lda OY,x
        clc
        adc ODY,x
        sta OY,x
        sec
        sbc OBT,x
        cmp #22
        bcc @r
        lda ODY,x           ; fuera por arriba (negativo) o por abajo: cambia de sentido
        eor #$FF
        clc
        adc #1
        sta ODY,x
        clc
        adc OY,x
        sta OY,x
@r:     rts
; ------------------------------------------------ ANGUILA DE ARCO: ondula y descarga si se alinea
ENEM9:  inc OTM,x
        lda OTM,x
        and #1
        beq @a
        dec OX,x
@a:     dec OX,x
        lda OTM,x
        and #63
        tay
        lda OBT,x
        clc
        adc WAVE,y
        sta OY,x
        lda OX,x
        cmp #37
        bcs @k
        jmp escaped
@k:     lda OTM,x
        and #31
        cmp #16
        bne @r
        lda OX,x
        cmp #96
        bcc @r
        lda OY,x            ; ¿alineada? |dy| < 14
        sec
        sbc shipy
        clc
        adc #14
        cmp #28
        bcs @r
        jsr aimshot
        jmp sfxtur
@r:     rts
; ------------------------------------------------ CRUSTÁCEO BLINDADO: solo es vulnerable de espaldas
ENEM10: lda OBT,x
        clc
        adc #10
        sta OY,x
        inc OTM,x
        lda OTM,x
        and #3
        beq @a
        dec OX,x
        lda OX,x
        cmp #37
        bcs @a
        jmp escaped
@a:     ldy #0
        lda OTM,x
        and #127
        cmp #64
        bcc @s
        ldy #2
@s:     cmp #30
        bne @n
        tya
        pha
        lda #$FD
        sta tmp+3
        lda #4
        jsr aimfx
        pla
        tay
@n:     tya
        sta OFX,x
        rts
ENEM8   = ENEM10
ENEM11  = orts

.elseif FASE = 4
; ------------------------------------------------ MEDUSA DEL PECIO: cae y remonta en columna; suelta una esfera
ENEM1:  inc OTM,x
        lda OTM,x
        and #3
        beq @y
        dec OX,x
@y:     lda OTM,x
        and #63
        tay
        lda OBT,x
        clc
        adc ZIG,y
        sta OY,x
        lda OX,x
        cmp #37
        bcs @f
        jmp escaped
@f:     lda OTM,x
        and #127
        cmp #50
        bne @r
        lda OX,x
        cmp #110
        bcc @r
        jmp aimshot
@r:     rts
; ------------------------------------------------ RESTOS ANIMADOS: dos módulos que se separan y se reagrupan
ENEM2:  inc OTM,x
        lda OTM,x
        and #1
        beq @y
        dec OX,x
@y:     lda OTM,x
        and #63
        tay
        lda ZIG,y
        clc
        adc #8
        sta OFX,x
        lda OTM,x
        lsr a
        and #63
        tay
        lda OBT,x
        clc
        adc WAVE,y
        sta OY,x
        lda OX,x
        cmp #37
        bcs @f
        jmp escaped
@f:     lda OTM,x
        and #127
        cmp #32
        bne @r
        lda OX,x
        cmp #100
        bcc @r
        jmp aimshot
@r:     rts
; ------------------------------------------------ ANCLA VIVIENTE: péndulo ancho y lento
ENEM10: lda OS,x
        bne @k
        inc OS,x
        lda OX,x
        sta ODX,x
@k:     lda frame
        and #1
        bne @p
        dec ODX,x
@p:     inc OTM,x
        lda OTM,x
        lsr a
        and #63
        tay
        lda ODX,x
        clc
        adc PEND,y
        sta OX,x
        lda PEND,y
        bpl @a
        eor #$FF
        clc
        adc #1
@a:     lsr a
        sta tmp
        lda OBT,x
        clc
        adc #17
        sec
        sbc tmp
        sta OY,x
        lda ODX,x
        cmp #58
        bcs @r
        jmp escaped
@r:     rts
; ------------------------------------------------ GUARDIA CORALINO: agarrado al techo, abanico de dos fragmentos
ENEM8:  lda OBT,x
        sta OY,x
        jsr ocap
        lda OT,x
        beq @r
        lda #1
        sta OS,x
        inc OTM,x
        lda OTM,x
        cmp duzw
        bcc @r
        lda OX,x
        cmp #90
        bcc @r
        stx tmp+7
        lda #$FE
        sta tmp+3
        lda OY,x
        clc
        adc #8
        tay
        sty tmp+1
        lda OX,x
        ldx #0
        jsr fireb
        ldx tmp+7
        bcs @r
        lda #$FE
        sta tmp+3
        ldy tmp+1
        lda OX,x
        ldx #1
        jsr fireb
        ldx tmp+7
        lda #0
        sta OTM,x
        jmp sfxtur
@r:     rts
ENEM9   = ENEM1
ENEM11  = orts
ENEM13  = orts
restos: lda frame
        and #1
        sta kx2
        beq @r
        ldx #MAXO-1
@l:     lda OT,x
        cmp #2
        bne @n
        lda OX,x
        clc
        adc OFX,x
        sta OX,x
@n:     dex
        bpl @l
@r:     rts
restos2:
        lda kx2
        beq @r
        ldx #MAXO-1
@l:     lda OT,x
        cmp #2
        bne @n
        lda OX,x
        sec
        sbc OFX,x
        sta OX,x
@n:     dex
        bpl @l
@r:     rts

.else
; ------------------------------------------------ FRAGMENTO PRISMÁTICO: rebota; con un golpe, cambia de rumbo
ENEM1:  inc OTM,x
        lda OX,x
        sec
        sbc #2
        sta OX,x
        cmp #37
        bcs @k
        jmp escaped
@k:     lda OS,x
        bne @up
        lda OY,x
        sec
        sbc OBT,x
        cmp #20
        bcs @t
        inc OY,x
        rts
@up:    lda OY,x
        cmp OBT,x
        beq @t
        bcc @t
        dec OY,x
        rts
@t:     lda OS,x
        eor #1
        sta OS,x
        rts
; ------------------------------------------------ RAYO GRAVITATORIO: avisa (destella) y tira de la nave hacia sí
ENEM2:  lda OBT,x
        clc
        adc #11
        sta OY,x
        lda frame
        and #3
        bne @c
        dec OX,x
        lda OX,x
        cmp #37
        bcs @c
        jmp escaped
@c:     inc OTM,x
        lda OTM,x
        cmp #64
        bcc @r
        cmp #96             ; 64-95 aviso; 96-255 atracción
        bcc @r
        lda frame
        and #1
        beq @r
        lda shipst
        cmp #1
        beq @r
        lda OX,x
        cmp shipx
        bcc @lf
        lda shipx
        cmp #172
        bcs @v
        inc shipx
        bne @v
@lf:    dec shipx
@v:     lda frame
        and #2
        beq @r
        lda OY,x
        cmp shipy
        beq @r
        bcc @u
        lda shipy
        cmp #188
        bcs @r
        inc shipy
        rts
@u:     lda shipy
        cmp #49
        bcc @r
        dec shipy
@r:     rts
; ------------------------------------------------ OJO SATÉLITE: se planta y sigue la altura del K-91
ENEM9:  lda OS,x
        bne @s1
        dec OX,x
        dec OX,x
        lda OB,x
        asl a
        asl a
        asl a
        adc #150
        cmp OX,x
        bcc @r
        inc OS,x
        lda #0
        sta OTM,x
@r:     rts
@s1:    cmp #2
        beq @go
        lda shipy
        sta ODY,x
        lda frame
        and #1
        bne @t
        jsr otrk2
@t:     inc OTM,x
        lda OTM,x
        cmp #45
        beq @f
        cmp #100
        beq @f
        cmp #160
        bcc @r
        inc OS,x
        rts
@f:     lda #$FD
        sta tmp+3
        lda #4
        jmp aimfx
@go:    lda OX,x
        sec
        sbc #3
        sta OX,x
        cmp #37
        bcs @r
        jmp escaped
; ------------------------------------------------ CENTINELA GEOMÉTRICO: gira 90 grados y barre su fila
ENEM10: lda OBT,x
        clc
        adc #9
        sta OY,x
        ldy #0
        lda OS,x
        cmp #1
        bne @f
        ldy #2
@f:     tya
        sta OFX,x
        jmp oray
RAYT    = 10
ENEM8   = ENEM10
ENEM11  = orts
ENEM13  = orts
.endif

.if FASE = 1 .or FASE = 5
; ===============================================================
; CARRIL MARCADO: entra, elige una fila, la fila destella (aviso) y luego arde de lado a lado
oray:   lda OS,x
        bne @s1
        dec OX,x
        dec OX,x
        lda OX,x
        cmp #178
        bcs @r
        lda #1
        sta OS,x
        lda #0
        sta OTM,x
.if FASE = 1
        lda shipy           ; la fila donde está la nave
        clc
        adc #6
.else
        lda OY,x            ; la fila del centinela
        clc
        adc #6
.endif
        sec
        sbc #42
        lsr a
        lsr a
        lsr a
        sta ODY,x
        jmp sfxson
@r:     rts
@s1:    cmp #1
        bne @go
        inc OTM,x
        ldy ODY,x
        lda OTM,x
        cmp descw
        bcs @beam
        lda frame
        and #4
        beq @bk
.if FASE = 1
        lda #$46
.else
        lda #$58
.endif
        bne @st
@bk:    lda CBK,y
@st:    sta TBK,y
        sta TBK+32,y
        rts
@beam:  cmp descw1
        bne @b1
        jsr sfxtur
        ldy ODY,x
@b1:    lda frame
        and #2
        beq @w0
        lda #$0E
        bne @w1
@w0:    lda #$9C
@w1:    sta TBK,y
        sta TBK+32,y
        jsr rayhit
        bcc @nb
        lda shipx
        cmp OX,x
        bcs @nb
        txa
        pha
        jsr hitship
        pla
        tax
@nb:    lda OTM,x
        cmp descw14
        bcc @r2
        ldy ODY,x
        jsr rayoff
        lda #2
        sta OS,x
        lda #0
        sta OTM,x
@r2:    rts
@go:    lda OX,x
        clc
        adc #2
        sta OX,x
        cmp #214
        bcc @r2
        jmp escaped
; una fila por cuadro: si nadie la marca, recupera su fondo
rayfix: lda state
        cmp #ST_BOSS
        beq @r
        lda frame
        and #31
        cmp #20
        bcs @r
        tay
        ldx #MAXO-1
@l:     lda OT,x
        cmp #RAYT
        bne @n
        lda OS,x
        cmp #1
        bne @n
        tya
        cmp ODY,x
        beq @r
@n:     dex
        bpl @l
        jmp rayoff
@r:     rts
.endif
; ¿la nave toca la fila Y? C=1
rayhit: tya
        asl a
        asl a
        asl a
        clc
        adc #42
        sta tmp
        lda shipy
        clc
        adc #8
        cmp tmp
        bcc @n
        lda tmp
        clc
        adc #5
        cmp shipy
        bcc @n
        sec
        rts
@n:     clc
        rts
rayoff: lda CBK,y
        sta TBK,y
        sta TBK+32,y
        rts
; el objeto X (tipo A) desaparece: si marcaba un carril, se apaga. Conserva X, Y y A
relray:
.if FASE = 1 .or FASE = 5
        cmp #RAYT
        bne @r
        pha
        tya
        pha
        lda OS,x
        cmp #1
        bne @q
        ldy ODY,x
        jsr rayoff
@q:     pla
        tay
        pla
@r:
.endif
        rts

; ===============================================================
; UNIDAD CERO BUZO: entra andando por el fondo, se planta y lanza cuatro misiles (tres en el Abismo); luego la corriente lo deja atrás
.if FASE = 5
NMIS    = 3
BUZ1    = 0                 ; cuenta inicial: primer misil a los 100 cuadros
BUZ2    = 40                ; y luego uno cada 60
.else
NMIS    = 4
BUZ1    = 20                ; primer misil a los 80
BUZ2    = 50                ; y luego uno cada 50
.endif
BUZO:   jsr pisa
        lda frame           ; pasos: solo mientras anda
        and #16
        lsr a
        lsr a
        lsr a
        ldy OS,x
        cpy #2
        bne @fr
        lda #0
@fr:    sta OFX,x
        lda OS,x
        bne @s1
        dec OX,x
        lda OX,x
        cmp #170
        bcs @r
        inc OS,x
        lda #0
        sta ODY,x
        lda #BUZ1
        sta OTM,x
@r:     rts
@s1:    cmp #2
        beq @fin
        inc OTM,x
        lda OTM,x
        cmp #100
        bcc @r
        lda #BUZ2           ; NMIS misiles en total
        sta OTM,x
        lda OX,x            ; MISIL: sale del hombro, por encima de la campana
        sec
        sbc #2
        sta tmp
        lda OY,x
        sec
        sbc #13
        tay
        stx tmp+3
        ldx tmp
        lda #16
        jsr newobjy
        ldx tmp+3
        bcs @r
        jsr sfxexpl
        ldx tmp+3
        inc ODY,x
        lda ODY,x
        cmp #NMIS
        bcc @r
        inc OS,x
        rts
@fin:   jmp ocap
; sigue el suelo: sube o baja una línea por cuadro
pisa:   stx tmp+7
        lda OX,x
        clc
        adc #6
        jsr @pie
        bcs @sube
        lda OX,x
        clc
        adc #18
        jsr @pie
        bcs @sube
        lda OY,x
        cmp #155
        bcs @r2
        inc OY,x
@r2:    rts
@sube:  lda OX,x            ; ¿un punto más arriba también es sólido?
        clc
        adc #6
        jsr @tob
        bcs @s2
        lda OX,x
        clc
        adc #18
        jsr @tob
        bcc @r2
@s2:    dec OY,x
        rts
@pie:   pha
        lda OY,x
        clc
        adc #28
        bne @sol
@tob:   pha
        lda OY,x
        clc
        adc #27
@sol:   tay
        pla
        jsr solidat
        ldx tmp+7
        rts
; MISIL: sale despacio, acelera y corrige la altura; cerca de la nave (o contra una pared) se parte en cuatro
MISIL:  inc OTM,x
        lda OTM,x
        cmp #20
        bcc @l
        dec OX,x
@l:     dec OX,x
        cmp #14
        bcc @rec
        cmp #64
        bcs @rec
        lda frame
        and #1
        bne @rec
        lda shipy
        cmp OY,x
        beq @rec
        bcc @up
        inc OY,x
        bne @rec
@up:    dec OY,x
@rec:   lda OTM,x
        cmp #84
        bcs @bum
        lda OX,x
        cmp #64
        bcc @bum
        sec
        sbc #58
        bcc @bum
        cmp shipx
        bcc @bum
        stx tmp+7
        lda OY,x
        clc
        adc #4
        tay
        lda OX,x
        jsr solidat
        ldx tmp+7
        bcs @bum
        rts
@bum:   lda OX,x
        sta kx2+1
        lda OY,x
        sta kx2+2
        lda #5
        sta OT,x
        lda #0
        sta OTM,x
        txa
        pha
        jsr sfxexpl
        lda #3
        sta kx2+3
@f:     ldx kx2+1
        ldy kx2+2
        lda #7
        jsr newobjy
        bcs @x
        ldy kx2+3
        lda OY,x
        clc
        adc FRO,y
        sta OY,x
        lda FRX,y
        sta ODX,x
        lda FRY,y
        sta ODY,x
        dec kx2+3
        bpl @f
@x:     pla
        tax
        rts
FRX:    .byte $FE,$FD,$FD,$FE
FRY:    .byte $FC,$FE,$02,$04
FRO:    .byte $F6,$FD,$05,$0C

escaped:
        lda OT,x
        jsr relray
        ldy OW,x
        cpy #48
        bcs @f
        lda #$FF
        sta WREM,y
@f:     jmp freeobj

; ===============================================================
; enemigo X destruido: explosión en su hueco, puntos y cápsulas
killobj:
        stx kx
        lda OT,x
        sta ktyp
        jsr relray
        lda #5
        sta OT,x
        lda #0
        sta OTM,x
        sta OPAT,x
        ldy ktyp
        lda PTSL,y
        pha
        lda PTSH,y
        tax
        pla
        jsr addsc
        ldx kx
        jsr sfxexpl
.if FASE = 2
        lda ktyp
        cmp #11             ; GENERADOR: la barrera se apaga
        bne @p2
        lda #1
        sta genoff
        jmp sfxpick
@p2:
.elseif FASE = 3
        lda ktyp
        cmp #2              ; LARVA: se divide en dos crías en su misma franja
        bne @p3
        lda OX,x
        pha
        lda OB,x
        pha
        lda OW,x
        pha
        stx tmp+7
        jsr freeobj
        pla
        sta tmp+2
        pla
        tay
        sty tmp+1
        pla
        cmp #212
        bcc @cx
        lda #211
@cx:    tax
        stx tmp
        lda #13
        jsr newobj
        bcs @p4
        lda #1
        sta ODY,x
        lda OBT,x
        clc
        adc #10
        sta OY,x
        ldx tmp
        ldy tmp+1
        lda #13
        jsr newobj
        bcs @p4
        lda OBT,x
        clc
        adc #8
        sta OY,x
        lda #$FF
        sta ODY,x
@p4:    ldx kx              ; el objeto original ya no existe: cuenta la oleada con sus datos guardados
        ldy tmp+2
        lda tmp
        sta pcxt
        lda tmp+1
        sta pcbt2
        jmp @wv
@p3:
.endif
        lda OX,x
        sta pcxt
        lda OB,x
        sta pcbt2
        lda ktyp            ; los pesados siempre sueltan cápsula: T, C, S por turno
        cmp #8
        beq @hv
        cmp #15
        beq @hv
        cmp #10
        bne @w
@hv:    lda pcap
        bne @r
        ldy hvc
        iny
        cpy #3
        bcc @h1
        ldy #0
@h1:    sty hvc
        lda HVCAP,y
        jmp @cp
@w:     ldy OW,x
@wv:    cpy #48
        bcs @r
        lda WREM,y
        cmp #$FF
        beq @r
        sec
        sbc #1
        sta WREM,y
        bne @r
        lda WVDROP,y
        beq @r
@cp:    sta pcap
        lda pcxt
        sta pcx
        lda pcbt2
        sta pcb
@r:     ldx kx
        rts
HVCAP:  .byte 14,3,4

; A = color del objeto X en el hueco tmp+7 (destello blanco cuando avisa)
objcol: ldy OT,x
.if FASE = 1 .or FASE = 5
        cpy #RAYT
        bne @n1
        lda OS,x
        cmp #1
        beq @fl
@n1:
.endif
.if FASE = 5
        cpy #2              ; RAYO GRAVITATORIO: aviso 64-95
        bne @n2
        lda OTM,x
        cmp #64
        bcc @n2
        cmp #96
        bcc @fl
@n2:
.endif
.if FASE = 1 .or FASE = 4
        cpy #8
        bne @n8
        lda OS,x
        beq @np
        cmp #4
        bcs @np
        lda OTM,x
        cmp duzw20
        bcs @fl
@n8:
.endif
        cpy #6              ; MINA a punto de reventar
        bne @n6
        lda OTM,x
        cmp #112
        bcs @fl
@n6:    cpy #15             ; UNIDAD CERO a punto de lanzar
        bne @np
        lda OS,x
        cmp #1
        bne @np
        lda OTM,x
        cmp #72
        bcs @fl
@np:    lda OP,x
        cmp #2
        bne @s
        lda tmp+7
        and #1
        beq @s
        lda OCOL3,y
        rts
@s:     lda OCOL2,y
        rts
@fl:    lda frame
        and #4
        beq @np
        lda #$0E
        rts
