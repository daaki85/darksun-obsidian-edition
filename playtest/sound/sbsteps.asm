; sbsteps.com: a full-scale square wave through the Sound Blaster (220h, IRQ 5, DMA 1), once for each
; setting of its mixer in the table below, 0.2 s each with a third of a second between: for reading off
; a recording how loud an emulator plays each of the mixer's volumes (README.md here;
; playtest/logs/2026-12-13-recompiled-sound-levels.md). It needs no game.
; nasm -f bin -o SBSTEPS.COM sbsteps.asm
        org 100h
BASE    equ 220h
LEN     equ 2222                        ; bytes a burst: 0.2 s at 11,111 Hz

start:  mov ax, 350Dh                   ; IRQ 5's handler: ours, for the block's end
        int 21h
        mov [old_off], bx
        mov [old_seg], es
        mov dx, irq5
        mov ax, 250Dh
        int 21h
        in al, 21h
        mov [old_mask], al
        and al, 0DFh                    ; IRQ 5 let through
        out 21h, al

        mov dx, BASE + 6                ; the DSP reset
        mov al, 1
        out dx, al
        call tick
        xor al, al
        out dx, al
        call tick
        mov dx, BASE + 0Ah
        in al, dx                       ; (AAh)
        mov al, 0D1h                    ; the speaker on
        call dsp

        push ds                         ; the square wave: eight bytes up, eight down
        pop es
        mov di, buf
        mov cx, 2 * LEN
        xor bx, bx
.fill:  mov al, 0FFh
        test bl, 8
        jz .put
        xor al, al
.put:   stosb
        inc bx
        loop .fill

        mov ax, cs                      ; where the buffer is: its page and its address in the page
        mov dx, ax
        shr dx, 12
        shl ax, 4
        add ax, buf
        adc dx, 0
        mov bx, ax
        add bx, LEN - 1                 ; a DMA block must not cross a page: the second half then
        jnc .fits
        add ax, LEN
        adc dx, 0
.fits:  mov [addr], ax
        mov [page], dl

        mov si, steps
.next:  lodsb                           ; a step: pairs of register and value, FFh ends the pairs, FEh ends all
        cmp al, 0FEh
        je .done
        cmp al, 0FFh
        je .play
        mov dx, BASE + 4
        out dx, al
        lodsb
        inc dx
        out dx, al
        jmp .next
.play:  call burst
        mov cx, 6
.wait:  call tick
        loop .wait
        jmp .next

.done:  mov dx, BASE + 4                ; the mixer as it was at the start
        xor al, al
        out dx, al
        inc dx
        out dx, al
        mov al, [old_mask]
        out 21h, al
        push ds
        mov dx, [old_off]
        mov ds, [old_seg]
        mov ax, 250Dh
        int 21h
        pop ds
        mov ax, 4C00h
        int 21h

burst:  mov al, 5                       ; DMA channel 1 masked,
        out 0Ah, al
        xor al, al
        out 0Ch, al
        mov al, 49h                     ; a single cycle out of memory,
        out 0Bh, al
        mov ax, [addr]
        out 02h, al
        mov al, ah
        out 02h, al
        mov al, [page]
        out 83h, al
        mov ax, LEN - 1
        out 03h, al
        mov al, ah
        out 03h, al
        mov al, 1                       ; and let go
        out 0Ah, al
        mov al, 40h                     ; 1,000,000 / (256 - 166) = 11,111 Hz
        call dsp
        mov al, 166
        call dsp
        mov al, 14h                     ; play LEN bytes once
        call dsp
        mov al, (LEN - 1) & 0FFh
        call dsp
        mov al, (LEN - 1) >> 8
        call dsp
        ret

dsp:    push ax                         ; a byte to the DSP, once it is ready
        mov dx, BASE + 0Ch
.busy:  in al, dx
        test al, 80h
        jnz .busy
        pop ax
        out dx, al
        ret

tick:   push ax                         ; until the BIOS's clock ticks (up to 55 ms)
        push es
        mov ax, 40h
        mov es, ax
        mov ax, [es:6Ch]
.same:  cmp ax, [es:6Ch]
        je .same
        pop es
        pop ax
        ret

irq5:   push ax
        push dx
        mov dx, BASE + 0Eh              ; the DSP's interrupt taken
        in al, dx
        mov al, 20h
        out 20h, al
        pop dx
        pop ax
        iret

; the mixer's settings, a burst after each: the voice volume (04h) through its sixteen steps, the master
; volume (22h) at two settings with the voice full, the voice's left and right halves, and the mixer's reset
steps:
%assign n 0
%rep 16
        db 04h, n * 11h, 0FFh
%assign n n + 1
%endrep
        db 04h, 0FFh, 22h, 77h, 0FFh
        db 22h, 0BBh, 0FFh
        db 22h, 0FFh, 04h, 0F0h, 0FFh
        db 04h, 0Fh, 0FFh
        db 04h, 77h, 0FFh
        db 00h, 00h, 0FFh
        db 0FEh

old_off dw 0
old_seg dw 0
old_mask db 0
addr    dw 0
page    db 0
buf:    times 2 * LEN db 0
