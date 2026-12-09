# 2026-12-09: RESTART in Wake of the Ravager's game menu

**Under test**: `ravager.RESTART_PATCHES` (branch `claude/ravager-restart-button`, Daaki's "How come Ravager is
missing its restart option?"): the LOAD/SAVE GAME window's third button, RESTART, which the sequel left out.

**Why it was missing**: Shattered Lands calls the window's builder (4D0:25h) with LOAD, SAVE (none in a fight) and
RESTART, the title LOAD/RESTART GAME in a fight (DSUN.EXE 617E9h); RESTART (6185Eh) shuts the window and sets
DS:116Ah, the start-over flag a party's death sets too. The sequel's same call (68049h) passes a null third
pointer and has no "RESTART" in the program, but keeps the flag (byte DS:13FBh: the death at 5E600h, the main
loop's check at 1CCE0h).

**Build**: the Loader's DSUNLOG2.EXE as `ravstart.sh` makes it (RAV_LOADER=1), the five patches checked in the
copy (`48740948741348751de964ff` at 6807Ah). DOSBox (GOG's settings).

| Step | Seen | |
|---|---|---|
| `ravload.sh ravager-roost`, I, GAME MENU (267,187), the disk (136,100) | LOAD / SAVE / RESTART (img/2026-12-09-ravager-restart-menu.png) | OK |
| RESTART (145,117) | the title menu: START GAME, CREATE CHARACTERS, LOAD SAVED GAME, EXIT TO DOS, in a few seconds | OK |
| LOAD SAVED GAME, the slot, LOAD | the Roost loaded as before | OK |
| Escape | EXIT: SAVE GAME? with SAVE / QUIT / CANCEL (that menu's tests rewritten) | OK |
| CANCEL; Escape, SAVE; the save window's EXIT | back on the map; the save window opened; back on the map | OK |
| Escape, QUIT | the game quit to DOS, DOSBox closed | OK |
| `RAV_LOADER=1 ravstart.sh` (a new game), "Lead on!", the opening ambush | in the fight, Ar'anda's turn | |
| the top-left icon, the inventory icon (75,171), GAME MENU (267,187), the disk | LOAD and RESTART, SAVE's row empty, the title LOAD/SAVE GAME (img/2026-12-09-ravager-restart-fight.png) | OK |
| RESTART | the title menu (img/2026-12-09-ravager-restart-title.png) | OK |
| START GAME | the opening cinematic, then the opening talk as in a new game | OK |
| Shattered Lands, `loadsave.sh pens-after-arena`, I, GAME MENU, the disk, RESTART | LOAD / SAVE / RESTART, then the same title menu (img/2026-12-09-sl-restart.png): the sequel's now does as SL's | OK |

**Left as it is**: in a fight Shattered Lands titles the window LOAD/RESTART GAME; the sequel's has no such string
and no room for the test, so it stays LOAD/SAVE GAME. No save was made; nothing was edited in memory. Water: no new
area.
