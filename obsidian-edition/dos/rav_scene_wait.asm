; Wake of the Ravager's DSUN.EXE: the game's delay (0:12FAh, file 64FAh; its argument milliseconds) with a second way to wait.
; It is the compiler's own and reads the timer's counter, which it takes to count down from 65536. The game runs the timer at
; 1000 Hz, where the counter starts from 1193, so each millisecond counts as 65536 counts and 400 ms are over in about 15.
; With the argument's top bit set the rest of it is a number of BIOS clock ticks (55 ms each), which the game keeps right.
; Every other caller waits as before: their pauses are seen in each fight, and nobody has asked for longer ones.
; ravager.py's scene_wait, tarr_pictures and tank_pictures; tests/test_ravscenewait.py assembles it. nasm -f bin.
        org 0x12FA
%define COUNT 0x12BF            ; (near: AX the counter, turned to count up; takes BX)
%define A_MS 0x3904             ; (counts a millisecond, 2386)
        push bp
        mov bp, sp
        sub sp, 4
        push si
        mov bx, [bp+6]
        test bh, bh
        js .ticks
        call COUNT
        mov si, ax
        mov ax, [A_MS]
        mul word [bp+6]
        add ax, si
        adc dx, 0
        mov [bp-2], dx
        mov [bp-4], ax
        jmp short .read
.loop:  cmp bx, si
        jae .same
        sub word [bp-2], 1      ; (the counter has started again)
        jb .done
.same:  mov si, bx
.read:  call COUNT
        mov bx, ax
        cmp word [bp-2], 0
        ja .loop
        cmp ax, [bp-4]
        jb .loop
        jmp short .done
.ticks: and bh, 0x7F
        push 0x40
        pop es
        mov cx, [es:0x6C]
.tick:  mov ax, [es:0x6C]
        sub ax, cx
        cmp ax, bx
        jb .tick
.done:  pop si
        leave
        retf
        times 0x61 - ($ - $$) nop
