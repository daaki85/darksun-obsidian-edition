; The inventory has 48 stock working squares. Square 59 corresponds to the
; new APFM 11271 and item slot 55. Never iterate the controls in between.
; SLOT_FRAME is the distance from a pushed BP to the original interrupt IP.
; Both helpers have already advanced that IP past the site number.
inventory_light_far:
        push bp
        mov bp, sp
        push bx
        push es
        les bx, [bp + SLOT_FRAME]
        mov bl, [es:bx-1]
        pop es
        sub bl, SLOT_FIRST
%ifdef SLOT_RAVAGER
        cmp bl, 167-SLOT_FIRST
%else
        cmp bl, 0
%endif
        je .clear
        cmp bl, 1
        je .regular_di
        cmp bl, 2
        je .next_si
        cmp bl, 3
        je .bind
        cmp bl, 4
        je .accept
        cmp bl, 5
        je .class
        cmp bl, 6
        je .owner_list
        cmp bl, 7
        je .owner_check
        cmp bl, 8
        je .wear_si
%ifdef SLOT_RAVAGER
        cmp bl, 164-SLOT_FIRST
%else
        cmp bl, 9
%endif
        je .wear_di
%ifdef SLOT_RAVAGER
        cmp bl, 165-SLOT_FIRST
%else
        cmp bl, 10
%endif
        je .hover_name
%ifdef SLOT_RAVAGER
        cmp bl, 166-SLOT_FIRST
%else
        cmp bl, 11
%endif
        je .repaint
        jmp .done

; Use the additional frame only for an empty lantern square. Stock occupied
; squares follow the original frame-zero draw before the item is overlaid.
.repaint:
        cmp si, 59
        jne .stock_frame
        push es
%ifdef SLOT_RAVAGER
        les bx, [0x617d]
%else
        les bx, [0x540c]
%endif
        cmp word [es:bx+118], -1
        pop es
        jne .stock_frame
        mov ax, 23
        add word [bp+SLOT_FRAME], 0x1b  ; both games: skip to PUSH AX
        jmp .done
.stock_frame:
        cmp si, 17
        jmp .flags

; The native continuation pushes ES:AX and calls the status-line writer.
.hover_name:
        cmp di, 59
        jne .box_name
        push cs
        pop es
        mov ax, lantern_name
        jmp .done
.box_name:
        push ds
        pop es
%ifdef SLOT_RAVAGER
        mov ax, 0x1ad3
%else
        mov ax, 0x1845
%endif
        jmp .done

.bind:  cmp si, 11242
        jne .bound
        mov si, 11271
        xor bx, bx                      ; JE and JLE both take the last stock iteration
        jmp .flags
.bound: cmp si, 11272
        jne .bind_cmp
        mov si, 11242
.bind_cmp:
        cmp si, 11241
        jmp .flags

; The extension lives in the helper. Leave the memory following the stock table alone.
; The game's own normal comparison and the refusal message follow.
.accept:
        mov bx, [bp]                    ; native BP
        mov bx, [ss:bx+8]               ; square argument in both games
        jmp .wear
.class:
%ifdef SLOT_RAVAGER
        mov bx, di
%else
        mov bx, [ss:bp-2]               ; native BX
%endif
        cmp bx, 59
        jne .load
%ifdef SLOT_RAVAGER
        ; #553 saved lanterns have the ordinary girdle type. Accept that class
        ; only when the item's own picture identifies the legacy lantern.
        push es
        mov bx, [bp]
        cmp word [ss:bx-4], 2
        jne .current_class
        mov bx, [ss:bx+6]
        imul bx, bx, byte 23
        add bx, [0x19c1]
        mov es, [0x19c3]
        cmp word [es:bx], -22752
        jne .current_class
        mov al, 2
        pop es
        jmp .done
.current_class:
        pop es
%endif
        mov al, [cs:light_slot_class]
        jmp .done
.load:  mov al, [es:bx-4]
        jmp .done

.owner_list:
        cmp si, 59
        jne .wear_si
        ; The native worn-list branch skips the hand/missile checks.
%ifdef SLOT_RAVAGER
        add word [bp+SLOT_FRAME], 0x772AF-(0x77266+3)
%else
        add word [bp+SLOT_FRAME], 0x6EC04-(0x6EBBA+3)
%endif
        jmp .done
.owner_check:
        mov bx, si
        cmp bx, 59
        jne .owner_cmp
        mov bx, 4
.owner_cmp:
        cmp bx, 36
        jmp .flags
.wear_si:
        mov bx, si
        jmp .wear
.wear_di:
        mov bx, di
.wear:  cmp bx, 59
        jne .wear_cmp
        mov bx, 4
.wear_cmp:
        cmp bx, 18
        jmp .flags
.clear:
        rep stosw                       ; the game's original 26 slots
        mov [es:di + 58], ax            ; DI now points to square 30
        mov cx, 6                       ; next native fill
        jmp .done
.regular_di:
        mov bx, di
        cmp bx, 59
        jne .limit
        mov bx, 4                       ; follows the equipped-item path
.limit: cmp bx, 30
        jmp .flags
.next_si:
        cmp si, 30
        je .light
        cmp si, 60
        jne .next_cmp
        mov si, 30
.next_cmp:
        cmp si, 30
        jmp .flags
.light: mov si, 59
        cmp bl, 30                      ; (2 < 30: visit the new square)
.flags: pushf
        pop bx
        and bx, 0x08D5
        and word [bp + SLOT_FRAME + 4], ~0x08D5
        or [bp + SLOT_FRAME + 4], bx
.done:  pop bx
        pop bp
        SLOT_RETURN

light_slot_class db 13
lantern_name db "LANTERN", 0
