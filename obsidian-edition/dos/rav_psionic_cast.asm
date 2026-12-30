; Wake of the Ravager's DSUN.EXE, the overlay at 642E0h: Energy Containment's save, as Shattered Lands'
; psionic_powers.asm (energy_saved, energy_save). Bytes: psionicbook.WAKE. Test: test_psionic_book.py.
bits 16
cpu 386
BASE equ 0x642E0
%macro place 1             ; what follows starts at the file's %1
        times (%1 - BASE) - ($ - $$) db 0xF1
%endmacro
%macro to 1                ; NOPs up to it
        times (%1 - BASE) - ($ - $$) nop
%endmacro
%define G(x) (x - BASE)
        place 0x651DF           ; --- energy_saved
        jne short .none
        test byte [bp - 0x17], 4
        je short .half
        mov ax, [bp + 0x0C]
        test ax, 0xFD79
        jne short .half
        test al, 0x86
        je short .half
.none:  and dword [bp - 6], byte 0
.half:  shr dword [bp - 6], 1
        jmp short G(0x65222)
        to 0x651FE
        place 0x665FD           ; --- drain_adds
        or [bp - 0x13], al      ; (the game adds what the target's Extra Hit Points give: only if some were given now,
        nop                     ; or an older drain's came again)
        place 0x66E59           ; --- energy_save
        test byte [bp - 0x0C], 0x86
        je short G(0x66E68)
        test byte [bp - 0x13], 4
        je short G(0x66E68)
        shl byte [bp - 2], 1
        to 0x66E68
