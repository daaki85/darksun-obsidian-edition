# Test log: Shattered Lands' engine fixes in Wake of the Ravager, the unplayed eight (2026-11-29)

Branch claude/ravager-engine-fixes-3 (from obsidian-edition 6c82d7a9). Every row of GAME-BUGS.md's sequel column is
filled; eight sequel fixes were "not yet seen in play". This log plays them on the Loader's copy (RAV_LOADER=1,
DOSBox 0.74-3, a fresh cloud container: dosbox/xdotool/innoextract installed by hand, setup_game.sh and
setup_ravager.sh from the private checkout).

## Bless (and Aid): who is left out

- `ravhold.sh` (the Draxans' ambush in Tyr), the turns ended until Thy'rokh's, Gerakis's `ravfight.py attack` once so
  the Draxans closed in. Places before the cast (ravfight.py state): Ar'anda (0) 162,26; Terrannus (1) 128,92;
  Thy'rokh (2) 135,98; Gerakis (3) 130,108; Draxans 21 at 120,73, 23 at 110,86, 26 at 110,102, 27 at 110,70.
- Thy'rokh's USE, CLERIC LEVEL 1, Bless (right-click: "BLESS: Improves THAC0 of friendly characters by 1"), aimed at
  the party (the chain circle took all four), pressed.
- The effects table (DS:2100h count, load+3E71h:24Dh) after: Bless (spell 115, effect 9) on 0 and 2 only. Terrannus
  and Gerakis, the two in melee with Draxans (Terrannus hit to 44/64 that round), left out; Ar'anda and Thy'rokh, with
  no Draxan beside them, blessed. As the fix has it (each measured from where it stands). No control run.

## Slay Living's description

- The Loader's RESOURC2.GFF SPIN 205: "...If the target makes its save it suffers 2 to 16 pts of damage." (the
  install's RESOURCE.GFF: "3 to 17").
- In play: Thy'rokh's level (sheet +1Eh) raised to 10 and priest casts (DS:446Ah+22h a member, bytes 11-17) set in
  memory, USE reopened: LEVEL still cycles 1-3 only, so no 5th-level icon to right-click. Not seen on screen this way.

## An archer's pointer after a shot

- `ravload.sh ravager-after-ambush`, `ravgo.py y 1224`, `ravgo.py y 1256 x 1839`: Tyr's thieves' talk. Before answering,
  Gerakis's item 13 made a bow (type 18, slot 2) and item 14 20 arrows (type 6, slot 1, count +2h 20), the bow +15
  (`ravitems.py 3 --bow15`) so a shot kills; the dice log `RAV_FRAMES=1 ravdice.py --all --numbers`. 2, Space: the fight.
- On Gerakis's turn he walked east of the thieves; thief 18 (creature 33) set to 1 HP; the bow pointer on it, pressed:
  one shot, "Thief is killed", still his turn. The pointer then: right-click cycle bow, talk, walk; the bow on thief 17
  read "3+ (90%)" with the bow pointer itself, not a barred one (img: pointer-after-kill). The next press shot thief 17
  (two shots, killed). As the fix has it: "can't" only once every shot of the round is made.

## A shot at a turned back

- The game turns a creature to its first attacker of the round (facing: a byte a creature at (load+3C4Fh):5Eh, by the
  creature's number, not the combatant's; 255 none yet; 0 north, clockwise). A shot from behind needs the target facing
  away from the archer, so in both runs the target's facing was written (a test edit) to point away from Gerakis just
  before his shot (the way from the target's square to his, +4).
- **Control** (`RAV_SKIP=stealth`, the fix left out): Thug#26 facing 5, Gerakis 3 squares to its north-east: "Gerakis
  attacks Thug#26 unseen ... THAC0 14, +2 unseen ... [set-up: rear 1]", twice. The bug: +2 to hit and the target's DEX
  and shield lost for a shot.
- **Fixed** (the Loader's copy): Thief#17 facing 2, Gerakis 6 squares to its west: "[set-up: ... rear 0]" on both
  shots, no +2. (Earlier fixed-run shots at thieves turned to others: rear 0 as well.)

## The roster's DELETE with the list scrolled

- A throwaway copy `ravDL` of the sequel with the install's roster (`__support/save/CHARSAVE.GFF`), CACT 29-35 given
  ids 8021h-8027h so the ADD list offers 11 (Caron the Unsur ... Borzak) in its 10 rows. `RAV_MENU=1`, CREATE
  CHARACTERS, the first slot's right-click, ADD, the list's down arrow (221,148) once, the last row (120,144):
  Borzak in red; DELETE (245,164), YES (145,93).
- **Fixed**: Borzak gone (place 39 free), Zontorra kept (img: delete-picked, delete-after).
- **Control** (`RAV_SKIP=roster_delete`): Borzak picked the same way, **Zontorra deleted** (place 38), Borzak kept:
  the row clicked counted from the list's top, the bug.
- Lesson: never `open(p,'wb').write(f(open(p,'rb').read()))` (the write's open truncates first); and an `import`
  left hanging when its DOSBox is killed holds the X server: every xdotool call then hangs until that import is killed.

## Monsters' walls

- Already played 2026-11-27 (logs/2026-11-27-ravager-effects-lines.md: Ar'Anda under Computer Control cast Wall of
  Fire on her first turn, ai_walls 1, a blaze several cells across). GAME-BUGS.md's row hadn't been updated.

## Absorb Disease

- `ravload.sh ravager-after-ambush`; Ar'Anda taught Absorb Disease (power 244, index 9: the byte at (load+3E71h):9CDh+9
  made 2; a test edit), Terrannus given Diseased (`ravkeys.py effect 1 27`: "Diseased" under his portrait).
  USE (C), Ar'Anda's portrait (70,58), the kind button (151,171) to PSIONIC, Metabolic: Absorb Disease is the
  third icon (212,60); then Terrannus's portrait (120,58).
- **Fixed**: the first try's power check failed (6 PSP). The second: "Ar'Anda spends 12 PSP", "Terrannus gives
  Diseased to Ar'Anda", "Diseased ends on Terrannus"; the effects table only the disease, now hers; her sheet's
  scores unchanged. Cast again on Thy'rokh, no one diseased (12 PSP spent): no effect added, no score changed.
- **Control** (`RAV_SKIP=absorb_no_strength,absorb_end`): the same cast on Thy'rokh with no disease: "Absorb
  Disease: 1d6 = 3 -> Thy'rokh's STR +3", "Thy'rokh's STR 19 -> 22", effect 98 (Strength) on him. The bug.

## Negative Plane Protection

- The site (84DD2h, NPP_SAVE at 84DDAh) is in the spell-landing routine 84B60h (628h:98h, called at 6517Eh), reached
  only when the caster's sheet +12h is 9 (undead), the spell's flags byte es:[[bp+0Ah]+9] has 80h and [bp+14h] has
  100h, on a target with effect 79 ("Protected vs Life Drain").
- Tried in play: Ar'Anda's race made 9 lost her elven kit ("NO SPELLS IN ARMOUR"); Thy'rokh made 9 casting Life Drain
  on a party member out of a fight: INVALID TARGET; Bless doesn't meet the flags. No undead met in the play areas.
- **Held by an emulated test instead** (test_ravengine.py: test_negative_plane_protections_save, the two pushed words
  rewritten to 179, POISON's record that allows a save, and 6; test_negative_plane_protections_records: RESOURCE.GFF's
  DATA 38 has no save bit, DATA 179 has it). Not seen on screen.

## On Dark Sun Recompiled

- darksun-recompiled main built against this branch (`tools/build_all.sh`), `DSUN=.../build/cmake/dsun
  ravload_recomp.sh ravager-after-ambush` (the first load's clicks came before the menu: done again by hand).
  Ar'Anda taught Absorb Disease and Terrannus given Diseased as above (rm.py reads `rav.pid`: the program's pid put
  there for the run). Cast on Terrannus: the disease moved to her ("Diseased" under her portrait, Terrannus Okay),
  her PSP spent, no score changed; cast again on Thy'rokh with no disease: PSP spent, no effect, no score changed.
  As in DOSBox. ![recompiled](img/2026-11-29-ravager-unplayed-fixes-recompiled.png)

## Pictures

![Bless: two left out](img/2026-11-29-ravager-unplayed-fixes-bless-after.png) ![the bow after a kill](img/2026-11-29-ravager-unplayed-fixes-pointer-after-kill.png)
![DELETE: Borzak picked](img/2026-11-29-ravager-unplayed-fixes-delete-picked.png) ![fixed: Borzak gone](img/2026-11-29-ravager-unplayed-fixes-delete-after.png)
![control: Zontorra gone](img/2026-11-29-ravager-unplayed-fixes-delctl-after.png) ![control: Absorb Disease's STR](img/2026-11-29-ravager-unplayed-fixes-absctl.png)
