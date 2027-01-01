; Wake of the Ravager's DSUN.EXE: places that gave a thing's number (0 to 2Fh, the creatures on the map) to a table
; of creature records (0 to 29h), or the other way round, all found by ElWardoLoco (ravager.py's target_sides to
; tarr_turns; tests/test_ravwardfaults.py assembles them again). One PART at a time: nasm -f bin -DPART=n, ORG the
; piece's place in its overlay. The game fills in an overlay's selector words as it loads it, so those stay where they
; were (AT), and one a piece lacks is read from another place in the same overlay (cs).
%define THING_RECORD 0xC34      ; (selector 388h: 3 bytes a thing, its record's number)
%define RECORDS 0x19C9          ; (far pointer, 31h bytes a record: sheet's number +4, side +15h, STR +19h, facing +1Fh)
%macro START 2                  ; (a place in the file, its overlay's)
%define FILE(x) ((x) - %2)
        org (%1) - (%2)
%define PLACE (%1)
%endmacro
%macro AT 1                     ; up to a place in the file
        times (%1) - PLACE - ($ - $$) nop
%endmacro

%if PART == 1                   ; target_sides: whom the computer's creature SI may pick (BX), shorter, for room
        START 0x5C40C, 0x5A920
        imul ax, si, 0x31
        les bx, [RECORDS]
        add bx, ax
        mov cl, [es:bx+0x15]
        mov dx, 1
        shl dx, cl
        xor bx, bx
        test dx, 0xF80
        jz .two
        or bl, 0x71
.two:   test dx, 0xC58
        jz .three
        or bx, 0x184
.three: test dx, 0x964
        jz .four
        or bx, 0x608
.four:  or cl, cl
        jnz .five
        or bx, 0xF80
.five:  cmp cl, 0xB
        je .six
        or bx, 0x800
.six:   jmp short FILE(0x5C4AE)
        ; ... the pieces that the rest of the routine calls. PICK: the place AX in the list ([bp-106h], 4 bytes each)
        ; kept as before, and the creature there: its number in [bp-8], free here, the flag after it set to 1
pick:   mov [bp-4], ax
        mov bx, ax
        shl bx, 2
        add bx, bp
        mov ax, [bx-0x106]
        mov ah, 1
        mov [bp-8], ax
        ret
same:   mov bl, [bp-8]          ; is AX the creature picked? (ZF)
        mov bh, 0
        cmp ax, bx
        ret
give:   pop dx                  ; the creature picked, as an argument
        mov al, [bp-8]
        mov ah, 0
        push ax
        jmp dx
sheet:  imul ax, si, 0x31       ; the chooser's sheet's number, for its level
        les bx, [RECORDS]
        add bx, ax
        mov ax, [es:bx+4]
        ret
plan:   cmp si, 0x30            ; its creature's record in SI, with CF set if it has one (270Fh, no creature: it has no
        jae .none               ;   plan). The caller leaves without CF: a piece that took its own way back off the
        imul bx, si, 3          ;   stack lost Dark Sun Recompiled its place in the game (issue 2077)
        mov es, [cs:FILE(0x5C614)]      ; (388h)
        mov si, [es:bx+THING_RECORD]
        imul bx, si, 4          ; (what the call took the place of)
        cmp si, 0x2A
.none:  ret
        AT 0x5C4AE
%elif PART == 2                 ; target_picked: the creature's number, not its place in the list
        START 0x5C51F, 0x5A920
        call FILE(PIECES)
        times 4 nop
%elif PART == 3                 ; target_entranced: who entranced the chooser
        START 0x5C547, 0x5A920
        call FILE(PIECES + 0x14)
%elif PART == 4                 ; target_sanctuary: whether the creature picked has Sanctuary
        START 0x5C552, 0x5A920
        call FILE(PIECES + 0x1C)
%elif PART == 5                 ; target_level: the level of the one who chooses, against Sanctuary
        START 0x5C55D, 0x5A920
        inc ax
        jz short FILE(0x5C58C)
        call FILE(PIECES + 0x25)
        times 3 nop
%elif PART == 6                 ; target_saves: who gets the saving throw
        START 0x5C576, 0x5A920
        call FILE(PIECES + 0x1C)
%elif PART == 7                 ; plan_of_thing: the plan of a creature forgotten (its turn, its target), by its record
        START 0x5B222, 0x5A920
        call FILE(PIECES + 0x33)
        jnc short FILE(0x5B275)
%elif PART == 8                 ; free_strength: the STR of thing [bp+6], who tries to break free
        START 0x82CA3, 0x81770
        imul bx, [bp+6], 3
        mov es, [cs:FILE(0x81BE5)]      ; (388h)
        mov dx, [es:bx+THING_RECORD]
        xor si, si
        imul ax, dx, 0x31
        les bx, [RECORDS]
        add bx, ax
        mov al, [es:bx+0x19]
        cmp al, 0x19
        jne .next
        mov si, 0x63
        jmp FILE(0x82D8E)
.next:  cmp al, 0x18
        jne .last
        mov si, 0x5F
        jmp FILE(0x82D8E)
.last:
        AT 0x82CD8
%elif PART == 9                 ; tarr_locals: room for the thing's place in the table (SI, free until 89EB0h)
        START 0x89D98, 0x897C0
        push byte 0             ; ([bp-4], a dword of 0)
        push byte 0
        push ax
        push si
        push di
        mov di, [bp+6]
        imul si, di, 3
        AT 0x89DA8
%elif PART == 10                ; tarr_facing: the way the thing itself faces, and the first turn two bytes later
        START 0x89DBD, 0x897C0
        mov es, [cs:FILE(0x899A9)]      ; (388h)
        imul ax, [es:si+THING_RECORD], 0x31
        les bx, [RECORDS]
        add bx, ax
        movzx bx, byte [es:bx+0x1F]
        and bl, 7
        shl bx, 1
        jmp [cs:bx+0x9C1]
        AT 0x89DDE
        push byte -1
        push byte 0
        push byte 2
        push di
        push di
%elif PART == 11                ; spikes_slow: a creature with Lowered Movement (53h), a third slower and never below 1
        START 0x5DD7D, 0x5A920  ; (called at 5B82Bh, its thing's number on the stack and its movement in AX)
        push ax
        push byte 0x53
        push di
        call far [cs:FILE(0x5C52A)]     ; (0D8h:0A8h, the effect's row or -1, by the address filled in there)
        pop dx
        pop dx
        mov dx, ax
        pop ax
        inc dx
        jz .done
        or ax, ax
        jz .done
        shl ax, 1
        xor dx, dx
        mov bx, 3
        div bx
        cmp ax, 1
        adc ax, 0
.done:  imul ax, ax, 10         ; (what the call took the place of)
        pop dx
        pop cx
        push dx
        ret
%elif PART == 12                ; item_moves: what each worn thing adds to movement (Promere's Armor by its object), shorter,
        START 0x855F3, 0x83400  ; and the sum never under 1: with the books' 6 a dwarf in all of it had -1, which a turn read as 255
        mov dl, [es:bx+0xE]     ; (AX the thing's object, ES:BX its record)
        cmp ax, 0x322
        je .three
        cmp ax, 0x323
        je .two
        cmp ax, 0x324
        jne .add
.two:   mov dl, -2
        jmp short .add
.three: mov dl, -3
.add:   call .creature
        add [es:bx+0x13], dl
        jmp FILE(0x856A5)
        AT 0x85678
.done:  call .creature
        cmp byte [es:bx+0x13], 0
        jge .whole
        mov byte [es:bx+0x13], 1
.whole: jmp FILE(0x856AE)
.creature:
        mov ax, [bp-6]
        imul ax, ax, 0x31
        les bx, [RECORDS]
        add bx, ax
        ret
        AT 0x856A5
        inc di                  ; (the loop's end, as it was but for where it goes)
        cmp di, [bp-2]
        jnl .done
%endif
