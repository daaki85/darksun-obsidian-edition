; stance.asm: what the games do with somebody who isn't going anywhere (Shattered Lands DSUN.EXE 1BFB6h and 1C3C4h, Wake of
; the Ravager's 1F414h and 1F831h), written shorter in its own place, with room for one thing more. Each pass of the main
; loop they look up the stance for the side the figure looks to and start it unless the figure is on that very step. A
; stance that goes on (stepper.asm) has more steps than one: a figure on any of them is left alone too.
;   nasm -DWAKE=0|1 -f bin (build.py runs it)
; ONE is the figure whose turn it is, in a fight; ALL is each of the party, walking about. The parts go in place of the
; bytes from their label to the next kept instruction, and none has a word DOS relocates.
bits 16
%if WAKE
 %define SCRIPT 16h
 %define STEPNO 18h
 %define STEPS 657Ah        ; (9 bytes a script in memory: its steps' address)
 %define SLOTS 6573h        ; (the address of every script's 36 slots, 48h bytes each)
 %define STANCE 141Ch       ; (the stance's slot for each of the eight sides)
 %define SHEETS 19C9h       ; (the creatures' records, and the side each looks to)
 %define SHEET 31h
 %define SIDE 1Fh
 %define WHOSE 0C34h        ; (3 bytes a thing, in the segment the kept instruction before each part loads)
 %define NOW 426Dh
 %define ALL_THING bp-0Ah
 %define ALL_STANCE bp-0Ch
 BASE   equ 1F7CEh
 AT_ONE   equ 1F7CEh
 AT_ONE_START equ 1F825h    ; the far call that starts a step
 AT_ONE_OUT equ 1F82Dh
 AT_WALK  equ 1FBF2h
 AT_ALL   equ 1FC44h
 AT_ALL_LOAD equ 1FC65h     ; its script put in memory
 AT_ALL_ON equ 1FC6Ch
 AT_ALL_START equ 1FC9Dh
 AT_ALL_OUT equ 1FCA7h
%else
 %define SCRIPT 15h
 %define STEPNO 17h
 %define STEPS 6453h
 %define SLOTS 57CCh
 %define STANCE 118Ch
 %define SHEETS 1665h
 %define SHEET 3Ah
 %define SIDE 38h
 %define WHOSE 0C37h
 %define NOW 4979h
 %define ALL_THING bp-8
 BASE   equ 1C365h
 AT_ONE   equ 1C365h
 AT_ONE_START equ 1C3B8h
 AT_ONE_OUT equ 1C3C0h
 AT_ALL   equ 1C710h
 AT_ALL_LOAD equ 1C72Dh
 AT_ALL_ON equ 1C734h
 AT_ALL_START equ 1C767h
 AT_ALL_OUT equ 1C76Fh
%endif
%define ONE_THING bp-4
%define V(x) (x-BASE)

; %1 (si or di): twice the slot of the stance for the side figure bx/3 looks to
%macro slot 1
        imul bx,[es:bx+WHOSE],SHEET
        les %1,[SHEETS]
%if WAKE
        movzx %1,byte [es:bx+%1+SIDE]
%else
        mov %1,[es:bx+%1+SIDE]
%endif
        cmp %1,7
        jbe %%side
        xor %1,%1
%%side: movzx %1,byte [%1+STANCE]
        add %1,%1
%endmacro

; on to %3 when the thing at [%2] is on a step of that stance, else past this with the stance's first step in ax
%macro standing 3
        mov bx,[%2]
        imul cx,[bx+SCRIPT],9
        imul ax,cx,8
        add %1,ax
        movzx dx,byte [bx+STEPNO]
        les bx,[SLOTS]
        mov ax,[es:bx+%1]
        mov bx,cx
        les bx,[bx+STEPS]
        imul %1,dx,8
%%back: cmp dl,al
        je short %3
        dec dx              ; back a step, if the one it is on goes on while the figure stands
        sub %1,8
        test byte [es:bx+%1+8+2],8
        jnz %%back
%endmacro

        org 0
; ---- the figure whose turn it is
one:    slot si
        standing si,ONE_THING,V(AT_ONE_OUT)
        push ax
        push word [NOW]
        times V(AT_ONE_START)-($-$$) db 90h
%if WAKE
; ---- one of the party walks on: the end of that, for a jump three bytes further (al: the step to start)
        times V(AT_WALK)-($-$$) db 0CCh
walk:   imul ax,[es:bx+WHOSE],SHEET
        les bx,[SHEETS]
        add bx,ax
        mov al,[bp-14h]
        mov [es:bx+SIDE],al
        mov bx,[ALL_THING]
        or byte [bx],20h
        mov al,[ALL_STANCE]
        jmp near V(AT_ALL_START)
        times V(1FC11h)-($-$$) db 90h
%endif
; ---- each of the party
        times V(AT_ALL)-($-$$) db 0CCh
all:    slot di
        times V(AT_ALL_LOAD)-($-$$) db 90h
        times V(AT_ALL_ON)-($-$$) db 0CCh
all_on: standing di,ALL_THING,V(AT_ALL_OUT)
%if WAKE == 0
        push ax
        push si
%endif
        times V(AT_ALL_START)-($-$$) db 90h
