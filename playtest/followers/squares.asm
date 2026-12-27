; squares.asm: who stands on a square, and the test of a square that lets people pass someone who follows the party
; (the comment at gamepatch.py's "follower_squares" tells what it is for). build.py makes both games' code from it:
; it goes where the games keep a routine nothing calls (142Fh:036Bh, the sequel's 15AFh:023Bh) and in the room left by
; writing three of its neighbours shorter. The words DOS relocates stay where they are, stepped over ("dw 0" here).
bits 16
%ifdef SL
 %define T 0x3972
 %define KINDS 0xC36
 %define REC 0x20
 %define FLAGS 0x6694
 %define XPOS 0x669D
 %define ORDER 0x8AA
 %define FIGHT (0x3972-0x377E)
 %define SIZE 187
 %define LIFT 0x26D
 %define LIFTSIZE 0x4C
 %define OWN 0x546
 %define UNMARK 0x83
 %define BLOCK 0x36B
 %define FREE 0x20F
 %define DC 0xDC
 %define MARK 0x52
 %define CLEAR 0x83
 %define PUTBACK 0x2B9
 %define FORGET 0x348
 %define W1 0x65
 %define W2 0x78
 %define W3 0x85
 %define W4 0xA9
%else
 %define T 0x3F49
 %define KINDS 0xC33
 %define REC 0x25
 %define FLAGS 0x67BB
 %define XPOS 0x67C5
 %define ORDER 0x8A7
 %define FIGHT (0x3F49-0x3C10)
 %define SIZE 191
 %define LIFT 0x648
 %define LIFTSIZE 0x4A
 %define OWN 0x528
 %define UNMARK 0x5FB
 %define BLOCK 0x23B
 %define FREE 0x1DD
 %define DC 0xE1
 %define MARK 0x5AA
 %define CLEAR 0x88
 %define PUTBACK 0x692
 %define FORGET 0x71F
 %define W1 0x6C
 %define W2 0x7F
 %define W3 0x8C
 %define W4 0xAD
%endif

%ifdef PART_LIFT
; the routine that takes the party's own marks off the map (its twin puts them back), shorter
org LIFT
        push si
        xor si,si
        jmp short .l
        times 8-($-$$) nop
.l:     imul bx,si,byte 3
        mov ax,T
        mov es,ax
        cmp byte [es:bx+KINDS],2
        jne .n
        imul bx,si,byte REC
        test byte [bx+FLAGS],0x80
        jnz .n
        imul bx,si,byte 4
%ifdef SL
        push byte 0x60
%endif
        push word [bx+OWN+2]
        push word [bx+OWN]
        push cs
        call UNMARK
%ifdef SL
        pop cx
%endif
        pop cx
        pop cx
.n:     inc si
        cmp si,byte 4
        jc .l
        pop si
        retf
peace:  mov ax,es                     ; ZF: no fight
        sub ax,FIGHT
        mov es,ax
        cmp word [es:0x19],byte 0
        ret
%assign LEFT LIFTSIZE-($-$$)
        times LEFT nop
%elifdef PART_FREE
; the two routines that take a square's 40h and 80h away, one body for both, and the room it leaves
org FREE
        mov al,0x40
strip:  push bp
        mov bp,sp
        push ax
        push word [bp+8]
        push word [bp+6]
        push cs
        call CLEAR
        leave
        retf
mark_it:
%ifdef SL
        push byte 0x60
%endif
        push dx
        push cx
        push cs
        call MARK
        jmp short left
members: push word [bp+6]             ; (a member stands there: the game's own marking of the party's living, THING's old place
        push cs                       ;  forgotten first)
        call FORGET
        push cs
        call PUTBACK
left:   mov si,[bp-2]
        leave
        retf
        times 0x2F-($-$$) nop
        mov al,0x80
        jmp short strip
remark: push bp                       ; far (thing, x, y): whoever stands there but THING marks the square again (no fight on)
        mov bp,sp
        push si
        mov cx,[bp+8]
        mov dx,[bp+10]
        mov si,-1
.l:     call WHO
        jne left
        cmp si,[bp+6]
        je .l
        test byte [bx+FLAGS],0x20
        jnz .l
        call PEACE
        jne left
        cmp si,byte 4
        jc members
        jmp short mark_it
%assign LEFT 0x5E-($-$$)
        times LEFT nop
%else
org BLOCK
        times 2 nop
who:    inc si                        ; the next creature on the map after SI whose square is CX, DX (ZF; none: NZ)
        cmp si,byte 0x2F
        ja .r
        times 0xE-($-$$) nop
        mov ax,T
        mov es,ax
        imul bx,si,byte 3
        cmp byte [es:bx+KINDS],2
        jne who
        imul bx,si,byte REC
        test byte [bx+FLAGS],0x80
        jnz who
        mov ax,[bx+XPOS]
        shr ax,4
        cmp ax,cx
        jne who
        mov ax,[bx+XPOS+2]
        shr ax,4
        cmp ax,dx
        jne who
.r:     ret
no:     xor ax,ax
out:    pop si
        pop bp
        retf

; taken: far (x, y): whether a square is shut, called by the routine that tests a whole figure's squares (2067Bh, the
; sequel's 23F2Ch) in place of the game's own test (DC), which it asks first. A square someone who follows is on is open
; outside a fight. Not for the routines of that one's own segment, which look for a square to stop on (their caller's
; return segment is its own): for those a square two stand on is shut too, marked or not, or one who
; shares a square (and takes its mark off to look) would choose to stay. With 40h in Y's high byte: only that
taken:  push bp
        mov bp,sp
        push si
        mov cx,[bp+6]
        mov dx,[bp+8]
        cmp dh,0x40
        je crowd
        push dx
        push cx
        push cs
        call DC
        pop cx
        pop dx
        jmp short .who_asks
        times W1-($-$$) nop
        dw 0
.who_asks: mov bx,[bp]
        mov bx,[ss:bx+4]
        cmp bx,[bp+4]
        je .to_stop
        cmp al,0x40
        jmp short .mark
        times W2-($-$$) nop
        dw 0
.mark:  jne out
        jmp short .stands
.to_stop: or al,al
        jnz out
        jmp short crowd
        times W3-($-$$) nop
        dw 0
.stands: mov si,3
.next:  call who
        jne yes
        imul bx,si,byte 0x13
        cmp word [es:bx+ORDER],byte 11
        jne .next
        call PEACE
        je no
yes:    mov al,1
        jmp short out
        times W4-($-$$) nop
        dw 0
crowd:  xor dh,dh                     ; (two or more creatures stand there?)
        mov si,-1
        call who
        call who
        jne no
        jmp short yes
%assign LEFT SIZE-($-$$)
        times LEFT nop
%endif
