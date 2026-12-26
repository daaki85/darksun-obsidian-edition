; order.asm: the games' routine that gives a figure its place in the draw list again (Shattered Lands DSUN.EXE 1AAE4h, Wake of the
; Ravager's 1DD04h, the same bytes in both), written shorter in its own place, with room for one thing more: a figure that stands
; where it stood keeps its place in the list.
; The list is in the order things are drawn: by the row of their feet, the column, the height. Each step of a script takes
; the figure out and puts it in again, and among those on the very same spot the search ends at any of them. So two of the party
; on one spot swapped who is in front with every breath. In the games nobody moves at rest, and it never shows.
;   nasm -f bin (build.py runs it; WAKE makes no difference)
; replace(index, the new entry, the list, how many, the things, how many things): ax = its index now
bits 16
%define INDEX  bp+6
%define ENTRY  bp+8
%define LIST   bp+0Ch
%define COUNT  bp+10h
%define THINGS bp+12h
%define LAST   bp+16h
        org 154h
insert  equ 4h              ; (the routines beside it, called as they were)
remove  equ 94h
search  equ 0F0h            ; (ds:si a list of cx entries, es:di an entry: cx = its place)
        push bp
        mov bp,sp
        sub sp,4
        push ds
        push si
        push di
        push ds
        les di,[LIST]
        imul bx,[INDEX],8
        lds si,[ENTRY]
        mov eax,[si]
        cmp eax,[es:di+bx]
        jne .moved
        mov al,[si+4]
        cmp al,[es:di+bx+4]
        jne .moved
        pop dx
        mov dx,[INDEX]      ; (written over what it was)
        jmp short .put
.moved: lds si,[LIST]
        les di,[ENTRY]
        mov cx,[COUNT]
        call search
        pop ds
        push word [LAST]
        push dword [THINGS]
        lea ax,[bp-2]
        push ax
        push dword [LIST]
        mov dx,[INDEX]
        cmp cx,dx
        ja .later
        mov [bp-2],dx
        push dword [ENTRY]
        push cs
        call insert
        add sp,10h
        jmp short .out
.later: mov [bp-2],cx
        push dx
        push cs
        call remove
        add sp,0Eh
        mov dx,[bp-2]
.put:   les di,[LIST]
        imul bx,dx,8
        add di,bx
        lds si,[ENTRY]
        mov cx,4
        rep movsw
        mov ax,dx
.out:   pop di
        pop si
        pop ds
        leave
        retf
        times 88h-($-$$) db 90h
