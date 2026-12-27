; start.asm: where the games start a figure on a step of its script (Shattered Lands DSUN.EXE 25690h, Wake of the Ravager's
; 2971Eh; the second part of the sequel's is the same for the things tied to a figure), written shorter in its own place, with
; room for one thing more. A figure keeps the wait of the step it was on, and both games count that wait again from the start of
; the new step. Their own figures rest on steps without one, but a stance that goes on (stepper.asm) has steps of up to a second,
; and a walk's last stride a moment: each square of a walk, and each blow, waited for that first. So a figure at rest that waits
; longer than any of the games' own end steps begins at once.
;   nasm -DWAKE=0|1 -f bin (build.py runs it)
; The parts go in place of the bytes from their label to the next kept instruction, and none has a word DOS relocates.
bits 16
%if WAKE
 %define WAITS 15h
 %define SCRIPT 16h
 %define STEPNO 18h
 BASE   equ 29740h
 AT_START equ 29740h
 AT_START_ON equ 2976Ah     ; its start is now
 AT_TIED  equ 297DCh
 AT_TIED_ON equ 2981Dh      ; its start is the figure's
 LOADER   equ 28808h        ; (thing): its script put in memory, when it isn't
%else
 %define WAITS 14h
 %define SCRIPT 15h
 %define STEPNO 17h
 BASE   equ 256A4h
 AT_START equ 256A4h
 AT_START_ON equ 256CEh
 AT_OUT   equ 256D6h
 LOADER   equ 24CC9h
%endif
OWN equ 10                  ; (the longest wait a figure at rest has in the games' own scripts, but for a few effects)
%define V(x) (x-BASE)

%macro begin 0              ; the thing at [si] animates, without the wait of a step of ours it rested on
        bts word [si],0
        jc %%on
        cmp byte [si+WAITS],OWN
        jbe %%on
        mov byte [si+WAITS],0
%%on:
%endmacro

        org 0
%if WAKE
start:  imul si,di,37
        add si,67BBh
        push di
        push cs
        call V(LOADER)
        pop cx
        cmp word [si+SCRIPT],0
        jl short V(297A4h)
        mov al,[bp+8]
        mov [si+STEPNO],al
        begin
        times V(AT_START_ON)-($-$$) db 90h
        times V(AT_TIED)-($-$$) db 0CCh
tied:   imul si,di,37
        add si,67BBh
        push di
        push cs
        call V(LOADER)
        pop cx
        cmp word [si+SCRIPT],0
        jl short V(29825h)
        mov al,[si+STEPNO]
        mov ah,0
        imul dx,[si+SCRIPT],72
        les bx,[6573h]
        add bx,dx
        cmp ax,[es:bx+44h]
        je short V(29825h)
        mov al,[bp+8]
        mov [si+STEPNO],al
        begin
        or byte [si],20h
        times V(AT_TIED_ON)-($-$$) db 90h
%else
start:  imul si,dx,32
        add si,6694h
        push dx
        push cs
        call V(LOADER)
        pop cx
        cmp word [si+SCRIPT],0
        jl short V(AT_OUT)
        mov al,[bp+8]
        mov [si+STEPNO],al
        begin
        times V(AT_START_ON)-($-$$) db 90h
%endif
