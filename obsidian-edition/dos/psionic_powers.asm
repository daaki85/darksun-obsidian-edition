; Shattered Lands' DSUN.EXE, the overlay at 78BA0h: psionic powers by the Complete Psionics Handbook, in the
; program's own bytes (longer code of the game's made shorter, and the bytes other patches left as NOPs):
; - Energy Containment (p. 52): the save's d20 doubled against fire, cold and electricity; made, no damage,
;   failed, half (energy_save, energy_saved, energy_half).
; - Inertial Barrier (p. 46): takes a roll of the attacker's own dice, no plusses, from missiles, flames, acid,
;   gas and some breath, for everyone within 3 yards of the psionicist; never Project Force, pure magic, raw
;   heat or cold, or light (barrier_call, barrier, under_barrier, near_by, barrier_in; missile_effect and
;   breath_effect no longer stop the lot). It keeps the game's effect 28, Protection from Normal Missiles' too:
;   the effect's spell tells the two apart (find leaves the barrier's out).
; - Mind Bar (p. 88): its 75% against Domination and Mass Domination too, which powers skipped (mind_bar...).
; - Life Draining (p. 52): the user's wounds first, the rest extra hit points for an hour, 10 at most (drain...).
; - Graft Weapon (p. 60): +1 damage beside its +1 to hit (graft).
; - Control Body (p. 43): the one controlled attacks at -6 (to_hit, Prayer's +1 and -1 kept, shorter).
; The words at the "db 0xB9, 0x60, 3" lines are the overlay manager's to fix up: a harmless "mov reg" holds each
; in place. Bytes: psionicbook.SL. The sequel's: rav_psionic_powers.asm. Test: test_psionic_book.py.
bits 16
cpu 386
BASE equ 0x78BA0
%macro place 1             ; the rest starts at the file's %1
        times (%1 - BASE) - ($ - $$) db 0xF1
%endmacro
%macro to 1             ; NOPs up to it
        times (%1 - BASE) - ($ - $$) nop
%endmacro
%define G(x) (x - BASE)
PLACES equ 0x669D
EFFECTS equ 0x106
COUNT equ 0x1E24
IB equ 143
        place 0x78DD0              ; --- energy_saved
        jne short .none
        test byte [bp - 0x0E], 0x20
        je short .half
        mov ax, [bp + 0x0C]
        test ax, 0xFD79
        jne short .half
        test al, 0x86
        je short .half
.none:  and dword [bp - 6], byte 0
.half:  shr dword [bp - 6], 1
        jmp short G(0x78E32)
        to 0x78DEF
        place 0x78E55              ; --- damage_short
        mul word [bp - 6]
        mov bx, 100
        div bx
        les bx, [bp + 0x0E]
        mov [es:bx], ax
        or ax, ax
        je short G(0x78E98)
        jmp short G(0x78E84)
drained:                        ; what Life Draining gives: AX the extra hit points, DX their seconds, ZF none, CX 4 for drain_adds
        mov ax, [bp + 0x0A]
        mov dx, 600
        cmp word [bp + 0x0C], 146
        jne short .back
        push ax
        push si
        push cs
        call heal
        pop cx
        pop cx
        or dx, dx
        jmp drained_2
.back:  ret
        to 0x78E84
        place 0x78E98              ; --- picture_short
        mov bx, si
        shl bx, 5
        mov ax, 0x3B0
        mov es, ax
        mov ax, [es:bx + 0x44]
        cmp ax, byte -1
        jne short .set
        mov al, [es:bx + 0x47]
        cbw
        cmp ax, byte -1
        je short .set
        imul bx, ax, byte 0x12
        times 8 nop
        mov ax, 0x3A8
        mov es, ax
        mov ax, [es:bx + 3]
.set:   mov [bp - 0x22], ax
        jmp short G(0x78F0F)
near_by:                        ; CF: thing DI within 3 yards (36 of the map's units) of the one who owns ES:BX
        push bx
        push di
        mov bx, [es:bx]
        shl bx, 5
        shl di, 5
        mov ax, [bx + PLACES]
        db 0xBA, 0xA8, 3
        mov dx, [bx + PLACES + 2]
        sub ax, [di + PLACES]
        sub dx, [di + PLACES + 2]
        cwde
        pop di
        pop bx
        nop
        db 0x3D, 0xB0, 3
        imul eax, eax
        movsx edx, dx
        imul edx, edx
        add eax, edx
        cmp eax, 36 * 36 + 1
        jnc near under_barrier.step
        ret
        to 0x78F0F
        place 0x79472              ; --- drained_3
        jmp short G(0x79483)    ; (back from PROBE_GRACE_EFFECT, just before)
drained_3:
        cmp ax, dx
        jle short .none         ; (nothing left over, or 10 over already)
        mov cx, 4               ; (some are given: drain_adds)
        jmp drained_most
.none:  xor cx, cx
        ret
        to 0x79483
        place 0x796C1              ; --- drain_adds
        or [bp - 0x15], al      ; (the game adds what the target's Extra Hit Points give: only if some were given now,
        nop                     ; or an older drain's came again)
        place 0x79B6A              ; --- energy_save
        test byte [bp - 0x20], 0x86
        je short G(0x79B79)
        test byte [bp - 0x0C], 0x20
        je short G(0x79B79)
        shl byte [bp - 2], 1
        place 0x79D30              ; --- barrier_call
        call barrier
        to 0x79D38
        place 0x79F40              ; --- barrier
barrier:                        ; AX what is left of damage SI on thing DI
        or si, si
        jg short .some
        xor si, si
.out:   mov ax, si
        ret
.some:  test byte [bp + 0x12], 0x7B
        je short .out
        mov bx, [bp]
        cmp byte [ss:bx + 0x14], 0
        jne short .in
        mov ax, [bp + 0x14]
        inc ax
        je short .out
        cmp al, 140 + 1
        je short .out
.in:    jmp barrier_in
        to 0x79F66
        place 0x7A0CA              ; --- missile_effect
        mov dl, 0x1C
        call find
        jne short G(0x7A0DD)
        to 0x7A0D4
        place 0x7A14D              ; --- breath_effect
        mov dl, 0x1C
        call find
        jne short G(0x7A15A)
        to 0x7A157
        place 0x7A25D
        db 0x7A26F + 2 - 0x7A25E
        place 0x7A26F              ; --- mind_bar_powers
        jmp short G(0x7A287)
        lea ax, [si - 158]
        cmp ax, byte 2
        jae short G(0x7A287)
        les bx, [bp + 8]
        test byte [es:bx + 4], 1
        jne short G(0x7A25E)
        to 0x7A287
        place 0x7A29C              ; --- no_spell
        db G(0x7A2DA) - G(0x7A29D)
        place 0x7A2A5              ; --- find
        mov es, ax
        mov al, [es:bx + 0x49]
        cmp al, 0x22
        je short .not
        cmp al, 0x2F
        jne short G(0x7A2DA)
.not:   jmp G(0x7A1F0)
drained_most:
        mov dx, 3600
        ret
heal_dead:                      ; ZF: who ES:BX is is dead, and no cure is for them; DX the cwd of what is missing, turned
        not dx
        cmp byte [es:bx + 0x1C], 5
        ret
        to 0x7A2C3
find:                           ; ZF, ES:BX: the first effect DL on thing DI, but Inertial Barrier's
        mov ax, 0x390
        mov es, ax
        mov cx, [COUNT]
        inc cx
        mov bx, EFFECTS - 10
find_next:
        add bx, byte 10
        loop .look
        ret
.look:  jmp find_look
        to 0x7A2DA
        place 0x7A4EE              ; --- mind_bar_chance
        jmp short mind_bar
bar_75: mov word [bp - 0x0C], 75
        jmp short G(0x7A4FD)
        to 0x7A4F9
bar_add:
        place 0x7A50A
        jmp short G(0x7A528)
mind_bar:
        push si
        push cs
        call G(0x7B120)
        pop cx
        or ax, ax
        jne short bar_add
        lea ax, [si - 158]
        cmp ax, byte 2
        jb short bar_75
        jmp short G(0x7A4FD)
        to 0x7A528
        place 0x7B580              ; --- energy_half
        sar si, 1
        jmp short .kinds
.half:  sar si, 1
        jmp short G(0x7B5B7)
        nop
.kinds: mov ax, [bp + 0x0C]
        test ax, 0xFD79
        jne short G(0x7B59C)
        test al, 0x86
        je short G(0x7B59C)
        test byte [es:bx + 4], 0x20
        jne short .half
        place 0x7BC1D              ; --- heal
heal:   push bp
        mov bp, sp
        push si
        imul bx, [bp + 6], byte 3
        mov si, [bp + 8]
        to 0x7BC2C
        mov ax, 0x360
        mov es, ax
        imul ax, [es:bx + 0xC37], byte 0x3A
        les bx, [0x1665]
        add bx, ax
        imul ax, [es:bx + 4], byte 0x47
        push es
        push bx
        les bx, [0x1661]
        add bx, ax
        mov ax, [es:bx + 8]
        pop bx
        pop es
        sub ax, [es:bx]
        push ax
        cwd
        db 0xB9, 0x60, 3
        call heal_dead
        je short .told
        cmp ax, si
        jle short .room
        mov ax, si
.room:  and ax, dx
        add [es:bx], ax
        sub si, ax
.told:  push word [bp + 6]
        push cs
        call G(0x7C1CD)
        pop cx
        pop dx
        mov ax, si
        pop si
        pop bp
        retf
        to 0x7BC78
under_barrier:                  ; CF: thing DI in reach of someone's Inertial Barrier
        mov ax, 0x390
        mov es, ax
        mov cx, [COUNT]
        inc cx
        mov bx, EFFECTS - 10
.step:  add bx, byte 10
        loop .look
        ret
.look:  cmp byte [es:bx + 4], IB
        jne short .step
        jmp near_by
barrier_spell:
        push di                 ; (for the dice log: whose barrier's roll it is)
        push byte 0
        push word [ss:bx + 0x1C]
        push word [bp + 0x14]
        to 0x7BC9F
        call 0x598:0x70
        pop cx
        jmp short barrier_off
barrier_shot:
        push byte 0
        mov bx, [ss:bx]         ; (past the damage routine's far entry, 78BA8h, to the attack's frame)
        mov bx, [ss:bx]
        push word [ss:bx - 0x10]
        push word [ss:bx - 0x0E]
        to 0x7BCC0
        call 0x4E0:0x6B
barrier_off:
        add sp, byte 6
        sub si, ax
        jns short .out
        xor si, si
.out:   mov ax, si
        ret
barrier_in:
        call under_barrier
        jnc short barrier_off.out
        mov bx, [bp]
        cmp byte [ss:bx + 0x14], 0
        jne short barrier_shot
        jmp short barrier_spell
        to 0x7BCE2
        place 0x7BD28              ; --- drain
        call drained
        push cx
        je short G(0x7BD41)
        push ax
        push byte 0
        push dx
        push byte 0x45
        push word [bp + 0x0C]
        push si
        push si
        to 0x7BD39
        place 0x7BD41              ; --- drain_up
        push si
        push cs
        call G(0x7C1CD)
        pop cx
        pop ax                  ; (CX, for drain_adds)
        pop si
        pop bp
        retf
        place 0x7C23A              ; --- graft
        db graft - G(0x7C23B)
        place 0x7C249
graft:  test byte [bp - 4], 2
        je short G(0x7C266)
        inc si
        jmp short G(0x7C266)
drained_2:
        jle short .over
        xor dx, dx
.over:  neg dx                  ; (DX the hit points over the most before)
        add ax, dx              ; (AX the effect's amount: all this power has given, 10 at most)
        cmp ax, byte 10
        jle short .most
        mov al, 10
.most:  jmp drained_3
        to 0x7C266
        place 0x7C439              ; --- to_hit
        mov dl, 0x49
        call find
        db 0xB9, 0x60, 3
        jne short .control
        imul bx, [es:bx + 2], byte 3
        mov es, cx
        nop
        db 0xB8, 0x90, 3
        imul ax, [es:bx + 0xC37], byte 0x3A
        imul bx, di, byte 3
        imul bx, [es:bx + 0xC37], byte 0x3A
        les dx, [0x1665]
        nop
        db 0xB9, 0x60, 3
        add bx, dx
        add ax, dx
        mov cl, [es:bx + 0x1D]
        xchg ax, bx
        nop
        db 0xB8, 0x60, 3
        cmp cl, [es:bx + 0x1D]
        je short .same
        dec si
        dec si
.same:  inc si
.control:
        mov dl, 10
        call find
        nop
        db 0xB9, 0x60, 3
        jne short .done
        cmp byte [es:bx + 4], 142
        jne short .done
        sub si, byte 6
.done:  jmp short G(0x7C4AE)
find_look:
        cmp byte [es:bx + 4], IB
        je short .next
        cmp [es:bx], di
        jne short .next
        cmp [es:bx + 6], dl
        jne short .next
        ret
.next:  jmp find_next
        to 0x7C4AE
