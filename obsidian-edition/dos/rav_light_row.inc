; A map thing's +1 is its index into OBJ_LIST (also used by formation_mark).
; A stale, absent or reused entry cannot supply another figure's light.
rav_light_collect:
        mov byte [cs:light_count], 0
        cmp dword [cs:light_equipment], 0
        je .ret
        pusha
        push es
        les di, [OBJ_LIST]
        xor dx, dx                      ; party thing
        xor si, si                      ; next light centre
.next:  mov bx, dx
        movzx ax, byte [cs:light_equipment+bx]
        test ax, ax
        jz .advance
        imul bx, 0x25
        mov bx, [MAP_THINGS+bx+1]
        cmp bx, [OBJ_COUNT]
        jae .advance
        shl bx, 3
        add bx, di
        cmp dx, [es:bx+6]
        jne .advance
        mov [cs:light_centres+si+4], ax
        mov ax, [es:bx]
        sub ax, [ss:bp+NIGHT_PAGE-4]
        mov [cs:light_centres+si], ax
        mov ax, [es:bx+2]
        sub ax, [ss:bp+NIGHT_PAGE-2]
        sub ax, 8
        mov [cs:light_centres+si+2], ax
        add si, 6
        inc byte [cs:light_count]
.advance:
        inc dx
        cmp dx, 4
        jb .next
        pop es
        popa
.ret:   ret

; One reusable stamp for the common case of one visible light. Each row
; has 12 ambient pixels before the 81 possible lit pixels. The next row's
; padding lets a four-byte plane read straddle the right edge as well.
STAMP_STRIDE equ 93
PALETTE_HI equ (night_tab-tail_start) >> 8
stamp_kind db 0
light_outer_radius db 20,29,40,10,14
stamp_patterns dw torch_edges,lantern_edges,coin_edges
stamp_levels db 0,1,2,3,2,1,0, 0,1,2,2,2,1,0, 0,1,4,5,4,1,0
section tailz
light_stamp times 40*STAMP_STRIDE+12 db 0
section tail

; Called after collection, with DS still the game's. Build only when the
; source changes. The seven constant runs in each row total STAMP_STRIDE.
prepare_stamp:
        cmp byte [cs:light_count], 1
        jne .ret
        mov bx, [cs:light_centres+4]
        cmp bx, 3
        ja .ret
        cmp bl, [cs:stamp_kind]
        je .ret
        mov [cs:stamp_kind], bl
        pusha
        push es
        push cs
        pop es
        dec bx
        movzx bp, byte [cs:light_outer_radius+bx]
        imul dx, bx, 7
        shl bx, 1
        mov si, [cs:stamp_patterns+bx]
        mov di, light_stamp
.row:   mov bx, dx
        push dx
        mov dx, 7
.band:  movzx cx, byte [cs:si]
        inc si
        mov al, [cs:stamp_levels+bx]
        inc bx
        add al, PALETTE_HI
        rep stosb
        dec dx
        jnz .band
        pop dx
        dec bp
        jnz .row
        mov cx, 12
        mov al, PALETTE_HI
        rep stosb
        pop es
        popa
.ret:   ret

; BX keeps NIGHT_TAB's low byte throughout. In the pool, changing BH
; selects a palette for XLAT without splitting a four-byte VGA transfer.
light_single_row:
        mov ax, dx
        sub ax, [light_centres+2]
        jns .abs
        neg ax
.abs:   mov bx, [light_centres+4]
        movzx bx, byte [light_outer_radius+bx-1]
        cmp ax, bx
        mov bx, night_tab
        jae .plain
        push bp
        push dx
        imul bp, ax, STAMP_STRIDE
        add bp, light_stamp
        mov dx, [n_b0]
        shl dx, 2
        add dx, cx
        sub dx, [light_centres]
        add dx, 52
        add bp, dx
        test si, 3
        jz .quads
.one:   cmp dx, STAMP_STRIDE
        jae .byte
        mov bh, [ds:bp]
.byte:  mov al, [es:di]
        xlatb
        mov [es:di], al
        mov bh, PALETTE_HI
        inc di
        add dx, 4
        add bp, 4
        dec si
        test si, 3
        jnz .one
.quads: shr si, 2
        jz .done
.quad:  mov eax, [es:di]
        cmp dx, STAMP_STRIDE
        jae .ambient
%assign offset 0
%rep 4
        mov bh, [ds:bp+offset]
        xlatb
        ror eax, 8
%assign offset offset+4
%endrep
        mov bh, PALETTE_HI
        jmp .write
.ambient:
%rep 4
        xlatb
        ror eax, 8
%endrep
.write: mov [es:di], eax
        add di, 4
        add dx, 16
        add bp, 16
        dec si
        jnz .quad
.done:  pop dx
        pop bp
        stc
        ret
.plain: clc
        ret

; Encode the same octagons as light_row as seven run lengths per absolute row.
%macro light_edges 3
%assign dy 0
%rep %1
%assign band 1
%rep 3
%assign radius %1
%if band = 2
%assign radius %2
%elif band = 3
%assign radius %3
%endif
%assign width radius - (dy / 2)
%if 2*(radius-dy) < width
%assign width 2*(radius-dy)
%endif
%if dy >= radius
%assign begin%[band] 0
%assign end%[band] 0
%else
%assign begin%[band] -width
%assign end%[band] width+1
%endif
%assign band band+1
%endrep
        db begin1+52,begin2-begin1,begin3-begin2,end3-begin3,end2-end3,end1-end2,41-end1
%assign dy dy+1
%endrep
%endmacro
coin_edges:     light_edges 40,28,15
lantern_edges:  light_edges 29,19,9
torch_edges:    light_edges 20,13,6
