; DSUN.EXE 764BCh (159 bytes, overlay code): the middle of the routine that adds an effect to a creature (76442h: [BP+6] the
; creature, [BP+8] the caster, [BP+0Ah] the spell, [BP+0Ch] the effect, [BP+0Eh] its time in seconds, less than 0 with
; none, [BP+12h] its amount, [BP-1] its handle): it fills in entry SI of the effects' table. The game found the entry
; again for each field; here it is found once, and the room holds the Player's Handbook's rule for the Web: Strength
; breaks through it, a foot a round with 13 to 17 and two feet with 18 and more, so a square of 5 feet holds somebody
; for 5 rounds or 3. Below 13 it holds as it did, until it is taken off.
; The game's "mov ax" of the table's segment stay where they were (SEGMENT): the overlay manager fills them in.
; The 8 bytes at +69h are the game's too, where the helper makes an Acid's time rounds (acid_rounds): so two patches,
; web_time before them and web_time_entry after (gamepatch); Wake of the Ravager's rav_web_time.asm sets its own numbers. Test: test_web_time.py.
%ifndef EFFECTS
%define EFFECTS 0x390           ; the effects' table's selector
%define ENTRY 0x106             ; an entry: the creature, the caster, the spell (words), the effect, the handle, the
%define ORDER_BEFORE 0x284      ; time with no clock, the amount (bytes). ORDER_BEFORE: how much lower the fight's
%define ORDER 0xC37             ; list is (paragraphs), and the word in its 3 bytes a creature: the creature's record
%define CREATURES 0x1665
%define CREATURE_SIZE 0x3A
%define STR_NOW 0x22
%endif
WEB equ 24                      ; (the same number in both games)
ROUND equ 60

%define ACID_ROUNDS 0x66, 0x81, 0x7E, 0x0E, 0xF1, 0xD8, 0xFF, 0xFF

%macro SEGMENT_AT 1
        times %1 - ($ - $$) nop
        mov ax, EFFECTS
%endmacro

bits 16
        cmp word [bp+0x0A], byte WEB
        SEGMENT_AT 0x05
        jne short .fields
        sub ax, ORDER_BEFORE
        mov es, ax
        imul bx, di, 3
        mov bx, [es:bx+ORDER]
        SEGMENT_AT 0x17
        imul bx, bx, CREATURE_SIZE
        add bx, [CREATURES]
        mov es, [CREATURES+2]
        SEGMENT_AT 0x26
        mov dl, [es:bx+STR_NOW]
        sub dl, 13
        jb short .fields
        cmp dl, 18 - 13
        SEGMENT_AT 0x38
        mov ax, 3 * ROUND
        jae short .time
        mov ax, 5 * ROUND
.time:  mov [bp+0x0E], ax
        and word [bp+0x10], byte 0
.fields:
        SEGMENT_AT 0x4A
        mov es, ax
        imul bx, si, 10
        mov dl, [bp+0x12]
        mov [es:bx+ENTRY+9], dl
        SEGMENT_AT 0x5C
        mov eax, [bp+0x08]
        mov [es:bx+ENTRY+2], eax
        times 0x69 - ($ - $$) nop
        db ACID_ROUNDS          ; ("cmp dword [bp+0Eh],-9999", the helper's: ES:BX the entry; its answer isn't needed)
        mov [es:bx+ENTRY], di
        mov dl, [bp+0x0C]
        mov dh, [bp-1]
        mov [bp-0x0C], dh
        SEGMENT_AT 0x7F
        mov [es:bx+ENTRY+6], dx
        cmp dword [bp+0x0E], byte 0
        jl short $$ + 0xCD      ; (76589h: no time)
        mov [bp-0x0E], di
        SEGMENT_AT 0x92
        mov byte [es:bx+ENTRY+8], 0
        times 0x9F - ($ - $$) nop
