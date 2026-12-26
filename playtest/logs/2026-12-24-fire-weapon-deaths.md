# 2026-12-24: a last foe killed by a weapon that casts Produce Fire

Found while building Draj's deaths ([its log](2026-12-24-draj-deaths.md)): the Obsidian Chatkcha +1 kills the last foe, and its
death counts for no quest. Memory was edited in each play (hit points, items), so nothing was saved.

## Shattered Lands

`pens-after-arena`, `startat.py cliff 46 58`, Toma at 1 hit point, an Obsidian Chatkcha +1 for everybody in the party. The number n150
is 16 once the game knows that Toma is dead.

| Weapon | Before | Now |
|---|---|---|
| Plain chatkcha | n150 = 16 | n150 = 16 |
| Obsidian Chatkcha +1 | n150 = 0; Gerakis got 550 XP twice | n150 = 16; 550 XP once |

## Wake of the Ravager

`ravager-after-ambush`, El's temple's map (`startat.py --rav 0x37 ...`), a yuan-ti (434) made far from the others at (105, 88), 1 hit
point; its death adds 1 to n127. Thy'rokh's own Obsidian Chatkcha +1, plain and then with Produce Fire's power (181).

| Weapon | Before | Now |
|---|---|---|
| Plain | n127 = 1 | n127 = 1 |
| With Produce Fire | n127 = 0; the XP came twice | n127 = 1; the XP came once ([picture](img/2026-12-24-fire-weapon-deaths/wake.png)) |

The party walked on afterwards, and the fire burned on beside it. Both were played again on the helpers as committed.

## Dark Sun Recompiled

The same two throws of the Obsidian Chatkcha +1 with Produce Fire, on the program built from these helpers with its own new entry
lists: Shattered Lands n150 = 16; Wake of the Ravager n127 = 1 and the XP once. Neither missed a function.

## Learned

- **Build the program again for the other game, and don't use an older copy**: `build_mod.sh` puts each game's module in `dsun`. A copy
  made after only Shattered Lands was built ended Wake's helper with "the game exited (code 1)" right after "DSCLOG2 loaded".
- **`loadsave.sh` with `PT_TARGET=recomp` on a busy machine**: its clicks came during the intro and the title menu was left waiting. Click
  the window until the menu is up, then use `click.py` for the menu's rows; if its pointer stays at (160, 3), focus the window and
  click in it once.

- **A level-up window hides what comes after**: an award that raises somebody opens a window, and the script's flags are set only once
  it is clicked away. Read the number after that, or the fix looks broken.
- **Which kills a script sees**: n127 rises for each time the yuan-ti's script runs on a creature out of action, so a thri-kreen's bite
  that paralyses and kills gives 2. Test with one missile, at 3 squares, and a big plus so that the first throw hits.
- **A foe alone in the sequel**: yuan-ti far off join the fight at a miss (they teleport in). Put the target 40 squares from the others.
- **The first `startat.py` jump after `ravload.sh`** sometimes says NOT MOVED: put the walk arrow back and run it again.
- **`startat.py` to the area the party is in** first says ARRIVED at the old square; a second jump moves it.
