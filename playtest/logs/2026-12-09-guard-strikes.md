# Guard strikes again (2026-12-09)

**Under test:** Daaki's report that a member on GUARD no longer strikes a monster that comes into reach. Branch
`claude/guard-strikes-again`: the turn's end on Guard (Shattered Lands 591FEh, the sequel 5D933h) sets the may-react
byte's top bit (`AOO_GUARD`), and both helpers' `AOO_TEST` strikes for it when the mover's square after a step is
beside the guard. The builds checked in memory (`buildcheck.py aoo_test aoo_may aoo_round`: same; the patched
DSUNLOG.EXE's 591FEh `26808c310280`). Autosave and quick saves off; no memory edit; nothing saved.

## Shattered Lands: `fountain-user`

The speech clicked away (5 clicks at 160,30), the combat log panel hidden, then on each party turn **G** (the
game's key works with no menu up; the first time by the END MOVE menu, a click on Lex's figure:
[the menu](img/2026-12-09-guard-sl-end-move.png)). A helper script read the may-react bytes
(`(load + 3931h) * 16 + 231h + creature`): Lex's 0x83 after G (Guard, 3 blows), the others 0x03.

Pehtucl (the Templar) walked up to Seneca on his turn; she struck him first, with both her weapons (a Guard's
whole set; a blow of opportunity would have been one swing), then he attacked:

```
  Arena Guard hits Lex for 4: 1d8 = [4]
  Lex now 3/28 HP (-4)
Arena Guard's turn
Arena Guard attacks Lex with Wooden Bow (1d8): d20 = 14, needs 13+ (40%), hits AC 2, target AC 3 -> HIT
    THAC0 18, +2 DEX = 16
  Arena Guard hits Lex for 1: 1d8 = [1]
Arena Guard attacks Lex with Wooden Bow (1d8): d20 = 16, needs 13+ (40%), hits AC 0, target AC 3 -> HIT
    THAC0 18, +2 DEX = 16
  Arena Guard hits Lex for 2: 1d8 = [2]
  Lex now 2/28 HP (-1)
  Lex now 0/28 HP (-2)
Templar's turn
Seneca, on Guard, strikes Templar as it steps into reach
Seneca attacks Templar with Shadowseeker +1 (1d6+1): d20 = 7, needs 11+ (50%), hits AC 8, target AC 4 -> miss
    THAC0 19, +2 STR, +1 weapon, +1 specialized = 15
Seneca attacks Templar with Bone Hayneedle +1 (1d4+1): d20 = 8, needs 12+ (45%), hits AC 8, target AC 4 -> miss
    THAC0 19, +2 STR, +1 weapon = 16
Templar attacks Seneca with Obsidian Bloodwrath +1 (1d8+1): d20 = 7, needs 15+ (30%), hits AC 10, target AC 2 -> miss
    THAC0 18, +1 weapon = 17
```

Seneca's byte after it: 0x02 (the Guard spent, one blow gone). **OK.**

Then, reloaded, the same until her next turn with the Templar beside her, and a walk away (click 176,8): the
rule's blow as before. **OK.**

```
Seneca can't hide in shadows: Templar is right beside them
Seneca walks out of Templar's reach: an attack of opportunity (1 more this round)
Templar attacks Seneca with Obsidian Bloodwrath +1 (1d8+1): d20 = 2, needs 15+ (30%), hits AC 15, target AC 2 -> miss
    THAC0 18, +1 weapon = 17
```

## Wake of the Ravager: the Draxans' ambush in Tyr

`ravstart.sh` (RAV_LOADER=1), the opening talk, the party up the street (ravclick 160,45) and `ravdice.py`
attached; **G** on each party turn. A Draxan stepped up to Ar'Anda:

```
Thy'rokh's turn
Ar'Anda's turn
Ar'Anda hides in shadows: d100 = 38, needs 73 or less (73, the Elven Shadow-walker: not halved in daylight) -> hidden
  Ar'Anda moves silently: d100 = 42, needs 85 or less -> unheard: their next attack this turn is from behind (a backstab with a weapon that can)
Message: Ar'Anda GUARDS
Draxan's turn
Draxan attacks Terrannus with Stone Lotulis (2d4): d20 = 5, needs 10+ (55%), hits AC 7, target AC 2 -> miss
    THAC0 13, +3 STR, -2 stone = 12
Draxan attacks Terrannus with Stone Lotulis (2d4): d20 = 5, needs 10+ (55%), hits AC 7, target AC 2 -> miss
    THAC0 13, +3 STR, -2 stone = 12
Gerakis's turn
Message: Gerakis GUARDS
Thy'rokh's turn
Message: Thy'rokh GUARDS
Draxan's turn
Ar'Anda, on Guard, strikes Draxan as it steps into reach
Ar'Anda attacks Draxan with Shadowseeker +1 (1d6+1): d20 = 5, needs 6+ (75%), hits AC 8, target AC 7 -> miss
    THAC0 17, +2 STR, +1 weapon, +1 elf = 13
Ar'Anda attacks Draxan with Obsidian Dagger (1d4): d20 = 8, needs 10+ (55%), hits AC 9, target AC 7 -> miss
    THAC0 17, +2 STR, -2 obsidian = 17
Draxan attacks Ar'Anda with Bone Mace (1d6+1): d20 = 12, needs 11+ (50%), hits AC 3, target AC 4 -> HIT
    THAC0 14, -1 bone = 15
  Draxan hits Ar'Anda for 4: 1d6 = [4] +1 weapon -1 bone
```

**OK.** Then Terrannus, among three Draxans, walked out (the hover said "3 attacks of opportunity",
[the screen](img/2026-12-09-guard-ravager-walkout.png)): three blows, as before. **OK.**

```
Terrannus's turn
Terrannus walks out of Draxan's reach: an attack of opportunity (3 more this round)
Draxan attacks Terrannus with Stone Lotulis (2d4): d20 = 3, needs 10+ (55%), hits AC 9, target AC 2 -> miss
    THAC0 13, +3 STR, -2 stone = 12
Terrannus walks out of Draxan's reach: an attack of opportunity (3 more this round)
Draxan attacks Terrannus with Stone Lotulis (2d4): d20 = 9, needs 10+ (55%), hits AC 3, target AC 2 -> miss
    THAC0 13, +3 STR, -2 stone = 12
Terrannus walks out of Draxan's reach: an attack of opportunity (3 more this round)
Draxan attacks Terrannus with Stone Lotulis (2d4): d20 = 11, needs 10+ (55%), hits AC 1, target AC 2 -> HIT
```

## Learned

- **G** is GUARD in a fight in both games with no menu up: a loop that presses G on each party turn (by the dice
  log's "X's turn" line in the sequel, `state.py`'s turn in Shattered Lands) puts the whole party on guard.
- In `fountain-user`, Pehtucl walks up to the party within the first two or three rounds with everyone on Guard:
  a quick case for a guard or a walk-out test. In the sequel's ambush the Draxans come up at once.
- `ravager-aurumvorax`'s steps didn't give the fight this time: the view at load was not the README's (the key
  at game 277,104), and the look pointer, once up, paused the game. The Tyr ambush is the quicker fight.
