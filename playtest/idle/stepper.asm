; stepper.asm: the games' animation step routine (Shattered Lands DSUN.EXE 256D9h, Wake of the Ravager's 29837h)
; written shorter in its own place, with room for one thing more: a script step with flag 8 goes on to the next while the
; figure stands. Such a step is an end step too (flag 2), so the figure's "animating" bit is clear all the time and every
; wait in the game (a blow waits for the attacker's script to end) sees a figure at rest.
; A step with flag 80h is a jump that idle.py put in the place of one of the script's own: a game saved with a figure about
; to show that step goes where the jump does. (The games' jumps are followed only on the way to them, as before.)
;   nasm -DWAKE=0|1 -f bin (build.py runs it)
; The parts go in place of the bytes from their label to the next kept instruction; the words DOS relocates stay.
bits 16
%if WAKE
 %define T di
 %define WAITS 15h
 %define SCRIPT 16h
 %define STEPNO 18h
 %define SINCE 1Dh
 %define CLOCK 145Eh
 %define STEPS 657Ah
 %define COUNT 657Eh
 %define PLACES 67B7h
 %define SEEN bp-0Eh
 %define FIGHT 319h
 BASE   equ 29837h
 AT_WAIT  equ 29884h
 AT_GO0   equ 298C1h        ; "test byte [thing],1"
 AT_OUTJ  equ 298D0h        ; the jump out of a figure at rest
 AT_GO    equ 298D3h
 AT_A     equ 2996Ch
 AT_KEPT  equ 299D0h
 AT_B     equ 29A34h
 AT_BEND  equ 29A7Bh
 AT_DONE  equ 29A7Eh
 AT_OUT   equ 29AF4h
 LOADER   equ 28808h        ; (thing): its script put in memory, when it isn't
%else
 %define T si
 %define WAITS 14h
 %define SCRIPT 15h
 %define STEPNO 17h
 %define SINCE 1Ch
 %define CLOCK 11D6h
 %define STEPS 6453h
 %define COUNT 6457h
 %define PLACES 6690h
 %define SEEN bp-0Ah
 %define FIGHT 299h
 BASE   equ 256D9h
 AT_WAIT  equ 25723h
 AT_GO0   equ 25760h
 AT_OUTJ  equ 2576Fh
 AT_GO    equ 25772h
 AT_A     equ 257EFh
 AT_KEPT  equ 25853h
 AT_B     equ 258B2h
 AT_BEND  equ 258F9h
 AT_DONE  equ 258FCh
 AT_OUT   equ 25961h
 LOADER   equ 24CC9h
%endif
; (FIGHT: the word both games tell a fight by, +19h of its state (game.FIGHT_STATE_FROM_DS), from 0C00h segments under DS. The nearer
; IN_COMBAT stays up after a load, until the party has walked together)
%define ANIMATIONS_SL 11ACh
%define ANIMATIONS_WR 1437h
VIEW equ 0F4h               ; (0040:00F4h, four words Dark Sun Recompiled keeps, runtime/wide_view.h: how far left of the
                            ; game's own view figures are seen, how wide the view is with that, how far above, how high)
%define V(x) (x-BASE)
        org 0
        times V(AT_WAIT) db 0CCh
; ---- the step's wait: a byte in 96ths of a second, above 99 ten times that
wait_:  movzx eax,byte [T+WAITS]
        cmp al,63h
        jbe .short
        imul eax,eax,10
.short: add eax,[T+SINCE]
        cmp eax,[CLOCK]
        ja near V(AT_OUT)
        jmp short V(AT_GO0)
; (the figure at rest, on a step with flag 8: seen, or nearly? es: 40h)
inview: mov bx,VIEW
        mov ax,[T+3]
        sub ax,[bp+6]
        add ax,[es:bx]
        cmp ax,[es:bx+2]
        ja .no
        mov ax,[T+5]
        sub ax,[bp+8]
        add ax,[es:bx+4]
        cmp ax,[es:bx+6]
.no:    ret
        times V(AT_GO0)-($-$$) db 90h
        times V(AT_OUTJ)-($-$$) db 0CCh
outj:   jmp near idle
        times V(AT_A)-($-$$) db 0CCh
; ---- the step's record
a_:     call inrange
        jl .ok
        and byte [T],0FEh
        mov byte [T+STEPNO],0
.ok:    call record
        jns short V(AT_KEPT)
; (a jump is followed once, never round and round: a figure put on the map by a script has no script of its own in memory for a
; moment (COUNT 0, STEPS 0:0), its flags are then whatever lies at 0:2, and with 80h there and no 1 the game stood still for good:
; Balkazar in the temple, 2026-12-28. The jumps idle.py puts lead to its loops, never to another)
        call jump
        call record
        jmp short V(AT_KEPT)
inrange: movzx ax,byte [T+STEPNO]
        imul bx,[T+SCRIPT],9
        cmp ax,[bx+COUNT]
        ret
; (the game puts every script out of memory now and then: in an area's change, before a big picture. One at rest is
; loaded again when the figure next acts; one that moves at rest, which its wait tells, here. The wait goes down with each
; try: with no room for its script the figure stands still after three at most, as it did)
unloaded: shr byte [T+WAITS],3
        jz idle.out
        push word [bp+0Eh]
        push cs
        call V(LOADER)
        pop cx
        jmp idle.seen
        times V(AT_A)+37h-($-$$) db 90h
        dw 0                ; (the word DOS relocates: kept by the maker)
idle:
%if WAKE
        cmp byte [ANIMATIONS_WR],0
%else
        cmp word [ANIMATIONS_SL],0
%endif
        je .out
        push 40h
        pop es
        call inview
        ja .out
.seen:  cmp word [T+SCRIPT],0
        jl unloaded
        call inrange
        jge .out
        call record
        test al,8
        je .out
        call next
        jmp near V(AT_GO)
.out:   jmp near V(AT_OUT)
        times V(AT_KEPT)-($-$$) db 90h
        times V(AT_B)-($-$$) db 0CCh
; ---- on to the next step
b_:     call step
        jmp short V(AT_DONE)
step:   les bx,[bp-8]
        call flags
        test al,2
        jnz jump
next:   inc byte [T+STEPNO]
        call record
; (a jump goes to its step; one whose last byte isn't 0, which no jump of the games' is, to that step or one past it, by the
; bits that byte lets through: the clock and the figure's own place in the map's list choose, so two of a kind go their own ways)
jump:   test al,1
        je .no
        mov ax,ds
        sub ah,0Ch
        mov gs,ax
        mov ax,T
        imul ax,[CLOCK]
        and ah,[es:bx+7]
        jmp short chosen
.no:    ret
record: call inrange        ; (ax its step, bx its script; after it al: its flags, and the processor's by them)
        shl ax,3
        les bx,[bx+STEPS]
        add bx,ax
        mov [bp-8],bx
        mov [bp-6],es
flags:  mov al,[es:bx+2]
        test al,al
        ret
        times V(AT_BEND)-($-$$) db 90h
        times V(AT_DONE)-($-$$) db 0CCh
; ---- the end: whether it is in view, where it was or where it is now
        imul ax,[T+1],8
        les bx,[PLACES]
        add bx,ax
        and byte [es:bx+5],0BFh
%if WAKE
        les bx,[bp-0Ch]
        mov ax,[es:bx]
        mov dx,[es:bx+2]
        mov cx,[es:bx+4]
        mov bx,[es:bx+6]
        call inbox
        mov ax,[T+3]
        mov dx,[T+5]
        movzx cx,byte [T+13h]
        movzx bx,byte [T+14h]
%else
        mov ax,[di]
        mov dx,[di+2]
        mov cx,[di+4]
        mov bx,[di+6]
        call inbox
        mov ax,[T+3]
        mov dx,[T+5]
        movsx cx,byte [T+12h]
        movsx bx,byte [T+13h]
%endif
        call inbox
        or byte [SEEN],1
        jmp short V(AT_OUT)
inbox:  cmp ax,[bp+0Ah]
        jg .no
        add ax,cx
        cmp ax,[bp+6]
        jl .no
        cmp dx,[bp+0Ch]
        jg .no
        add dx,bx
        cmp dx,[bp+8]
        jl .no
        mov byte [SEEN],2
.no:    ret
; (in a fight a jump lets fewer bits through, those of its second byte: nobody looks about then)
chosen: cmp byte [gs:FIGHT],0
        je .goes
        and ah,[es:bx+1]
.goes:  add ah,[es:bx]
        mov [T+STEPNO],ah
        ret
        times V(AT_OUT)-($-$$) db 90h
