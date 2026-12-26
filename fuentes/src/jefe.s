; ===============================================================
; JEFES POR PARTES
;  bst: 1 aviso · 2 entra · 3 combate · 4 cambio de patrón · 6 derrota · 9 superado
;  el jefe está en el anillo desde la columna 48; bx (0-187) lo saca del borde derecho con desplazamiento fino
; ===============================================================
bossstart:
.ifdef FASTCLEAR
        lda #0
        sta arena
        lda #9
        sta bst
        rts
.endif
        lda #0
        sta arena
        sta pph
        lda #1
        sta bst
        sta siren
        lda #170
        sta btmr
        ldx #39
@w:     lda TX_AV1,x
        sta HUDTOP,x
        lda TX_AV2,x
        sta HUDBOT,x
        dex
        bpl @w
        lda #0
        sta hmt
        sta bwide
        sta bx
        sta btot
        lda #ST_BOSS
        sta state
        rts

; pantalla de la arena en el anillo
bossswap:
        lda #0
        sta SDMCTL
        jsr waitfr
        jsr waitfr
        jsr ringclr
        ldx #47
@a:     lda ARENAROM,x
        sta RING,x
        lda ARENAROM+48,x
        sta RING+128,x
        lda ARENAROM+96,x
        sta RING+18*128,x
        lda ARENAROM+144,x
        sta RING+19*128,x
        dex
        bpl @a
        lda #0
        sta bvis
        jsr bdraw
        ldx #19
@bk:    lda BKGB,x
        sta CBK,x
        dex
        bpl @bk
        ldx #4
@pc:    lda BOCOL,x
        sta CPH,x
        dex
        bpl @pc
        lda #<CHROWB
        ldx #>CHROWB
        jsr gtabs
        jsr mkdl
        ldx #3              ; techo y suelo, sin desplazamiento fino
@st:    ldy STROW,x
        lda #$C4
        sta DLBUF,y
        lda DLBUF+1,y
        clc
        adc #3
        sta DLBUF+1,y
        dex
        bpl @st
        lda #SOLID0_B
        sta solid0
        lda #0
        sta fine
        sta siren
        sta bx
        lda #1
        sta bwide
        jsr musstart
        ldx #MAXO-1         ; la arena empieza limpia
@o:     lda OT,x
        beq @on
        jsr freeobj
@on:    dex
        bpl @o
        lda #0
        sta e0x
        sta e1x
        ldx #NP-1
@hp:    lda PTHP,x          ; vida según el modo: VETERANO 1, ABISAL 5/4
        lsr a
        lsr a
        sta tmp
        ldy dif
        lda PTHP,x
        cpy #0
        beq @h2
        clc
        adc tmp
@h2:    sta PHPT,x
        lda #0
        sta PST,x
        dex
        bpl @hp
        jsr bsum
        jsr hudinit
        lda #$3E
        sta SDMCTL
        rts
STROW:  .byte 7,10,61,64

ringclr:
        lda #>RING
        sta dst+1
        lda #0
        sta dst
        tay
        ldx #10
@l:     sta (dst),y
        iny
        bne @l
        inc dst+1
        dex
        bne @l
        rts

; dst = anillo, fila A, columna 48
bring:  lsr a
        php
        clc
        adc #>RING
        sta dst+1
        plp
        lda #48
        bcc @e
        lda #48+128
@e:     sta dst
        rts

; dibuja la vista bvis entera
bdraw:  ldx bvis
        lda BOSSROML,x
        sta src
        lda BOSSROMH,x
        sta src+1
        lda #JR
        sta tmp
@r:     lda tmp
        jsr bring
        ldy #JW-1
@c:     lda (src),y
        sta (dst),y
        dey
        bpl @c
        lda src
        clc
        adc #JW
        sta src
        bcc @n
        inc src+1
@n:     inc tmp
        lda tmp
        cmp #JR+JH
        bne @r
        rts

; parte X al estado A (0 cerrada, 1 abierta, 2 destruida): estampa su sello. Conserva X
setpart:
        sta PST,x
        stx tmp+5
        sta tmp
        txa
        asl a
        clc
        adc tmp+5
        adc tmp
        tay
        lda STL,y
        sta src
        lda STH,y
        sta src+1
        lda PTR,x
        sta tmp
        lda PTCH,x
        sta tmp+1
@r:     lda tmp
        jsr bring
        ldx tmp+5
        lda dst
        clc
        adc PTC,x
        sta dst
        ldy PTCW,x
        dey
@c:     lda (src),y
        sta (dst),y
        dey
        bpl @c
        lda src
        clc
        adc PTCW,x
        sta src
        bcc @n
        inc src+1
@n:     inc tmp
        dec tmp+1
        bne @r
        rts

; vida total que queda en btot (y en A)
bsum:   lda #0
        ldx #NP-1
@l:     clc
        adc PHPT,x
        bcc @n
        lda #255
@n:     dex
        bpl @l
        sta btot
        rts

; ---------------------------------------------------------------
boss:   lda bst
        cmp #1
        bne @s2
        dec btmr
        bne @r
        jsr bossswap
        lda #0
        sta bstg
        jsr stgload
        lda #2
        sta bst
@r:     rts
@s2:    cmp #2
        bne @s3
        jsr bmove
        lda bx
        cmp btx
        bne @r
        lda #3
        sta bst
        rts
@s3:    cmp #3
        bne @s4
        jsr bmove
        jsr parts
        lda bst             ; ¿ha caído la última parte del patrón?
        cmp #3
        bne @r
        jmp ataque
@s4:    cmp #4
        bne @s6
        jmp bcambio
@s6:    cmp #6
        bne @r
        jmp bdead

; carga el patrón bstg
stgload:
        ldx bstg
        lda GMODO,x
        sta bmode
        lda GGRUPO,x
        sta bgrp
        lda GBX,x
        sta btx
        sta bhome
        lda #1
        sta bspd
        lda #0
        sta gi
        sta atm
        sta atk
        sta pph
        sta aclk
        sta aclk+1
        lda #50
        sta ptm
        lda #<840           ; patrón sin partes: se aguanta 14 s
        sta btmr
        lda #>840
        sta btmr+1
        lda #$FF
        sta pcur
        lda TXPL,x
        pha
        lda TXPH,x
        tax
        pla
        ldy #150
        jmp hudsay

; bx hacia btx
bmove:  lda bx
        cmp btx
        beq @x
        bcs @dn
        clc
        adc bspd
        cmp btx
        bcc @s
        lda btx
        bcs @s
@dn:    sec
        sbc bspd
        bcc @c
        cmp btx
        bcs @s
@c:     lda btx
@s:     sta bx
@x:     rts

; ---------------------------------------------------------------
; apertura de las partes del grupo en curso
parts:  lda bmode
        bne @m
        lda btmr            ; solo aguantar
        bne @d
        dec btmr+1
@d:     dec btmr
        lda btmr
        ora btmr+1
        bne @r
        jmp nextstg
@r:     rts
@m:     cmp #1
        bne @cyc
        ldx #NP-1           ; siempre abiertas
@a:     lda PTG,x
        cmp bgrp
        bne @an
        lda PHPT,x
        beq @an
        lda PST,x
        bne @an
        lda #1
        jsr setpart
@an:    dex
        bpl @a
        rts
@cyc:   dec ptm
        lda pph
        cmp #1
        beq @warn
        lda ptm
        bne @r
        lda pph
        bne @close
        jsr pickpart        ; 0 -> 1: elige y avisa
        lda #1
        sta pph
        lda #36
        sta ptm
        jmp sfxson
@warn:  lda ptm
        beq @open
        and #7
        bne @r
        lda ptm             ; parpadeo de aviso
        and #8
        beq @w0
        lda #1
        bne parall
@w0:    lda #0
        beq parall
@open:  lda #2
        sta pph
        ldx dif
        lda DOPEN,x
        sta ptm
        lda #1
        bne parall
@close: lda #0
        sta pph
        lda #52
        sta ptm
        lda #0
; las partes elegidas (todas o pcur) al estado A
parall: sta tmp+6
        ldx #NP-1
@l:     lda PTG,x
        cmp bgrp
        bne @n
        lda PHPT,x
        beq @n
        lda bmode
        cmp #3
        beq @s
        cpx pcur
        bne @n
@s:     lda tmp+6
        jsr setpart
@n:     dex
        bpl @l
        rts
; siguiente parte viva del grupo (por turno, o al azar)
pickpart:
        lda bmode
        cmp #4
        bne @t
        lda RANDOM
        and #7
        sta pcur
@t:     ldy #16
@l:     inc pcur
        ldx pcur
        cpx #NP
        bcc @c
        ldx #0
        stx pcur
@c:     lda PTG,x
        cmp bgrp
        bne @n
        lda PHPT,x
        bne @x
@n:     dey
        bne @l
@x:     rts

; torpedo (tmp = x, tmp+1 = y) contra las partes -> C=1 si se gasta
bparthit:
        lda state
        cmp #ST_BOSS
        bne @no
        lda bst
        cmp #3
        beq @g
@no:    clc
        rts
@g:     ldx #NP-1
@l:     lda PHPT,x
        beq @n
        lda PTG,x           ; solo cuentan (y estorban) las partes del patrón en curso
        cmp bgrp
        bne @n
.if FASE = 1
        lda PTV,x
        cmp bvis
        bne @n
.endif
        lda bxl
        clc
        adc PTX,x
        bcs @n
        sta tmp+2
        lda tmp
        clc
        adc #15
        bcs @x
        cmp tmp+2
        bcc @n
@x:     lda tmp+2
        clc
        adc PTW,x
        bcs @x2
        cmp tmp
        bcc @n
@x2:    lda tmp+1
        clc
        adc #2
        cmp PTY,x
        bcc @n
        lda PTY,x
        clc
        adc PTH,x
        adc #1
        cmp tmp+1
        bcs @hit
@n:     dex
        bpl @l
        clc
        rts
@hit:   lda PST,x
        cmp #1
        bne @clang
        lda bmode           ; en el parpadeo de aviso todavía no cuenta
        cmp #1
        beq @ok
        lda pph
        cmp #2
        bne @clang
@ok:    lda #4
        sta eyefl
        lda #1
        sta hudd
        dec PHPT,x
        beq @dead
        txa
        pha
        lda #$20
        ldx #0
        jsr addsc
        pla
        tax
        jsr sfxhit
        sec
        rts
@clang: jsr sfxclk
        sec
        rts
@dead:  lda tmp+3
        pha
        txa
        pha
        jsr bparboom
        lda #$00
        ldx #$10
        jsr addsc
        pla
        tax
        lda #2
        jsr setpart
        jsr bsum
        ldx #NP-1           ; ¿queda alguna del grupo?
@q:     lda PTG,x
        cmp bgrp
        bne @qn
        lda PHPT,x
        bne @y
@qn:    dex
        bpl @q
        jsr nextstg
@y:     lda bmode           ; por turnos: sigue con otra
        cmp #1
        beq @z
        cmp #3
        beq @z
        lda #0
        sta pph
        lda #40
        sta ptm
@z:     pla
        sta tmp+3
        sec
        rts
; explosiones sobre la parte X
bparboom:
        jsr sfxexpl
        lda PTY,x
        clc
        adc #2
        tay
        lda bxl
        clc
        adc PTX,x
        tax
        lda #5
        jsr newobjy
        rts

; fin del patrón
nextstg:
        jsr atkend
        lda #0
        sta e0x
        sta e1x
        ldx #MAXO-1         ; desaparecen orbes y refuerzos
@o:     lda OT,x
        beq @on
        cmp #3
        beq @on
        cmp #4
        beq @on
        cmp #14
        beq @on
        lda #5
        sta OT,x
        lda #0
        sta OTM,x
        sta OPAT,x
@on:    dex
        bpl @o
        lda #10
        sta shake
        lda bstg
        cmp #2
        beq @fin
        inc bstg
        lda #4
        sta bst
        lda #0
        sta bsub
        lda #60
        sta btmr
        lda #3              ; entre patrones, una cápsula de casco o de torpedo
        sta pcap
        lda bstg
        and #1
        bne @c
        inc pcap
@c:     lda #120
        sta pcx
        lda #1
        sta pcb
        rts
@fin:   lda #6
        sta bst
        lda #<240
        sta btmr
        lda #0
        sta btmr+1
        lda bx
        sta btx
        rts

; cambio de patrón: pausa; si cambia de vista (K-88 da la vuelta), sale, se redibuja y vuelve
bcambio:
        lda bsub
        bne @s1
        dec btmr
        bne @r
        ldx bstg
        lda GVISTA,x
        cmp bvis
        beq @ld
        lda #0
        sta btx
        lda #2
        sta bspd
        lda #1
        sta bsub
@r:     rts
@s1:    cmp #1
        bne @s2
        jsr bmove
        lda bx
        bne @r
        ldx bstg
        lda GVISTA,x
        sta bvis
        ldx #15             ; limpia y dibuja la otra vista
@cl:    txa
        clc
        adc #2
        jsr bring
        ldy #JW-1
        lda #0
@cc:    sta (dst),y
        dey
        bpl @cc
        dex
        bpl @cl
        jsr bdraw
@ld:    jsr stgload
        lda #2
        sta bsub
        rts
@s2:    jsr bmove
        lda bx
        cmp btx
        bne @r
        lda #3
        sta bst
        rts

; ===============================================================
; ATAQUES: el guion del patrón los encadena
ataque: lda aclk            ; reloj del ataque
        clc
        adc #1
        sta aclk
        bcc @a
        inc aclk+1
@a:     lda atm             ; duración / 2
        beq @next
        lda aclk
        and #1
        bne @run
        dec atm
@run:   lda atk
        asl a
        tay
        lda ATJ,y
        sta src
        lda ATJ+1,y
        sta src+1
        jmp (src)
@next:  jsr atkend
        ldx bstg
        lda GUL,x
        sta src
        lda GUH,x
        sta src+1
        ldy gi
        lda (src),y
        bne @g
        tay
        sty gi
        lda (src),y
@g:     sta atk
        iny
        lda (src),y
        sta atm
        iny
        sty gi
        lda #0
        sta aclk
        sta aclk+1
        sta bmt
        sta plate
        sta RKT
        sta RKT+1
        sta RKT+2
        sta RKT+3
        lda bhome
        sta btx
        lda #1
        sta bspd
        rts
; deja el campo limpio al terminar un ataque
atkend: jsr bkrest
        lda plate
        beq @r
        jsr unplate
@r:     lda atk
        cmp #6
        bne @x
        jsr unplate
@x:     lda #0
        sta platef
        sta plate
        rts
ATJ:    .word atnada, atpunt, atorbe, atref, atcarr, atcomp, atlluv, atcorr, atemb, atbarr, atabn, atnada
atnada: rts

; boca de fuego Y -> tmp = x, tmp+1 = y (C=1 si está fuera de la pantalla)
muzzle: lda MZY,y
        sta tmp+1
        lda bxl
        clc
        adc MZX,y
        bcs @x
        sec
        sbc #4
        cmp #212
        sta tmp
@x:     rts

; 1 · PUNTERÍA: balas apuntadas, bocas alternas
atpunt: ldx dif
        lda DAIM,x
        sta tmp+6
        lda aclk
        beq @r
@m:     cmp tmp+6           ; ¿múltiplo?
        bcc @r2
        sbc tmp+6
        jmp @m
@r2:    cmp #0
        bne @r
        inc mzk
        lda mzk
        and #1
        tay
        jsr muzzle
        bcs @r
        lda #$FD
        sta tmp+3
        ldx #0
        lda shipy
        clc
        adc #5
        cmp tmp+1
        beq @g
        ldx #1
        bcs @g
        ldx #$FF
@g:     ldy tmp+1
        lda tmp
        jsr fireb
        bcs @r
        jmp sfxtur
@r:     rts

; 2 · ORBES a la deriva
atorbe: ldx dif
        lda DORB,x
        sta tmp+6
        lda aclk
@m:     cmp tmp+6
        bcc @q
        sbc tmp+6
        jmp @m
@q:     cmp #0
        bne @r
        inc mzk
        lda mzk
        and #1
        clc
        adc #1
        tay
        jmp borb
@r:     rts
borb:   jsr muzzle
        bcs @r
        ldx tmp
        ldy tmp+1
        lda #7
        sty tmp+2
        jsr newobjy
        bcs @r
        lda #$FE
        sta ODX,x
        lda shipy
        cmp tmp+2
        lda #1
        bcs @d
        lda #$FF
@d:     sta ODY,x
@r:     rts

; 3 · REFUERZOS: enemigos de la fase desde la silueta del jefe
atref:  lda aclk
        and #63
        cmp #20
        bne @r
        lda aclk
        rol a
        rol a
        rol a
        and #3
        tay
        lda CRBAND,y
        sta tmp+2
        lda aclk
        and #64
        beq @a
        ldx bstg
        lda REFT,x
        jmp @b
@a:     lda REFT+3
@b:     sta tmp+3
        lda bxl
        clc
        adc #8
        cmp #212
        bcc @c
        lda #211
@c:     tax
        ldy tmp+2
        lda tmp+3
        jsr newobj
        bcs @r
        lda #212            ; (por si el tipo usa ODX como parada)
        sec
        sbc #40
        sta ODX,x
        jmp sfxtur
@r:     rts
CRBAND: .byte 1,3,0,2

; 4 · CARRIL: marca las dos filas de la nave y las quema
atcarr: lda bmt
        bne @s
        lda atm             ; no empieza otro si no da tiempo
        cmp #38
        bcc @r
        lda shipy
        clc
        adc #2
        sec
        sbc #42
        lsr a
        lsr a
        lsr a
        cmp #2
        bcs @lo
        lda #2
@lo:    cmp #17
        bcc @hi
        lda #16
@hi:    sta beamr
        jsr sfxson
@s:     inc bmt
        lda bmt
        cmp dbwarn
        bcs @f
        and #4
        beq @bk
        lda #$46
        bne bband
@bk:    jmp bband0
@f:     bne @f1
        jsr sfxtur
@f1:    lda dbwarn
        clc
        adc #20
        cmp bmt
        bcc @end
        lda bmt
        and #2
        beq @c1
        lda #$0E
        bne @c2
@c1:    lda #$2C
@c2:    jsr bband
        ldy beamr
        jsr rayhit
        bcs @hit
        ldy beamr
        iny
        jsr rayhit
        bcc @r
@hit:   jmp hitship
@end:   lda #0
        sta bmt
        jmp bband0
@r:     rts
bband:  ldy beamr
        sta TBK,y
        sta TBK+32,y
        iny
        sta TBK,y
        sta TBK+32,y
        rts
bband0: ldy beamr
        jsr rayoff
        iny
        jmp rayoff

.if USA_COMP
; 5 · COMPUERTAS: aviso rojo; se cierran las filas salvo un carril; se mantienen y se abren
atcomp: lda aclk
        cmp #1
        bne @c0
        lda RANDOM
        and #3
        cmp #3
        bcc @ln
        lda #1
@ln:    sta lane
        lda #1
        sta platef
@c0:    lda aclk
        cmp dunpl
        bcs @late
        cmp dbwarn
        bcs @steps
        and #7
        bne @r
        jsr siren1
        lda aclk            ; aviso: destellan las filas que se van a cerrar
        and #8
        beq @red
        jmp bkrest
@red:   lda #$42
        sta tmp+3
        jmp lanecol
@steps: bne @s0
        jsr bkrest
@s0:    lda aclk
        sec
        sbc dbwarn
        cmp dbstep8
        bcs @r
@m:     cmp dbstep
        bcc @mm
        sbc dbstep
        jmp @m
@mm:    cmp #0
        bne @r
        inc plate
        lda plate
        cmp #7
        bcs @r
        jsr siren1
        lda lane
        asl a
        asl a
        sta tmp+6
        asl a
        clc
        adc tmp+6
        sta tmp+6
        lda plate
        asl a
        clc
        adc tmp+6
        tax
        lda LANEROWS-2,x
        beq @j1
        pha
        lda LANEROWS-1,x
        sta tmp+6
        pla
        jsr fillrow
@j1:    lda tmp+6
        beq @r
        jmp fillrow
@late:  bne @r
        jsr unplate
        lda #0
        sta plate
        sta platef
@r:     rts
; color tmp+3 en las 10-11 filas que se cierran
lanecol:
        lda lane
        asl a
        asl a
        sta tmp+6
        asl a
        adc tmp+6
        tax
        ldy #12
@l:     lda LANEROWS,x
        beq @n
        sty tmp+6
        tay
        lda tmp+3
        sta TBK,y
        sta TBK+32,y
        ldy tmp+6
@n:     inx
        dey
        bne @l
        rts
; columna del anillo que corresponde al byte 0 de la ventana, en tmp+7
wcol:   lda bx
        lsr a
        lsr a
        sta tmp+7
        rts
; A = fila: placas desde el borde izquierdo hasta el jefe (respeta lo que haya)
fillrow:
        tax
        lda FILLEND,x
        sta tmp+4
        lda PLATER,x
        sta tmp+3
        jsr wrow
        ldy #3
@f:     cpy tmp+4
        bcs @x
        lda (dst),y
        bne @n
        lda tmp+3
        sta (dst),y
@n:     iny
        bne @f
@x:     rts
.else
atcomp  = atnada
.endif
.if USA_COMP .or USA_LLUV
; dst = fila X del anillo, en el byte 0 de la ventana
wrow:   txa
        jsr bring
        lda bx
        lsr a
        lsr a
        clc
        adc dst
        sec
        sbc #48
        sta dst
        rts
; quita placas y rocas: filas 2-17 a la izquierda del jefe
unplate:
        ldx #2
@l:     lda FILLEND,x
        sta tmp+4
        jsr wrow
        ldy #0
        tya
@c:     cpy tmp+4
        bcs @nx
        sta (dst),y
        iny
        bne @c
@nx:    inx
        cpx #18
        bcc @l
        rts
.else
unplate = atnada
.endif
bkrest: ldx #2
@b:     lda CBK,x
        sta TBK,x
        sta TBK+32,x
        inx
        cpx #18
        bne @b
        rts

.if USA_LLUV
; 6 · LLUVIA: bloques que caen; avisan parpadeando arriba
atlluv: ldx #3
@k:     stx tmp+6
        jsr rock
        ldx tmp+6
        dex
        bpl @k
        rts
rock:   lda RKT,x
        bne @live
        lda atm             ; las últimas no nacen
        cmp #44
        bcc @r
        lda aclk
        and #31
        sta tmp
        txa
        asl a
        asl a
        asl a
        cmp tmp
        bne @r
        lda RANDOM
        and #31
        clc
        adc #4
        cmp #JK-2
        bcs @r
        sta RKC,x
        lda #2
        sta RKR,x
        lda #1
        sta RKT,x
@r:     rts
@live:  inc RKT,x
        lda RKT,x
        cmp #30
        bcs @fall
        and #4
        beq rkoff
        jmp rkon
@fall:  ldy dif             ; una fila cada 8 cuadros (ABISAL: cada 4)
        bne @f4
        and #7
        jmp @f5
@f4:    and #3
@f5:    cmp #0
        bne @r
        jsr rkoff
        ldx tmp+6
        inc RKR,x
        lda RKR,x
        cmp #18
        bcc rkon
        lda #0
        sta RKT,x
        rts
rkon:   ldy RKR,x
        lda ROCKL,y
        sta tmp+2
        lda ROCKR,y
        jmp rkput
rkoff:  lda #0
        sta tmp+2
rkput:  sta tmp+3
        lda RKC,x
        pha
        lda RKR,x
        tax
        jsr wrow
        pla
        tay
        lda tmp+2
        sta (dst),y
        iny
        lda tmp+3
        sta (dst),y
        rts

.else
atlluv  = atnada
.endif
; 7 · CORRIENTE: aviso con el fondo; después empuja hacia el jefe y, por tramos, arriba o abajo
atcorr: lda aclk+1
        bne @on
        lda aclk
        cmp dbwarn
        bcs @on
        and #7
        bne @r
        jsr siren1
@on:    lda aclk            ; franjas que corren hacia el jefe mientras dura
        lsr a
        lsr a
        and #3
        sta tmp+2
        ldx #17
@l:     txa
        clc
        adc tmp+2
        and #3
        bne @n
        lda CBK,x
        clc
        adc #4
        bne @p
@n:     lda CBK,x
@p:     sta TBK,x
        sta TBK+32,x
        dex
        cpx #1
        bne @l
        lda aclk+1
        bne @pull
        lda aclk
        cmp dbwarn
        bcc @r
@pull:  lda shipst
        cmp #1
        beq @r
        lda aclk
        and #1
        bne @r
        lda shipx
        clc
        adc #30
        cmp bxl
        bcs @v
        inc shipx
@v:     lda aclk
        and #64
        beq @dn
        lda shipy
        cmp #62
        bcc @r
        dec shipy
        rts
@dn:    lda shipy
        cmp #176
        bcs @r
        inc shipy
@r:     rts

; 8 · EMBESTIDA: tiembla, se lanza y vuelve
atemb:  lda aclk+1
        bne @r
        lda aclk
        cmp #48
        bcs @go
        and #7
        bne @t
        jsr siren1
@t:     lda aclk            ; toma carrerilla temblando (nunca enseña el corte de su borde derecho)
        and #4
        lsr a
        clc
        adc bhome
.if FASE = 1
        ldx bvis
        beq @t1
.endif
        sec
        sbc #36
@t1:    sta btx
        lda #2
        sta bspd
@r:     rts
@go:    cmp #112
        bcs @bk
        lda #RAMD
.if FASE = 1
        ldx bvis
        beq @g1
        lda #24
@g1:
.endif
        clc
        adc bhome
        sta btx
        lda #4
        sta bspd
        rts
@bk:    lda bhome
        sta btx
        lda #2
        sta bspd
        rts
.if FASE = 1
RAMD    = 80
.else
RAMD    = 12
.endif

; 9 · BARRIDO: el jefe avanza y retrocede despacio soltando orbes
atbarr: lda aclk
        and #127
        cmp #64
        bcc @a
        lda bhome
        sec
        sbc #36
        jmp @b
@a:     lda bhome
        clc
        adc #12
@b:     sta btx
        lda atm             ; al final, a casa
        cmp #30
        bcs @c
        lda bhome
        sta btx
@c:     jmp atorbe

; 10 · ABANICO: dos balas en diagonal y un orbe por el centro
atabn:  lda aclk
        and #63
        cmp #24
        bne @r
        ldy #1
        jsr muzzle
        bcs @r
        lda #$FD
        sta tmp+3
        lda tmp
        ldy tmp+1
        ldx #$FF
        jsr fireb
        bcs @r
        lda #$FD
        sta tmp+3
        lda tmp
        ldy tmp+1
        ldx #1
        jsr fireb
        jsr sfxtur
        ldy #1
        jmp borb
@r:     rts

; ===============================================================
; derrota: destellos, explosiones por todo el cuerpo y desmoronamiento fila a fila
bdead:  jsr bmove
        dec btmr
        bne @g
        jsr bkrest
        lda #$00
        ldx #$50
        jsr addsc
        lda #9
        sta bst
        rts
@g:     lda #1
        sta platef          ; (no reaparece nadie en mitad de la explosión)
        lda btmr
        cmp #204
        bcc @nf
        and #7
        bne @f2
        ldx #2
        lda #$0C
@fw:    sta TBK,x
        sta TBK+32,x
        inx
        cpx #18
        bne @fw
        beq @ex
@f2:    cmp #4
        bne @ex
        jsr bkrest
        jmp @ex
@nf:    cmp #176
        bcs @ex
        and #7
        bne @ex
        lda #176
        sec
        sbc btmr
        lsr a
        lsr a
        lsr a
        cmp #JH
        bcs @ex
        adc #JR
        jsr bring
        ldy #JW-1
        lda #0
@rc:    sta (dst),y
        dey
        bpl @rc
        jsr sfxexpl
@ex:    lda btmr
        and #1
        bne @r
        lda RANDOM
        and #63
        clc
        adc bxl
        bcs @r
        cmp #212
        bcs @r
        tax
        lda RANDOM
        and #127
.if FASE = 1
        lsr a
.endif
        clc
        adc #42+8*JR
        tay
        lda #5
        jsr newobjy
        bcs @r
        jmp sfxexpl
@r:     rts
