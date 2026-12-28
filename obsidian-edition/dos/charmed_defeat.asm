; DSUN.EXE 59D89h (89 bytes, overlay code): the part of a fight's end (59D20h) that gets member SI up again and asks
; whether anybody still stood, the game's own test for a defeat (LOST, set as the routine starts). ES:BX comes in as the
; member's 3 bytes in the fight's list. As the game's: a member Okay, Stunned or Out Cold is Okay again, with 1 hit
; point at least, and one who wasn't Out Cold and had a hit point left clears LOST. New: not one who was charmed until
; now ([BP-2], what the game's "has this effect" answered) while a foe still lives, for that member stood on the foes'
; side. So the party has lost if nobody else stands. The game was written longer, which makes the room.
; charmed_defeat (gamepatch); Wake of the Ravager's: rav_charmed_defeat.asm. Test: test_charmed_defeat.py.
%ifndef CREATURES
%define CREATURES 0x1665
%define SIZE 0x3A
%define STATUS 0x1C
%define SIDE 0x1D
%define DOWN $$ + 0x59          ; (59DE2h: a member dying or dead)
%define NEXT $$ + 0x70          ; (59DF9h)
%macro MEMBER 0
        mov ax, [es:bx+0xC37]
        imul ax, ax, SIZE
        les bx, [CREATURES]
        add bx, ax
%endmacro
%macro FOE 1                    ; to %1 if ES:BX's side isn't the foes'
        cmp byte [es:bx+SIDE], 2
        jne short %1
%endmacro
%macro STOOD 0
        mov word [0x116A], 0
%endmacro
%endif
RECORDS equ 48                  ; (as many as a fight has, the members first)

bits 16
        MEMBER
        mov al, [es:bx+STATUS]
        dec ax
        cmp al, 2
        ja short DOWN
        mov byte [es:bx+STATUS], 1
        cmp word [es:bx], byte 1
        jge short .lives
        mov word [es:bx], 1
        jmp short NEXT
.lives: cmp al, 2
        je short NEXT           ; (Out Cold)
        cmp byte [bp-2], 0
        je short .stood
        mov bx, [CREATURES]
        add bx, 4 * SIZE
        mov cx, RECORDS - 4
.foe:   FOE .other
        cmp word [es:bx], byte 0
        jg short NEXT
.other: add bx, byte SIZE
        loop .foe
.stood: STOOD
        jmp short NEXT
        times 0x59 - ($ - $$) nop
