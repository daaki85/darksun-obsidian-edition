; The lights' sizes and strengths, both helpers (DSCLOG's and DSCLOG2's DAY AND NIGHT; nighttint.py's
; light_tables are the bands' colours). Each source's three bands, outer to core: a radius in pixels (an
; octagon, carrier_light.inc's light_row) and the light table it draws with (1 the edge in the ambient hue,
; 2-3 firelight, 4-5 the coin's blue-white). The order is the Loader's and worldlights.py's kinds: 1 torch,
; 2 lantern, 3 Eternal Light coin, 4 a wick (candles), 5 banked coals. Carried lights keep coin > lantern >
; torch (Daaki's); torches, braziers and fires on the map use 1 and 2 as well. Daaki asked 2026-12-08 for
; every light wider and the map's own brighter: about half as wide again for the carried, near twice for
; wicks and coals, which also reach the brightest firelight now (they stopped at table 2).
%define LIGHT_TORCH   30,20,9
%define LIGHT_LANTERN 44,29,14
%define LIGHT_COIN    60,42,22
%define LIGHT_WICK    18,11,5
%define LIGHT_COAL    24,15,7
%define LEVEL_TORCH   1,2,3
%define LEVEL_LANTERN 1,2,3
%define LEVEL_COIN    1,4,5
%define LEVEL_WICK    1,2,3
%define LEVEL_COAL    1,2,3
LIGHT_REACH equ 60                      ; (the widest radius: the coin's; a centre this far off the view still shines in)

; Put right after WORLD_PROFILES in both tails: Recompiled's wide view reads them there (runtime/wide.c's
; light_world, 15 radii then 15 tables), so its pools are the helpers' own.
; %1, if given: a macro of the helper's, its code put in the room before DARK_TABLES.
%macro LIGHT_SIZE_TABLES 0-1
light_radius db LIGHT_TORCH, LIGHT_LANTERN, LIGHT_COIN, LIGHT_WICK, LIGHT_COAL
light_level  db LEVEL_TORCH, LEVEL_LANTERN, LEVEL_COIN, LEVEL_WICK, LEVEL_COAL
; Kinds 7 and 8, the coin's blue-white light as small as a torch's and a lantern's (the Crystal Sword's, the Light
; of Dawn's: Daaki's 2026-12-24): kind 1's and 2's radii with kind 3's tables (carrier_light.inc's light_row). An
; ordinary light: magical darkness puts it out. COOL marks a helper that has them.
; Kind 6, a continual darkness lantern's: as wide as the coin (Daaki's 2026-12-22), its bands drawn over
; every other light with DARK_TABLES, the Loader's three (edge to core); where it meets kind 3, continual
; light, both cancel to the ambient table (carrier_light.inc's dark_row). DARK marks a helper that has it.
dark_mark    db 'DARK'
dark_radius  db LIGHT_COIN
cool_mark    db 'COOL'
%if %0
             %1
%endif
             times DARK_PAGE*256 - ($ - night_tab) db 0
dark_tables  times 3*256 db 0
%endmacro
KIND_COIN equ 3
KIND_DARK equ 6                         ; (past it, KIND_DARK + 1 and 2: the sizes of kinds 1 and 2 in blue-white)
DARK_PAGE equ 9                         ; (DARK_TABLES' place in 256-byte tables from NIGHT_TAB: a light_mask value)
LIT_BITS  equ 0xE0                      ; (a WORLD_PROFILES kind byte's: 80h in a light, 40h in magical darkness, 20h Night Vision)
IN_DARK   equ 0x40
NIGHT_EYES equ 0x20                     ; (... the thing sees in the dark: worldlights.NIGHT_EYES, nightvision.py)
