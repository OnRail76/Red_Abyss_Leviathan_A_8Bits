
; pantalla de carga del disco: texto en $A000 y lista en $AE00 (el cargador machaca de $2000 a $9BFF); letra de la ROM
cargando:
        pha
        lda #0
        sta SDMCTL
        sta GRACTL
        ldx #7
@h:     sta HPOSP0,x
        dex
        bpl @h
        lda #$40
        sta NMIEN
        lda frame
@w:     cmp frame
        beq @w
        ldx #39
@c:     lda #0
        cpx #13
        bcc @s
        cpx #28
        bcs @s
        lda CGTX-13,x
@s:     sta $A000,x
        dex
        bpl @c
        ldx #CGTX-CGDL-1
@d:     lda CGDL,x
        sta $AE00,x
        dex
        bpl @d
        lda #<$AE00
        sta SDLSTL
        lda #>$AE00
        sta SDLSTL+1
        lda #$E0
        sta CHBAS
        lda #$0A
        sta COLOR1
        lda #$90
        sta COLOR2
        lda #0
        sta COLOR4
        lda #$22
        sta SDMCTL
        ldx #2              ; el SO copia las sombras en la VBI: hay que dejarla pasar antes de leer el disco
@v:     lda frame
@v1:    cmp frame
        beq @v1
        dex
        bne @v
        pla
        jmp LOADER
CGDL:   .byte $70,$70,$70,$70,$70,$70,$70,$70,$70,$70,$70,$70,$42,$00,$A0,$41,$00,$AE
CGTX:   .byte 36,37,51,35,37,46,36,41,37,46,36,47,14,14,14
