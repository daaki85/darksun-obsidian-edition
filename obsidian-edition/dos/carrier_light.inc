; Both games use this code in the upper-memory tail. DS is the game's at
; collection time, the tail's while drawing. ES is the selected VGA plane.
; The four equipment bytes correspond to map things 0..3. Only draw-list
; entries actually present on this map supply a centre.
%ifndef RAV_INDEXED_LIGHTS
light_collect:
        mov byte [cs:light_count], 0
        cmp dword [cs:light_equipment], 0
        je .ret
        pusha
        push es
        les di, [OBJ_LIST]
        mov cx, [OBJ_COUNT]
        xor si, si
        xor dx, dx                  ; one centre per equipped map thing
.loop:  jcxz .done
        mov bx, [es:di + 6]
        cmp bx, 3
        ja .next
        mov al, [cs:light_equipment + bx]
        test al, al
        jz .next
        bts dx, bx
        jc .next
        mov ah, 0
        mov [cs:light_centres + si + 4], ax
        mov ax, [es:di]
        sub ax, [ss:bp + NIGHT_PAGE - 4]
        mov [cs:light_centres + si], ax
        mov ax, [es:di + 2]
        sub ax, [ss:bp + NIGHT_PAGE - 2]
        sub ax, 8
        mov [cs:light_centres + si + 2], ax
        add si, 6
        inc byte [cs:light_count]
        cmp si, 24
        je .done
.next:  add di, 8
        loop .loop
.done:  pop es
        popa
.ret:   ret
%endif

; Only things on the current draw list can shine. Read their picture coordinates
; each redraw so a moving elemental stays centred between Loader updates.
world_collect:
        cmp byte [cs:world_on], 0
        je .return
        pusha
        push es
        les di, [OBJ_LIST]
        mov cx, [OBJ_COUNT]
        movzx si, byte [cs:light_count]
        imul si, 6
.loop:  test cx, cx
        jz .done
        mov bx, [es:di+6]
        cmp bx, 320
        jae .next
        shl bx, 1
        mov ax, [cs:world_profiles+bx]
        and al, ~LIT_BITS & 0xFF    ; (the thing standing in a light or in the dark: NIGHT_HIT's, IN_THE_DARK's)
        jz .next
        movzx dx, al
        mov [cs:light_centres+si+4], dx
        movzx dx, ah
        shr bx, 1
        push bp
%ifdef RAV_INDEXED_LIGHTS
        imul bx, 0x25
        movzx ax, byte [MAP_THINGS+bx+0x13]
        movsx bp, byte [MAP_THINGS+bx+0x0e]
%else
        shl bx, 5
        movzx ax, byte [MAP_THINGS+bx+0x12]
        movsx bp, byte [MAP_THINGS+bx+0x0d]
%endif
        shr ax, 1
        add ax, [MAP_THINGS+bx+3]
        add dx, [MAP_THINGS+bx+5]
        sub dx, bp
        pop bp
        sub ax, [ss:bp+NIGHT_PAGE-4]
        sub dx, [ss:bp+NIGHT_PAGE-2]
        cmp ax, -LIGHT_REACH
        jl .next
        cmp ax, 319+LIGHT_REACH
        jg .next
        cmp dx, -LIGHT_REACH
        jl .next
        cmp dx, 199+LIGHT_REACH
        jg .next
        mov [cs:light_centres+si], ax
        mov [cs:light_centres+si+2], dx
        inc byte [cs:light_count]
        add si, 6
        cmp si, 64*6
        jae .done
.next:  add di, 8
        dec cx
        jmp .loop
.done:  pop es
        popa
.return: ret

; Prepare one row of palette selectors. Outer bands for every light first,
; then middle bands and cores, so a weaker edge cannot cover a bright core.
; DX = screen row. Carry clear if no span intersects the clipped row.
light_row:
        pusha
        push es
        push ds
        pop es
        mov byte [light_touched], 0
        mov byte [dark_seen], 0
        xor bp, bp
.band:  xor si, si
        movzx cx, byte [light_count]
.carrier:
        mov bx, [light_centres + si + 4]
        cmp bx, KIND_DARK
        jne .shines
        mov byte [dark_seen], 1
        jmp .skip
.shines:
        mov di, bx
        jb .sized                       ; (KIND_DARK's compare: a kind past it, the size of the one 6 below)
        sub bx, KIND_DARK
.sized: dec bx
        imul bx, 3
        add bx, bp
        movzx ax, byte [light_radius + bx]
        mov bl, [light_level + bx]      ; (BL the band's table)
        cmp di, KIND_DARK
        jb .warm
        mov bl, [ds:light_level + 3 * (KIND_COIN - 1) + bp]
.warm:  push dx
        call light_span
        jc .past
        push cx
        mov cx, dx
        sub cx, di
        inc cx
        add di, light_mask
        mov al, bl
        rep stosb
        pop cx
.past:  pop dx
.skip:  add si, 6
        dec cx
        jnz .carrier
        inc bp
        cmp bp, 3
        jb .band
        cmp byte [dark_seen], 0
        je .done
        call dark_row
.done:  shr byte [light_touched], 1
        pop es
        popa
        ret

; LIGHT_SPAN: DI to DX the pixels of row DX within AX of LIGHT_CENTRES' entry SI, on the part drawn, and
; the row's mask cleared if this is its first; carry set for none. AX changed.
light_span:
        sub dx, [light_centres + si + 2]
        jns .abs
        neg dx
.abs:   cmp dx, ax
        jae .none
        ; An octagonal falloff. Width tapers twice as fast near the top.
        mov di, ax
        sub di, dx
        shl di, 1
        shr dx, 1
        sub ax, dx
        cmp ax, di
        jbe .width
        mov ax, di
.width: mov di, [light_centres + si]
        mov dx, di
        sub di, ax
        add dx, ax
        cmp di, [n_x0]
        jge .left
        mov di, [n_x0]
.left:  cmp dx, [n_x1]
        jle .right
        mov dx, [n_x1]
.right: cmp dx, di
        jl .none
        cmp byte [light_touched], 0
        jne .some
        push cx
        push di
        mov di, light_mask
        mov cx, 160
        xor ax, ax
        rep stosw
        pop di
        pop cx
        mov byte [light_touched], 1
.some:  clc
        ret
.none:  stc
        ret

; DARK_ROW: magical darkness over the row's mask, once the lights are in it: continual light's pixels marked
; (80h), the dark's bands drawn on those that aren't, a marked one under the dark back to the ambient table,
; and the marks taken off. Only the plane's own pixels (the plane LIGHT_ROW's CX, kept by its PUSHA). DX the
; row. All but DS and ES changed.
dark_row:
        mov bp, sp
        mov ax, [ss:bp + 2 + 2 + 12]    ; (past the way back and ES: PUSHA's CX)
        mov [dark_plane], ax
        mov bl, KIND_COIN
        mov byte [dark_step], 0         ; (mark)
        call dark_pass
        mov bl, KIND_DARK
        mov byte [dark_step], 1         ; (the edge, the middle, the core)
.bands: call dark_pass
        inc byte [dark_step]
        cmp byte [dark_step], 4
        jb .bands
        mov bl, KIND_COIN               ; (the marks off)
; DARK_PASS: DARK_STEP's work on each centre of kind BL. BL, DX kept.
dark_pass:
        xor si, si
        movzx cx, byte [light_count]
.next:  cmp bl, [light_centres + si + 4]
        jne .skip
        push cx
        push dx
        movzx di, byte [dark_step]
        and di, 3                       ; (0 and 4: the whole of it)
        jz .whole
        dec di
.whole: movzx ax, byte [dark_radius + di]
        call light_span
        jc .past
        mov ax, [dark_plane]            ; (the plane's first pixel from DI)
        sub ax, di
        and ax, 3
        add di, ax
        mov ah, [dark_step]
        mov al, ah
        add al, DARK_PAGE - 1
.pixel: cmp di, dx
        jg .past
        or ah, ah
        jz .mark
        cmp ah, 4
        je .clear
        test byte [light_mask + di], 0x80
        jnz .meet
        mov [light_mask + di], al
        jmp .on
.meet:  mov byte [light_mask + di], 0x80
        jmp .on
.mark:  or byte [light_mask + di], 0x80
        jmp .on
.clear: and byte [light_mask + di], 0x7F
.on:    add di, 4
        jmp .pixel
.past:  pop dx
        pop cx
.skip:  add si, 6
        loop .next
        ret
dark_seen  db 0
dark_step  db 0
dark_plane dw 0
; (light_radius and light_level: light_sizes.inc's, after WORLD_PROFILES)
light_count db 0
light_touched db 0
light_centres times 64*6 db 0
light_mask times 320 db 0

; The native moved-figure dirty rectangle includes the old and new figure.
; Extend it around the light as well, including its left and upper edges.
%macro LIGHT_DIRTY_RECT 4
        cmp byte [cs:night_on], 0
        je %%done
        cmp byte [cs:world_on], 0
        jne %%expand
        cmp dword [cs:light_equipment], 0
        je %%done
%%expand:
        sub word [bp + %1], LIGHT_REACH
        jns %%left
        mov word [bp + %1], 0
%%left: sub word [bp + %2], LIGHT_REACH+8
        jns %%top
        mov word [bp + %2], 0
%%top:  add word [bp + %3], LIGHT_REACH
        cmp word [bp + %3], 319
        jle %%right
        mov word [bp + %3], 319
%%right:add word [bp + %4], LIGHT_REACH-8
        cmp word [bp + %4], 199
        jle %%done
        mov word [bp + %4], 199
%%done:
%endmacro
