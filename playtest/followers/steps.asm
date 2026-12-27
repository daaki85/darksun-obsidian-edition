; steps.asm: the steps of the orders that go near somebody: 11 (follow), 10 (walk up and talk) and 18 (go for the party).
; The comments at gamepatch.py's "follower_pace" and "follower_squares" tell what is new; build.py makes both games' code
; from it. The far calls DOS relocates and the "mov ax" of the tables' segment stay where the games have them.
bits 16
%ifdef SL
 %define A 0x209AA
 %define REC 0x20
 %define FLAGS 0x6694
 %define WAIT 0x66A8
 %define ORDER 0x8AA
 %define NEXT 0x377
 %define T 0x3972
 %define KEEP10 0x209D1
 %define AFTER10 0x209DC
 %define R1 0x209F4
 %define R2 0x20A05
 %define CALL18 0x20A2A
 %define STEP 0x20A31
 %define STAND 0x208B5
 %define TAKEN 0x2067B
 %define DIST 0x22045
 %define NEAR18 3
%else
 %define A 0x24272
 %define REC 0x25
 %define FLAGS 0x67BB
 %define WAIT 0x67D0
 %define ORDER 0x8A7
 %define NEXT 0x374
 %define T 0x3F49
 %define KEEP10 0x24299
 %define AFTER10 0x242A8
 %define R1 0x242C0
 %define R2 0x242D1
 %define CALL18 0x242F6
 %define STEP 0x242FD
 %define STAND 0x2417D
 %define TAKEN 0x23F2C
 %define DIST 0x25BEF
 %define NEAR18 4
%endif
org A
follow: call far_off
        imul bx,si,byte REC
        test byte [bx+FLAGS],1
        jz .s
        mov byte [bx+WAIT],0
.s:     cmp ax,byte 2
        jg near_step
        mov ax,[bp-0xa]
        or ah,0x40
        jmp short alone
order10: call far_off
        dec ax
%ifdef RAV
        dec ax
%endif
        jg near_step
        times KEEP10-A-($-$$) nop
        incbin EXE,KEEP10,AFTER10-KEEP10
far_off: push word [bp-2]
        push si
        push cs
        call DIST
        pop cx
        pop cx
        ret
order18: call far_off
        cmp ax,byte NEAR18
        jg near_step
        imul bx,si,byte 0x13
        times R1-A-($-$$) nop
        mov ax,T
        mov es,ax
        mov word [es:bx+ORDER],0
        imul bx,si,byte 0x1c
        times R2-A-($-$$) nop
        mov ax,T
        mov byte [es:bx+NEXT],0xff
        push word [bp-0xa]
        push word [bp-8]
        jmp short call18
alone:  push ax
        push word [bp-8]
        push cs
        call TAKEN
        pop cx
        pop cx
        inc ax
        jz near_step
        jmp near STAND
        times CALL18-A-($-$$) nop
call18: incbin EXE,CALL18,STEP-CALL18
near_step:
