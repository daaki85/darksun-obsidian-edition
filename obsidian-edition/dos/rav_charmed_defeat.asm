; Wake of the Ravager's DSUN.EXE 5E662h (89 bytes, overlay code): Shattered Lands' charmed_defeat.asm with the
; sequel's numbers. Its foes are the sides 7 to 11 (fight_over_charmed), and LOST is a byte.
%define CREATURES 0x19C9
%define SIZE 0x31
%define STATUS 0x14
%define SIDE 0x15
%define DOWN $$ + 0x59          ; (5E6BBh)
%define NEXT $$ + 0x70          ; (5E6D2h)
%macro MEMBER 0
        imul bx, si, SIZE       ; (a member's record has the member's number)
        mov es, [CREATURES+2]
        add bx, [CREATURES]
%endmacro
%macro FOE 1
        mov al, [es:bx+SIDE]
        sub al, 7
        cmp al, 11 - 7
        ja short %1
%endmacro
%macro STOOD 0
        mov byte [0x13FB], 0
%endmacro
%include "charmed_defeat.asm"
