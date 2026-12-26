; ===============================================================
; NÚCLEO: arranque, páginas de texto, partida, nave, colisiones
; ===============================================================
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
        sta AUDCTL
        sta shown
        sta ready
        sta cheat
        sta gmode
        sta scroll
        sta mdrop
        sta siren
        sta bst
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
@pm:    lda P_HISC
        sta hisc
        lda P_HISC+1
        sta hisc+1
        lda P_HISC+2
        sta hisc+2
        lda P_CHEAT
        sta cheat
        lda #3
        sta SKCTL
        lda #$21
        sta GPRIOR
        lda #$5F
        sta SIZEM
        jsr sndoff
        lda #<dli
        sta VDSLST
        lda #>dli
        sta VDSLST+1
        lda #7
        ldy #<vbi
        ldx #>vbi
        jsr SETVBV
        lda #$FF
        sta NOCLIK          ; el teclado, sin chasquido
        lda #$40
        sta NMIEN
        lda #1
        sta trig
        lda P_CHAIN
        beq newgame
        lda #0
        sta P_CHAIN
        lda P_SCORE
        sta score
        lda P_SCORE+1
        sta score+1
        lda P_SCORE+2
        sta score+2
        lda P_LIVES
        sta lives
        lda P_POWER
        sta power
        lda P_INTEG
        bne @i
        lda #3
@i:     sta integ
        lda P_SONAR
        sta sonar
        lda P_NXL
        bne @n
        lda #3
@n:     sta nxl
        jmp phasego
newgame:
        lda #0
        sta score
        sta score+1
        sta score+2
        sta sonar
        ldx dif
        lda DLIVES,x
        sta lives
        lda #3
        sta integ
        sta nxl
        lda #1
.ifdef POTENCIA
        lda #POTENCIA
.endif
        sta power
phasego:
        jsr setdif
        lda #0
        sta hvc
        sta michi
        lda #<PG_CARD
        ldx #>PG_CARD
        ldy #5
        jsr pagina
        jsr setgame
; ---------------------------------------------------------------
gloop:  lda frame           ; si la vuelta anterior se pasó un poco, sigue sin esperar: el retraso no cuesta un cuadro entero
        cmp lastf
        beq gloop
        sec
        sbc lastf
        cmp #2
        bcc @t
        inc lag
@t:     lda frame
        sta lastf
        lda CONSOLX         ; START: pausa
        and #1
        bne @np
        jsr pausa
@np:    jsr toque
        jsr ship
        jsr shots
        lda state
        cmp #ST_BOSS
        beq @b
        jsr spawner
        lda arena
        beq @n
        jsr bossstart
        jmp @n
@b:     jsr boss
@n:
.if FASE = 2
        lda state
        cmp #ST_BOSS
        beq @pu
        jsr barrera
        jmp @d
@pu:
.endif
        jsr pulse
@d:
.if FASE = 1 .or FASE = 5
        jsr rayfix
.endif
        jsr capsule
        jsr objects
        jsr crash
        jsr ebull
.if FASE = 4
        jsr restos          ; RESTOS ANIMADOS: choca un módulo en los cuadros pares y el otro en los impares
        jsr collide
        jsr restos2
.else
        jsr collide
.endif
        jsr render
        jsr hud
        lda shipst
        cmp #1
        bne @ok
        lda shiptm
        bne @ok
        lda lives
        bne @resp
        jmp gameover
@resp:  lda platef          ; no reaparece entre compuertas
        bne @ok
        jsr respawn
@ok:    lda bst
        cmp #9
        bne gloop
        jmp cleared

pausa:  lda scroll          ; el decorado lo mueve la VBI: también se para
        pha
        lda #0
        sta scroll
        sta mplay
        ldx #7
@q:     sta AUDF1,x
        dex
        bpl @q
        ldx #39
@m:     lda TXPAU,x
        sta HUDBOT,x
        dex
        bpl @m
@a:     lda CONSOLX
        and #1
        beq @a
@b:     jsr waitfr
        lda CONSOLX
        and #1
        beq @c
        lda STRIG0
        bne @b
@c:     lda CONSOLX
        and #1
        beq @c
        lda #1
        sta mplay
        pla
        sta scroll
        jsr hudbot
        lda #0
        sta tapn            ; el FIRE que quita la pausa no cuenta como toque
        lda frame
        sta lastf
        rts
TXPAU:  .repeat 17
        .byte 0
        .endrepeat
        .byte 16,1,21,19,1
        .repeat 18
        .byte 0
        .endrepeat

; ===============================================================
; PÁGINA DE TEXTO letra a letra. A/X = página, Y = segundos de espera al final
;   FIRE completa el texto y luego pasa; START la salta entera
pagina: sta ptr
        stx ptr+1
        sty tmp+6
        lda #$40
        sta NMIEN
        lda #0
        sta SDMCTL
        sta gmode
        sta scroll
        jsr waitfr
        jsr clrpm
        lda #0
        sta ready
        ldx #1
@lh:    sta LHP0,x
        sta LHM0,x
        sta LHM1,x
        sta LHM2,x
        sta LHM3,x
        dex
        bpl @lh
        tax
@cl:    sta RING,x
        sta RING+$100,x
        sta RING+$200,x
        sta RING+$300,x
        inx
        bne @cl
        ldy #19
@tt:    lda (ptr),y
        sta RING,y
        dey
        bpl @tt
        ldx #PGDLE-PGDL-1
@dl:    lda PGDL,x
        sta DLBUF,x
        dex
        bpl @dl
        lda #CHHI_FONT
        sta CHBAS
        lda #$46
        sta COLOR0
        lda #$0E
        sta COLOR1
        lda PGCOL
        sta COLOR2
        lda #0
        sta COLOR4
        sta GRACTL
        sta HPOSP2
        sta HPOSP3
        lda #<DLBUF
        sta SDLSTL
        lda #>DLBUF
        sta SDLSTL+1
        lda #$22
        sta SDMCTL
        lda ptr
        clc
        adc #20
        sta ptr
        bcc @p
        inc ptr+1
@p:     lda #<(RING+40)
        sta dst
        lda #>(RING+40)
        sta dst+1
        lda #0
        sta tmp+5           ; columna
        sta tmp+7           ; 1 = sin esperar entre letras
        lda #1
        sta trig
@ch:    ldy #0
        lda (ptr),y
        inc ptr
        bne @c0
        inc ptr+1
@c0:    cmp #129
        beq @end
        cmp #128
        beq @nl
        cmp #130
        beq @sc
        cmp #64
        bcc @let
        and #63             ; sangría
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
        lda tmp+5           ; tecleo del teletipo
        and #1
        bne @nt
        ldx #3
        lda #7
        jsr sfx
@nt:    jsr @key
        bcs @x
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
        jsr putbcd
        pla
        sta dst+1
        pla
        sta dst
        jmp @ch
@end:   jsr sfxson
@es:    lda #60
        sta tmp+4
@ew:    jsr waitfr
        lda CONSOLX
        and #1
        beq @x
        jsr fireedge
        bcs @x
        dec tmp+4
        bne @ew
        dec tmp+6
        bne @es
@x:     lda CONSOLX
        and #1
        beq @x
        lda #0
        sta SDMCTL
        jmp waitfr
@key:   lda CONSOLX
        and #1
        beq @ks
        jsr fireedge
        bcc @kn
        lda #1
        sta tmp+7
        clc
@kn:    rts
@ks:    sec
        rts
PGDL:   .byte $70,$70,$70,$47,<RING,>RING,$70,$42,<(RING+40),>(RING+40)
        .repeat 16
        .byte $02
        .endrepeat
        .byte $41,<DLBUF,>DLBUF
PGDLE:
PGCOL:  .byte ($92-$92)+PGC
.if FASE = 1
PGC     = $92
.elseif FASE = 2
PGC     = $20
.elseif FASE = 3
PGC     = $B0
.elseif FASE = 4
PGC     = $50
.else
PGC     = $60
.endif

dison:  lda #<DLBUF
        sta SDLSTL
        lda #>DLBUF
        sta SDLSTL+1
        lda #3
        sta GRACTL
        lda #$3E
        sta SDMCTL
        jsr waitfr
        jsr waitfr
        lda #$C0
        sta NMIEN
        rts

; ===============================================================
; DLI: una por fila. El juego de caracteres y el fondo van precalculados (dch, dbk): así da tiempo a
;      escribirlos justo al acabar la última línea de la fila anterior
dli:    pha
        lda dch
        sta WSYNC
        sta CHBASE
        lda dbk
        sta COLBK
        txa
        pha
        ldx dlin
        lda TX2,x
        sta HPOSP2
        lda TX3,x
        sta HPOSP3
        lda TC2,x
        sta COLPM2
        lda TC3,x
        sta COLPM3
        lda TS2,x
        sta SIZEP2
        lda TS3,x
        sta SIZEP3
        lda TMODE,x
        beq @x
        lda TPF0,x
        sta COLPF0
        lda TPF1,x
        sta COLPF1
        lda TPF2,x
        sta COLPF2
        lda TPF3,x
        sta COLPF3
        lda TX0,x
        sta HPOSP0
        lda TX1,x
        sta HPOSP1
        lda TC0,x
        sta COLPM0
        lda TC1,x
        sta COLPM1
@x:     inx
        stx dlin
        lda TCH,x
        sta dch
        lda TBK,x
        sta dbk
        pla
        tax
        pla
        rti

; ===============================================================
vbi:    cld
        lda #0
        sta ATRACT
        inc frame
        lda ready
        beq @nr
        lda rb
        sta shown
        lda #0
        sta ready
@nr:    ldx shown
        lda PMPAGE,x
        sta PMBASE
        ldy BANK,x
        sty dlin
        lda TCH,y
        sta dch
        lda TBK,y
        sta dbk
        lda LHP0,x
        sta HPOSP0
        clc
        adc #6
        sta HPOSP1
        lda #0
        sta HPOSP2
        sta HPOSP3
        lda LHM0,x
        sta HPOSM0
        lda LHM1,x
        sta HPOSM1
        lda LHM2,x
        sta HPOSM2
        lda LHM3,x
        sta HPOSM3
        lda gmode
        beq @snd
        lda state
        cmp #ST_BOSS
        bne @lv
        jsr bvbi
        jmp @snd
@lv:    lda scroll
        beq @hs
        lda frame
        and #1
        bne @hs
        inc camx
        bne @c1
        inc camx+1
@c1:    lda camx
        and #3
        bne @hs
        inc coarse
        bne @c2
        inc coarse+1
@c2:    jsr newcol
@hs:    lda camx
        and #3
        sta fine
        eor #3
        sta HSCROL
@snd:   jsr mus
        jsr sound
        jmp XITVBV
; jefe: la pantalla se mueve con bx (16 filas; techo y suelo quietos)
bvbi:   lda bwide
        beq @r
        lda bx
        and #3
        sta fine
        eor #3
        sta HSCROL
        lda #227
        sec
        sbc bx
        sta bxl
        lda bx
        lsr a
        lsr a
        sta vt
        ora #128
        sta vt+1
        ldx #2
        ldy #14
@l:     lda vt
        sta DLBUF,y
        sta ROWLL,x
        inx
        lda vt+1
        sta DLBUF+3,y
        sta ROWLL,x
        inx
        tya
        clc
        adc #6
        tay
        cpx #18
        bne @l
@r:     rts
bwide:  .byte 0

; ===============================================================
setgame:
        lda #$40
        sta NMIEN
        lda #0
        sta SDMCTL
        sta bwide
        jsr waitfr
        jsr clrpm
        jsr clrtab
        lda #0
        ldx #MAXO-1
@o:     sta OT,x
        dex
        bpl @o
        ldx #2*MAXO-1
@s:     sta SDY,x
        dex
        bpl @s
        ldx #7
@sl:    sta PHPT,x
        sta PST,x
        dex
        bpl @sl
        ldx #1
@lh:    sta SHY,x
        sta LHP0,x
        sta LHM0,x
        sta LHM1,x
        sta LHM2,x
        sta LHM3,x
        dex
        bpl @lh
        sta camx
        sta camx+1
        sta coarse
        sta coarse+1
        sta fine
        sta arena
        sta wv
        sta spn
        sta spk
        sta pcap
        sta pcrow
        sta bst
        sta s0x
        sta sal
        sta e0x
        sta e1x
        sta ready
        sta shown
        sta siren
        sta lag
        sta gtm
        sta genoff
        sta shake
        sta platef
        sta hmt
        sta bx
        sta eyefl
        sta rrot
        sta tapn
        sta onda
        lda #$FF
        sta CH
        lda #0
        lda #SOLID0_N
        sta solid0
        ldx #19
@bk:    lda BKG,x
        sta CBK,x
        dex
        bpl @bk
        ldx #4
@pc:    lda PHCOL,x
        sta CPH,x
        dex
        bpl @pc
        lda #<MAPQ0
        sta mq0
        lda #>MAPQ0
        sta mq0+1
        lda #<MAPQ1
        sta mq1
        lda #>MAPQ1
        sta mq1+1
        lda #<MAPQ2
        sta mq2
        lda #>MAPQ2
        sta mq2+1
        lda #<MAPQ3
        sta mq3
        lda #>MAPQ3
        sta mq3+1
        lda #$FF
        sta colidx
        sta colidx+1
@ic:    jsr newcol
        lda colidx
        cmp #47
        bne @ic
        lda #ST_PLAY
        sta state
        jsr mkdl
        lda #<CHROWN
        ldx #>CHROWN
        jsr gtabs
        jsr hudinit
        lda #CHHI_FONT
        sta CHBAS
        lda #$0E
        sta COLOR1
        lda #$02
        sta COLOR2
        lda #0
        sta COLOR4
        lda #64
        sta shipx
        lda #118
        sta shipy
        lda #2
        sta shipst
        lda #120
        sta shiptm
        lda #ST_PLAY
        sta state
        lda #1
        sta gmode
        sta scroll
.ifdef JEFEYA
        sta arena
        lda #0
        sta scroll
.endif
        lda #0
        jsr musstart
        jsr render
        jmp dison

; lista de pantalla del campo
mkdl:   ldx #0
        lda #$70
        sta DLBUF
        sta DLBUF+1
        sta DLBUF+2
        lda #$C2
        sta DLBUF+3
        lda #<HUDTOP
        sta DLBUF+4
        lda #>HUDTOP
        sta DLBUF+5
        lda #$10
        sta DLBUF+6
        ldx #7
        ldy #0
@dl:    lda #$D4
        sta DLBUF,x
        inx
        tya
        and #1
        beq @lo
        lda #128
@lo:    sta DLBUF,x
        sta ROWLL,y
        inx
        tya
        lsr a
        clc
        adc #>RING
        sta DLBUF,x
        sta ROWLH,y
        inx
        iny
        cpy #20
        bne @dl
        lda #$10
        sta DLBUF,x
        inx
        lda #$42
        sta DLBUF,x
        inx
        lda #<HUDBOT
        sta DLBUF,x
        inx
        lda #>HUDBOT
        sta DLBUF,x
        inx
        lda #$41
        sta DLBUF,x
        inx
        lda #<DLBUF
        sta DLBUF,x
        inx
        lda #>DLBUF
        sta DLBUF,x
        rts

; tablas de los dos bancos: A/X = juego de caracteres por fila; colores CBK y CPH
gtabs:  sta src
        stx src+1
        ldx #0
        jsr gtab
        ldx #32
gtab:   stx tmp
        ldy #0
@r:     lda CBK,y
        sta TBK,x
        lda (src),y
        sta TCH,x
        lda #BULCOL
        sta TC2,x
        sta TC3,x
        lda #0
        sta TMODE,x
        inx
        iny
        cpy #20
        bne @r
        lda #BULCOL
        sta TC2,x
        sta TC3,x
        lda #0
        sta TBK,x
        lda #CHHI_FONT
        sta TCH,x
        ldx tmp
        lda #1
        sta TMODE,x
        sta TMODE+20,x
        lda CPH
        sta TPF0,x
        lda CPH+1
        sta TPF1,x
        lda CPH+2
        sta TPF2,x
        lda CPH+3
        sta TPF3,x
        lda #$0E
        sta TPF1+20,x
        lda #$02
        sta TPF2+20,x
        rts

; PF3 late cada 16 cuadros; destella en blanco cuando el jefe recibe daño
pulse:  lda eyefl
        beq @p
        dec eyefl
        lda #$0E
        bne @s
@p:     lda frame
        and #16
        beq @a
        lda CPH+4
        bne @s
@a:     lda CPH+3
@s:     sta TPF3
        sta TPF3+32
        rts

.if FASE = 2
; BARRERA ELÉCTRICA: ciclo de 160: 72 apagada, 32 aviso, 56 encendida. El generador la apaga del todo
barrera:
        ldx #NGEY-1
@f:     lda GEYCL,x
        sec
        sbc coarse
        sta tmp
        lda GEYCH,x
        sbc coarse+1
        bne @nf
        lda tmp
        cmp #46
        bcc @fd
@nf:    dex
        bpl @f
        lda #0
        sta genoff
        beq @off
@fd:    lda genoff
        bne @off
        inc gtm
        lda gtm
        cmp #160
        bcc @g
        lda #0
        sta gtm
@g:     cmp #72
        bcc @off
        cmp #104
        bcs @on
        and #4
        beq @off
        lda #$A8
        bne @set
@off:   lda #$A2
        bne @set
@on:    pha
        jsr gcoll
        pla
        and #4
        beq @o1
        lda #$0E
        bne @set
@o1:    lda #$AC
@set:   sta TPF3
        sta TPF3+32
        rts
gcoll:  lda shipst
        bne @x
        ldx #NGEY-1
@l:     lda GEYCL,x
        sec
        sbc coarse
        sta tmp
        lda GEYCH,x
        sbc coarse+1
        bne @n
        lda tmp
        cmp #46
        bcs @n
        asl a
        asl a
        clc
        adc #35
        sec
        sbc fine
        sta tmp
        lda shipx
        clc
        adc #11
        cmp tmp
        bcc @n
        lda tmp
        clc
        adc #2
        cmp shipx
        bcc @n
        jmp hitship
@n:     dex
        bpl @l
@x:     rts
.endif

; ===============================================================
; nave
ship:   lda shipst
        cmp #1
        bne @alive
        dec shiptm
        rts
@alive: lda STICK0
        lsr a
        bcs @nu
        ldx shipy
        pha
        lda state
        cmp #ST_BOSS
        beq @ub
        pla
        cpx #SHIPYMIN
        bcc @nu
        bcs @u2
@ub:    pla
        cpx #48
        bcc @nu
@u2:    dec shipy
        dec shipy
@nu:    lsr a
        bcs @nd
        ldx shipy
        cpx #189
        bcs @nd
        inc shipy
        inc shipy
@nd:    lsr a
        bcs @nl
        ldx shipx
        cpx #51
        bcc @nl
        dec shipx
        dec shipx
@nl:    lsr a
        bcs @nr
        ldx shipx
        cpx #176
        bcs @nr
        inc shipx
        inc shipx
@nr:    lda shipst
        cmp #2
        bne @r
        dec shiptm
        bne @r
        lda #0
        sta shipst
@r:     rts

respawn:
        lda #56
        sta shipx
        ldx #0
@try:   lda RESPY,x
        sta shipy
        jsr shipsolid
        bcc @ok
        inx
        cpx #7
        bne @try
@ok:    lda #2
        sta shipst
        lda #200            ; más de 3 segundos invulnerable
        sta shiptm
        lda #3
        sta integ
        lda #1
        sta hudd
        rts
RESPY:  .byte 118,102,134,86,150,166,92

; C=1 si algún punto del casco toca sólido
shipsolid:
        stx tmp+5
        ldx #3
@l:     lda SSY,x
        clc
        adc shipy
        tay
        lda SSX,x
        clc
        adc shipx
        stx tmp+6
        jsr solidat
        bcs @x
        ldx tmp+6
        dex
        bpl @l
        clc
@x:     ldx tmp+5
        rts
SSX:    .byte 12,7,6,1
SSY:    .byte 6,8,3,6

; ===============================================================
; torpedos: MK-I (uno) · doble · penetración (doble que atraviesa blancos pequeños)
shots:  lda cool
        beq @c0
        dec cool
@c0:    lda s0x
        beq @fire
        clc
        adc #8
        cmp #212
        bcs @kill
        sta s0x
        ldx #2
@w:     lda SALB,x
        and sal
        beq @wn
        stx tmp+7
        ldy SYI,x
        lda s0y,y
        clc
        adc #3
        tay
        lda s0x
        clc
        adc #14
        jsr shotsol
        ldx tmp+7
        bcc @wn
        lda SALB,x
        eor #$FF
        and sal
        sta sal
@wn:    dex
        bpl @w
        lda sal
        bne @x
@kill:  lda #0
        sta s0x
        sta sal
@x:     rts
@fire:  lda shipst
        cmp #1
        beq @x
        lda STRIG0
        bne @x
        lda cool
        bne @x
        lda shipx
        clc
        adc #10
        sta s0x
        lda #6
        sta cool
        lda shipy
        clc
        adc #3
        sta s1y
        lda power
        cmp #2
        bcs @dob
        lda #2
        sta sal
        jmp sfxshot
@dob:   lda shipy
        sec
        sbc #1
        sta s0y
        clc
        adc #8
        sta s2y
        lda #5
        sta sal
        jmp sfxshot
SALB:   .byte 1,2,4
SYI:    .byte 0,s1y-s0y,s2y-s0y

; ¿decorado o jefe en (A, Y)? contra el jefe, el torpedo entra hasta la última parte de su fila
shotsol:
        sta tmp+2
        lda state
        cmp #ST_BOSS
        bne @n
        lda bwide
        beq @n
        lda tmp+2
        cmp bxl
        bcc @n
        sbc bxl
        sta tmp+3
        lda SHXL            ; tabla de la vista en uso
        sta src
        lda SHXH
        sta src+1
.if FASE = 1
        ldx bvis
        lda SHXL,x
        sta src
        lda SHXH,x
        sta src+1
.endif
        tya
        sec
        sbc #42
        lsr a
        lsr a
        lsr a
        tay
        lda tmp+3
        cmp (src),y
        rts
@n:     lda tmp+2
        jmp solidat

; ===============================================================
; colisiones
collide:
        lda s0x
        beq @ship
        ldx #2
@l:     lda SALB,x
        and sal
        beq @n
        stx tmp+3
        ldy SYI,x
        lda s0y,y
        clc
        adc #3
        sta tmp+1
        lda s0x
        sta tmp
        jsr shothit
        ldx tmp+3
        bcc @n
        lda SALB,x
        eor #$FF
        and sal
        sta sal
@n:     dex
        bpl @l
        lda sal
        bne @ship
        sta s0x
@ship:  lda shipst
        cmp #1
        bne *+3
        rts
        ldx #MAXO-1
@o:     ldy OT,x
        bne *+5
@jon:   jmp @on
        cpy #5
        beq @jon
        lda OX,x
        clc
        adc OWID,y
        sec
        sbc #2
        cmp shipx
        bcc @jon
        lda shipx
        clc
        adc #12
        cmp OX,x
        bcc @jon
        lda OY,x
        clc
        adc OHIT,y
        sec
        sbc #1
        cmp shipy
        bcc @jon
        lda shipy
        clc
        adc #8
        cmp OY,x
        bcc @jon
        cpy #3
        beq @capt
        cpy #4
        beq @capc
        cpy #14
        beq @caps
        cpy #12
        beq @mich
        lda shipst          ; invulnerable: los enemigos no le afectan
        bne @on
        lda OT,x
        jsr relray
        lda OHP,y
        cmp #4              ; los grandes no revientan al embestirlos
        bcs @big
        lda #5
        sta OT,x
        lda #0
        sta OTM,x
        sta OPAT,x
@big:   txa
        pha
        jsr hitship
        pla
        tax
        jmp @on
@capt:  jsr freeobj
        lda power
        cmp #3
        bcs @bon
        inc power
        jmp @pick
@capc:  jsr freeobj
        lda integ
        cmp #3
        bcs @bon
        inc integ
@pick:  lda #1
        sta hudd
        jsr sfxpick
        jmp @on
@caps:  jsr freeobj         ; carga el SONAR; si ya estaba lleno, 500 puntos
        lda sonar
        bne @bon
        inc sonar
        jmp @pick
@mich:  jsr freeobj         ; ¡Michi a bordo! casco entero y 5000 puntos
        lda #3
        sta integ
        inc michi
        txa
        pha
        lda #$00
        ldx #$50
        bne @b2
@bon:   txa
        pha
        lda #$00
        ldx #$05
@b2:    jsr addsc
        jsr sfxpick
        pla
        tax
@on:    dex
        bmi *+5
        jmp @o
        lda shipst
        bne @x
        lda e0x
        beq @e1
        sta tmp
        lda e0y
        sta tmp+1
        jsr bulship
        bcc @e1
        lda #0
        sta e0x
        jsr hitship
@e1:    lda e1x
        beq @wall
        sta tmp
        lda e1y
        sta tmp+1
        jsr bulship
        bcc @wall
        lda #0
        sta e1x
        jsr hitship
@wall:  lda shipst
        bne @x
        jsr shipsolid
        bcc @x
        jmp hitship
@x:     rts

; SONAR: la barra espaciadora, o dos toques cortos y seguidos de FIRE. Mantenerlo pulsado nunca cuenta:
; cada toque ha de durar menos de TOQUE cuadros y el segundo llegar antes de HUECO. Se lanza al soltar el segundo
TOQUE   = 10
HUECO   = 12
toque:  jsr ondas
        lda CH
        cmp #$FF
        beq @nk
        ldx #$FF
        stx CH
        and #$3F
        cmp #$21            ; barra
        beq @ya
@nk:    lda STRIG0
        bne @su
        lda tapn
        beq @r              ; sigue apretado desde antes, o ya no cuenta
        cmp #1
        beq @t1
        cmp #4
        beq @t1
        cmp #3
        beq @pri
        lda #4              ; empieza el segundo toque
        bne @pon
@pri:   lda #1              ; empieza el primero
@pon:   sta tapn
        lda #0
        sta tapt
        rts
@t1:    inc tapt            ; demasiado larga: es el disparo mantenido
        lda tapt
        cmp #TOQUE
        bcc @r
        lda #0
        sta tapn
@r:     rts
@seg:   lda #3
        sta tapn
@ya:    lda sonar
        beq @r
        lda shipst
        cmp #1
        beq @r
        lda #0
        sta sonar
        lda #1
        sta hudd
        jmp pulson
@su:    ldx tapn            ; suelto: 0/3 = en reposo · 1 = acaba el primer toque · 2 = esperando el segundo
        beq @re
        cpx #3
        beq @r
        cpx #4
        beq @seg
        cpx #2
        beq @t2
        inc tapn
        lda #0
        sta tapt
        rts
@t2:    inc tapt
        lda tapt
        cmp #HUECO
        bcc @r
@re:    lda #3
        sta tapn
        rts

; la onda sale de la fila de la nave y barre hacia arriba y hacia abajo, una fila por cuadro
ondas:  lda onda
        beq @r
        dec onda
        lda state           ; en el jefe las filas las lleva él: allí destella
        cmp #ST_BOSS
        beq @r
        lda #19
        sec
        sbc onda            ; distancia 0..18
        sta tmp
        lda ondf
        sec
        sbc tmp
        jsr @dos
        lda ondf
        clc
        adc tmp
@dos:   tay                 ; enciende la fila Y y apaga la anterior
        cpy #20
        bcs @ap
        lda onda
        beq @ap
        lda #$9E
        sta TBK,y
        sta TBK+32,y
@ap:    tya
        cmp ondf
        beq @r
        bcs @ab
        iny
        jmp @of
@ab:    cpy #200
        bcs @up
        dey
        jmp @of
@up:    iny
@of:    cpy #20
        bcs @r
        lda CBK,y
        sta TBK,y
        sta TBK+32,y
@r:     rts

; PULSO SÓNICO: limpia balas, minas y orbes, hunde lo pequeño y castiga lo grande (y las partes abiertas del jefe)
pulson: lda #0
        sta e0x
        sta e1x
        lda #20
        sta onda
        lda shipy
        sec
        sbc #38
        lsr a
        lsr a
        lsr a
        sta ondf
        ldx #3              ; aviso de sónar, por encima de los demás efectos
        lda #0
        sta SPRI,x
        jsr sfxson
        lda #5
        sta SPRI+3
        jsr sfxexpl
        lda #12
        sta shake
        lda state
        cmp #ST_BOSS
        bne @nj
        lda #14
        sta eyefl
        lda bst
        cmp #3
        bne @nj
        ldx #NP-1
@j:     lda PHPT,x
        beq @jn
        lda PST,x
        cmp #1
        bne @jn
        lda PTG,x
        cmp bgrp
        bne @jn
.if FASE = 1
        lda PTV,x
        cmp bvis
        bne @jn
.endif
        lda PHPT,x          ; hasta 8 torpedos de daño; el último golpe, siempre a mano
        sec
        sbc #8
        beq @j1
        bcs @j2
@j1:    lda #1
@j2:    sta PHPT,x
@jn:    dex
        bpl @j
@nj:
        ldx #MAXO-1
@l:     ldy OT,x
        beq @n
        cpy #3
        bcc @k
        cpy #6
        bcc @n
        cpy #12
        beq @n
        cpy #14
        beq @n
@k:     lda OHP,y
        cmp #4
        bcc @kill
        lda OH,x
        sec
        sbc #4
        beq @kill
        bcc @kill
        sta OH,x
        bcs @n
@kill:  stx tmp+3
        jsr killobj
        ldx tmp+3
@n:     dex
        bpl @l
        rts

; torpedo (tmp, tmp+1) contra enemigos y partes del jefe -> C=1 si se gasta
shothit:
        ldx #MAXO-1
@o:     ldy OT,x
        beq @jn
        cpy #3
        bcc @t
        cpy #6
        bcc @jn
        cpy #12
        beq @jn
        cpy #14
        bne @t
@jn:    jmp @n
@t:     lda OX,x
        sec
        sbc #16
        bcc @x1
        cmp tmp
        bcs @jn
@x1:    lda OX,x
        clc
        adc OWID,y
        cmp tmp
        bcc @jn
        lda OY,x
        sec
        sbc #2
        cmp tmp+1
        beq @y1
        bcs @jn
@y1:    lda OY,x
        clc
        adc OHIT,y
        adc #2
        cmp tmp+1
        bcc @jn
.if FASE = 3
        cpy #10             ; CRUSTÁCEO de cara: el caparazón rechaza el torpedo
        bne @no8
        lda OFX,x
        bne @no8
        jsr sfxclk
        sec
        rts
@no8:
.endif
        dec OH,x
        bne @h
        lda OHP,y
        pha
        lda tmp+3
        pha
        jsr killobj
        pla
        sta tmp+3
        pla
        cmp #4
        bcs @sp
        lda power           ; PENETRACIÓN: atraviesa los blancos pequeños
        cmp #3
        bcc @sp
        clc
        rts
@sp:    sec
        rts
@h:
.if FASE = 5
        cpy #1              ; FRAGMENTO PRISMÁTICO: al primer golpe cambia de rumbo
        bne @h2
        lda OS,x
        eor #1
        sta OS,x
@h2:
.endif
        jsr sfxhit
        sec
        rts
@n:     dex
        bmi *+5
        jmp @o
        jmp bparthit

; daño al Zarya: una unidad de integridad; sin integridad, se pierde el casco
hitship:
.ifdef PRUEBA
        rts
.endif
        lda cheat
        beq @nc
        rts
@nc:    lda shipst
        bne @r
        lda #1
        sta hudd
        lda #6
        sta shake
        dec integ
        beq @die
        lda #2
        sta shipst
        lda #96             ; 1,6 s invulnerable
        sta shiptm
        jmp sfxhit
@die:   lda #1
        sta shipst
        lda #56
        sta shiptm
        dec lives
        lda power
        cmp #2
        bcc @pw
        dec power
@pw:    lda #0
        sta s0x
        sta sal
        jmp sfxdeath
@r:     rts

; ===============================================================
; marcador
hudinit:
        ldx #39
@c:     lda TX_TOP,x
        sta HUDTOP,x
        dex
        bpl @c
hudbot: ldx #39
        lda state
        cmp #ST_BOSS
        beq @b
@c:     lda TX_BOT,x
        sta HUDBOT,x
        dex
        bpl @c
        bmi @x
@b:     lda TX_BJ,x
        sta HUDBOT,x
        dex
        bpl @b
@x:     lda #0
        sta hmt
        lda #1
        sta hudd
        rts

; mensaje A/X en la línea de abajo durante Y cuadros
hudsay: sta src
        stx src+1
        sty hmt
        ldy #39
@c:     lda (src),y
        sta HUDBOT,y
        dey
        bpl @c
        rts

hud:    lda hmt
        beq @m
        dec hmt
        bne @m
        jsr hudbot
@m:     lda hudd
        bne @c
@x:     rts
@c:     lda bst
        cmp #1
        beq @x
        lda #0
        sta hudd
        lda #<(HUDTOP+HUD_SC)
        sta dst
        lda #>(HUDTOP+HUD_SC)
        sta dst+1
        jsr putbcd
        lda #<(HUDTOP+HUD_HI)
        sta dst
        lda #>(HUDTOP+HUD_HI)
        sta dst+1
        jsr puthi
        lda lives
        clc
        adc #DIG0
        sta HUDTOP+HUD_LV
        lda hmt
        bne @x
        lda state
        cmp #ST_BOSS
        beq @bar
        ldx #2
@ca:    lda #CH_MINUS
        cpx integ
        bcs @c1
        lda #CH_BLOCK
@c1:    sta HUDBOT+HUD_CA,x
        lda #0
        cpx power
        bcs @c2
        lda #CH_ARROW
@c2:    sta HUDBOT+HUD_PW,x
        dex
        bpl @ca
        lda #CH_MINUS
        ldx sonar
        beq @cs
        lda #CH_BLOCK
@cs:    sta HUDBOT+HUD_SO
        rts
@bar:   jsr bsum            ; vida del jefe y, a la derecha, la integridad
        lsr a
        lsr a
        lsr a
        sta tmp
        lda btot
        beq @b0
        inc tmp
@b0:    ldx #0
@bl:    lda #0
        cpx tmp
        bcs @b1
        lda #CH_BLOCK
@b1:    sta HUDBOT+HUD_BJ,x
        inx
        cpx #23
        bne @bl
        ldx #2
@b2:    lda #CH_MINUS
        cpx integ
        bcs @b3
        lda #CH_BLOCK
@b3:    sta HUDBOT+37,x
        dex
        bpl @b2
        lda #CH_MINUS
        ldx sonar
        beq @bs
        lda #CH_BLOCK
@bs:    sta HUDBOT+35
        rts

; cada 30.000 puntos, un casco de reserva
xlife:  lda score+2
        cmp nxl
        bcc @r
        sed
        lda nxl
        clc
        adc #3
        sta nxl
        cld
        lda lives
        cmp #9
        bcs @r
        inc lives
        jsr sfxpick
@r:     rts

; copia los parámetros de la dificultad elegida
setdif: ldx dif
        lda DBULX,x
        sta dbulx
        lda DFAIR,x
        sta dfair
        lda DHPADJ,x
        sta dhp
        lda DUZW,x
        sta duzw
        sec
        sbc #20
        sta duzw20
        lda DESCW,x
        sta descw
        clc
        adc #1
        sta descw1
        adc #15
        sta descw14
        lda DBWARN,x
        sta dbwarn
        lda DBSTEP,x
        sta dbstep
        asl a
        asl a
        asl a
        sta dbstep8
        clc
        adc dbwarn
        adc #40
        sta dunpl
        lda #0
        rts
DLIVES: .byte 3,3

; ===============================================================
gameover:
        jsr newhi
        lda #<PG_OVER
        ldx #>PG_OVER
        ldy #6
        jsr pagina
        lda P_DISK
        bne @d
        jmp newgame
@d:     lda #$80
        sta P_CHAIN
        lda #0
        jmp cargando
cleared:
        jsr newhi
        lda #<PG_CLR
        ldx #>PG_CLR
        ldy #4
        jsr pagina
        lda #<PG_TELE
        ldx #>PG_TELE
        ldy #9
        jsr pagina
        lda P_DISK
        bne @d
        jmp newgame
@d:     lda score
        sta P_SCORE
        lda score+1
        sta P_SCORE+1
        lda score+2
        sta P_SCORE+2
        lda lives
        sta P_LIVES
        lda power
        sta P_POWER
        lda integ
        sta P_INTEG
        lda sonar
        sta P_SONAR
        lda nxl
        sta P_NXL
        lda #1
        sta P_CHAIN
        lda #FASE+1
        jmp cargando

newhi:  jsr sndoff
        lda score+2
        cmp hisc+2
        bcc @r
        bne @set
        lda score+1
        cmp hisc+1
        bcc @r
        bne @set
        lda score
        cmp hisc
        bcc @r
@set:   ldx #2
@c:     lda score,x
        sta hisc,x
        sta P_HISC,x
        dex
        bpl @c
@r:     rts

        .include "carga.s"
        .include "enemigos.s"
        .include "jefe.s"
        .include "motor.s"
