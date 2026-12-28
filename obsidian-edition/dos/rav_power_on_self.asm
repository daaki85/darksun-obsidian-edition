; Wake of the Ravager's DSUN.EXE 5F4B2h to 5F538h (overlay code): Shattered Lands' power_on_self.asm in the
; sequel. Its lists (creature sheet +40h) hold Energy Containment, Absorb Disease, Enhanced Strength and the defences
; beside the attacks, up to Thought Shield, 33: past ATTACKS' bits, so asked for first. That leaves no room where the
; power is drawn for giving it to its user: SELF is after the pushes for the distance, made in fewer bytes. Between
; the two is the game's test of a clear line, whose call the overlay manager fills in. Bytes: ravager's power_on_self
; and power_on_self_far. Test: test_power_on_self.py.
bits 16
cpu 386
PLACES  equ 0x67C5              ; DS: where each in the fight stands (x, y), 25h bytes each
PLACE_SIZE equ 0x25
DRAWN   equ 0x5F4B2
CLEAR   equ 0x5F4F3             ; (the clear line's call and test)
SPAN     equ 0x5F502
SPAN_END equ 0x5F538             ; (the distance's call)
ATTACKS equ 0x1F | 1 << 8 | 1 << 20 | 1 << 21 | 1 << 22 | 1 << 25 | 1 << 26 | 1 << 31 ; (as power_on_self.asm)

        movzx cx, byte [es:bx]
        mov [bp - 2], cx
        cmp cl, 32
        jae self
        mov eax, ATTACKS
        bt eax, ecx
        jnc self
aimed:  mov cl, 4
        push 0
        imul bx, [bp + 8], PLACE_SIZE
        mov ax, [bx + PLACES + 2]
        shr ax, cl
        push ax
        mov ax, [bx + PLACES]
        shr ax, cl
        push ax
        push 0
        imul bx, si, PLACE_SIZE
        mov ax, [bx + PLACES + 2]
        shr ax, cl
        push ax
        mov ax, [bx + PLACES]
        shr ax, cl
        push ax
        times CLEAR - DRAWN - ($ - $$) nop
        db 0x9A, 0xA4, 0, 0x40, 0, 0x83, 0xC4, 0x0C, 0x0B, 0xC0, 0x74, 3, 0xE9, 0xE4, 0 ; (the game's own)

        imul bx, [bp + 8], PLACE_SIZE
        mov ax, [bx + PLACES + 2]
        shr ax, 4
        push ax
        mov ax, [bx + PLACES]
        shr ax, 4
        push ax
        imul bx, si, PLACE_SIZE
        mov ax, [bx + PLACES + 2]
        shr ax, 4
        push ax
        mov ax, [bx + PLACES]
        shr ax, 4
        push ax
        jmp short distance
self:   mov [bp + 8], si
        jmp short aimed
        times SPAN_END - DRAWN - ($ - $$) nop
distance:
