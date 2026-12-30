; Wake of the Ravager's DSUN.EXE, the overlay at 83400h: Shattered Lands' psionic_powers.asm in the sequel's
; layout (its Protection from Normal Missiles and Inertial Barrier share effect 47).
; Bytes: psionicbook.WAKE. Test: test_psionic_book.py.
bits 16
cpu 386
BASE equ 0x83400
%macro place 1             ; what follows starts at the file's %1
        times (%1 - BASE) - ($ - $$) db 0xF1
%endmacro
%macro to 1                ; NOPs up to it
        times (%1 - BASE) - ($ - $$) nop
%endmacro
%define G(x) (x - BASE)
PLACES equ 0x67C5
PLACE_SIZE equ 0x25
EFFECTS equ 0x24D
COUNT equ 0x2100
IB equ 240
SIDE_OF equ 0x834BE         ; AL the side of the thing BX, a summons on the party's (ravager.py's prayer_side)
        place 0x835FA           ; --- barrier_call
        call barrier
        mov ax, si
        to 0x83602
        place 0x83A59           ; --- barrier
        jmp short G(0x83A80)
barrier:                        ; SI what is left of damage SI on thing DI
        or si, si
        jg short .some
        xor si, si
.out:   ret
.some:  test byte [bp + 0x12], 0x7B
        je short .out
        mov bx, [bp]
        cmp byte [ss:bx + 0x14], 0
        jne short .in
        mov ax, [bp + 0x14]
        inc ax
        je short .out
        cmp al, 237 + 1
        je short .out
.in:    jmp barrier_in
        to 0x83A80
        place 0x8436B           ; --- missile_effect
        mov dl, 47
        call find
        jne short G(0x84387)
        to 0x84375
        place 0x84452           ; --- breath_effect
        mov dl, 47
        call find
        jne short G(0x8445F)
        to 0x8445C
        place 0x846B5
        db mind_bar_step - G(0x846B6)
        place 0x84721           ; --- mind_bar_powers
        test word [es:bx + 5], 0x0102
        je short G(0x84771)
        cmp si, byte -1
        je short G(0x84771)
        jmp short bar_effect
mind_bar_step:
        jmp mind_bar_on
        to 0x84734
bar_effect:
        push si
        call 0xB8:3
        pop cx
        mov bx, ax
        mov es, dx
        mov al, [es:bx + 0x19]
        cmp al, 0x45
        je short bar_not
        cmp al, 0x5B
        je short bar_not
        jmp short G(0x84771)
bar_not:
        jmp G(0x84562)
bar_resist:
        push word [bp + 0x14]
        push si
        push di
        to 0x84756
        call 0x598:0x7A
        add sp, byte 6
        or al, al
        jne short bar_not
        jmp short G(0x8471E)
bar_test:                       ; (AX 0 for the two powers, ES:BX from mind_bar_on)
        jne short G(0x8471E)
        test byte [es:bx + 8], 1
        jne short bar_resist
        jmp short G(0x8471E)
        to 0x84771
        place 0x84AFC           ; --- mind_bar_chance
        test byte [bp - 0x0A], 1
        jmp short mind_bar
        to 0x84B02
bar_read:
        place 0x84B20
bar_add:
        place 0x84B31           ; --- mind_bar
        jmp short G(0x84B4F)
mind_bar:
        je short G(0x84B24)
        lea ax, [si - 255]
        shr ax, 1
        jne short bar_read
        inc ax                  ; (1 + 75: the game stops it on a d100 under this, 75 in 100)
        mov [bp - 2], ax
        jmp short bar_add
mind_bar_on:                    ; Mind Bar's own roll for Domination and Mass Domination
        lea ax, [si - 255]
        shr ax, 1
        les bx, [bp + 8]
        jmp bar_test
        to 0x84B4F
        place 0x85189           ; --- energy_half
        sar si, 1
        jmp short .kinds
.half:  sar si, 1
        jmp short G(0x851C0)
        nop
.kinds: mov ax, [bp + 0x0C]
        test ax, 0xFD79
        jne short G(0x851A5)
        test al, 0x86
        je short G(0x851A5)
        test byte [es:bx + 9], 4
        jne short .half
        place 0x85A86           ; --- prayer_skip
        db control - G(0x85A87)
        place 0x85A87           ; --- to_hit
        mov dl, 0x48
        call find
        db 0xB9, 0x88, 3
        jne short control
        push word [es:bx + 2]   ; (Prayer: +1 from the attacker's side, else -1)
        mov bx, di
        nop
        nop
        db 0xB8, 0x70, 3
        call G(SIDE_OF)
        mov cl, al
        pop bx
        call G(SIDE_OF)
        cmp al, cl
        je short .same
        dec si
        dec si
.same:  inc si
        jmp short control
        nop
        nop
        db 0xB9, 0x70, 3
        to 0x85ABD
        db 0xB8, 0x88, 3
        to 0x85AC9
control:
        mov dl, 20
        call find
        nop
        db 0xB9, 0x88, 3
        jne short .done
        cmp word [es:bx + 4], 239
        jne short .done
        sub si, byte 6
.done:  jmp short G(0x85AFC)
        to 0x85AFC
        place 0x86105           ; --- heal
heal:   push bp
        mov bp, sp
        push si
        imul bx, [bp + 6], byte 3
        mov si, [bp + 8]
        to 0x86114
        mov ax, 0x388
        mov es, ax
        imul ax, [es:bx + 0xC34], byte 0x31
        les bx, [0x19C9]
        add bx, ax
        push si
        cmp byte [es:bx + 0x14], 7
        jae short .dead
        pop ax
        imul ax, [es:bx + 4], byte 0x48
        push es
        to 0x86136
        db 0xBA, 0x88, 3
        push bx
        les bx, [0x19C5]
        add bx, ax
        mov ax, [es:bx + 8]
        pop bx
        pop es
        sub ax, [es:bx]
        push ax
        cmp ax, si
        jle short .room
        mov ax, si
.room:  or ax, ax
        jg short .add
        xor ax, ax
.add:   add [es:bx], ax
        to 0x8615F
        db 0xBA, 0x88, 3
        sub si, ax
        mov al, [es:bx + 0x14]
        cmp al, 2
        je short .up
        cmp al, 3
        jne short .dead
.up:    mov byte [es:bx + 0x14], 1
.dead:  pop dx
        mov ax, si
        pop si
        pop bp
        retf
        to 0x86182
find:                           ; ZF, ES:BX: the first effect DL on thing DI, but Inertial Barrier's
        mov ax, 0x370
        mov es, ax
        mov cx, [COUNT]
        inc cx
        mov bx, EFFECTS - 10
.next:  add bx, byte 10
        loop .look
        ret
.look:  cmp word [es:bx + 4], IB
        je short .next
        cmp [es:bx], di
        jne short .next
        cmp [es:bx + 6], dl
        jne short .next
        ret
        to 0x861AB
under_barrier:                  ; CF: thing DI in reach of someone's Inertial Barrier
        mov ax, 0x370
        mov es, ax
        mov cx, [COUNT]
        inc cx
        mov bx, EFFECTS - 10
.step:  add bx, byte 10
        loop .look
        ret
.look:  cmp word [es:bx + 4], IB
        jne short .step
        push bx
        push di
        imul bx, [es:bx], byte PLACE_SIZE
        to 0x861CC
        db 0xBA, 0x88, 3
        imul di, di, byte PLACE_SIZE
        mov ax, [bx + PLACES]
        mov dx, [bx + PLACES + 2]
        sub ax, [di + PLACES]
        cwde
        imul eax, eax
        to 0x861E7
        db 0xBB, 0x88, 3
        sub dx, [di + PLACES + 2]
        movsx edx, dx
        imul edx, edx
        add eax, edx
        cmp eax, 36 * 36 + 1
        to 0x86206
        db 0xBB, 0x88, 3
        pop di
        pop bx
        jnc short .step
        mov bx, [bp]            ; (the damage's caller's frame, for barrier_in)
        ret
drained_most:
        cmp ax, dx
        jle short .none         ; (nothing left over, or 10 over already)
        mov cx, 4               ; (some are given: drain_adds)
        mov dx, 3600
        ret
.none:  xor cx, cx
        ret
        to 0x86225
        db 0xBB, 0x88, 3
drained_2:
        or dx, dx
        jle short .over
        xor dx, dx
.over:  neg dx                  ; (DX the hit points over the most before)
        add ax, dx              ; (AX the effect's amount: all this power has given, 10 at most)
        cmp ax, byte 10
        jle short .most
        mov al, 10
.most:  jmp short drained_most
        to 0x8623D
        place 0x862DB           ; --- drain
        call drained
        push cx
        je short G(0x862F4)
        push ax
        push byte 0
        push dx
        push byte 0x22
        push word [bp + 0x0C]
        push si
        push si
        to 0x862EC
        place 0x862F4           ; --- drain_up
        push si
        to 0x862F9
        db 0xB8, 0x88, 3
        push cs
        call heal
        add sp, byte 4
        pop si
        pop bp
        retf
        to 0x86306
barrier_shot:
        push byte 0
        mov bx, [ss:bx]         ; (past the damage routine's far entry, 64F5Fh, to the attack's frame)
        mov bx, [ss:bx]
        push word [ss:bx - 0x12]
        push word [ss:bx - 0x10]
        call 0x568:0x66
        jmp short barrier_off
barrier_in:                     ; Inertial Barrier takes its roll of the attacker's dice
        call under_barrier
        jnc short barrier_off.out
        cmp byte [ss:bx + 0x14], 0
        jne short barrier_shot
        push di                 ; (for the dice log: whose barrier's roll it is)
        push byte 0
        push word [ss:bx + 0x1C]
        push word [bp + 0x14]
        to 0x86335
        call 0x608:0x70
        pop cx
barrier_off:
        add sp, byte 6
        sub si, ax
        jns short .out
        xor si, si
.out:   ret
drained_own:
        push ax
        push si
        push cs
        call heal
        pop cx
        pop cx
        jmp drained_2
        to 0x86352
        place 0x863DB           ; --- graft
        db graft - G(0x863DC)
        place 0x863EA
graft:  test byte [bp - 3], 4
        je short G(0x86407)
        inc si
        jmp short G(0x86407)
drained:                        ; what Life Draining gives: AX the extra hit points, DX their seconds, ZF none, CX 4 for drain_adds
        mov ax, [bp + 0x0A]
        mov dx, 600
        xor cx, cx              ; (Vampiric Touch heals nobody)
        cmp word [bp + 0x0C], 243
        je near drained_own
        ret
        to 0x86407
