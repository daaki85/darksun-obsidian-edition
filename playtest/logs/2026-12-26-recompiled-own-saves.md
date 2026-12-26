# Dark Sun Recompiled 0.3.0: the games' own saves, played

26 December 2026, on the joined 0.3.0 with the mod's helpers DSCLOG 13f6ed57 and DSCLOG2 dd06a885, in a 4:3 window
(`DS_WIDE=0`), the saves in the game folder. The program writes the save slots and CHARSAVE.GFF as new files that take the old
one's place at the end. DARKRUN.GFF and DARKSAVE.GFF are written in place, as in DOS.

| Play | Shattered Lands | Wake of the Ravager |
|---|---|---|
| World map after entering places since the load, and travel | right (Teaquetzl, Red Sands, White Sands) | right (El's Temple, Humbleton, Tyr) |
| Autosave, quick save, F9 | right | right |
| F1 on an empty slot and over a save, F2 | right | right |
| Save and exit | right | right |
| Party of level 5 taken over: ADD, START GAME, the ambush won, autosave, save, load at once and in a new start | | right |
| A drive that fails as the save is finished: the box, Try again, Give up | right | right; the box comes for the slot and again for CHARSAVE.GFF |

After Give up the slot had the same bytes as before, and it loaded.

**How the drive was made to fail:** a small library before the program (`LD_PRELOAD`) whose `fsync` returns an error after a
given number of seconds.

**Against 0.2.7**, plain Shattered Lands, the same keys and clock, no window: the same files opened for writing and the same number of
writes. SAVE02.SAV differs in 32 bytes. Two runs of 0.2.7 differ in 38.

**Found:** Wake makes a file from a name that was never set (two junk bytes) at every change of area. DOS and Windows refuse it.
On Linux it left an empty file and an open handle each time, so after some 45 areas in one sitting nothing more could be opened.
0.2.7 does it too; 0.3.0 refuses such names.

**Played again the same afternoon**, after the saves' code was made simpler (what the game writes stays in memory until the save is
whole on the disk): Shattered Lands' quick saves, F3 and SAVE, save and exit, a load of that save in a new start; Wake's F1 and F2. All right.
Two areas entered with `startat.py` from `mikquetzl-dead` (Teaquetzl's council hall, the wilderness), saved there, loaded in a new
start, both areas entered again: right. **A program built before the mod's `leave_in_stride` stops at PLEASE WAIT on the first of them**,
with the old saves code as with the new: a patch of DSUN.EXE is in Recompiled only after `tools/build_mod.sh` has run again.

**The same game started twice in one folder** (a second display, another save loaded in it): both write one DARKRUN.GFF, and the first
one's next quick save is its own all the same (266 to 331 bytes from the one before it, as two quick saves in a row differ).

**A third time, traced**, with which handles each game keeps: a list, a load and a save leave none open on a slot, and there is never a
second one, in both games. Both use DOS's commit (AH=68h), on DARKRUN.GFF and CHARSAVE.GFF only. Wake commits its roster four times
per save, and after the first and the third a part of it is missing. A read-only slot brings the box; unlocked, Try again saves it.
With the drive failing and the window shut, the box still comes, and the program ends after the answer.

**Water:** no new area.

**Lost to my own tools:** a write to a junk slot spoiled a save ([the ambush](../RESEARCH-RAVAGER.md)), and clicks go nowhere once the X
pointer has left the window: `xdotool mousemove 160 120` first.
