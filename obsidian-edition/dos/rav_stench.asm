; Wake of the Ravager's Channel Stench leaves out the priest who breathes it (ravager.py's stench_* patches; the why is
; there). Four pieces of the program, each put over the game's own bytes: nasm -f bin -DPART=n. No byte the loader fixes
; up is moved (the far selectors at 7EA7Ah and 7F5D2h stay where they are, in an instruction that does no harm).
bits 16
STENCH     equ 130                      ; (its area's first word, the area's key; no spell is 130 + 256)
TURN       equ 0x426D                   ; DS: whose turn it is
AREAS      equ 0x3D0                    ; (the selector, as the file has it)

%if PART = 1                            ; 7EA6Eh: an area spell's area put down. [BP-0Ch] its entry, [BP+0Ah] the cast's
org 0xEA6E                              ;   kind (2 a priest's), kept with each piece of a lasting area in three bits
        les bx, [bp - 0x0C]
        mov al, [es:bx + 2]
        and al, 0x0F
        cmp al, 1
        mov dx, AREAS                   ; (as it was: the loader's word)
        je .instant
        cmp byte [es:bx], STENCH
        jne .kind
        mov al, [TURN]
        cmp al, 4
        jae .kind
        or al, 4                        ; (a member's Channel Stench: 4 and the member, in the kind's place)
        jmp short .push
.instant:
        les bx, [bp - 8]
        mov al, [es:bx + 0x17]
        push ax
        push si
        push ss
        lea ax, [bp - 0x44A]
        push ax
        push dword [bp + 0x10]
        push cs
        call 0x03CA
        add sp, 0x0C
        jmp short 0xEADE
.kind:  mov al, [bp + 0x0A]
.push:
%elif PART = 2                          ; 7F5CCh: what an area does to a creature (CX) in it; ES:BX the area's entry
org 0xF5CC
        call 0xF63D
        je short 0xF5F0                 ; (nothing)
%elif PART = 3                          ; 7F606h: the game's four calls with one set of words pushed, and SPARED after them
org 0xF606
        push word [bp + 0x0C]
        push word [bp + 0x0A]
        cmp dx, byte 100
        je .wall
        cmp dx, byte 90
        je .wall
        cmp dx, byte 109
        je .wall
        cmp dx, 221
        je .plague
        push dx
        push cx
        push cs
        call 0xF6DC
        add sp, 8
.done:  jmp short 0xF603
.wall:  push cx
        push cs
        call 0xF409
        jmp short .three
.plague:
        push cx
        push cs
        call 0xF539
.three: add sp, 6
        jmp short .done
; ZF set if the area is a Channel Stench's and the creature the member who breathed it; the kind made a priest's again
spared: cmp byte [es:bx], STENCH
        jne .ret
        mov al, [bp + 0x0C]
        sub al, 4
        jb .ret                         ; (no member's: ZF clear)
        cbw
        mov byte [bp + 0x0C], 2
        cmp ax, cx
.ret:   ret
        times 0xF652 - 0xF606 - ($ - $$) nop
%endif
