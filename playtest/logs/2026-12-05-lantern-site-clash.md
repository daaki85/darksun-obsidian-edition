# 2026-12-05: the inventory's opening wrote over the null-pointer guard (lantern square vs psionic defence)

**Under test:** Daaki's crash on Dark Sun Recompiled ("Null pointer assignment", exit code 65, 12 minutes into a new
game), as the inventory opened after the arena's opening show fight and a T loot of Celgor's body. Build:
`origin/obsidian-edition` at 134b7415 (#589), then branch `claude/lantern-site-clash`. DOSBox 0.74-3, `start.sh`'s
Loader-patched game with the dice log.

## The crash report

- The game quit through Borland's `_exit` (DSUN.EXE 559Eh: `mov bp,sp / mov ah,4Ch / mov al,[bp+4] / int 21h`) with
  SS:SP 43F6:2B25, inside DGROUP's constant strings (the spell names), and no real caller: `[bp+4]` was 41h, the "A"
  of a string, so code 65. The stack had been lost; "Null pointer assignment" said DS:0000-002F had been written.

## The play

1. `loadsave.sh arena-celgor-user` (Daaki's autosave, from his GOG folder: see saves/README.md). Party at the gate
   (488, 168). A walk click at screen (150, 225) took the party in: the Announcer, then the first bout (Screamer
   Beetle, sligs). `fightout.sh` (a memory edit: no save kept after it): DONE after 7. The "Go back to the pens" box
   (`dismiss.sh`), N to the question, then the autosave.
2. `walkto.py 500 400`, `pointer.py look 250 185`, a slow press on Celgor's body (`bodyitems.py`: screen 156, 49):
   `dsword.py 5E6` 306. T: "Gerakis takes Bone Dagger". `pointer.py walk`, I: the inventory opened, and the dice
   log said at once "The game restarted; attaching again." / "Shattered Lands is not running yet."
3. DS:0000-0005 read `00 00 00 00 00 00`: the "Bo" of Borland's copyright (the dice log's check of the game, and the
   C runtime's guard) zeroed.
4. `pens-after-arena` with no loot: the same at the first I. Every opening of the inventory did it.
5. The light patches left out (a scratch filter on `gamepatch.PATCHES`): the guard whole. Halving them:
   `light_clear` alone (6D824h, site 199).
6. The cause: DSCLOG's `PSI_DEFEND` (#588, merged 2026-12-05) is site `NS_IMAGE + 148` = 199, the number the lantern
   square's clearing had; RL_SITES sends only numbers past the table to the lantern code. The inventory's opening ran
   the psionic defence instead of `rep stosw / mov cx,6`: the squares weren't cleared (an old item drawn on the
   girdle square, the lantern square's outline missing), and a word went to DS:0004.

## The fix, played

- The lantern square's sites moved to 244-255 (`gamepatch.LIGHT_SITE`), DSCLOG's `SLOT_FIRST` with them, and the
  build fails if `SITE_COUNT + NS_CMP_COUNT` reaches it. `LanternSquareTests` runs the clearing in the emulator.
- `pens-after-arena`, I: `nullguard.py` whole before and after; no "restarted" line; the girdle and lantern squares
  drawn with their outlines (`img/2026-12-05-lantern-squares.png`: before, after).
- Wake of the Ravager (`ravload.sh ravager-after-ambush`, I): whole before and after, as before the fix (DSCLOG2's
  sites are its own table's: its lantern sites 151-167 were never shared).

**Water:** no new area.

## On Dark Sun Recompiled

- The program built from recompiled `main` (6474425) with the fixed helper (`tools/build_all.sh` with the mod's folder;
  the lists of the helper before it, `entries/ds1o-dbd6171c`, saved as `ds1o-4f8775b1`: the helpers differ in one
  immediate byte). `PT_TARGET=recomp DS_WIDE=0 SDL_RENDER_DRIVER=software sh loadsave.sh arena-celgor-user`: I,
  Escape three times, `nullguard.py` whole each time, no "restarted" line, the program still running; the girdle and
  lantern squares drawn.
