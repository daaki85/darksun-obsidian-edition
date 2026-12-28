; Shattered Lands' DSUN.EXE 5A7F4h (66 bytes, overlay code), in the computer's use of a psionic power (5A773h): it
; draws one of its list's (creature sheet +46h, ES:BX+1Ch) and aims it at the foe it was given, whatever the power
; is. So a psurlon's Superior Invisibility and Inertial Barrier came to the party. A power that isn't an attack
; goes to its user: ATTACKS has a bit for each that does. Then the game's own test of a clear line between the
; two, its arguments pushed in fewer bytes. Bytes: gamepatch's power_on_self; Wake of the Ravager's:
; rav_power_on_self.asm. Test: test_power_on_self.py.
bits 16
cpu 386
PLACES  equ 0x669D              ; DS: where each in the fight stands (x, y), 32 bytes each
PLACE_SIZE equ 32
; Detonate, Disintegrate, Project Force, Ballistic Attack, Control Body, Life Draining, Domination, Mass
; Domination, Psychic Crush, Ego Whip, Id Insinuation, Psionic Blast
ATTACKS equ 0x1F | 1 << 8 | 1 << 20 | 1 << 21 | 1 << 22 | 1 << 25 | 1 << 26 | 1 << 31

        movzx cx, byte [es:bx + 0x1C]   ; the power drawn, less 8Ah
        mov [bp - 4], cx
        mov eax, ATTACKS
        bt eax, ecx             ; (CL's low five bits: no list here has a power past 31)
        jc .aimed
        mov di, si
.aimed: push 0
        imul bx, di, PLACE_SIZE
        mov ax, [bx + PLACES + 2]
        shr ax, 4
        push ax
        mov ax, [bx + PLACES]
        shr ax, 4
        push ax
        push 0
        imul bx, si, PLACE_SIZE
        mov ax, [bx + PLACES + 2]
        shr ax, 4
        push ax
        mov ax, [bx + PLACES]
        shr ax, 4
        push ax
        times 66 - ($ - $$) nop
