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
        and al, 0x7F                ; (its top bit is the thing standing in a light: NIGHT_HIT's)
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
        xor bp, bp
.band:  xor si, si
        movzx cx, byte [light_count]
.carrier:
        mov bx, [light_centres + si + 4]
        dec bx
        imul bx, 3
        add bx, bp
        movzx ax, byte [light_radius + bx]
        push dx
        sub dx, [light_centres + si + 2]
        jns .abs
        neg dx
.abs:   cmp dx, ax
        jae .skip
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
        jl .skip
        push cx
        cmp byte [light_touched], 0
        jne .fill
        push di
        mov di, light_mask
        mov cx, 160
        xor ax, ax
        rep stosw
        pop di
        mov byte [light_touched], 1
.fill:  mov cx, dx
        sub cx, di
        inc cx
        add di, light_mask
        mov al, [light_level + bx]
        rep stosb
        pop cx
.skip:  pop dx
        add si, 6
        dec cx
        jnz .carrier
        inc bp
        cmp bp, 3
        jb .band
        shr byte [light_touched], 1
        pop es
        popa
        ret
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
