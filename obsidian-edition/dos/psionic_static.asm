; Shattered Lands' DSUN.EXE, the overlay at 5C8B0h: Synaptic Static (Complete Psionics Handbook p. 91). The power's
; user rolls against the static's: the user's own score was worked out and dropped, so 95 powers in 100 failed.
; The static reaches 90 yards, its score -2 past 20 yards and -5 past 50. Bytes: psionicbook.SL. The
; sequel's: rav_psionic_static.asm. Test: test_psionic_book.py.
bits 16
cpu 386
BASE equ 0x5C8B0
%macro place 1             ; what follows starts at the file's %1
        times (%1 - BASE) - ($ - $$) db 0xF1
%endmacro
%macro to 1                ; NOPs up to it
        times (%1 - BASE) - ($ - $$) nop
%endmacro
%define G(x) (x - BASE)
PLACES equ 0x669D
        place 0x5D5D8           ; --- static
        call mine
        mov [bp - 8], ax
        push si
        to 0x5D5DF
        db 0xBB, 0x08, 5
        mov si, [bp - 4]
        to 0x5D5E5
        db 0xBB, 0x08, 4
        push di
        mov di, 0x20
        call score
        mov [bp - 6], ax
        imul bx, si, byte 32
        pop di
        imul si, [bp + 6], byte 32
        mov ax, [bx + PLACES]
        mov dx, [bx + PLACES + 2]
        sub ax, [si + PLACES]
        sub dx, [si + PLACES + 2]
        pop si
        cwde
        imul eax, eax
        movsx edx, dx
        to 0x5D617
        db 0xBB, 0x08, 4
        imul edx, edx
        add eax, edx
        shr eax, 8
        to 0x5D62A
        db 0xBB, 0x08, 5
        cmp ax, 1080 * 1080 / 256
        ja short G(0x5D682)
        cmp ax, 240 * 240 / 256
        jbe short G(0x5D647)
        sub word [bp - 6], byte 2
        cmp ax, 600 * 600 / 256
        jbe short G(0x5D647)
        sub word [bp - 6], byte 3
        to 0x5D647
        place 0x5D682           ; --- score
        jmp short power
score:  imul bx, di, byte 8
        mov ax, 0x408
        mov es, ax
        mov al, [es:bx]
        cbw
        push ax
        and ax, byte 7
        push ax
        push si
        to 0x5D698
        call 0x508:0x57
        pop cx
        pop cx
        pop dx
        sar dx, 3
        add ax, dx
        push ax
        to 0x5D6A8
        db 0xBB, 0x08, 4
        push di
        push si
        push cs
        call G(0x5C9E7)
        add sp, byte 4
        pop dx
        add al, dl
        dec ax
        cbw
        ret
power:  call mine
        mov [bp - 2], al
        jmp short G(0x5D6CC)
mine:   call score
        add al, [bp + 0x0A]
        cbw
        ret
        to 0x5D6CC
