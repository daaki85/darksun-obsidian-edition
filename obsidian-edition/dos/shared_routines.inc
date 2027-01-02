; shared_routines.inc: the routines DSCLOG (Shattered Lands') and DSCLOG2 (Wake of the Ravager's)
; have the same, line for line, each a macro that its helper expands where the routine belongs
; (SHARED name). A fix here reaches both helpers; the rebuild checks prove the bytes unchanged.
; What each routine does is said where it is expanded.

; DAC_READ: the palette's 768 values to ES:DI (DI past them after; AX, CX and DX lost). A colour at a
; time, each with the read's index set anew and interrupts off, as the games' own readers do: the
; games turn their moving colours round from the timer, which reads the palette too and leaves the
; index at its own place, so a plain run of 768 reads took colours 32 and on again for its last ones.
%macro DAC_READ 0
        cld
        xor cx, cx                      ; (CL the colour)
%%colour:
        pushf
        cli
        mov dx, 0x3C7
        mov al, cl
        out dx, al
        mov dx, 0x3C9
        insb
        insb
        insb
        popf
        inc cl
        jnz %%colour
%endmacro

%macro SHARED_price_line 0
price_line:
        pushad
        push dx
        push ax
        pop eax
        lea di, [bp - 0x56]
        mov ecx, 10
        xor bx, bx
.digit: xor edx, edx
        div ecx
        push dx
        inc bx
        or eax, eax
        jnz .digit
.put:   pop ax
        add al, '0'
        mov [ss:di], al
        inc di
        dec bx
        jnz .put
        mov word [ss:di], '$'
        popad
        iret
%endmacro

%macro SHARED_whirl_clear 0
whirl_clear:
        pushf
        push di
        mov di, wt_table
.each:  mov word [cs:di], 0xFFFF
        add di, WT_SIZE
        cmp di, wt_table + WT_MAX * WT_SIZE
        jb .each
        pop di
        popf
        ret
%endmacro

%macro SHARED_abs16 0
abs16:  or ax, ax
        jns .pos
        neg ax
.pos:   ret
%endmacro

%macro SHARED_c_cells 0
c_cells:
        push es
        push si
        push di
        xor si, si
.cell:  push cx
        push bx
        push word [cs:bx + 2]   ; y
        push word [cs:bx]       ; x
        push cs
        push word [cs:bx + 4]   ; the label
        call c_draw_line
        pop bx
        push bx
        mov al, [cs:c_vals + si]
        mov di, c_num
        or si, si
        jnz .unsigned
        cmp byte [cs:c_signed], 0
        je .unsigned
        call c_itoa_s           ; the first cell of THAC0 and the saves
        jmp .number
.unsigned:
        call c_itoa
.number:
        push word [cs:bx + 2]
        push word [cs:bx + 6]   ; the value's x
        push cs
        push word c_num
        call c_draw_line
        pop bx
        pop cx
        add bx, 8
        inc si
        loop .cell
        pop di
        pop si
        pop es
        ret
%endmacro

%macro SHARED_c_cells_top 0
c_cells_top:
        dw 0xEC, 0x0D, l_thac0, 0x111
        dw 0xEC, 0x14, l_ppd, 0x103,  0x113, 0x14, l_rsw, 0x12A
        dw 0xEC, 0x1B, l_pp, 0x103,   0x113, 0x1B, l_bw, 0x12A
        dw 0xEC, 0x22, l_sp, 0x103
%endmacro

%macro SHARED_frame_up 0
frame_up:
        push bp
        mov bp, sp              ; [bp+2] the way back, [bp+4] IP, [bp+6] CS, [bp+8] flags, [bp+10]
        push ax                 ;   the word dropped
        mov ax, [bp + 8]
        mov [bp + 10], ax
        mov ax, [bp + 6]
        mov [bp + 8], ax
        mov ax, [bp + 4]
        mov [bp + 6], ax
        pop ax
        pop bp
        ret 2                   ; (past the word IP was in)
%endmacro

%macro SHARED_frame_down 0
frame_down:
        push ax                 ; (room for the way back, a word below)
        push bp
        mov bp, sp              ; [bp+4] the way back, [bp+6] IP, [bp+8] CS, [bp+10] flags
        push ax
        mov ax, [bp + 4]
        mov [bp + 2], ax
        mov ax, [bp + 6]
        mov [bp + 4], ax
        mov ax, [bp + 8]
        mov [bp + 6], ax
        mov ax, [bp + 10]
        mov [bp + 8], ax
        pop ax
        pop bp
        ret
%endmacro

%macro SHARED_c_itoa 0
c_itoa:                         ; AL (unsigned) -> decimal at CS:DI, NUL-terminated; keeps BX, CX
        push bx
        push cx
        xor ah, ah
        mov bl, 10
        xor cx, cx
.div:   div bl
        push ax                 ; AH = a digit
        inc cx
        xor ah, ah
        or al, al
        jnz .div
.put:   pop ax
        add ah, '0'
        mov [cs:di], ah
        inc di
        loop .put
        mov byte [cs:di], 0
        pop cx
        pop bx
        ret
%endmacro

%macro SHARED_c_itoa_s 0
c_itoa_s:                       ; AL (signed) -> decimal at CS:DI, with "-" below 0; keeps BX, CX
        test al, al
        jns c_itoa
        mov byte [cs:di], '-'
        inc di
        neg al
        jmp c_itoa
%endmacro

%macro SHARED_cr_is_back 0
cr_is_back:
        pop es
        pop bx
        ret
%endmacro

; (%1 where the attack's own emptying of the list goes back to, in the overlay; %2 the list's segment, less DS; its
; length at +4 and %3 its first thing's number; %4 the status in a creature record; %5 the game DS relative to its load segment)
%macro SHARED_dead_held 5
dead_leave:                             ; "push bp / mov bp,sp" (3 bytes: the INT and the site's number)
        cmp byte [cs:dead_held], 0
        je .leave
        push bp
        mov bp, sp
        cmp word [bp + 8], %1
        pop bp
        jne .hold
        mov byte [cs:dead_held], 0
.leave: call frame_down                 ; (room for the pushed BP under the INT's frame)
        push bp
        mov bp, sp
        push word [bp]
        pop word [bp + 8]
        add bp, 8                       ; (BP at its own pushed word, as the game's)
        inc sp
        inc sp
        iret
.hold:  add sp, 4                       ; (not now: back to the routine's caller, a far one)
        popf
        retf
dead_listed:                            ; "cmp byte es:[bx+status],2" (5 bytes; "jle", or "jbe", past the kill follows)
        pushad
        push es
        ; The lasting area's final status test shares this site. Its padding is JMP +0.
        mov di, sp
        push es
        les di, [ss:di + 34]
        cmp byte [es:di], 0xEB
        pop es
        je .area
        mov di, sp
        mov di, [ss:di + 2]           ; restore the target saved by PUSHAD
        cmp byte [es:bx + %4], 2
        jbe .flags
        call shape_fall                 ; (a changed druid falls in its own shape)
        mov ax, ds
        add ax, %2
        mov es, ax
        mov cx, [es:4]
        jcxz .kill
        mov ax, di
        mov di, %3
        cld
        repne scasw
        je .flags                       ; (listed: "equal", no kill a second time)
.kill:  mov al, 3
        cmp al, 2                       ; ("greater": as the status said)
.flags: mov di, sp
        jmp ns_flags_iret
.area:  cmp byte [es:bx + %4], 2
        jbe .compare
        cmp byte [cs:dead_held], 0      ; a weapon's spell leaves the script to its attack
        jne .compare
        ; The script may load another overlay. Give the manager a far frame to repair.
        mov di, sp
        push word [ss:di + 36]
        push word [ss:di + 34]
        push bp
        mov bp, sp
        mov ax, ds
        sub ax, %5 - ATTACKED_SEG
        mov [cs:area_script + 2], ax
        push si                         ; victim
        push word 0                     ; no caster in the area record, use the party leader
        sti
        call far [cs:area_script]
        add sp, 4
        pop bp
        pop ax
        pop dx
        mov di, sp
        mov [ss:di + 34], ax
        mov [ss:di + 36], dx
        mov al, 3                       ; still run cleanup even if the script moved the victim
        cmp al, 1
        jmp .flags
.compare:
        cmp byte [es:bx + %4], 1
        jmp .flags
area_script dw ATTACKED_OFF, 0
attack_over:                            ; "add sp,0Ah" (3 bytes: the same)
        mov byte [cs:dead_held], 0
        times 5 call frame_up
        iret
dead_held db 0                          ; (1 from a weapon's cast to the attack's end)
%endmacro

; Arguments: entry label, resident state segment register, table segment register.
%macro SHARED_dust_build 3
%1:
        pusha
        push es
        mov es, [%2:far_seg]
        mov di, FAR_DUST
        xor bx, bx                      ; BX: the age
.age:   mov si, bx
        shl si, 1
        mov [%2:d_blocks + si], di
        mov ax, bx                      ; across, and up and down (as PUFF_DRAW)
        shl ax, 3
        xor dx, dx
        mov cx, DUST_LIFE
        div cx
        add ax, 3
        mov [%2:d_rx], ax
        imul ax, ax, 9
        add ax, 8
        shr ax, 4
        mov [%2:d_ry], ax
        mov al, [%3:dust_dens + bx]
        xor ah, ah
        mov [%2:d_dens], ax
        mov al, [%3:dust_core + bx]
        mov [%2:d_core], ax
        push bx
        mov cx, [%2:d_rx]               ; how far out it is across, (x / rx)^2 of 256, by |x|
        imul cx, cx
        xor si, si
.tab:   mov ax, si
        imul ax, ax
        shl ax, 8
        xor dx, dx
        div cx
        mov bx, si
        shl bx, 1
        mov [%3:d_extab + bx], ax
        inc si
        cmp si, [%2:d_rx]
        jbe .tab
        mov word [%2:d_yy], 0
.row:   mov ax, [%2:d_yy]               ; how far out it is, up and down: (y / ry)^2, of 256
        imul ax, ax
        shl ax, 8
        mov cx, [%2:d_ry]
        imul cx, cx
        xor dx, dx
        div cx
        mov [%2:d_ey], ax
        mov word [%2:d_xmax], -1        ; (the widest |x| inside, on this row)
        xor si, si
.thr:   mov bx, si
        shl bx, 1
        mov ax, [%3:d_extab + bx]       ; and across
        add ax, [%2:d_ey]
        mov word [%3:d_thrcore + bx], 0
        cmp ax, 256
        ja .nthr
        mov [%2:d_xmax], si
        cmp ax, [%2:d_core]
        setb byte [%3:d_thrcore + bx + 1]
        imul ax, ax, 154                ; thinner toward the edge
        shr ax, 8
        neg ax
        add ax, 256
        mul word [%2:d_dens]
        shr ax, 8
        mov [%3:d_thrcore + bx], al
.nthr:  inc si
        cmp si, [%2:d_rx]
        jbe .thr
        mov ax, [%2:d_xmax]             ; the row: the widest |x|, then x from -RX to RX
        stosw
        mov si, [%2:d_rx]
        neg si
.put:   mov bx, si
        or bx, bx
        jns .abs
        neg bx
.abs:   shl bx, 1
        mov ax, [%3:d_thrcore + bx]
        stosw
        inc si
        cmp si, [%2:d_rx]
        jle .put
        inc word [%2:d_yy]
        mov ax, [%2:d_yy]
        cmp ax, [%2:d_ry]
        jbe .row
        pop bx
        inc bx
        cmp bx, DUST_LIFE
        jb .age
        mov byte [%2:d_built], 1
        pop es
        popa
        ret
%endmacro

%macro SHARED_dust_nudge 0
dust_nudge:
        mov ax, [CAM_X]                 ; (the view: when it last moved)
        cmp ax, [cs:d_cam_x]
        jne .cam
        mov ax, [CAM_Y]
        cmp ax, [cs:d_cam_y]
        je .still
.cam:   mov ax, [CAM_X]
        mov [cs:d_cam_x], ax
        mov ax, [CAM_Y]
        mov [cs:d_cam_y], ax
        mov ax, [cs:d_now]
        mov [cs:d_walked_at], ax
        ret
.still: cmp byte [cs:d_dirty], 0
        je .ret
        mov ax, [cs:d_now]
        sub ax, [cs:d_walked_at]
        cmp ax, STILL_TICKS
        jb .ret
        mov ax, [cs:d_now]
        sub ax, [cs:d_nudged]
        cmp ax, NUDGE_TICKS
        jb .ret
        mov ax, [cs:d_now]
        mov [cs:d_nudged], ax
        mov byte [cs:d_dirty], 0
        mov ax, [cs:d_x0]
        sub ax, [CAM_X]
        mov cx, [cs:d_x1]
        sub cx, [CAM_X]
        mov bx, [cs:d_y0]
        sub bx, [CAM_Y]
        mov dx, [cs:d_y1]
        sub dx, [CAM_Y]
        cmp cx, 0                       ; (off screen: nothing)
        jl .ret
        cmp ax, 0x13F
        jg .ret
        cmp dx, 0
        jl .ret
        cmp bx, 0xC7
        jg .ret
        or ax, ax
        jge .x0
        xor ax, ax
.x0:    and ax, 0xFFFC                  ; (whole bytes of the planes, as LABEL_ERASE)
        cmp cx, 0x13F
        jle .x1
        mov cx, 0x13F
.x1:    or cx, 3
        or bx, bx
        jge .y1
        xor bx, bx
.y1:    cmp dx, 0xC7
        jle .rect
        mov dx, 0xC7
.rect:  call redraw_rect
.ret:   ret
%endmacro

%macro SHARED_dust_pass 0
dust_pass:
        cmp word [cs:dust_on], 0
        je .ret
        push ds
        xor ax, ax
        mov ds, ax
        mov ax, [BIOS_TICKS]
        pop ds
        mov [cs:d_now], ax
        cmp byte [cs:d_built], 0
        jne .built
        call dust_build
.built: mov si, FAR_PUFFS
        mov cx, PUFFS
.puff:  cmp byte [fs:si + 10], 0
        je .next
        push cx
        push si
        call puff_draw
        pop si
        pop cx
.next:  add si, PUFF_SIZE
        loop .puff
.ret:   ret
%endmacro

; EDGE_HOLD (from the main loop's call for the pointer; CX, DX where it is, as the game reads it; DS the
; game's; keeps all): the panel taken off while the pointer is at the screen's edge, where the game
; scrolls the map (x 0 or 13Eh and more, y 0 or C7h and more, in both games). Each step of that scroll
; slides the screen, the panel with it, before drawing the strip that came into view, and a frame could
; show between that and the panel's repair (VIEW_MOVED, PANEL_TICK): a stripe or more of the panel's edge
; beside it (the user's report, 2026-12-20). Off, the slide has no panel to copy. Put again (PANEL_TICK,
; which leaves it off while EH_HOLD) once the pointer leaves the edge, or the view has stood still
; EH_STOP ticks with the pointer there (the map's end). Not during a drag (it keeps the pointer off the
; edges), and only where the helper copies the panel into the screen: Dark Sun Recompiled draws it over
; the picture itself, so nothing is copied, and its port says so (PORT_HOST_PANEL reads 1; DOSBox's
; unused port FFh).
PORT_HOST_PANEL equ 0x0D5A
EH_HOLD equ 1                   ; (EDGE_HELD: off while the map scrolls)
EH_STOP equ 2                   ;   (at the edge, the view still: the panel on again)
EH_TICKS equ 4                  ; (BIOS ticks the view stands still before EH_STOP)
%macro SHARED_edge_test 3
; EDGE_TEST (%1; %2 this helper's segment, %3 the way back): EDGE_HOLD's reading of the pointer and the
; view, with nothing called; CF set when the panel is to go off (EH_HOLD, the scroll starting). All kept.
%1:
        pusha
        push es
        cmp byte [%2:drag], 0
        jne .off
        or cx, cx
        jz .edge
        or dx, dx
        jz .edge
        cmp cx, 0x13E
        jge .edge
        cmp dx, 0xC7
        jl .off
.edge:  mov dx, PORT_HOST_PANEL
        in al, dx
        cmp al, 1
        je .off
        xor ax, ax
        mov es, ax
        mov bx, [es:0x46C]              ; (BX: the BIOS tick)
        mov ax, [CAM_X]
        mov cx, [CAM_Y]
        cmp byte [%2:edge_held], 0
        je .hold
        cmp ax, [%2:eh_cx]
        jne .moved
        cmp cx, [%2:eh_cy]
        jne .moved
        mov ax, bx
        sub ax, [%2:eh_tick]
        cmp ax, EH_TICKS
        jb .no
        mov byte [%2:edge_held], EH_STOP
        jmp .no
.moved: cmp byte [%2:edge_held], EH_STOP
        je .hold
        mov [%2:eh_cx], ax
        mov [%2:eh_cy], cx
        mov [%2:eh_tick], bx
        jmp .no
.hold:  mov byte [%2:edge_held], EH_HOLD
        mov [%2:eh_cx], ax
        mov [%2:eh_cy], cx
        mov [%2:eh_tick], bx
        pop es
        popa
        stc
        %3
.off:   mov byte [%2:edge_held], 0
.no:    pop es
        popa
        clc
        %3
%endmacro

; EDGE_HOLD's part in this segment: EDGE_TEST's answer acted on (VIEW_AGAIN is called from here).
; %1 0: EDGE_TEST in this segment too (SHARED_edge_test edge_test, cs, ret); 1: EDGE_TEST_FAR in the tail
; (TAIL_GO).
%macro SHARED_edge_hold 1
edge_hold:
%if %1
        call tail_go
        dw edge_test_far
%else
        call edge_test
%endif
        jnc .ret
        pusha
        push es
        cmp byte [cs:panel_shown], 0
        je .done
        call on_map
        jne .done
        mov byte [cs:panel_shown], 0
        pushf
        cli                             ; (drawing)
        mov byte [cs:va_done], 0
        call view_again                 ; (the view under it drawn again)
        mov byte [cs:va_done], 0
        popf
.done:  pop es
        popa
.ret:   ret
edge_held db 0
eh_cx    dw 0
eh_cy    dw 0
eh_tick  dw 0
%endmacro

%macro SHARED_ef_put 0
ef_put:
        pusha
        push es
        cmp word [cs:ef_y], USE_FIRST_Y + (EF_LINES - 1) * USE_STEP
        ja .out
        push word [cs:ef_y]
        push word USE_X
        push cs
        push si
        call c_draw_line
.out:   add word [cs:ef_y], USE_STEP
        pop es
        popa
        ret
%endmacro

%macro SHARED_healer_barred 0
healer_barred:
        push ax
        shl al, 2
        add al, dl
        cmp al, KIT_HEALER
        pop ax
        jne .ok
        cmp word [WP_SPHERE_MASK], HEALER_SPHERE_MASK
        je .ok
        stc
        ret
.ok:    clc
        ret
%endmacro

%macro SHARED_held_hit 0
held_hit:
        push ax
        push bx
        mov bx, sp                  ; ([BX+8] the INT's flags)
        and word [ss:bx + 8], ~0x40
        mov ax, [TARGET]            ; (a Cloak of Displacement's first attack: a 1, which misses)
        call displaced_first
        jnc .roll
        bts [cs:displaced_used], ax
.miss:  mov word [bp - 6], 1
        jmp short .out
.roll:  call held_now
        jc .hit
        call caught             ; (Juggling: PROF_CATCH_T)
        jc .miss
        cmp word [bp - 6], 20
        jne .out
.hit:   or word [ss:bx + 8], 0x40   ; (ZF: the game's JE to the hit)
.out:   pop bx
        pop ax
        iret
%endmacro

%macro SHARED_int_rand 0
int_rand:
        add sp, 4
        popf
%endmacro

%macro SHARED_kit_bans 0
kit_bans:
        push si
        xor edx, edx
        or al, al
        jz .out
        mov si, dual_bans
.next:  cmp byte [cs:si], 0
        je .out
        cmp [cs:si], al
        je .kit
        add si, 5
        jmp .next
.kit:   mov edx, [cs:si + 1]
.out:   pop si
        ret
%endmacro

%macro SHARED_kit_find 0
kit_find:
        push di
        push cx
        mov ch, al
        call kit_place          ; (DI the oldest class's place)
        jc .no
.place: call kit_at
        cmp al, ch
        jne .next
        or si, si
        jz .yes
        call kit_awake
        jnc .yes
.next:  dec di
        jns .place
.no:    mov al, ch
        or ch, 1                ; (ZF clear)
        jmp .out
.yes:   mov [cs:kit_where], di
        cmp al, al              ; (ZF set)
.out:   pop cx
        pop di
        pop si
        ret
%endmacro

%macro SHARED_kit_has 0
kit_has:
        push si
        xor si, si
%endmacro

%macro SHARED_kit_is 0
kit_is:
        push si
        mov si, 1
        jmp kit_find
%endmacro

%macro SHARED_kit_is_b 0
kit_is_b:
        push bp
        mov bp, sp
        push si
        push ax
        mov si, [bp + 2]
        cmp si, cr_is_back      ; (from CR_IS: the byte after the call to it)
        jne .byte
        mov si, [bp + 8]
        inc word [bp + 8]
        jmp .is
.byte:  inc word [bp + 2]
.is:    mov al, [cs:si]
        call kit_is
        pop ax
        pop si
        pop bp
        ret
%endmacro

%macro SHARED_kit_open 0
kit_open:
        call wp_close_panel
        call kit_class
        movzx ax, al
        add ax, KIT_WIN_ID - 1
        mov si, kit_title
        call wp_show
        call kit_marks
        jmp wp_help_line
%endmacro

%macro SHARED_kit_pair 0
kit_pair:
        push dx
        push si
        mov dx, ax
        xchg dl, dh
        mov si, kit_pairs
.next:  cmp word [cs:si], 0
        je .free
        cmp [cs:si], ax
        je .barred
        cmp [cs:si], dx
        je .barred
        add si, 2
        jmp .next
.free:  clc
        jmp .out
.barred:
        stc
.out:   pop si
        pop dx
        ret
%endmacro

%macro SHARED_label_adopt 0
label_adopt:
        mov [cs:si + LS_SEEN], dl
        mov [cs:si + LS_X], ax
        mov [cs:si + LS_Y], bx
        mov ax, [fs:di + 1]
        mov [cs:si + LS_W], ax          ; (and LS_H)
        mov byte [cs:si + LS_SHOWN], 1
        ret
%endmacro

; NAME_HIT: CF set and AX the thing whose name is on the screen at BX, CX (LABELS: a slot the Loader marks in
; LBL_CLICK, the names Alt shows; the one drawn last first): a click on a name is a click on its thing, whoever
; stands in front of it (PROBE_HIT). CF clear, AX not kept: none there. Keeps the rest.
; HIT_PLAIN: (PROBE_HIT's, the site's frame taken: H_RESUME) the game's own finder run as it is (HIT_GO makes its frame,
; %1 bytes of its own, on a copy of its four words: it changes the pointer's), unless the pointer is on a name Alt shows
; (NAME_HIT); where it finds nothing, a small thing on the floor whose ring or picture the pointer is on (HIT_NEAR, the
; tail's, by DO_HIT_NEAR). AX the thing or FFFFh, back to the finder's caller; BP, SI, DI kept, as the finder keeps them.
; The finder is called from its start, %2 before H_RESUME, and its site comes back here (HIT_INNER) for HIT_GO: a call of the
; middle of it lost its way back in Dark Sun Recompiled, whose functions are called whole (2026-12-29).
; HIT_HELD: with a thing on the pointer (its mode, %3, is 3) the finder takes the first figure whose whole box is under it, so
; the party at a door hides it from its key. It is asked first for a picture's dot (the mode 103h meanwhile: the
; finder tests for 3, and whoever reads the mode between, the Loader too, still sees a 3 in it): an answer in the Loader's
; list (%4, in the segment at %5; clicknear.py: then the doors and what the held thing is used on) is the one.
%macro SHARED_hit_plain 5
        cmp byte [cs:hit_inner], 0
        jne hit_go
        push bp
        mov bp, sp
        push bx
        push cx
        mov bx, [bp + 10]               ; (the pointer, on the screen)
        mov cx, [bp + 12]
        call name_hit
        pop cx
        pop bx
        jc .named
        cmp word [%3], 3
        jne .usual
        mov byte [%3 + 1], 1            ; (HIT_HELD)
        call hit_ask
        mov byte [%3 + 1], 0
        mov es, [cs:%5]
        mov cx, [es:%4]
        jcxz .usual
        mov bx, %4 + 2
.held:  cmp ax, [es:bx]
        je .named
        add bx, CLICK_NEAR_SIZE
        loop .held
.usual: call hit_ask
        inc ax                          ; (FFFFh, nothing: 0)
        jnz .found
        do_hit_near
        inc ax
.found: dec ax
.named: pop bp                          ; (back to the finder's caller)
        retf
hit_ask:                                ; (the game's finder asked, by HIT_PLAIN's frame: AX its answer)
        push dword [bp + 10]
        push dword [bp + 6]
        inc byte [cs:hit_inner]
        sub word [cs:h_resume], %2
        call far [cs:h_resume]
        add sp, 8
        ret
hit_go: mov byte [cs:hit_inner], 0
        push bp
        mov bp, sp
        sub sp, %1
        jmp far [cs:h_resume]
%endmacro

; HIT_NEAR: (the tail's: CS the tail, DS the game's, BP PROBE_HIT's frame: [BP+6] the camera, [BP+10] the pointer) AX the
; small thing on the floor whose ring (RINGS', whether or not Alt shows it) or picture's box the pointer is on, the one
; with the nearest ring middle; FFFFh none. CLICK_NEAR has them, the Loader's (clicknear.py): how many, then 12 bytes each:
; the thing, its picture's left on the map (one no longer drawn there is passed over), the ring's middle, then from that
; the box's left and top, signed bytes, and its width and height less 1. %1 the map things, %2 one's size (its flags at +0,
; 10h drawn; its left +3), %3 the pointer's mode: only the walk arrow's (1) and the look's (2), not with the sword up (4)
; or a thing on the pointer (3); %4 the list, in ES. SI, DI, BP kept.
CLICK_NEAR_MOST equ 16
CLICK_NEAR_SIZE equ 12
CLICK_NEAR_BYTES equ 2 + CLICK_NEAR_MOST * CLICK_NEAR_SIZE
RING_REACH  equ 14 * 14                 ; (a ring's 14 across and 7 down: x*x + 4*y*y)
%macro SHARED_hit_near 4
        push si
        push di
        mov di, 0xFFFF                  ; (the best, and how near)
        mov dx, di
        mov cx, [es:%4]
        or cx, cx
        jz .done
        cmp word [%3], 2
        ja .done
        mov si, %4 + 2
.thing: push cx
        imul bx, [es:si], %2
        test byte [bx + %1], 0x10
        jz .next
        mov ax, [bx + %1 + 3]
        cmp ax, [es:si + 2]
        jne .next
        mov ax, [bp + 10]               ; (AX, CX: the pointer from the ring's middle)
        add ax, [bp + 6]
        sub ax, [es:si + 4]
        mov cx, [bp + 12]
        add cx, [bp + 8]
        sub cx, [es:si + 6]
        mov bx, ax                      ; (within 64 of it either way: the rest fits)
        add bx, 64
        cmp bx, 127
        ja .next
        mov bx, cx
        add bx, 64
        cmp bx, 127
        ja .next
        mov bl, al
        sub bl, [es:si + 8]
        cmp bl, [es:si + 10]
        ja .out
        mov bl, cl
        sub bl, [es:si + 9]
        cmp bl, [es:si + 11]
.out:   seta bh                         ; (off its picture's box)
        imul ax, ax
        imul cx, cx
        shl cx, 2
        add ax, cx
        or bh, bh
        jz .near
        cmp ax, RING_REACH
        ja .next
.near:  cmp ax, dx
        jae .next
        mov dx, ax
        mov di, [es:si]
.next:  pop cx
        add si, CLICK_NEAR_SIZE
        dec cx
        jnz .thing
.done:  mov ax, di
        pop di
        pop si
%endmacro

%macro SHARED_name_hit 0
name_hit:
        push fs
        push si
        push di
        push dx
        mov fs, [cs:tail_seg]
        mov dl, [fs:lbl_click]
        shl dl, 8 - LBL_SLOTS           ; (the last slot's bit the first out)
        mov si, lbl_state + (LBL_SLOTS - 1) * 8
        mov di, lbl_slots + (LBL_SLOTS - 1) * LBL_SIZE
.slot:  shl dl, 1
        jnc .next
        cmp byte [cs:si + LS_SHOWN], 0
        je .next
        mov al, [fs:di]                 ; (the slot as it is on the screen, not one being rewritten)
        cmp al, [cs:si + LS_SEEN]
        jne .next
        mov ax, bx
        sub ax, [cs:si + LS_X]
        or ah, ah                       ; (left of it: below 0)
        jnz .next
        cmp al, [cs:si + LS_W]
        jae .next
        mov ax, cx
        sub ax, [cs:si + LS_Y]
        or ah, ah
        jnz .next
        cmp al, [cs:si + LS_H]
        jae .next
        mov ax, [fs:di + 6]
        stc
        jmp .out
.next:  sub di, LBL_SIZE
        sub si, 8
        cmp si, lbl_state
        jae .slot
        clc
.out:   pop dx
        pop di
        pop si
        pop fs
        ret
%endmacro

; T_BACK: the interrupt's frame put back from T_IP, T_CS and T_FL and taken; a site's way back, inline
; at the first, the others jump to it (2026-11-28: 13 bytes each)
%macro SHARED_t_back 0
t_back:
        push word [cs:t_fl]
        push word [cs:t_cs]
        push word [cs:t_ip]
        iret
%endmacro

%macro SHARED_learn_back 0
learn_back:
        push word [cs:lm_fl]
        push word [cs:lm_cs]
        push word [cs:lm_ip]
        iret
%endmacro

; Consume S on the next pass only, even when too late to show an offer.
%macro SHARED_sell_due 0
        mov ax, [cs:sell_seq]
        cmp ax, [cs:sell_asked]
        je .stamp
        mov [cs:sell_asked], ax
        call bios_now
        sub ax, [cs:sell_tick]
        cmp ax, SHOP_FRESH
        ja .stamp
%endmacro

; DS the game's. A recent pass alone can't distinguish the shop from a
; question over it. The front window must be the shop's own board.
%macro SHARED_shop_front 2
shop_front:
        cmp %1 [%2], 1
        jne .out
        cmp word [WIN_LIST - 2], 1
        jb .out
        cmp word [WIN_LIST + 2], 1
        jb .out
        push bx
        push ds
        lds bx, [WIN_LIST]
        cmp word [bx + WIN_ID], 13500
        pop ds
        pop bx
.out:   ret
%endmacro

; Read the clock without disturbing the game's ES. MAP_FRESH gives the
; unsigned comparison used by the map keys, keeping AX for the key itself.
%macro SHARED_key_clock 0
bios_now:
        push es
        xor ax, ax
        mov es, ax
        mov ax, [es:0x46C]
        pop es
        ret
%endmacro

; MAP_OPEN: ZF set while the map is on show with no window, talk or menu over it, by the game's own words, not by how long
; ago its main loop ran: with the computer busy one pass lasts longer than any few ticks, and F5 went to the game (#1915), and so
; did Enter on a foe chosen with Tab, which then did nothing (#1946). Keeps all.
%macro SHARED_map_open 0
map_open:
        call on_map
        jne .out
        push es
        push ax
        mov es, [cs:pointer_ds]
        xor ax, ax
        cmp ax, [es:LOOP_ON]            ; (0: a window up. CF set, ZF clear, for the 1 of the map)
        sbb ax, -1                      ; (0 with CF, and ZF set; else 1)
        pop ax
        pop es
.out:   ret
%endmacro

; OVERHEAD, the screen its key asked for, is kept for one more pass of the map's main loop (PANEL_TICK moves OVERHEAD_NEXT down to it):
; the loop may run again before that screen comes up, on a busy computer above all, and M then didn't close the map it had opened.
WIN_INVENTORY equ 13500
WIN_USE       equ 11500
; %1, %2 the size and place of a word that is 1 in a shop; %3 what leaves a page's key to the game with the Loader gone
; (to .made). map_keys: a letter of the map's and what it is made: an arrow's scan code, or the last digit of the number
; of a page's button in the game menu (menuwindow.CLICKED), 8001h and on.
%macro SHARED_map_key 3
map_keys:
        db 'w', 0x48, 'a', 0x4B, 's', 0x50, 'd', 0x4D, 'j', 1, 'c', 2, 'o', 4, 'k', 5
MAP_KEYS_LEN equ $ - map_keys
map_key:
        push bx
        mov bx, ax
        or bl, 0x20                     ; either case, still check the scan code
        cmp bx, KEY_M
        je .key
        cmp bx, KEY_U
        je .key
        cmp bx, KEY_I
        je .key
        push si
        push ds
        mov ds, [cs:pointer_ds]
        xor si, si
.look:  cmp bl, [cs:map_keys + si]
        je .ours
        inc si
        inc si
        cmp si, MAP_KEYS_LEN
        jb .look
        pop ds
        pop si
        cmp bl, 'a'                     ; another key: none but a letter leads to another screen (Escape shuts the box
        jb .ret                         ;  of an item looked at, digits pick a member: I then still closes, #1975)
        cmp byte [cs:overhead], 'm'     ; (the overhead map's are its own)
        je .ret
        mov bl, 0
        jmp .move
.ours:  call map_open                   ; (over a screen, a talk or a typed name they are the game's)
        jne .made
        mov bh, [cs:map_keys + 1 + si]
        test bh, 0x40
        jz .page
        call pp_fighting                ; (W is Wait in a fight, and A nothing)
        jne .made
        mov ah, bh
        mov al, 0
        jmp .made
.page:  %3                              ; a page's: its button's number where the game menu leaves it, which the Loader
        shr bx, 8                       ;  sees and Dark Sun Recompiled waits on; the key is OUR_KEY's to take
        or bh, 0x80
        mov [MENU_WORD], bx
        mov ax, KEY_NONE
.made:  pop ds
        pop si
        jmp .ret
.key:   call map_open
        jne .up
        cmp bl, 'm'
        jne .move
        mov ax, KEY_O
        jmp .move
.up:    mov bh, [cs:overhead]
        cmp bh, bl
        je .shut
        cmp bl, 'm'
        je .ret
        push ds                         ; I with the inventory in front, U with USE: Escape too, however the screen came up: a key
        push si                         ;  pressed while a map loads is kept by the game, and opens it later (#2010)
        mov ds, [cs:pointer_ds]
        cmp %1 [%2], 1                  ; (a shop is the inventory's window too: I there stays the game's)
        lds si, [WIN_LIST]              ; (the flags kept)
        mov si, [si + WIN_ID]
        jne .front
        mov si, bx                      ; (no window's number)
.front: cmp bl, 'i'
        jne .use
        add si, WIN_USE - WIN_INVENTORY
.use:   cmp si, WIN_USE
        pop si
        pop ds
        je .shut
        xor bh, bl                      ; (U on the inventory, I on USE: the game switches)
        cmp bh, 'u' ^ 'i'
        jne .ret
.move:  cmp byte [cs:mk_read], 0
        je .ret
        mov bh, bl
        mov [cs:overhead], bx           ; (OVERHEAD_NEXT too)
.ret:   pop bx
        ret
.shut:  mov ax, KEY_ESCAPE
        jmp .ret
%endmacro

; PICK_MOUSE: (MOUSE_EVENT's) a press of the left or right button beside a pick window (CHOOSE A SPELL, the
; psionicists' pop-up, the weapon window: WIN_ID) isn't the game's: AL without it, and later without its release. The screen under the window
; took it: a second click on the creation screen's DONE began the picks again inside the first ones, and its
; EXIT left without the new character. The windows are the game's list (WIN_LIST: the top one's far address,
; their count in the word before it; WIN_NEXT the one under), so a question over the window counts with it.
; The release has to go too: over DONE, still held down in its own books, it counted as another click.
; With none there while a new character's picks are asked (PICK_HELD: between two windows) no press is the
; game's. Others kept.
; (PICK_MOUSE itself is each helper's own: how it gets to the tail differs)

WIN_ID     equ 0x08
WIN_X      equ 0x96
WIN_Y      equ 0x98
WIN_W      equ 0xBE
WIN_H      equ 0xC0
WIN_NEXT   equ 0xEE
WIN_MOST   equ 16
PICK_IDS   equ 17500            ; (17500 to 17502: spells, powers)
PICK_KINDS equ 3021             ; (weapon kinds)
ENEMY_ID   equ 3090             ; (a ranger's species enemy: specieswindow.WINDOW)
PM_PRESSES equ 0x0A             ; (the driver's events: left and right pressed; each one's release twice it)
; SHARED_PICK_MOUSE_FAR: the segment's bytes set while picks are asked (CAP, and the helper's own if it has
; one), and the game's event queue (QUEUE: its size, the bytes free, where it is read and written, the far
; address of its bytes, and 12 past it 1 once it is there).
QUEUE_FREE   equ 2
QUEUE_READ   equ 4
QUEUE_BYTES  equ 8
QUEUE_THERE  equ 12
EVENT_LEN    equ 2                      ; (an event: its kind, its length; KEY's code, MOUSE's driver events)
EVENT_KEY    equ 1
EVENT_MOUSE  equ 2
EVENT_CODE   equ 6
EVENT_PRESS  equ 12
%macro SHARED_pick_mouse_far 2-3
pick_mouse_far:                         ; (PICK_MOUSE, through TAIL_GO)
        test al, PM_PRESSES | PM_PRESSES * 2
        jz .ret
        push bx
        test al, PM_PRESSES
        jz .up
        push si
        push di
        push ds
        call pick_window
        jc .none
        mov si, cx
        sub si, [bx + WIN_X]
        cmp si, [bx + WIN_W]
        jae .take
        mov si, dx
        sub si, [bx + WIN_Y]
        cmp si, [bx + WIN_H]
        jb .out
        jmp .take
.none:  call pick_held
        jz .out
.take:  call pick_take
        jmp .done
.out:   mov bl, al                      ; (the game's: so is its release)
        and bl, PM_PRESSES
        shl bl, 1
        not bl
        and [cs:pick_took], bl
.done:  pop ds
        pop di
        pop si
.up:    call pick_release
        pop bx
.ret:   retf

; PICK_TAKE: the presses out of the driver's events AL, their releases to come noted (PICK_TOOK). BL not kept.
; PICK_RELEASE: the releases noted out of AL. BL not kept.
pick_took db 0
pick_take:
        mov bl, al
        and bl, PM_PRESSES
        xor al, bl
        shl bl, 1
        or [cs:pick_took], bl
        ret
pick_release:
        mov bl, [cs:pick_took]
        and bl, al
        xor al, bl
        xor [cs:pick_took], bl
        ret

; PICK_KEY: (OUR_KEY's) CF set for a key while a pick window is up or picks are asked (PICK_HELD): none is the
; game's. Escape left the screens under the window with its caller not done (the new character lost, and the
; window left in the game's list), and E put the EFFECTS page in it. All registers kept.
pick_key:
        push bx
        push si
        push di
        push ds
        call pick_window
        cmc
        jc .out
        call pick_held
        clc
        jz .out
        stc
.out:   pop ds
        pop di
        pop si
        pop bx
        ret

; PICK_HELD: ZF clear while a new character's picks are asked. Registers kept.
pick_hold db 0                          ; (from the screen kept, SCR_KEEP, till it is put back)
pick_held:
        cmp byte [cs:pick_hold], 0
        jne .ret
        cmp byte [gs:%1], 0
%if %0 > 2
        jne .ret
        cmp byte [gs:%3], 0
%endif
.ret:   ret

; PICK_PURGE: (SCR_KEEP's, before the picks) the keys and presses still waiting in the game's event queue made
; nothing: a quick second click on DONE came before the first window, waited there, and the window's own loop
; gave it to DONE, which began the picks again. The events stay, with the release of a press the game has seen.
; DS the game's; all registers and the flags kept.
pick_purge:
        pushf
        pusha
        push es
        cli
        cmp word [%2 + QUEUE_THERE], 1
        jne .out
        mov cx, [%2]
        sub cx, [%2 + QUEUE_FREE]       ; (CX the bytes waiting, BX the event's place)
        mov bx, [%2 + QUEUE_READ]
        les di, [%2 + QUEUE_BYTES]
.each:  or cx, cx
        jle .out
        mov si, EVENT_LEN
        call .at
        movzx dx, byte [es:si]
        or dx, dx
        jz .out
        xor si, si
        call .at
        mov al, [es:si]
        mov si, EVENT_PRESS
        cmp al, EVENT_MOUSE
        je .press
        cmp al, EVENT_KEY
        jne .next
        mov si, EVENT_CODE
        call .at
        mov byte [es:si], 0
        mov si, EVENT_CODE + 1
        call .at
        mov byte [es:si], 0
        jmp .next
.press: call .at
        mov al, [es:si]
        push bx
        call pick_take
        call pick_release
        pop bx
        mov [es:si], al
.next:  sub cx, dx
        add bx, dx
        cmp bx, [%2]
        jb .each
        sub bx, [%2]
        jmp .each
.out:   pop es
        popa
        popf
        ret
.at:    add si, bx                      ; (ES:SI the event's byte SI: the queue goes round)
        cmp si, [%2]
        jb .in
        sub si, [%2]
.in:    add si, di
        ret

; PICK_WINDOW: DS:BX the pick window in the game's list, CF clear; CF set if there is none. GS the segment.
; SI, DI not kept.
pick_window:
        mov si, [gs:pointer_ds]
        or si, si
        jz .none
        mov ds, si
        mov di, [WIN_LIST - 2]
        cmp di, WIN_MOST
        ja .none
        lds bx, [WIN_LIST]
.each:  dec di
        js .none
        mov si, ds
        or si, si
        jz .none
        mov si, [bx + WIN_ID]
        cmp si, PICK_KINDS
        je .ret                         ; (CF clear)
        cmp si, ENEMY_ID
        je .ret
        sub si, PICK_IDS
        cmp si, 3
        cmc
        jnc .ret
        lds bx, [bx + WIN_NEXT]
        jmp .each
.none:  stc
.ret:   ret
%endmacro

%macro SHARED_multi_group 0
multi_group:
        push si
        mov si, kit_class_of
        jmp multi_find
%endmacro

%macro SHARED_multi_group_cr 0
multi_group_cr:
        push si
        mov si, multi_same
%endmacro

%macro SHARED_next_die 0
next_die:
        push si
        mov si, die_sizes
.next:  cmp ax, [cs:si]
        jb .got
        add si, 2
        cmp si, die_sizes_end
        jb .next
        pop si
        ret
.got:   mov ax, [cs:si]
        pop si
        ret
%endmacro

%macro SHARED_on_map 0
on_map:
        push es
        push ax
        mov ax, [cs:pointer_ds]
        cmp ax, 1                       ; (not known yet: ZF clear)
        jb .out
        mov es, ax
        cmp word [es:SCREEN_IS], 1
.out:   pop ax
        pop es
        ret
%endmacro

%macro SHARED_panel_draw_around 0
panel_draw_around:
        cmp word [POINTER_HIDE], 0
        jne .whole
        cmp word [POINTER_KIND], -1
        je .whole
        push ax
        mov ax, [POINTER_WAS]
        sar ax, 2
        mov [cs:pb_sx0], ax
        add ax, POINTER_MOST / 4 + 1
        mov [cs:pb_sx1], ax
        mov ax, [POINTER_WAS + 2]
        mov [cs:pb_sy0], ax
        add ax, POINTER_MOST
        mov [cs:pb_sy1], ax
        pop ax
        mov byte [cs:pb_skip], 1
        call panel_draw
        mov byte [cs:pb_skip], 0
        ret
.whole: jmp panel_draw
%endmacro

%macro SHARED_panel_live 0
panel_live:
        cmp byte [cs:panel_shown], 0
        je .no
        push es
        push ax
        mov es, [cs:panel_pseg]
        mov ax, [es:SHOWN_PAGE]
        cmp ax, [cs:panel_page]
        pop ax
        pop es
        jne .ret
        call on_map
.ret:   ret
.no:    cmp sp, 0                       ; (ZF clear)
        ret
%endmacro

%macro SHARED_pf_mark 0
pf_mark:                                ; BX a slot (any word): its bit in PF_USED
        cmp bx, CACHE_MOST
        jae .out
        bts word [cs:pf_used], bx
.out:   ret
%endmacro

%macro SHARED_pk_ops 0
; Pack in kind order. One map drives drawing, clicks and hover. The empty
; tail keeps its own disabled frames, each restoring its part of the panel.
pk_pack:
        xor si, si
        xor di, di
.next:  bt [cs:lv_avail], si
        jnc .skip
        mov ax, si
        mov [cs:pk_order + di], al
        inc di
.skip:  inc si
        cmp si, KIND_COUNT
        jb .next
        mov [cs:pk_count], di
        ret

; Collect the original icon pointers once per window. Both button operations
; call the game's BUTN lookup at +26h (140:740h or 168:745h).
pk_init:
        pushad
        push es
        les bx, [cs:lv_op_call]
        mov eax, [es:bx + 0x27]
        mov [cs:pk_find], eax
        ; The same image draw call as the button renderer, at 140:5D7h
        ; or 168:5DCh. Its relocated far address is 142h before the operation.
        mov eax, [es:bx - 0x142]
        mov [cs:pk_paint], eax
        xor si, si
.next:  mov ax, [cs:pk_first]
        add ax, si
        push ax
        push dword 0x4E545542
        push dword [PK_WINDOW]
        call far [cs:pk_find]
        add sp, 10
        mov bx, ax
        mov es, dx
        mov di, si
        shl di, 2
        or ax, dx
        jz .done
        mov eax, [es:bx + 0x68]
        mov [cs:pk_icons + di], eax
        inc si
        cmp si, [cs:pk_most]
        jb .next
        call pk_ops
.done:  pop es
        popad
        ret

; The button renderer loads its ICON at +68h. Only substitute the displayed
; picture, leaving ownership, hit boxes and the disabled frame untouched.
pk_icon:
        mov eax, [es:bx + 0x68]
        cmp byte [cs:lv_mode], 0
        je .ret
        push si
        mov si, [es:bx + 0x64]
        sub si, [cs:pk_first]
        cmp si, [cs:pk_count]
        jae .out
        ; Clear the previous icon with frame 3 of the physical tile, then
        ; let the game paint the current kind's border and opaque pixels.
        pushad
        push es
        push ds
        push word 3
        push eax
        push word 0
        push word [es:bx + 0x5E]
        push word [es:bx + 0x5C]
        call far [cs:pk_paint]
        add sp, 12
        pop ds
        pop es
        popad
        movzx si, byte [cs:pk_order + si]
        shl si, 2
        mov eax, [cs:pk_icons + si]
.out:   pop si
.ret:   iret

pk_paint dd 0
pk_find  dd 0
pk_count dw 0
pk_first dw PICK_FIRST                  ; (the window's buttons, the first and how many: a species enemy's are its own)
pk_most  dw KIND_COUNT
pk_order times KIND_COUNT db 0
pk_icons times KIND_COUNT dd 0

pk_ops:
        pusha
        push es
        call pk_pack
        xor si, si
.row:   cmp si, [cs:pk_count]
        setae al
        xor ah, ah
        push ax
        push word 0
        mov bx, [cs:pk_first]
        add bx, si
        push bx
        push dword [PK_WINDOW]
        call far [cs:lv_op_call]
        add sp, 10
        inc si
        cmp si, [cs:pk_most]
        jb .row
        pop es
        popa
        ret

; PK_SLOT_AT: AL the kind in the slot at CX, DX on the screen, 0FFh for none. BX, CX, DX, SI not kept.
pk_slot_at:
        mov si, pk_grid
        cmp byte [cs:lv_mode], LV_ENEMY
        jne .grid
        mov si, pk_grid_enemy
        sub dx, ENEMY_Y - PK_PICK_TOP
.grid:  sub dx, PK_SLOTS_Y
        jb .none
        sub cx, [cs:si]
        jb .none
        mov ax, cx
        div byte [cs:si + 2]            ; (AL the column, AH how far into it)
        cmp ah, [cs:si + 3]
        jae .none
        cmp al, [cs:si + 4]
        jae .none
        movzx bx, al
        mov ax, dx
        div byte [cs:si + 5]
        cmp ah, [cs:si + 6]
        jae .none
        mul byte [cs:si + 4]
        add bx, ax
        cmp bx, [cs:pk_count]
        jae .none
        mov al, [cs:pk_order + bx]
        ret
.none:  mov al, 0xFF
        ret
; (the first slot's x; the columns' pitch, a slot's width, the columns; the rows' pitch, a slot's height)
pk_grid       dw PK_SLOTS_X
              db PK_PITCH, PK_SLOT, 6, PK_PITCH, PK_SLOT
pk_grid_enemy dw ENEMY_X + 12           ; (specieswindow's: twelve places, for kinds to come)
              db 40, 32, 4, 34, 32
%endmacro

%macro SHARED_pointer_panel 0
pointer_panel:
        cmp byte [cs:pointer_busy], 0
        jne .ret
        cmp word [POINTER_HIDE], 0
        jne .ret
        call panel_live
        jne .ret
        push si
        mov si, POINTER_XY
        call pointer_over
        je .draw
        mov si, POINTER_WAS
        call pointer_over
        jne .out
.draw:  call panel_draw
.out:   pop si
.ret:   ret
%endmacro

%macro SHARED_pp_disarm 0
pp_disarm:
        cmp word [POINTER_MODE], TALK_MODE
        je .talk
        mov byte [cs:pp_armed], 0
        ret
.talk:  cmp byte [cs:pp_armed], PP_FRESH ; the pointer's first drawing since PP_ARM: the view drawn
        jne .ret                        ;   again whole on the map's next pass (VIEW_REDRAW). The
        dec byte [cs:pp_armed]          ;   pointer for talking stops the map, so the pointer's picture
        inc byte [cs:view_redraw]       ;   where the purse let go of the screen stayed on it (a byte
.ret:   ret                             ;   shorter than a MOV: the pass tests it for not 0, then zeroes it)
%endmacro

%macro SHARED_pp_extras 0
pp_extras:
        xor si, si
.slot:  mov al, [cs:si + pp_extra]
        or al, al
        jz .hide
        call pp_extra_draw
        jmp .next
.hide:  cmp byte [cs:si + pp_extra_on], 0
        je .next
        call pp_extra_hide
.next:  inc si
        cmp si, EXTRA_MOST
        jb .slot
        ret
%endmacro

%macro SHARED_pp_keep 0
pp_keep:
        push ax
        push bx
        push es
        mov al, [READY_WHO]
        mov [cs:pp_kept_who], al
        mov ax, [READY_ICON]
        mov [cs:pp_kept_icon], ax
        call pp_shown_member
        mov ax, [bx + READY_KIND]
        mov [cs:pp_kept_kind], ax
        pop es
        pop bx
        pop ax
        ret
%endmacro

%macro SHARED_pp_mine 0
pp_mine:
        mov al, [cs:pp_shown]
        push si
        mov si, [ss:bx + 8]
        sub si, SECOND_ID
        cmp si, EXTRA_MOST
        jae .ret
        mov al, [cs:si + pp_extra]
.ret:   pop si
        ret
%endmacro

%macro SHARED_pp_put 0
pp_put:
        cmp di, -1
        jne .extra
        mov [cs:pp_shown], al
        mov word [TU_ELEMENT], PP_ELEMENT
        movzx ax, al
        add ax, PP_ICON - 1
        mov [TU_ICON], ax
        xor di, di
        ret
.extra: cmp di, EXTRA_MOST
        jae .ret
        mov [cs:di + pp_extra], al
        inc di
.ret:   ret
%endmacro

%macro SHARED_pp_restore 0
pp_restore:
        push ax
        push bx
        push es
        mov al, [cs:pp_kept_who]
        mov [READY_WHO], al
        mov ax, [cs:pp_kept_icon]
        mov [READY_ICON], ax
        call pp_shown_member
        mov ax, [cs:pp_kept_kind]
        mov [bx + READY_KIND], ax
        pop es
        pop bx
        pop ax
        ret
%endmacro

%macro SHARED_probe_floor_all 0
probe_floor_all:
        mov word [cs:floor_frame], 0x1C
        mov byte [cs:floor_kind], 0
        jmp floor_enter
%endmacro

%macro SHARED_probe_floor_rect 0
probe_floor_rect:
        mov word [cs:floor_frame], 0x1E
        mov byte [cs:floor_kind], 1
%endmacro

%macro SHARED_probe_hp_best 0
probe_hp_best:
        test word [cs:rules], RULE_HP_BEST
        jz .game
        cmp byte [cs:hp_again], 0
        jne .second
        mov [cs:hp_first], ax
        mov byte [cs:hp_again], 1
        push bp
        mov bp, sp
        sub word [bp + 2], HP_BEST_BACK ; (the INT's return IP)
        pop bp
        iret
.second:
        mov byte [cs:hp_again], 0
        cmp ax, [cs:hp_first]
        jge .game
        mov ax, [cs:hp_first]
.game:  mov cx, ax
        iret
%endmacro

%macro SHARED_puff_dirty 0
puff_dirty:                             ; the puff at FS:SI: its ground to be drawn again (DS = the game's)
        mov ax, [fs:si]
        sub ax, 12
        mov dx, [fs:si + 2]
        sub dx, 12
        cmp byte [cs:d_dirty], 0
        je .first
        cmp ax, [cs:d_x0]
        jge .x1
.first: mov [cs:d_x0], ax
.x1:    add ax, 24
        cmp byte [cs:d_dirty], 0
        je .fx1
        cmp ax, [cs:d_x1]
        jle .y0
.fx1:   mov [cs:d_x1], ax
.y0:    cmp byte [cs:d_dirty], 0
        je .fy0
        cmp dx, [cs:d_y0]
        jge .y1
.fy0:   mov [cs:d_y0], dx
.y1:    add dx, 19
        cmp byte [cs:d_dirty], 0
        je .fy1
        cmp dx, [cs:d_y1]
        jle .mark
.fy1:   mov [cs:d_y1], dx
.mark:  mov byte [cs:d_dirty], 1
        mov ax, [fs:si + 6]
        mov [cs:d_owner], ax
        ret
%endmacro

%macro SHARED_rec_frame 0
rec_frame:
        pop dx                          ; (the way back)
        mov di, sp
        add si, cx
        add si, cx
.push:  sub si, 2
        push word [cs:si]
        loop .push
        push dword 0
        push bp
        mov bp, sp
        mov si, bp
        sub si, 4                       ; (SS:SI+6: the frame's return address, none)
        call record
        pop bp
        mov sp, di
        jmp dx
%endmacro

; RING_MIDDLE: thing BX's ring round the picture of a thing lying there (a body, a bag, a drain: RING_TAB's bit 4), which
; hangs down and right from its point: AX, DX the middle, map pixels: left + half the width, top - lift + height - 4. The
; map things (DS the game's), a thing's size, and in it the lift (signed), the width and the height, bytes; its left and
; top are the words +3 and +5 in both games. BX lost.
%macro SHARED_ring_middle 5
        imul bx, bx, %2
        add bx, %1
        mov al, [bx + %3]
        cbw
        movzx dx, byte [bx + %5]
        sub dx, ax
        add dx, [bx + 5]
        sub dx, 4
        movzx ax, byte [bx + %4]
        shr ax, 1
        add ax, [bx + 3]
%endmacro

; OVER_COUNT: (the damage routine's death test, DI a party member 0-3) damage DX past the hit points AX - 10 added to OVER,
; BX twice DI: how far below 0 the blow went, for the Loader's death rules (the game keeps 0). Flags lost.
%macro SHARED_over_count 0
        push dx
        sub dx, ax
        add dx, 10
        jle %%none
        add [cs:bx + over], dx
%%none: pop dx
%endmacro

; NAME_STOP: (TEXT_LEAVE, a text of AX characters at DS:SI, CL its kind, the game's DS in [BP]) a reply of the party's name,
; "I'm <name>", as the game has just made it itself (in its own buffer, at %1; what is shown is a copy of that): a full stop
; put after it, in the copy. AX the length.
%macro SHARED_name_stop 1
        or cl, cl
        jnz %%no
        cmp dword [si], "I'm "
        jne %%no
        push es
        push di
        push si
        mov es, [bp]
        mov di, %1
        mov cx, ax
        inc cx                  ; (with the NUL)
        cld
        repe cmpsb
        mov cl, 0               ; (the flags kept)
        jne %%other
        mov word [si - 1], '.'
        inc ax
%%other:
        pop si
        pop di
        pop es
%%no:
%endmacro

%macro SHARED_ring_points 0
ring_points:                            ; CX points at CS:SI round (R_FX, R_FY): each a quarter's
.pt:    push cx                         ;   (x << 3 | y, x and y not negative), with its mirror
        mov al, [cs:si]                 ;   images (x and y each negated, if not 0)
        inc si
        movzx bx, al
        shr bx, 3
        and ax, 7
        mov [cs:r_qx], bx
        mov [cs:r_qy], ax
        call ring_dot                   ; (x, y)
        neg word [cs:r_qx]
        jz .neg_y
        call ring_dot                   ; (-x, y)
.neg_y: neg word [cs:r_qy]
        jz .next
        call ring_dot                   ; (-x, -y), or (0, -y)
        neg word [cs:r_qx]
        jz .next
        call ring_dot                   ; (x, -y)
.next:  pop cx
        loop .pt
        ret
%endmacro

%macro SHARED_rp_choose 0
rp_choose:
        mov [cs:rp_wound], ax
        mov bx, RP_CURES_END - 4
.down:  mov ax, [cs:bx + 2]
        cmp ax, [cs:rp_wound]
        jg .lower
        mov ax, [cs:bx]
        mov [cs:rp_spell], ax
        call rp_find
        jnc .ok
.lower: sub bx, 4
        cmp bx, rp_cures
        jae .down
        mov bx, rp_cures
.up:    mov ax, [cs:bx]
        mov [cs:rp_spell], ax
        call rp_find
        jnc .ok
        add bx, 4
        cmp bx, RP_CURES_END
        jb .up
        stc
.ok:    ret
%endmacro

; RL_OWN: as the creation screen opens for EDIT, the most the six scores may add up to (RL_POOL) is this character's own six
; added up, and nothing is lent by a class's leasts (RL_EXTRA, RL_LENT): the three stayed those of the character rolled last, so
; one of 92 could be raised to 97. DS the game's; all kept.
%macro SHARED_rl_own 0
rl_own:
        push edx
        call rl_total
        mov [cs:rl_pool], dx
        xor edx, edx
        mov [cs:rl_extra], edx
        mov [cs:rl_extra + 4], dx
        mov [cs:rl_lent], dl
        pop edx
        ret
%endmacro

; RL_ROLL's body (%1 the scores' place in the creature, %2 what clears ZF for a roll): SI the score, AL the game's
; for it, ES:BX the creature + SI. A roll: after CHR the six's total is the die's. The scores kept: AL is raised to a
; new class's least. What that adds is remembered (RL_EXTRA a score, RL_LENT the die's total) and taken back at the
; next change of class, before its own leasts: the scores put back at the first score, and SI -1 has the game's loop
; begin again. So a class clicked on and off gives no points.
%macro SHARED_rl_roll 2
        push cx
        mov cl, al
        sub cl, [es:bx + %1]            ; (CL what a class's least adds)
        %2
        jz .kept
        xor cl, cl
        jmp .put
.kept:  or si, si
        jnz .put
        call rl_give_back
        jc .out                         ; (the loop again: this score isn't set yet)
.put:   mov [cs:rl_extra + si], cl
        mov [es:bx + %1], al
        cmp si, 5
        jne .out
        push dx
        call rl_total
        %2
        jz .least
        mov [cs:rl_pool], dx
        xor dx, dx
        jmp .lent
.least: sub dx, [cs:rl_pool]            ; (kept: the die's total no less than the six's)
        ja .more
        xor dx, dx
.more:  add [cs:rl_pool], dx
.lent:  mov [cs:rl_lent], dl
        pop dx
.out:   pop cx
        iret
; RL_GIVE_BACK: what the last class's leasts added (RL_EXTRA, RL_LENT) off the scores ES:BX and the die's total:
; CF set and SI -1 if there was any. SI 0; others kept.
rl_give_back:
        push ax
        push bx
        push di
        xor di, di
        xor ax, ax
.each:  mov al, [cs:rl_extra + di]
        or ah, al
        sub [es:bx + %1], al
        mov byte [cs:rl_extra + di], 0
        inc bx
        inc di
        cmp di, 6
        jb .each
        movzx bx, byte [cs:rl_lent]
        sub [cs:rl_pool], bx
        mov byte [cs:rl_lent], 0
        neg ah                          ; (CF: anything added)
        sbb si, si                      ; (-1, or 0; CF kept)
        pop di
        pop bx
        pop ax
        ret
%endmacro

; For SHOW_WINDOW: the thing the game blinks under the pointer (the eye, the purse) drawn as itself again, by the game's
; own routine (LIT_SEG:LIT_OFF, FFFFh nothing under the pointer): under a window the blink stands still, and it stayed
; one flat color. On the map alone (SCREEN_IS 1): the routine draws the map. DS the game's; AX, BX, CX, DX lost.
%macro SHARED_unlit 0
        cmp word [SCREEN_IS], 1
        jne .unlit
        mov ax, ds
        add ax, LIT_SEG
        mov [cs:dlg + 2], ax
        mov word [cs:dlg], LIT_OFF
        push word 0xFFFF
        call far [cs:dlg]
        add sp, 2
.unlit:
%endmacro

%macro SHARED_rs_bytes 0
rs_bytes:                       ; CX bytes ES:BX <-> CS:DI (DL 0: into CS:DI)
        mov al, [es:bx]
        or dl, dl
        jz .keep
        mov al, [cs:di]
        mov [es:bx], al
.keep:  mov [cs:di], al
        inc bx
        inc di
        loop rs_bytes
        ret
%endmacro

%macro SHARED_rs_framed 0
rs_framed:
        push bx
        mov bx, sp
        push word [ss:bx + 40]
        push word [ss:bx + 38]
        push bp
        mov bp, sp
        mov dx, [ss:bx + 40]
        call far [cs:wp_far]
        pop bp
        pop ax                  ; the way back, as the overlay manager has left it
        pop dx
        mov bx, sp
        mov [ss:bx + 38], ax
        mov [ss:bx + 40], dx
        pop bx
        ret
%endmacro

%macro SHARED_rtc_begin 0
rtc_begin:
        push ax
        call rtc_second
        mov [cs:w_sec], al
        mov byte [cs:w_flips], 0
        pop ax
        ret
%endmacro

%macro SHARED_rtc_second 0
rtc_second:                             ; AL = the real-time clock's seconds (CMOS register 0)
        pushf
        cli
        mov al, 0
        out 0x70, al
        in al, 0x71
        popf
        ret
%endmacro

%macro SHARED_rtc_waited 0
rtc_waited:                             ; CF set: the wait is over
        push ax
        call rtc_second
        cmp al, [cs:w_sec]
        je .no
        mov [cs:w_sec], al
        inc byte [cs:w_flips]
        cmp byte [cs:w_flips], 2
        jb .no
        pop ax
        stc
        ret
.no:    pop ax
        clc
        ret
%endmacro

%macro SHARED_sgn16 0
sgn16:  or ax, ax                       ; AX -> -1, 0 or 1
        jz .z
        mov ax, 1
        jg .z
        neg ax
.z:     ret
%endmacro

%macro SHARED_shield_not_leather 0
shield_not_leather:
        test byte [cs:cu_flags], 4
        jz .ok
        cmp byte [cs:cu_mat], LEATHER
        je .ok
        stc
        ret
.ok:    clc
        ret
%endmacro

%macro SHARED_spec_any 0
spec_any:
        push eax
        mov eax, [es:bx + SPEC_SLOTS]
        test byte [es:bx + SPEC_SLOTS + 2], SPEC_PACKED
        jz .test                        ; (the old layout: any of the four bytes)
        test byte [es:bx + SPEC_SLOTS + 2], SPEC_V2
        jz .five
        and eax, SPEC_KINDS_MASK
        cmp eax, V3_BASE
        jb .test                        ; (V2's number: none, 0; V3's from V3_BASE, none V3_BASE)
        sub eax, V3_BASE
        jmp .test
.five:  and eax, 0x000FFFFF
.test:  test eax, eax
        pop eax
        ret
%endmacro

%macro SHARED_spec_choose 0
spec_choose:
        push eax
        push ecx
        push si
        mov eax, 1
        movzx ecx, ch
        inc si                          ; (K: SI + 1; the product's steps, C(N, J) * (N - J) / (J + 1))
        xor edx, edx
        push bx
        xor bx, bx
.step:  cmp bx, si
        jae .done
        push edx
        mov edx, ecx
        sub dx, bx
        jbe .zero                       ; (N under K: none)
        imul eax, edx
        pop edx
        push ecx
        movzx ecx, bx
        inc ecx
        xor edx, edx
        div ecx
        pop ecx
        inc bx
        jmp .step
.zero:  pop edx
        xor eax, eax
.done:  pop bx
        mov edx, eax
        pop si
        pop ecx
        pop eax
        ret
%endmacro

%macro SHARED_spec_repack 0
spec_repack:
        push eax
        push ecx
        push edx
        push si
        push di
        mov dword [cs:spec_sorted], 0   ; SPEC_SORTED: the kinds in order, none and a second of one
        xor di, di                      ;   left out (DI how many)
        xor si, si
.copy:  mov al, [cs:si + spec_digits]
        or al, al
        jz .next
        cmp al, KIND_COUNT
        ja .next
        mov cx, di
        jcxz .keep
.dup:   push si
        mov si, cx
        cmp al, [cs:si + spec_sorted - 1]
        pop si
        je .next
        loop .dup
.keep:  mov [cs:di + spec_sorted], al
        inc di
.next:  inc si
        cmp si, SPEC_COUNT
        jb .copy
        xor eax, eax
        or di, di
        jz .put                         ; (none: V3_BASE alone)
        mov cx, 2                       ; the others ascending (three at most: a bubble twice)
.pass:  mov si, 1
.swap:  lea dx, [si + 1]
        cmp dx, di
        jae .passed
        mov al, [cs:si + spec_sorted]
        mov ah, [cs:si + spec_sorted + 1]
        cmp al, ah
        jbe .ok
        mov [cs:si + spec_sorted], ah
        mov [cs:si + spec_sorted + 1], al
.ok:    inc si
        jmp .swap
.passed:
        loop .pass
        movzx eax, byte [cs:spec_sorted] ; the first times REST_SETS, the others' rank: the sets of
        imul eax, eax, REST_SETS        ;   fewer, and C(other - 1, I + 1) for each, I from 0
        dec di
        mov si, di
        add si, si
        movzx edx, word [cs:si + spec_rest_from]
        add eax, edx
        mov si, di
        dec si
        js .put
.rank:  mov ch, [cs:si + spec_sorted + 1]
        dec ch
        call spec_choose
        add eax, edx
        dec si
        jns .rank
.put:   add eax, V3_BASE
        mov edx, [es:bx + SPEC_SLOTS]
        and edx, ~SPEC_KINDS_MASK
        or edx, eax
        mov [es:bx + SPEC_SLOTS], edx
        pop di
        pop si
        pop edx
        pop ecx
        pop eax
        ret
%endmacro

%macro SHARED_spec_unpack 0
spec_unpack:
        push eax
        push ecx
        push edx
        push si
        mov eax, [es:bx + SPEC_SLOTS]
        and eax, SPEC_KINDS_MASK
        cmp eax, V3_BASE
        jae .v3
        mov ecx, 17
        xor si, si
.digit: xor edx, edx
        div ecx
        mov [cs:si + spec_digits], dl
        inc si
        cmp si, SPEC_COUNT
        jb .digit
        jmp .out
.v3:    sub eax, V3_BASE                ; (the first, and the others' rank: SPEC_REPACK's undone)
        xor edx, edx
        mov ecx, REST_SETS
        div ecx
        mov [cs:spec_digits], al
        mov eax, edx
        mov si, 3                       ; (how many others: the sets of fewer come first)
.size:  push si
        add si, si
        movzx ecx, word [cs:si + spec_rest_from]
        pop si
        cmp eax, ecx
        jae .sized
        dec si
        jmp .size
.sized: sub eax, ecx
        mov dword [cs:spec_digits + 1], 0  ; (one past: SPEC_SORTED's room)
        dec si
        js .out
.place: mov cl, KIND_COUNT - 1          ; (the greatest C(CL, SI + 1) under the rank left: the
.try:   mov ch, cl                      ;   other in slot SI + 1 is CL + 1)
        call spec_choose
        cmp edx, eax
        jbe .found
        dec cl
        jmp .try
.found: sub eax, edx
        inc cl
        mov [cs:si + spec_digits + 1], cl
        dec si
        jns .place
.out:   pop si
        pop edx
        pop ecx
        pop eax
        ret
%endmacro

%macro SHARED_sphere_allows 0
sphere_allows:
        push cx
        or al, al
        jnz .mat
        test byte [cs:cu_flags], 0x12
        jnz .yes
        cmp byte [cs:cu_kind], 2        ; (a dagger)
        je .yes
        cmp byte [cs:cu_kind], 11       ; (the cahulaks)
        je .yes
        jmp .no
.mat:   mov ah, SPHERE_EARTH
        cmp al, 1
        je .test
        mov ah, SPHERE_FIRE
        cmp al, 2
        je .test
        mov ah, SPHERE_WATER
.test:  mov cl, [cs:cu_mat]
        cmp cl, 8
        jae .no
        mov ch, 1
        shl ch, cl
        test ah, ch
        jnz .yes
.no:    pop cx
        stc
        ret
.yes:   pop cx
        clc
        ret
%endmacro

%macro SHARED_tputw 0
tputw:
        call tput
        mov al, ah
        jmp tput
%endmacro

%macro SHARED_tu_cell 0
tu_cell:
        mov ah, 4
        cmp al, 1
        jbe .row
        mov ah, 2
        cmp al, 2
        je .row
        dec ah
        cmp al, 4
        jbe .row
        dec ah
        cmp al, 5
        je .row
        cmp al, 11
        jb .many
        mov al, 11
.many:  mov ah, 4
        sub ah, al                      ; (6 to 11 hit dice: -2 to -7)
.row:   mov al, cl
        cmp al, 10
        jb .col
        sub al, 10
        shr al, 1
        cmp al, 2
        jbe .high
        mov al, 2
.high:  add al, 10
.col:   add al, ah                      ; (the run's place, from 1)
        jle .none
        cmp al, 12
        jb .run
        mov ax, TU_DSTAR
        ret
.run:   movzx bx, al
        mov al, [cs:bx + tu_cells - 1]
        mov ah, 0
        ret
.none:  xor ax, ax
        ret
%endmacro

%macro SHARED_vga_restore 0
vga_restore:
        mov dx, 0x3CE
        xor bx, bx
.put:   mov al, [cs:gc_regs + bx]
        mov ah, [cs:gc_saved + bx]
        out dx, ax
        inc bx
        cmp bx, 5
        jb .put
        mov al, [cs:gc_index]
        out dx, al
        mov dx, 0x3C4
        mov al, 2
        mov ah, [cs:sc_mask]
        out dx, ax
        mov al, [cs:sc_index]
        out dx, al
        mov byte [cs:vga_busy], 0
        ret
%endmacro

%macro SHARED_vga_save 0
vga_save:
        mov byte [cs:vga_busy], 1
        mov dx, 0x3C4
        in al, dx
        mov [cs:sc_index], al
        mov al, 2
        out dx, al
        inc dx
        in al, dx
        mov [cs:sc_mask], al
        mov dx, 0x3CE
        in al, dx
        mov [cs:gc_index], al
        xor bx, bx
.save:  mov al, [cs:gc_regs + bx]
        out dx, al
        inc dx
        in al, dx
        dec dx
        mov [cs:gc_saved + bx], al
        inc bx
        cmp bx, 5
        jb .save
        mov ax, 0x0001                  ; no set/reset, no rotation, all bits, write mode 0
        out dx, ax
        mov ax, 0x0003
        out dx, ax
        mov ah, [cs:gc_saved + 3]
        and ah, 0xF4
        mov al, 5
        out dx, ax
        mov ax, 0xFF08
        out dx, ax
        ret
%endmacro

%macro SHARED_war_kit_is 0
war_kit_is:
        call kit_is_b
        db KIT_CRUSADER
        je .ret
        call kit_is_b
        db KIT_MIND_WARRIOR
.ret:   ret
%endmacro

%macro SHARED_wp_button_op 0
wp_button_op:
        push bp
        mov bp, sp
        pusha
        push word [bp + 4]
        push word 0
        push ax
        push dword [WP_SPHERE]
        call far [cs:wp_button_fn]
        add sp, 10
        popa
        pop bp
        ret 2
%endmacro

%macro SHARED_wp_close_panel 0
wp_close_panel:
        cmp byte [cs:wp_from], 0
        jne .sphere
        push word 0x7F8
        push word 0x7F6
        push dword [WP_DISC]
        call wp_marked
        add sp, 8
        mov [WP_DISC_MASK], ax
        push dword [WP_DISC]
        call far [cs:wp_close]
        add sp, 4
        mov dword [WP_DISC], 0
        ret
.sphere:
        cmp byte [cs:wp_from], 1
        jne .page
        push word 0x7FD
        push word 0x7FA
        push dword [WP_SPHERE]
        call wp_marked
        add sp, 8
        mov [WP_SPHERE_MASK], ax
.page:  mov ax, [WP_SPHERE]
        or ax, [WP_SPHERE + 2]
        jz .ret
        push dword [WP_SPHERE]
        call far [cs:wp_close]
        add sp, 4
        mov dword [WP_SPHERE], 0
.ret:   ret
%endmacro

%macro SHARED_wp_harvest 1        ; %1 the segment register that reaches the helper's own variables
wp_harvest:
        push ax
        push bx
        push cx
        push si
        push es
        mov es, [bp + 4]
        mov si, wp_calls
        mov bx, (WP_MARK_SEG + 1) & 0xFFFF
        sub bx, [%1:wp_ret_file]
        add bx, [bp + 2]
        mov ax, [es:bx]
        mov [%1:wp_mark_seg], ax
        mov bx, (WP_SPHERE_SEG + 1) & 0xFFFF
        sub bx, [%1:wp_ret_file]
        add bx, [bp + 2]
        mov ax, [es:bx]
        mov [%1:wp_sphere_seg], ax
        mov bx, (WP_STAT_SEG + 1) & 0xFFFF
        sub bx, [%1:wp_ret_file]
        add bx, [bp + 2]
        mov ax, [es:bx]
        mov [%1:wp_stat_seg], ax
        mov cx, (wp_calls_end - wp_calls) / 6
.one:   mov bx, [%1:si]         ; a call's file offset (low word), less the return's
        sub bx, [%1:wp_ret_file]
        add bx, [bp + 2]
        mov ax, [es:bx + 1]
        mov [%1:si + 2], ax
        mov ax, [es:bx + 3]
        mov [%1:si + 4], ax
        add si, 6
        loop .one
        pop es
        pop si
        pop cx
        pop bx
        pop ax
        ret
%endmacro

%macro SHARED_feet_row 0
feet_row:
        push si
        push dx
        mov dx, -1
        add si, 4
.row:   mov al, [es:si]                 ; a row: its number (FFh: none left), then its runs
        inc si
        cmp al, 0xFF
        je .done
        movzx dx, al                    ; (the rows top down: the last the lowest)
.run:   test byte [es:si + 1], 0x80     ; (past the run: its data's bytes)
        pushf
        movzx ax, byte [es:si + 3]
        add si, 4
        add si, ax
        popf
        jz .run
        jmp .row
.done:  mov ax, dx
        pop dx
        pop si
        ret
%endmacro

%macro SHARED_cine_presses 0
cine_presses:                           ; ZF: neither button pressed since asked last (AX, BX, CX)
        push dx
        mov ax, 5
        xor bx, bx
        int 0x33
        push bx
        mov ax, 5
        mov bx, 1
        int 0x33
        pop ax
        or ax, bx
        pop dx
        ret
%endmacro

%macro SHARED_cp_colours 0
cp_colours:                             ; CP_MAP: each of the arrow's colours as the palette's
        xor bx, bx                      ;   nearest (the 3 parts' differences summed; of equals the
.clear: mov byte [cs:cp_best + bx], 0xFF ;  last: a picture's colours seldom are)
        inc bx
        cmp bx, CP_COLS
        jb .clear
        xor cl, cl                      ; (CL the palette's colour, BL, BH, CH its parts)
.each:  pushf                           ; (a colour at a time: DAC_READ)
        cli
        mov dx, 0x3C7
        mov al, cl
        out dx, al
        mov dx, 0x3C9
        in al, dx
        mov bl, al
        in al, dx
        mov bh, al
        in al, dx
        mov ch, al
        popf
        xor si, si                      ; (SI the arrow's colour's parts, DI the colour)
        xor di, di
.col:   mov ax, di
        cmp al, [cs:cp_ncols]
        jae .next
        mov al, bl
        sub al, [cs:cp_rgb + si]
        jnc .r
        neg al
.r:     mov ah, al
        mov al, bh
        sub al, [cs:cp_rgb + si + 1]
        jnc .g
        neg al
.g:     add ah, al
        mov al, ch
        sub al, [cs:cp_rgb + si + 2]
        jnc .b
        neg al
.b:     add ah, al
        cmp ah, [cs:cp_best + di]
        ja .far
        mov [cs:cp_best + di], ah
        mov [cs:cp_map + di], cl
.far:   add si, 3
        inc di
        jmp .col
.next:  inc cl
        jnz .each
        ret
%endmacro

%macro SHARED_cp_erase 0
cp_erase:
        cmp byte [cs:cp_drawn], 0
        je .out
        mov byte [cs:cp_drawn], 0
        pusha
        push es
        mov ax, 0xA000
        mov es, ax
        call cp_vga
        mov byte [cs:cp_op], 1
        call cp_pass
        call cp_vga_back
        pop es
        popa
.out:   ret
%endmacro

%macro SHARED_cp_pass 0
cp_pass:                                ; CP_OP 0: drawn, what's under kept; 1: put back
        xor si, si                      ; (SI the row, BX the shape's byte, BP CP_UNDER's, CX the x)
        mov bx, cp_shape
        mov bp, cp_under
.row:   mov dx, [cs:cp_y]
        add dx, si
        mov cx, [cs:cp_x]
.col:   mov al, [cs:bx]
        inc bx
        or al, al
        jz .end
        cmp al, 0xFF
        je .next
        cmp dx, 200
        jae .next
        cmp cx, 320
        jae .next
        push bx
        movzx bx, al
        mov ah, [cs:cp_map + bx - 1]
        pop bx
        call cp_addr
        cmp byte [cs:cp_op], 0
        jne .back
        mov al, [es:di]
        mov [cs:bp], al
        mov [es:di], ah
        jmp .next
.back:  cmp [es:di], ah
        jne .next
        mov al, [cs:bp]
        mov [es:di], al
.next:  inc bp
        inc cx
        jmp .col
.end:   inc si
        mov ax, si
        cmp al, [cs:cp_rows]
        jb .row
        ret
%endmacro

%macro SHARED_cp_put 0
cp_put:
        push es
        call cine_where
        mov [cs:cp_x], cx
        mov [cs:cp_y], dx
        mov ax, 0xA000
        mov es, ax
        call cp_vga
        mov ax, [cs:cp_now]
        mov [cs:cp_page], ax
        mov byte [cs:cp_op], 0
        call cp_pass
        call cp_vga_back
        mov byte [cs:cp_drawn], 1
        pop es
        ret
%endmacro

%macro SHARED_cp_shape 0
cp_shape:
        db 1, 0
        db 1, 1, 0
        db 1, 2, 1, 0
        db 1, 2, 2, 1, 0
        db 1, 2, 2, 2, 1, 0
        db 1, 2, 2, 2, 2, 1, 0
        db 1, 2, 2, 2, 2, 2, 1, 0
        db 1, 2, 2, 2, 2, 2, 2, 1, 0
        db 1, 2, 2, 2, 1, 1, 1, 1, 0
        db 1, 2, 1, 1, 2, 2, 1, 0
        db 1, 1, 0xFF, 0xFF, 1, 1, 1, 0
           times CP_SHAPE_BYTES - 69 db 0
%endmacro

%macro SHARED_cp_vga_back 0
cp_vga_back:
        mov dx, 0x3CE
        xor bx, bx
.back:  mov al, [cs:cp_gc_ix + bx]
        mov ah, [cs:cp_gc + bx]
        out dx, ax
        inc bx
        cmp bx, 5
        jb .back
        mov al, [cs:cp_gc_i]
        out dx, al
        mov dx, 0x3C4
        mov al, 2
        mov ah, [cs:cp_mask]
        out dx, ax
        mov al, [cs:cp_seq_i]
        out dx, al
        ret
%endmacro

%macro SHARED_mouse_init 0
mouse_init:
        or ax, ax
        jz .none
        push bp
        mov bp, sp
        add word [bp + 2], MI_SKIP
        pop bp
        pusha
        call mouse_ratio
        popa
.none:  iret
%endmacro

%macro SHARED_mouse_ratio 0
mouse_ratio:                            ; (the driver's 16 mickeys for 8 pixels up and down made 10:
        mov ax, 0x0F                    ; with the window's aspect correction a pixel is 1.2 times as
        mov cx, 8                       ; tall as it is wide, so up and down moves as far on the
        mov dx, 10                      ; screen as across)
        int 0x33
        ret
%endmacro

; AGE_RAND: AX a random word (AGE_SEED, h * 25173 + 13849, mixed with the BIOS's tick count). The caller
; keeps AGE_SEED (a word) beside it.
%macro SHARED_age_rand 0
age_rand:
        push es
        push word 0x40
        pop es
        mov ax, [es:0x6C]
        pop es
        xor ax, [cs:age_seed]
        imul ax, ax, 25173
        add ax, 13849
        mov [cs:age_seed], ax
        ret
%endmacro

%macro SHARED_save_nat 0
save_nat:
        add [bp - 2], al
        cmp byte [cs:sv_nat], 0
        je .out
        mov byte [cs:sv_nat], 0
        push ax
        mov al, [bp - 2]
        cmp al, SAVE_CANT
        jl .keep                        ; (can't save: a natural 20 doesn't either)
        cmp al, [bp - 1]
        jge .keep
        mov al, [bp - 1]
        mov [bp - 2], al
.keep:  pop ax
.out:   iret
%endmacro

; FRAMED: the routine AX called in a frame the overlay manager can fix up, the INT's way back (IP, then CS) BX
; bytes above the caller's SP: pushed as a far call's with BP, BP made that frame, and the way back put back as
; the manager has left it (a call that opens windows through other overlays may move the creation screen's
; overlay: an EDIT's panel change quit both games, 2026-11-29). AX, BX, DX changed.
%macro SHARED_framed 0
framed:
        add bx, sp
        add bx, 2                       ; (past this call's way back)
        push bx
        push word [ss:bx + 2]
        push word [ss:bx]
        push bp
        mov bp, sp
        call ax
        pop bp
        pop ax
        pop dx
        pop bx
        mov [ss:bx], ax
        mov [ss:bx + 2], dx
        ret
%endmacro

%macro SHARED_box_fit 0
box_fit:
        pusha
        cmp dx, BOX_INFO_ROW
        jl .out                     ; (a row above INFO's: the box's width)
        mov cx, BOX_INFO_X
        sub cx, ax
        jle .out
        mov ax, cx
        xor dx, dx
        mov cx, BOX_GLYPH
        div cx
        mov cx, ax                  ; (CX: the most characters before the button)
        lea si, [bp - BOX_LINE]
        xor bx, bx                  ; (BX: the slash's place, 0 none)
.scan:  mov al, [ss:si]
        or al, al
        jz .ends
        cmp al, '/'
        jne .step
        or bx, bx
        jnz .step
        mov bx, si
.step:  inc si
        jmp .scan
.ends:  mov ax, si
        sub ax, bp
        add ax, BOX_LINE            ; (AX: the line's length)
        cmp ax, cx
        jbe .out                    ; (it fits)
        or bx, bx
        jz .out                     ; (no large dice: the game's own line)
.cut:   mov byte [ss:bx], 0         ; "2D4+1": the game's own line
.out:   popa
        ret
%endmacro

; FORMATION_MARK, FORMATION_UNMARK: around the routine moving the map's creatures and walking the party in
; formation (FORMATION_ROOM's), the squares under the feet of a creature standing between squares given 40h,
; so the members' ways (and the formation's own test of a member's square) go round them as round any
; figure's square, and taken off again at its end. Each creature (a thing 4 and on, drawn, not hidden, not in
; a step (+0's 20h), its draw entry's flag 4, its kind in the things' table (FR_KINDS, 3 bytes a thing, in the
; goals' segment) not 1, an object's: a door's leaves and posts stand where squares meet with flag 4 too, and
; marked they shut the open doorway to the members; 2 a creature, 0 a figure of the scenery, as the pens'
; gladiators) within FR_NEAR of the leader: the squares whose middle is under
; 16 pixels across and down from its feet (one, two or four; a creature on a square's middle only that one,
; which it marks itself), not the leader's, not one with 40h already, noted (FR_MOST at most). FORMATION_ROOM's
; equs, and FR_LEAD_GAP (DS less the segment of the leader's number, a word at FR_LEAD). All registers kept;
; the flags not.
; FORMATION_PICK, from the routine's "a member's goal chosen" (BP its frame: the goal at [BP-8] and [BP-0Ah],
; the leader's square at [BP-12h] and [BP-14h], SI the member): the game sends a member whose square is taken
; (now too: under such a creature's feet) to the leader's square, to walk up to the leader and stop wherever its
; way brings it (once beside Reyhan, once in the leader's own figure). With squares marked, that goal is made
; the square round the leader nearest the member that is on the map, free (no 40h, or the member's own) and no
; other member's goal (FR_GOALS_GAP: DS less the goals' segment, FR_GOALS the first's x there, 13h bytes a
; creature); with none, the game's. CF set when the goal is then the one the member has already (the routine's
; "nothing new": the caller goes on past the goal's setting), so a member doesn't walk to and fro.
FR_NEAR equ 8 * 16
FR_MOST equ 16                          ; (24 until the doors were left out: their pieces took most of them)
%macro SHARED_formation_ends 0
; FORMATION_IN, FORMATION_OUT's code: the game's "mov di,[bp+6]" made and the squares marked; at the loop's
; last "cmp si,4 / jge", once SI is 4 or more (the last thing done) the marks taken off and the way back moved
; FR_OUT_SKIP on (past the "jmp" back), else on to the "jmp" back.
formation_in:
        mov di, [bp + 6]
        call formation_mark
        iret
formation_out:
        cmp si, 4
        jl .on
        call formation_unmark
        push bp
        mov bp, sp
        add word [bp + 2], FR_OUT_SKIP
        pop bp
.on:    iret
%endmacro
; FORMATION_MARK and FORMATION_UNMARK as %1 and %2, with the marks they keep, in either helper's tail.
%macro SHARED_formation_marks 2
%1:
        pushad
        push es
        push fs
        push gs
        mov word [cs:fm_count], 0
        mov ax, ds
        sub ax, FR_LEAD_GAP
        mov es, ax
        imul si, [es:FR_LEAD], FR_STRIDE
        mov ax, [si + FR_THINGS + FR_X]
        mov [cs:fm_lx], ax
        mov ax, [si + FR_THINGS + FR_X + 2]
        mov [cs:fm_ly], ax
        les di, [FR_TILES]
        mov ax, es
        or ax, di
        jz .out                         ; (no map)
        lfs bx, [FR_DRAW]
        mov [cs:fm_draw], bx
        mov ax, ds
        sub ax, FR_GOALS_GAP
        mov gs, ax                      ; (the things' kinds, in the goals' segment)
        mov si, FR_THINGS + 4 * FR_STRIDE
        mov cx, FR_COUNT - 4
.thing: mov bx, [si + 1]
        cmp bx, 0xFFFF
        je .next                        ; (not drawn)
        test byte [si], 0xA0
        jnz .next                       ; (hidden, or in a step)
        shl bx, 3
        add bx, [cs:fm_draw]
        test byte [fs:bx + 5], 4
        jz .next                        ; (a wall's or furniture's)
        mov ax, FR_COUNT
        sub ax, cx
        imul bx, ax, 3
        cmp byte [gs:bx + FR_KINDS], 1
        je .next                        ; (an object: a door's leaf or post, a chest, a fire)
        mov ax, [si + FR_X]
        sub ax, [cs:fm_lx]
        jns .x
        neg ax
.x:     cmp ax, FR_NEAR
        jae .next
        mov ax, [si + FR_X + 2]
        sub ax, [cs:fm_ly]
        jns .y
        neg ax
.y:     cmp ax, FR_NEAR
        jae .next
        mov ax, [si + FR_X]             ; (the columns (x - 8) / 16 to (x + 7) / 16, one or two)
        sub ax, 8
        sar ax, 4
        mov dx, [si + FR_X + 2]         ; (and the rows)
        sub dx, 8
        sar dx, 4
        call .square
        inc ax
        call .square
        inc dx
        call .square
        dec ax
        call .square
.next:  add si, FR_STRIDE
        loop .thing
.out:   pop gs
        pop fs
        pop es
        popad
        ret
; .square: column AX, row DX, if under the creature's feet (SI's record), on the map, not the leader's, with no
; 40h and room in FM_OFFS: given 40h, noted. AX, DX kept.
.square:
        pusha
        mov bx, ax
        shl bx, 4
        add bx, 8 + 15
        sub bx, [si + FR_X]
        cmp bx, 31
        jae .no                         ; (its middle 16 or more across)
        mov bx, dx
        shl bx, 4
        add bx, 8 + 15
        sub bx, [si + FR_X + 2]
        cmp bx, 31
        jae .no                         ; (... or up and down)
        cmp ax, 128
        jae .no
        cmp dx, 98
        jae .no
        mov bx, [cs:fm_lx]
        shr bx, 4
        cmp bx, ax
        jne .other
        mov bx, [cs:fm_ly]
        shr bx, 4
        cmp bx, dx
        je .no                          ; (the leader's own)
.other: mov bx, [cs:fm_count]
        cmp bx, FR_MOST
        jae .no
        shl dx, 7
        add dx, ax
        add di, dx
        test byte [es:di], 0x40
        jnz .no
        or byte [es:di], 0x40
        shl bx, 1
        mov [cs:fm_offs + bx], di
        inc word [cs:fm_count]
.no:    popa
        ret

%2:
        pusha
        push es
        les di, [FR_TILES]
        mov cx, [cs:fm_count]
        mov word [cs:fm_count], 0
        jcxz .out
        mov si, fm_offs
.each:  mov di, [cs:si]
        and byte [es:di], ~0x40
        add si, 2
        loop .each
.out:   pop es
        popa
        ret
fm_count dw 0
fm_lx    dw 0
fm_ly    dw 0
fm_draw  dw 0
fm_offs  times FR_MOST dw 0
%endmacro
; FORMATION_PICK's code as %1, in either helper's tail. SS:BP the game's frame; CF set when the member's goal
; is the one it has.
%macro SHARED_formation_pick 1
%1:
        cmp word [cs:fm_count], 0
        je .no
        pushad
        push es
        mov ax, [bp - 8]
        cmp ax, [bp - 0x12]
        jne .keep
        mov ax, [bp - 0x0A]
        cmp ax, [bp - 0x14]
        jne .keep                       ; (not the leader's square)
        imul bx, si, FR_STRIDE          ; (the member's own square)
        mov ax, [bx + FR_THINGS + FR_X]
        shr ax, 4
        mov [cs:fm_ox], ax
        mov ax, [bx + FR_THINGS + FR_X + 2]
        shr ax, 4
        mov [cs:fm_oy], ax
        imul ax, si, 0x13               ; (its own goal's place, which isn't another member's)
        mov [cs:fm_own], ax
        mov word [cs:fm_best], 0xFFFF
        mov di, fm_steps
.next:  cmp di, fm_steps + 16
        jae .chosen
        mov ax, [bp - 0x12]
        movsx cx, byte [cs:di]
        add ax, cx
        mov dx, [bp - 0x14]
        movsx cx, byte [cs:di + 1]
        add dx, cx
        add di, 2
        cmp ax, 128
        jae .next
        cmp dx, 98
        jae .next
        mov cx, ax                      ; (its distance from the member's square, both ways, x 32)
        sub cx, [cs:fm_ox]
        jns .dx
        neg cx
.dx:    mov bx, dx
        sub bx, [cs:fm_oy]
        jns .dy
        neg bx
.dy:    add cx, bx
        jz .score                       ; (the member's own: its mark is its own)
        les bx, [FR_TILES]
        push dx
        shl dx, 7
        add dx, ax
        add bx, dx
        pop dx
        test byte [es:bx], 0x40
        jnz .next
.score: shl cx, 5
        add cx, di
        sub cx, fm_steps
        cmp cx, [cs:fm_best]
        jae .next
        mov bx, ds                      ; (another member's goal?)
        sub bx, FR_GOALS_GAP
        mov es, bx
        xor bx, bx
.goal:  cmp bx, 4 * 0x13
        jae .best
        cmp bx, [cs:fm_own]
        je .g_on
        cmp ax, [es:bx + FR_GOALS]
        jne .g_on
        cmp dx, [es:bx + FR_GOALS + 2]
        je .next
.g_on:  add bx, 0x13
        jmp .goal
.best:  mov [cs:fm_best], cx
        mov [bp - 8], ax                ; (the goal: the best so far)
        mov [bp - 0x0A], dx
        jmp .next
.chosen:
        mov bx, ds                      ; (CF: the member's goal already)
        sub bx, FR_GOALS_GAP
        mov es, bx
        imul bx, si, 0x13
        mov ax, [bp - 8]
        cmp ax, [es:bx + FR_GOALS]
        jne .keep
        mov ax, [bp - 0x0A]
        cmp ax, [es:bx + FR_GOALS + 2]
        jne .keep
        pop es
        popad
        stc
        ret
.keep:  pop es
        popad
.no:    clc
        ret
fm_ox    dw 0
fm_oy    dw 0
fm_best  dw 0
fm_own   dw 0
fm_steps db 0, -1, -1, 0, 1, 0, 0, 1, -1, -1, 1, -1, -1, 1, 1, 1   ; (the four sides, then the corners)
%endmacro

%macro SHARED_aoo_unarmed 0
aoo_unarmed:
        call aoo_bare
        jc .ret
        xchg ax, dx
        call aoo_bare
        xchg ax, dx
        cmc
.ret:   ret
%endmacro

%macro SHARED_aoo_old 0
aoo_old:
        cmp cx, 1
        jne .new
        push ax
        push bx
        push dx
        cmp bx, AOO_CREATURES
        jae .newp
        cmp dx, AOO_CREATURES
        jae .newp
        add bx, bx
        mov ax, [cs:bx + aoo_start]
        mov bx, dx
        add bx, bx
        mov dx, [cs:bx + aoo_start]
        cmp ax, -1
        je .newp
        cmp dx, -1
        je .newp
        call aoo_apart
        cmp al, 1
        je .out                         ; (ZF: CF clear)
.newp:  stc
.out:   pop dx
        pop bx
        pop ax
        ret
.new:   stc
        ret
%endmacro

; IN_THE_DARK: carry set if combatant BX stands in magical darkness, a continual darkness lantern's (the
; Loader's IN_DARK bit of its WORLD_PROFILES kind byte: worldlights.dark_things). BX, ES changed.
%macro SHARED_in_the_dark 0
in_the_dark:
        push ax
        mov al, IN_DARK
        jmp short marked
; SEES_BY_NIGHT: the same for a thief with Night Vision (NIGHT_EYES: nightvision.py), whom moonlight and starlight
; don't hinder.
sees_by_night:
        push ax
        mov al, NIGHT_EYES
marked: cmp bx, 320
        jae .out                        ; (carry clear)
        shl bx, 1
        mov es, [cs:tail_seg]
        test [es:world_profiles + bx], al
        jz .out
        stc
.out:   pop ax
        ret
%endmacro
; DARK_HIT: AX (what the night adds to the weapon attack's to hit) with magical darkness' (daynight.dark_to_hit):
; the attacker ([BP+18h]) in it DARK_BLIND less, the target in it DARK_BLIND more, and no moonlight's or
; starlight's besides; none of those two either for an attacker with Night Vision. BX, ES changed.
%macro SHARED_dark_hit 0
dark_hit:
        push cx
        xor cx, cx
        mov bx, [TARGET]
        call in_the_dark
        jnc .attacker
        inc cx
        add ch, DARK_BLIND
.attacker:
        mov bx, [bp + 0x18]
        call in_the_dark
        jnc .sum
        inc cx
        sub ch, DARK_BLIND
.sum:   mov bx, [bp + 0x18]
        call sees_by_night
        adc cl, 0
        jz .out
        or ax, ax
        jns .add
        xor ax, ax
.add:   add al, ch
        cbw
.out:   pop cx
        ret
%endmacro
; ENEMY_HIT: AX (NIGHT_HIT's) with ENEMY_BONUS more when the target is the kind of creature the ranger attacking (party
; member [BP+0Eh]) has for its species enemy: the member's bit in the target's half byte of ENEMY_BITS, the Loader's
; (speciesenemy.py). Others kept.
%macro SHARED_enemy_hit 0
ENEMY_BONUS equ 4               ; (Player's Handbook p. 40: speciesenemy.TO_HIT)
enemy_hit:
        cmp word [bp + 0x0E], 4
        jae .ret
        push cx
        push si
        push es
        mov si, [TARGET]
        cmp si, ENEMY_MOST
        jae .out
        mov cx, [bp + 0x0E]
        shr si, 1
        jnc .low
        add cl, 4
.low:   mov es, [cs:tail_seg]
        bt word [es:enemy_bits + si], cx
        jnc .out
        add ax, ENEMY_BONUS
.out:   pop es
        pop si
        pop cx
.ret:   ret
%endmacro
; A RANGER'S PICK of its species enemy (speciesenemy.py), on the weapon window's pop-up in a mode of its own (LV_ENEMY),
; with a window of its own (ENEMY_ID: specieswindow.py) of ENEMY_KINDS slots, of which a Seeker is offered the evil.
; The kind goes on the sheet's +4, over the experience the games copy there. It is asked for at creation's DONE
; (ENEMY_NEW), at a level gained as a ranger (ENEMY_LEVEL: so at 2nd level after a change of class) and on the map when the
; Loader asks (ENEMY_TICK); EXIT leaves it unpicked. %1 the sheets' far pointer, %2 a sheet's size, %3 its class flags,
; %4 the picks the psionicists' pop-up is to open with (CS:, a byte, 0 the level's), %5 those left in it (DS:).
; ENEMY_OPEN, the helper's own, opens the window for member SI. DS the game's; all registers kept.
%macro SHARED_enemy_pick 5
LV_ENEMY       equ 2            ; (LV_MODE's)
ENEMY_KINDS    equ 9
ENEMY_FIRST    equ 0x8E0        ; (specieswindow.FIRST)
ENEMY_EVIL     equ 1101001b     ; (undead, mind-eaters, slavers and templars: speciesenemy.EVIL)
ENEMY_AT       equ 4            ; (speciesenemy.SHEET_VALUE, ENEMY_SHIFT, ENEMY_MASK, OURS_SHIFT)
ENEMY_SHIFT    equ 22
ENEMY_MASK     equ 0x1F
ENEMY_OURS     equ 1 << 30
ENEMY_WIDTH    equ 176          ; (the window: specieswindow.WIDTH, HEIGHT, centred, and its lines under the slots)
ENEMY_X        equ (320 - ENEMY_WIDTH) / 2
ENEMY_Y        equ (200 - 148) / 2
ENEMY_LINES    equ 7 + 3 * 34           ; (as the weapon window: 4 empty rows over the words, 5 under)
enemy_new:
        push es
        push bx
        call enemy_sheet
        test word [es:bx + %3], 0x200   ; (a ranger)
        pop bx
        pop es
        jz enemy_ret
enemy_ask:
        cmp si, 4
        jae enemy_ret
        pushad
        push es
        mov es, [cs:tail_seg]
        cmp byte [es:enemy_off], 0
        jne .out
        bts word [es:enemy_asked], si
        call enemy_sheet
        mov eax, [es:bx + ENEMY_AT]
        shr eax, ENEMY_SHIFT
        cmp ah, ENEMY_OURS >> ENEMY_SHIFT + 8
        jne .none                       ; (the game's: experience)
        test al, ENEMY_MASK
        jnz .out                        ; (chosen: for life)
.none:  mov eax, (1 << ENEMY_KINDS) - 1
        call kit_is_b
        db KIT_SEEKER
        jne .all
        mov al, ENEMY_EVIL
        mov ah, 0
.all:   mov [cs:lv_avail], eax
        mov [cs:lv_member], si
        mov word [cs:pk_count], 0
        mov word [cs:pk_first], ENEMY_FIRST
        mov word [cs:pk_most], ENEMY_KINDS
        mov byte [cs:lv_left], 1
        mov byte [cs:lv_mode], LV_ENEMY
        call enemy_open
        mov byte [cs:lv_mode], 0
        mov word [cs:pk_first], PICK_FIRST
        mov word [cs:pk_most], KIND_COUNT
.out:   pop es
        popad
enemy_ret:
        ret

; ENEMY_WIN: (the pop-up's window about to open, its id and place at [BP+8] to [BP+12]) ours in LV_ENEMY.
enemy_win:
        cmp byte [cs:lv_mode], LV_ENEMY
        jne enemy_ret
        mov word [bp + 8], ENEMY_ID
        mov word [bp + 10], ENEMY_X
        mov word [bp + 12], ENEMY_Y
        ret

; PK_WIDTH: CX the width of the window's two lines, DX their place in it.
pk_width:
        mov cx, PK_PICK_WIDTH
        mov dx, PK_PICK_Y
        cmp byte [cs:lv_mode], LV_ENEMY
        jne enemy_ret
        mov cx, ENEMY_WIDTH
        mov dx, ENEMY_LINES
        ret

; ENEMY_LEVEL: SI gone up a level in the class at [BP+8] of the frame BP was pushed in.
enemy_level:
        push bx
        mov bx, [bp]
        mov bx, [ss:bx + 8]
        sub bx, 13                      ; (the four rangers, 13 to 16)
        cmp bx, 4
        pop bx
        jb enemy_ask
        ret

; ENEMY_SHEET: ES:BX member SI's sheet. Others kept.
enemy_sheet:
        push ax
        les bx, [%1]
        imul ax, si, %2
        add bx, ax
        pop ax
        ret

; ENEMY_TAKE: kind AX (from 0) on LV_MEMBER's sheet, the other bits of ours kept. All registers kept.
enemy_take:
        pushad
        push es
        mov si, [cs:lv_member]
        call enemy_mine
        inc ax
        shl ax, ENEMY_SHIFT - 16
        and word [es:bx + ENEMY_AT + 2], ~(ENEMY_MASK << ENEMY_SHIFT - 16)
        or [es:bx + ENEMY_AT + 2], ax
        pop es
        popad
        ret

; ENEMY_MINE: ES:BX member SI's sheet, its +4 made ours, empty, if it held the game's (experience). Others kept.
enemy_mine:
        call enemy_sheet
        push ax
        mov al, [es:bx + ENEMY_AT + 3]
        shr al, 6
        dec al
        pop ax
        jz enemy_ret
        mov dword [es:bx + ENEMY_AT], ENEMY_OURS
        ret

; PSIONIC PICKS SKIPPED at a level up (Daaki, 2027-01-01: the game lost them) come back at the next load. PSI_LEVEL, in
; place of the level up's call of the psionicists' pop-up, opens it for member SI and adds the picks left on EXIT to
; PSI_LATER, six bits beside the species enemy. ASK_ON_MAP opens it for AX of them (the Loader's request,
; speciesenemy.Asking), what is left again kept, or with AX 0 the species enemy's window. DS the game's; AX, BX and ES changed.
PSI_LATER      equ 0x3F         ; (of the sheet's byte +6: speciesenemy.LATER_SHIFT, LATER_MASK)
ask_on_map:
        or al, al
        jz enemy_ask
        mov [cs:%4], al
        call enemy_sheet
        sub [es:bx + ENEMY_AT + 2], al  ; (the request holds 31, the sheet 63)
psi_level:
        call psi_open
        mov al, [%5]
        cmp al, 0
        je enemy_ret
        call enemy_mine
        add [es:bx + ENEMY_AT + 2], al
        ret

; ENEMY_WORDS_OF: AX the tail's segment, SI kind AL's name there, DI the creatures of it. Others kept.
enemy_words_of:
        push bx
        push es
        mov es, [cs:tail_seg]
        movzx bx, al
        add bx, bx
        mov di, enemy_words
.each:  mov si, di
        call .past
        dec bx
        js .got
        jmp .each
.got:   mov ax, es
        pop es
        pop bx
        ret
.past:  inc di
        cmp byte [es:di - 1], 0
        jne .past
        ret
%endmacro
; ENEMY_BITS' table in the tail, right after LARGE_BITS, behind a mark: the Loader writes no other helper's.
ENEMY_ROOM equ 320
%macro SHARED_enemy_bits 0
           db 'ENEMY'
enemy_bits times ENEMY_MOST / 2 db 0
enemy_off   db 0                ; (the Loader's: 1 with the Options tab's switch off)
enemy_req   db 0                ; (the Loader's: bits 0-2 the member to ask on the map, from 1, bits 3-7 the psionic picks it
                                ;   skipped, 0 for its species enemy; 0 once asked)
enemy_asked dw 0                ; (a bit for each member asked, for the Loader, which clears it at a load)
enemy_words db 'THE UNDEAD', 0, 'ZOMBIES, SKELETONS', 0
            db 'BEINGS OF OTHER PLANES', 0, 'ELEMENTALS, GENIES', 0
            db 'VERMIN', 0, 'SPIDERS, MASTYRIALS', 0
            db 'MIND-EATERS', 0, 'PSURLONS, MIND FLAYERS', 0
            db 'LIZARDS AND SERPENTS', 0, 'SSURRANS, YUAN-TI', 0
            db 'SLAVERS AND BRIGANDS', 0, 'SLAVE HUNTERS, THUGS', 0
            db 'TEMPLARS AND DEFILERS', 0, 'OF ANY CITY', 0
            db 'GIANTS', 0, 'HALF-GIANTS TOO', 0
            db 'WYVERNS AND DRAKES', 0, 'FIRE DRAKES, AIR DRAKES', 0
            times ENEMY_ROOM - ($ - enemy_words) db 0  ; (a fixed room: other words move nothing behind them, so Recompiled's
                                ; entry lists stay good)
%endmacro
; DARK_REAR: in the attack's set-up (SI the attacker, DI the target, combatants), no backstab with either in
; magical darkness (Combat & Tactics' total darkness): the flag %1 cleared, its 2 to hit given back on %2.
; All registers kept.
%macro SHARED_dark_rear 2
dark_rear:
        cmp %1, 0
        je .ret
        push bx
        push es
        mov bx, si
        call in_the_dark
        jc .blind
        mov bx, di
        call in_the_dark
        jnc .out
.blind: mov %1, 0
        add %2, 2
.out:   pop es
        pop bx
.ret:   ret
%endmacro

; Process a lit row in groups of four bytes on the same VGA plane.
%macro LIGHT_PIXELS 0
        push bp
        mov bp, [n_b0]
        shl bp, 2
        add bp, cx
        test si, 3
        jz %%quads
%%one:  mov bl, [es:di]
        mov bh, [ds:light_mask + bp]
        mov al, [night_tab + bx]
        mov [es:di], al
        inc di
        add bp, 4
        dec si
        test si, 3
        jnz %%one
%%quads:
        shr si, 2
        jz %%done
%%quad: mov eax, [es:di]
%assign lit_dx 0
%rep 4
        mov bl, al
        mov bh, [ds:light_mask + bp + lit_dx]
        mov al, [night_tab + bx]
        ror eax, 8
%assign lit_dx lit_dx+4
%endrep
        mov [es:di], eax
        add bp, 16
        add di, 4
        dec si
        jnz %%quad
%%done: pop bp
        mov bx, night_tab
%endmacro

; Optional Recompiled inventory observation. Both leaf calls are ordinary
; returns in DOS. A matching lift sets AX at the first call and consumes
; ES:DI (large dice) and SS:[BP-2Eh] (original formatted attack) at the second.
; No bytes of the rendered inventory string are changed.
%macro SHARED_wide_damage 3
wide_damage:
        xor ax, ax
        call wide_damage_begin
        test ax, ax
        jz .done
        sub sp, 32
        cmp si, SHILLELAGH_TYPE
        je .shillelagh
        call %1
        jc .same
        jmp .parse
.shillelagh:
        mov ax, 0x0402
        mov dl, -1
.parse: call %2
        jc .same
        mov di, sp
        call %3
        jmp .send
.same:  lea di, [bp-0x2e]
.send:  call wide_damage_emit
        add sp, 32
.done:  ret
wide_damage_begin:
        ret
wide_damage_emit:
        ret
%endmacro

%macro SHARED_psi_on 0
psi_on:
        cmp byte [cs:psi_mode], 0
        jne .ret
        cmp byte [cs:board_psi], 0
.ret:   ret
%endmacro

%macro SHARED_mind_warrior 0
mind_warrior:
        push ax
        push bx
        push es
        MEMBER_SHEET
        mov al, KIT_MIND_WARRIOR
        call kit_has
        pop es
        pop bx
        pop ax
        ret
%endmacro

%macro SHARED_race_bonus 0
race_bonus:
        mov ah, 0
        cmp al, 4
        jb .got
        inc ah
        cmp al, 7
        jb .got
        inc ah
        cmp al, 11
        jb .got
        inc ah
        cmp al, 15
        jb .got
        inc ah
        cmp al, 19
        jb .got
        inc ah
        cmp dl, HALFLING_RACE
        je .got
        cmp al, 22
        jb .got
        inc ah
.got:   mov al, ah
        ret
%endmacro

; FL_GO: (FREE_LOOK's sites) how far on the routine's end lies from the INT's way back, pushed: held
; (FL_HOLD), the INT goes back that much further on. (A step, not an address: Dark Sun Recompiled
; numbers a routine's code from its own segment, so the INT's way back there is not the game's.)
%macro SHARED_fl_go 0
fl_go:  call fl_hold
        jnc .on
        push bp
        mov bp, sp
        push ax
        mov ax, [bp + 2]                ; (the step on to the routine's end)
        add [bp + 4], ax                ; (the INT's way back)
        pop ax
        pop bp
.on:    add sp, 2
        iret
%endmacro

; FL_SPACE: (OUR_KEY's) Space with the view moved in a foe's turn (FL_FREE) and no window of the game's
; up (its pointer, FL_WINDOW_GAP below the game's DS as the last pass had it, FL_DS): FL_SNAP and CF
; set, the next pass moving the view; else CF clear. (Not "a pass just run": in a foe's blow or walk
; the game reads keys between passes seconds apart, and Space was mostly lost.) Registers kept.
%macro SHARED_fl_space 0
fl_space:
        cmp ax, KEY_SPACE
        jne .no
        cmp byte [cs:fl_free], 0
        je .no
        push ax
        push es
        mov ax, [cs:fl_ds]
        sub ax, FL_WINDOW_GAP
        mov es, ax
        mov ax, [es:0]
        or ax, [es:2]
        pop es
        pop ax
        jnz .no
        mov byte [cs:fl_snap], 1
        stc
        ret
.no:    clc
        ret
%endmacro

; DISPLACED_FIRST: CF set if the first attack on combatant AX this fight is still to come and misses: it
; wears a Cloak of Displacement (CLOAK_DISPLACES). DISPLACED_USED: a bit for each combatant whose first
; attack has come, cleared at a fight's first round (ACID_ROUND). An attack that starts the fight comes
; before that round, with no fight on yet: it clears the last fight's bits itself, and DISPLACED_OPEN keeps
; its own through the round's clearing. DS the game's; all registers kept.
%macro SHARED_displaced_first 0
displaced_first:
        cmp ax, MAP_COUNT
        jae .no
        call cloak_displaces
        jnc .ret
        call pp_fighting
        jnz .fight
        bts word [cs:displaced_open], 0
        jc .fight
        call displaced_zero
.fight: bt [cs:displaced_used], ax
        cmc
        ret
.no:    clc
.ret:   ret
displaced_clear:                    ; (a fight's first round; all registers kept)
        btr word [cs:displaced_open], 0
        jc displaced_kept
displaced_zero:
        pusha
        push es
        push cs
        pop es
        mov di, displaced_used
        mov cx, DISPLACED_BYTES
        xor al, al
        cld
        rep stosb
        pop es
        popa
displaced_kept:
        ret
displaced_used times DISPLACED_BYTES db 0
displaced_open dw 0                 ; (bit 0: a fight's opening attack has come, its first round not yet)
%endmacro

%macro SHARED_ct_find 0
ct_find:
        mov bx, own_casts
.each:  cmp [cs:bx], al
        je .out                         ; (CF clear)
        add bx, CT_ROW
        cmp bx, own_casts + CT_ROWS * CT_ROW
        jb .each
        stc
.out:   ret
%endmacro

%macro SHARED_ct_beside 0
ct_beside:
        push bx
        push es
        call ct_target
        mov bx, [es:bx + CT_TARGETS]
        test bx, bx
        js .out                         ; (nobody: ZF clear)
        call ct_next
.out:   pop es
        pop bx
        ret
%endmacro

; TRIPS AND WAITS (both helpers' tails; DS the game's, BP the game's frame). TRIP_FAR: "mov ax,[bp+6] / mov
; [REGION],ax" where the party's way to another area takes (its arguments the area and the square): done, and with
; RULE_HI_TRAVEL the hours between the two areas (ROADS) added to the game's clock while the map loads. An area pair
; stands once for both ways. SKIMMER_RIDE (0: none) is the area of a ride: its way out counts from where it was
; boarded (itself, for a game loaded on the ride). TRIP_MAGIC: squares no road leads to (a spell's, a dream's): no hours. WAIT_FAR: a rest asked for with a
; wait (WAIT_HOURS or WAIT_UNTIL in its hours' high byte): the clock moved on, nothing healed, no slot filled. The
; game's own next look at its events ends what ran out meanwhile, as after a rest.
; Both give SI, a RS_TIME entry's words (RS_TRIP or RS_WAIT, the seconds, the two areas, the wait), CF set for one.
%macro SHARED_time_passes 0
clock_now:                              ; EAX the game's clock, seconds; BX, ECX, EDX, ES lost
        les bx, [CLOCK_AT]
        mov eax, [es:bx]
        movzx ecx, byte [CLOCK_SCALE]
        jcxz .ret
        cdq
        idiv ecx
.ret:   ret
clock_on:                               ; EAX seconds more on it; BX, ECX, ES lost
        mov [cs:time_frame + 2], eax
        les bx, [CLOCK_AT]
        movzx ecx, byte [CLOCK_SCALE]
        jcxz .add
        imul eax, ecx
.add:   add [es:bx], eax
        ret
trip_taken:                             ; the party leaves for area [BP+6]; CF set: hours went by (TIME_FRAME)
        mov ax, [bp + 6]
        mov dx, [REGION_AT]
        mov [REGION_AT], ax
        test word [gs:rules_hi], RULE_HI_TRAVEL
        jz .none
        cmp ax, SKIMMER_RIDE
        jne .way
        mov [cs:boarded_at], dx
        jmp .none
.way:   mov [cs:time_frame + 6], dx
        mov [cs:time_frame + 8], ax
        cmp dx, SKIMMER_RIDE
        jne .from
        xchg dx, [cs:boarded_at]
.from:  mov si, trip_magic
.magic: mov cl, [cs:si]
        test cl, cl
        jz .road
        cmp al, cl
        jne .other
        mov cx, [cs:si + 1]
        cmp cl, [bp + 8]
        jne .other
        cmp ch, [bp + 10]
        je .none
.other: add si, 3
        jmp .magic
.road:  mov ah, dl
        mov si, roads
.each:  mov dx, [cs:si]
        test dx, dx
        jz .none
        cmp ax, dx
        je .found
        xchg dl, dh
        cmp ax, dx
        je .found
        add si, 3
        jmp .each
.found: movzx eax, byte [cs:si + 2]
        imul eax, eax, 3600
        mov word [cs:time_frame], RS_TRIP
        call clock_on
        stc
        ret
.none:  clc
        ret
wait_taken:                             ; the wait in [BP+8]; CF clear: it is REST_LEAST or more and has a rest in it (the
                                        ;   hours before the rest's gone by here, [BP+8] the rest's own)
        mov ax, [bp + 8]
        mov [cs:time_frame + 10], ax
        mov word [cs:time_frame], RS_WAIT
        movzx ecx, al
        imul ecx, ecx, 3600
        mov [cs:wait_to], ecx
        cmp ah, WAIT_UNTIL
        jne .on
        call clock_now
        add eax, 8 * 3600               ; (its 0 is 08:00)
        mov ecx, 24 * 3600
        cdq
        idiv ecx
        mov eax, [cs:wait_to]
        sub eax, edx
        jg .set
        add eax, ecx                    ; (tomorrow's)
.set:   mov [cs:wait_to], eax
.on:    mov eax, [cs:wait_to]
        cmp eax, REST_LEAST * 3600
        jae .rest
        call clock_on
        stc
        ret
.rest:  mov word [cs:time_frame], RS_WAIT_REST
        mov word [bp + 8], REST_LEAST
        push eax
        sub eax, REST_LEAST * 3600
        call clock_on
        pop dword [cs:time_frame + 2]
        clc
        ret
time_frame times 6 dw 0
wait_to    dd 0
boarded_at dw SKIMMER_RIDE
%endmacro

; LIST_CARD: the ADD list's card of the chosen character (addlist.py: the window's layout and pictures).
; One site at four places, told apart by the way back's offset in the list's overlay (LC_AT_*); each does
; the game's code it stands for:
; - LC_AT_OPEN "mov es:[6],dx" (5 bytes), the window just made (DX:AX): its ten rows, buttons of the
;   Loader's (LC_ROWS on), given the game's numbers back, which its code asks for. LC_ON says there were
;   ten: a window without them is the game's own, and gets no card.
; - LC_AT_READ "mov ax,es:[bx+6]" (4 bytes), a character read from the roster into the list's place DI
;   (ES:BX its creature): what the card says of it kept in LC_TABLE. The game reads each only to take its name.
; - LC_AT_DRAW, the window's own drawing of its background: ours with the card on it (the site jumps past the
;   game's), or the game's own picture.
; - LC_AT_ROW "mov si,[bp+6]" (3 bytes), row SI chosen: the card drawn again.
; Run from the tail with DS the game's, LC_WAY over the SP it is entered with the INT's frame. LC_LEAVE is
; the way out: RETF to DSCLOG's stub, IRET in DSCLOG2. (Not a RETF to a near call after `push cs`: Dark Sun
; Recompiled doesn't follow that back.) The game's pictures and text are drawn in a frame the overlay manager
; can fix up (OVR_FRAME's reason): the painting's routine is another overlay's.
LC_ROWS     equ 0x5A00          ; (addlist.ROWS)
LC_WINDOW   equ 0x60FF          ; (addlist.WINDOW_PICTURE, CARD_PICTURE)
LC_CARD     equ 0x60FE
LC_KEYS     equ 0x6000          ; (inventoryart.FIRST: a painting's number, + figure * 256 + a bit a class)
LC_FIGURES  equ 14
LC_ENTRY    equ 22
                                ; (LC_MOST, each helper's: the list's places)
LC_WHO_X    equ 252             ; (the middle of the panel saying who it is)
LC_WHO_WIDE equ 61
LC_ROW_WIDE equ 80              ; (a row's name at most: addlist.ROW_WIDTH less its edges)
LC_TOP      equ 10              ; (the window's y on the screen: the text's is counted from it)
LC_RACE  equ 0                  ; (an entry: race, sex, three classes, their levels, six scores, the most hit
LC_SEX   equ 1                  ;   points and PSP and what is left of them, the painting's number)
LC_CLASS equ 2
LC_LEVEL equ 5
LC_SCORE equ 8
LC_HP    equ 14
LC_PSI   equ 18
%macro LC_AIM 2                 ; LC_TO the game's routine at segment %1, offset %2
        push word ((%1) - LC_DGROUP) & 0xFFFF
        push word %2
        call lc_aim
%endmacro
%macro SHARED_list_card 0
lc_to       dw 0, 0
lc_on       db 0
lc_line     times 24 db 0
lc_y        dw 0
lc_step     dw 0
lc_edge     dw 0
lc_ink      dw 0
lc_group    db 1, 1, 1, 1, 2, 2, 2, 2, 3, 4, 5, 6, 7, 7, 7, 7, 8   ; (a sheet's class, 1-17, to its name)
lc_sexes    db 'Male', 0, 'Female', 0
lc_races    db 'Human', 0, 'Dwarf', 0, 'Elf', 0, 'Half-elf', 0, 'Half-giant', 0, 'Halfling', 0, 'Mul', 0, 'Thri-kreen', 0
lc_classes  db 'Cleric', 0, 'Druid', 0, 'Fighter', 0, 'Gladiator', 0, 'Preserver', 0, 'Psionic', 0, 'Ranger', 0, 'Thief', 0
lc_scores   db 'STR', 0, 'DEX', 0, 'CON', 0, 'INT', 0, 'WIS', 0, 'CHR', 0
lc_hp       db 'HP', 0
lc_psi      db 'PSI', 0
; the width of each letter of the game's font (FONT 100) from the space to "z"
lc_widths   db 4, 4, 6, 6, 7, 6, 6, 6, 6, 6, 4, 4, 4, 6, 4, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 4, 4, 6, 6, 6, 5
            db 6, 6, 6, 6, 6, 6, 6, 6, 6, 4, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 6, 7, 6
            db 6, 6, 6, 6, 6, 6, 5, 6, 5, 2, 4, 5, 2, 6, 5, 6, 6, 6, 5, 5, 5, 5, 6, 6, 6, 6, 6
lc_keys     times LC_MOST dw 0
lc_table    times LC_MOST * LC_ENTRY db 0

list_card_far:
        push bp
        mov bp, sp
        cmp word [bp + 2 + LC_WAY], LC_AT_READ
        je lc_read
        cmp word [bp + 2 + LC_WAY], LC_AT_OPEN
        je lc_open
        cmp word [bp + 2 + LC_WAY], LC_AT_ROW
        jne .go
        mov si, [bp]                    ; (the game's BP)
        mov si, [ss:si + 6]
        test byte [cs:lc_on], 2         ; (chosen before the window is first drawn: that draws it)
        jz .out
.go:    sti
        pushad
        push es
        push word [bp + 4 + LC_WAY]     ; (the way back, as a far call's, then BP)
        push word [bp + 2 + LC_WAY]
        push word [bp]
        mov di, bp
        mov bp, sp
        push di
        cmp word [bp + 2], LC_AT_ROW
        je .row
        call lc_back
        jmp .drawn
.row:   LC_AIM LC_MOUSE_SEG, LC_MOUSE_OFF
        call far [cs:lc_to]
        mov ax, LC_CARD
        mov bx, 136 + 148 / 2
        mov dx, 40 + 110 / 2
        call lc_picture
        call lc_draw
        push word 0
        LC_AIM LC_MOUSE_SEG, LC_MOUSE_ON
        call far [cs:lc_to]
        add sp, 2
.drawn: pop di
        add sp, 2
        pop word [ss:di + 2 + LC_WAY]   ; (the way back, as the overlay manager has left it)
        pop word [ss:di + 4 + LC_WAY]
        pop es
        popad
.out:   pop bp
        LC_LEAVE

lc_open:
        mov [es:6], dx
        pusha
        push es
        mov es, dx
        mov bx, ax
        mov byte [cs:lc_on], 0
        mov cx, [es:bx + 243]           ; (its items, 30 bytes each)
        xor si, si
        movzx ax, byte [es:bx + 0xF2]
        add bx, ax
        add bx, 0x105
.item:  mov eax, [es:bx + 8]
        sub eax, LC_ROWS
        cmp eax, 10
        jae .next
        add ax, LC_FIRST_ROW
        mov [es:bx + 8], ax
        push es
        les di, [es:bx]
        mov [es:di + 8], ax
        pop es
        inc si
.next:  add bx, 30
        loop .item
        cmp si, 10
        jne .out
        mov byte [cs:lc_on], 1
.out:   pop es
        popa
        pop bp
        LC_LEAVE

lc_read:
        pushad
        push es
        cmp di, LC_MOST
        jae .out
        push di
        imul di, di, LC_ENTRY
        add di, lc_table
        xor si, si
.score: mov al, [es:bx + si + LC_CREATURE_SCORES]
        mov [cs:di + LC_SCORE], al
        inc di
        inc si
        cmp si, 6
        jb .score
        sub di, 6
        mov eax, [es:bx]                ; (hit points and PSP left)
        mov [cs:di + LC_HP], ax
        shr eax, 16
        mov [cs:di + LC_PSI], ax
        mov dx, [es:bx + LC_CREATURE_FIGURE]
        imul ax, [es:bx + 4], LC_SHEET_SIZE
        les bx, [LC_SHEETS]
        add bx, ax
        mov ax, [es:bx + LC_SHEET_MOST_HP]
        mov [cs:di + LC_HP + 2], ax
        mov ax, [es:bx + LC_SHEET_MOST_PSP]
        mov [cs:di + LC_PSI + 2], ax
        mov ax, [es:bx + LC_SHEET_RACE] ; (and the sex)
        mov [cs:di + LC_RACE], ax
        mov eax, [es:bx + LC_SHEET_CLASS]
        mov [cs:di + LC_CLASS], ax
        shr eax, 16
        mov [cs:di + LC_CLASS + 2], al
        mov eax, [es:bx + LC_SHEET_LEVEL]
        mov [cs:di + LC_LEVEL], ax
        shr eax, 16
        mov [cs:di + LC_LEVEL + 2], al
        push dx                         ; its name, cut to what a row has room for (this copy of it
        mov es, [bp - 34]               ;   is for the list alone): ES:BX as they came
        mov bx, [bp - 16]
        add bx, LC_CREATURE_NAME
        xor dx, dx
.name:  movzx si, byte [es:bx]
        sub si, ' '
        jb .named
        cmp si, 'z' - ' '
        ja .other
        add dl, [cs:si + lc_widths]
        jmp .wide
.other: add dl, 6
.wide:  inc bx
        cmp dl, LC_ROW_WIDE
        jbe .name
        mov byte [es:bx - 1], 0
.named: pop dx
        mov ax, dx                      ; the painting: the figure's in its classes' clothes
        add ax, LC_STOCK
        cmp dx, LC_FIGURES
        jae .key
        shl dx, 8
        add dx, LC_KEYS
        mov cx, 3
        cmp byte [cs:di + LC_RACE], 1
        jne .class
        mov cx, 1                       ; (a human's, the class it is now)
.class: movzx si, byte [cs:di + LC_CLASS]
        inc di
        dec si
        cmp si, 17
        jae .none
        movzx si, byte [cs:si + lc_group]
        dec si
        bts dx, si
.none:  loop .class
        mov ax, dx
.key:   pop di
        add di, di
        mov [cs:di + lc_keys], ax
.out:   pop es
        popad
        mov ax, [es:bx + 6]
        pop bp
        LC_LEAVE

; LC_BACK: the window's background; with the card, ours and the card on it.
lc_back:
        cmp byte [cs:lc_on], 0
        jne .ours
        push word 0
        push word LC_TOP
        push word 0
        push word 0x11
        LC_AIM LC_PICTURE_SEG, LC_PICTURE_AT
        call far [cs:lc_to]
        add sp, 8
        ret
.ours:  or byte [cs:lc_on], 2
        mov ax, LC_WINDOW
        mov bx, 160
        mov dx, LC_TOP + LC_BACK_HIGH / 2
        call lc_picture
        ; fall through

; LC_DRAW: the chosen character on the card.
lc_draw:
        mov ax, ds
        add ax, LC_DATA_SEG - LC_DGROUP
        mov es, ax
        mov si, [es:0]
        or si, si
        js lc_ret                       ; (none left to choose)
        add si, [es:2]
        cmp si, LC_MOST
        jae lc_ret
        mov bx, si
        add bx, bx
        mov ax, [cs:bx + lc_keys]
        mov bx, 136 + 82 / 2
        mov dx, 40 + 110 / 2
        call lc_picture
        imul si, si, LC_ENTRY
        add si, lc_table
        call lc_who
        mov word [cs:lc_ink], LC_YELLOW
        mov word [cs:lc_y], 81
        mov di, lc_scores
        xor bx, bx
.score: mov cx, 226
        call lc_put
        push bx
        mov al, [cs:si + bx + LC_SCORE]
        mov ah, 0
        mov bx, lc_line
        call lc_number
        pop bx
        push di
        mov di, lc_line
        mov cx, 278
        call lc_put_right
        pop di
        add di, 4
        add word [cs:lc_y], 8
        inc bx
        cmp bx, 6
        jb .score
        mov word [cs:lc_edge], 278      ; (the two lines' ends, nearer the edges with a hundred or more in either)
        cmp word [cs:si + LC_HP + 2], 100
        jge .wide
        cmp word [cs:si + LC_PSI + 2], 100
        jl .lines
.wide:  mov word [cs:lc_edge], 282
.lines: mov word [cs:lc_ink], LC_WHITE
        inc word [cs:lc_y]
        mov di, lc_hp
        lea bx, [si + LC_HP]
        call lc_left
        mov word [cs:lc_ink], LC_BLUE
        add word [cs:lc_y], 9
        mov di, lc_psi
        lea bx, [si + LC_PSI]
        ; fall through

; LC_LEFT: DI's label, then "left/most" of the two words at CS:BX, as near the panel's edges as LC_EDGE says.
lc_left:
        push di
        push bx
        mov ax, [cs:bx]
        mov bx, lc_line
        call lc_number
        mov byte [cs:bx], '/'
        inc bx
        pop di
        mov ax, [cs:di + 2]
        call lc_number
        mov di, lc_line
        mov cx, [cs:lc_edge]
        call lc_put_right
        pop di
        mov cx, 504
        sub cx, [cs:lc_edge]
        jmp lc_put
lc_ret: ret

; LC_WHO: the sex and race on a line, or two if they don't fit, then a line a class: entry SI. The
; lines in the middle of the panel.
lc_who:
        mov word [cs:lc_ink], LC_YELLOW
        mov di, lc_sexes
        mov al, [cs:si + LC_SEX]
        call lc_name
        mov bx, lc_line
        call lc_copy
        mov byte [cs:bx], ' '
        inc bx
        mov di, lc_races
        mov al, [cs:si + LC_RACE]
        call lc_name
        push di                         ; (the race)
        call lc_copy
        mov di, lc_line
        call lc_wide
        xor cx, cx
        cmp ax, LC_WHO_WIDE
        seta cl
        push cx
        inc cx
        xor bx, bx
.count: cmp byte [cs:si + bx + LC_CLASS], 1     ; (CF set: none there)
        cmc
        adc cx, 0
        inc bx
        cmp bx, 3
        jb .count
        mov ax, 8                       ; (8 rows a line, 7 for five lines)
        cmp cx, 5
        jb .step
        dec ax
.step:  mov [cs:lc_step], ax
        imul cx, ax
        shr cx, 1
        neg cx
        add cx, 58
        mov [cs:lc_y], cx
        pop cx
        jcxz .one
        mov di, lc_sexes
        mov al, [cs:si + LC_SEX]
        call lc_name
        call lc_middle
        pop di
        push di
.one:   call lc_middle
        pop di
        xor bx, bx
.class: movzx di, byte [cs:si + bx + LC_CLASS]
        dec di
        cmp di, 17
        jae .next
        mov al, [cs:di + lc_group]
        mov di, lc_classes
        call lc_name
        push bx
        push word [cs:si + bx + LC_LEVEL]
        mov bx, lc_line
        call lc_copy
        mov byte [cs:bx], ' '
        inc bx
        pop ax
        mov ah, 0
        call lc_number
        mov di, lc_line
        call lc_wide
        cmp ax, LC_WHO_WIDE
        jbe .fits
        call lc_close                   ; ("Preserver 15")
        jmp .put
.fits:  call lc_middle
.put:   pop bx
.next:  inc bx
        cmp bx, 3
        jb .class
        ret

; LC_CLOSE: LC_LINE, a class and a level too wide for the panel, with the two nearer each other.
lc_close:
        mov bx, lc_line
.space: inc bx
        cmp byte [cs:bx], ' '
        jne .space
        mov byte [cs:bx], 0
        push word [cs:lc_y]
        mov cx, LC_WHO_X - LC_WHO_WIDE / 2 - 1
        call lc_put
        lea di, [bx + 1]
        mov cx, LC_WHO_X + LC_WHO_WIDE / 2 + 2
        call lc_put_right
        pop word [cs:lc_y]
        jmp lc_next

; LC_MIDDLE: CS:DI put in the middle of the panel saying who it is, and on to the next line.
lc_middle:
        call lc_wide
        shr ax, 1
        mov cx, LC_WHO_X
        sub cx, ax
        call lc_put
lc_next:
        mov ax, [cs:lc_step]
        add [cs:lc_y], ax
        ret

; LC_NAME: DI on from the names there to the AL-th (from 1). LC_COPY: CS:DI copied to CS:BX, BX its end.
lc_name:
        dec al
        jle .ret
.next:  inc di
        cmp byte [cs:di - 1], 0
        jne .next
        jmp lc_name
.ret:   ret
lc_copy:
        mov al, [cs:di]
        mov [cs:bx], al
        inc di
        inc bx
        or al, al
        jnz lc_copy
        dec bx
        ret

; LC_NUMBER: AX in figures at CS:BX, a 0 after them, BX there.
lc_number:
        push cx
        push dx
        or ax, ax
        jns .sign
        xor ax, ax
.sign:  xor cx, cx
.digit: xor dx, dx
        push cx
        mov cx, 10
        div cx
        pop cx
        push dx
        inc cx
        or ax, ax
        jnz .digit
.out:   pop dx
        add dl, '0'
        mov [cs:bx], dl
        inc bx
        loop .out
        mov byte [cs:bx], 0
        pop dx
        pop cx
        ret

; LC_WIDE: AX how wide CS:DI is.
lc_wide:
        push bx
        push di
        xor ax, ax
.next:  movzx bx, byte [cs:di]
        inc di
        sub bx, ' '
        jb .out
        add al, [cs:bx + lc_widths]
        jmp .next
.out:   pop di
        pop bx
        ret

; LC_PUT: CS:DI at x CX, row LC_Y, in LC_INK, by the game's text routine; LC_PUT_RIGHT: ending at x CX.
lc_put_right:
        call lc_wide
        sub cx, ax
lc_put:
        push es
        pusha
        push cs
        push di
        push word [LC_SHADOW]           ; (the colours, as the game's own lines have them)
        push word 0x14
        push word [cs:lc_ink]
        push dword 0x00FE00FF
        push word 0
        push ds
        push word LC_FORMAT
        mov ax, [cs:lc_y]
        sub ax, LC_TOP
        push ax
        push cx
        mov ax, ds
        add ax, LC_DATA_SEG - LC_DGROUP
        mov es, ax
        push dword [es:4]
        LC_AIM LC_TEXT_SEG, LC_TEXT_OFF
        call far [cs:lc_to]
        add sp, 0x1C
        popa
        pop es
        ret

; LC_PICTURE: picture AX in the middle of BX, DX, by the game's routine for its full-length ones.
lc_picture:
        push es
        pusha
        push word 0
        push dx
        push bx
        push ax
        LC_AIM LC_PICTURE_SEG, LC_PICTURE_OFF
        call far [cs:lc_to]
        add sp, 8
        popa
        pop es
        ret

; LC_AIM: LC_TO the routine whose segment (less the game's DS) and offset are the two words on the stack.
lc_aim:
        push bp
        mov bp, sp
        push ax
        mov ax, ds
        add ax, [bp + 6]
        mov [cs:lc_to + 2], ax
        mov ax, [bp + 4]
        mov [cs:lc_to], ax
        pop ax
        pop bp
        ret 4
%endmacro

; ---- SHAPESHIFT: the druid's button and its way back (dsloader/shapeshift.py) ----
; The Loader makes a druid the beast by writing the beast's numbers over the druid's, in the game's own records, and
; keeps what stood there in the druid's row of SHAPE_ROWS, as pieces to be put back. The helper puts them back, so
; the druid is itself again whatever becomes of the Loader: as the fight ends (SHAPE_TICK, before anything is saved)
; and as the druid falls (SHAPE_FALL, before its body is drawn).
; A row: +0 the button (0 none, SHAPE_BUTTON, SHAPE_BUTTON + 1 to change back), +1 its name, NUL-ended, +28 the form,
; +29 how many pieces, +30 the druid's picture's address (far) and the beast's picture there (another there: a game was
; loaded, and nothing is put back), +36 the pieces: an address (far), a length, the bytes.
SHAPE_BUTTON equ 6                      ; (PP_PUT's kinds: ICON 3053 and 3054)
SHAPE_BY     equ 0xFD00                 ; (USE_ITEM for the button's click, the member its low byte: SL's)
SHAPE_TURN   equ 2                      ; (the Loader's answer: changed, and the turn is over)
SHAPE_AGAIN  equ 3                      ; (... : end the member's spell weapons (SHAPE_BLADES), then ask again; nothing done yet)
SHAPE_COUNT  equ 29
SHAPE_CHECK  equ 30
SHAPE_PIECES equ 36
SHAPE_OWN    equ 77                     ; (in the pieces: the druid's own STR and DEX, its sheet's; the creature's piece
SHAPE_SCORES equ 79                     ;  is the next: Shape._written's order)
SHAPE_SCORE  equ 12                     ; (a beast's STR and DEX)
SHAPE_ROW    equ 148                    ; (the longest a beast's takes is 143, and four bytes at its end are the Loader's)
SHAPE_ANIMATIONS equ 8610               ; (the first of the pictures that show a change, and how many: dsloader/shapeanim.py's OWN)
SHAPE_ANIMATED   equ 80
SHAPE_PLAY_MOST  equ 4                  ; (the clock's seconds may change this often: 3 to 4 seconds)

; SHAPE_PLAY: member DI's change shown before anything else goes on, as the game shows a blow: its frames drawn while the
; member's figure has a picture of the change, until the Loader has given it its next one and the game has loaded that. The
; turn over at once, the view was on the next in turn, and in a wide one the druid was not drawn at all. SHAPE_FRAME is the
; game's own "so many frames" (Shattered Lands' 8256Bh). Arguments: thing 0's record, their size, its slot and its picture.
; DS the game's; registers changed.
%macro SHARED_shape_play 4
shape_play:
        imul di, di, %2
        call rtc_begin
.next:  call rtc_waited
        cmp byte [cs:w_flips], SHAPE_PLAY_MOST
        jae .over
        mov ax, [di + %1 + %4]
        sub ax, SHAPE_ANIMATIONS
        cmp ax, SHAPE_ANIMATED
        jb .frame
        cmp word [di + %1 + %3], byte -1
        jne .over
.frame: push di
        push word 1
        shape_frame
        pop ax
        pop di
        jmp .next
.over:  ret
%endmacro

; The two helpers' own ways between their two parts: SHAPE_TAIL X, from the segment, runs X (SHAPE_ENTRY's) in the tail;
; there GS is the segment (SHAPE_LIVE and SHAPE_WHO), CS the tail (the rows), DS the game's.

; The tail's. Arguments: the DS places of the USE screen's and the quick bar's YOU WERE HIT and of INACTIVE CHARACTER, of
; thing 0's animation script (the slot it is loaded in, or less its number until it is), how far apart things are, and of
; slot 0's count of the things using it (9 bytes apart), and of thing 0 (its flags).
%macro SHARED_shape_tail 7
shape_all:                              ; every changed druid itself again
        push ax
        xor ax, ax
.each:  call shape_undo
        inc ax
        cmp ax, 4
        jb .each
        pop ax
        ret
shape_undo_who:                         ; party member SHAPE_WHO
        push ax
        mov ax, [gs:shape_who]
        call shape_undo
        pop ax
        ret
shape_undo:                             ; member AX (0-3) itself again, if it is changed; all registers kept
        pushad
        push es
        push ds
        mov cx, ax
        mov dx, 1
        shl dx, cl
        test [gs:shape_live], dx
        jz .out
        not dx
        and [gs:shape_live], dx
        imul si, ax, SHAPE_ROW
        add si, shape_rows
        mov byte [cs:si], 0             ; (its button the Loader's to set again)
        les di, [cs:si + SHAPE_CHECK]
        mov dx, [cs:si + SHAPE_CHECK + 4]
        cmp [es:di], dx
        jne .out
        imul bx, ax, %5
        or byte [bx + %7], 1            ; (its script to be run: the game skips a figure at rest)
                                        ; (the beast's script let go of, as the game does: 24EF7h, the sequel's 28B38h; the
        mov bx, [bx + %4]               ;  druid's own is held all the while)
        cmp bx, 0
        jle .held
        imul bx, bx, 9
        cmp byte [bx + %6], 0
        je .held
        dec byte [bx + %6]
.held:  push cs
        pop ds
        les di, [si + SHAPE_SCORES]     ; (the druid's own STR and DEX, and what its spells give it now: the game has
        xor bx, bx                      ;  worked the beast's out again as each started or ended, #1672)
.score: mov al, [es:bx + di]
        sub al, SHAPE_SCORE
        add al, [bx + si + SHAPE_OWN]
        cmp al, 1
        jge .least
        mov al, 1
.least: cmp al, 25
        jle .most
        mov al, 25
.most:  mov [bx + si + SHAPE_SCORES + 6], al
        inc bx
        cmp bx, 2
        jb .score
        movzx dx, byte [si + SHAPE_COUNT]
        add si, SHAPE_PIECES
        cld
.piece: dec dx
        js .out
        les di, [si]
        mov cx, [si + 4]
        add si, 6
        rep movsb
        jmp .piece
.out:   pop ds
        pop es
        popad
        ret
shape_words_set:                        ; the refusals' words the beast's if SHAPE_WHO is one, else the game's
        pusha
        push es
        push ds
        push ds
        pop es
        push cs
        pop ds
        mov ax, [gs:shape_who]
        mov bx, shape_words
        cld
.each:  mov di, [bx]
        lea si, [bx + 3]
        movzx cx, byte [bx + 2]
        add bx, cx
        add bx, 3
        cmp ax, 4
        jae .words
        bt word [gs:shape_live], ax
        jnc .words
        mov si, shape_cant
        mov cx, SHAPE_CANT
.words: rep movsb
        cmp bx, shape_words_end
        jb .each
        pop ds
        pop es
        popa
        ret
shape_words:                            ; (where, how long, the words)
        dw %1
        db 13, "YOU WERE HIT", 0
        dw %2
        db 13, "YOU WERE HIT", 0
        dw %3
        db 19, "INACTIVE CHARACTER", 0
shape_words_end:
shape_cant db "BEASTS CAN'T", 0
SHAPE_CANT equ $ - shape_cant
shape_mark db 'SHAPE'                   ; (the Loader changes nobody without this mark)
%endmacro

; The segment's. Arguments: the segment (from DS) and offset of the member on show, the word of whose turn it is, the
; offset of a member's "hit this round" and of a sheet's word that is 0 for the dead, and the code testing an item's power.
; PP_TURN: PP_CLICK's second place, a few instructions on in the same handler: "cmp word es:[19h],0" (6 bytes), whether a fight
; is on, where letting go of Turn Undead ends the turn. Shapeshift's button ends it itself, and only for a change that takes
; the turn, so for a button of ours the answer is no. The place is known by the INT's third NOP (the first has two). %1 the flags.
%macro SHARED_pp_turn 1
        push bp
        mov bp, sp                      ; [BP+2] the way back, [BP+6] the INT's flags
        push ds
        push bx
        lds bx, [bp + 2]
        cmp byte [bx + 2], 0x90
        pop bx
        pop ds
        jne .click
        push ax
        cmp byte [cs:pp_arming], 0
        je .fight
        xor ax, ax
        jmp .answer
.fight: cmp word [es:0x19], 0
.answer: pushf
        pop ax
        and ax, %1
        and word [bp + 6], ~%1
        or [bp + 6], ax
        pop ax
        pop bp
        iret
.click: pop bp
%endmacro

%macro SHARED_shape_sites 5
; SHAPE_ROW_SHOWN: ES:BX the row of the party member on show, if it is its turn; CF set if not. AX lost.
shape_row_shown:
        call shape_shown
        mov bx, ax
        cmp bx, 4
        jae .no
        cmp bx, [%3]
        jne .no
        imul bx, bx, SHAPE_ROW
        add bx, shape_rows
        mov es, [cs:tail_seg]
        clc
        ret
.no:    stc
        ret

; SHAPE_SHOWN: AX the member on show, CF set if it is a beast; ES lost. SHAPE_IS: CF set if party member (or its thing) AX
; is a beast now; all registers kept.
shape_shown:
        mov ax, ds
        add ax, %1
        mov es, ax
        movzx ax, byte [es:%2]
shape_is:
        cmp ax, 4
        jae .no
        bt word [cs:shape_live], ax
        ret
.no:    clc
        ret

; SHAPE_HIT: "cmp byte es:[bx+%4],0" (6 bytes; not 0: member BX was hit this round) where the USE screen and the quick
; bar would cast a spell or a power in a fight, refused with YOU WERE HIT: a beast is refused too, in BEASTS CAN'T's words.
; SHAPE_ITEM: the test of an item's power (0: NOTHING HAPPENS) as the member on show uses it: a beast's has none.
; SHAPE_PUT: "cmp word es:[bx+%5],0" (5 bytes; 0: INACTIVE CHARACTER) where an item in hand is put anywhere on the
; inventory of the member on show: a beast takes none, so its lists stay as SHAPE_UNDO is to leave them.
shape_hit:
        pushad
        push es
        mov di, sp
        mov ax, bx
        call shape_say
        jc .beast
        cmp byte [es:bx + %4], 0
        jmp ns_flags_iret
.beast: or di, di
        jmp ns_flags_iret
shape_put:
        pushad
        push es
        mov di, sp
        push es
        call shape_shown
        pop es
        call shape_say
        jc shape_none
        cmp word [es:bx + %5], 0
        jmp ns_flags_iret
shape_none:
        cmp ax, ax
        jmp ns_flags_iret
shape_say:                              ; SHAPE_IS, and the refusals' words set
        mov [cs:shape_who], ax
        shape_tail shape_words_far
        jmp shape_is
shape_who dw 0

; SHAPE_KREEN: the test that the one who hit is a thri-kreen, whose bite paralyses: not as a beast. ZF set if it is.
shape_kreen_of:                         ; combatant AX the one who hit, its race in DL
        call shape_is
        jnc .race
        mov dl, 0
.race:  cmp dl, 8
        jmp ns_flags_iret

; SHAPE_BLAST: "mov cx,ax / xor dx,dx" (4 bytes; AX how many things the target [BP+6] carries) as Detonate looks for one
; to break: a beast's gear went into the shape with it, its pack too, so there is none.
shape_blast:
        push ax
        mov ax, [bp + 6]
        call shape_is
        pop ax
        mov cx, ax
        mov dx, 0
        jnc .ret
        mov cx, dx
.ret:   iret

; SHAPE_DISARM: each spell weapon of member [SHAPE_WHO] ended, by the game's own routine, which takes the weapon off the
; member's list: a beast's list is empty, and the weapon would stay for good. DS the game's; AX-DX and SI lost.
shape_disarm:
        mov si, shape_blades
.each:  movzx ax, byte [cs:si]
        or ax, ax
        jz .ret
        inc si
        push si
        push ax
        push word [cs:shape_who]
        shape_end_effect
        add sp, 4
        pop si
        jmp .each
.ret:   ret

; SHAPE_OVER: "mov si,270Fh" (3 bytes) as a fight ends, before its effects end, its fallen rise and its experience is given:
; every druid itself again. SHAPE_TICK, from the map's main loop: the same with no fight on, for a game loaded in one; and
; for each member changed or itself again since the last pass (SHAPE_SEEN), the scores worked out by the game's own routine, as
; when an effect ends: what it wears gives STR or DEX to the druid and nothing to the beast (SHAPE_SCORES_OF: member CX's).
; SHAPE_FALL: from DEAD_LISTED, creature SI. All registers kept.
shape_over:
        shape_tail shape_all_far
        mov si, 0x270F
        iret
shape_tick:
        cmp word [cs:shape_live], 0
        je .seen
        call pp_fighting
        jne .seen
        shape_tail shape_all_far
.seen:  pushad
.next:  mov ax, [cs:shape_live]
        xor ax, [cs:shape_seen]
        jz .done
        bsf cx, ax
        btc [cs:shape_seen], cx
        push es
        shape_scores_of
        pop es
        jmp .next
.done:  popad
        ret
shape_seen dw 0
shape_fall:
        mov [cs:shape_who], si
        cmp si, 4
        jae .ret
        shape_tail shape_undo_far
.ret:   ret
%endmacro

; STAND_STILL: the map's main loop held while a page of the Loader's lies over the game (each helper's own comment says when)
%macro SHARED_stand_still 0
stand_still:
        les bx, [CLOCK_AT]
        push dword [es:bx]
        xor ax, ax
        mov es, ax
.wait:  cmp word [gs:save_req], 0
        jne .on
        mov ax, [es:0x46C]              ; (the BIOS timer)
        sub ax, [gs:loader_beat]
        cmp ax, LOADER_FRESH
        jb .wait
.on:    les bx, [CLOCK_AT]              ; (the game's clock, which its timer moves, is put back)
        pop dword [es:bx]
        ret
%endmacro

; CONJURE_GATE (the cast routine's start, TAIL_CALL; BP the routine's: [BP+6] the caster, [BP+8] the target, [BP+0Ah]
; the spell): CF set if the cast is refused. The spells that put a weapon in a hand (CONJURED: Shillelagh, Flame Blade and
; their like) looked for the free hand last, when the slot was spent and the combat log had said how long the weapon lasts:
; "Failed, weapon in hand", and the slot gone (both games' own fault). Here a member's cast on a member looks first
; (CONJURE_HANDS, each helper's: CF if the hand the spell wants is full; its registers lost) and gives the same message;
; the spell is then made one past the last, which the routine passes over, and the pick is marked (CONJURE_NO, in its
; member's byte) for the spender the caster's screen calls next (MS_SPEND: CONJURE_KEEP makes its spending a cancel):
; nothing spent, nothing logged. A member the computer plays casts as the game has it (it would try again and again).
; The routine is overlay code and the message another overlay's: its way back, in the INT's frame under the two registers
; the routine has pushed, is put in a frame the overlay manager can fix up. The party's creatures are 0-3, as its combatants. DS the game's; all registers kept.
; %1 DS: the message, %2 the message box's stub segment less DS's (its 2Ah), %3 DS: the creatures' pointer, %4 a
; creature's size, %5 its flags' byte.
CONJURE_NO equ 14
%macro CONJURE_KEEP 0
        btr word [MS_PICK + 2], CONJURE_NO
        jnc %%spent
        and word [bp + 6], 0
%%spent:
%endmacro
%macro SHARED_conjure_gate 5
conjure_gate:
        pusha
        push es
        mov al, [bp + 0x0A]             ; (no spell is one of theirs + 256)
        mov di, conjured
        mov cx, CONJURED
        push cs
        pop es
        cld
        repne scasb
        jne .cast
        imul bx, [bp + 6], %4
        les di, [%3]
        test byte [es:bx + di + %5], BY_COMPUTER
        jnz .cast
        mov ax, [bp + 6]
        mov bx, [bp + 8]
        or ax, bx
        cmp ax, 4
        jae .cast
        call conjure_hands
        jnc .cast
        push dword [bp - 0x0A]          ; (the INT's way back, CS:IP)
        push bp
        mov bp, sp
        sti
        push ds
        push word %1
        mov ax, ds
        add ax, %2
        mov [cs:conjure_say + 2], ax
        call far [cs:conjure_say]
        leave                           ; (the message's words too)
        pop dword [bp - 0x0A]           ; (as the overlay manager has left it)
        or byte [bp + 0x0B], 0x7F
        bts word [MS_PICK + 2], CONJURE_NO
        stc
        jmp short .out
.cast:  clc
.out:   pop es
        popa
        ret
conjure_say dw 0x2A, 0
%endmacro

; KILL_SHARE: (the kill's award, by the sites the two games share with an effect's end; the user's choice, 2026-12-29) a
; foe's XP goes to every living member, as the Dungeon Master's Guide has it: the confused, the charmed and those Out Cold
; too, and a dead (or petrified) one's part to the others. The game divided it by the members there, dead or alive, and its
; award (KILL_LIVING in both DSUN.EXE) passed over whoever wasn't up and on the party's side: that part was lost.
; ES:SI the foe's sheet, DS the game's, BP the kill routine's frame: AX a member's part, SI the last turn of the award's loop, whose member is SI & 3.
; An award is a signed word, so a part past 7FFFh is paid in several rounds. %1 the fighters' segment less DS's, %2 their
; start, %3 the creatures' pointer, %4 one's size, %5 its status's place.
KILL_DEAD equ 5                         ; (a creature's status from Dead on: neither Stunned, Out Cold nor Dying)
%macro SHARED_kill_share 5
        push es
        push edx
        push ecx
        push bx
        push di
        mov eax, [es:si + 4]
        cmp word [bp + 6], 4            ; (the killed one's number: a member charmed to the foes' side pays nothing,
        jae %%foe                       ;  and its sheet's +4 holds its species enemy)
        xor eax, eax
%%foe:  push eax
        xor ecx, ecx
        xor di, di
        mov dx, ds
        add dx, %1
%%member:
        mov es, dx
        cmp byte [es:di + %2], 2        ; (a creature there)
        jne %%next
        imul bx, [es:di + %2 + 1], %4
        mov es, [%3 + 2]
        add bx, [%3]
        cmp byte [es:bx + %5], KILL_DEAD
        jae %%next
        inc cx
%%next:  add di, 3
        cmp di, 4 * 3
        jb %%member
        pop eax
        cmp cx, 1                       ; (nobody alive: nobody takes it)
        adc cx, 0
        xor edx, edx
        div ecx
        mov ecx, eax
        shr ecx, 15
        inc cx                          ; (the rounds)
        xor edx, edx
        div ecx
        mov si, cx
        shl si, 2
        dec si
        pop di
        pop bx
        pop ecx
        pop edx
        pop es
%endmacro

; AID_ENDS: (the same sites, as an effect with no case of its own ends) Aid's hit points above the most go when the spell
; ends (Player's Handbook; the user's choice, 2026-12-29): the game left them until a rest. SI the one it was on, BP the
; frame of the game's end routine, called while the effect's record is still there. The record that ends is the one with
; the handle its caller was given ([BP]'s +8), else, for one taken off by its number, the first. What another Extra Hit
; Points (Vampiric Touch's, a second Aid's) gave stays until its own end. All kept. %1 the effects' segment less DS's, %2
; their start, %3 their count, %4 Extra Hit Points' number, %5 Aid's, %6 the fighters' segment less DS's, %7 their start,
; %8 the creatures' pointer, %9 one's size, %10 the sheets' pointer, %11 one's size, %12 the word that counts them (CS:), %13 Life Draining's
; number: the hit points it gave last an hour (The Complete Psionics Handbook, p. 52; 2026-12-30).
%macro SHARED_aid_ends 13
        cmp word [bp + 8], %4
        jne %%out
        pushad
        push es
        mov di, [bp]
        mov dl, [ss:di + 8]             ; (the handle)
        mov ax, ds
        add ax, %1
        mov es, ax
        mov bx, %2
        mov cx, [%3]
        cmp cx, 400
        ja %%kept
        xor ax, ax                      ; (what they gave, all together)
        xor di, di                      ; (the one that ends)
        jcxz %%kept
%%find:  cmp [es:bx], si
        jne %%next
        cmp byte [es:bx + 6], %4
        jne %%next
        add al, [es:bx + 9]
        adc ah, 0
        or di, di
        jz %%this
        cmp [es:bx + 7], dl
        jne %%next
%%this:  mov di, bx
%%next:  add bx, 10
        loop %%find
        or di, di
        jz %%kept
        cmp word [es:di + 4], %5
        je %%goes
        cmp word [es:di + 4], %13
        jne %%kept
%%goes: sub al, [es:di + 9]
        sbb ah, 0
        mov dx, ds
        add dx, %6
        mov es, dx
        imul bx, si, 3
        cmp byte [es:bx + %7], 2
        jne %%kept
        imul di, [es:bx + %7 + 1], %9
        les bx, [%8]
        add di, bx
        imul bx, [es:di + 4], %11
        push es
        mov es, [%10 + 2]
        add bx, [%10]
        add ax, [es:bx + 8]             ; (the most, and what stays)
        pop es
        cmp [es:di], ax
        jle %%kept
        mov [es:di], ax
        inc word [cs:%12]
%%kept:  pop es
        popad
%%out:
%endmacro

; FLESH ARMOR by the power check (Daaki's choices, 2026-12-30 and, for psionicists too, 2027-01-01): the games make the AC
; 10 less the psionicist level, none at all without one; the Complete Psionics Handbook (p. 60) has the power check's d20 choose it.
; %1 the effects' segment below DS, %2 their offset in it, %3 their count (DS), %4 the effect, %5 the first psionic
; power's spell number. The tail's, near; BP and the registers the game's. The strength kept is 10 less the AC, 1 to 8,
; in the effect record's amount (+9, the game's 0 for this effect), which the games' saves keep.
; - FLESH_ROLL: "mov al,[bp-1]" where a power check has worked (DI the power, [BP-1] the d20, [BP-2] the score): the
;   strength of 1, 2, 3-4, 5-6, 7-8, 9-10 and 11 or more is 1 to 7, and 1 more for the score rolled exactly.
; - FLESH_KEEP: "mov ax,di / add ax,first power" where a kept-up power (DI) of member SI is put on again for its next
;   round: the game takes the old record out first, so its strength is read here for the new one.
; - FLESH_LEVEL: "mov dx,ax / mov ax,10" in the AC routine, AX the psionicist level of creature [BP+6]'s Flesh Armor: the
;   strength kept instead, and the level only where the record has none (put on before the mod kept it). DX it, AX 10.
FLESH_POWER equ 16                      ; (Flesh Armor among the powers, both games)
FLESH_TABLE equ 7                       ; (the table's best: plate mail, AC 3)
%macro SHARED_foe_ways 3
; FOE_WAY_T: whoever is told to strike a foe further off walks to the free square beside it that is nearest in a straight line
; (Shattered Lands 22339h, the sequel 25EE2h), whether or not there is a way to it: with that one shut in, the walk came to nothing
; (NO PATH FROM HERE) though another square was open (#1946). The Loader lists the shut-in ones (foeways.py), and here they are as
; good as out of reach. The list is in CLICK_NEAR (%3, in ES), which holds nothing else in a fight, past its count (0 then): whose
; turn it is, then a foe, a column and a row each, four bytes, to a foe of FFFFh; zeros till the Loader writes it, member 0's turn
; and no foe (a fight froze on them for good with no Loader, or a late one). In: AX how far the square (%1 its column, %2 its
; row) is from the walker, [bp+6] the foe, [bp+0Ch] the walker, as map things. Out: AX the same, or FOE_WAY_NONE. All else kept.
FOE_WAY_NONE  equ 0x7FFF
foe_way_t:
        push bx
        mov bx, [es:%3 + 2]
        cmp [bp + 0x0C], bx
        jne %%kept
        push cx
        push dx
        mov dx, %1
        mov cx, %2
        mov dh, cl
        mov cx, [bp + 6]
        mov bx, %3 + 4
%%each: cmp word [es:bx], 0             ; (FFFFh, or 0: no foe has member 0's number)
        jle %%done
        cmp [es:bx], cx
        jne %%next
        cmp [es:bx + 2], dx
        je %%shut
%%next: add bx, 4
        jmp %%each
%%shut: mov ax, FOE_WAY_NONE
%%done: pop dx
        pop cx
%%kept: pop bx
        ret
%endmacro

%macro SHARED_flesh_armor 5
flesh_next db 0                         ; (the strength for the next Flesh Armor put on)
flesh_roll_t:
        mov al, [bp - 1]
        cmp di, FLESH_POWER
        jne %%rolled
        push ax
        cmp al, 1
        je %%exact
        add al, 3
        shr al, 1
        cmp al, FLESH_TABLE
        jbe %%exact
        mov al, FLESH_TABLE
%%exact:
        mov ah, [bp - 1]
        cmp ah, [bp - 2]
        jne %%put
        inc al
%%put:  mov [cs:flesh_next], al
        pop ax
%%rolled:
        jmp prof_manip_t                ; (PSIONICISTS' PROFICIENCIES)
flesh_keep_t:
        cmp di, FLESH_POWER
        jne %%kept
        mov ax, si
        call flesh_strength
        mov [cs:flesh_next], al
%%kept: mov ax, di
        add ax, %5
        ret
flesh_level_t:
        xchg ax, dx
        mov ax, [bp + 6]
        call flesh_strength
        or ax, ax
        jz %%level
        xchg ax, dx
%%level:
        mov ax, 10
        ret
flesh_strength:                         ; (AX the strength of thing AX's Flesh Armor, 0 without one)
        push bx
        push cx
        push es
        mov bx, ds
        sub bx, %1
        mov es, bx
        mov bx, %2
        mov cx, [%3]
        jcxz %%none
%%each: cmp [es:bx], ax
        jne %%next
        cmp byte [es:bx + 6], %4
        jne %%next
        movzx ax, byte [es:bx + 9]
        cmp al, FLESH_TABLE + 1         ; (nothing the mod put there)
        jbe %%found
%%none: xor ax, ax
        jmp %%found
%%next: add bx, 10
        loop %%each
        jmp %%none
%%found:
        pop es
        pop cx
        pop bx
        ret
%endmacro

; PROFICIENCIES THAT CLASSES LEARN (proficiencies.py; Daaki's, 2026-12-31): the Loader rolls every check ahead, before a
; fight, and leaves what a success does in PROF_NEXT, a row for each party member, all zeros where nothing works; a fight's
; first round makes them PROF_ROWS, which the helpers read (so it has them however late a pass of the Loader's comes, an
; arena's next wave too), and the Loader empties PROF_ROWS once the fight is over. A byte of rounds has bit 0 for a fight's
; first round, bit 7 for its eighth.
PROF_ROW     equ 16
PR_DOUBLE    equ 0              ; the rounds of double damage (Identify Weakness, Exploit Weakness) ...
PR_ACT       equ 1              ; ... of Arena Acting ...
PR_ALERT     equ 2              ; ... and of Alertness
PR_BONUS     equ 3              ; to hit and to damage, the whole fight (Tactics)
PR_HUNT      equ 4              ; to damage against the member's species enemy (Hunting) ...
PR_OTHERS    equ 5              ;   ... and against every other foe (Seasoned Hunter)
PR_DRAW_HIT  equ 6              ; an arrow's whose check is made (PROF_DRAWS), to hit and ...
PR_DRAW_DAM  equ 7              ;   ... to damage (Strong Draw: what STR adds in melee)
PR_AC        equ 8              ; AC that much better (Armor Skill)
PR_TUMBLE    equ 9              ; bit N: the check for the fight's round N + 1 (and every eighth after) made (Tumbling)
PR_STAB      equ 10             ; a Stalker's backstab: the dice times this, 0 none
PR_FLAGS     equ 11
PF_MORE      equ 1              ; one more attack a round with a weapon spec's weapon (Relentless Attack)
PF_OFF_HAND  equ 2              ; the off hand 3/2 with a chosen weapon (Off-hand Expertise)
PF_BLIND     equ 4              ; half the dark's penalty (Blind-fighting)
PF_TUMBLER   equ 8              ; able to tumble now (a thief in light armor, on their feet)
PF_CLOSE     equ 32             ; CLOSE_HIT better with a weapon of CLOSE_KINDS, the whole fight (Close-quarter Fighting)
PF_JUGGLER   equ 64             ; able to catch now (Juggling; as PF_TUMBLER)
PF_DAGGERS   equ 128            ; Close-quarter Fighting with daggers only (a Ghetto Fighter's)
WEAK_TO_HIT  equ 4              ; (worse to hit in a round of double damage)
ACT_BONUS    equ 3
ALERT_BONUS  equ 2
TUMBLE_AC    equ 4
CLOSE_HIT    equ 2
CLOSE_KINDS  equ 1 | 1 << 2 | 1 << 3 | 1 << 4 | 1 << 5 | 1 << 8 | 1 << 9 | 1 << 11 | 1 << 12 | 1 << 19 | 1 << 21
                                ; (KIND_OF_TYPE's, 0 for no weapon: what stabs or clubs and never cuts; the Loader's CLOSE_KINDS)
CATCH_KINDS  equ 1 << 3 | 1 << 13 | 1 << 15 | 1 << 16 | 1 << 22 ; (a thrown dagger, a chatkcha, a sling's and a staff sling's stone, darts: its CATCH_KINDS)
SEEKER_BOW   equ 9              ; (the level from which a Seeker's sphere keeps it from no bow: Strong Draw's)
TAUNT_HIT    equ 2              ; (an enraged foe: this much worse to hit; its AC and its damage 1 worse and better)
%macro SHARED_prof_table 0
           db 'PROFS'
prof_next  times 4 * PROF_ROW db 0      ; (the Loader's: the next fight's)
prof_rows  times 4 * PROF_ROW db 0      ; (this fight's; the Loader empties them after it)
prof_fights db 0                ; (fights begun, counted, for the Loader)
prof_taunt times 4 dw 0xFFFF    ; (the Loader's: the foe each gladiator enraged, a combatant; emptied as a fight starts)
prof_tried times 4 db 0         ; (each member's tumbles, counted, for the dice log ...
prof_by    times 4 dw 0         ;   ... who attacked at the last, a combatant ...
prof_at    times 4 db 0         ;   ... and the round it was in)
prof_round db 0                 ; (the fight's round, from 1)
prof_seen  times 4 db 0         ; (the round each member was last attacked in melee)
prof_bows  db 0                 ; (the Loader's: 1 while a Seeker of SEEKER_BOW may use any bow, the proficiencies on)
prof_draws times 4 db 0         ; (the Loader's: bit N, the Strong Draw check of each member's arrow N, and every eighth after, made)
prof_arrows times 4 db 0        ; (the arrows each has shot with Strong Draw, counted on from fight to fight)
prof_catch times 4 db 0         ; (as PROF_DRAWS and PROF_ARROWS, PROF_AHEAD's; the Loader's: bit N, the Juggling check of each member's catch N, and every eighth after, made)
prof_tosses times 4 db 0        ; (the catches each has tried, counted on from fight to fight ...
prof_caught times 4 db 0        ;   ... and the round of the last)
close_kinds dd CLOSE_KINDS
catch_kinds dd CATCH_KINDS
prof_worse dw 0                 ; (what the swing under way has in its THAC0 by a tumble or Strong Draw ...
prof_harder dw 0                ;   ... and in its damage)
prof_level db 0                 ; (KIT_FORBIDS_ONE's: the level of the kit's class)
prof_skill db 0                 ; (the skill with the weapon of the attack under way: PROF_ATTACKS')
prof_dice  db 0                 ; (the dice Power Manipulation adds to the power that worked last ...
prof_power db 0                 ;   ... and that power)
%endmacro
; THE DOUBLE SPEAR'S EXTRA ATTACK AND TWIRL, THE LOTULIS' PARRY (twoheads.py; The Complete Gladiator's Handbook pp. 35-36;
; Daaki's, 2027-01-01), for the party and its foes alike, the skill PROF_ATTACKS_T's (PROF_SKILL):
; - a lotulis specialist's last attack of a round of two or more goes to a second foe (HEADS_TURN, for SF_SWING);
; - a double spear specialist makes every ordinary attack of the round, then one more at a second foe, when there is one
;   beside it (HEADS_MORE, as the swing loop's count is tested; HEADS_TURN);
; - a double spear's first swing in melee at a foe confuses it, once a fight, unless it is too dull (HD_DULL): -1 to hit and
;   to damage in that round and the next (HD_SEEN; PROF_HIT_T, PROF_DAMAGE_T). Recorded (MN_TWIRL: +6 the foe, a
;   combatant, +8 the wielder and +0Ah the foe, creatures, +0Ch the round);
; - whoever holds a lotulis they are specialized in (HD_PARRY) has AC 1 better against every melee attack.
; A second foe is on the first one's side, standing and Okay, the game's distance 1 from the attacker; the first such.
HEADS_MOST   equ 48             ; (creatures; a fight's are under AOO_CREATURES)
TWIRL_ROUNDS equ 2
MN_TWIRL     equ 20
; %1 the distance routine's offset
%macro SHARED_heads_table 1
           db 'HEADS'
hd_dull    times HEADS_MOST / 8 db 0    ; (the Loader's: a bit for each creature too dull to be confused ...
hd_parry   times HEADS_MOST / 8 db 0    ;   ... and for each that parries with a lotulis)
hd_seen    times HEADS_MOST db 0        ; (the round each creature was confused in this fight, 0 not yet)
hd_base    dw 0                 ; (the ordinary attacks of the round under way ...
hd_hand    dw -1                ;   ... who made them ...
hd_last    dw -1                ;   ... at whom, both creatures ...
hd_side    dw 0                 ;   ... and the foe's side)
hd_distance dw %1, 0            ; (the game's distance routine)
%endmacro
; The routines, in the tail. %1 the attack routine's swing, %2 its first swing, %3 the round's attacks (all below BP); %4 and
; %5 the combatants' table, as SHARED_PROF_FAR's, and %6 how many it has; %7 the distance routine's segment past DS's. The helper's HEADS_SIDE_T: AX combatant AX's side, CF set if it isn't standing and Okay; BX, ES changed.
%macro SHARED_heads_far 7
; HEADS_CREATURE: AX combatant AX's creature, CF set if it is none. Others kept.
heads_creature:
        cmp ax, %6
        jae .none
        push bx
        push es
        imul bx, ax, 3
        mov ax, ds
        add ax, %4
        mov es, ax
        cmp byte [es:bx + %5], 2
        mov ax, [es:bx + %5 + 1]
        pop es
        pop bx
        je .ret                 ; (CF clear)
.none:  stc
.ret:   ret
; HEADS_CONFUSED: CF set when the attack routine's attacker is confused now. All registers kept.
heads_confused:
        push bx
        push si
        mov si, [bp + 0x0E]
        cmp si, HEADS_MOST
        jae .ret                ; (CF clear)
        mov bh, [cs:hd_seen + si]
        or bh, bh
        jz .ret
        mov bl, [cs:prof_round]
        sub bl, bh
        cmp bl, TWIRL_ROUNDS
.ret:   pop si
        pop bx
        ret
; HEADS_KIND: AX the kind (KIND_OF_TYPE's) of the attack's weapon in melee, 0 for none or a missile. BX changed.
heads_kind:
        xor ax, ax
        cmp word [bp + 0x16], 1
        jg heads_kind.ret
        cmp word [bp + 0x12], 9999
        jae heads_kind.ret
; HEADS_TYPE: the same, whatever it is used for, AX 0 on the way in.
heads_type:
        mov bx, [bp + 0x14]
        cmp bx, KIND_TYPES
        jae heads_kind.ret
        mov al, [gs:bx + kind_of_type]
heads_kind.ret:
        ret
; HEADS_MORE_T: the swing loop's test, AX the swings made: the round's attacks one more when the extra one is due. All
; registers kept.
heads_more_t:
        pusha
        push es
        mov dx, ax
        call heads_kind
        cmp al, LOTULIS_KIND + 1
        jne .out
        mov cx, [bp - %3]
        cmp dx, [bp - %2]
        jne .mid
        mov [cs:hd_base], cx
.mid:   cmp dx, cx
        jne .out
        cmp cx, [cs:hd_base]
        jne .out                ; (given already)
        or dx, dx
        jz .out
        cmp byte [cs:prof_skill], SPEC_SPECIAL
        jb .out
        mov ax, [bp + 0x0E]
        cmp ax, [cs:hd_hand]
        jne .out                ; (no ordinary swing of its own before)
        call heads_seek
        jc .out
        inc word [bp - %3]
.out:   pop es
        popa
        ret
; HEADS_TURN_T: a melee swing about to be made: SI the combatant it goes to as a swing at a second foe (TARGET itself, if the
; first foe fell and TARGET is another), MN_FRAME's +0Ah and +0Ch set; CF set for an ordinary one. Every register but GS,
; BP and DS changed.
heads_turn_t:
        call heads_kind
        sub al, LOTULIS_KIND
        cmp al, 1
        ja .no
        mov [gs:mn_frame + 6], ax
        or al, al
        mov cx, [bp - %1]
        mov ax, [TARGET]
        mov [gs:mn_frame + 4], ax
        mov si, ax
        jnz .spear
        or cx, cx
        jz .no
        inc cx
        cmp cx, [bp - %3]
        jne .no                 ; (not the round's last of two or more)
        cmp byte [cs:prof_skill], SPEC_SPECIAL
        jb .no
        call heads_first
        jmp heads_seek
.spear: cmp byte [gs:aoo_one], 0
        jne .no                 ; (an attack of opportunity: one swing)
        cmp cx, [cs:hd_base]
        jae .extra
        call heads_first        ; (an ordinary swing: the first foe remembered)
.no:    stc
        ret
.extra: call heads_creature
        cmp ax, [cs:hd_last]
        clc
        je heads_seek
        ret
; HEADS_FIRST: AX, TARGET, remembered as the first foe of the attacker's round. AX, BX, ES changed.
heads_first:
        push ax
        call heads_creature
        mov [cs:hd_last], ax
        mov ax, [bp + 0x0E]
        mov [cs:hd_hand], ax
        pop ax
        call heads_side_t
        jnc .set
        mov ax, -1              ; (no one's side)
.set:   mov [cs:hd_side], ax
        ret
; HEADS_SEEK: SI the first combatant that can be the round's second foe, CF set if there is none. Changes as HEADS_TURN_T.
heads_seek:
        mov ax, ds
        add ax, %7
        mov [cs:hd_distance + 2], ax
        xor si, si
.each:  cmp si, [bp + 0x18]
        je .next
        mov ax, si
        call heads_creature
        jc .next
        cmp ax, [cs:hd_last]
        je .next
        mov ax, si
        call heads_side_t
        jc .next
        cmp ax, [cs:hd_side]
        jne .next
        push gs
        push si
        push si
        push word [bp + 0x18]
        call far [cs:hd_distance]
        add sp, 4
        pop si
        pop gs
        cmp ax, 1
        je .ret                 ; (CF clear)
.next:  inc si
        cmp si, %6
        jb .each
        stc
.ret:   ret
; HEADS_SWING_T: each swing, its target settled: a lotulis' parry, and a double spear's twirl: CF set when MN_FRAME holds one
; to record. DS the game's; all registers kept.
heads_swing_t:
        pusha
        cmp word [bp + 0x16], 1
        jg .no
        mov ax, [TARGET]
        mov [gs:mn_frame], ax
        call heads_creature
        jc .no
        cmp ax, HEADS_MOST
        jae .no
        mov si, ax
        mov ax, [bp - %1]
        cmp ax, [bp - %2]
        je .parry                       ; (a call's first swing ...
        cmp word [gs:sf_target], -1     ;   ... or one turned on a second foe: an AC not parried yet)
        je .twirl
.parry: bt [cs:hd_parry], si
        jnc .twirl
        dec word [bp + 0x0C]
.twirl: call heads_kind
        cmp al, LOTULIS_KIND + 1
        jne .no
        bt [cs:hd_dull], si
        jc .no
        cmp byte [cs:hd_seen + si], 0
        jne .no                         ; (it has seen it before)
        mov al, [cs:prof_round]
        or al, al
        jz .no                          ; (no fight)
        mov [cs:hd_seen + si], al
        mov [gs:mn_frame + 6], ax
        mov [gs:mn_frame + 4], si
        mov ax, [bp + 0x0E]
        mov [gs:mn_frame + 2], ax
        stc
        jmp .out
.no:    clc
.out:   popa
        ret
%endmacro
; PSIONICISTS' PROFICIENCIES (proficiencies.py; Daaki's, 2026-12-31), the last four bytes of each member's row of PROF_NEXT,
; good in a fight and out of one: what Meditative Focus adds to the scores of the powers of psychokinesis, of
; psychometabolism and of telepathy until the next rest, then the check of Power Manipulation the Loader has rolled ahead:
; the dice it adds, bit 7 set for a failed one, 0 for none ready. The helper takes it (0) as a power that does damage works;
; the Loader then says it and rolls the next one.
PR_FOCUS     equ 12
PR_MANIP     equ 15
PSI_PM_FIRST equ 6              ; (the powers in the games' order: psychokinesis, psychometabolism from here ...
PSI_TP_FIRST equ 20             ;   ... and telepathy from here)
MANIP_COST   equ 5              ; (PSP more)
PSI_DETONATE equ 0              ; (its damage is a spell of its own: %2 of SHARED_prof_manip)
PSI_DAMAGES  equ 1 << PSI_DETONATE | 1 << 2 | 1 << 3 | 1 << 8 | 1 << 22 ; (Project Force, Ballistic Attack, Life Draining,
                                ;   Psychic Crush: all under 32)
; The routines, in the tail. The power check's: SI the user (a combatant), DI the power, [BP+0Ah] what is added to its
; score, [BP-0Ch] the PSP it costs, which its caller takes as it works.
%macro SHARED_prof_focus 0
; PROF_FOCUS_T: a power check begins. All kept.
prof_focus_t:
        mov byte [cs:prof_dice], 0
        cmp si, 4
        jae .ret
        pusha
        imul bx, si, PROF_ROW
        cmp di, PSI_PM_FIRST
        jb .add
        inc bx
        cmp di, PSI_TP_FIRST
        jb .add
        inc bx
.add:   mov al, [cs:prof_next + PR_FOCUS + bx]
        add [bp + 0x0A], al
        popa
.ret:   ret
; PROF_SHIELD_T: DX (member SI's score with a defence mode) with the telepathy's. SI lost, others kept.
prof_shield_t:
        push ax
        shl si, 4               ; (PROF_ROW)
        movzx ax, byte [cs:prof_next + PR_FOCUS + 2 + si]
        add dx, ax
        pop ax
        ret
%endmacro
; ... and Power Manipulation's. %1 the first power's number as a spell, %2 Detonate's blast's, %3 the creatures' pointer, %4 a
; creature's size.
%macro SHARED_prof_manip 4
; PROF_MANIP_T: a power's check worked: Power Manipulation, with the PSP for it. DS the game's; all kept.
prof_manip_t:
        cmp si, 4
        jae .ret
        cmp di, 32
        jae .ret
        pushad
        push es
        mov eax, PSI_DAMAGES
        bt eax, edi             ; (its low five bits)
        jnc .out
        imul bx, si, %4
        les ax, [%3]
        add bx, ax
        mov ax, [bp - 0x0C]
        add ax, MANIP_COST
        cmp [es:bx + 2], ax
        jl .out
        imul bx, si, PROF_ROW
        xor al, al
        xchg al, [cs:prof_next + PR_MANIP + bx]
        cmp al, 0
        jle .out                ; (none ready, or it failed)
        mov [cs:prof_dice], al
        mov ax, di
        mov [cs:prof_power], al
        add word [bp - 0x0C], MANIP_COST
.out:   pop es
        popad
.ret:   ret
; PROF_MORE_T: AX the dice Power Manipulation adds to spell AX's damage; each time for Detonate, whose blast hits whoever is
; near, once for the others. Others kept.
prof_more_t:
        push bx
        movzx bx, byte [cs:prof_power]
        or bx, bx
        jnz .one
        cmp ax, %2
        jne .none
        mov al, [cs:prof_dice]
        jmp .more
.one:   add bx, %1
        cmp ax, bx
        jne .none
        xor al, al
        xchg al, [cs:prof_dice]
.more:  xor ah, ah
        pop bx
        ret
.none:  xor ax, ax
        pop bx
        ret
%endmacro
; The routines, in the tail (their data CS's, the segment's GS). %1 the attack routine's damage bonus, %2 its swing, %3
; its first swing, %4 the one its damage is about to go to (all below BP); %5 and %6 the combatants' table, its segment
; past DS's and its offset; %7 the items' pointer, %8 an item's size, %9 its slot; %10 not 0 in a fight's first round. Each
; is run through the helper's way into its tail.
%macro SHARED_prof_far 10
; PROF_ROUND_T: a round starts. DS the game's; all kept.
prof_round_t:
        pushad
        cmp %10, 0
        je .next
        mov si, 4 * PROF_ROW - 4
.row:   mov eax, [cs:prof_next + si]
        mov [cs:prof_rows + si], eax
        sub si, 4
        jns .row
        inc byte [cs:prof_fights]
        xor eax, eax
        mov [cs:prof_round], al
        mov [cs:prof_seen], eax
        mov [cs:prof_caught], eax
        dec eax
        mov [cs:prof_taunt], eax
        mov [cs:prof_taunt + 4], eax
        inc eax
        mov si, HEADS_MOST - 4
.seen:  mov [cs:hd_seen + si], eax
        sub si, 4
        jns .seen
.next:  cmp byte [cs:prof_round], 255
        je .out
        inc byte [cs:prof_round]
.out:   popad
        ret
; PROF_MEMBER: SI creature SI's row, CF set if it is no party member's (PROF_ATTACKER: the attacker's). PROF_NOW: CF set when the byte of rounds at
; PROF_ROWS + BX + SI has this round's bit. Others kept.
prof_attacker:
        mov si, [bp + 0x0E]
prof_member:
        cmp si, 4
        cmc
        jc .ret
        shl si, 4               ; (PROF_ROW; CF clear)
.ret:   ret
; PROF_TARGET: the target's row in SI, its creature in DI and AX, CF set if it is no party member. PROF_AHEAD: CF set when the
; check rolled ahead for the next thing to come to member SI (their arrow; + PROF_CATCH - PROF_DRAWS, their catch) is made,
; and that one counted; CX changed.
prof_target:
        mov ax, [TARGET]
        call heads_creature
        mov si, ax
        mov di, ax
        jnc prof_member
        ret
prof_ahead:
        movzx cx, byte [cs:prof_arrows + si]
        inc byte [cs:prof_arrows + si]
        and cx, 7
        bt [cs:prof_draws + si], cx
        ret
prof_now:
        push cx
        movzx cx, byte [cs:prof_round]
        dec cx
        cmp cx, 8
        jae .ret                ; (CF clear)
        bt [cs:prof_rows + bx + si], cx
.ret:   pop cx
        ret
; PROF_HIT_T: AX, what the dark adds to hit for the attack routine's attacker (NIGHT_HIT's, before the species enemy's),
; with the proficiencies': half the dark's penalty (the night's rounded the attacker's way; its half of magical darkness,
; which has no night's besides), the rounds' and the fight's, and an enraged foe's at either end of the blow. DS the
; game's; others kept.
prof_hit_t:
        push bx
        push cx
        push si
        call prof_attacker
        jc .taunt
        test byte [cs:prof_rows + PR_FLAGS + si], PF_BLIND
        jz .rounds
        mov bx, [bp + 0x18]     ; (in magical darkness? IN_THE_DARK's)
        cmp bx, 320
        jae .night
        shl bx, 1
        test byte [cs:world_profiles + bx], IN_DARK
        jz .night
        add ax, DARK_BLIND / 2
        jmp .rounds
.night: or ax, ax
        jns .rounds
        inc ax
        sar ax, 1
.rounds:
        mov bx, PR_DOUBLE
        call prof_now
        jnc .act
        sub ax, WEAK_TO_HIT
.act:   mov bx, PR_ACT
        call prof_now
        jnc .fight
        add ax, ACT_BONUS
.fight: movzx cx, byte [cs:prof_rows + PR_BONUS + si]
        add ax, cx
        test byte [cs:prof_rows + PR_FLAGS + si], PF_CLOSE
        jz .taunt
        cmp word [bp + 0x16], 1
        jg .taunt
        xchg ax, cx
        call heads_kind
        xchg ax, cx
        bt [cs:close_kinds], cx ; (CX under 32: this word or the next)
        jnc .taunt
        cmp cl, DAGGER_KIND + 1
        je .close
        cmp byte [cs:prof_rows + PR_FLAGS + si], PF_DAGGERS
        jae .taunt              ; (its top bit)
.close: add ax, CLOSE_HIT
.taunt: mov bx, [bp + 0x18]
        call prof_enraged
        jne .twirl
        sub ax, TAUNT_HIT
.twirl: call heads_confused     ; (by a double spear's twirl)
        sbb ax, 0
.target:
        mov bx, [TARGET]
        call prof_enraged
        jne .out
        inc ax
.out:   pop si
        pop cx
        pop bx
        ret
; PROF_ENRAGED: ZF set when combatant BX (0xFFFF none) is a foe a gladiator has enraged. SI changed.
prof_enraged:
        mov si, 6
        cmp bx, -1              ; (nobody: an empty word of the table)
        je .no
.each:  cmp bx, [cs:prof_taunt + si]
        je .ret
        sub si, 2
        jns .each
        ret                     ; (ZF clear)
.no:    or si, si               ; (ZF clear)
.ret:   ret
; PROF_DAMAGE_T: the attack routine's damage bonus with the proficiencies' and an enraged attacker's 1. DS the game's;
; all registers kept.
prof_damage_t:
        pusha
        call prof_attacker
        jc .taunt
        movzx ax, byte [cs:prof_rows + PR_BONUS + si]
        mov bx, PR_ACT
        call prof_now
        jnc .foe
        add ax, ACT_BONUS
.foe:   mov di, [TARGET]        ; (the member's species enemy? ENEMY_HIT's table)
        mov cx, [bp + 0x0E]
        shr di, 1
        jnc .low
        add cl, 4
.low:   cmp di, ENEMY_MOST / 2
        jae .kind               ; (CF clear: no one's)
        bt word [cs:enemy_bits + di], cx
.kind:  mov bx, PR_HUNT
        jc .hunt
        mov bx, PR_OTHERS
.hunt:  movzx cx, byte [cs:prof_rows + bx + si]
        add ax, cx
        add [bp - %1], ax
.taunt: mov bx, [bp + 0x18]
        call prof_enraged
        jne .twirl
        inc word [bp - %1]
.twirl: call heads_confused
        sbb word [bp - %1], 0
        popa
        ret
; PROF_DOUBLE_T: a hit's whole damage ([BP-4]) twice in a round of it, as it is about to be taken by the target (not by
; the attacker, whose own blow a spell gives back: the routine comes here again for it). DS the game's; all kept.
prof_double_t:
        pusha
        mov ax, [TARGET]
        cmp ax, [bp - %4]
        jne .out
        call prof_attacker
        jc .out
        mov bx, PR_DOUBLE
        call prof_now
        jnc .out
        shl word [bp - 4], 1
.out:   popa
        ret
; PROF_ATTACKS_T: AX (the attacks a round, halves) one a round more with Relentless Attack, DL the skill with the weapon
; (kept for PROF_OFF_T). Others kept.
prof_attacks_t:
        push si
        mov [cs:prof_skill], dl
        call prof_attacker
        jc .out
        test byte [cs:prof_rows + PR_FLAGS + si], PF_MORE
        jz .out
        cmp dl, SPEC_SPECIAL
        jb .out
        add ax, 2
.out:   pop si
        ret
; PROF_OFF_T: AX the attacks a round (halves) as they go to the attack: the off hand's one a round (2) made 3/2 with
; Off-hand Expertise and a chosen weapon. DS the game's; others kept.
prof_off_t:
        push si
        push es
        push bx
        cmp ax, 2
        jne .out
        cmp word [bp + 0x16], 1
        jg .out
        call prof_attacker
        jc .out
        test byte [cs:prof_rows + PR_FLAGS + si], PF_OFF_HAND
        jz .out
        cmp byte [cs:prof_skill], SPEC_EXPERT
        jb .out
        cmp word [bp + 0x12], 9999
        jae .out
        imul bx, [bp + 0x12], %8
        les si, [%7]
        cmp byte [es:bx + si + %9], LEFT_HAND
        jne .out
        inc ax
.out:   pop bx
        pop es
        pop si
        ret
; PROF_AC_T: AX (combatant [BP+6]'s AC as the game works it out, less is better) with a party member's Armor Skill.
; Others kept.
prof_ac_t:
        push cx
        push si
        mov si, [bp + 6]
        call prof_member
        jc .out
        movzx cx, byte [cs:prof_rows + PR_AC + si]
        sub ax, cx
.out:   pop si
        pop cx
        ret
; PROF_INIT_T: DX (creature SI's initiative as it is rolled) with Alertness in its rounds. Others kept.
prof_init_t:
        push bx
        push si
        call prof_member
        jc .out
        mov bx, PR_ALERT
        call prof_now
        jnc .out
        add dx, ALERT_BONUS
.out:   pop si
        pop bx
        ret
; PROF_STAB_T: AX (what the game's backstab multiplies by, 2 for one with no thief levels) at least the attacker's own
; as a Stalker. Others kept.
prof_stab_t:
        push cx
        push si
        call prof_attacker
        jc .out
        movzx cx, byte [cs:prof_rows + PR_STAB + si]
        cmp ax, cx
        jge .out
        xchg ax, cx
.out:   pop si
        pop cx
        ret
; PROF_SWING_T: before each swing's roll: a swing a thief tumbled from had its THAC0 ([BP+0Ah]) TUMBLE_AC worse, given
; back for the next of the same call; and the first melee swing of the round at a party member who can tumble and hasn't
; acted (initiative not -1, nor their own turn: a WAIT leaves it) has it, the check made (PR_TUMBLE).
; So too a party member's arrow: Strong Draw's bonuses, its check made (PROF_DRAWS). DS the game's; all kept.
prof_swing_t:
        pusha
        push es
        xor ax, ax
        xor dx, dx
        xchg ax, [cs:prof_worse]
        xchg dx, [cs:prof_harder]
        mov bx, [bp - %2]
        cmp bx, [bp - %3]
        je .fresh               ; (another call: its numbers its own)
        sub [bp + 0x0A], ax
        sub [bp - %1], dx
.fresh: cmp word [bp + 0x16], 1
        jg .shot
        mov ax, [TARGET]
        cmp ax, [WHOSE_TURN]
        je .out
        call prof_target
        jc .out
        mov cl, [cs:prof_round]
        cmp cl, [cs:prof_seen + di]
        je .out                 ; (not the round's first)
        mov [cs:prof_seen + di], cl
        test byte [cs:prof_rows + PR_FLAGS + si], PF_TUMBLER
        jz .out
        mov bx, di
        shl bx, 2
        mov ax, ds
        sub ax, INIT_FROM_DS
        mov es, ax
        cmp word [es:bx + INIT_OFF], -1
        je .out                 ; (they have acted)
        shr bx, 1
        mov ax, [bp + 0x18]
        mov [cs:prof_by + bx], ax
        mov [cs:prof_at + di], cl
        inc byte [cs:prof_tried + di]
        dec cx
        and cx, 7
        bt [cs:prof_rows + PR_TUMBLE + si], cx
        jnc .out
        mov ax, TUMBLE_AC
        xor dx, dx
        jmp .give
.shot:  xor ax, ax
        call heads_type         ; (with a bow?)
        cmp al, BOW_KIND
        jne .out
        call prof_attacker
        jc .out
        mov bx, [cs:prof_next + PR_DRAW_HIT + si]   ; (PR_DRAW_DAM in BH; not a fight's row: a shot can begin one)
        or bx, bx
        jz .out                 ; (no Strong Draw, or nothing STR adds)
        shr si, 4               ; (PROF_ROW)
        call prof_ahead
        jnc .out
        movzx ax, bl
        neg ax
        movzx dx, bh
.give:  mov [cs:prof_worse], ax
        mov [cs:prof_harder], dx
        add [bp + 0x0A], ax
        add [bp - %1], dx
.out:   pop es
        popa
        ret
; PROF_CATCH_T: the swing's d20 ([BP-6]) rolled: CF set when the target, a party member able to juggle, catches what would
; hit them, the round's first of CATCH_KINDS, its check made (PROF_CATCH). DS the game's; all registers kept.
prof_catch_t:
        pusha
        cmp word [bp + 0x16], 1
        jle .no
        mov ax, [bp - 6]
        cmp al, 20
        je .hits
        cmp al, 1
        je .no
        add ax, [bp + 0x0C]
        cmp ax, [bp + 0x0A]
        jl .no
.hits:  xor ax, ax
        call heads_type
        bt [cs:catch_kinds], ax ; (AX under 32: this word or the next)
        jnc .no
        call prof_target
        jc .no
        test byte [cs:prof_rows + PR_FLAGS + si], PF_JUGGLER
        jz .no
        mov cl, [cs:prof_round]
        cmp cl, [cs:prof_caught + di]
        je .no                  ; (tried this round)
        mov [cs:prof_caught + di], cl
        lea si, [di + prof_catch - prof_draws]
        call prof_ahead
        jmp .out
.no:    clc
.out:   popa
        ret
%endmacro
; PROF_REAR_T (the helper's rear flags, after its own): SI the attacker, a creature: a Stalker's attack from behind is a
; backstab too, with a weapon of 4 lb or less, as a thief's. %1 from behind, %2 a backstab, %3 the THAC0 (all below BP);
; %4 the size of those two (byte or word), %5 the types' pointer, %6 a type's size, %7 its weight's size and %8 its place.
; Run as SHARED_PROF_FAR's. All kept.
%macro SHARED_prof_rear 8
prof_rear_t:
        push ax
        push bx
        push si
        push es
        cmp %4 [bp - %1], 0
        je .out
        cmp %4 [bp - %2], 0
        jne .out
        cmp word [bp + 0x0E], 1
        jne .out
        call prof_member
        jc .out
        cmp byte [cs:prof_rows + PR_STAB + si], 0
        je .out
        imul bx, [bp - 4], %6
        les si, [%5]
        cmp %7 [es:bx + si + %8], 0x28
        ja .out
        sub word [bp - %3], 2
        mov %4 [bp - %2], 1
.out:   pop es
        pop si
        pop bx
        pop ax
        ret
%endmacro

; CLOUD_SAVE: Cloudkill's "cmp word [bp+14h],39h / jnz / cmp word [bp-6],6 / jg / sub REG,100" (SL 79F95h, SI; the sequel
; 83E98h, DI; 15 bytes; [BP+14h] the spell, [BP-6] the target's level): the Player's Handbook's bands (premium edition,
; p. 212): no save (-100) under 4+1 hit dice, which die, nor above 6, which take the damage; -4 at 5; at 6 the roll as it
; is (CLOUD_KILL: to 6, a failed one kills). And BLADE BARRIER's: no save but as its blades rise (BLADE_RISING).
CLOUDKILL   equ 57
CLOUD_DIES  equ 5
CLOUD_SAVES equ 6
CLOUD_HARD  equ 4
%macro SHARED_cloud_save 1  ; REG: the register the save's modifiers are added up in
        cmp word [bp + 0x14], CLOUDKILL
        jne .blade
        cmp word [bp - 6], CLOUD_DIES
        jl .none
        je .hard
        cmp word [bp - 6], CLOUD_SAVES
        jle .out
.none:  sub %1, 100 - CLOUD_HARD
.hard:  sub %1, CLOUD_HARD
.out:   iret
.blade: cmp word [bp + 0x14], BLADE_SPELL
        jne .out
        cmp byte [cs:blade_rising], 0
        je .none
        iret
%endmacro

; BLADE BARRIER as the Player's Handbook has it (premium edition, p. 288; Daaki, 2027-01-02): whoever stands where the
; blades rise saves for no damage and gets out of them; passing through them has no save. BLADE_GATE, at the start of the
; one-target spell damage (WW_GATE's site, SL 7617Dh, the sequel 7F6E4h), is told by its caller's frame why the game does
; it: the routine that works an area on a creature (SL 7607Dh, the sequel 7F598h: [BP+0Eh] 0 a creature new in it, 1 one
; still in it; [BP+10h] 1 as a turn starts, 0 as the area is made or the creature walks), by way of a wrapper for one still
; in it ([BP+8] there the spell, where the other has the area). (Its way back would say it outright, but Dark Sun
; Recompiled has none there.) The blades rise (BLADE_RISING, CLOUD_SAVE's) on a creature new in them as they are
; made: after a cast in this round (BLADE_BY, the combatant whose turn that was), and not the one whose turn it is, who
; has walked in, unless that is the caster. A save then (CLOUD_KILL) sets BLADE_SAVED in the creature's byte of TU_FAILED. Its next
; turn's start makes that BLADE_LEAVES, which lasts till the next round starts (PROBE_MOVE, CAH_MOVE); either, no damage.
BLADE_SAVED  equ 0x80                   ; (TU_FAILED's are the party's four, bits 0 to 3)
BLADE_LEAVES equ 0x40
%macro SHARED_blade_gate 3  ; the gate's skip (past the damage), FS set to TU_FAILED's segment, TU_FAILED
blade_by     dw -1
blade_rising db 0
blade_gate:
        mov si, [bp + 6]                ; (the displaced read)
        pusha
        push fs
        %2
        mov al, 0
        mov bx, [bp]
        cmp word [ss:bx + 8], BLADE_SPELL
        jne .area
        mov bx, [ss:bx]
.area:  cmp byte [ss:bx + 0x10], al
        jne .turn
        cmp byte [ss:bx + 0x0E], al
        jne .told
        mov bx, [cs:blade_by]
        cmp bx, -1
        je .told
        cmp si, [WHOSE_TURN]
        jne .rise
        cmp si, bx
        jne .told
.rise:  inc ax
        jmp .told
.turn:  test byte [fs:%3 + si], BLADE_SAVED
        jz .told
        xor byte [fs:%3 + si], BLADE_SAVED | BLADE_LEAVES
.told:  mov [cs:blade_rising], al
        cmp al, 1
        je .go                          ; (ZF: the damage is done)
        test byte [fs:%3 + si], BLADE_SAVED | BLADE_LEAVES
.go:    pop fs
        popa
        jnz %1
        iret
%endmacro

; FRAME_AT: the address of frame BX (its number; x4 after) of the picture record ES:SI: AX the segment, SI the offset (0-15)
; of its width, height and rows. EAX and ECX lost, all else kept.
%macro SHARED_frame_at 0
frame_at:
        shl bx, 2
        xor eax, eax
        mov ax, es
        shl eax, 4
        movzx ecx, si
        add eax, ecx
        add eax, [es:si + bx + 6]
        mov si, ax
        and si, 0x0F
        shr eax, 4
        ret
%endmacro
