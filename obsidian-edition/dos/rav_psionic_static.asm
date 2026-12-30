; Wake of the Ravager's DSUN.EXE, the overlay at 61540h: Shattered Lands' psionic_static.asm in the sequel's
; layout. Bytes: psionicbook.WAKE. Test: test_psionic_book.py.
bits 16
cpu 386
BASE equ 0x61540
%macro place 1             ; what follows starts at the file's %1
        times (%1 - BASE) - ($ - $$) db 0xF1
%endmacro
%macro to 1                ; NOPs up to it
        times (%1 - BASE) - ($ - $$) nop
%endmacro
%define G(x) (x - BASE)
PLACES equ 0x67C5
        place 0x61D6B           ; --- static
        call mine
        mov [bp - 8], ax
        push si
        to 0x61D72
        db 0xBB, 0x98, 0
        mov si, [bp - 4]
        to 0x61D78
        db 0xBB, 0xD0, 3
        push di
        mov di, 0x20
        call score
        mov [bp - 6], ax
        imul bx, si, byte 0x25
        pop di
        imul si, [bp + 6], byte 0x25
        mov ax, [bx + PLACES]
        mov dx, [bx + PLACES + 2]
        sub ax, [si + PLACES]
        sub dx, [si + PLACES + 2]
        pop si
        cwde
        imul eax, eax
        movsx edx, dx
        to 0x61DAA
        db 0xBB, 0xD0, 3
        imul edx, edx
        add eax, edx
        shr eax, 8
        to 0x61DBD
        db 0xBB, 0x98, 0
        cmp ax, 1080 * 1080 / 256
        ja short G(0x61E15)
        cmp ax, 240 * 240 / 256
        jbe short G(0x61DDA)
        sub word [bp - 6], byte 2
        cmp ax, 600 * 600 / 256
        jbe short G(0x61DDA)
        sub word [bp - 6], byte 3
        to 0x61DDA
        place 0x61E15           ; --- score
        jmp short power
score:  imul bx, di, byte 3
        mov ax, 0x3D0
        mov es, ax
        mov al, [es:bx + 0x7E0]
        cbw
        push ax
        and ax, byte 7
        push ax
        push si
        to 0x61E2B
        call 0x98:0x4A0
        pop cx
        pop cx
        pop dx
        sar dx, 3
        add ax, dx
        push ax
        to 0x61E3B
        db 0xBB, 0xD0, 3
        push di
        push si
        push cs
        call G(0x61573)
        add sp, byte 4
        pop dx
        add al, dl
        dec ax
        cbw
        ret
power:  call mine
        mov [bp - 2], al
        jmp short G(0x61E5F)
mine:   call score
        add al, [bp + 0x0A]
        cbw
        ret
        to 0x61E5F
