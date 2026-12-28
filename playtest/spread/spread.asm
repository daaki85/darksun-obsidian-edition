; spread.asm: the routine that sets the party out round the leader, written shorter so that it can also be asked
; about a party that is out already: whoever stands on another member's square, or on that of somebody who can follow
; the party (things 0 to 47; a step can end there as a fight starts), is put on a free one then, and nobody else
; moves (gamepatch.py's "party_apart", ravager.py's "party_apart" and "member_apart"; see build.py).
; -DSL: 1587h:3109h. -DRAV -DPART_ALL: the sequel's in its overlay, 1E81h; -DRAV -DPART_ONE: the one it calls for each
; member, 1969h:2C9Eh. A word DOS or the overlay manager fills in stays where it was: "at" puts the code there.
        bits 16
        cpu 386

%macro at 1
        times (%1)-($-$$)-BASE nop
%endmacro

%ifdef SL
BASE    equ 0x3109
        org BASE
; [bp+6]: 1 = the view and the clock after it too. Locals: -2 the member, -4 and -6 the place, -8 0 if the party was in
; one figure, else 1 and one more for every place given, -0Ah the leader's record, -0Ch FEET for someone on their feet.
REC     equ 0x6694              ; the map's things, 20h bytes each: +1 its object, +9 and +0Bh its feet
FEET    equ 10                  ; (so nobody is given a tenth place in one go)
        push bp
        mov bp,sp
        sub sp,0x10
        push si
        push di
        mov ax,1
        xchg [0x1168],ax        ; the party is out from now on
        mov [bp-8],ax
        xor si,si
        mov [bp-2],si
        at 0x3121
        mov ax,0x3781           ; (relocated)
        mov es,ax
        mov ax,[es:0x369]       ; the leader
        shl ax,5
        add ax,REC
        add ax,[bp-8]           ; (out already: nobody's record, the leader is looked at like the others)
        mov [bp-0xa],ax
        jmp short member

shares: ; ZF: to be put somewhere near DI: the party wasn't out (the leader's record then), or somebody else stands
        ; where SI's does (their own: DI is that already)
        cmp byte [bp-8],0
        jz .leader
        mov bx,47*0x20
.look:  cmp bx,si
        jnz .compare
.on:    sub bx,byte 0x20
        jns .look               ; (after the first: no ZF)
.yes:   ret
.leader: mov di,[bp-0xa]
        ret

        at 0x314f
        mov ax,0x3781           ; (relocated; not run)
member: lea ax,[si+REC]
        cmp ax,[bp-0xa]
        jz skip
        xchg di,ax
        and word [bp-0xc],0
        mov ax,[si+REC+1]
        inc ax                  ; FFFFh: nobody
        jz skip
        dec ax
        shl ax,3
        les bx,[0x6690]
        add bx,ax
        test byte [es:bx+5],8
        jz skip
        call shares
        jnz skip
        and byte [si+REC],0x7f
        at 0x3182
        mov ax,0x3972           ; (relocated)
        call record
        jmp short known
shares.compare:                 ; (a square's two words at once)
        mov eax,[bx+REC+9]
        cmp eax,[si+REC+9]
        jz shares.yes
        jmp short shares.on
known:  at 0x3198
        db 0x26,0x80,0x7f,0x1c,0x01  ; cmp byte [es:bx+1Ch],1: Okay ("new_okay_1de08" is here)
        jnz lying
        push word [bp-2]
        at 0x31a2
        call 0x1df3:0x1999      ; (relocated)
        add sp,2
        mov ax,0x3972           ; (relocated)
        call record
        jmp short pose

skip:   jmp near next

record: mov es,ax               ; ES:BX: the member's sheet
        imul bx,[bp-2],3
        imul ax,[es:bx+0xc37],0x3a
        les bx,[0x1665]
        add bx,ax
        ret

pose:   mov bx,[es:bx+0x38]     ; the way they face, 0 to 7
        cmp bx,7
        jbe .way
        xor bx,bx
.way:   movzx ax,byte [bx+0x118c]
        add ax,ax
        les bx,[0x57cc]
        add bx,ax
        imul ax,[si+REC+0x15],0x48
        add bx,ax
        mov dx,[es:bx]
        movzx ax,byte [si+REC+0x17]
        cmp ax,dx
        jz .same
        push dx
        push word [bp-2]
        at 0x31fd
        call 0x1df3:0x2360      ; (relocated)
        add sp,4
.same:  or byte [si+REC],1
        mov word [bp-0xc],FEET
        at 0x320f
lying:  mov ax,[bp-0xc]
        cmp ax,[bp-8]
        jb next                 ; someone down stays where they lie
        push dword [di+9]       ; -6 across, -4 down
        pop dword [bp-6]
        lea ax,[bp-4]
        push ax
        dec ax
        dec ax
        push ax
        at 0x3228
        call 0x4211:0xac        ; (relocated): the nearest free square
        pop eax
        mov eax,[bp-6]
        mov [si+REC+9],eax      ; (first, or it takes the mark off the square they leave, where the other one stays)
        push eax
        push word [bp-2]
        at 0x323d
        call 0x1df3:0x3713      ; (relocated): there
        add sp,6
        cmp word [bp-0xc],0
        jz .mark
        mov ax,[si+REC+1]
        shl ax,3
        les bx,[0x6690]
        add bx,ax
        and byte [es:bx+5],0xbf
.mark:  mov eax,[si+REC+9]
        at 0x3265
        mov dx,0x3972           ; (relocated)
        mov es,dx
        shr eax,4               ; their square, both words of it at once
        and ah,0x0f
        imul bx,[bp-2],0x13
        at 0x3276
        mov dx,0x3972           ; (relocated; not used)
        mov [es:bx+0x8a6],eax
        at 0x3280
        mov dx,0x3972           ; (relocated; not used)
        mov word [es:bx+0x8aa],0xf
        push 1
        push word [bp-2]
        at 0x3291
        call 0x1a0a:0xb0f       ; (relocated)
        add sp,4
        cmp word [bp-8],0
        jz next
        inc word [bp-8]         ; whoever hasn't walked since a load has no mark on their square, which looks free
        jmp near member         ; then: so once more, from there

next:   add si,0x20
        inc word [bp-2]
        cmp si,0x80
        jnz near member
        xor ax,ax
        cmp [bp-8],ax           ; out already: that was all
        jnz .end
        cmp [bp+6],ax
        jz .end
        cmp word [0x11b8],1
        sete al
        push ax
        at 0x32c8
        call 0x191f:0x2f4       ; (relocated)
        add sp,2
        call 0x191f:0xf1        ; (relocated)
        push 1
        push cs
        call BASE-0x47c         ; 2C8Dh
        add sp,2
.end:   pop di
        pop si
        leave
        retf
        at 0x32e2
%endif

%ifdef PART_ALL
BASE    equ 0x1e81
        org BASE
; Locals: -4 the leader's record (far), -6 80h if the party was out already, -5 1 for the view and the clock after it.
        push bp
        mov bp,sp
        push ds
        push ax
        mov al,1
        xchg [0x13fa],al        ; the party is out from now on
        ror al,1
        cmp al,1
        sbb ah,ah
        and ah,[bp+6]
        push ax
        push si
        at 0x1e97
        mov ax,0x2e8            ; (filled in)
        mov es,ax
        mov ax,[es:0x369]       ; the leader
        imul ax,ax,0x25
        add ax,0x67bb
        mov [bp-4],ax
        xor si,si
        at 0x1eae
member: mov ax,0x2e8            ; (filled in)
        mov es,ax
        mov ax,[es:0x369]
        or al,[bp-6]            ; (out already: nobody's number, the leader is looked at like the others)
        cmp ax,si
        jz next
        imul bx,si,0x25
        mov ax,[bx+0x67bc]
        inc ax                  ; FFFFh: nobody
        jz next
        dec ax
        shl ax,3
        les bx,[0x67b7]
        add bx,ax
        test byte [es:bx+5],8
        jz next
        push dword [bp-4]
        mov ax,si
        or ah,[bp-6]            ; (80h: only if they share a square)
        push ax
        at 0x1ee4
        call 0xb0:0x2c9e        ; (filled in)
        add sp,6
next:   inc si
        cmp si,4
        jl member
        cmp byte [bp-5],0
        jz .end
        cmp word [0x1440],1
        jnz .no
        mov ax,1
        jmp short .view
.no:    xor ax,ax
.view:  push ax
        at 0x1f07
        call 0xb8:0x271         ; (filled in)
        pop cx
        call 0xb8:0x139         ; (filled in)
        push 1
        call 0xb0:0x2a81        ; (filled in)
        pop cx
.end:   pop si
        leave
        retf
        at 0x1f1d
%endif

%ifdef PART_ONE
BASE    equ 0x2c9e
        org BASE
; [bp+6]: the member, with 8000h only if they stand on somebody else's square; [bp+8] the leader's record (far).
; Locals: -4 and -2 the place, -5 1 for someone on their feet, -6 FFh for "only if", a bit less for every place given
REC     equ 0x67bb              ; the map's things, 25h bytes each: +1 its object, +0Ah and +0Ch its feet
MARKED  equ 0x4142              ; the square each thing marked last (two words, across and down), which a move unmarks
        push bp
        mov bp,sp
        sub sp,4
        mov ax,[bp+6]
        cwd
        push dx
        push si
        push di
        add ax,ax
        shr ax,1
        xchg si,ax
        imul di,si,0x25         ; DI: their record's place
        or dx,dx
        jnz shares
put:    and byte [di+REC],0x7f
        at 0x2cbd
        mov ax,0x3f49           ; (relocated)
        call record
        jmp short known

own:    lea ax,[di+REC]         ; a free square near their own, not the leader's
        mov [bp+8],ax
        mov [bx+MARKED+1],ah    ; (off the map: the mark stays on the square they leave, where the other one stands)
        jmp short put
known:  at 0x2cd2
        db 0x26,0x80,0x7f,0x14,0x01  ; cmp byte [es:bx+14h],1: Okay ("new_okay_20b62" is here)
        jz okay
        jmp near lying
okay:   push si
        call 0x21e0:0x1808      ; (relocated)
        add sp,2
        at 0x2ceb
        mov ax,0x3f49           ; (relocated)
        call record
        jmp short pose

shares: mov bx,47*0x25
.look:  cmp bx,di
        jz .on
        mov eax,[bx+REC+0xa]
        cmp eax,[di+REC+0xa]
        jnz .on
        imul bx,si,4
        jmp short own
.on:    sub bx,byte 0x25
        jns .look
        jmp short lying         ; (on a square of their own: nothing to do)

pose:   movzx bx,byte [es:bx+0x1f]  ; the way they face, 0 to 7
        cmp bx,7
        jbe .way
        xor bx,bx
.way:   movzx ax,byte [bx+0x141c]
        add ax,ax
        les bx,[0x6573]
        add bx,ax
        imul ax,[di+REC+0x16],0x48
        add bx,ax
        mov dx,[es:bx]
        movzx ax,byte [di+REC+0x18]
        mov byte [bp-5],1
        cmp ax,dx
        jz .same
        push dx
        push si
        at 0x2d48
        call 0x21e0:0x271e      ; (relocated)
        add sp,4
.same:  or byte [di+REC],1
        jmp short place

lying:  cmp byte [bp-6],0
        jnz near end            ; someone down stays where they lie
        mov byte [bp-5],0
place:  les bx,[bp+8]
        push dword [es:bx+0xa]  ; the leader's feet: -4 across, -2 down
        pop dword [bp-4]
        lea ax,[bp-2]
        push ax
        dec ax
        dec ax
        push ax
        at 0x2d7b
        call 0x46bd:0xa2        ; (relocated)
        mov eax,[bp-4]          ; (its two words come off the stack with the next call's)
        push eax
        xor al,1                ; (a dot off: the call does nothing for whoever is there already)
        mov [di+REC+0xa],eax    ; (first, or it takes the mark off the square they leave, where the other one stays)
        push si
        at 0x2d8e
        call 0x21e0:0x4129      ; (relocated): on a free square there
        add sp,10
        cmp byte [bp-5],0
        jz .mark
        mov ax,[di+REC+1]
        shl ax,3
        les bx,[0x67b7]
        add bx,ax
        and byte [es:bx+5],0xbf
.mark:  imul bx,si,0x13
        mov eax,[di+REC+0xa]
        shr eax,4               ; their square, both words of it at once
        and ah,0x0f
        jmp short row

record: mov es,ax               ; ES:BX: the member's sheet
        imul bx,si,3
        imul ax,[es:bx+0xc34],0x31
        les bx,[0x19c9]
        add bx,ax
        ret

        at 0x2dd3
row:    mov dx,0x3f49           ; (relocated)
        mov es,dx
        mov [es:bx+0x8a3],eax
        jmp short arrived

again:  pop ax
        shl byte [bp-6],1       ; whoever hasn't walked since a load has no mark on their square, which looks free then:
        jz end                  ; so once more, from there
        jmp near shares

        at 0x2de9
        mov dx,0x3f49           ; (relocated; not run)
        at 0x2df3
        mov dx,0x3f49           ; (relocated; not run)
arrived: mov word [es:bx+0x8a7],0xf
        push 1
        push si
        at 0x2e02
        call 0x1d40:0x10ae      ; (relocated)
        pop ax
        jmp short again
end:    pop di
        pop si
        leave
        retf
        at 0x2e0e
%endif
