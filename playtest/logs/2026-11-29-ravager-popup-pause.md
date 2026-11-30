# 2026-11-29: Wake of the Ravager's short notices as brief as Shattered Lands'

**The report** (the user, playing in DOSBox-X at 42,000 cycles): "still a very long pause" at each small pop-up
such as ONLY ACTIVE CHAR CAN CAST on the USE screen; Shattered Lands' closes by itself very quickly.

**Under test**: branch `claude/ravager-popup-pause`, DSCLOG2's MSG_SHOWN (site 58) waiting 5 of the game's clock
(DS:145Eh, 96 a second: 52 ms; at most 3 BIOS ticks) plus the options' MESSAGE DELAY past its least, which the
Loader starts at its least. Plain DOSBox 0.74 at
35,000 cycles on `:55`, the games from `setup_game.sh` and `setup_ravager.sh`.

## Why it paused

- The sequel's message box (560h:2Ah, 59A0Bh) waits `[26B7h]` x 100 ms: `[26B7h]` is the options screen's
  **MESSAGE DELAY** slider (the strings' "MESSAGE DELAY"; 8B3BBh keeps it at 20 or more: 2 to 10 s, 50 at first).
  MSG_SHOWN (2026-11-25) kept that time, so each notice held the game 5 s unless clicked.
- **Shattered Lands' box** (4D0h:2Ah, 5536Eh) sets DS:4938h to 10,000 (2710h) and loops on its events, the handler
  (5561Bh) taking 1 off for each pass that is not a key or click (1, 2: closed at once) nor the pointer over it
  (type 6 with [bp+12h] under 9 holds it). So its time is the CPU's: `slmsgwatch.py` timed the count **0.047 to
  0.053 s** in five boxes (ONLY ACTIVE CHAR CAN CAST, Seneca's turn in `fountain-user`'s ambush, USE by the
  top-left icon (18,15), another portrait clicked at 68,60 or 120,60). SL has no message-time option.

## Timed on screen

Window grabs at about 250 a second (PIL `ImageGrab` on `:55`, the box's rows against a grab before the click).

| Game, build | The wait | The box on screen |
|---|---|---|
| Shattered Lands (stock box) | 0.05 s | 0.072 to 0.081 s (five boxes) |
| Wake of the Ravager, before (MESSAGE DELAY 50) | 5 s | 4.9 s (logs/2026-11-27-ravager-cutscene-mouse.md) |
| Wake of the Ravager, two BIOS ticks (a first try) | 0.055 to 0.104 s | 0.24 to 0.30 s |
| Wake of the Ravager, the branch (5 of the game's clock) | 0.038 to 0.048 s | 0.21 to 0.23 s (six boxes) |

`ravmsgtime.py 120 65` on Ar'Anda's USE screen from `ravhold.sh` (RAV_LOADER=1), Gerakis's portrait clicked:
ONLY ACTIVE CHAR CAN CAST each time.

**The last 0.18 s** is the USE screen's: after the wait one page flip comes at once with the box still on it, and
the next two only 0.17 s later, when the box goes. Tried and dropped: the game's own close (59B76h) called from
MSG_SHOWN (the game stopped answering: the close loads overlays under an INT frame), and a site in the close
(59C08h) showing a new picture once or twice (0B0h:2A81h with 1): the flips came, the box stayed until the
screen's own picture, the same 0.24 s.

A click or a key still ends the wait (MSG_ENDED, untouched): with the slider at its highest, a click closed the box
0.10 s after, Space 0.02 s after (`logs/files/2026-11-27-ravager-msgwatch.py`).

## The MESSAGE DELAY slider kept

Every caller of the box (56 far calls to 560h:2Ah, their texts read from the pushed offsets) is a short notice:
NO MEMORY, Out of ammo, NOTHING HAPPENS, THE DOOR WON'T OPEN, BACKPACK FULL, GAME SAVED, THE PARTY RESTS, ONLY
ACTIVE CHAR CAN CAST and the like; talk, fight and spell lines go through other windows. `[26B7h]` is read only
there and on the options screen (8B3BBh to 8B3D5h, 8B866h); its hover text is DS:273Eh "MESSAGE DELAY". So
the slider stays and means what it says: MSG_SHOWN waits SL's 52 ms plus the slider past its least, and the
Loader's copy starts it at its least (the data word at 4F6B7h, 50 made 20; nothing found saving it). Played:

| `[26B7h]` | The wait | On screen |
|---|---|---|
| 20 (the Loader's start) | 0.039 to 0.045 s | 0.23 s |
| 50 (the game's own start) | 3.04 s | 3.22 s |
| 100 (the most) | 8.04 s | 8.23 s |

DSCLOG2's segment had 32 bytes too few for the slider's sums (the room test's 2,048 margin): MSG_SHOWN's code
went to the tail (MSG_SHOWN_T, GS the segment for the flags the mouse and key handlers set).

## On Dark Sun Recompiled

The program's `build/ds2o` relifted on the merged helper (ce01bc40: this change on top of #374's save pages),
`converge_mod.sh ... ravager` clean after three rounds (darksun-recompiled #23). A new game (START GAME, the talk
answered 3 then Return x4) into the opening ambush, USE from the top-left icon on Thy'rokh's turn, Gerakis's
portrait clicked: ONLY ACTIVE CHAR CAN CAST waited 0.039 to 0.042 s and was **on screen 0.04 to 0.06 s**: the
program's USE screen draws its next picture at once, so there the box is as brief as Shattered Lands' in DOSBox.
The slider at 50: 3.06 s. On the helper before #374 (549de858), F5's GAME SAVED on the map: 0.04 s waited, 0.05
s on screen, Space closed it 0.02 s after, a click 0.10 s after.

**Found on the way**: with #374's page buttons the program stops at LOAD SAVED GAME (`no function at 48396`,
resumed from DSCLOG2's page_buttons at BD14D, then "Stack overflow!"), and so does `ravload_recomp.sh`; the
address in the lists doesn't help. Passed on; START GAME runs.

## Water

Nothing new: Tyr's street (the ambush) and the pens' fountain, as before.
